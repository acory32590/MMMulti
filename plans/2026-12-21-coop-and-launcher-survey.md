# 2026-12-21 — Co-op and launcher survey, all six games

**Status:** Draft (round 1).

Moved here from `plans/2026-12-15-upstream-survey.md`, task 6 (MM5 comparison
and launcher), widened from one MMC3 game to all six: each game's co-op code
is separate work, so plan 5 needs all of them. It is best done after plan 2,
so findings can be checked by running the games, and can overlap plan 3.

## Goals

1. **Co-op in MM1, MM3, MM4, MM5 and MM6.** Every port already has co-op:
   `mm1_coop.c` and `mm3_coop.c` at the repo root (with `mm1_coop_menu.c` and
   `mm3_coop_menu.c`), and `src/mm4_coop.c`, `src/mm5_coop.c` and
   `src/mm6_coop.c`. (Round 1 of this plan said MM1 and MM3 had none; that
   came from searching `src/` only.) Find out:
   - whether the five share one design with MM2's, and what differs;
   - where each assumes two players (arrays, loops, partner expressions,
     HUD, camera, object slots), counted as for MM2;
   - how each handles the MMMulti co-op rules in DESIGN.md (room transitions,
     respawn, fast forward, screen edges), so the MM2 fixes can be ported.
2. **Maturity of each co-op.** Rate each game's co-op from its tests and
   docs (what is covered, what is bypassed or missing), so plan 5 knows how
   much rework each game needs.
3. **Launcher.** How the ports use recomp-ui, which parts are game-specific
   (game info, mod pages, menus), and what one launcher for six games needs.
4. **Per-game details plan 5 needs:** netplay settings, save-state
   extensions, mod dependencies (co-op requiring Proto Man and No sprite
   flicker), and the object-slot budget for four players.

## Non-goals

- Writing co-op code or porting the MM2 fixes (plan 5 and later).
- Human co-op playtests of MM1 and MM3–MM6. A short automated co-op run per game is
  in scope if plan 2 leaves the games built.

## Approach

1. For MM2 (done in the survey) and each of MM1 and MM3–MM6, read the co-op sources
   and docs, and fill one comparison table: two-player assumptions, object
   slot contract, transitions, respawn, HUD, netplay, save states.
2. Run each game's co-op QA routes, if it has them, with plan 2's builds.
3. For each game, list the game systems its co-op touches, with addresses
   from plan 3's symbols where ready.
4. Read the recomp-ui integration in each port: game info, mod providers,
   menu items, title-specific pages.

## Open questions

1. **Scope.** All six games, as above. *Developer answer:* agreed
   2026-12-21 (widened from MM5 only).
2. **Does the shared engine lineage show?** DESIGN.md notes MM3–MM6 share an
   engine lineage, and nesrecomp has shared Mega Man content
   (`content/megaman/megaman.cmake`, included by MM1 and MM4–MM6). To be
   answered by the survey: how much co-op code is shared there.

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
