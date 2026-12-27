# 2026-12-21 — Build all six ports, then on one nesrecomp

**Status:** Done, 2026-12-21. Issues below wait for developer review.

Moved here from `plans/plan-01-2026-12-15-upstream-survey.md`, task 8 (confirming one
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

Developer answers, 2026-12-21, after each issue.

1. **MSVC internal compiler error (C1001) under memory pressure.** The MM5 and
   MM6 player builds failed while MM1 checks ran beside them, and MM2's
   developer build failed the same way with the default job count. All
   succeeded when built alone with `-j 8` (32 GB RAM).
   *Answer:* not an issue; compile games one at a time. Recorded in plan 5,
   goal 5.
2. **`5f75fee` turns the TCP debug server off in some builds.** With
   `NESRECOMP_DEBUG_TCP=AUTO`, `5f75fee` enables it only for headless,
   dev-UI, LLE or Debug builds. MM1's `coop-view_window` test then failed
   ("this build has no TCP debug server"). With `-DNESRECOMP_DEBUG_TCP=ON` it
   passes and every hash matches.
   *Answer:* agreed; plan 5's developer builds set it explicitly (goal 5).
3. **MM1 test results to confirm by hand.** *Answer:* the developer will test
   these with an MM1 build, one at a time. Issue 5's checks are folded in
   here. The same results on both nesrecomp versions unless noted. See
   [MM1 tests to confirm](#mm1-tests-to-confirm) below.
4. **MM5 native coverage is 81–85%.** MM5 has no `cyc_seeds` file, unlike the
   other five, so about 15% of ROM cycles run in the interpreter. Results
   still match frame for frame; it only costs speed.
   *Answer:* make a seed file. Moved to `plans/plan-02b-2026-12-21-mm5-cycle-seeds.md`.
5. **Checks not run.** *Answer:* folded into issue 3 (items 9–11), to test by
   hand if needed.
6. **recomp-ui not compared** (step 5). *Answer:* deferred to plan 4.

## MM1 tests to confirm

Each item gives what the test checks, what happened, the likely cause, and
what to try in the game. Test files are in the MM1 port's `tests/` folder.

**Tests that need a build from before a fix (items 1–3).** These tests take
`--baseline`, an older build that still has the bug, and first assert that
the bug shows there; then they assert the current build fixes it. The tool
gave MM1's current player build, which already has the fix, so the "bug is
there" assertion failed. In items 1 and 2 that check comes first, so the
"fixed" half never ran; in item 3 the "fixed" checks ran and passed. Most
likely not real failures. To confirm, play the case below in the current build and check it
behaves as described.

1. **`coop/boss_ai.py`: Fire Man targets the nearer player.** P1 far left,
   P2 near Fire Man, in Fire Man's arena. Failed at the baseline check
   ("Baseline did not retain the distant anchor"): the current build
   already turns Fire Man toward the nearby player. *Try:* in co-op, stand
   one player near Fire Man and the other far away; Fire Man should react to
   the near one, whichever seat it is.
2. **`coop/shared_camera.py`: the shared camera leash.** Starts P1 at x=104
   and P2 at x=500, shared view, 16:9 widescreen. Expected the baseline to
   leave P2 at 500; the current build pulled P2 back to 482. *Try:* shared
   view, 16:9; walk the two players apart. The camera should keep both on
   screen and stop the far one at the edge; the terrain should line up.
3. **`coop/wily_scroll.py`: Wily stage moving background.** In a Wily stage
   arena whose background scrolls (one native page), with 16:9 widescreen.
   Expected the baseline to draw bodies in the wrong place and terrain in the
   margins; the current build gets both right, so the "bug" counts were 0.
   *Try:* co-op in that Wily arena with widescreen 16:9; both players' sprites
   should stay on their bodies, and the side margins should show only the
   moving backdrop colour, no static terrain.

**Tests that may be real failures or out of date (items 4–8).**

4. **`coop/controls.py`: P2 moves independently.** Runs co-op twice from
   the same start: once with P2 walking left (frames 1420–1460), once idle.
   It asserts the frame hash files match, meaning P2's walking doesn't
   change the game's machine state. They differ on all 60 frames from 1421
   on, but only in the `trace` field: memory, hardware and cycle counts match
   on every frame. So P2's input changes which code ran (the execution
   trace), not the game state. Likely the test predates the trace field
   covering it. *Try:* in co-op, move P2 alone; P1 and the stage should be
   unaffected, and P2 should walk.
5. **`coop/net_admission.py`: rejecting a bad online partner.** Starts two
   game copies over LAN where the second has a missing (case 1) or wrong
   (case 2) MM4 ROM for the backport mods. Passed: the client is rejected
   and no gameplay starts. Failed: "title revalidates explicit source" (back
   at the title screen, the game should re-check the ROM path it was given)
   and "partial admission restores offline timing" (after the failed join,
   the game should return to normal offline timing). *Try:* host online
   co-op, join from a second copy with the MM4 ROM missing in its mod
   settings; the join should be refused, and both copies should return to a
   normal, playable title screen.
6. **`protoman/validate.py`: Proto Man in widescreen.** Swaps characters with
   Select, then compares a "fit" widescreen picture with the normal one.
   Everything passed up to the last picture check: a 55×55-pixel area of the
   stage (x 85–140, y 145–200, around the player) should be identical in
   both, and isn't. *Try:* play as Proto Man with widescreen Fit; check that
   his sprite and the area around him look the same as in normal width
   (nothing missing, shifted or doubled).
7. **`widescreen/validate.py`: widescreen on by default.** With a fresh mod
   catalog (an empty `state.toml`), the USA game should start at width 426
   (widescreen); it started at 256. Note MMMulti plans to default widescreen
   off (DESIGN.md), so this may not matter. *Try:* clear the mod settings,
   start the game, and see whether widescreen is on.
8. **`widescreen/validate_window.py`: save states across widescreen modes.**
   Makes a save state at 32:9, then opens the game in each mode (off, 16:9,
   21:9, 32:9, Fit) and loads it. The load failed with "mod state
   'mm1.weapons' is incompatible; nothing loaded". The save was made with
   the default mod set and loaded in a run with possibly different weapon
   mod settings. *Try:* save state in widescreen 32:9, change the
   widescreen mode, load it; then try again after toggling Quick weapon
   switching.

**Checks not run (items 9–11).**

9. **`protoman/continuation.py`:** needs a special test build
   (`-DMM1_TEST_NMI_CONTINUATION=ON`) that injects a frame wait into Proto
   Man's shot reflection, to test save/load at that moment. Not a normal
   playable build; skip unless needed.
10. **`coop/net_seat.py`:** an online rollback session over a real LAN,
    run once per machine (seat 0 and seat 1, with bind/peer addresses). *Try:*
    online co-op between two copies (or two PCs) with simulated lag; both
    should stay in sync to the end.
11. **`widescreen/validate_rendering.py`:** needs the Python package Pillow,
    not installed. Checks enemy and bullet wrapping at the widescreen edges,
    HUD position and border colours. *Try:* in widescreen, let enemies and
    bullets cross the screen edges; nothing should be cut off or doubled,
    and the HUD should stay in place.
