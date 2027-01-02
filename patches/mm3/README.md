# MM3 changes

This patch holds MMMulti's changes to
[Megaman3NESRecomp](https://github.com/mstan/Megaman3NESRecomp). They are
MMMulti's own and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `249b9963cfb53ff79d1061ce9a1dca356b42514c` (v0.2.1 preview) |

**Startup:** `mm3_widescreen.c` registers its hooks with
`NES_MOD_CONSTRUCTOR`, as every other file in the six ports does, instead of
raw compiler directives. In the combined program each game's registrations
wait until that game is selected, and the program can only hold back the ones
made with that macro. Without the patch it stops at startup and names MM3's
hook. MM3 itself plays the same.

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game, and the in-game menu's "Reduce slowdown" is "Slowdown reduction", as in
the other games.

## Co-op options

Both are on by default, in the co-op mod's settings (plan 6, goals 1 and 2).

| Option | Where | Notes |
|--------|-------|-------|
| **Respawn at checkpoints:** a dead player rejoins when a survivor reaches a checkpoint. With it off, they stay out until both players are defeated or the stage ends. | `mm3_coop.c`, `mm3_net.c`, `cycle_extras.c`, the co-op `manifest.toml`; `--coop-checkpoint-respawn on\|off` | Both online players use the host's setting. Netplay settings go to version 3, so both players need the same build. |
| **Disable fast forward:** in co-op, neither player can fast-forward. Solo play is unaffected. | `mm3_coop.c`, `cycle_extras.c`, the co-op `manifest.toml`; `--coop-no-fast-forward on\|off` | Uses `fast_forward_allowed` from the nesrecomp patch. Not shared online, where fast-forward is always blocked. |
| **Room transitions option** (2026-12-31): the same name, description and two choices in all six games, "Either player can lead" (the default) and "Wait for both players". What it does is unchanged. | the co-op `manifest.toml` |

**No longer marked experimental** (developer, 2026-12-29): Co-op, Proto Man and Charged Mega Buster.

**Co-op always uses the shared screen** (developer, 2026-12-28). The "Two-player
view" setting is gone from the Mods page and the in-game menu, and a split or
single-player view saved earlier is ignored. The code for those views stays in
place, and the `--coop-view` switch still reaches it for tests. Where:
`mm3_coop.c`, `cycle_extras.c`, `mm3_net.c` and the co-op `manifest.toml`. Checked by
`tools/shared_view_check.py`.

**Up to eight players** (plan 9, 2027-01-02). Every list of two players now has
eight places, and every "the other player" goes over all others, as in Mega
Man 2. With two players the stage plays as before, frame by frame.

- **Who plays** comes from the engine's list of players (`g_nes_seats`). The
  co-op mod's "Player one character" option is gone; a saved one is ignored.
- **A stage starts** with three or more players side by side, on solid ground.
- **Bars and labels** are drawn between the background and the sprites. Places
  and labels are shared by all games: `coop_cue.h` in the nesrecomp patch.
- **Camera:** the middle between the two outermost players.
- **"Wait for everyone"** and the teleporters need every living player who hasn't
  withdrawn. The first to reach an exit waits out of sight, and so does everyone
  who follows to the same one; at another exit they are only held.
- **Enemies** test every player in turn with the original's own collision code.
  A player can ride any other player's Rush; the nearest one counts.
- **Separate E-tanks** (new option, on by default, `--coop-separate-etanks`):
  a tank goes to who picks it up. Everybody keeps their own from stage to stage;
  after a password or a new game all start with the game's own number.
- **Pause menu:** only its owner's, marked "P3" and so on with three or more.
- **No sprite flicker** is always on in co-op.
- **A player who left** an online match beams out and doesn't return. If everyone
  else is defeated at that moment, the stage starts again for them.
- **Title and menus:** both of two players steer them, as before; with more, the
  first one does.
- Versions: netplay settings 4, co-op save-state records `CP03`, `CL02`, `HP02`,
  `EW02`, `CM03` and `VP03`. Older co-op save states are refused.
- The tests are in `tests/coop/many.py`.

## Co-op fixes

| Fix | Where | Cause |
|-----|-------|-------|
| **Each player keeps their own charge through a room change.** Before, both players lost theirs every time, and so did a player waiting at an exit with "Wait for both" on. | `mm3_charge_keep` in `mm3_charge.c`, used by `transition_begin` and `wait_hide` in `mm3_coop.c` | Both places called `mm3_charge_cancel`. A room change now only removes the shots in flight, as in solo play. |
| **Neither player leaves the other behind.** In the shared view the camera sits midway between the players, and a player 208 pixels from the partner stops until they follow, as in the other games. Before, there was no limit: either player could walk off the screen. | `limit_shared`, `scroll_to` and `before_camera` in `mm3_coop.c` | The original camera follows one player. `scroll_to` moves it with the original's own column writer (`$E467`), so it also works in Gemini Man's two-layer sections. For a ladder or drop with the camera elsewhere, both players hold still while it scrolls there (`exit_scrolling`). Split and single-player views are unchanged. |
| **Players too far apart for the shared view are brought together:** after switching from separate views, or in an old save state, the partner beams in beside the leader. | `shared_reunite` in `mm3_coop.c` | Pulling them together by position could put a player inside a wall. |
| **Each player has a health bar in the shared view.** Player 1's is at the top left and player 2's below it, each with its weapon bar beside it, and the boss's is at the right, as in the other games. Proto Man's is tinted red, and a defeated player's is empty. Before, only one player's bar was drawn. | `shared_hud_build` and `shared_hud_paint` in `mm3_widescreen.c` | The original draws one player's bars; only the split view drew a second set. The bars still come from the original's own routine (`$F298`), run once for each player. |
| **Proto Man stays Proto Man when hit,** in co-op and solo. Before, he flickered between himself and Mega Man. | `body_pose` in `mm3_proto.c` | A hit alternates the hurt body (`$0D`) with a white burst (`$0E`). The code had them the wrong way round: it kept Mega Man's body and drew Proto Man over the burst. Rush Marine's hit had the same mix-up. |
| **A defeated player returns after the first boss door** when the other walks through it, as in MM2, if "Respawn at checkpoints" is on. It already worked where the corridor is a checkpoint; the first Doc Robot of each Doc Robot stage and the Wily stages have none there. | `first_boss_door`, used by `transition_begin` in `mm3_coop.c` | Which screens have a first door comes from the cartridge's door table (`$AA30`). A player defeated between the doors stays out at the second one. The second Wily stage has no corridor, so its partner arrives in the boss room, during the boss. |
| **A returning player lands on the floor, however high it is.** In Magnet Man's boss corridor they sank into it and stayed stuck in their beam. This also affected coming back with Select. | `mm3_coop_dispatch` in `mm3_coop.c` | The original's arrival (`$CD34`) falls without looking for ground until a height of 104 pixels (48 in Shadow Man's stage), which is below that floor. The landing now starts where the beam stops. |
| **Both players drop into a boss room together.** Before, the partner hung in the air until the boss's health bar was full. | `mm3_coop_dispatch` in `mm3_coop.c` | Only the leader was run during a boss's entrance. The partner now gets the same fall and landing, without the health bar or controls. |
| **Proto Man stands and walks through the new weapon scene,** and before he beams out of a boss room, in co-op and solo. Before, he was drawn as a beam the whole time. | `body_pose` in `mm3_proto.c` | It drew the beam for the whole state; only animation `$13` is the beam. |
| **Magnet Man pulls both players,** and so do the stage's magnets, Doc Air Man's wind, Top Man's platforms and the fortress water currents. Before, only one player was ever pulled. | `push_other` in `mm3_coop.c` | These actors look at one player and store a push for that one (`$36`-`$38`). The other player now gets the same rule, worked out from their own position. |
| **His stage's wall magnets pull both players** (2026-12-31). The row above had this one wrong: only the nearer player was pulled. | `push_other` in `mm3_coop.c` | The side a wall magnet pulls from was the wrong way round for the other player. |
| **The background stays right if the co-op camera jumps straight after a ladder or drop.** Scrolling drew the wrong columns until the next room change. Only players more than a screen apart make the camera jump, such as in an older save state. | `source_camera` in `mm3_coop.c` | A vertical room change leaves a row number in the column counter `$24`, and MM3's next sideways scroll restarts it for a camera at a screen's edge. MM5 had the same bug. Checked by `tools/room_change_check.py`. |
| **The charge sound keeps playing after the other player is defeated.** Before, the survivor charged and fired charged shots in silence until their partner came back. | `mm3_charge_cancel` in `mm3_charge.c` | Both players share one sound player, and a defeated player's charge is cancelled every frame, which reset it. Now a player's cancel leaves the sound alone while the other is charging or has a charged shot out. Tested by `tests/coop/options.py`, both players: four of its eight sound cases fail without the fix. |
| **A teleporter works only when both living players stand in it** (2026-12-29), whatever the options say, as in MM2, so nobody starts a boss fight alone. "JOIN MEGA MAN" or "JOIN PROTO MAN" at the bottom of the screen says who is waiting. A player whose partner is defeated or gone (Select) can go alone. This covers the way back from a rematch too. | `pod_wait` and `mm3_coop_pod_waiter` in `mm3_coop.c`; hook `mm3.coop.pod` (`$12:B1DE`); message in `coop_cue.h` (nesrecomp) | One player in a teleporter (`$EB`) took both along. |
| **A partner defeated in a rematch returns in the teleporter room** (2026-12-29) when the survivor gets back there, if "Respawn at checkpoints" is on. | `mm3_coop_dispatch` in `mm3_coop.c` | The room (screen 8 of Wily 4) is where the original restarts a solo player, but co-op brings a partner back only at a checkpoint not reached before. |

`--mm3-coop-log FILE` writes the co-op state of every frame, for the tests.

## Slowdown reduction (2027-01-01)

The setting was saved from the engine, which only has it once the game has
started, so it was saved as off and offered as off in online rooms. It is now
saved and offered from the player's choice, and is on by default. During a match
the player's own choice is saved, not the host's.

## Testing (2026-12-28)

- **Magnet Man's pull:** `tests/coop/options.py` lets him pull two players who
  touch nothing, each leading; the partner doesn't move on the previous build.
  The hand-test fight where this was found, replayed: player 2 is now drawn to
  him and stops 24 pixels away, as player 1 does. The other actors in that
  row use the same code but have no test of their own.
- **Wall magnets (2026-12-31):** `tests/coop/options.py` puts two players in front
  of one and behind it, each player nearer. In front, both are drawn to the
  wall; behind, neither moves. The previous build pulls only the nearer one.
- **Boss doors:** `tests/coop/options.py` walks each player through both doors of
  Needle Man's Doc Robot stage with the partner out: option on, off, and
  defeated between the doors. The two "on" cases fail on the previous build.
- **Landing and entrance:** the same test covers Magnet Man's high corridor, the
  fall into the boss room, Wily stage 2, and Proto Man leaving a boss room. All
  fail without the fixes. A one-off script then ran every stage with a boss door
  (20 doors, each player leading, 12 starting spots each): the partner always
  landed at the survivor's floor and could walk.
- **New tests,** also run by `tools/port_checks.py`: `tests/coop/options.py`
  (respawn on and off; held charges through a ladder and a door with each
  player leading, with both, only the leader or only the partner charging, and
  with "Wait for both"), `tests/coop/pictures.py` (both health bars, and Proto Man
  in every frame of a hit) and `tests/coop/shared_screen.py` (walking apart,
  ladders, drops, doors, a lone survivor, reuniting). `coop_run.py` is their
  shared setup. Without the fixes all 16 charge results and 10 of the 18
  shared-screen results fail, and so do 8 of the 9 picture results.
- **Rush Jet and Rush Marine (2026-12-29):** `tests/coop/options.py` has each
  player ride both to the left and right limits of the shared screen, Rush
  Marine in water. The rider stops 208 pixels from the partner, still riding,
  and the partner doesn't move. This needed no change to the game.
- **MM3 checks:** all 32 pass. Three co-op routes no longer match the older
  run frame by frame; from the start of co-op they differ by a few cycles of
  timing, with the same picture.
- Both options saved in the mod settings; a boss cleared with player 1 out and
  respawn off, then the next stage; two copies online on one PC with different
  respawn settings, which used the host's, and a 3,700-frame online session
  with movement, delay and forced corrections (no desync); a co-op save state
  from the previous build; Gemini Man's opening section.
- The last 3,467 frames of the developer's own session, where the missing bar
  and the flicker were found, replay on this build with every state matching.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
