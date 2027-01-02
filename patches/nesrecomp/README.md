# nesrecomp changes

MMMulti's changes to [nesrecomp](https://github.com/mstan/nesrecomp) at
`5f75feebe70be032e3f6f6a9c5824dbf70c65560`. They are MMMulti's own and are
not sent upstream. Apply them in this order:

| Patch | Adds | Used by |
|-------|------|---------|
| `mm2-coop.patch` | An `order` field for mod features, and a way for a game to block fast-forward (`patches/mm2/README.md`) | the combined program and MM2's separate build |
| `titles.patch` | Several different games in one program, picture writes in private calls, and a co-op message (below) | the combined program |
| `recomp-net.patch` | LAN rooms of eight, and players leaving during a match; for the `lib/recomp-net` submodule | the combined program |

## titles.patch

A *title* is one game in the program; the ROM selects it. The interface and
the rules are in `runner/cyc/cyc_titles.h`. In short:

- **Held registrations:** each game's sources are compiled with
  `cyc_title_defer.h`, so its mod hooks, save-state sections and options are
  registered when it is selected, not before `main`.
- **Switching:** the old title's reset callbacks run, then its registrations
  are removed. The engine's own stay, except its background picture record,
  which registers again when used: kept, it made saved states depend on which
  games ran before, and online matches in MM1 and MM2 were refused.
- **Startup check:** if a game registered anything on its own, the program
  stops and names it.
- **Folders:** `mods/<title>/` and `saves/<title>/`.
- **Launcher:** shows the selected ROM's game name and box art; needs
  `patches/recomp-ui/rom-card.patch`.
- **`--then`:** plays several games in one process, for
  `tools/one_process_check.py`.

The titles code is built only with `NESRECOMP_CYC_TITLES` on. Without it the engine
behaves as before, so the ports' separate builds can use the same clone.
MSVC only so far.

**Picture writes in private calls:** a mod can run a game routine on a copy of
the machine (`cyc_mod_isolate_begin`). No picture clock runs there, so an
address written to `$2006` never took effect and the routine's picture went to
the wrong place. It now takes effect at once. MM6's split-view menu needs this
(`patches/mm6/README.md`).

**Co-op message:** `runner/include/coop_cue.h` draws "JOIN MEGA MAN" or
"JOIN PROTO MAN" at the bottom of the picture while a player waits in a
teleporter. MM1 and MM3 to MM6 use it; MM2 has its own, which it copies.

**One ROM choice for every game's mods** (2026-12-31): the Mega Man 4 ROM picked
for the charge or slide mod in one game also serves the others. The choice is
kept in `mods/shared-roms.txt` (the ROM's SHA-1 and its path), and is checked
again before use. A game's own verified choice always comes first.

**Replay capture off by default** (2027-01-01): a program can set
`NESRECOMP_CYC_REPLAY_DEFAULT` to false, as MMMulti's `CMakeLists.txt` does.
Players turn the mod on to record a bug. The engine's own default stays on.

**ROM folder** (plan 8, 2027-01-01): `cyc_title_library.c` looks through one
folder for the titles' ROMs, by CRC32, and remembers the folder and the last
game in `roms.cfg` beside `config.ini`. Mods take their Mega Man 4 ROM from it
before one chosen earlier. Picking another game first saves the mod choices made
for the one before. Check: `tools/rom_folder_check.py`.

**Online play** (plan 8):

- The lobby follows the selected ROM (`nes_host_lobby_rom_changed`).
- Starting an online match saves the player's own mod choices, never the ones
  taken over from the host, so they are still there back in the lobby.
- **Lobby controls** (2027-01-01): each room slot has its own controls
  (`CycOnlineControls`), set with the Controls button in the lobby and kept in
  `config.ini` as `OnlineN...`. Until changed, a slot uses the local player with
  the same number. They replace the co-op mods' "Online controls" option.
- **Ready button** (2027-01-01): `nes_host_lobby_init` turns it and the newer
  LAN rooms on; the code is in `recomp-ui`.
- **Return to launcher** (2027-01-01): a System item in the in-game menu ends the
  game and opens the launcher again in the same program (TCP command
  `launcher`). `cyc_title_session_end` also resets the engine settings that
  mods change, and the next game starts its own in-between-picture thread.
- **Each game's own settings** (2027-01-01): `config.ini`'s `[Game]` keys of games
  that aren't running are written back as they were, and a game gets its own
  when it is selected.
- One person plays on each computer, so their controller always moves their
  character, whichever player it is set up as (`cyc_input_eval_online`).
- No VSync in online matches. With it, a player whose game ran slightly ahead of
  the other's stayed "late" for the whole match, and the window then skipped
  most pictures: 9 to 20 a second instead of 60. MM2 wasn't affected with its
  High Refresh Rate mod on, which turns VSync off.

## Up to eight players

Plan 9, 2027-01-01. Who plays is one record, `g_nes_seats` in
`runner/include/logical_input.h`: a bit per seat that has a player, a bit for the
ones who play Proto Man, and a bit for the ones who left. Everything reads it.

- **Offline:** every player with a device takes part when a game starts; with
  fewer than two, players 1 and 2. Players 3 to 8 have no device by default.
  `config.ini` keeps each player's character (`PlayerNCharacter`).
- **Online:** each player's computer sends its room seat and character with its
  capabilities, and the host's start message seals the list, so all computers agree
  on it. The room's host is always session slot 0, whatever seat they took.
- **Drawing shared by the games:** `runner/include/coop_cue.h` has the places of the
  health and weapon bars for two, four and eight players, the "P1" to "P8" labels
  with their arrow, and the "WAIT FOR P3" hint. `cyc_interpolation_underlay_begin`
  puts a fixed layer between the background and the sprites.
- **`NES_NET_SHOT_PATH`** with `NES_NET_SHOT_TICK` saves one picture of an online
  match, for `tools/online_players_check.py`.
- **`--players mpmp`:** one letter per seat, `m`, `p` or `-`. Checks use it, and
  replay recordings store it.
- **Rollback images** hold eight seats' buttons and who left. **Replay
  recordings** are version 3 with eight seats; `replay_diagnostic.py` still reads
  versions 1 and 2. Old save states load as before.
- **A player leaving** an online match of three or more doesn't end it. The host
  picks the frame from which that player is gone (`rnet_session_seat_leave`), the
  rollback driver stops waiting for them (`rnet_rb_driver_seat_left`), and games see
  `g_nes_seats.left` on the same frame on every computer. Five seconds of silence
  count as leaving. The match ends when the host leaves or one player remains, and
  always with the relay server. Offline, `--player-left FRAME:PLAYER` does the same.
- **Characters** (2027-01-02): `PlayerNCharacter` and `OnlineCharacter` in
  `config.ini` (`auto`, `megaman`, `protoman`), set in the launcher. The program
  draws the pictures itself: `cyc_title_character_icon`, in
  `games/characters.c`. In LAN rooms, `rnet_lan_room_set_character` takes
  nobody's Ready back.
- **LAN rooms** hold eight players. One seat more stays hidden, as before: two
  taken seats trade through it.
- **More processor time for a game:** `cyc_set_extra_scanlines` takes up to 786
  lines a frame (was 262). Mega Man 6 needs it with five or more players.
- **Online players drifting apart** (2027-01-02), found by making every copy guess
  wrong on purpose. Two causes, both fixed:
  - The rollback driver corrects one wrong guess at a time. While one
    correction waited, the game could run so far that the next one was no longer
    possible, and it was dropped. Now the game waits for the correction, two
    seconds at most (`rb_owed_guard` in `rnet_rb_driver.c`).
  - The captured background picture (`cyc.background`, Mega Man 3 to 6)
    counted as part of the game's state. Replayed frames aren't drawn, so the picture
    differed and a good correction was refused. It is a presentation record now.
- **`--replay-test EVERY:LENGTH[:DIR]`** goes back and replays frames all the
  time, offline. `tools/replay_check.py` uses it to compare every saved part
  with a run that never went back.

## Refresh a patch

`recomp-net.patch` is `git -C nesrecomp/lib/recomp-net diff`. `titles.patch` is
the clone's other changes on top of `mm2-coop.patch`. After
editing the clone, in Git Bash from the MMMulti folder:

```sh
export GIT_INDEX_FILE=$(mktemp -u)
git -C nesrecomp read-tree HEAD
git -C nesrecomp apply --cached "$PWD/patches/nesrecomp/mm2-coop.patch"
base=$(git -C nesrecomp write-tree)
git -C nesrecomp add -u -- . ":!lib/recomp-net"
git -C nesrecomp add runner/cyc/cyc_title* runner/include/coop_cue.h
git -C nesrecomp diff --cached $base > patches/nesrecomp/titles.patch
unset GIT_INDEX_FILE
```

Then run `python tools/check_pins.py`.
