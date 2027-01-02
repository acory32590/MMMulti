# MM4 changes

This patch holds MMMulti's changes to
[MegaMan4NESRecomp](https://github.com/mstan/MegaMan4NESRecomp). They are
MMMulti's own and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `6f048a6627bce7a6aff40c560af3d6cae9019c40` (v0.3.0) |

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game.

## Up to eight players

Plan 9, 2027-01-02. Every list of two players now has eight places, and every
"the other player" goes over all others, as in the games before it.

- **Who plays** comes from the engine's list of players (`g_nes_seats`). The
  co-op mod's "Player one character" option is gone; a saved one is ignored.
- **Bars and labels** are drawn between the background and the sprites. Places
  and labels are shared by all games: `coop_cue.h` in the nesrecomp patch.
- **Camera:** the middle between the two outermost players.
- **"Wait for everyone"** and the teleporters need every living player who hasn't
  withdrawn. The hint at a teleporter names who is missing ("WAIT FOR P2 P4").
- **Separate E-tanks** (new option, on by default): each player has their own
  number (`$A2`). After a password or a new game everybody starts with the
  game's number.
- **Helpers:** everybody can ride a player's Rush Coil, Rush Jet or Balloon.
- **Doors and teleporters:** the others line up behind the leader where there is
  floor; elsewhere they share a spot.
- **Title, stage select and menus:** two players both steer; with three or more
  only the first does.
- **Pause menu:** only its owner's, marked "P3" and so on with three or more.
- **No sprite flicker** is always on in co-op.
- **A player who left** an online match beams out and doesn't return.
- Versions: netplay settings 5, co-op save-state records `M4C8`, `M4A8`, `M4T8`
  and `M4H8`. Older co-op save states are refused.
- The tests are in `tools/many_players_check.py`.

## Co-op options

Both are on by default, in the co-op mod's settings (plan 6, goals 1 and 2).

| Option | Where | Notes |
|--------|-------|-------|
| **Respawn at checkpoints:** a dead player rejoins when a survivor reaches a checkpoint. With it off, they stay out until both players are defeated or the stage ends. | `mm4_coop.c`, `mm4_net.c`, the co-op `manifest.toml`; `--coop-checkpoint-respawn on\|off` | Both online players use the host's setting. Netplay settings go to version 4, so both players need the same build. |
| **Disable fast forward:** in co-op, neither player can fast-forward. Solo play is unaffected. | `mm4_coop.c`, `mm4_host.c`, the co-op `manifest.toml`; `--coop-no-fast-forward on\|off` | Uses `fast_forward_allowed` from the nesrecomp patch. Not shared online, where fast-forward is always blocked. |
| **Room transitions option** (2026-12-31): the same name, description and two choices in all six games, "Either player can lead" (the default) and "Wait for both players". What it does is unchanged. | the co-op `manifest.toml` |
| **Proto Man leaps after beating a boss** (2026-12-31), as Mega Man does. Before, he rose and hung in the air in his standing pose. | `mm4_proto_body` in `mm4_proto.c` |

**No longer marked experimental** (developer, 2026-12-29): Co-op and Proto Man.

**Co-op always uses the shared screen** (developer, 2026-12-28). The "Two-player
view" setting is gone from the Mods page and the in-game menu, and a split or
single-player view saved earlier is ignored. The code for those views stays in
place, and the `--coop-view` switch still reaches it for tests. Where:
`mm4_host.c`, `mm4_net.c` and the co-op `manifest.toml`. Checked by
`tools/shared_view_check.py`.

## Co-op fixes

| Fix | Where | Cause |
|-----|-------|-------|
| **Each player keeps their own charge through a room change,** and through the teleporters to the boss rematches. Before, the partner got the leader's: they lost their own if the leader wasn't charging, or fired a full charge they never held if the leader was. | `scene_follow` and `warp_follow` in `mm4_coop.c` | The partner is carried by copying the leader's script state (`$30`–`$3F`), which includes the charge counter (`$35`) and release flash (`$36`). Both now stay personal. |
| **The host's co-op settings apply online again,** and stay locked during the session. | `register_mm4_net` in `mm4_net.c` | v0.3.0 (commit `f68a03d`) removed the line that registers them, while the code behind it stayed. MM2, MM5 and MM6 still register theirs. |
| **A defeated player returns after the first boss door** when the other walks through it, as in MM2, if "Respawn at checkpoints" is on. It already worked where the corridor is a checkpoint; the Dr. Cossack and Dr. Wily stages have none there, and two robot master stages have it one screen too early. | `after_horizontal_scroll` in `mm4_coop.c` | The cartridge's room list marks the corridor and boss room (`$10`). A player defeated between the doors stays out at the second one. |
| **A player can return under water.** In Dive Man's flooded boss corridor a defeated player never came back, and Select couldn't bring one back either. | `open_class`, used by `safe_arrival` in `mm4_coop.c` | The check for standing room accepted only open air (`$00`), not water (`$60`). |
| **A player returning at a checkpoint above a ladder lands** (2026-12-31), as in Dust Man's and Skull Man's stages. Before, they hung there as a beam, and as they no longer counted as defeated, the boss door didn't bring them back either. | `safe_arrival` in `mm4_coop.c` | For one frame after a ladder the survivor is 5 pixels inside the floor. The partner was sent to that height, where the original's landing never ends. The return now waits for that frame to pass. MM5 lands the same way and has the same guard. |
| **The weapon screen and the password screen after it are drawn whole** (2026-12-31). Before, pieces of the stage were drawn over both. | hooks `mm4.view.stage-end` (`$C7F6`) and `mm4.view.stage-start` (`$C65B`) in `mm4_view.c` | The co-op and "No flicker" picture kept going after the stage had ended. It now stops until the next stage starts. |
| **Both players can walk on the ice in the first Dr. Cossack stage.** Before, a player standing still kept the other from getting going. | `addresses` in `mm4_coop.c` | The speed carried over ice (`$A3`–`$A8`) was shared; each player now has their own. Save states keep their size. |
| **Player 2 walks at the normal speed after being hit.** Before, a hit left them at less than half speed until they slid, died or returned. | `private_step` in `mm4_coop.c` | The original's main loop (`$C788`) restores the walking speed every frame; the partner's step didn't. |
| **A returned player is drawn where they stand.** Before, in a scrolled room, they were drawn up to about 120 pixels away and seemed to stand on nothing. | `start_arrival` in `mm4_coop.c` | The flag that places a body relative to the camera (`$528`, bit `$10`) was missing. |
| **Switching weapons with L/R stops the charging sound,** solo and co-op. Before, it went on for up to a second after the charge was gone. If the partner is still charging, the sound stays. | `charge_silence` in `mm4_host.c` | The switch cleared the charge but not its sound. |
| **The whole shared screen shows the room** in Dive Man's tide rooms. Before, a box around the leader showed the sky and the strip beside it showed floor pieces. | `mm4_wide_background` in `mm4_wide.c` | The game scrolls the sky from its second screen page, which isn't part of the room's map. |
| **Players and enemies are no longer cut off** at the leader's own left edge in the shared view. | `mm4_wide.c`, `mm4_view.c`, `mm4_coop.c` | The console's hidden left 8 pixels were also hidden in the middle of the shared picture. |
| **Enemies and moving platforms no longer go missing on the shared screen** (2026-12-30). | `scene_locked`, `spawn_margin`, `actor` and `spawn` in `mm4_wide.c` | The cartridge only starts and keeps actors around the leader's own camera; the port adds the rest of the shared screen. Three gaps: (1) while new scenery loads (`$19`/`$1A`, every few frames of walking) it stood aside, and the cartridge deleted every actor and shot outside the leader's camera; (2) actors started 24 pixels outside the picture, and those that first move away, such as Ring Ring, were deleted unseen; they now start at its edge, as in solo play; (3) a spawn point that left the picture but not the leader's camera, or that found all 16 slots taken, was never tried again. |
| **The boss's health bar is seen filling up** (2026-12-30). | `mm4_hud_capture` in `mm4_hud.c` | It was drawn only once the boss had health, which is set after the bar is full. It now follows the switch the cartridge uses (`$0132`, bit 7). |
| **A teleporter works only when both living players stand in it** (2026-12-29), whatever the options say, as in MM2, so nobody starts a boss fight alone. "JOIN MEGA MAN" or "JOIN PROTO MAN" at the bottom of the screen says who is waiting. A player whose partner is defeated or gone (Select) can go alone. This covers the way back from a rematch too. | `pad_wait` and `mm4_coop_pad_waiter` in `mm4_coop.c`; hook `mm4.coop.pad` (`$35:A797`); message in `coop_cue.h` (nesrecomp) | One player on a pad (`$B3`) took both along. |

## Testing (2026-12-27)

- **Charging sound (2026-12-28):** `tests/coop/options.py` (`--only hum`)
  switches each player's weapon while they charge, alone and with the partner
  charging too. The two "alone" cases fail on the previous build. Solo was
  checked by measuring the game's sound output. MM5 was measured too and has
  no such bug: its weapon-change sound replaces the charging sound.
- **Dive Man hand test,** replayed: the room is drawn whole and player 2 stands
  on the floor after the first checkpoint. `tests/coop/options.py` checks the
  returned player's placing and speed, and walking after a knockback; three
  of its four results fail on the previous build (player 1 was never slowed).
  The two picture fixes were checked by picture only.
- **Checkpoints above a ladder (2026-12-31):** `tests/coop/options.py` (`--only
  ladder`) climbs to the first checkpoint of Dust Man's and Skull Man's stages,
  each player leading, with the partner out. All four cases fail on the previous
  build. The weapon and password screens were checked by picture.
- **Boss doors (2026-12-28):** `tests/coop/options.py` walks each player through
  both doors of the first Dr. Cossack stage with the partner out: option on,
  off, and defeated between the doors. On the previous build the two "on" cases
  fail, and so does the last one with player 2 leading, because of the ice.
  Dive Man's flooded corridor has its own case, which fails without the fix.
  A one-off script then ran the first boss door of stages 0 to 13 with each
  player leading: the partner always landed on the corridor's floor.
- **New test:** `tests/coop/options.py`, also run by `tools/port_checks.py`:
  respawn on and off with each player surviving, and held charges through a
  ladder and a boss door with each player leading, with both, only the leader
  or only the partner charging, and with "Wait for both players". On the
  previous build the one-player-charging cases go wrong.
- **MM4 checks:** all 18 pass, and the 17 older ones match the previous run.
- Both options saved in the mod settings; a boss cleared with player 1 out and
  respawn off, then the next stage; two copies online on one PC with different
  respawn settings, which used the host's; a co-op save state from the
  previous build.
- **Teleporters to the boss rematches (2026-12-29):** `tools/teleporter_check.py`
  in this repository. Both living players must stand in one, on the way back
  too; both arrive together with their own health. A lone survivor can go, and
  a defeated partner stays out. The charge part of the charge fix isn't checked there.

- **Enemies on the shared screen (2026-12-30):** `tools/shared_spawn_check.py` in
  this repository; every case fails on the previous build. A one-off run moved
  both players at random through the start of seven stages, three times each:
  with only gap 1
  closed, 9 of 294 spawn points came into view empty; now none of 295.
  Of the 18 MM4 checks, 12 match the previous run. The other 6 are co-op runs
  that change where an actor now starts or stays.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
