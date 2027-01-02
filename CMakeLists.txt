# MMMulti: Mega Man 1-6 in one program. How to build: docs/building.md.
cmake_minimum_required(VERSION 3.20)
project(MMMulti C CXX)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

set(NESRECOMP_GAME_VERSION "dev" CACHE STRING "Version shown in logs and the launcher")
set(MMMULTI_ROM_DIR "${CMAKE_SOURCE_DIR}/base roms" CACHE PATH "Folder with your own ROMs")
set(MMMULTI_LAUNCHER_ART "${CMAKE_SOURCE_DIR}/art/launcher.jpg" CACHE FILEPATH "Launcher picture while no ROM is selected (JPEG, PNG or TGA)")
set(MMMULTI_GAMES "mm1;mm2;mm3;mm4;mm5;mm6" CACHE STRING "Games to include, if their ROMs are present")
option(MMMULTI_RELEASE "Release build: every game is required" OFF)

if(NOT MSVC)
    message(FATAL_ERROR "MMMulti builds with MSVC only so far")
endif()
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "" FORCE)
endif()

set(ENGINE "${CMAKE_SOURCE_DIR}/nesrecomp")
set(NESRECOMP_RECOMP_UI "${CMAKE_SOURCE_DIR}/recomp-ui" CACHE STRING "Launcher source")
if(NOT EXISTS "${ENGINE}/runner/cyc/cyc_titles.h" OR NOT EXISTS "${NESRECOMP_RECOMP_UI}/src/recomp_launcher.h")
    message(FATAL_ERROR "nesrecomp/ or recomp-ui/ is missing or not patched; see docs/building.md")
endif()
# The test scripts need the TCP debug server; nesrecomp's own default leaves
# it out of windowed Release builds.
if(MMMULTI_RELEASE)
    set(NESRECOMP_DEBUG_TCP OFF CACHE STRING "TCP debug server")
else()
    set(NESRECOMP_DEBUG_TCP ON CACHE STRING "TCP debug server")
    set(NESRECOMP_DEBUG_RINGS ON CACHE STRING "Event rings")
endif()
# Players turn on "Replay capture" in Mods only to record a bug.
set(NESRECOMP_CYC_REPLAY_DEFAULT false)
find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)

include(games/games.cmake)
foreach(game IN LISTS MMMULTI_GAMES)
    include("games/${game}/game.cmake")
endforeach()
mmmulti_add_program(MMMulti)
