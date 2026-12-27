# 2026-12-15 — Upstream survey and MM2 build spike

**Status:** Done, 2026-12-21. Tasks 1, 2, 3, 5 and 7 are done; task 9 is
dropped. The unfinished work moved to four new plans:

| Unfinished work here | Moved to |
|----------------------|----------|
| Task 8: confirm one nesrecomp version by rebuilding the five ports | `plans/plan-02-2026-12-21-port-builds.md` |
| Task 4: disassemblies for MM1 and MM3–MM6; task 5's RAM-symbol gap | `plans/plan-03-2026-12-21-disassemblies-and-symbols.md` |
| Task 6: MM5 comparison and launcher, widened to all six games | `plans/plan-04-2026-12-21-coop-and-launcher-survey.md` |
| Task 10: integration details and the DESIGN.md roadmap | `plans/plan-05-2026-12-21-integration-design.md` |

See [Findings](#findings).

Covers phases 0–2 of the coop-anything workflow (triage, research, workspace)
and gathers what phase 4 (choose) needs: how six separate upstream ports become
one MMMulti binary with 4-player co-op.

## Goals

1. **Build and run one port.** Build
   [MegaMan2NESRecomp](https://github.com/mstan/MegaMan2NESRecomp) from source
   with our MM2 dump, and play it solo and in local 2-player co-op.
2. **Confirm ROM identity for all six games.** Check that each upstream port
   and each disassembly targets the exact dumps in DESIGN.md section 2.
3. **Prove the symbol pipeline.** Generate MM2's `symbols.sym` ourselves from
   the plasticsmoke MIT disassembly with nesrecomp's
   `build_symbols_from_lbl.py`.
4. **Survey upstream code.** Record how co-op, netplay, save states, logging and
   display scaling work, and where they assume two players.
5. **Detail the integration approach** for one binary: approach A, six title
   modules on one shared nesrecomp (see Open questions).

## Non-goals

- Writing MMMulti runtime code or a launcher.
- Changing any upstream repository (forks and upstream PRs come later).
  Playtest fixes to MM2 are kept as local patches in `patches/mm2/`, against
  the commits pinned in `upstream.toml`; they are MMMulti's own and are not
  sent upstream.
- Building all six ports. Only MM2 is built; the other five are checked by
  reading their code and configuration.

## Upstream ports

Commits read on 2026-12-15:

| Port | Version | Commit | nesrecomp pin | ROM match with our dump |
|------|---------|--------|---------------|-------------------------|
| [MegaMan1NESRecomp](https://github.com/mstan/MegaMan1NESRecomp) | v0.3.0 | `5fabffc085` | `3bf283f` | **yes** (`6EE4BB0A`) |
| [MegaMan2NESRecomp](https://github.com/mstan/MegaMan2NESRecomp) | v1.0.2 | `dd29adc91e` | `5f75fee` | **yes** (`0FCFC04D`) |
| [Megaman3NESRecomp](https://github.com/mstan/Megaman3NESRecomp) | v0.2.1 preview | `249b9963cf` | `3bf283f` | **yes** (`603AAA57`) |
| [MegaMan4NESRecomp](https://github.com/mstan/MegaMan4NESRecomp) | v0.3.0 | `6f048a6627` | `3bf283f` | **yes**, with the original USA dump (`2BC67AA8`); Rev 1 (`18A2E74F`) is not accepted |
| [MegaMan5NESRecomp](https://github.com/mstan/MegaMan5NESRecomp) | v0.3.0 | `8ae23be308` | `3bf283f` | **yes** (`3EDCF7E8`) |
| [MegaMan6NESRecomp](https://github.com/mstan/MegaMan6NESRecomp) | v0.3.0 | `439c8e1fbf` | `3bf283f` | **yes** (`988798A8`) |

CRC32s are of the headerless PRG+CHR data. Each port's mod package manifests
(`mods/preloaded/packages/*/manifest.toml`, `rom_crc32`) name its expected
dump; MM3 also checks it in `CMakeLists.txt` (`--crc 603AAA57`).

## Workspace

**Toolchain** (installed 2026-12-15):

| Tool | Version | How |
|------|---------|-----|
| Visual Studio 2022 Build Tools (MSVC, C++ workload) | 17.14.47 | winget, `Microsoft.VisualStudio.2022.BuildTools` |
| CMake | 4.4.4 | winget, `Kitware.CMake` |
| Ninja | bundled with the Build Tools | — |
| Python | 3.13.17 | winget, `Python.Python.3.13`; at `C:\Program Files\Python313` (`python` on PATH is still the Microsoft Store placeholder in existing shells) |
| cc65 (`ca65`, `ld65`) | source commit `0264732` (2026-12-03) | built from [cc65/cc65](https://github.com/cc65/cc65) with MSBuild, toolset v143. The official Windows build is an unversioned SourceForge snapshot with no published hash, so it was not used. |
| git | already installed | — |

**Folders** (gitignored): `ports/` holds the six ports (MM2 with submodules,
the rest shallow and without submodules); `disasm/` holds the MM2 disassembly
and the cc65 source.

## Findings

### Task 1: toolchain

Done; see Workspace. Notes for repeating it:
- cc65's Visual Studio projects target toolset v142 (VS 2019). Build with
  `/p:PlatformToolset=v143`, through `src/cc65.sln` with targets
  `common;ca65;ld65` (building `ca65.vcxproj` alone fails to link `common.lib`).
- The ports build inside a VS developer shell (`Enter-VsDevShell`), with
  Python 3.13 and CMake prepended to PATH.

### Task 2: MM2 build

Builds cleanly following its README:
`cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DNESRECOMP_ROM=<dump>`
then `cmake --build build`.
- 278 build steps in 1.4 minutes, 0 errors, 22 warnings (mostly C5287 and
  C4456), producing `MegaMan2Recomp.exe`. A harmless "vswhere.exe is not
  recognized" message appears at configure time.
- The ROM is read from `base roms/`; it is not copied into the port.
- The build downloads libjuice v1.7.2 (netplay) during configure, pinned by
  SHA-256 in `nesrecomp/lib/recomp-net/CMakeLists.txt`.
- The default build is a **player build**. The QA route tool needs the event
  ring, so a second build in `build-dev/` adds `-DNESRECOMP_DEBUG_RINGS=ON`.

### Task 3: MM2 play check (automated part)

Run with the port's own headless QA routes (`tools/qa_route.py`), which play a
scripted input schedule natively and again interpreter-only, and compare every
frame. This follows coop-anything's "test with bots" rule. Human play
sessions followed; see [Task 3: human playtests](#task-3-human-playtests).

| Run | Frames | Native code | Result |
|-----|--------|-------------|--------|
| `play_start.route` (solo, from power-on) | 700 | 100%, 0 interpreted ROM cycles | parity with the interpreter on every frame |
| `coop_pair.route` with `--coop on --protoman on`, plus `--slide on --charge on` using our original MM4 dump | 2,061 | 100%, 0 interpreted ROM cycles | parity on every frame; 4 save states written and reloaded; 0 failed isolated calls |

- The presented picture (`--present-out` from the `coop_charge` save state)
  shows Mega Man and Proto Man on screen together, two stacked health bars,
  and Proto Man charging with MM4's charge glow. The MM4 slide/charge
  backport accepts our original MM4 dump.
- **Widescreen** can be fully turned off: `--widescreen off` presents the
  original 256-pixel-wide picture; `fit` widens it to 426 pixels. Black side
  bars in a real resized window are **unknown** (headless capture only).
- **Save states** work in co-op (the route saved four mid-action states, and
  the presentation runs loaded one). nesrecomp also has a save-state browser
  (F7) and rewind (F8) in desktop builds (README); not tried here.
- **Logging** is on by default but covers **startup only**. The player build
  writes `diagnostics/nesrecomp-<time>-<pid>-<n>.log` beside the exe (or
  `%LOCALAPPDATA%\NESRecomp\diagnostics`), with build version, Windows
  version, CPU, display adapters, startup phases and enabled mods. The log
  then ends with "diagnostics stopped": full-session logging is the opt-in
  developer feature `nesrecomp.developer.diagnostics`
  (`runner/cyc/cyc_diagnostics.c`, `cyc_diagnostics_sync`). MMMulti's goal is
  logging on by default, so this default must change.
- Logs contain local paths and the PC's hardware list (the README warns users
  to review them before sharing).

### Task 3: human playtests

Five sessions, 2026-12-16 to 2026-12-21, by the developer and a second
player, with two real controllers:

| Session | What was played | Result |
|---------|-----------------|--------|
| 1–2 (before 12-19) | co-op, early stages and Wood Man | found pit, aspect-ratio, room-transition and ladder bugs |
| 3 (12-19) | co-op, all of MM2 start to finish, widescreen off | finished; found the respawn, transition and jump-ceiling bugs |
| 4 (12-21) | solo, Metal Man start to finish | cleared; F7 save-state browser and F8 rewind work; fullscreen black bars right with widescreen off; transitions fine with widescreen on; found the slide-charge bug |
| 5 (12-21) | co-op, Wood Man | F7 and F8 work in co-op; respawn on and off both correct; a pit death with a living partner is correct; fast-forward blocked in co-op and working solo; new Gameplay menu order right; slide keeps a held charge |

Every bug found is fixed. The fixes, and the replay checks run on each, are
listed in `patches/mm2/README.md`. Proto Man, Slide and Charged Mega Buster
are no longer marked experimental, after the full playthrough. Moving left
into a room cannot happen in MM2 (its leftward exit mask is `$00`), so it was
not tested.

Replays of these sessions are kept locally in numbered
`build/diagnostics_backup/` folders. They contain ROM data and are never
committed.

### Task 4: ROM identity and licenses

- **Ports:** all six match our dumps (table above), once MM4 uses the
  original USA release. The developer supplied that dump on 2026-12-15:
  headerless CRC32 `2BC67AA8`, SHA-1 `673a888c468abe33fb0b3f063c6837dd21d5d32b`,
  exactly as MM2's `docs/BACKPORTS.md` and `src/mm2_bp_donor.c` require.
  DESIGN.md's ROM table now lists this dump instead of Rev 1.
- **Disassemblies:** plasticsmoke MM2 rebuilds our MM2 dump byte-for-byte
  (task 5). The other disassemblies only document full-file checksums, which
  include their own iNES header, so they can't be compared without building
  them. **Unknown** until each is built.
- **Licenses:** all six ports use PolyForm Noncommercial 1.0.0 with a
  `PERMISSIONS.md` (Copyright 2026 Matthew Stanley), the same terms as
  nesrecomp and MMMulti. The preloaded mod packages declare `license = "MIT"`
  in their manifests.

### Task 5: symbol pipeline

Done for MM2 with
[plasticsmoke/megaman2-disassembly-ca65](https://github.com/plasticsmoke/megaman2-disassembly-ca65)
at `da9b91ae17`:
1. Assemble each source with `ca65 -g -I .` and link with
   `ld65 -C cfg/nes.cfg -Ln mm2.lbl --dbgfile mm2.dbg`. Without `-g` the
   label file is empty. GNU Make isn't installed, so the Makefile's steps
   were run directly.
2. The built ROM's file CRC32 is `A9BD44BC`, as the disassembly documents.
   Its PRG+CHR data is **byte-identical to our MM2 dump**; only the 16-byte
   header differs (byte 7).
3. `build_symbols_from_lbl.py` read 3,582 labels and wrote **3,115 unique
   symbols** (3,111 `func`, 4 `ram`) with **259 address collisions**
   (same address in different banks; the longest name wins).

**Gap:** only 4 RAM symbols come through, because RAM names are constant
equates, not labels. The disassembly has 215 of them (65 in `include/ram.inc`,
150 in `include/zeropage.inc`). nesrecomp solved the same gap for Super Mario
Bros. with a game-specific importer (`tools/ingest_smbdis.py`); MMMulti will
need an equivalent for the Mega Man disassemblies.

The generated `symbols.sym` stays in `disasm/` for now and is not committed.

### Task 6: code survey (MM2 done; the rest moved to `plans/plan-04-2026-12-21-coop-and-launcher-survey.md`)

- **Co-op is hard-wired for two players in the game code**, not in nesrecomp.
  In MM2's `src/mm2_coop*.c` and `src/mm2_net.c`: 67 `[2]` arrays, 34
  `seat<2` loops and 28 partner-style expressions (`1-seat`, `!seat`,
  `partner`). `docs/COOP-PLAN.md` records the object-slot contract: slot 0
  the player, slot 1 the shared boss, slots 2–15 personal weapon/effect
  pools, slots 16–31 world actors. Four players need that pool divided
  further or enlarged.
- **nesrecomp already supports up to four seats.** `CYC_INPUT_PLAYERS`
  (`runner/cyc/cyc_input.h`), `NESRECOMP_INPUT_SEATS`
  (`runner/include/logical_input.h`) and `NESRECOMP_GAME_PLAYERS`
  (`runner/src/netplay/nes_host_lobby.c`) default to 2 and accept 2–4 at
  build time. `docs/NETPLAY.md` describes 2–4-player sessions mixing local
  and online seats. MM2's co-op notes say the input path "retains logical
  seats three and four".
- **Character choice:** upstream lets P1 pick Mega Man or Proto Man and gives
  P2 the other (`player-one` option in the co-op manifest). MMMulti's "every
  player chooses" needs a per-seat choice and, when two players pick the same
  character, a way to tell them apart (the P1–P4 indicators).
- **Mod dependencies:** a manifest's `requires` list makes one feature turn
  on another; co-op already requires Proto Man
  (`requires = ["mega-man-2-usa.character.protoman/protoman"]`). Co-op can
  require "No sprite flicker" the same way.
- **No sprite flicker** (`docs/SPRITE_FLICKER.md`) is **presentation only**
  and on by default. A compositor redraws every sprite part the game wrote,
  ignoring the 64-sprite and 8-per-line limits, without changing RAM, CPU
  state or netplay. **P1–P4 indicators belong in the same compositor
  layer:** drawn there, they use no NES sprite slots and can't change
  gameplay or desync netplay. Upstream draws no per-player marker today.
- **Netplay:** recomp-net with rollback (`runner/src/netplay/`); the room
  seals the host's settings and mods before frame zero. Not traced further.
- **Save states:** nesrecomp's `runner/src/mod_savestate.c`, with
  per-mod save extensions; co-op saves require the same mods
  (`save_compatibility = "requires-same-mods"`).

### Task 7: SMB 4-player study

[SuperMarioBrosNESRecomp `docs/SIMULTANEOUS_COOP.md`](https://github.com/mstan/SuperMarioBrosNESRecomp/blob/master/docs/SIMULTANEOUS_COOP.md):
- 2, 3 or 4 players chosen in the mod's settings; seats map to ports 1–4;
  P3/P4 keyboard bindings start empty.
- Players are told apart **by palette only** (Mario red, Luigi green, Wario
  yellow/purple, Waluigi purple). The renderer captures and recolors the
  game's own metasprites, so P1–P4 labels would be new work in that same
  renderer step.
- One shared 4:3 camera; co-op excludes widescreen, as MMMulti does.
- Shared world runs once; per-player RAM fields are bound around the original
  routines (`src/game_coop.c`); addresses come from `symbols.sym` and a
  pinned disassembly.
- Save states require the same co-op mode and player count. The co-op save
  record holds 28 bytes of session state plus four fixed per-player records.
- Online co-op seals player count and rules in the session before boot.

What Mega Man co-op can reuse: the 4-seat input and netplay settings, the
session-sealing pattern, and the per-player save record layout. The
gameplay adapter itself is game-specific.

### Task 8: nesrecomp pins

`3bf283f` (2026-12-02, five ports) is an ancestor of `5f75fee` (MM2,
current master): 18 commits, 43 files, nothing in between that diverges.
Changes are packaging, diagnostics, hook binding, snapshot interpolation and
netplay readiness ("Pin the merged full-configuration lobby fix"). A single
pin at `5f75fee` or newer looks feasible; the five older ports must be
rebuilt against it to confirm.

### Task 9: upstream contact

*Dropped, 2026-12-21.* The ports' own licenses already allow MMMulti as long
as it stays free (see Open questions 3), so no separate permission is needed.
All six are PolyForm Noncommercial 1.0.0 with the same additional-permissions
statement. A release must include each license and that statement, as the
statement requires.

The MM4, MM5 and MM6 repositories carry MM2's statement word for word: it
names MegaMan2NESRecomp, not the game in that repository. Noncommercial use
is allowed by PolyForm Noncommercial alone; the statement adds only donations
and advertising.

### Task 10: integration details

Moved to `plans/plan-05-2026-12-21-integration-design.md`; not started here. Inputs gathered above: one nesrecomp pin, 4-seat build
settings, the per-game co-op code that needs 4-player rework, the RAM-symbol
importer, the logging default, and the compositor layer for P1–P4 labels.

## Tasks

1. **Toolchain.** With approval, install the tools above and record versions
   here. *Done.*
2. **MM2 build.** Clone MegaMan2NESRecomp with submodules, build it with our
   MM2 dump following its README, and record every step and problem. *Done.*
3. **MM2 play check.** Boot to the title screen, clear one stage solo, then
   enable co-op and play the same stage with two local controllers. Note:
   - where logs are written and whether logging is on by default;
   - save-state and rewind behavior;
   - whether widescreen can be fully turned off, with black bars on the sides.

   *Done: automated checks, and five human playtests (see Findings).*
4. **ROM identity.** For each of the six ports, find the expected hash or CRC
   in `game.toml` or its ROM verification code and compare it with the table
   above. Do the same for each plasticsmoke and refreshing-lemonade
   disassembly (build output or documented hashes). Also read each port's
   `LICENSE` and `PERMISSIONS.md`. *Done for ports and licenses, and for the
   MM2 disassembly. The other disassemblies moved to
   `plans/plan-03-2026-12-21-disassemblies-and-symbols.md`.*
5. **Symbol pipeline.** Assemble plasticsmoke's MM2 disassembly with
   `ld65 -Ln`, confirm it rebuilds a ROM byte-identical to our dump, convert
   the label file with `build_symbols_from_lbl.py`, and record the
   label-collision count the converter reports. *Done. The RAM-symbol gap
   (see Findings) moved to `plans/plan-03-2026-12-21-disassemblies-and-symbols.md`.*
6. **Code survey.** For MM2, plus a quick comparison with one MMC3 port (MM5):
   - **co-op:** where the player count is fixed at 2 (player arrays, HUD,
     camera, room transitions, death/respawn, and the rule that P2 gets
     whichever character P1 did not pick);
   - **player indicators:** whether upstream already draws any per-player
     marker, how extra sprites are drawn alongside the game's own (sprite
     slots, the 8-sprites-per-scanline limit and the "No sprite flicker"
     option), and how palettes are chosen, so P1–P4 labels can be added.
     Co-op will require "No sprite flicker" to be on, so also check how
     upstream ties mods together (co-op already turns on Proto Man as a
     dependency) and whether the flicker option can be forced on and locked;
   - **netplay:** how recomp-net and rollback are wired in, and the seat
     limit;
   - **save states and logging:** which parts are nesrecomp and which are
     per game;
   - **launcher:** how recomp-ui is used, and what the game-specific parts
     are.

   *MM2 done except the launcher. The MM5 comparison, widened to all six
   games, and the launcher moved to
   `plans/plan-04-2026-12-21-coop-and-launcher-survey.md`.*
7. **SMB 4-player study.** Read SuperMarioBrosNESRecomp's simultaneous co-op
   and netplay docs and code. Note what is generic nesrecomp code that Mega
   Man co-op could reuse. *Done (docs; code not read).*
8. **Pins.** Diff nesrecomp `3bf283f` against `5f75fee` and list anything a
   one-binary build would have to reconcile. *Done. Rebuilding the five
   ports against `5f75fee` to confirm moved to
   `plans/plan-02-2026-12-21-port-builds.md`.*
9. **Upstream contact.** ~~The developer messages mstan to ask permission
   (see Open questions 3) and records the reply.~~ *Dropped: the licenses
   already cover a free release (see Findings).*
10. **Integration details.** Approach A is chosen. Write up what it takes
    with evidence: which nesrecomp version to pin, how per-game code is
    brought in from the ports, and what the 4-player roster and P1–P4
    indicators (Open questions 2) need. Then update DESIGN.md's roadmap.
    *Moved to `plans/plan-05-2026-12-21-integration-design.md`.*

## Open questions

1. **How do six ports become one binary?** Options:
   - **A.** Six title modules linked against one shared nesrecomp, with
     per-game code taken from the upstream ports (submodules or vendored).
   - **B.** Contribute a multi-title launcher and 4-player co-op upstream,
     and build MMMulti on top.
   - **C.** A full fork of all six ports.

   *Developer answer:* **A.** Six title modules on one shared nesrecomp.
2. **Who is player 3 and 4?** Upstream uses Mega Man and Proto Man. Options
   include palette-swapped Mega Man, Bass, or Roll, per game.
   *Developer answer:* Every player, 1 through 4, chooses Mega Man or Proto
   Man. Each player shows an indicator so players can tell who is who: a
   "P1"–"P4" label above the character's head with an arrow pointing down at
   them, drawn in the style of NES Mega Man pixel art.
3. **Do we contact mstan before building anything?**
   *Developer answer:* The developer messages mstan to ask permission.
   **MMMulti is not released publicly until permission is granted.** Record
   the reply here.
   *Update, 2026-12-21:* No longer needed. The licenses allow a free,
   noncommercial release, and MMMulti is free (DESIGN.md section 3, Licensing). Task 9
   is dropped.
4. **Which C compiler?** MSVC matches nesrecomp's primary platform; another
   compiler would be less tested.
   *Developer answer:* Yes, MSVC.
5. **Logging scope.** Upstream logs startup by default and the full session
   only when a developer option is on. Should MMMulti's default-on logging
   cover the whole session (larger files, more useful reports)?
   *Developer answer:* The whole play session. MMMulti turns on upstream's
   full-session diagnostics by default; the launcher toggle still turns
   logging off.

## Affected games

All six for ROM identity (task 4). MM2 for the build, play check and symbol
pipeline. MM5 for the MMC3 code comparison.

## Testing

This plan produces findings, not code. Each claim it records needs a check
that actually ran: a build log, a screenshot, a hash, or a file and line
reference. Anything not checked is written as **unknown**.

## Deploy

None for this plan. A release must stay free of charge and ship each
upstream license and additional-permissions statement.

## Risks

- **Upstream moves fast.** All six repos were pushed in December 2026;
  findings can go stale within weeks. Commit SHAs are recorded above.
- **Different nesrecomp pins:** low risk; the older pin is an ancestor of the
  newer one (task 8), but the five ports haven't been rebuilt against it.
- **ROM revision:** resolved for all six by using the original USA MM4 dump.
- **4-player co-op is per-game work.** Each port's co-op code assumes two
  players throughout (task 6), and there are six of them.
- **Licenses.** nesrecomp and all six ports are PolyForm Noncommercial with
  the same additional permissions. refreshing-lemonade has no license.
  Nothing from upstream is copied into MMMulti during this survey.

## Outcome

Partial, 2026-12-15:
- The upstream base works on this PC: MM2 builds with MSVC and runs solo and
  in 2-player co-op with full native coverage and interpreter parity.
- All six ports accept our dumps (with the original USA MM4).
- The symbol pipeline works from our own build of an MIT disassembly, with a
  known RAM-symbol gap.
- 4 players is supported by nesrecomp but not by the Mega Man ports' co-op
  code; that rework, plus P1–P4 indicators in the compositor, is the core
  new work.

Update, 2026-12-21: human playtests are done. MM2 has been played start to
finish in co-op and a stage cleared solo, and every bug found is fixed in a
local patch (`patches/mm2/`, pinned in `upstream.toml`).

Closed, 2026-12-21: the remaining work moved to four plans (see Status).
Task 9 is dropped.
