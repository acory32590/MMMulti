mmmulti_game(mm1
    TITLE "Mega Man" PORT MegaMan1NESRecomp
    ROM "Mega Man (USA).nes" CRC32 6ee4bb0a MAPPER 2
    GAME_ID mega-man-usa SEEDS cyc_seeds_usa.txt
    GAME_CONFIG game.toml widescreen_hooks_usa.toml
    WIDESCREEN_OPTIONS mods/widescreen_options.toml
    SOURCES *.c INCLUDE .
    DEFINITIONS MM1_PROFILE_USA=1)
