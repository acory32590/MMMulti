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
5. **Which MM2 fixes apply to which game.** Fill the table in
   [MM2 fixes in the other games](#mm2-fixes-in-the-other-games), so plan 5
   can turn each "needs the fix" cell into a per-game patch.

## Non-goals

- Writing co-op code or porting the MM2 fixes (plan 5 and later). This plan
  only finds which fixes each game needs.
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
5. For each MM2 fix (`patches/mm2/README.md`), check each game: read its
   co-op code for the same situation, and where a game has a co-op QA route
   or test for it, run it with plan 2's builds. Mark each cell in the table
   below.

## MM2 fixes in the other games

Each cell is one of:

- **needs the fix:** the game has the same problem (cite the code or a run);
- **handled:** the game's co-op already does it (cite the code, test or doc);
- **not possible:** the situation can't happen in that game (cite why);
- **unknown:** not checked yet. All cells start here.

Gameplay fixes live in each port's own co-op code, so each one is rewritten
for that game. The engine and launcher fixes are in nesrecomp and recomp-ui:
all six games now share nesrecomp `5f75fee` (plan 2), so `patches/mm2/nesrecomp.patch`
should apply as-is; recomp-ui differs (the five pin `a7b9571`, MM2 `cd56e05`),
so the recomp-ui half waits for goal 3. Those rows still need each game's co-op
code and manifests to use them.

| MM2 fix | What to check in each game | MM1 | MM3 | MM4 | MM5 | MM6 |
|---------|----------------------------|-----|-----|-----|-----|-----|
| **Pit death** | A player who falls into a pit dies instead of being held at the bottom edge. | unknown | unknown | unknown | unknown | unknown |
| **Ladder exits** | Climbing a ladder into the room above works; a climber is held below the top only where there is no exit. | unknown | unknown | unknown | unknown | unknown |
| **Instant room loading** | Whether room transitions freeze while the next room is drawn, in co-op. | unknown | unknown | unknown | unknown | unknown |
| **Respawn at checkpoints option** | Whether a dead player rejoins at a checkpoint, and whether it can be turned off. | unknown | unknown | unknown | unknown | unknown |
| **Smooth transitions** | During a room transition the picture follows the game's scroll, not the players. | unknown | unknown | unknown | unknown | unknown |
| **No jump ceiling** | Jumps can go above the top of the screen with both players alive. | unknown | unknown | unknown | unknown | unknown |
| **Leftward transitions** | Not possible in MM2; check whether each game has leftward room exits, and how its co-op handles them. | unknown | unknown | unknown | unknown | unknown |
| **Slide keeps a held charge** | Holding B through a slide doesn't fire a regular shot when the slide ends (games with slide and charge, native or backported). | unknown | unknown | unknown | unknown | unknown |
| **Disable fast forward option** | Fast forward blocked in local co-op by default. Engine part in `nesrecomp.patch`; each game's co-op code must veto it. | unknown | unknown | unknown | unknown | unknown |
| **Gameplay menu order** | The co-op-related features first, in an agreed order. Needs the recomp-ui part (goal 3) and each game's manifests. | unknown | unknown | unknown | unknown | unknown |
| **No longer experimental** | Which features each game still marks experimental, for the developer to decide. | unknown | unknown | unknown | unknown | unknown |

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
