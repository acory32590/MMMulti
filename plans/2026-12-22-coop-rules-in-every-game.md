# 2026-12-22 — Co-op rules in every game

**Status:** Draft, 2026-12-22. Split from plan 5 (goal 6); can start now, it
doesn't need plan 5.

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
   `patches/mm2/nesrecomp.patch` (`fast_forward_allowed`).
3. **Gameplay menu order.** Co-op-related features first, in an agreed order
   (open question 2), using the `order` field from MM2's nesrecomp and
   recomp-ui patches.

## Non-goals

- The cells plan 4 left unknown (plan 7).
- Changing which features are marked experimental: plan 4 listed them
  (MM1, MM6 co-op; MM3 co-op, Proto Man, Charged Mega Buster; MM4, MM5
  co-op, Proto Man). That is your call per feature; say which, if any, and
  they go in here.
- 4-player co-op (plan 9).

## Approach

1. **Build on the shared versions.** Goals 2 and 3 need MM2's nesrecomp and
   recomp-ui patches, so each port builds on nesrecomp `5f75fee` and
   recomp-ui `cd56e05`, both with MM2's patches. Plan 4 showed the five
   ports give identical check results on those.
2. **One game at a time,** in plan 4's order of maturity: MM1, MM5, MM4,
   MM6, MM3. For each: add the two options to the co-op manifest and code,
   the `order` numbers to its manifests, and save the change as
   `patches/<game>/` (MM1 and MM5 already have patch files; add to them).
3. **Netplay:** each option is part of the co-op settings both players must
   share, so add it to the game's netplay settings record (plan 4, goal 4
   table: versioned in MM3–MM5, key/value in MM1 and MM6).
4. **Pins:** add the new patches to `upstream.toml` and confirm with
   `tools/check_pins.py`.

## Open questions

1. **Netplay with the options:** MM2 shares its respawn option in the
   netplay settings (version 5). Do the same in every game, so both players
   always play by the same rules? *Recommendation:* yes.
2. **Menu order per game.** MM2's: Co-op, Charged Mega Buster, Slide, Proto
   Man, Quick weapon switching, Player 2 Learner Mode, Reduce Slowdown.
   Proposed for the others: Co-op first, then the remaining features in
   MM2's order where they exist, then the game's own (MM6 L/R weapon
   switching after Quick weapon switching; No sprite flicker before Reduce
   Slowdown). *Recommendation:* this rule, unless you want a different
   list per game.

## Affected games

MM1, MM3, MM4, MM5, MM6. MM2 already has all three.

## Testing

- Each game's port checks, before and after, on the shared versions
  (`tools/port_checks.py run` and `compare`): only the expected changes
  differ.
- A short automated run per game for each option (the short-run approach
  from plan 4): with respawn off, a defeated player stays out past a
  checkpoint; with fast forward blocked, the fast-forward key changes
  nothing in co-op and still works solo.
- By hand: the co-op menu shows the options and the agreed order.

## Risks

- A build with the `order` field reads manifests an unpatched build rejects
  (`patches/mm2/README.md`), so these games can't go back to an unpatched
  engine without reverting the manifests.
- Respawn-off changes what happens when a stage ends with one player out;
  check each game's stage-clear path (plan 7 looks at the same path for the
  partner-revival cell).

## Outcome

(Filled in afterwards.)
