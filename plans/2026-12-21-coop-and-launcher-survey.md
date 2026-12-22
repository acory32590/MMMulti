# 2026-12-21 — Co-op and launcher survey, all six games

**Status:** Approved, 2026-12-22 (round 2: updated after plans 2, 2b and 3
finished; see "Review, 2026-12-22").

Moved here from `plans/2026-12-15-upstream-survey.md`, task 6 (MM5 comparison
and launcher), widened from one MMC3 game to all six: each game's co-op code
is separate work, so plan 5 needs all of them.

**Starting point (2026-12-22).** Plans 2, 2b and 3 are done:

- All six ports build here, on their own nesrecomp and on the shared
  `5f75fee`; `tools/port_checks.py` results are in `build/port-checks/`.
- MM1 and MM5 carry MMMulti co-op fixes from playtests (`patches/mm1/`,
  `patches/mm5/`). Survey those two games **with the patches applied**, the
  code we will build on.
- Plan 3's `symbols.sym` (with RAM names) exists for MM1–MM5 in `disasm/`.
  MM6's disassembly names nothing, so for MM6 use the port's own source.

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
   much rework each game needs. Use the scale in `plans/PLANS.md`, "Co-op
   maturity rating", and record each game's rating there too.
3. **Launcher.** How the ports use recomp-ui, which parts are game-specific
   (game info, mod pages, menus), and what one launcher for six games needs.
   This includes the open action item from plan 2, **compare recomp-ui
   versions**: MM2 pins `cd56e05`, the other five `a7b9571`, and `cd56e05` is
   100 commits ahead (66 files changed; GitHub compare, 2026-12-22). Find out
   whether the five run on `cd56e05` (plus `patches/mm2/recomp-ui.patch`), as
   plan 2 did for nesrecomp, so plan 5 can pick one version.
4. **Per-game details plan 5 needs:** netplay settings, save-state
   extensions, mod dependencies (co-op requiring Proto Man and No sprite
   flicker), and the object-slot budget for four players.
5. **Which MM2 fixes apply to which game.** Fill the table in
   [MM2 fixes in the other games](#mm2-fixes-in-the-other-games), so plan 5
   can turn each "needs the fix" cell into a per-game patch.
6. **Which MM1 and MM5 playtest fixes apply to the other games.** Same, for
   the table in [Playtest fixes in the other games](#playtest-fixes-in-the-other-games).
7. **MM1 test items handed to plan 4.** `plans/PLANS.md` ("MM1 test failures
   from plan 2") gives this plan items 4 (`coop/controls`), 5
   (`coop/net_admission`), 10 (`coop/net_seat`), and shares 6
   (`protoman/validate`) and 11 (`widescreen/validate_rendering`) with plan
   5. For each, say whether it is a real co-op problem, an outdated test, or
   out of scope, and update PLANS.md.

## Non-goals

- Writing co-op code or porting the MM2 fixes (plan 5 and later). This plan
  only finds which fixes each game needs.
- New human co-op playtests. The MM1 and MM5 playtests already done count as
  evidence; their open retests stay in PLANS.md. Short automated runs are in
  scope (open question 3).

## Approach

1. For MM2 (done in the survey) and each of MM1 and MM3–MM6, read the co-op sources
   and docs, and fill one comparison table: two-player assumptions, object
   slot contract, transitions, respawn, HUD, netplay, save states.
2. **Use plan 2's check results; don't rerun them.** Every port's co-op
   checks already ran in plan 2: MM1's co-op tests (33 pass, 5 fail, 1
   skipped) and the co-op QA routes of MM3 (16), MM4 (11), MM5 (11) and MM6
   (12), all with native/interpreter parity. Parity shows the recompiled
   game matches the interpreter, **not that co-op behaves correctly**: MM5's
   11 co-op routes passed, yet two playtests found four co-op bugs. So the
   routes count as coverage evidence for goal 2, not as proof that a fix
   is "handled".
3. For each game, list the game systems its co-op touches, with names and
   addresses from plan 3's `symbols.sym` (MM1–MM5) or the port's source
   (MM6).
4. Read the recomp-ui integration in each port: game info, mod providers,
   menu items, title-specific pages.
5. For each MM2 fix (`patches/mm2/README.md`) and each MM1/MM5 playtest fix,
   check each game: read its co-op code for the same situation, and where a
   game has a co-op test that exercises it, cite the test and its plan 2
   result. Where reading the code leaves a cell unclear, a short automated
   run may settle it (open question 3). Mark each cell.
6. **recomp-ui:** build each of the five against `cd56e05` with MM2's
   recomp-ui patch, in separate build folders, and rerun `port_checks.py`
   and `compare` against plan 2's results, as plan 2 did for nesrecomp.
7. **MM1 items:** reread each test against the patched MM1 code, decide as
   goal 7 says, and record it in PLANS.md.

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

## Playtest fixes in the other games

Fixes MMMulti made after playtesting MM1 and MM5 (`patches/mm1/README.md`,
`patches/mm5/README.md`). The same cell values as above; the game the fix
came from is marked **fixed**.

| Playtest fix | What to check in each game | MM1 | MM2 | MM3 | MM4 | MM5 | MM6 |
|--------------|----------------------------|-----|-----|-----|-----|-----|-----|
| **A refill keeps a held charge** (MM1) | Picking up energy while charging doesn't fire the charged shot when the refill ends (games with charge, native or backported). | fixed | unknown | unknown | unknown | unknown | unknown |
| **Partner revives after a stage clear** (MM1) | A partner who was dead at a boss clear arrives and can move at the next stage. | fixed | unknown | unknown | unknown | unknown | unknown |
| **Boss intro sprites** (MM5) | With no-flicker or co-op, boss intro art draws whole (sprite capture uses the CHR banks the game sets). | unknown | unknown | unknown | unknown | fixed | unknown |
| **Music after one player dies** (MM5) | The music keeps playing when one player dies and the other lives. | unknown | unknown | unknown | unknown | fixed | unknown |
| **Shared view terrain** (MM5) | In shared view, the sides rebuilt from the level map line up with the picture on every screen. | unknown | unknown | unknown | unknown | fixed | unknown |
| **Camera re-centring keeps the scroll state** (MM5) | When co-op moves the camera for a room exit, the game's own scroll counters stay valid (check vertical rooms). | unknown | unknown | unknown | unknown | fixed | unknown |

## Open questions

1. **Scope.** All six games, as above. *Developer answer:* agreed
   2026-12-21 (widened from MM5 only).
2. **Does the shared engine lineage show?** DESIGN.md notes MM3–MM6 share an
   engine lineage, and nesrecomp has shared Mega Man content
   (`content/megaman/megaman.cmake`, included by MM1 and MM4–MM6). *Partly
   answered 2026-12-22:* `content/megaman/` at `5f75fee` holds no co-op
   code, only the Proto Man sprite atlas and MM4-derived audio and charge
   data. Whether the five `*_coop.c` files share a design among themselves
   is left to the survey (goal 1).
3. **Short automated runs for unclear cells.** Where the code doesn't settle
   a cell, may the survey write a short co-op input route (a few hundred
   frames, in the port's existing route format) and run it with the
   developer builds? Routes are inputs only, not ROM data, but they'd live
   in `build/` and not be committed. *Recommendation:* yes, only for cells
   reading leaves unclear, and only local. *Developer answer (2026-12-22):*
   yes.
4. **Pillow for MM1 item 11.** `widescreen/validate_rendering` needs Pillow,
   which isn't installed. *Recommendation:* don't install it now. DESIGN.md
   plans widescreen off by default, so leave item 11 to plan 5.
   *Developer answer (2026-12-22):* agreed; don't install it for now.
5. **Maturity scale for goal 2.** *Recommendation:* three levels per game,
   each with its evidence: **solid** (tests cover transitions, death and
   respawn, and the HUD, and pass), **partial** (some covered, or known
   bugs), **thin** (little coverage). Plus a count of rows marked "needs the
   fix" in both tables. *Developer answer (2026-12-22):* yes; the scale is
   kept in `plans/PLANS.md` under "Co-op maturity rating".

## Affected games

All six; MM2's survey findings are the reference.

## Testing

Every claim cites a file and line, a count from a command that ran, or a QA
route result. Anything not checked is **unknown**.

## Review, 2026-12-22

What changed from round 1, after plans 2, 2b and 3:

- **Starting point** added: builds and check results exist, MM1 and MM5 are
  surveyed with MMMulti's patches, symbols are ready except for MM6.
- **QA routes** (Approach step 2) already ran in plan 2. They prove parity,
  not co-op behaviour, so they can't mark a fix as handled on their own.
- **Goal 6 and a second table** for the MM1 and MM5 playtest fixes: the
  same bugs may exist in the other games.
- **Goal 7** takes over the MM1 test items PLANS.md gives to plan 4.
- **Goal 3** now holds the recomp-ui comparison (an open action item since
  plan 2), with its size measured: 100 commits.
- **Open question 2** partly answered; questions 3–5 are new.
- **Non-goals** wording: human playtests of MM1 and MM5 already happened;
  their findings are evidence here.

## Risks

- **MM4–MM6 co-op may be less mature than MM2's** (MM2 is v1.0.2, the others
  v0.3.0). Record gaps instead of fixing them here.
- **Pins move.** Findings are tied to the commits in `upstream.toml`.
- **recomp-ui's 100 commits** may change mod manifests or menus the five
  ports rely on, so they may not build on `cd56e05` without changes. Record
  what breaks; fixing it is plan 5's choice.
- **MM6's co-op is surveyed without disassembly names**, so its cells may
  take longer to settle and lean on its port source and routes.

## Outcome

(Filled in afterwards.)
