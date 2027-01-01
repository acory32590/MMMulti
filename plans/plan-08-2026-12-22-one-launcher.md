# 2026-12-22 — One launcher for six games

**Status:** Draft, 2026-12-22. Split from plan 5 (goals 3 and 6). Starts
after plan 5b, which builds the six games into one executable. Online lobby
fixes (goals 8-12) added 2026-12-29, after the first online playtest; they are
done first, in their own pull request (developer, 2026-12-29).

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

### Online lobbies

From the first online playtest (Mega Man 3, two computers, 2026-12-29). The
causes are under "Online findings" below. All apply to all six games.

8. **The lobby follows the selected ROM.** Rooms you host, the rooms you see
   and the match itself use the game now selected on the launcher screen, also
   after changing the ROM with the launcher open. No restart or offline Play
   needed first.
9. **Returning to a lobby keeps everything.** After backing out of an online
   match into the same lobby, the game's ROM, every mod choice and the ROMs
   that mods use (such as the Mega Man 4 ROM for the charged buster) are as
   they were when the match started. Another match can start right away.
10. **A player's controller always works online.** With one controller
    connected, it plays that person's own character, whichever player it is
    set up as in the launcher.
11. **"Online controls" stays personal.** Joining a room no longer replaces the
    guest's choice with the host's.
12. **Local rooms are found on every network.** The host announces its room on
    each connected network, not only the one Windows prefers.

Plan 5b already makes the launcher's title and picture follow the selected
ROM.

## Online findings

Found 2026-12-29 in the playtest's logs and the code. "Confirmed" means the
cause was seen there, not that a fix was tried.

| Goal | Cause | State |
|---|---|---|
| 8 | `nes_host_lobby_init` stores the game's name and ROM fingerprint once, when the launcher first opens, and returns early after that. The room lists show only rooms with the same game name, so two players on the same game may not see each other. The log shows a Mega Man 3 session announced as "Mega Man 2". | Confirmed |
| 9, mods | Mod choices and mod ROMs are written to `state.toml` only by Play for an offline game. Returning from a match loads that file again, so everything chosen since then is lost: in the log, co-op, Proto Man and the charge all had to be turned on again. | Confirmed |
| 9, game ROM | Reported by the developer. The host's logs show the right game after each return, so it still has to be reproduced, on the guest and with a ROM changed since the last offline Play (`rom.cfg` also seems to be written only then). | To reproduce |
| 10 | An online guest uses player 2's controls. `cyc_input_assign` gives the only controller to player 1 when player 1 is Keyboard (the default) and player 2's controller isn't picked by name, or when both name the same one. | Confirmed in the code; the tester's settings weren't seen |
| 11 | `online-input` is an ordinary co-op option, so it is part of the mod set that a guest takes over from the host. | Confirmed in the code |
| 12 | The announcement goes to 255.255.255.255 from one socket, which Windows sends on the network with the lowest metric. On the developer's computer that is Radmin VPN, not the home network. | Likely; not captured |

### Results (2026-12-29)

The fixes were merged 2026-12-30 (PR #58). Two local copies of
the program played two matches in a row in each of the six games, starting on
different games.

- **Goals 8 and 10-12** work. For 12, the old build sent 1 announcement on the
  home network in about 12 seconds, the new one 12. Radmin VPN's addresses
  aren't private ones, so rooms aren't announced there: use Join Direct.
- **Goal 9, mods:** works. Two more causes turned up:
  - back in the lobby, a guest never took over the host's mods again, so a
    second match didn't start when their mods differed;
  - after changing games in the launcher, MM1 and MM2 matches could be refused,
    because the two programs stored their state in a different order.
- **Goal 9, game ROM:** not reproduced. The ROM was kept in every run, also on
  the old build. The old lobby kept showing the first game's name, which may
  be what was seen.
- **Tested between two real computers, 2026-12-30** (v0.1, over the internet):
  all of the above works. Player 2 saw only 10-20 pictures a second in MM4,
  while MM2 was fine. Cause: with VSync on, the window skips pictures when a
  game runs late, and online the player who is ahead can't catch up. Online
  matches now run without VSync; `tools/online_pace_check.py` checks it.
  Confirmed between the two computers the same day (v0.2).
- **v0.3 hand test, 2026-12-31** (all six games, two copies on one PC): eight
  findings, all fixed in one PR. Two are the launcher's: one Mega Man 4 ROM
  choice now serves every game's mods, and a room's Mods window can ask for it.
  The others are co-op fixes in MM1, MM3, MM4 and MM5 (`patches/`). To be
  confirmed by hand.

Both players still need the same release. The other workarounds were for
builds before v0.1:

- Both players use the same release zip: a room only admits the exact same
  `MMMulti.exe`.
- Pick the game and its mods, press Play once offline, quit and reopen
  MMMulti before going online.
- The guest sets Player 1 to None and Player 2 to their controller.
- If a local room doesn't show, use Join Direct with the host's address.

## Non-goals

- Linking the games together (plans 5 and 5b).
- Co-op behaviour (plans 6, 7 and 9); the launcher only shows each game's
  co-op options.
- Online play for more than two players (plan 9).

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
5. Online lobbies (goals 8-12). These don't depend on the game-select screen,
   so they are a chunk of their own (open question 4):
   - reproduce goal 9's lost game ROM first;
   - update the lobby's game name and ROM fingerprint when the ROM changes. If
     the player is in a room at that moment, leave or close it first, so a room
     never changes game under the other player;
   - save the game's ROM and the player's own mod choices before an online
     match starts. A guest's file must never take the host's borrowed choices;
   - online, read the controller for this computer's player instead of player
     2's row, and leave `online-input` out of the shared mod set;
   - announce local rooms on each network's own broadcast address.
   The changes are in `nesrecomp` and `recomp-ui`, so they go in their patches.

## Open questions

1. **Returning to game select:** answered yes, 2026-12-27; now goal 7.
2. **Pillow for MM1's item 11:** it needs the Python package Pillow, not
   installed (decided 2026-12-22 to leave it). *Options:* install it when
   this plan reaches item 11, or drop item 11 since widescreen is off by
   default. Your call then.
3. **Shared or per-game controls:** one controller mapping for all six
   games, with per-game overrides, or fully separate? *Recommendation:*
   shared with overrides: the six games use the same buttons.
4. **When to do the online fixes:** answered, 2026-12-29: first, as their own
   PR.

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
- Online, with two copies on one computer, in all six games:
  - start each copy on a different game, then pick the same ROM in both: each
    sees the other's room, under the right game;
  - play a match, back out into the lobby and start another, as host and as
    guest: ROM, mods and the charge ROM are unchanged, also when chosen just
    before the first match;
  - the guest's own saved mod choices are unchanged after playing in a room
    with different ones;
  - the controller setups that fail today (goal 10) move the guest's character;
  - host and guest keep different "Online controls" choices, and the match
    starts.
- Between two computers, by hand: one online match and one local match, each
  with a return to the lobby and a second match.

## Outcome

(Filled in afterwards.)
