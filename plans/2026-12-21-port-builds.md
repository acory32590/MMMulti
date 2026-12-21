# 2026-12-21 — Build all six ports, then on one nesrecomp

**Status:** Approved, 2026-12-21.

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

(Filled in afterwards.)
