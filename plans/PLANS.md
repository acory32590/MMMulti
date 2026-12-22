# Plans

The plans in the order we work on them, plus action items that come up along
the way. Each plan's own file holds the detail; this page is the index. Update
it when a plan's status changes or a new item appears.

## Plans, in order

| # | Plan | Status |
|---|---|---|
| 1 | [Upstream survey and MM2 build](2026-12-15-upstream-survey.md) | Done |
| 2 | [Build all six ports, then on one nesrecomp](2026-12-21-port-builds.md) | Done: nesrecomp `5f75fee` works for all six |
| 2b | [MM5 cycle seed file](2026-12-21-mm5-cycle-seeds.md) | Done: 100% compiled in every MM5 check |
| 3 | [Disassemblies and symbols for MM1 and MM3–MM6](2026-12-21-disassemblies-and-symbols.md) | Done: all six rebuild our ROMs; symbols and RAM names for MM1–MM5, labels only for MM6 |
| 4 | [Co-op and launcher survey, all six games](2026-12-21-coop-and-launcher-survey.md) | Approved 2026-12-22. Next up |
| 5 | [Integration design: one program, six games, four players](2026-12-21-integration-design.md) | Draft; starts after plans 2, 3 and 4 |

## Open action items

- **Compare recomp-ui versions.** Deferred from plan 2; now plan 4, goal 3
  (MM2's `cd56e05` is 100 commits ahead of the five's `a7b9571`).
- **Pillow not installed.** Needed only by MM1's
  `widescreen/validate_rendering` (item 11 below); left for plan 5
  (decided 2026-12-22).

## Co-op maturity rating

How plan 4 rates each game's co-op, so plan 5 can size the rework per game.
Each rating cites its evidence (tests and their results, docs, playtests,
code), and comes with the number of fixes the game needs: the rows marked
"needs the fix" in plan 4's two fix tables.

| Rating | Meaning |
|--------|---------|
| **Solid** | Tests cover room transitions, death and respawn, and the HUD, and they pass; no known co-op bugs open. |
| **Partial** | Some of those are covered, or known co-op bugs are open. |
| **Thin** | Little test coverage of co-op. |

Passing parity checks alone don't count as coverage of behaviour (plan 4,
Approach step 2): a test counts when it checks what co-op does.

| Game | Rating | Fixes needed | Evidence |
|------|--------|--------------|----------|
| MM1 | not rated yet | | |
| MM2 | not rated yet | | |
| MM3 | not rated yet | | |
| MM4 | not rated yet | | |
| MM5 | not rated yet | | |
| MM6 | not rated yet | | |

## To revisit later

### MM1 co-op fixes to retest by hand (PR #13)

Both fixes were verified on replays of the playtest recordings; confirm them
in play. Details are in `patches/mm1/README.md`.

- **Charge through a heal.** Pick up health while holding a charge, in co-op
  and solo. The shot should fire only when B is released.
- **Partner after a boss clear.** Let the partner die during a boss fight,
  beat the boss, start the next stage. The partner should arrive normally and
  be able to move.

### MM5 co-op fixes to retest by hand

Fixes from the two MM5 co-op playtests (PR #17), verified on replays of their
recordings and by the checks. Testing them by hand is on hold: these bugs are
in MM5's own co-op and shared-view code, not the seed file, and more may turn
up in later playtests, so retest them all together then. Details are in
`patches/mm5/README.md`.

- **Boss intro.** Pick any stage: the boss's whole body draws correctly
  during the intro (no scrambled lower half).
- **Music after a co-op death.** Let one player die while the other lives,
  once from damage and once in a pit: the music keeps playing. If both die,
  the music stops and restarts with the checkpoint, as before.
- **Shared view edges.** In shared view, walk the players apart to both
  screen edges, on several screens of a stage: no black strip, and the
  terrain at the sides continues the middle (the same platforms and spikes
  as when you walk there). Both players drawn in full.
- **After climbing between screens.** In Star Man's stage, climb out of the
  shaft and keep going: the drawn terrain matches where you can stand, the
  spikes are visible, and no enemy stands in mid-air. Also try single player
  in widescreen.
- **Not yet looked at.** In the second playtest's replay, about 50 frames
  still show small terrain differences at the sides of the shared view (from
  about frame 1,300), and the boss room at the end differs widely; the boss
  room is probably the climbing bug carried forward. The session's log also
  ends at frame 8,700 with no exit line: check whether the game crashed.

### MM1 test failures from plan 2

MM1's own test scripts had 11 checks that didn't pass. They fail the same way
on MM1's pinned engine and on the shared one, so they come with the upstream
port and don't block any plan. Fix one sooner if it gets in the way of
playtesting. Full detail, with what to try in the game for each, is in plan 2's
section "MM1 tests to confirm".

| Item | Test | Short version | Likely home |
|---|---|---|---|
| 1 | `coop/boss_ai` | Test expects an older, still-buggy build; probably fine | Quick check by hand |
| 2 | `coop/shared_camera` | Same | Quick check by hand |
| 3 | `coop/wily_scroll` | Same | Quick check by hand |
| 4 | `coop/controls` | Only the code trace differs; test probably outdated | Plan 4, or update the test |
| 5 | `coop/net_admission` | After a refused online join: ROM re-check and offline timing | Plan 4 |
| 6 | `protoman/validate` | Proto Man area differs in widescreen Fit | Plan 4 or 5 |
| 7 | `widescreen/validate` | Widescreen not on by default; MMMulti plans it off anyway | Plan 5 |
| 8 | `widescreen/validate_window` | Save state refused across mod settings (`mm1.weapons`) | Plan 5 |
| 9 | `protoman/continuation` | Needs a special test build; not run | Only if needed |
| 10 | `coop/net_seat` | Online co-op over LAN with lag; not run | Plan 4 |
| 11 | `widescreen/validate_rendering` | Needs Pillow (not installed); not run | Plan 4 or 5 |

### MM5 seed coverage beyond the checks (plan 2b)

MM5's seed list comes from its 21 checks, which run 100% compiled, but they
don't visit every stage. To compile the rest, record a full play-through by
hand and replay it with `--miss-log`, then rerun `tools/cycle_seeds.py`
(plan 2b, open question 2, option B). Only matters if MM5 shows slowdown in
stages the checks miss.
