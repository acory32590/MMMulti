# MM1 co-op fixes

This patch holds MMMulti's changes to
[MegaMan1NESRecomp](https://github.com/mstan/MegaMan1NESRecomp), found in the
first MM1 co-op playtest (2026-12-21, co-op with widescreen). They are
MMMulti's own changes and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti-coop-fixes.patch` | the port | `5fabffc085960b4e892a7932e11cf5b87df82a3f` (v0.3.0) |

The base commit is pinned in `upstream.toml`. The patch holds source changes
only, no ROM data. `tools/check_pins.py` confirms that the port is at its pin
with exactly this patch applied.

## Apply

From a clean clone of the port at the base commit, with submodules checked
out:

```
git apply <path-to-MMMulti>/patches/mm1/mmmulti-coop-fixes.patch
```

Then build as usual. To refresh the patch after more changes, save the output
of `git diff --ignore-submodules=all` in the port here.

## What it changes

**Up to eight players** (plan 9, 2027-01-02). Every list of two players now has
eight places, and every "the other player" goes over all others, as in Mega
Man 2 and 3. With two players the stage plays as before, frame by frame.

- **Who plays** comes from the engine's list of players (`g_nes_seats`). The
  co-op mod's "Player one character" option is gone; a saved one is ignored.
- **A stage starts** with three or more players side by side, on the nearest
  floor (`entry_x` in `mm1_coop.c`).
- **Bars and labels** are drawn between the background and the sprites. Places
  and labels are shared by all games: `coop_cue.h` in the nesrecomp patch.
- **Camera:** the middle between the two outermost players.
- **"Wait for everyone"** and the teleporters need every living player who hasn't
  withdrawn. Those who reach a ladder or drop first wait out of sight; at a side
  exit they stop at the edge.
- **Enemies** test every player in turn with the original's own collision code.
- **Pause menu:** only its owner's, marked "P3" and so on with three or more.
- **No sprite flicker** is always on in co-op.
- **A player who left** an online match beams out and doesn't return. If everyone
  else is defeated at that moment, the stage starts again for them.
- Versions: netplay settings 3, co-op save-state records `MCO8`, `MC08`, `M1S8`
  and `MV08`. Older co-op save states are refused.
- The tests are in `tools/many_players_check.py`. `coop/art` and `coop/catalog`
  follow the new rules for sprites and characters.


Addresses and names are from plasticsmoke's MM1 disassembly
(`megaman1-disassembly-ca65`).

| Fix | Where | Cause |
|-----|-------|-------|
| **A refill keeps a held charge:** picking up energy while charging no longer fires the charged shot when the refill ends. | `mm1_charge.c` | At the end of a refill MM1 clears the held buttons (`refill_done` stores 0 in `controller_1`, `$14`), so for one frame B looks released. The charge code read that as a release and fired. The charge now notes a refill (`$AD`) while charging and keeps the charge through that one frame. Uses the spare byte in the charge record, so save states keep their format. |
| **Partner revives properly after a stage clear:** a partner who was dead when the stage was cleared now arrives and can move at the next stage. They were frozen in the arrival pose until the other player died. | `initialize` in `mm1_coop.c` | At stage start the partner is cloned from P1's actor. After a boss clear MM1 can leave P1's slot-0 animation timer (`ent_timer`, `$6A0`) above zero. The game's main loop counts it down for P1, but the partner's update runs in isolation and never does, so the partner's teleport-in animation never finished. The partner's timer now starts at zero. |
| **Walking continues after a slide:** Left or Right held through a slide keeps the player walking when it ends, as in MM2. They stood still until the direction was pressed again (found in the 2026-12-27 playtest; solo and co-op). | `after` in `mm1_slide.c` | MM1 starts its walk animation only on a new Left/Right press, and the walking speed comes from the animation. The slide ended in the standing pose with the direction already held, so the speed stayed at zero. It now ends in the walk cycle (animation 6) when a direction is held, as the game does on landing. |
| **No extra shot when a charge is held into the next room:** holding B through a room change, or through an energy refill, keeps the charge and no longer fires a regular shot (found in the 2026-12-27 playtest; solo and co-op). | `mm1_charge_dispatch` in `mm1_charge.c` | MM1 clears the held buttons at the end of both (`controller_1`, and `p1_prev_buttons` after a room change), so B looked newly pressed on the next frame. While a charge is running, B can't be a new press, so that press is dropped. |
| **Both players keep their charge through a co-op room change,** whoever leads, and also while waiting at an exit with "Wait for both players". Before, the player carried along lost theirs, and so did player 2 when leading. Shots already in flight are still cleared. | `clear_for_room`, `mm1_coop_lead_pending` and `mm1_coop_room_blocked` in `mm1_coop.c`; `mm1_charge_room_enter` and `mm1_charge_dispatch` in `mm1_charge.c` | The carried or waiting player's combat state was reset, charge included. For a leading player 2, the room change is already flagged when their turn comes round again in the same frame, and the charge code cancels outside normal gameplay; it now skips that second turn. MM2 has the same fix. |
| **The partner joins the leader as soon as a room change starts,** at ladders, drops and boss doors, and scrolls along with them, as in MM2. Before, they stayed in their old spot on screen while the room scrolled, then jumped to the leader. | `room_begin`, `mm1_coop_draw_begin` and `mm1_coop_video_latch` in `mm1_coop.c`; `mm1_sprites_room_enter` in `mm1_sprites.c` | The partner's picture is redrawn in the co-op world step, which stops during a room change. It is now redrawn when the change starts and on each scroll frame. Split view and "No flicker" keep their own copies, which are refreshed too. |
| **Players stay visible while a room scrolls.** Proto Man vanished during the scroll, in solo too, and in split view both players did. | `mm1_coop_room_changing` in `mm1_coop.c`, `mm1_proto_pose_begin` in `mm1_proto_video.c`, `room_wrap` in `mm1_sprites.c` | During a scroll the player is already in the next room's 256-pixel page while the camera is still in the old one. The NES's own sprites wrap at 256; these replacement sprites didn't, so they were drawn off screen. |
| **The white burst flashes when Proto Man is hit,** as it does for Mega Man, solo and co-op. He held his hurt pose instead. | `mm1_proto_pose_begin` in `mm1_proto_video.c` | The hit animation alternates the body (frame `$0F`) with the burst (`$1A`). The code meant to leave the burst alone, but looked for frame `$19`, which isn't in that animation. |
| **Room changes don't pause:** in co-op, a room scrolls as soon as a player takes the exit, as in MM2, instead of holding still for half a second before and after. Solo is unchanged. | `room_draw` in `mm1_coop.c`, `mm1_world_show_screen` in `game_widescreen.c`, hook `mm1.coop.room-draw` | `draw_full_screen` (`$A0D8`) queues 8 pixels per frame, so each of its two calls takes 32 frames. The finished screen now goes straight into the nametable. Stage starts and the Wily teleporters keep the original drawing, and so does the second call in Elec Man's and Wily 3's boss rooms, which have no screen beyond them. Three of the port's tests had fixed frame numbers and follow the new timing. Checked by `tools/room_change_check.py`. |
| **A teleporter works only when both living players stand in it** (2026-12-29), whatever the options say, as in MM2, so nobody starts a boss fight alone. "JOIN MEGA MAN" or "JOIN PROTO MAN" at the bottom of the screen says who is waiting. A player whose partner is defeated or gone (Select) can go alone. In MM1 the teleporter is the item a beaten rematch boss leaves in Wily 4. | `warp_item` and `mm1_coop_warp_waiter` in `mm1_coop.c`; hook `mm1.coop.warp-item` (`$C833`); message in `coop_cue.h` (nesrecomp) | Touching the item starts the trip, and one player was enough. The pickup is now skipped until both touch it. |
| **A held charge survives jumping above the top of the screen** (2026-12-31), solo and co-op. Let go up there, the shot fires when the player is back in view. | `mm1_controls_gameplay` in `mm1_weapons.c`, `mm1_charge_dispatch` in `mm1_charge.c` | The check for normal gameplay refused every height from 240 up, and the charge is cancelled outside gameplay. Just above the screen the height reads `$FC`–`$FF`; only `$F8` means no player. |

**Co-op options (plan 6),** both on by default and the same as Mega Man 2's:

| Option | Where | Notes |
|--------|-------|-------|
| **Respawn at checkpoints:** a dead player rejoins when a survivor reaches a checkpoint. With it off, they stay out until both players are defeated or the stage ends. | `mm1_coop.c`, `mm1_net.c`, the co-op `manifest.toml`; `--coop-checkpoint-respawn on\|off` | Both online players use the host's setting. Netplay settings go to version 2, so both players need the same build. |
| **Disable fast forward:** in co-op, neither player can fast-forward. Solo play is unaffected. | `mm1_coop.c`, `mm1_host.c`, the co-op `manifest.toml`; `--coop-no-fast-forward on\|off` | Uses `fast_forward_allowed` from the nesrecomp patch. Not shared online, where fast-forward is always blocked. |
| **Room transitions option** (2026-12-31): the same name, description and two choices in all six games, "Either player can lead" (the default) and "Wait for both players". What it does is unchanged. | the co-op `manifest.toml` |

Neither option is stored in save states, so co-op states made before them still
load.

**No longer marked experimental** (developer, 2026-12-29): Co-op.

**Co-op always uses the shared screen** (developer, 2026-12-28). The "Two-player
view" setting is gone from the Mods page and the in-game menu, and a split or
single-player view saved earlier is ignored. The code for those views stays in
place, and the `--coop-view` switch still reaches it for tests. Where:
`mm1_coop.c`, `mm1_host.c`, `mm1_net.c` and the co-op `manifest.toml`. Checked by
`tools/shared_view_check.py`.

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game, and mods have the same names as in the other games: "Slowdown reduction"
(was "Reduce slowdown") and the package "Mega Man 4 Backports" (was "Mega Man 4
Abilities"). Only `manifest.toml` files change.

## Testing

- **Replays of the playtest** (`build/diagnostics_backup/1`, local): the
  three recorded refill shots (frames 16171, 16419, 24983) no longer fire;
  each replay changes at exactly that frame, and continuing from there the
  charge stays full while B is held. At the Guts Man stage start (frame 29927)
  the partner now goes through the arrival poses and walks with the recorded
  input.
- **Automated checks:** all 59 MM1 checks (`tools/port_checks.py`) give the
  same results and frame hashes as the unpatched build.
- **Replay comparisons don't cover the partner's own state.** It lives in the
  co-op module, outside the console memory that replays compare, so a matching
  replay doesn't show the partner behaved the same. The partner check above
  used the co-op report instead.
- **Co-op options:** `tests/coop/lifecycle_edges.py` has two new cases, run by
  `tools/port_checks.py`: with respawn off, a dead player stays out after the
  survivor reaches a checkpoint, and both return after a shared retry. Also
  checked with scripted runs: both settings saved from the Mods page; a boss
  cleared with player 1 out, then both players at the next stage; Tab held in
  co-op (60 fps with the option on, about 1,000 with it off) and solo; and two
  copies online with different respawn settings, which used the host's.
- **Walking after a slide:** `tests/slide/behavior.py` checks Right and Left held
  with Down, Right held alone, and no direction held (the player stands still).
  Both co-op players were checked with a scripted run.
- **Charge held into a new room:** `tests/charge/held.py` holds a full charge
  through a ladder room change and an energy refill: no extra shot, the charge
  stays full, and releasing B fires it. In co-op both players charge, with each
  one leading, with and without "Wait for both players".
- **Charge above the screen:** `tests/charge/above_top.py` has a solo player and
  each co-op player jump above the top with a full charge, holding on or letting
  go there. All six cases lose the charge on the previous build.
- **Partner's picture in a room change:** `tests/coop/room_picture.py` takes a
  ladder and a boss door with each player leading, in shared and split view,
  with and without "No flicker" (16 runs). It checks the pictures as well as the
  reported positions, and fails on the build before the fix.
- **Replay of the 2026-12-27 co-op session**
  (`build/diagnostics_backup/2026-12-27-mm1-coop-charge`, local): the carried
  player's charge was lost at frames 11548 (player 2) and 11760 (player 1); both
  now keep it. Every other part plays back exactly as recorded.
- **`tests/coop/controls.py` (test only):** it compared the whole frame hash of
  a run where player 2 walks with one where they stand still. The hash's code
  trace includes player 2's own update, so it can't match. The test now leaves
  the trace out and still compares memory, registers, timing and hardware.
- **Hit burst:** `tools/coop_pictures.py` in this repository passes for MM1 and
  fails on the build before the fix. Solo was checked by picture.
- **Retest by hand:** all these fixes, in co-op and (for the charge) solo.
