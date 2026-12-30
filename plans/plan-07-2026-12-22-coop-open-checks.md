# 2026-12-22 — Open co-op checks

**Status:** Done 2026-12-29. Questions answered 2026-12-28. Split from plan 5 (goal 7).

Plan 4 settled most cells of its two fix tables by reading code, plus one
short run. The cells left "unknown" need longer runs. This plan runs them,
fixes what turns out to need fixing, and updates MM1's one outdated test.

## Goals

1. **Settle plan 4's unknown cells**, each with a run:

   | Cell | Games | What the run shows |
   |------|-------|--------------------|
   | Instant room loading | MM1, MM6 | Whether a room transition pauses before scrolling (MM1's up/down transitions "scroll a whole room in with rendering held", ENGINE.md §10; MM6 has no notes). |
   | Exit back to an earlier screen | MM4 | Replaces "leftward transitions", which can't happen: a room's left edge is a wall, and only the right edge looks for an exit. Stage 11 (`$22` = `$0B`) has one right-side exit, on screen 22, that leads back to screen 12. Whether co-op takes both players through it. |
   | Camera re-centring keeps the scroll state | MM3 | Whether moving the camera keeps the column cursor (MM3 rewrites it, `source_camera` in `mm3_coop.c`, as MM5 did before its fix). Plan 6's ladder and drop runs looked right; the cursor itself wasn't measured. |
   | ~~Split view terrain~~ | MM6 | Dropped 2026-12-28: co-op always uses the shared screen, and the split and single-player views are no longer offered (`DESIGN.md`, Non-goals). |
   | Partner revives after a stage clear | MM2–MM6 | Whether a player who was dead at the boss can move in the next stage (MM1's bug: a leftover animation timer). Each player in turn. Plan 6 saw player 1 arrive in MM3, MM4 and MM6, and move in MM4. |

2. **Fix what needs fixing,** as MMMulti patches, with a check that shows
   the fix. A cell that is "not possible" or already handled just gets its
   evidence recorded.
3. **MM1 test item 4 (`coop/controls`):** update the test to compare frame
   hashes without the execution-trace field, so it checks what it means to
   (P2 moves, the game state doesn't change), and record it in
   `patches/mm1/`.
4. **Picture checks in the other five games,** like MM3's
   `tests/coop/pictures.py`: a health bar for each player, and Proto Man
   staying himself when hit. The developer found both MM3 bugs by hand,
   because the game ran correctly and only the picture was wrong.
5. **Plan 6's leftover checks,** run with scripts: MM3's Rush Jet and Rush
   Marine at the edge of the shared screen; MM6's ladders and drops with the
   partner far behind, and held charges with the Jet suit and in the final
   boss rematches.
6. **Permanent boss-clear tests.** Plan 6's were temporary scripts.
7. **Bring `PLANS.md` up to date:** the co-op ratings and the MM5 retest
   list. Then list each game's remaining "experimental" labels for the
   developer to review.

## Non-goals

- New co-op features (plans 6 and 9).
- The other MM1 test items: 5 and 10 are netplay (plan 9); 6, 7, 8 and 11
  are widescreen and settings (plan 8).

## Approach

1. **Routes:** write a short input route per cell, as plan 4 did for MM4's
   terrain (`build/plan4/mm4/`). Reach deep places the way plan 6 did, with
   the test options that move the players and camera, so no recorded save
   states are needed.
2. **Measure, don't eyeball:** each run records a number that decides the
   cell (frames between exit and scroll; the camera column cursor; MM6's
   `--world-audit`-style comparison if it has one, otherwise a picture
   compare; the partner's position and state).
3. **Record** the result in plan 4's tables (with a note that plan 7
   settled it) and in this plan's Outcome.

4. **Chunks,** in this order:
   1. Picture checks (goal 4) and MM1's test (goal 3).
   2. Boss clears (goal 6 and the revival cell).
   3. The other cells in goal 1.
   4. Plan 6's leftovers (goal 5), then goal 7.
5. **Pull requests:** one for this plan and the new tests, and one more for
   each game that needs a fix.

## Open questions

All answered by the developer, 2026-12-28.

1. **Save states for the boss-clear runs?** Not needed; scripts reach the
   bosses.
2. **Update MM1's test in an MMMulti patch?** Yes, in `patches/mm1/`; nothing
   goes upstream.
3. **Add goals 4–7?** Yes.
4. **When does an "experimental" label come off?** After this plan, list the
   labels each game still has; the developer then decides which to remove.

## Affected games

All six. Goal 1's cells name theirs; goal 4 is MM1, MM2, MM4, MM5 and MM6;
goal 5 is MM3 and MM6.

## Testing

- Each cell's run is repeatable from its route, and its
  measured value is recorded.
- Each fix: the same run before and after, plus the game's port checks
  unchanged apart from the fix.
- MM1's `coop/controls` passes.
- By hand: a few minutes of co-op per game, since scripts can't tell whether
  something feels right.

## Outcome

**Chunk 1, 2026-12-28.** `tools/coop_pictures.py` checks the shared view in
MM1, MM2, MM4, MM5 and MM6 in about 20 seconds; MM3 keeps its own check.

| Check, with each player in turn | MM1 | MM2 | MM4 | MM5 | MM6 |
|---|---|---|---|---|---|
| Both health bars drawn, each showing its player's energy | Pass | Pass | Pass | Pass | Pass |
| A defeated player's bar is empty | Pass | Pass | Pass | Pass | Pass |
| Proto Man never shown as Mega Man when hit | Pass | Pass | Pass | Pass | Pass |
| The white burst flashes when Proto Man is hit | Fixed | Pass | Pass | Pass | Fixed |

- **Fixed, one pull request each:** in MM1 and MM6 Proto Man held his hurt pose
  without the white burst that Mega Man has. In MM6's Power and Jet suits his
  head covered the burst; the tool now checks the suits too.
- MM1's `coop/controls` passes after the change in goal 3.
- Not covered: hits in the split and single-player views (no longer offered
  since 2026-12-28).

**Boss doors, 2026-12-28.** Found by hand in MM6: a defeated player didn't
return at the boss doors. The rule for every game is now MM2's: they return
in the corridor after the first door, and the second door brings nobody back.

| Game | Before | Now |
|---|---|---|
| MM1, MM2, MM5 | Works in the stages run; the checkpoint tables agree | No change |
| MM3 | Missing at the first Doc Robots and in the Wily stages | Fixed |
| MM4 | Missing in the Cossack and Wily stages, and too early in two others | Fixed |
| MM6 | Missing, or only in the boss room | Fixed |

The MM4 test also found that on the first Dr. Cossack stage's ice, a player
standing still kept the other from walking. Fixed with it.

**Chunk 2, 2026-12-29.** `tools/boss_clear_check.py` beats a boss with one
player out, plays on into the next stage, and has each player walk, jump and
shoot there. It takes under a minute for all six games.

| Who is out when the boss falls | MM1 | MM2 | MM3 | MM4 | MM5 | MM6 |
|---|---|---|---|---|---|---|
| Player 1, robot master stage | Pass | Pass | Pass | Pass | Pass | Pass |
| Player 2, robot master stage | Pass | Pass | Pass | Pass | Pass | Pass |
| Nobody, robot master stage | Pass | Pass | Pass | Pass | Pass | Pass |
| Player 1, fortress stage | Pass | Pass | Pass | Pass | Pass | Pass |
| Player 2, fortress stage | Pass | Pass | Pass | Pass | Pass | Pass |

- **MM1's bug isn't in the other games,** so nothing needed a fix. The tool does
  catch it: with MM1's fix removed, all five MM1 cases fail, with player 2 unable
  to move.
- **Fortress stages:** Wily 3 in MM1 and MM2, a Doc Robot stage in MM3, Dr.
  Cossack 1 in MM4, Proto Man's castle 1 in MM5, and stage 12 (Dr. Wily's
  castle) in MM6.
- **Limits:** the script lowers each boss's health, and places the players. In
  MM2's fortress it also ends the fight, because the port's route can't hit Guts
  Tank's head. MM6's run goes back to the stage select, as its castle isn't
  unlocked. Other fortress stages and online play aren't covered.

**Chunk 3, 2026-12-29.** The last unknown cells of plan 4's table are settled.
`tools/room_change_check.py` repeats each measurement in about a minute; on the
build from before the fixes, only the MM1 cases and MM3's jump cases fail.

| Cell | Game | Result |
|---|---|---|
| Instant room loading | MM1 | **Fixed.** The original draws the next screen 8 pixels per frame before the scroll, and another screen after it: 32 still frames twice, in solo and co-op. Co-op now shows the finished screens at once, as MM2's does: 61 frames instead of 125. |
| Instant room loading | MM6 | No pause to remove. A ladder scrolls on the frame it is taken, and co-op's camera matches solo's frame by frame at a ladder, an open exit and a boss door. |
| Exit back to an earlier screen | MM4 | Works. Stage 11's exit takes both players from screen 22 to 12, on solo's frames, whoever leads. "Wait for both" waits. A dead partner doesn't block it. |
| Camera re-centring keeps the scroll state | MM3 | **Fixed.** Ladders, drops and the scrolling after them were right. A camera jump straight after a ladder or drop was not: `$24` still held a row number, so scrolling drew wrong columns until the next room change (MM5's bug). Co-op scrolls instead of jumping now, so this needs players over a screen apart, as in an older save state. |

- **MM1, every exit:** each room link in all ten stages was run on the old and
  the new build. The 100 that could be compared show the same picture, except
  for leftovers the game draws off screen behind two boss rooms (Elec Man's and
  Wily 3's). Those two keep the pause after the scroll. Solo is unchanged, and so
  are stage starts and the Wily teleporters.
- **Seen on the way, not changed:** in MM4, a partner standing within 24 pixels
  of the left edge stops the other at the shared screen's limit just before a
  right-hand exit. One step to the right frees them.
- **Limit:** online play wasn't tested.

**Chunk 4, 2026-12-29.** Plan 6's leftover checks, each player in turn.

| Check | Game | Result |
|---|---|---|
| Rush Jet and Rush Marine at the edge of the shared screen | MM3 | Pass, left and right. The rider stops 208 pixels from the partner, still riding, and the partner doesn't move. |
| Ladders and drops with the partner far behind | MM6 | Pass. |
| Held charge with the Jet suit | MM6 | Nothing to check: the original has no buster charge in that suit. |
| Held charge into the final boss rematches | MM6 | Pass. The teleporter ends the charge, as in solo, with no stray shot. |

The rematch teleporters themselves had bugs, and each game had its own rules.
The developer chose MM2's for all six (2026-12-29): **a teleporter works only
when both living players stand in it, whatever the options say,** so one player
never starts a boss fight alone. A message says who is waiting.
`tools/teleporter_check.py` covers it in under a minute:

| Teleporters to the boss rematches | MM1 | MM2 | MM3 | MM4 | MM5 | MM6 |
|---|---|---|---|---|---|---|
| Both must stand in it, with any setting | **Fixed** | Pass | **Fixed** | **Fixed** | **Fixed** | Pass |
| The same on the way back | Leads to the next boss | Not run | **Fixed** | **Fixed** | **Fixed** | No teleporter: an item returns both |
| Each keeps their own health and weapon energy | Pass | Pass | Pass | Pass | **Fixed** | **Fixed** |
| A lone survivor can go | Pass | Pass | Pass | Pass | Pass | Pass |
| A defeated partner returns ("Respawn at checkpoints" on) | No | No | **Fixed:** in the teleporter room, as in solo | No | On arrival | On arrival |

- **MM6, found on the way:** the ground under one player changed how the other
  moved. With the partner on Flame Man's oil, a player jumped 34 pixels high
  instead of 52, and walked 17 pixels instead of 45. Fixed.
- **MM1 has no teleporter room:** each beaten rematch boss leaves a teleporter
  to the next one, and that one needs both players.
- **Boss doors are unchanged:** one player can still walk through one and bring
  the other along, unless "Wait for both players" is on.
- **Limits:** the script places the players and leaves each boss one unit of
  health. It uses one teleporter per game, plus MM6's final one. Online play
  wasn't tested.

**Experimental labels:** all removed (developer, 2026-12-29), since everything
generally works and players know this is a work in progress. They were on co-op
in every game but MM2, on Proto Man in MM3 to MM5, and on MM3's Charged Mega
Buster.
