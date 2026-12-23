mmmulti_game(mm2
    TITLE "Mega Man 2" PORT MegaMan2NESRecomp
    ROM "Mega Man 2 (USA).nes" CRC32 0fcfc04d MAPPER 1
    GAME_ID mega-man-2-usa SEEDS cyc_seeds_usa.txt
    WIDESCREEN_OPTIONS mods/widescreen_options.toml
    SOURCES src/*.c mods/*.c INCLUDE src
    DEFINITIONS MM2_HAS_WIDESCREEN=1 INTERPOLATION)
