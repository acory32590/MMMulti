# 2026-12-22 — Open co-op checks

**Status:** Draft, 2026-12-22. Split from plan 5 (goal 7). Starts after
plan 5b, so its runs use the combined program.

Plan 4 settled most cells of its two fix tables by reading code, plus one
short run. The cells left "unknown" need longer runs. This plan runs them,
fixes what turns out to need fixing, and updates MM1's one outdated test.

## Goals

1. **Settle plan 4's unknown cells**, each with a run:

   | Cell | Games | What the run shows |
   |------|-------|--------------------|
   | Instant room loading | MM1, MM6 | Whether a room transition pauses before scrolling (MM1's up/down transitions "scroll a whole room in with rendering held", ENGINE.md §10; MM6 has no notes). |
   | Leftward transitions | MM4 | Whether any MM4 stage has a leftward exit; MM4 shares MM5's engine, but its co-op handles only right and vertical exits (`mm4_coop.c:686–700`). |
   | Camera re-centring keeps the scroll state | MM3 | Whether moving the camera in a vertical room keeps the column cursor (MM3 rewrites it, `mm3_coop.c:321–335`, as MM5 did before its fix). |
   | Shared view terrain | MM6 | Whether the rebuilt sides match on odd screens (MM6 uses the 512-pixel comparison that broke MM5, `mm6_world.c:69`, `:98`). |
   | Partner revives after a stage clear | MM2–MM6 | Whether a partner who was dead at the boss can move in the next stage (MM1's bug: a leftover animation timer). |

2. **Fix what needs fixing,** as MMMulti patches, with a check that shows
   the fix. A cell that is "not possible" or already handled just gets its
   evidence recorded.
3. **MM1 test item 4 (`coop/controls`):** update the test to compare frame
   hashes without the execution-trace field, so it checks what it means to
   (P2 moves, the game state doesn't change), and record it in
   `patches/mm1/`.

## Non-goals

- New co-op features (plans 6 and 9).
- The other MM1 test items: 5 and 10 are netplay (plan 9); 6, 7, 8 and 11
  are widescreen and settings (plan 8).

## Approach

1. **Routes:** write a short input route per cell, as plan 4 did for MM4's
   terrain (`build/plan4/mm4/`), using each port's `qa_route.py`. Where a
   cell needs a state deep in a game (a boss clear with the partner dead),
   start from a save state recorded once by hand, kept local (save states
   are ROM-derived).
2. **Measure, don't eyeball:** each run records a number that decides the
   cell (frames between exit and scroll; the camera column cursor; MM6's
   `--world-audit`-style comparison if it has one, otherwise a picture
   compare; the partner's position and state).
3. **Record** the result in plan 4's tables (with a note that plan 7
   settled it) and in this plan's Outcome.

## Open questions

1. **Save states for the boss-clear runs:** five games need a boss fight
   reached with the partner dead. *Options:* (a) you record one save state
   per game before a boss, kept local; (b) I write routes that play there
   from the stage start, which is slower to write and to run.
   *Recommendation:* (a), about five minutes per game for you. States load
   across builds (plan 5b, Risks), so they keep working after a fix unless
   the fix changes what co-op saves.
2. **MM1's test lives in the port.** Updating it means an MMMulti patch to
   MM1's tests. *Recommendation:* yes, in `patches/mm1/`; nothing goes
   upstream.

## Affected games

All six: MM1 (room loading, test 4), MM2–MM6 (partner revival), MM3, MM4,
MM6 (their cells).

## Testing

- Each cell's run is repeatable from its route (and save state), and its
  measured value is recorded.
- Each fix: the same run before and after, plus the game's port checks
  unchanged apart from the fix.
- MM1's `coop/controls` passes.

## Outcome

(Filled in afterwards.)
