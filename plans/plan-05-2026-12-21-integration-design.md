# 2026-12-21 — One program: six games in one executable

**Status:** Done, 2026-12-22; see "Design" at the end. It is built in plan 5b (`plans/plan-05b-2026-12-22-build-one-program.md`). The local prototype runs all six games in one
executable ("Prototype findings, 2026-12-22").

Moved here from `plans/plan-01-2026-12-15-upstream-survey.md`, task 10. Approach A is
decided: six title modules linked against one shared nesrecomp, with per-game
code taken from the upstream ports.

This plan covers the program itself: versions, bringing in each game's code,
linking six games into one executable and choosing the game at startup. The
rest of the original plan 5 is now its own plan:

| Plan | Covers | Needs |
|------|--------|-------|
| 5 (this) | One executable for six games | — |
| 5b [Build the one program](plan-05b-2026-12-22-build-one-program.md) | Implements this plan's design | 5 |
| 6 [Co-op rules in every game](plan-06-2026-12-22-coop-rules-in-every-game.md) | The three missing fixes in MM1 and MM3–MM6 | — |
| 7 [Open co-op checks](plan-07-2026-12-22-coop-open-checks.md) | Plan 4's unknown cells, MM1 test item 4 | — |
| 8 [One launcher](plan-08-2026-12-22-one-launcher.md) | Game select, ROM checks, mods, settings and defaults | 5 |
| 9 [Eight-player co-op design](plan-09-2026-12-22-eight-player-coop.md) (four players until 2027-01-01) | Roster, seats, netplay, player labels, order of work | 5, 6 |

**Starting point (2026-12-22).** Plans 2, 2b, 3 and 4 are done:

- **nesrecomp:** all six ports build and pass their checks on `5f75fee`
  (plan 2). MM2 already uses it, and `patches/mm2/nesrecomp.patch` applies
  to it cleanly.
- **recomp-ui:** the five other ports build and pass identically on MM2's
  `cd56e05` plus `patches/mm2/recomp-ui.patch` (plan 4, goal 3).
- **Symbols:** verified disassemblies and `symbols.sym` exist for all six;
  use ours for MM1–MM5 and the port's own names for MM6 (plan 3).
- **Game code today:** each port is a gitignored clone in `ports/`, pinned
  in `upstream.toml`, with MMMulti's changes as patch files in `patches/`
  and checked by `tools/check_pins.py`. There are no git submodules.

## Goals

1. **One nesrecomp and one recomp-ui version** for all six games, and how
   they are pinned and patched: nesrecomp `5f75fee` plus MM2's patch, and
   recomp-ui `cd56e05` (or newer) plus MM2's patch (plans 2 and 4).
2. **How each game's code comes in** from its port (open question 2), and
   where MMMulti's own code lives (DESIGN.md's proposed layout has `src/`,
   `games/mm1/`…`games/mm6/`, `framework/` and `launcher/`, written before
   approach A; the design replaces it).
3. **Six games in one executable,** with the game chosen at startup. What
   exists to build on:
   - nesrecomp can already put several compiled programs in one executable:
     `nesrecomp_add_cycle_image` (`runner/cyc/project.cmake:501`) compiles
     each ROM image under a symbol prefix (`prepare_project.py
     --program-prefix`) and the launcher picks one
     (`cyc_native_program_select`). It is built for regional dumps of **one**
     game, sharing one game's configuration and hand-written code.
   - The ports' hand-written C mostly doesn't clash: of 912 external function
     names across the six, only one is defined by more than one game,
     `cyc_host_extras`, the single hook through which a game adds its
     picture, menu rows and options to the host
     (`runner/cyc/cyc_host_extras.h`). One program needs a dispatcher there.
   - Choosing the game is already driven by the ROM: the host selects the
     compiled program whose PRG hash matches the loaded ROM
     (`cyc_native_program_select(cyc_prg_hash())`, `runner/cyc/cyc_host.c:1565`),
     and mod packages list the ROMs they serve by CRC32 (`[[target]]`;
     `mod_runtime_retarget_image`, `runner/src/mod_runtime.cpp:3392`). So
     each game's mods should already apply only to that game; the prototype
     confirms it.
   - The build needs every game's ROM: each program is compiled from its ROM
     at configure time, and a multi-image build leaves out an image whose ROM
     isn't supplied (`project.cmake:501`). `nesrecomp_add_cycle_game` needs
     one *primary* ROM. The design says which game is primary and what a
     build with some ROMs missing contains.
4. **A two-game prototype** (open question 3): MM2 and MM4 in one
   executable, local only, to show whether the design holds before it is
   written down. The pair covers both mapper families (MMC1 and MMC3) and
   MM2's engine and launcher patches.
5. **Build settings** (from plan 2's issues, agreed 2026-12-21):
   - developer builds set `-DNESRECOMP_DEBUG_TCP=ON` explicitly, in every
     build folder: `5f75fee`'s `AUTO` turns the TCP debug server off in
     windowed Release builds, the test scripts need it, and plan 4's
     recomp-ui builds hit this again (MM1's `coop-view_window`);
   - avoid the MSVC internal compiler error (C1001) seen in plan 2 under
     memory pressure: separate builds were compiled one at a time. In one
     executable all six games' generated code is one build, so the design
     limits how many generated files compile at once instead (a CMake job
     pool, or a fixed `-j`), and says what that costs in build time.
6. **Symbols for patching** (from plan 3): use our `symbols.sym` for
   MM1–MM5 and the port's own names for MM6. `symbols.sym` keys on the
   16-bit address only, so banked addresses ($8000–$BFFF) can show another
   bank's name; look them up in the `.lbl` files (plan 4, goal 1).
7. **Update DESIGN.md:** the architecture section and repository layout
   for one program.

## Non-goals

- The launcher's game-select screen and settings (plan 8); the prototype
  starts a game from the command line, chosen by the ROM it is given.
- Co-op changes of any kind (plans 6, 7 and 9).
- Committing the prototype: it is evidence for the design.

## Approach

1. Write down the versions and patches (goal 1) and settle open question 2.
2. Build the prototype: MM2 and MM4 in one executable on the shared
   versions, through the multi-image path, with a stand-in dispatcher for
   `cyc_host_extras`. Record every change it needed in nesrecomp, the ports
   or the build.
3. Run each game's port checks on the prototype, choosing the game by the
   ROM passed with `--rom`, and compare with plan 4's builds
   (`tools/port_checks.py compare`). Also check, by hand:
   - each game's mods appear only for its own ROM;
   - settings, save states and save files of one game don't overwrite the
     other's (each port has one `config.ini`, `keybinds.ini` and set of
     saves; the release packager treats them as player files in the
     program's folder);
   - whether a second game can start in the same process after the first
     (plan 8 wants to return to game select without restarting).
4. Write the design from what the prototype showed: linking, the primary
   ROM and missing ROMs, game select, per-game mods and hooks, settings and
   save files per game, build parallelism, then update DESIGN.md (goal 7).

## Inputs

| From | Needed for |
|------|------------|
| Plan 2: builds and the shared nesrecomp result | goals 1, 3 and 5 |
| Plan 3: verified disassemblies and symbols | goal 6 |
| Plan 4: recomp-ui comparison | goals 1 and 3 |

## Open questions

1. **If one nesrecomp version doesn't work for all six** (plan 2): pin a
   different version, or allow one per game inside one program?
   *Answered by plan 2:* `5f75fee` works for all six, so this question is
   closed.
2. **How the ports' game code is held.** Today: pinned, gitignored clones
   plus patch files (see the starting point). That keeps the upstream
   history and needs no copies in this repository; vendoring makes larger
   changes easier. Plan 4's evidence: today's patches are small (MM1 15
   changed lines, MM5 76, MM2 148 plus 21 for nesrecomp and recomp-ui), but
   4-player co-op (plan 9) touches every two-player site in every game's
   co-op, which will be far larger than a patch file handles well.
   *Options:* (a) pinned clones plus patches throughout; (b) pinned clones
   plus patches for now, then **forks** of the six ports in your GitHub
   account for 4-player work (history kept, upstream changes merged in when
   wanted; the pins in `upstream.toml` then point at the forks); (c) vendor
   the game code now. Git submodules would only move the pins from
   `upstream.toml` into git; they don't change the choice.
   *Answered 2026-12-22:* (b). The forks are created when the 4-player work
   starts, not in this plan.
3. **A two-game prototype build?** Nobody has linked two different games
   together. *Options:* (a) as part of this plan, a local-only build of MM2
   and MM4 in one executable, nothing committed; (b) leave it to an
   implementation plan. *Answered 2026-12-22:* (a): it's short, and it shows
   early whether the multi-image path needs changes in nesrecomp.
4. **How MMMulti would be released, and what DESIGN.md's ROM rule covers.**
   *Answered 2026-12-22:* **as upstream does.** One program holds all six
   compiled games and no ROM file; the player selects any of their own six
   ROMs, and the engine runs the game compiled from it. Players need ROMs
   only for the games they play; whoever builds a release needs all six.
   DESIGN.md's rule is reworded to allow this. No release happens without
   the developer's go.

   How the six ports do it: the source holds no generated code; it is
   compiled from the builder's ROM at configure time, and the build stops
   without one. The released program contains that translated code, so it is
   ROM-derived, but no ROM file. The player selects a matching ROM, which
   supplies graphics, music, level data and any code that wasn't translated.
   The packager refuses ROM, save and config files
   (`nesrecomp/tools/package_cycle_windows.ps1`).

   Engine support today is for regional dumps of one game
   (`nesrecomp_add_cycle_image`); the prototype (question 3) tests it with
   two different games.

   *Not chosen:* source-only releases; and a program with no translated code,
   running every game on the engine's interpreter. The second goes against
   DESIGN.md's static-recompilation goal, and the ports' co-op and mods are
   untested that way.

## Affected games

All six for the design; MM2 and MM4 for the prototype.

## Testing

- The prototype passes each game's port checks with the same results and
  frame hashes as plan 4's separate builds of that game.
- The design cites its evidence (plan findings, files and lines, counts).

## Risks

- Each game's hand-written code keeps its state in file-level variables
  set up once. Starting a second game in the same process may find the
  first game's state, or hooks still registered; the prototype's step 3
  shows whether a game switch needs a restart.

- The multi-image path may assume one game's configuration in places the
  prototype reaches only at runtime (mods, save paths, settings). The port
  checks cover boot, stages and co-op routes, which should surface it.
- Changes needed in nesrecomp become MMMulti patches to it, adding to
  MM2's; keep them in `patches/nesrecomp/` once more than one game needs
  them.

## Review, 2026-12-22

- **Round 2**, after plans 2–4 finished: added the starting point and plan
  2–4 evidence to every goal; new questions on MM3 and a prototype build.
- **Round 3**, at the developer's request: the goals were too large for one
  plan. Split into this plan (one program) and plans 6–9. Moved here
  from the original: goals 1, 2, 8 (now 5) and 9 (now 6), questions 1, 2
  and 5 (now 3). Moved out: the launcher (goal 3, plan 8), 4-player co-op
  and P1–P4 labels (goals 4–5, questions 3–4, plan 9), defaults and co-op
  rules (goal 6, plans 6 and 8), and the roadmap (goal 7: PLANS.md is now
  the roadmap, and the leftover work went to plans 7–9).
- **Round 4**, reviewed on its own after the split:
  - Found that the game is already chosen by the ROM's PRG hash and mods
    target ROMs by CRC32, so the prototype and port checks select a game
    with `--rom` (goal 3, approach step 3).
  - Found that each game's ROM is needed at build time, and one is primary;
    the design covers missing ROMs (goal 3).
  - Goal 5: "one game at a time" can't apply inside one build; limit
    parallel compiles instead.
  - Corrected question 2: the ports are pinned clones, not submodules.
  - Approach step 3 adds by-hand checks: mods per ROM, settings and saves
    per game, starting a second game in one process. New risk to match.
  - New question 4: release model, since compiled programs contain code
    translated from the ROMs.
  - Starting point: replaced the co-op summary (now plans 6, 7 and 9) with
    how the game code is held today.
- **Round 5**, question 4 answered: release as upstream does, and DESIGN.md's
  ROM rule reworded. Corrected round 4's claim that a compiled program embeds
  a table of original code bytes: `PRG_CODE_BYTES` is a bitmap with one bit
  per PRG byte, marking which positions are code
  (`recompiler/src/cyc_codegen.c:1853`), and holds no ROM bytes. Instruction
  values do appear in the translated code itself.
- **Round 6**, questions 2 and 3 answered: pinned clones plus patches now,
  forks for the 4-player work; and a local-only MM2 + MM4 prototype in this
  plan.
- **Round 7**, after the prototype: design written, with question 5 on where
  it is implemented; answered: plan 5b.

## Prototype findings, 2026-12-22

MM2 and MM4 run from one executable, chosen by the ROM. Local only, in
`build/plan5/` (gitignored): `proto/` (the project), `engine/` (a changed
copy of MM2's patched nesrecomp), `engine.patch` (the changes). The pinned
clones are untouched and neither port's source changed.

**Results**

| Check | Result |
|-------|--------|
| Port checks, against plan 4's separate builds | MM2 120 of 120, MM4 17 of 17: same results, same native coverage, all 589,884 frame hashes the same |
| Mods | Each game loads only its own; turning on the other game's co-op is refused |
| Settings and saves | Each game keeps its own mod choices across restarts; each refuses the other's save state. `config.ini` is shared |
| Second game in the same process | Works after the resets below: 8 sequences (both orders, with and without co-op, and the same game twice) match a fresh start in every frame hash and every sampled picture |
| Build | 2.1 minutes at `-j 8`, 18 MB, no C1001 |

The frame hashes cover the emulated machine, not the final widescreen or
split-screen picture; those were compared only in the second-game test.

**How it works**

1. **Code generation:** `nesrecomp_add_cycle_image` accepted a different
   game, mapper and `game.toml` unchanged. MM2 is the primary image.
2. **Registration is the real problem.** Each port registers its mods, hooks
   and save-state sections before `main`, before any ROM is known.
   Registering both fails: 93 + 47 function hooks exceed the engine's 128,
   and startup rejects hooks the running game doesn't declare. So each port's
   files are compiled with a force-included header that redefines
   `NES_MOD_CONSTRUCTOR`: registrations are held, and run only for the
   selected game. All six ports register with this macro, with one
   exception in MM3 (see "Extended to all six games").
3. **`cyc_host_extras`** (the one name clash) is renamed per game with a
   compile definition, and a small table picks the selected game's.
4. **Mods folders:** `mods/mm2/` and `mods/mm4/`, each with its own
   `state.toml` and its own copy of the engine's packages. One shared folder
   would share the Widescreen choice between games.
5. **Size:** about 120 changed lines in 11 engine files, plus 137 lines in
   three new ones.

**What a second game needs reset:** the first game's mods (its own reset
callbacks do this), its hooks and registrations, the compositor and the
command-line options. The engine's `cyc.background` save-state hook registers
only once, so it must be kept. No leftover state was found in either game's
own code. The test scripts' held cheats also carried over; that affects tests
only.

**Not covered**

- The launcher opens as MM2 when no ROM is remembered. (Picking each game's
  ROM in the launcher window was tested by the developer on 2026-12-22: MM2
  and MM4 both loaded.)
- `config.ini` holds one `ViewMode`, window and controls for all games;
  plan 8 decides what should be per game.
- Online play and audio output. MSVC only: the force-included header needs a
  GCC/Clang version.

### Extended to all six games

To base the design on more than two games, the prototype was extended to all
six (`build/plan5/proto6/`, local only). The engine needed no further
changes.

| Check | Result |
|-------|--------|
| Port checks, against each game's separate build | MM2 120/120, MM3 29/29, MM4 17/17, MM5 21/21, MM6 24/24, MM1 47/59: every result and frame hash the same, except the two MM1 checks below |
| All six in one process | Three runs (forward, backward, co-op in every game): every frame hash and sampled picture matches a fresh start |
| Only MM3 and MM5 built (MM1 and MM2 ROMs left out) | Builds, both boot the same as their separate builds, MM4's ROM is refused |
| Build | 5.9 minutes at `-j 8`, 46 MB, no C1001 |

- **MM1's two differences:** `coop-catalog` reads `mods/packages`, which is
  now `mods/mm1/packages`; it passes with the mods where it looks.
  `coop-view_window` failed in the separate build only because its TCP server
  was off, and passes here. MM1's other 11 failures are the ones already
  listed in PLANS.md (`coop-view_window` was the twelfth).
- **MM3 needs a one-line patch.** `mm3_widescreen.c:640–649` registers its
  hooks with raw compiler directives instead of `NES_MOD_CONSTRUCTOR`. In the
  first six-game build those hooks were always on and stopped every other
  game from starting. Using the macro there fixes it.
- **Function hooks per game:** MM1 79, MM2 93, MM3 41, MM4 47, MM5 46, MM6 78.
  Each fits the engine's limit of 128; no change needed.
- **Name clashes:** still only `cyc_host_extras`; no source or header file
  name repeats between games.
- **State shared between games:** MM1 and MM3 both use the engine's Mega
  Man 4 charge sound. Its on/off flag and unused starting values carry over
  from one to the other; harmless, since each game resets it when its charge
  shot is turned on.

## Design

### 1. Versions and patches (goal 1)

- One nesrecomp (`5f75fee`) and one recomp-ui (`cd56e05`) for all games.
- nesrecomp keeps its pin, `[tools.nesrecomp]`. recomp-ui gets one of its
  own, `[tools.recomp-ui]`, cloned to `recomp-ui/` (gitignored).
- Their patches move out of `patches/mm2/` into `patches/nesrecomp/` and
  `patches/recomp-ui/`. nesrecomp has two: `mm2-coop.patch` (today's) and
  `titles.patch` (section 3).
- `check_pins.py` learns to check more than one patch per clone.
- The ports stay pinned clones plus patches (question 2). Their own nesrecomp
  and recomp-ui submodules are not used by the combined program.

### 2. Repository layout (goals 2 and 7)

| Path | Holds |
|------|-------|
| `CMakeLists.txt` | The program: options, shared engine, list of games |
| `games/mmN/game.cmake` | One game's facts: port folder, sources, game ID, ROM CRC32, seed file, widescreen options, definitions |
| `src/` | MMMulti's own code, shared by all games |
| `patches/mmN/`, `patches/nesrecomp/`, `patches/recomp-ui/` | Changes to upstream code |

`framework/` and `launcher/` from the first layout are dropped: that code is
nesrecomp and recomp-ui.

### 3. Titles: many games in one engine (goal 3)

A *title* is one game in the program. `titles.patch` adds to nesrecomp:

- a table of titles (short name, game ID, ROM CRC32, `cyc_host_extras`),
  generated by CMake from the games in the build;
- held registrations: each game's setup runs only when its title is selected;
- selecting a title by ROM: from the command line, the remembered ROM, or the
  launcher's pick;
- ending a session: the old game's reset callbacks, then its registrations,
  compositor and options are removed. The engine's own `cyc.*` save-state
  hooks stay.

**Guard:** at startup the engine refuses to run if a game registered anything
before a title was selected, and names it. That turns MM3's kind of mistake
into a clear error in every build.

### 4. Build (goals 3 and 5)

- **ROMs:** each is found in `base roms/` and must match its CRC32. A game
  whose ROM is missing is left out with a message; at least one is needed.
  The first game present is nesrecomp's *primary* image. That must not affect
  play: only the box art, default mods folder and fallback title depend on
  it, and plan 8's game select replaces those uses.
- **Release builds** need all six ROMs and fail without them.
- **Settings:** MSVC Release, `NESRECOMP_DEBUG_TCP=ON` for developer builds
  and off for releases.
- **Parallel compiles:** default `-j 8`. No C1001 in three clean builds, so
  no job pool. If one appears, lower `-j`.
- **MM5** needs its local seed file (`tools/cycle_seeds.py`) to run fully
  compiled; without it the build warns.

### 5. Files on disk

| File | Today | Design |
|------|-------|--------|
| Mods and mod choices | `mods/` | `mods/mmN/`, each with its own `state.toml` |
| Save states | `saves/<ROM file name>.cycstate` | `saves/mmN/`. Today two games whose ROM files share a name would overwrite each other's; loading is already refused |
| Battery saves | `<ROM file name>.sav` | Not used: none of the six games has battery memory |
| `config.ini` | One per port | One shared file for window, audio and controls; `ViewMode` becomes per game. Plan 8 decides controls |

### 6. Switching games

Returning to game select **without restarting the program** works, so plan 8
can rely on it. The windowed path has been tested only from MM2 to MM4.

### 7. Symbols (goal 6)

Unchanged: our `symbols.sym` for MM1–MM5, the port's names for MM6, and the
`.lbl` files for banked addresses. They are for reading, not for the build.

### 8. Left to other plans

- **Plan 8:** game select, a readable message for a wrong ROM (MM4 Rev 1 now
  gets "Cartridge metadata differs from the compiled program; regenerate
  native code"), shared or per-game controls.
- **Plan 9:** online play in the combined program. Players must be matched by
  game as well as by program version.
- **Later:** GCC/Clang builds.

### Implementation steps

1. Pins and patches: move the shared patches, add recomp-ui's pin, extend
   `check_pins.py`, add MM3's patch.
2. Turn the prototype's engine changes into `titles.patch`, with the guard
   and per-game save folders.
3. Write `CMakeLists.txt` and `games/mmN/game.cmake`.
4. Verify: all six games' port checks against the separate builds, the
   six-games-in-one-process test (kept as a tool in `tools/`), and builds
   with ROMs missing.

### Question 5

5. **Where does the implementation happen?** *Options:* (a) a new short plan,
   5b, "Build the one program", with the four steps above, before plan 8;
   (b) as the first part of plan 8. *Answered 2026-12-22:* (a), so plans 6
   and 7 can be tested in the combined program without waiting for the
   launcher.

## Outcome

(Filled in afterwards.)
