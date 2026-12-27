# 2026-12-22 — Build the one program

**Status:** Done, 2026-12-27: built, automated tests pass, tested by hand.
Plan 5b: turns plan 5's design into the real build.

Plan 5's prototype runs all six games in one executable, but it lives in
`build/` and isn't committed. This plan builds the committed version, as
designed in `plans/plan-05-2026-12-21-integration-design.md`, "Design". It comes
before plans 6 and 7 so their work is built and tested in one program:

- **Plan 6** needs every game on the shared, patched engine. The combined
  program is that; otherwise five ports would each be rebuilt on it.
- **Plan 7** gets one build and one set of commands for all six games.
- Both change files in `ports/`, which the combined program compiles
  directly, so a fix needs one rebuild.

## Goals

1. **Pins and patches:**
   - move MM2's nesrecomp and recomp-ui patches to `patches/nesrecomp/` and
     `patches/recomp-ui/`, and pin recomp-ui as its own clone;
   - add `patches/mm3/` with the one-line registration fix;
   - `tools/check_pins.py` checks several patches on one clone.
2. **`patches/nesrecomp/titles.patch`:** the prototype's engine changes, plus
   what the prototype lacks: the startup guard that names a game registering
   too early, and a save folder per game (`saves/mmN/`).
3. **The build:** `CMakeLists.txt` and `games/mm1/` … `games/mm6/`. A missing
   ROM leaves that game out; a release build requires all six.
4. **Checks that work on the combined program:** `tools/port_checks.py` runs
   on it for every game, including MM1's `coop-catalog`, which expects one
   game's mods folder. The six-games-in-one-process test becomes a tool in
   `tools/`.
5. **Build instructions** in `docs/building.md`: what to clone, which ROMs,
   the commands, and how to run the checks.

## Non-goals

- Game select, wrong-ROM messages and shared controls (plan 8). Until then
  the launcher opens on the last game played, or the first game in the build.
- Co-op changes (plans 6, 7 and 9).
- A release, and GCC/Clang builds.

## Approach

1. Pins and patches (goal 1); `check_pins.py` passes.
2. `titles.patch` (goal 2), made against nesrecomp with MM2's patch applied.
3. The build files (goal 3), from the prototype's `proto6/CMakeLists.txt`.
4. The checks and instructions (goals 4 and 5), then the full test run.

MM2's own separate build keeps working until step 4 passes: its submodules
stay patched as they are now, so the separate builds remain the baseline.

## Affected games

All six.

## Testing

- **Port checks:** every game gives the same results and frame hashes as its
  separate build (the baselines the prototype used).
- **One process:** all six games in a row, both directions and with co-op,
  match a fresh start.
- **Missing ROMs:** a build with only some games works, also without MM1; a
  release build with a ROM missing stops with a clear message.
- **Guard:** without MM3's patch, the program stops and names MM3.
- **Saves:** two games whose ROM files have the same name keep separate save
  states.
- **Nothing ROM-derived is committed:** `git status` is clean after a build.
- **By hand (developer):** start each of the six games from the launcher and
  play a minute, with sound on; the prototype's checks didn't cover audio.

## Risks

- **Existing save states** still load: tested with MM3 and MM5, with and
  without co-op, from the separate builds into the combined program and
  between two combined builds. But they move to a new folder, so old ones
  must be copied into `saves/mmN/`; `docs/building.md` says so.
- **More patches on nesrecomp** make moving its pin more work. `titles.patch`
  is about 120 changed lines plus three new files, which conflict least.

## Outcome

The combined program builds from this repository with the instructions in
`docs/building.md`. All six games: 5–6 minutes at `-j 8`, 51 MB.

| Test | Result |
|------|--------|
| Port checks against each game's separate build | MM2 120/120, MM3 29/29, MM4 17/17, MM5 21/21, MM6 24/24, MM1 48/59: every frame hash the same. The one changed result is MM1's `coop-view_window`, which now passes (its TCP server is on). MM1's other 11 are listed in PLANS.md |
| All six in one process (`tools/one_process_check.py`) | 18 of 18 match a fresh start |
| Only MM3 and MM5; only MM4 | Build, and match their separate builds or a fresh start |
| ROM missing, wrong or none at all | Left out; stops and names the file; stops and says where to put one |
| Release build | Stops if a ROM is missing. With all six it builds without the debug server; MM1's boot check matches |
| Startup check | Without MM3's patch the program stops and names `mm3.widescreen.spawn-edges` |
| Save folders | Two games with the same ROM file name keep their own save states |
| Separate builds | MM4's own build on the patched nesrecomp: 17/17, unchanged |
| Instructions | nesrecomp cloned and patched from scratch matches the working copy |

**Differences from the prototype**

- The prototype gave MM2's Interpolation mod to the program's first game.
  Each game now gets only the engine mods its own port asks for.
- `titles.patch` does nothing unless the combined program turns it on, so the
  separate builds can keep using the same nesrecomp clone.
- `check_pins.py` now rebuilds the patched files and compares them, because
  two patches change some of the same files.

The port checks and the one-process test were rerun on the final build,
2026-12-27: every result and frame hash the same.

**By-hand test (developer, 2026-12-24 to 2026-12-27)**

- Sound seemed fine in all six games.
- The Mods screen switched to the right game with each ROM.
- The launcher's title and picture stayed on the first game. Fixed: both now
  follow the selected ROM, and without one the title is "Mega Man (no ROM
  selected)". A hidden launcher run picked all six ROMs, a wrong file and no
  file; title and picture were right each time.
- Mod choices and saves survive closing and reopening the program.

**Known gap:** online play is untested, and the online lobby keeps the name
of the game the launcher opened with, even after another ROM is picked
(`nes_host_lobby_init` sets it once). Fix before testing online play.
