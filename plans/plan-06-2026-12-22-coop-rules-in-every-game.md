# 2026-12-22 — Co-op rules in every game

**Status:** Done 2026-12-28. Reviewed and questions answered 2026-12-27. Split from plan 5 (goal 6).

DESIGN.md's co-op rules (section "Co-op rules") were decided in the MM2
playtests and apply to every game. Plan 4 checked each of MM2's fixes in the
other five games: the gameplay fixes are already handled or can't happen
there, but three are missing everywhere. This plan adds them, as MMMulti
patches to each port, with MM2's patches as the template
(`patches/mm2/README.md`).

## Goals

Add to MM1, MM3, MM4, MM5 and MM6:

1. **Respawn at checkpoints option.** The respawn already works in all five,
   always on (MM1 `mm1_coop.c:791`, MM3 `mm3_coop.c:886`, MM4
   `mm4_coop.c:420–434`, MM5 `mm5_coop.c:1015`, MM6 `mm6_coop.c:286`). Add
   the co-op option, on by default; with it off, defeated players stay out
   until every player is defeated or the stage ends.
2. **Disable fast forward option.** While co-op is on, no player can
   fast-forward; on by default; solo play unaffected. Uses the veto hook in
   `patches/nesrecomp/mm2-coop.patch` (`fast_forward_allowed`).
3. **Gameplay menu order and names.** Co-op-related features first, in the
   agreed order (question 2), using the `order` field from MM2's nesrecomp
   and recomp-ui patches. The same mod has the same name in every game.
4. **Remove Player 2 Learner Mode** from MM2, code included, and **hide the
   Widescreen mod** in every game (developer, 2026-12-27).
5. **Room changes like MM2's:** the partner joins the leader at once and
   scrolls along (developer, 2026-12-27). MM3, MM4 and MM6 already do this.
   MM1 kept the partner's old picture until the scroll ended; MM5 beamed the
   partner out and back in. Fixed in each game's options PR.
   Each player also keeps their own held charge; MM4 gave the partner the
   leader's, MM6 cleared it, and MM3 cleared both players'.
6. **Neither player pulls the other along** in the shared view (developer,
   2026-12-28). MM1, MM2, MM4 and MM5 stop a player 208 pixels from the
   partner and centre the camera between them. MM6 pushed the partner with
   the screen edge; fixed in its options PR. MM3 has no limit: nobody is
   pushed, but either player can walk off the screen and leave the other out
   of sight; it gets the same rule in its options PR.

## Non-goals

- The cells plan 4 left unknown (plan 7).
- Changing which features are marked experimental (MM1, MM6 co-op; MM3
  co-op, Proto Man, Charged Mega Buster; MM4, MM5 co-op, Proto Man). They
  stay marked until plan 7 and playtests give more confidence (decided
  2026-12-27).
- Separate E-tanks in the other games (plan 9, decided 2026-12-27).
- 4-player co-op (plan 9).

## Approach

1. **Build in the combined program** (plan 5b). Goals 2 and 3 need MM2's
   nesrecomp and recomp-ui patches, which it already has for all six games;
   plan 5's prototype showed the games play the same on them.
2. **One game at a time,** in plan 4's order of maturity: MM1, MM5, MM4,
   MM6, MM3. For each: add the two options to the co-op manifest and code,
   the `order` numbers to its manifests, and save the change as
   `patches/<game>/` (MM1 and MM5 already have patch files; add to them).
3. **Netplay:** both players must share the respawn option, so add it to the
   game's netplay settings record (plan 4, goal 4 table: versioned in
   MM3–MM5, key/value in MM1 and MM6). The fast-forward option isn't shared:
   online play already blocks fast-forward.
4. **Pins:** add the new patches to `upstream.toml` and confirm with
   `tools/check_pins.py`.

## Open questions

All answered by the developer, 2026-12-27.

1. **Do both online players always share one respawn setting,** as in MM2?
   Yes.
2. **Menu order and names per game:** Co-op, Charged Mega Buster, Slide,
   Proto Man, Quick weapon switching, Slowdown reduction, each where the game
   has it. MM1 and MM2 have all six; MM3 has no Slide mod or Slowdown
   reduction mod (its slowdown setting is in the in-game menu, with the same
   name); MM4–MM6 have no Charged Mega Buster or Slide mod, since both are
   part of those games. No sprite flicker is in the Display group, so it has
   no place in this order.
3. **Remove "experimental" labels now?** No (Non-goals).
4. **Separate E-tanks and Player 2 Learner Mode in the other games?**
   Separate E-tanks go in plan 9. Learner Mode is removed from MM2 instead
   (goal 4).

## Affected games

MM1, MM3, MM4, MM5, MM6 for goals 1–3, all six for names and goal 4.

## Testing

- Each game's port checks, before and after, in the combined program
  (`tools/port_checks.py run` and `compare`): only the expected changes
  differ.
- A short automated run per game for each option (the short-run approach
  from plan 4): with respawn off, a defeated player stays out past a
  checkpoint; with fast forward blocked, the fast-forward key changes
  nothing in co-op and still works solo.
- Co-op save states made before the change still load, in every game.
- By hand: the co-op menu shows the options and the agreed order.

## Risks

- An unpatched engine rejects manifests with the `order` field
  (`patches/mm2/README.md`), so MM1 and MM3–MM6 no longer build on one.
  Compare before and after in the combined program.
- Respawn-off changes what happens when a stage ends with one player out;
  check each game's stage-clear path (plan 7 looks at the same path for the
  partner-revival cell).

## Outcome

All six goals are done, one PR per game: names, order and removals (#28), MM1
(#29), MM5 (#30), MM4 (#31), MM6 (#32) and MM3 (#33). Details and tests are in
each game's `patches/<game>/README.md`.

Goals 5 and 6 and the kept charges were added from the developer's hand tests.
Those tests also found two MM3 bugs, fixed in #33: the shared view drew only
one health bar, and Proto Man flickered into Mega Man when hit.

Not tested by hand; plan 7 (chunk 4, 2026-12-29) checked all of these with
scripts and fixed what it found in the rematches:

- MM3: Rush Jet and Rush Marine at the edge of the shared screen.
- MM6: a ladder or drop with the partner far behind, and held charges with the
  Jet suit and in the final boss rematches.
