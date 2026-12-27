# 2026-12-22 — One launcher for six games

**Status:** Draft, 2026-12-22. Split from plan 5 (goals 3 and 6). Starts
after plan 5b, which builds the six games into one executable.

Each port has its own recomp-ui launcher: ROM picker, mods, controls and
settings for one game. MMMulti needs one launcher that picks the game first,
then shows that game's ROM, mods and settings, and that applies MMMulti's
own defaults.

## Goals

1. **Game select:** pick MM1–MM6, with each game's ROM status shown
   (found and verified, missing, wrong ROM).
2. **Per-game ROM check:** each game verifies its own ROM, as the ports do
   now, against DESIGN.md's supported ROMs (section 2).
3. **Per-game mods and settings,** kept apart so one game's choices don't
   leak into another's: mod list, controls, view and co-op options, save
   states and save files.
4. **MMMulti defaults that differ from upstream:**
   - full-session logging on by default, with a launcher toggle (DESIGN.md
     "Logging"); each log records build, game, ROM hash, settings and mods;
   - no widescreen (done 2026-12-27, plan 6: the mod is not on the Mods page).
5. **Use what recomp-ui `cd56e05` adds** (plan 4, goal 3): the launcher on a
   window the program owns (`recomp_launcher_run_on_window`), so the
   program keeps one window from game select into gameplay and back; the
   shared save-state browser; online lobbies that keep the whole mod list.
6. **Settle MM1's widescreen and settings test items** (PLANS.md): 6
   (`protoman/validate`, Proto Man in widescreen Fit), 7
   (`widescreen/validate`, expects widescreen on by default), 8
   (`widescreen/validate_window`, save states across mod settings) and 11
   (`widescreen/validate_rendering`, needs Pillow). Widescreen is no longer
   supported (DESIGN.md, Non-goals), so the widescreen parts can likely be
   dropped.
7. **Return to game select:** from a running game, the in-game menu goes back
   to game select without restarting the program, and any game can be
   started from there (developer, 2026-12-27). Today a game can only be
   quit; the engine returns to the launcher only after an online match.

Plan 5b already makes the launcher's title and picture follow the selected
ROM.

## Non-goals

- Linking the games together (plans 5 and 5b).
- Co-op behaviour (plans 6, 7 and 9); the launcher only shows each game's
  co-op options.

## Approach

1. From plan 5's design, list what each game's launcher declares today
   (`RecompLauncherCGameInfo`, mod manifests, settings keys) and where
   they would collide in one program.
2. Design the game-select screen and the per-game settings layout, then the
   switch from game select to a game and back, on one window.
3. Apply the defaults (goal 4) and work out what each changes in each game:
   MM1's item 7 expects widescreen on, so its test changes with the
   default.
4. Write the implementation steps; build it on top of plan 5b's program.

## Open questions

1. **Returning to game select:** answered yes, 2026-12-27; now goal 7.
2. **Pillow for MM1's item 11:** it needs the Python package Pillow, not
   installed (decided 2026-12-22 to leave it). *Options:* install it when
   this plan reaches item 11, or drop item 11 since widescreen is off by
   default. Your call then.
3. **Shared or per-game controls:** one controller mapping for all six
   games, with per-game overrides, or fully separate? *Recommendation:*
   shared with overrides: the six games use the same buttons.

## Affected games

All six.

## Testing

- Each game starts from game select and passes its port checks with the
  same results as plan 5b's program.
- Settings and mods chosen for one game don't change another's.
- Go from a game back to game select and into another game, and into the same
  game again: each plays the same as from a fresh start.
- A fresh install starts with logging on; a session log
  holds the fields listed in goal 4.

## Outcome

(Filled in afterwards.)
