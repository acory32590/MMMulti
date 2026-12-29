# 2026-12-21 — Co-op and launcher survey, all six games

**Status:** Done, 2026-12-22; see "Outcome". (Approved 2026-12-22, round 2:
updated after plans 2, 2b and 3 finished; see "Review, 2026-12-22".)

Moved here from `plans/plan-01-2026-12-15-upstream-survey.md`, task 6 (MM5 comparison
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
| **Pit death** | A player who falls into a pit dies instead of being held at the bottom edge. | handled | handled | handled | handled | handled |
| **Ladder exits** | Climbing a ladder into the room above works; a climber is held below the top only where there is no exit. | handled | handled | handled | handled | handled |
| **Instant room loading** | Whether room transitions freeze while the next room is drawn, in co-op. | fixed (plan 7) | not possible | not possible | not possible | not possible: no pause (plan 7) |
| **Respawn at checkpoints option** | Whether a dead player rejoins at a checkpoint, and whether it can be turned off. | **needs the fix** | **needs the fix** | **needs the fix** | **needs the fix** | **needs the fix** |
| **Smooth transitions** | During a room transition the picture follows the game's scroll, not the players. | handled | handled | handled | handled | handled |
| **No jump ceiling** | Jumps can go above the top of the screen with both players alive. | handled | handled | handled | handled | handled |
| **Leftward transitions** | Not possible in MM2; check whether each game has leftward room exits, and how its co-op handles them. | handled | not possible | not possible; its one exit back works (plan 7) | handled | handled |
| **Slide keeps a held charge** | Holding B through a slide doesn't fire a regular shot when the slide ends (games with slide and charge, native or backported). | handled | not possible | not possible | not possible | not possible |
| **Disable fast forward option** | Fast forward blocked in local co-op by default. Engine part in `nesrecomp.patch`; each game's co-op code must veto it. | **needs the fix** | **needs the fix** | **needs the fix** | **needs the fix** | **needs the fix** |
| **Gameplay menu order** | The co-op-related features first, in an agreed order. Needs the recomp-ui part (goal 3) and each game's manifests. | **needs the fix** | **needs the fix** | **needs the fix** | **needs the fix** | **needs the fix** |
| **No longer experimental** | Which features each game still marks experimental, for the developer to decide. | Co-op | Co-op, Proto Man, Charged Mega Buster | Co-op, Proto Man | Co-op, Proto Man | Co-op |

## Playtest fixes in the other games

Fixes MMMulti made after playtesting MM1 and MM5 (`patches/mm1/README.md`,
`patches/mm5/README.md`). The same cell values as above; the game the fix
came from is marked **fixed**.

| Playtest fix | What to check in each game | MM1 | MM2 | MM3 | MM4 | MM5 | MM6 |
|--------------|----------------------------|-----|-----|-----|-----|-----|-----|
| **A refill keeps a held charge** (MM1) | Picking up energy while charging doesn't fire the charged shot when the refill ends (games with charge, native or backported). | fixed | not possible | not possible | not possible | not possible | not possible |
| **Partner revives after a stage clear** (MM1) | A partner who was dead at a boss clear arrives and can move at the next stage. | fixed | works (plan 7) | works (plan 7) | works (plan 7) | works (plan 7) | works (plan 7) |
| **Boss intro sprites** (MM5) | With no-flicker or co-op, boss intro art draws whole (sprite capture uses the CHR banks the game sets). | not possible | not possible | not possible | not possible | fixed | not possible |
| **Music after one player dies** (MM5) | The music keeps playing when one player dies and the other lives. | handled | handled | handled | handled | fixed | handled |
| **Shared view terrain** (MM5) | In shared view, the sides rebuilt from the level map line up with the picture on every screen. | not possible | not possible | handled | handled | fixed | unknown |
| **Camera re-centring keeps the scroll state** (MM5) | When co-op moves the camera for a room exit, the game's own scroll counters stay valid (check vertical rooms). | not possible | handled | fixed (plan 7) | handled | fixed | handled |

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

Survey done 2026-12-22, on the pinned commits in `upstream.toml`, with MM1's
and MM5's MMMulti patches applied. File and line references are to those
trees.

### Headline

- **One design in all six.** Each player has a personal copy of the
  player-owned RAM (MM1/MM2 768 bytes, MM3 512, MM4/MM5 384, MM6 its own
  table); the game's world code runs once per frame on the real clock, and
  the partner runs a private, isolated step. Two families: MM1–MM3 project
  personal RAM in and out of one world ("Only named personal RAM is
  projected", `mm3_coop.c:1`); MM4–MM6 add personal execution contexts, a
  "scene" camera owner and room-exit waiting ("Personal native execution
  contexts; the real world engine runs once", `mm4_coop.c:1`, `mm5_coop.c:1`).
  nesrecomp's shared `content/megaman/` holds no co-op code (open question 2).
- **MM2's gameplay fixes are mostly not needed elsewhere.** MM2's pit,
  ladder and jump-ceiling bugs all came from one vertical clamp in its
  co-op (`limit_shared_player` in upstream MM2). None of
  the other five clamp vertically. What every game needs is the options and
  engine plumbing: **respawn-at-checkpoints option, disable fast forward,
  menu order** (3 rows × 5 games).
- **The playtest fixes are mostly specific to the game they came from.**
  Only "partner revives after a stage clear" is open elsewhere (unknown in
  MM2–MM6).
- **Four players need more personal copies, not more NES object slots.** In
  every game the player's own object slots (the player and their shots) are
  part of the personal RAM swapped in for each player's step: MM1 and MM2
  slots 0 and 2–15 of 32, MM3 0–15 of 32, MM4 0–4 of 24, MM5 0–7 of 24, MM6
  0–7 of 23. Each added player costs one more personal copy, not slots in
  the shared world.

### Goal 1: two-player assumptions

Counted with one method in each game's co-op and netplay files (`*_coop*.c`,
`*_net.c`): `[2]` arrays, `x<2` loops, and partner expressions (`1-seat`,
`!seat`, `partner`, `other`). Plan 1 counted MM2 with a narrower pattern
(67/34/28); these numbers are comparable with each other, not with plan 1's.

| Game | Lines | `[2]` arrays | `<2` loops | Partner expressions |
|------|-------|--------------|------------|---------------------|
| MM1 | 1,550 | 38 | 30 | 28 |
| MM2 | 3,054 | 58 | 44 | 60 |
| MM3 | 1,892 | 46 | 28 | 7 |
| MM4 | 1,206 | 32 | 19 | 36 |
| MM5 | 1,306 | 38 | 29 | 41 |
| MM6 | 990 | 26 | 18 | 14 |

Co-op code outside these files (views, widescreen, world decoders) also
assumes two players, in its two-panel and two-seat logic.

**Systems each co-op hooks** (from `game.toml` and the C registrations,
named with plan 3's symbols): MM1 24 hooks (16 on named routines: death
`player_death_sequence`, room changes `scroll_left`/`scroll_right`, boss AI
`boss_fight_dispatch`, ...), MM2 25 (21 named), MM3 20 (17 named: camera
`update_camera`, `camera_next_room_scroll`, `handle_checkpoint`, ...), MM4
29, MM5 17, MM6 39 (MM6 hooks every room-exit direction, including left).
MM4/MM5's hooks are mostly on routines the disassembly leaves unnamed. **For
plan 5:** `symbols.sym` keys on the 16-bit address only, so hooks in banked
code ($8000–$BFFF) can pick up another bank's name (MM4 `controller@8000`
shows `MMC3_BANK_SELECT`); look banked addresses up in the `.lbl` files,
which keep every bank's names.

### Goals 5 and 6: evidence for the tables

- **Pit death, ladder exits, no jump ceiling: handled in all five.** The
  shared clamp is horizontal only: MM1 `mm1_coop.c:114–125` (its comment:
  "Only horizontal separation is constrained; native vertical death
  remains"), MM4 `mm4_coop.c:177–188`, MM5 `mm5_coop.c:306–314` (plus
  `limit_private_room`, which keeps the game's own room edges and exits,
  `:315–340`). MM3 has no clamp; vertical exits go through the game's own
  room-link check `$E3C7` and need the ladder state for up
  (`mm3_coop.c:353–367`). MM6 has no position clamp (its shared view limits
  actor spawning instead, `mm6_wide.c`) and hooks pits itself
  (`mm6.coop.pit`).
- **Instant room loading.** MM2 freezes because it renders the next room
  before its 63-frame scroll (MM2 ENGINE.md "Room Transitions"). MM3, MM4 and
  MM5 stream the next room column by column during the scroll (their
  ENGINE.md: MM3 one column per frame; MM4 "progressive full-screen writer";
  MM5 "redraw via the column streamer"), so there is no freeze to remove.
  MM1's up/down transitions "scroll a whole room in with rendering held"
  (MM1 ENGINE.md §10): whether that pauses before the scroll needs a run.
  MM6 has no engine notes.
- **Respawn at checkpoints option: the option is missing in all five; the
  respawn exists.** Each revives dead players when a survivor passes a new
  checkpoint (MM1 `mm1_coop.c:791`, MM3 `mm3_coop.c:886`, MM4
  `mm4_coop.c:420–434`, MM5 `mm5_coop.c:1015`, MM6 `mm6_coop.c:286`), always
  on; none has a `checkpoint-respawn` option in its co-op manifest.
- **Smooth transitions: handled in all five.** The shared camera hands back
  to the game's own scroll during transitions: MM1 while `$26` (transition
  code) is set (`mm1_coop.c:94`), MM3 while `$50` or a transport is active
  (`mm3_coop.c:109`), MM4 during native scenes (`mm4_coop.c:162–166`), MM5
  during scenes and follows (`mm5_coop.c:88–92`, `:117–118`), MM6 while its
  scene lock holds (`mm6_coop.c:64`).
- **Leftward transitions.** MM1 handles exits in four directions, including
  left (`mm1_coop.c:427–445`, hook `room-previous` at `scroll_left`). MM5
  handles both horizontal directions and opens the left edge where a section
  allows it (`mm5_coop.c:332`, `:864`). MM6 hooks every left exit
  (`room-left`, `room-end-left`, `room-up-left`, ...). MM3's room table can
  only link up, down or onward (`$AA40` bits 7/6/5, MM3 ENGINE.md "Room
  Table"), so leftward exits can't happen. MM4 shares MM5's engine, which
  has leftward-capable sections, but its co-op only handles right and
  vertical exits (`mm4_coop.c:686–700`): check its stage data in plan 5.
- **Slide keeps a held charge.** MM1's backported slide saves the real
  buttons, including the previous-frame byte `$16`, and restores them after
  each slide frame (`mm1_slide.c:90`, `:120–122`): MM2's fix, already there.
  MM3–MM6 slide natively, so the mechanism (a backport hiding B) is absent.
- **Disable fast forward: needed in all five.** None of their sources
  mentions fast forward; the veto hook exists only in MM2's
  `nesrecomp.patch`.
- **Menu order: needed in all five.** No feature has an `order` (it needs
  the nesrecomp and recomp-ui parts of MM2's fix).
- **Experimental:** the features each game still marks experimental are
  listed in the table, for the developer to decide.
- **A refill keeps a held charge.** MM1's bug comes from MM1's
  `refill_done` storing 0 in `controller_1` (MM1 `bank05.asm:966–970`). MM2's
  `refill_complete` doesn't touch the buttons (MM2 `bank0E_game_engine.asm:576`),
  and in MM3 only the controller read writes `joy1_held`
  (`ppu_utils.asm:155`), so their backported charges can't see a false
  release. MM4–MM6 charge natively.
- **Partner revives after a stage clear: unknown in MM2–MM6.** All of them
  start a stage by copying P1's personal state to the partner, as MM1 did
  (MM2 `mm2_coop.c:425`, MM3 `mm3_coop.c:509`, MM4 `mm4_coop.c:376`, MM5
  `mm5_coop.c:397`, MM6 `mm6_coop.c:555`). Whether a leftover animation
  timer then freezes the partner depends on each game's boss-clear sequence;
  settling it needs a run through a boss clear with the partner dead, longer
  than this plan's short runs.
- **Boss intro sprites: not possible outside MM5.** MM1, MM2, MM4 and MM6
  use CHR-RAM (plan 3), so there are no sprite banks for a capture to get
  wrong. MM3 captures only the partner's own sprites, after calling the
  game's bank routine `$FF45` (`mm3_coop.c:971`); bosses are drawn natively.
- **Music after one player dies: handled everywhere.** MM3, MM4 and MM6
  hook the death's stop-music request (`mm3.coop.death-music` at `$F89A`,
  `mm4.coop.death-music` at `$F6BC`, `mm6.coop.death-music` at `$ED40`). MM1
  and MM2 replace the game's death routine, which would stop the music, with
  their own while the partner lives, queueing only the death sound
  (`mm1_coop.c:978–999`, `mm2_coop.c:331–369`).
- **Shared view terrain.** MM5's bug was a 512-pixel scroll comparison in a
  game that scrolls inside one 256-pixel nametable. MM1 and MM2 use two
  nametables (vertical mirroring), where 512 is right. MM3 already compares
  modulo 256, as MM5's fix does (`mm3_widescreen.c:738`). MM4's margins use
  a 512-pixel comparison too, but against a camera built from the PPU's own
  nametable bit (`mm4_wide.c:67`), so the two always agree. A short **run**
  confirmed it: an MM4 co-op walk with widescreen and `--world-audit` (4
  stages, 152 audited frames, 7 on odd screens) found no large mismatch; the
  worst frame differed in 432 of 61,440 pixels, where MM5's bug showed about
  29,000. MM6 has the same comparison
  (`mm6_world.c:69`, `:98`) and no audit option: unknown.
- **Camera re-centring keeps the scroll state.** MM1 never moves the game's
  camera: its camera writes are inside isolated scratch runs
  (`mm1_coop.c:292–312`). MM2's `scene_camera` returns when the camera
  doesn't move and rebuilds the whole streamed window (`mm2_coop.c:1102–1118`).
  MM4 and MM6 move it by running the game's own loader, which sets its own
  cursors (`mm4_coop.c:724–737`, `mm6_coop.c:375`). MM3 rewrites the column
  cursor itself (`mm3_coop.c:321–335`), skipping it when the camera doesn't
  move, but reads it unsigned as MM5 did: unknown until checked in a
  vertical room.

### Goal 2: maturity

Ratings and evidence are in `plans/PLANS.md`, "Co-op maturity rating". In
short: only MM1's tests check co-op behaviour (25 test files, 406
assertions); every other game's co-op routes (MM2 29, MM3 16, MM4 11, MM5
11, MM6 12) check parity, with the expected result described in comments.
MM2 and MM5 have human playtests behind them.

### Goal 4: per-game details

| | MM1 | MM2 | MM3 | MM4 | MM5 | MM6 |
|-|-----|-----|-----|-----|-----|-----|
| Co-op options | view, P1 character, room transitions (follow/wait), online controls | + respawn at checkpoints | as MM1 | as MM1 ("Stage exits") | as MM1 | view, P1 character, room transitions (follow/wait), online controls |
| Requires | Proto Man | Proto Man | Proto Man | Proto Man | Proto Man | Proto Man |
| No sprite flicker feature | yes | yes | **no** | yes | yes | yes |
| Netplay settings | key/value | versioned, v5 | v2 | v3 | v2 | key/value |
| Co-op save-state records | `MCOC` | `CO21` | six (`CL01`, `CPR1`, `CT01`, `EW01`, `HP01`, `RF01`) | four (`M4D2`, `M4AT`, `M4EF`, `M4WT`) | `MC0D` | `M6CD` |
| Personal object slots | 0, 2–15 of 32 | 0, 2–15 of 32 | 0–15 of 32 | 0–4 of 24 | 0–7 of 24 | 0–7 of 23 |

Every co-op package uses `save_compatibility = "requires-same-mods"`. No game
makes co-op require No sprite flicker; MM3 has no such feature at all, so
four players there would need one (or accept flicker).

### Goal 7: MM1 test items

- **4, `coop/controls`: outdated test.** Its checks that P2 walks and P1
  doesn't move pass; it fails at `controls.py:37`, which requires identical
  frame-hash files, and those now include the execution trace. Update the
  test (compare without the trace) if MM1's tests are kept.
- **5, `coop/net_admission`, and 10, `coop/net_seat`: online play, not co-op
  gameplay.** 5 is about recovery after a refused online join; 10 needs a
  real LAN with lag. Both move to the netplay work in plan 5.
- **6, `protoman/validate`, and 11, `widescreen/validate_rendering`:
  widescreen, plan 5** (widescreen is planned off by default; Pillow not
  installed, decided 2026-12-22).

### Goal 3: launcher

Built MM1 and MM3–MM6 against MM2's recomp-ui (`cd56e05` plus
`patches/mm2/recomp-ui.patch`) in separate `build-ui-dev` folders, on the
shared nesrecomp `5f75fee`, and ran every port check against the same games'
`build-shared-dev` (their own recomp-ui `a7b9571`). MM1 and MM5 baselines
were rebuilt first, since both carry MMMulti patches added after plan 2.

| Game | Checks | Passed (old → new recomp-ui) | Differ |
|------|--------|------------------------------|--------|
| MM1 | 59 | 48 → 48 | 0 |
| MM3 | 29 | 29 → 29 | 0 |
| MM4 | 17 | 17 → 17 | 0 |
| MM5 | 21 | 21 → 21 | 0 |
| MM6 | 24 | 24 → 24 | 0 |

Every check gives the same result and the same frame hashes on both. MM1's
`coop-view_window` failed once on the new build because the build left the
TCP debug server on `AUTO` (plan 2, issue 2); rebuilt with
`-DNESRECOMP_DEBUG_TCP=ON`, it passes and matches. MM1's other failures
are the known items in PLANS.md, the same on both. All five build cleanly;
the new recomp-ui adds 22 compiler warnings (shadowed names, a macro
redefinition) in netplay code that compiles only with it.

**What the newer recomp-ui brings.** `cd56e05` is 100 commits ahead of
`a7b9571` and none behind (66 files, +7,443/−1,057). Most of it is for other
consoles' launchers (PSX, GameCube, Xbox, Genesis/Sega CD media and BIOS
pickers). Three changes matter to MMMulti:

- `recomp_launcher_run_on_window` (`d119a05`): the launcher runs on a window
  the program owns and hands it back for gameplay. That is the shape a
  one-program, six-game launcher needs; nesrecomp `5f75fee` doesn't use it
  yet.
- The shared save-state browser (`1886fcd`, `docs/STATE_BROWSER.md`); also
  unused by `5f75fee`.
- Online lobbies keep the whole mod list (`c7c7196`, PR #275 "mm2-modset-
  capacity"): it was cut at 512 bytes. A program carrying six games' mods
  will need this.

**Recommendation for plan 5:** one recomp-ui for all six, at `cd56e05` (or
newer) plus MM2's patch. The comparison found no behaviour change in any
game.

### Short runs

One run, local in `build/plan4/` (not committed): the MM4 terrain audit
above. The other unknown cells need longer runs (a boss clear, a vertical
room in MM3, MM6 transitions) and are left for plan 5.
