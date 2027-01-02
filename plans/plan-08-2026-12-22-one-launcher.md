# 2026-12-22 — One launcher for six games

**Status:** Done 2027-01-01, released in v0.5. Internet lobbies with the new
Controls and Ready buttons still need a test by hand. Goals 1-7 were reworked
2027-01-01 from the developer's answers. Split from plan 5 (goals 3 and 6). The
online fixes (goals 8-12) were done first (PR #58, 2026-12-30).

Each port has its own recomp-ui launcher: ROM picker, mods, controls and
settings for one game. MMMulti needs one launcher that picks the game first,
then shows that game's ROM, mods and settings, and that applies MMMulti's
own defaults.

## Goals

The developer reworked goals 1, 3, 4, 5 and 6 and added 13 and 14 on
2027-01-01. Numbers are kept, because other documents use them.

| # | Goal | State |
|---|---|---|
| 1 | ROM folder and game dropdown | Chunk 2, built 2027-01-01 |
| 2 | Each game checks its own ROM | Done (plan 5b) |
| 3 | Controls per player slot, set in the lobby | Chunk 3, built 2027-01-01 |
| 4 | Full-session logging for developers only | Chunk 1, built 2027-01-01 |
| 5 | One window for launcher and game | Dropped for now |
| 6 | MM1's old widescreen tests | Dropped |
| 7 | Return to the launcher from a running game | Chunk 5, built 2027-01-01 |
| 8-12 | Online lobbies | Done |
| 13 | Volume slider | Chunk 1, built 2027-01-01 |
| 14 | Ready button in lobbies | Chunk 4, built 2027-01-01 |

1. **ROM folder and game dropdown.** The main screen asks for one folder
   instead of one ROM file.
   - The folder holds the ROMs for Mega Man 1 to 6 directly; subfolders are not
     searched. Each ROM is identified by its signature and its file name.
   - A dropdown then picks the game. Everything else follows it, as it follows
     a newly picked ROM today: title, picture, mods, lobby.
   - Mods that need another game's ROM take it from the folder. Today that is
     only Mega Man 4's, for the charge and slide mods of MM1, MM2 and MM3.
2. **Per-game ROM check:** each game verifies its own ROM against DESIGN.md's
   supported ROMs. Done.
3. **Controls.**
   - Local co-op: the launcher's player 1 and player 2 controls, as now.
   - Online: each player sets their own controls in the lobby. Every player's
     row gets a Controls button between Latency and Kick. It opens a screen
     like the controller configuration, for that player's slot.
   - It starts from that computer's own controls for the same slot: player 1's
     for player 1, player 2's for player 2.
   - It replaces the co-op mod's "Online controls" option in all six games.

   Mods, save states and saves are already separate for each game.
4. **Full-session logging is for developers only.** No launcher switch and no
   logging on by default for players. The short startup log stays. The "Replay
   capture" mod still ships, but turned off; a tester can turn it on to report
   a bug.
5. **One window: dropped for now** (developer, 2027-01-01). The launcher and
   the game keep their own windows. What was found out is kept under "One
   window: what we know".
6. **MM1's widescreen test items: dropped.** Widescreen is not supported.
7. **Return to the launcher:** from a running game, the in-game menu goes back
   to the launcher without restarting the program, and any game can be
   started from there (developer, 2026-12-27). Today a game can only be
   quit; the engine returns to the launcher only after an online match.
13. **Volume slider.** A slider from 0 to 100 instead of - and +, with a text
    box beside it. The box takes only the digits 0-9 and values 0 to 100.
14. **Ready button** in LAN, Direct Join and online lobbies.
    - Players who aren't the host get a Ready button where the host has Play.
    - A player must set their controls (goal 3) once before they can be ready.
    - The host can press Play once they have set their own controls and every
      other player is ready.
    - Red text beside the button says what is missing, for example "Configure
      controls before readying up."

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
  The others are co-op fixes in MM1, MM3, MM4 and MM5 (`patches/`).
  Confirmed by hand and released in v0.4 the same day.

Both players still need the same release. The other workarounds were for
builds before v0.1:

- Both players use the same release zip: a room only admits the exact same
  `MMMulti.exe`.
- Pick the game and its mods, press Play once offline, quit and reopen
  MMMulti before going online.
- The guest sets Player 1 to None and Player 2 to their controller.
- If a local room doesn't show, use Join Direct with the host's address.

## Findings for the new goals (2027-01-01)

From reading the code; nothing below has been built.

| Goal | Finding | Effect |
|---|---|---|
| 1 | The program already knows a game by its ROM's CRC32 and switches title, picture, mods and lobby when the ROM changes. | The dropdown can drive the same switch. |
| 1 | One Mega Man 4 ROM choice already serves every game (`mods/shared-roms.txt`, PR #62). | The folder fills in that same list. |
| 1 | The developer's own ROM folder holds both Mega Man 4 (USA), which works, and (USA) (Rev 1), which doesn't. | The file name alone can't decide. |
| 3 | The launcher's controls screen edits one player row of the shared settings. Online play reads the row of the player's slot, or the one "Online controls" names. | Lobby controls need their own stored set, or they would change local co-op's. |
| 4 | Replay capture is on by default, also in the v0.1 to v0.4 zips. It records the last hour of play; the developer's `build/play/diagnostics` has reached about 1 GB. | Change the default in `nesrecomp`. A mod choice that was already saved stays as it is, so existing copies keep recording until it is turned off there. |
| 13 | The in-game menu has its own volume item, drawn by other code than the launcher's. | Two places to change. |
| 14 | Online rooms already send "ready" for each player, but each launcher sets it by itself. The launcher can hold it back, as it does when a ROM is missing. | The button can use this. |
| 14 | LAN and Direct Join rooms have no "ready" today: a guest counts as ready on joining. `recomp-net` has a newer kind of LAN room, not turned on in MMMulti, that does have it. recomp-ui already supports it (`lan_max_players`), with chat and mods. | Turn it on. It holds 2 to 4 players and can't swap two taken seats, which today's rooms can. Our own LAN fixes from PR #58 must be checked with it. |

## One window: what we know (goal 5, dropped for now)

From the code, 2027-01-01, in case it comes back:

- recomp-ui can run on a window the program owns
  (`recomp_launcher_run_on_window`). The engine would have to create that
  window first and keep it through every game.
- **Unknown:** the launcher draws with OpenGL and games draw with Direct3D 9 on
  the developer's computer. Whether one window can switch between them many
  times is untested.
- Goal 7 doesn't need it.

## Non-goals

- Linking the games together (plans 5 and 5b).
- Co-op behaviour (plans 6, 7 and 9); the launcher only shows each game's
  co-op options.
- Online play for more than two players (plan 9, up to eight). The Ready and
  Controls buttons are made per player, so they can grow with it.
- One window for the launcher and the game (goal 5).
- Widescreen, and different controls for each game.

## Design

### ROM folder (goal 1)

- **The signature decides.** A ROM with the right CRC32 is accepted under any
  file name. The name explains the rest: a file called "Mega Man 4 (USA) (Rev
  1)" that doesn't match is listed as "wrong version", not as missing.
- The dropdown lists all six games. Ones without a working ROM are greyed out
  with the reason: "not in this folder" or "wrong version".
- If two files match the same game, the first by name is used.
- The program remembers the folder and the last game. It looks through the
  folder again each time the launcher opens, and with a Rescan button.
- **Updating from v0.4:** the folder of the last ROM played is used the first
  time, so most players won't have to choose.
- If the folder has no Mega Man 4 ROM, a mod that needs it says so. The
  separate ROM buttons for mods go away, in the Mods page and in lobbies.
- In a lobby, changing the game closes the room first, as a ROM change does
  now.
- A ROM path on the command line still works; the tests use it.

### Lobby controls (goal 3)

- A player can open only their own Controls button; the other's is greyed out.
- Online controls are stored apart from the local ones, one set for each slot,
  and remembered. Until they are changed they follow the local controls.
- Moving to another slot uses that slot's set.

### Ready (goal 14)

- "Controls set" means the player opened the screen and pressed Done; changing
  something isn't required. It is needed once per room, and again after changing
  slots (developer, 2027-01-01).
- Ready can be pressed again to take it back. It also clears after a match and
  when the host changes the game or the mods.
- Messages, most important first:

| Who | Message |
|---|---|
| Any | "Your ROM folder has no Mega Man 4." (the room's game) |
| Any | "These mods need files you don't have: ..." |
| Guest | "Configure controls before readying up." |
| Host | "Waiting for another player to join." |
| Host | "Configure controls before starting." |
| Host | "Waiting for (name) to ready up." |

## Approach

One pull request for each chunk, each on top of the one before.

1. **Volume slider** (goal 13), in the launcher and the in-game menu, and
   **Replay capture off by default** (goal 4). Small and independent.
   *Built 2027-01-01.* A number above 100 is refused as it is typed, and an
   emptied box goes back to the volume from before. Copies where a player
   already saved Replay capture as on keep recording until it is turned off.
2. **ROM folder and game dropdown** (goal 1).
   *Built 2027-01-01.* The folder and the last game are kept in `roms.cfg`. One
   addition to the design: a Mega Man 4 ROM chosen before this keeps working
   from where it is, so nobody's charge mod is turned off by updating.
3. **Lobby controls** (goal 3), and "Online controls" removed from all six
   co-op mods. Saved choices for it are ignored.
   *Built 2027-01-01.* The quick weapon buttons are part of a slot's set too.
   Moving to another slot while the page is open saves it and returns to the
   lobby.
4. **Ready button** (goal 14). Starts by turning on the newer LAN rooms and
   checking that nothing today's rooms do is lost.
   *Built 2027-01-01.* The newer rooms couldn't trade two taken seats, so
   MMMulti opens each room with one seat nobody sees and trades through it.
   Opening the Controls screen again also takes Ready back. After the host
   changes mods, Play waits two seconds so every guest hears of it. Internet
   lobbies use the same rules but need the lobby server, so they are tested by
   hand.
5. **Return to the launcher** (goal 7).
   *Built 2027-01-01.* In the in-game menu under System; press it twice, like
   Quit. Not offered during an online match, where Quit goes back to the lobby.
   Two older bugs came up and are fixed:
   - Mega Man 3's "Slowdown reduction" was saved as off before the game had
     started, and its saved choice was lost when another game was used last.
     Now each game's own settings are kept, with this one on by default
     (developer, 2027-01-01). Copies that saved it as off stay off until it is
     turned on in the in-game menu.
   - The second launcher in one run crashed on the first emoji it hadn't drawn
     before, for example when leaving a room after a match.

The changes are in `nesrecomp`, `recomp-ui` and the six co-op mods, so they go
in their patches.

## Open questions

None.

### Answered

- **Replay recording in releases:** shipped turned off; a tester can turn it on,
  2027-01-01.
- **How often controls must be confirmed:** once per room, and again after
  changing slots, 2027-01-01.
- **Returning to game select:** yes, 2026-12-27; goal 7.
- **Pillow for MM1's item 11:** not needed; goal 6 is dropped, 2027-01-01.
- **Shared or per-game controls:** shared by all six games; online controls
  are set for each player slot in the lobby, 2027-01-01.
- **When to do the online fixes:** first, 2026-12-29. Done.

## Affected games

All six.

## Testing

- **ROM folder:** all six ROMs; only some; an empty folder; a wrong version;
  two copies of one game; a ROM with another file name; a folder that was moved
  since. The charge mods find Mega Man 4, and the message shows without it.
- Each game started from the dropdown passes its port checks with the same
  results as before.
- Mods chosen for one game don't change another's, and are kept when
  another game is picked before playing.
- **Volume:** 0, 100, an empty box, letters, and numbers above 100, in the
  launcher and in the in-game menu.
- **Lobby controls:** host and guest, with a keyboard, with one controller and
  with two. The local controls are unchanged afterwards.
- **Replay capture:** a fresh copy records nothing; turning it on records.
- **Ready:** every message in the table, in LAN, Direct Join and online rooms;
  the host can't start early in any of them; a second match works.
- Go from a game back to the launcher and into another game, and into the same
  game again: each plays the same as from a fresh start.
- Online, with two copies on one computer, in all six games:
  - start each copy on a different game, then pick the same ROM in both: each
    sees the other's room, under the right game;
  - play a match, back out into the lobby and start another, as host and as
    guest: ROM, mods and the charge ROM are unchanged, also when chosen just
    before the first match;
  - the guest's own saved mod choices are unchanged after playing in a room
    with different ones;
  - the controller setups that fail today (goal 10) move the guest's character;
  - host and guest set different controls in the lobby, and the match starts.
- Between two computers, by hand: one online match and one local match, each
  with a return to the lobby and a second match.

## Outcome

Done 2027-01-01. The five chunks are PRs #64 to #68, merged after the developer's
hand test and released in v0.5. Goals 5 and 6 were dropped. **Still to test by
hand:** an internet lobby with the Controls and Ready buttons, and chat.
