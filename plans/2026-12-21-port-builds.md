# 2026-12-21 — Build all six ports, then on one nesrecomp

**Status:** Done, 2026-12-21. Issues below wait for developer review.

Moved here from `plans/2026-12-15-upstream-survey.md`, task 8 (confirming one
nesrecomp version). Plans 4 and 5 depend on its results.

## Goals

1. **Build MM1, MM3, MM4, MM5 and MM6** from source at their pins in
   `upstream.toml`, each with our ROM from DESIGN.md section 2, the way MM2
   was built (survey task 2). Record every step and problem.
2. **Show each one runs:** boots to the title screen and plays the first
   stage, with native coverage and interpreter parity from the port's own QA
   routes where it has them.
3. **Build all six against one nesrecomp.** Rebuild the five ports against
   nesrecomp `5f75fee`, the version MM2 pins (the survey found the five ports'
   `3bf283f` is its ancestor). Show each game behaves the same as on its own
   pin.
4. **Record the result** as the nesrecomp version plan 5 should choose, or
   the reason none works yet.

## Non-goals

- Changing any port beyond what building on the shared version needs. Such
  changes are kept as patches in `patches/<game>/`, pinned in
  `upstream.toml`, as for MM2.
- Co-op testing (plan 4 surveys co-op; plan 5 designs 4-player co-op).
- Putting games into one program (plan 5).

## Approach

1. **Workspace.** The five ports were cloned shallow without submodules for
   the survey. Fetch each port's full history at its pin and its
   `nesrecomp` and `recomp-ui` submodules at the commits `upstream.toml`
   lists. Run `tools/check_pins.py` after each step.
2. **Own-pin builds.** For each port, a player build in `build/` and a
   developer build with the event ring in `build-dev/` (as for MM2). Record
   build time, warnings and errors.
3. **Run checks.** For each game:
   - headless boot to the title screen (`--frames`, `--screenshot`);
   - the port's QA routes, natively and interpreter-only (`tools/qa_route.py`
     or the port's equivalent), recording native coverage and parity. MM3–MM6
     have 16–28 routes each; MM1 has none, so it gets a boot and a scripted
     first-stage route written for this plan;
   - a short recorded session (diagnostics replay), kept in that port's
     `build/diagnostics_backup/<n>/` as the baseline for step 4.
4. **Shared-version builds.** For each port, point its `nesrecomp` submodule
   at `5f75fee` in a separate build folder, rebuild, and replay the baseline
   sessions and QA routes. Every frame must match; any difference is
   investigated and recorded.
5. **recomp-ui.** The five ports pin recomp-ui `a7b9571` and MM2 pins
   `cd56e05`. Repeat step 4 for recomp-ui if one program needs one launcher
   version (plan 4 decides).

## Open questions

1. **How much play per game?** Option A: automated checks only (QA routes,
   boot, a short recorded session). Option B: A plus a short human session per
   game (first stage solo). *Recommendation:* A now; B is cheap to add later
   for any game that shows a difference.
   *Developer answer (2026-12-21):* A, automated only for now. Finish the
   end-to-end automated testing, record any issues found, and review them
   afterwards.
2. **Cloning.** Step 1 fetches the five ports' full history and their
   submodules. May I clone them? *Developer answer (2026-12-21):* yes.
3. **If `5f75fee` breaks a game:** try a newer nesrecomp commit, or keep that
   game on its own version and record it for plan 5? *Recommendation:* record
   it and let plan 5 decide, since that choice shapes the one-program design.

## Affected games

All six: MM1 and MM3–MM6 are built; MM2's build is the reference.

## Testing

- Build logs (warnings and errors) for each port and each nesrecomp version.
- QA route results: native coverage, interpreted cycles, parity per frame.
- Baseline replays matching frame for frame between the own-pin build and the
  shared-version build.
- `tools/check_pins.py` passing.

Anything not checked is written as **unknown**.

## Risks

- **A port fails to build here.** It was never built on this PC. Record the
  failure, try fixes as patches, and keep the others moving.
- **Shared version changes behavior.** The 18 commits between `3bf283f` and
  `5f75fee` touch hook binding and interpolation, which could change timing.
  Replays will show it.
- **Disk space.** Two builds per port per version, plus replay backups.

## Outcome

**All six build here, and the five ports behave the same on nesrecomp
`5f75fee` as on their own `3bf283f`.** Plan 5 can choose `5f75fee` as the one
nesrecomp version. recomp-ui (step 5) was not tried; plan 4 decides whether
it is needed.

### How it was checked

`tools/port_checks.py` runs every automated check a port has and writes
`results.json` plus every frame-hash file; `port_checks.py compare A B`
reports any check whose result or hashes differ. The checks per game:

- **boot:** 2000 frames with a fixed input, recording per-frame hashes and
  native coverage;
- **QA routes** (MM2–MM6) through `qa_route.py`, natively and interpreter-only,
  with per-frame parity. A route's flags come from the port's README, else
  `--coop on` for names starting "coop", else none. MM3 and MM5 have routes but
  no runner, so MM2's runner is used;
- **test scripts** (MM1, which has no routes): each `tests/<area>/*.py`, with
  the arguments its `--help` asks for. `--baseline` gets the port's player
  build, `--donor` the MM4 ROM, and a `{choice}` argument runs once per choice.

QA output stays in `build/port-checks/` (gitignored; it holds ROM-derived
frames).

**Deviation:** step 3 asked for a recorded diagnostics session per port as the
baseline. The route and boot hashes were used instead: they cover more
frames, are repeatable, and need no human play (open question 1, answer A).
No scripted first-stage route was written for MM1; its 58 scripts already
play into stages.

### Builds

Ninja, MSVC 2022 Build Tools, Release, `-j 8`.

| Game | Exe | Player build | Developer build | Shared-version dev build |
|---|---|---|---|---|
| MM1 | MegaManRecomp.exe | 1.2 min | 1.3 min | 1.4 min |
| MM2 | MegaMan2Recomp.exe | (earlier) | 1.2 min, see issue 1 | — (pins `5f75fee`) |
| MM3 | MegaMan3Recomp.exe | 2.4 min | 2.2 min | 2.2 min |
| MM4 | MegaMan4Recomp.exe | 0.9 min | 0.9 min | 1.0 min |
| MM5 | MegaMan5Recomp.exe | 0.6 min, see issue 1 | 0.6 min | 0.7 min |
| MM6 | MegaMan6Recomp.exe | 0.8 min, see issue 1 | 0.8 min | 0.9 min |

No errors in the final builds. 17 warnings each on the own pin, 22 on
`5f75fee`: the 5 new ones are C4244/C5287 conversions in nesrecomp's netplay
files (`rnet_session.c`, `nes_netplay_identity.c`), not in game code.

### Check results (developer builds)

| Game | Checks | Own pin | `5f75fee` | Frames differing | Native coverage |
|---|---|---|---|---|---|
| MM1 | 59 | 47 pass, 9 fail, 3 skipped | same | none | 100% |
| MM2 | 120 | 120 pass (patched) | — | — | 99.8–100% |
| MM3 | 29 | 29 pass | 29 pass | none | 100% |
| MM4 | 17 | 17 pass | 17 pass | none | 99.9–100% |
| MM5 | 21 | 21 pass | 21 pass | none | 81.2–85.3%, issue 4 |
| MM6 | 24 | 24 pass | 24 pass | none | 99.8–100% |

Every frame hash matched between the two versions for every check of all
five games. The MM1 failures fail the same way on both versions, so they are
not caused by the shared version.

## Issues for review

1. **MSVC internal compiler error (C1001) under memory pressure.** The MM5 and
   MM6 player builds failed while MM1 checks ran beside them, and MM2's
   developer build failed the same way with the default job count. All
   succeeded when built alone with `-j 8` (32 GB RAM). Plan 5's build should
   cap parallel jobs.
2. **`5f75fee` turns the TCP debug server off in some builds.** With
   `NESRECOMP_DEBUG_TCP=AUTO`, `5f75fee` enables it only for headless,
   dev-UI or LLE builds, or Debug builds. MM1's `coop-view_window` test then
   failed ("this build has no TCP debug server"). With
   `-DNESRECOMP_DEBUG_TCP=ON` it passes and every hash matches. Plan 5's dev
   builds should set it explicitly.
3. **MM1 test failures**, the same on both nesrecomp versions:
   - `coop-boss_ai`, `coop-shared_camera`, `coop-wily_scroll`: assertions about
     the `--baseline` build. The tool passes MM1's player build; the tests may
     expect a different baseline (perhaps a non-co-op or older build). Unknown.
   - `coop-controls`: the native and idle hashes are expected to match and
     don't.
   - `coop-net_admission`: two of its checks fail
     (`title-revalidates-explicit-source`,
     `partial-admission-restores-offline-timing`).
   - `protoman-validate`: a widescreen pixel assertion.
   - `widescreen-validate`: default width 256, expected 426 (the test expects
     widescreen on by default for the USA ROM).
   - `widescreen-validate_window`: a save state fails to load ("mod state
     'mm1.weapons' is incompatible").

   These may be tests that expect settings or builds the tool doesn't give, or
   real upstream test failures; not investigated further. MM1 co-op is
   surveyed in plan 4.
4. **MM5 native coverage is 81–85%.** MM5 has no `cyc_seeds` file, unlike the
   other five, so about 15% of ROM cycles run in the interpreter. Results still
   match the interpreter frame for frame; it only costs speed. A seed file
   would fix it.
5. **Checks not run:** MM1 `protoman-continuation` (needs a test build with
   `MM1_TEST_NMI_CONTINUATION=ON`), `coop-net_seat` (needs two networked
   instances), and `widescreen-validate_rendering` (needs the Python PIL
   package, not installed here). Unknown.
6. **recomp-ui not compared** (step 5): plan 4 decides whether one launcher
   version is needed.
