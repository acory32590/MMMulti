# Plans

The plans in the order we work on them, plus action items that come up along
the way. Each plan's own file holds the detail; this page is the index. Update
it when a plan's status changes or a new item appears.

## Plans, in order

| # | Plan | Status |
|---|---|---|
| 1 | [Upstream survey and MM2 build](plan-01-2026-12-15-upstream-survey.md) | Done |
| 2 | [Build all six ports, then on one nesrecomp](plan-02-2026-12-21-port-builds.md) | Done: nesrecomp `5f75fee` works for all six |
| 2b | [MM5 cycle seed file](plan-02b-2026-12-21-mm5-cycle-seeds.md) | Done: 100% compiled in every MM5 check |
| 3 | [Disassemblies and symbols for MM1 and MM3–MM6](plan-03-2026-12-21-disassemblies-and-symbols.md) | Done: all six rebuild our ROMs; symbols and RAM names for MM1–MM5, labels only for MM6 |
| 4 | [Co-op and launcher survey, all six games](plan-04-2026-12-21-coop-and-launcher-survey.md) | Done: 3 fixes needed in every game (checkpoint-respawn option, fast forward, menu order); maturity rated below; one recomp-ui for all six |
| 5 | [One program: six games in one executable](plan-05-2026-12-21-integration-design.md) | Done: design written, built in plan 5b |
| 5b | [Build the one program](plan-05b-2026-12-22-build-one-program.md) | Done: all six games in one program; automated and by-hand tests pass |
| 6 | [Co-op rules in every game](plan-06-2026-12-22-coop-rules-in-every-game.md) | Done: same options, names and shared-screen rules in all six games; its leftover checks were done in plan 7 |
| 6b | [Proto Man's own Rush suits, MM6](plan-06b-2026-12-28-proto-man-rush-suits.md) | Done and tested by hand 2026-12-28 |
| 7 | [Open co-op checks](plan-07-2026-12-22-coop-open-checks.md) | Done 2026-12-29: open cells and leftover checks settled, bugs found on the way fixed; "experimental" labels removed. Rematch teleporters need both players in every game |
| 8 | [One launcher for six games](plan-08-2026-12-22-one-launcher.md) | Online fixes (goals 8-12) merged 2026-12-30 (PR #58) and tested between two real computers; the low picture rate found there is fixed and confirmed on v0.2. The launcher itself: goals reworked 2027-01-01 (ROM folder, lobby controls, Ready button, volume slider); all five chunks (volume slider, ROM folder, lobby controls, Ready button, return to the launcher) built; they are tested by hand together at the end |
| 9 | [Eight-player co-op design](plan-09-2026-12-22-eight-player-coop.md) | Draft 2026-12-22, raised from four to eight players 2027-01-01, waiting for review. For **v1.0** |

Plans 5–9 were one plan until 2026-12-22 (plan 5, "Integration design"),
split so each can be done on its own.

**Milestones** (developer, 2026-12-30; v1.0 raised from four to eight players
2027-01-01): v1.0 is the first release with eight-player co-op, v2.0 the first with Chaos Coop, which has no plan yet.
`DESIGN.md` describes both.

## Open action items

None.

## Co-op maturity rating

How far each game's co-op can be trusted, so plan 9 can size the rework per
game. Plan 4 set the first ratings (2026-12-21); these are from the end of plan
7 (2026-12-29).

| Rating | Meaning |
|--------|---------|
| **Solid** | Tests cover room transitions, death and respawn, and the HUD, and they pass; no known co-op bugs open. |
| **Partial** | Some of those are covered, or known co-op bugs are open. |
| **Thin** | Little test coverage of co-op. |

Passing parity checks alone don't count as coverage of behaviour (plan 4,
Approach step 2): a test counts when it checks what co-op does.

| Game | Plan 4 | Now | Why |
|------|--------|-----|-----|
| MM1 | Partial | **Partial** | The most co-op tests. Three of them expect an older build and wait for a quick check by hand (items 1-3 below); two more are for online play. |
| MM2 | Partial | **Solid** | Most human playtesting. Room changes, boss clears and health bars are tested; respawn was tested by hand. |
| MM3 | Thin | **Solid** | Tests for respawn, boss doors, held charges, the shared screen, Rush and the picture. Playtested. |
| MM4 | Thin | **Partial** | Tests for respawn, boss doors, held charges, room changes, teleporters and enemies on the shared screen. Playtested. Missing enemies and the hidden boss bar found on v0.2 are fixed, to be retested. Open: a partner at the left edge can stop the other just before a right-hand exit. |
| MM5 | Partial | **Partial** | Tests for room changes, respawn, boss clears and teleporters. Playtested. The retest list below is still open. |
| MM6 | Thin | **Solid** | Tests for respawn, boss doors, held charges, the shared screen, suits and teleporters. Playtested. |

All six games also pass this repository's checks of the shared view and of
boss clears. The fixes plan 4 listed are done in every game (plan 6).

## To revisit later

### MM1 co-op fixes to retest by hand (PR #13)

Both fixes were verified on replays of the playtest recordings; confirm them
in play. Details are in `patches/mm1/README.md`.

- **Charge through a heal.** Pick up health while holding a charge, in co-op
  and solo. The shot should fire only when B is released.
- **Partner after a boss clear.** Let the partner die during a boss fight,
  beat the boss, start the next stage. The partner should arrive normally and
  be able to move. Plan 7's `tools/boss_clear_check.py` now checks this, so
  retesting by hand is optional.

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
- **Boss rematches (new, plan 7).** In the last stage, stand in a teleporter
  with one player: nothing happens but a message. Then with both: both arrive,
  each with their own health and weapon energy.
- **After climbing between screens.** In Star Man's stage, climb out of the
  shaft and keep going: the drawn terrain matches where you can stand, the
  spikes are visible, and no enemy stands in mid-air.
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
| 4 | `coop/controls` | Done in plan 7: the test no longer compares the code trace, and passes | Done |
| 5 | `coop/net_admission` | After a refused online join: ROM re-check and offline timing | Plan 9 (netplay) |
| 6 | `protoman/validate` | Proto Man area differs in widescreen Fit | Dropped: no widescreen |
| 7 | `widescreen/validate` | Widescreen not on by default | Dropped: no widescreen |
| 8 | `widescreen/validate_window` | Save state refused across mod settings (`mm1.weapons`) | Dropped: no widescreen |
| 9 | `protoman/continuation` | Needs a special test build; not run | Only if needed |
| 10 | `coop/net_seat` | Online co-op over LAN with lag; not run | Plan 9 (netplay) |
| 11 | `widescreen/validate_rendering` | Needs Pillow (not installed); not run | Dropped: no widescreen |

### MM5 seed coverage beyond the checks (plan 2b)

MM5's seed list comes from its 21 checks, which run 100% compiled, but they
don't visit every stage. To compile the rest, record a full play-through by
hand and replay it with `--miss-log`, then rerun `tools/cycle_seeds.py`
(plan 2b, open question 2, option B). Only matters if MM5 shows slowdown in
stages the checks miss.
