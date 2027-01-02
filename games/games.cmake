# How a game joins the program. Each games/mmN/game.cmake calls mmmulti_game()
# with that game's facts; mmmulti_add_program() then builds every game whose
# ROM is present. Design: plans/plan-05-2026-12-21-integration-design.md, "Design".

# The engine's Widescreen mod is left out: MMMulti keeps the original picture and
# doesn't support widescreen (DESIGN.md, Non-goals). ON puts it back on the Mods
# page; its code is always built in.
option(MMMULTI_WIDESCREEN "Show the unsupported Widescreen mod" OFF)

# mmmulti_game(mmN
#   TITLE <name> PORT <folder in ports/> ROM <file name> CRC32 <8 digits>
#   MAPPER <n> GAME_ID <id> SEEDS <file> SOURCES <files> INCLUDE <folder>
#   [GAME_CONFIG <toml files, joined>] [WIDESCREEN_OPTIONS <file>]
#   [DEFINITIONS <...>] [INTERPOLATION])
# File paths are relative to the port's folder. CRC32 is the ROM without its
# header (DESIGN.md section 2). MMMULTI_<MMN>_PORT_DIR overrides the folder.
function(mmmulti_game name)
    cmake_parse_arguments(G "INTERPOLATION" "TITLE;PORT;ROM;CRC32;MAPPER;GAME_ID;SEEDS;INCLUDE;WIDESCREEN_OPTIONS"
        "SOURCES;GAME_CONFIG;DEFINITIONS" ${ARGN})
    if(G_UNPARSED_ARGUMENTS)
        message(FATAL_ERROR "mmmulti_game(${name}): unknown arguments: ${G_UNPARSED_ARGUMENTS}")
    endif()
    string(TOUPPER "${name}" upper)
    set(MMMULTI_${upper}_PORT_DIR "${CMAKE_SOURCE_DIR}/ports/${G_PORT}" CACHE PATH "${G_TITLE}'s port")
    set(port "${MMMULTI_${upper}_PORT_DIR}")

    set(rom "${MMMULTI_ROM_DIR}/${G_ROM}")
    set(problem "")
    if(NOT EXISTS "${rom}")
        set(problem "no ROM at ${rom}")
    elseif(NOT EXISTS "${port}/game.toml")
        set(problem "no port at ${port}")
    else()
        set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${rom}")
        execute_process(COMMAND "${Python3_EXECUTABLE}" "${ENGINE}/tools/verify_usa_rom.py"
            --rom "${rom}" --crc "${G_CRC32}" --mapper "${G_MAPPER}" --title "${G_TITLE}"
            RESULT_VARIABLE result OUTPUT_QUIET ERROR_VARIABLE error ERROR_STRIP_TRAILING_WHITESPACE)
        if(NOT result EQUAL 0)
            # Present but wrong is a mistake to fix, never a game to skip.
            message(FATAL_ERROR "${rom} is not the supported ROM: ${error}")
        endif()
    endif()
    if(problem)
        if(MMMULTI_RELEASE)
            message(FATAL_ERROR "A release build needs every game. ${G_TITLE}: ${problem}")
        endif()
        message(STATUS "${G_TITLE}: left out (${problem})")
        return()
    endif()
    message(STATUS "${G_TITLE}: included")

    list(TRANSFORM G_SOURCES PREPEND "${port}/")
    file(GLOB sources CONFIGURE_DEPENDS ${G_SOURCES})
    set(seeds "${port}/${G_SEEDS}")
    if(NOT EXISTS "${seeds}")
        message(WARNING "${G_TITLE}: no ${G_SEEDS}, so some of its code will run interpreted (docs/building.md)")
        set(seeds "")
    endif()

    if(G_GAME_CONFIG)
        set(joined "")
        foreach(part IN LISTS G_GAME_CONFIG)
            file(READ "${port}/${part}" text)
            string(APPEND joined "${text}\n")
            set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${port}/${part}")
        endforeach()
        set(config "${CMAKE_BINARY_DIR}/${name}-game.toml")
        file(WRITE "${config}" "${joined}")
    else()
        set(config "${port}/game.toml")
    endif()

    # Proto Man's art, compiled in from the port's own mod package.
    set(art "${port}/mods/preloaded/packages/${G_GAME_ID}.character.protoman/1.0.0/assets")
    foreach(pair "PNG|protoman.png" "JUMP_PNG|jump-open.png")
        string(REPLACE "|" ";" pair "${pair}")
        list(GET pair 0 key)
        list(GET pair 1 file)
        file(READ "${art}/${file}" hex HEX)
        string(REGEX REPLACE "([0-9a-f][0-9a-f])" "0x\\1,\n" hex "${hex}")
        set(${upper}_PROTO_${key}_BYTES "${hex}")
        set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${art}/${file}")
    endforeach()
    configure_file("${port}/${G_INCLUDE}/${name}_proto_sheet.h.in"
        "${CMAKE_BINARY_DIR}/generated/${name}_proto_sheet.h" @ONLY)

    # Every port defines cyc_host_extras; each gets its own name. Its mod
    # registrations wait until the game is selected (cyc_titles.h).
    set_source_files_properties(${sources} PROPERTIES
        COMPILE_DEFINITIONS "cyc_host_extras=${name}_cyc_host_extras;CYC_TITLE_NAME=\"${name}\";${G_DEFINITIONS}"
        COMPILE_OPTIONS "/FI${ENGINE}/runner/cyc/cyc_title_defer.h")

    set_property(GLOBAL APPEND PROPERTY MMMULTI_INCLUDED ${name})
    set(options "")
    if(G_WIDESCREEN_OPTIONS)
        set(options "${port}/${G_WIDESCREEN_OPTIONS}")
    endif()
    set(interpolation ${G_INTERPOLATION})
    file(SIZE "${rom}" size)
    math(EXPR size "${size} / 1024 * 1024")      # without the 16-byte header
    foreach(key rom port sources seeds config options interpolation size)
        set_property(GLOBAL PROPERTY MMMULTI_${name}_${key} "${${key}}")
    endforeach()
    set_property(GLOBAL PROPERTY MMMULTI_${name}_id "${G_GAME_ID}")
    set_property(GLOBAL PROPERTY MMMULTI_${name}_crc "${G_CRC32}")
    set_property(GLOBAL PROPERTY MMMULTI_${name}_include "${port}/${G_INCLUDE}")
endfunction()

# Sets <key> in the caller for each of a game's facts.
macro(_mmmulti_load name)
    foreach(key rom port sources seeds config options interpolation size id crc include)
        get_property(${key} GLOBAL PROPERTY MMMULTI_${name}_${key})
    endforeach()
endmacro()

function(mmmulti_add_program target)
    get_property(games GLOBAL PROPERTY MMMULTI_INCLUDED)
    if(NOT games)
        message(FATAL_ERROR "No game to build: put at least one supported ROM in ${MMMULTI_ROM_DIR}")
    endif()

    set(all_sources "")
    set(includes "")
    set(declarations "")
    set(rows "")
    foreach(game IN LISTS games)
        _mmmulti_load(${game})
        list(APPEND all_sources ${sources})
        list(APPEND includes "${include}")
        string(APPEND declarations "const CycHostExtras *${game}_cyc_host_extras(void);\n")
        string(APPEND rows "    { \"${game}\", \"${id}\", \"${crc}\", ${game}_cyc_host_extras, ${size} },\n")
    endforeach()
    list(LENGTH games count)
    file(CONFIGURE OUTPUT "${CMAKE_BINARY_DIR}/generated/titles.c" CONTENT
"/* Generated by games/games.cmake, in the order the programs are compiled. */
#include \"cyc_titles.h\"
${declarations}
const CycTitle cyc_titles[] = {
${rows}};
const unsigned cyc_title_count = ${count};
" @ONLY)

    # Proto Man's sheet, the same in every game, for the launcher's picture.
    list(GET games 0 sheet)
    string(TOUPPER "${sheet}" upper)
    file(CONFIGURE OUTPUT "${CMAKE_BINARY_DIR}/generated/characters_sheet.h" CONTENT
"#include \"${sheet}_proto_sheet.h\"
#define PROTO_SHEET ${upper}_PROTO_PNG
#define PROTO_JUMP ${upper}_PROTO_JUMP_PNG
" @ONLY)

    set(NESRECOMP_CYC_TITLES ON)
    include("${ENGINE}/runner/cyc/project.cmake")
    list(POP_FRONT games primary)
    foreach(game IN LISTS games)
        _mmmulti_load(${game})
        nesrecomp_add_cycle_image(NAME ${game} ROM "${rom}" GAME_CONFIG "${config}"
            SEED_FILE "${seeds}" REGION NTSC)
    endforeach()

    # nesrecomp builds a program around one primary game: the first one here.
    _mmmulti_load(${primary})
    set(seed_args "")
    if(seeds)
        set(seed_args SEED_FILE "${seeds}")
    endif()
    set(option_args "")
    if(MMMULTI_WIDESCREEN)
        set(option_args WIDESCREEN)
        if(options)
            list(APPEND option_args WIDESCREEN_OPTIONS "${options}")
        endif()
    endif()
    if(interpolation)
        list(APPEND option_args INTERPOLATION)
    endif()
    # The launcher's picture while no ROM is selected.
    set(no_rom_art "")
    if(EXISTS "${MMMULTI_LAUNCHER_ART}")
        set(no_rom_art BOXART "${MMMULTI_LAUNCHER_ART}")
    else()
        message(STATUS "No launcher picture at ${MMMULTI_LAUNCHER_ART}: a plain cartridge is shown until a ROM is selected")
    endif()
    set(NESRECOMP_CYC_MODS_SUBDIR "/${primary}")
    nesrecomp_add_cycle_game(${target}
        ROM "${rom}" GAME_CONFIG "${config}" ${seed_args}
        GAME_ID "${id}" PLAYERS 8 REGION NTSC ${no_rom_art}
        ${option_args}
        HOST_EXTRAS ${all_sources} "${CMAKE_BINARY_DIR}/generated/titles.c" "${CMAKE_SOURCE_DIR}/games/characters.c")
    target_include_directories(${target} PRIVATE ${includes} "${CMAKE_BINARY_DIR}/generated"
        "${ENGINE}/runner/src" "${ENGINE}/runner/include" "${ENGINE}/runner/cyc")
    target_compile_definitions(${target} PRIVATE CYC_TITLES_NO_ROM_NAME="Mega Man")
    if(NOT MMMULTI_WIDESCREEN)
        # Without its package the mod can't be turned on, but the engine still
        # sets the original picture whenever a game's mods are applied.
        target_compile_definitions(${target} PRIVATE CYC_ENGINE_WIDESCREEN=1)
        foreach(game IN LISTS primary games)   # from an earlier build
            file(REMOVE_RECURSE "${CMAKE_BINARY_DIR}/mods/${game}/packages/nesrecomp.widescreen")
        endforeach()
    endif()
    include("${ENGINE}/content/megaman/megaman.cmake")
    nesrecomp_megaman_content(${target} PROTOMAN_ATLAS MM4_BACKPORTS)
    nesrecomp_enable_recomp_net(${target})

    if(NOT no_rom_art)   # one from an earlier build would still be shown
        add_custom_command(TARGET ${target} POST_BUILD COMMAND ${CMAKE_COMMAND} -E rm -f
            "$<TARGET_FILE_DIR:${target}>/assets/img/boxart.tga")
    endif()

    # The other games' copies of the engine's own mods.
    set(NESRECOMP_CYC_DIR "${ENGINE}/runner/cyc")
    foreach(game IN LISTS games)
        _mmmulti_load(${game})
        set(NESRECOMP_CYC_MODS_SUBDIR "/${game}")
        nesrecomp_cyc_stage_replay_package(${target} ${id} ${crc})
        if(MMMULTI_WIDESCREEN)
            nesrecomp_cyc_stage_widescreen_package(${target} ${id} ${crc} "${options}")
        endif()
        if(interpolation)
            target_compile_definitions(${target} PRIVATE CYC_ENGINE_INTERPOLATION=1)
            nesrecomp_cyc_stage_interpolation_package(${target} ${id} ${crc})
        endif()
    endforeach()
    foreach(game IN LISTS primary games)
        _mmmulti_load(${game})
        add_custom_command(TARGET ${target} POST_BUILD COMMAND ${CMAKE_COMMAND} -E copy_directory
            "${port}/mods/preloaded" "$<TARGET_FILE_DIR:${target}>/mods/${game}"
            COMMAND ${CMAKE_COMMAND} -E copy_if_different
            "${port}/boxart.tga" "$<TARGET_FILE_DIR:${target}>/assets/img/boxart-${game}.tga")
    endforeach()
endfunction()
