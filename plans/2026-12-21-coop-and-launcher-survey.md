# 2026-12-21 — Co-op and launcher survey, all six games

**Status:** Draft (round 1).

Moved here from `plans/2026-12-15-upstream-survey.md`, task 6 (MM5 comparison
and launcher), widened from one MMC3 game to all six: each game's co-op code
is separate work, so plan 5 needs all of them. It is best done after plan 2,
so findings can be checked by running the games, and can overlap plan 3.

## Goals

1. **MM4, MM5 and MM6 co-op.** Each already has co-op (`src/mm4_coop.c`,
   `mm5_coop.c`, `mm6_coop.c`). Find out:
   - whether the three share one design with MM2's, and what differs;
   - where each assumes two players (arrays, loops, partner expressions,
     HUD, camera, object slots), counted as for MM2;
   - how each handles the MMMulti co-op rules in DESIGN.md (room transitions,
     respawn, fast forward, screen edges), so the MM2 fixes can be ported.
2. **MM1 and MM3 co-op.** Neither has co-op. Estimate what building it takes,
   using MM2's design as the template: per-player RAM, object slots, camera,
   transitions, HUD.
3. **Launcher.** How the ports use recomp-ui, which parts are game-specific
   (game info, mod pages, menus), and what one launcher for six games needs.
4. **Per-game details plan 5 needs:** netplay settings, save-state
   extensions, mod dependencies (co-op requiring Proto Man and No sprite
   flicker), and the object-slot budget for four players.

## Non-goals

- Writing co-op code or porting the MM2 fixes (plan 5 and later).
- Human co-op playtests of MM4–MM6. A short automated co-op run per game is
  in scope if plan 2 leaves the games built.

## Approach

1. For MM2 (done in the survey) and each of MM4–MM6, read the co-op sources
   and docs, and fill one comparison table: two-player assumptions, object
   slot contract, transitions, respawn, HUD, netplay, save states.
2. Run each game's co-op QA routes, if it has them, with plan 2's builds.
3. For MM1 and MM3, list the game systems co-op touches, with addresses from
   plan 3's symbols where ready, and rate each: reuse from MM2, adapt, or new.
4. Read the recomp-ui integration in each port: game info, mod providers,
   menu items, title-specific pages.

## Open questions

1. **Scope.** All six games, as above. *Developer answer:* agreed
   2026-12-21 (widened from MM5 only).
2. **Does MM3's engine lineage help?** DESIGN.md notes MM3–MM6 share an engine
   lineage. If MM4–MM6 share a co-op design, MM3 may reuse more of it than of
   MM2's. To be answered by the survey.

## Affected games

All six; MM2's survey findings are the reference.

## Testing

Every claim cites a file and line, a count from a command that ran, or a QA
route result. Anything not checked is **unknown**.

## Risks

- **MM4–MM6 co-op may be less mature than MM2's** (MM2 is v1.0.2, the others
  v0.3.0). Record gaps instead of fixing them here.
- **Pins move.** Findings are tied to the commits in `upstream.toml`.

## Outcome

(Filled in afterwards.)
