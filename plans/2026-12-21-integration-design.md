# 2026-12-21 — One program: six games in one executable

**Status:** Draft (round 3, 2026-12-22): split into five plans so each can
be done on its own; see "Review, 2026-12-22". Waiting for review.

Moved here from `plans/2026-12-15-upstream-survey.md`, task 10. Approach A is
decided: six title modules linked against one shared nesrecomp, with per-game
code taken from the upstream ports.

This plan covers the program itself: versions, bringing in each game's code,
linking six games into one executable and choosing the game at startup. The
rest of the original plan 5 is now its own plan:

| Plan | Covers | Needs |
|------|--------|-------|
| 5 (this) | One executable for six games | — |
| 6 [Co-op rules in every game](2026-12-22-coop-rules-in-every-game.md) | The three missing fixes in MM1 and MM3–MM6 | — |
| 7 [Open co-op checks](2026-12-22-coop-open-checks.md) | Plan 4's unknown cells, MM1 test item 4 | — |
| 8 [One launcher](2026-12-22-one-launcher.md) | Game select, ROM checks, mods, settings and defaults | 5 |
| 9 [Four-player co-op design](2026-12-22-four-player-coop.md) | Roster, seats, netplay, P1–P4 labels, order of work | 5, 6 |

**Starting point (2026-12-22).** Plans 2, 2b, 3 and 4 are done:

- **nesrecomp:** all six ports build and pass their checks on `5f75fee`
  (plan 2). MM2 already uses it, and `patches/mm2/nesrecomp.patch` applies
  to it cleanly.
- **recomp-ui:** the five other ports build and pass identically on MM2's
  `cd56e05` plus `patches/mm2/recomp-ui.patch` (plan 4, goal 3).
- **Symbols:** verified disassemblies and `symbols.sym` exist for all six;
  use ours for MM1–MM5 and the port's own names for MM6 (plan 3).
- **Co-op:** every game has 2-player co-op of the same design. Each needs
  the same three MMMulti fixes (checkpoint-respawn option, disable fast
  forward, menu order). Maturity: MM1, MM2, MM5 Partial; MM3, MM4, MM6 Thin
  (plan 4, PLANS.md).

## Goals

1. **One nesrecomp and one recomp-ui version** for all six games, and how
   they are pinned and patched: nesrecomp `5f75fee` plus MM2's patch, and
   recomp-ui `cd56e05` (or newer) plus MM2's patch (plans 2 and 4).
2. **How each game's code comes in** from its port (open question 2), and
   where MMMulti's own code lives.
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
     (`runner/cyc/cyc_host_extras.h`). One program needs a dispatcher there,
     plus a way to register each game's mods and hooks only for the game
     being played.
4. **A two-game prototype** (open question 3): MM2 and MM4 in one
   executable, local only, to show whether the design holds before it is
   written down.
5. **Build settings** (from plan 2's issues, agreed 2026-12-21):
   - developer builds set `-DNESRECOMP_DEBUG_TCP=ON` explicitly, in every
     build folder: `5f75fee`'s `AUTO` turns the TCP debug server off in
     windowed Release builds, the test scripts need it, and plan 4's
     recomp-ui builds hit this again (MM1's `coop-view_window`);
   - games are compiled one at a time, not in parallel, to avoid the MSVC
     out-of-memory internal compiler error seen in plan 2.
6. **Symbols for patching** (from plan 3): use our `symbols.sym` for
   MM1–MM5 and the port's own names for MM6. `symbols.sym` keys on the
   16-bit address only, so banked addresses ($8000–$BFFF) can show another
   bank's name; look them up in the `.lbl` files (plan 4, goal 1).
7. **Update DESIGN.md:** the architecture section and repository layout
   for one program.

## Non-goals

- The launcher's game-select screen and settings (plan 8); the prototype
  starts a game from the command line.
- Co-op changes of any kind (plans 6, 7 and 9).
- Committing the prototype: it is evidence for the design.

## Approach

1. Write down the versions and patches (goal 1) and settle open question 2.
2. Build the prototype: MM2 and MM4 in one executable on the shared
   versions, through the multi-image path, with a stand-in dispatcher for
   `cyc_host_extras`. Record every change it needed in nesrecomp, the ports
   or the build.
3. Run each game's port checks on the prototype, choosing the game by
   command line, and compare with plan 4's builds (`tools/port_checks.py
   compare`).
4. Write the design from what the prototype showed: linking, game select,
   per-game mods and hooks, settings and save files per game, then update
   DESIGN.md (goal 7).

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
2. **Submodules or vendored copies** of the ports' game code? Submodules keep
   the upstream history and the pin-and-patch workflow; vendoring makes
   larger changes easier. Plan 4's evidence: today's patches are small (MM1
   15 changed lines, MM5 76, MM2 148 plus 21 for nesrecomp and recomp-ui),
   but 4-player co-op (plan 9) touches every two-player site in every game's
   co-op, which will be far larger than a patch file handles well.
   *Options:* (a) submodules plus patches throughout; (b) submodules plus
   patches for now, then **forks** of the six ports in your GitHub account
   for 4-player work (history kept, upstream changes merged in when
   wanted); (c) vendor the game code now. *Recommendation:* (b). Forking
   creates repos in your account, so it would be your call when the time
   comes.
3. **A two-game prototype build?** Nobody has linked two different games
   together. *Options:* (a) as part of this plan, a local-only build of MM2
   and MM4 in one executable, nothing committed; (b) leave it to an
   implementation plan. *Recommendation:* (a): it's short, and it shows
   early whether the multi-image path needs changes in nesrecomp.

## Affected games

All six for the design; MM2 and MM4 for the prototype.

## Testing

- The prototype passes each game's port checks with the same results and
  frame hashes as plan 4's separate builds of that game.
- The design cites its evidence (plan findings, files and lines, counts).

## Risks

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

## Outcome

(Filled in afterwards.)
