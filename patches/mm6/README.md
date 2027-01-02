# MM6 changes

This patch holds MMMulti's changes to
[MegaMan6NESRecomp](https://github.com/mstan/MegaMan6NESRecomp). They are
MMMulti's own and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `439c8e1fbf3db11607a5908e362347e1ed0c5e68` (v0.3.0) |

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game. "L/R weapon
switching" is now "Quick weapon switching", as in the other games.

## Up to eight players

Plan 9, 2027-01-02. Every list of two players now has eight places, and every
"the other player" goes over all others, as in Mega Man 1 to 3.

- **Who plays** comes from the engine's list of players (`g_nes_seats`). The
  co-op mod's "Player one character" option is gone; a saved one is ignored.
- **Bars and labels** are drawn between the background and the sprites. Places
  and labels are shared by all games: `coop_cue.h` in the nesrecomp patch.
- **Camera:** the middle between the two outermost players.
- **"Wait for everyone"** and the teleporters need every living player who hasn't
  withdrawn. The hint at a teleporter names who is missing ("WAIT FOR P2 P4").
- **Separate E-tanks** (new option, on by default): each player has their own
  number (`$6A1`). After a password or a new game everybody starts with the
  game's number.
- **Pause menu:** only its owner's, marked "P3" and so on with three or more.
- **No sprite flicker** is always on in co-op.
- **More processor time:** with three or more players the game always gets the
  extra time that "Slowdown reduction" gives, and with five or more three
  times as much during a stage (`mm6_host_lines` in `mm6_host.c`). Without it,
  eight players cost the game one frame in eight.
- **A player who left** an online match beams out and doesn't return.
- **Rematch bosses:** everybody is shown during a boss's entrance. Before, also
  with two players, only one was. Players arrive away from the spot where the
  boss lands (`safe_arrival_at` in `mm6_coop.c`).
- Versions: netplay settings 4, co-op save-state records `M6C8`, `M6N8` and
  `M6H8`. Older co-op save states are refused.
- The tests are in `tools/many_players_check.py`.

## Co-op options

Both are on by default, in the co-op mod's settings (plan 6, goals 1 and 2).

| Option | Where | Notes |
|--------|-------|-------|
| **Respawn at checkpoints:** a dead player rejoins when a survivor reaches a checkpoint. With it off, they stay out until both players are defeated or the stage ends. | `mm6_coop.c`, `mm6_net.c`, the co-op `manifest.toml`; `--coop-checkpoint-respawn on\|off` | Both online players use the host's setting. Netplay settings go to version 3, so both players need the same build. |
| **Disable fast forward:** in co-op, neither player can fast-forward. Solo play is unaffected. | `mm6_coop.c`, `mm6_host.c`, the co-op `manifest.toml`; `--coop-no-fast-forward on\|off` | Uses `fast_forward_allowed` from the nesrecomp patch. Not shared online, where fast-forward is always blocked. |
| **Room transitions option** (2026-12-31): the same name, description and two choices in all six games, "Either player can lead" (the default) and "Wait for both players". What it does is unchanged. | the co-op `manifest.toml`, and the in-game menu in `mm6_host.c` |

**No longer marked experimental** (developer, 2026-12-29): Co-op.

**Co-op always uses the shared screen** (developer, 2026-12-28). The "Two-player
view" setting is gone from the Mods page and the in-game menu, and a split or
single-player view saved earlier is ignored. The code for those views stays in
place, and the `--coop-view` switch still reaches it for tests. Where:
`mm6_host.c`, `mm6_net.c` and the co-op `manifest.toml`. Checked by
`tools/shared_view_check.py`.

## Co-op fixes

| Fix | Where | Cause |
|-----|-------|-------|
| **Each player keeps their own charge through a room change.** Before, the partner always lost theirs, and so did a player waiting at an exit with "Wait for both players" on. | `keep_charge`, used by `follow_room` and `room_check` in `mm6_coop.c` | Both places cleared the charge counter (`$9E`) and the Power suit's arm frame (`$A5`). They are now kept, unless `$9E` is above the suit's full charge (`$6AB`): that marks a Power punch in progress, which ends with the room change as before. |
| **Neither player pulls the other along.** In the shared view the camera sits midway between the players, and a player 208 pixels from the partner stops until they follow, as in MM1, MM2, MM4 and MM5. Before, the camera followed only the player who led the last room change, and the screen edge pushed the other one. | `shared_camera` in `mm6_coop.c`, a new hook at `$8C09` (also listed in `game.toml`) | The original camera follows one player. The room script that runs ladder and drop exits only starts once the camera is on its page, so `leaving` and `pan_frame` scroll there first; the game pauses briefly for a drop. `hide_outside` hides a player beyond the edge during that scroll, whom the original would draw on the opposite side. Split and single-player views are unchanged. |
| **The same in rooms with an event inside them:** the last part of Plant Man's stage, and one room each in Knight Man's and the third Mr. X stage. Before, the camera there still followed only the leader, and could drag the partner into a wall and defeat them. | `mm6_world_bounds` in `mm6_world.c` | A room event that allows scrolling both ways only runs code, such as loading graphics. It was read as the end of the room, so the room's edges weren't found. |
| **Both halves of the split-view menu are drawn correctly.** Before, the half of the player who hadn't opened the menu was filled with stray tiles. | `send_queued` in `mm6_menu.c`; `hw_ppu_native.inc` in the engine (`patches/nesrecomp/README.md`) | That half is drawn by running the game's own menu code on a copy of the machine. Its picture addresses never took effect there, and the rows the game sends while it waits a frame were dropped. |
| **The boss's health bar is seen filling up** (2026-12-30). | a new hook, `mm6.view.hud-draw` at `$CF4A`, in `mm6_view.c` and `game.toml` | The port copied the bars at one spot in the game's normal loop (`$D1F2`). A boss intro fills them in its own loop (`$EF37`), so the picture kept the bars from before it. They are now copied wherever the game draws them. Checked by `tools/shared_spawn_check.py`. |
| **The menu calls Proto Man by his name.** The suit-up scene types "POWER PROTOMAN" and "JET PROTOMAN" for him, solo and co-op, and the original solo menu shows his portraits. Before, both were Mega Man's. His portraits now also fade in with the menu. | `scene_text`, `fade_in`, `proto_for` in `mm6_menu.c` | The scene's font holds only the letters it needs, and they spell his name too. One space instead of two keeps the text the same length. |
| **The white burst flashes when Proto Man is hit,** as it does for Mega Man, solo and co-op. He held his hurt pose instead, and in the Power and Jet suits his head covered the burst. | `mm6_proto_body` in `mm6_proto.c` | The hit animations (`$B6EA`, Power `$B78B`, Jet `$B80C`) alternate the body with the burst. Proto Man was drawn over both. |
| **A defeated player returns after the first boss door** when the other walks through it, as in MM2, if "Respawn at checkpoints" is on. Before, in the three stages run, they stayed out for the whole boss fight or came back only in the boss room. | `reach_checkpoint`, `room_end`, `safe_arrival` and `start_arrival` in `mm6_coop.c` | The cartridge records this checkpoint (`$684`) only in the boss room, and `safe_arrival` found no room there because boss rooms aren't in the stage's room list. The first door now counts, and the boss room is known, which also lets Select bring a player back there. A player defeated between the doors stays out at the second one. |
| **A player can return onto ice.** In Blizzard Man's boss corridor a defeated player never came back, and Select couldn't bring one back either. | `ground_class`, used by `safe_arrival` in `mm6_coop.c` | The check for ground accepted only ordinary floor (type 1), not ice (type 5). |
| **The boss's health bar stays when the leading player is defeated.** Before, it vanished for the rest of the fight. | `shared_boss` in `mm6_coop.c` | Eight shared bytes after the actor table (`$63B`-`$642`: boss identity, timers, bar switch) were treated as each player's own, so the new leader's old copy switched the bar off. |
| **The ground under one player no longer changes how the other moves.** With the partner on oil, a player jumped 34 pixels high instead of 52 and walked 17 pixels instead of 45. | `addresses` in `mm6_coop.c` | The kind of ground under a player (`$64B`, and the previous kind, `$67C`) was shared between the players. Each now has their own. |
| **A teleporter works only when both living players stand in it** (2026-12-29), whatever the options say, as in MM2, so nobody starts a boss fight alone. "JOIN MEGA MAN" or "JOIN PROTO MAN" at the bottom of the screen says who is waiting. A player whose partner is defeated or gone (Select) can go alone. After a rematch there is no teleporter back: the item the boss leaves returns both. | `teleporter`, `in_tube` and `mm6_coop_tube_waiter` in `mm6_coop.c`; hooks `mm6.coop.teleporter-in` (`$39:89A5`) and `mm6.coop.teleporter-room` (`$39:8E47`); message in `coop_cue.h` (nesrecomp) | The game asks for the tube's kind of ground, which was shared between the players. Each player's own ground is now checked, and nothing used to say why one alone wasn't enough. |
| **Both keep their own health, weapon, suit and weapon energy through it.** Before, the partner got the leader's. A defeated partner now returns only with "Respawn at checkpoints" on. | `initialize_moved` in `mm6_coop.c` | The teleporter reloads the stage, and co-op started over from the leader's state. |
| **Proto Man stays until the end of the weapon scene,** solo and co-op. Before, its last second and a half showed Mega Man. | `scene_held` in `mm6_view.c` | The game removes the player's body and holds the last picture. With no body, the original sprites were shown. |
| **"Quick weapon switching" includes the Rush suits (plan 6b),** solo and for each player in co-op. Before, it skipped them and stopped working while one was on. After the last weapon come the Power suit and the Jet suit, if won. | `dispatch`, `owned`, `pose_restart` in `mm6_host.c` | A switch sets what the menu's own exit (`$95CC`) sets: suit, charge time, graphics, colours and the current pose's animation. A held charge and the player's shots are cancelled, as with a weapon, and the charging sound stops at once (`charge_silence`); before, it went on until another effect played. It goes on if the co-op partner is still charging. Suit changes are refused in a slide, as in the menu, and nothing changes during a Power punch. Leaving the Jet suit in the air starts a normal fall. |
| **Proto Man has complete sprites in the Rush Power and Jet suits (plan 6b).** Before, he was Mega Man's suit with Proto Man's head on top. This covers every move, and the menu's suit-up scenes, which showed Mega Man. The floating head in co-op was the menu's portraits staying in place while the page scrolled away. | `mm6_suit_art.h`, `suit_art`, `suit_pose`, `mm6_proto_scene` in `mm6_proto.c`; `suit_body`, `suit_scene` in `mm6_view.c`; `portrait` in `mm6_menu.c` | The art is text, one letter per pixel, and is drawn in place of the player's sprites. The frame is chosen from the one the game's own animation shows, so movement, attacks and timing are untouched. His shield shows in a jump only when it would block, so never with "Character behavior" on "Mega Man behavior". Only the white hit burst, Rush and his beam stay the cartridge's. Proto Man now fades with the picture when a menu opens or closes; before, he stayed bright. |

## Testing (2026-12-29)

- **Teleporters:** `tools/teleporter_check.py` in this repository, with each
  player: alone, both, "Wait for both players", a defeated partner with respawn
  on and off, the return after the win, and the final teleporter. Every case
  fails on the previous build except waiting.
- **Ground:** `tests/coop/options.py` (`--only ground`) has each player jump and
  walk with the partner on ordinary floor and on oil in Flame Man's stage. All
  four cases fail on the previous build.
- **MM6 checks:** all 27 pass. Five co-op runs take a slightly different path
  through the code for a stretch, with the same pictures and the same memory at
  the end; the rest match.

## Testing (2026-12-28)

- **Name and portraits:** `tests/coop/suits.py` (`--only label`) reads the typed
  letters from the game's screen memory and checks the portrait, for both
  characters, solo and co-op.
- **Split-view menu:** `tests/coop/options.py` (`--only split_menu`) opens the
  menu as each player, with and without weapons. The game draws one half and
  the port the other, so each half must look the same either way. All pixels
  match, open and while closing; the previous build fails.
- **Rooms with an event inside them:** six new cases in
  `tests/coop/shared_screen.py` (`--only event_room`): in each of the three rooms
  one player walks 204 pixels away and the other must not move. Five of the six
  fail on the previous build. A recorded playtest in which Proto Man was dragged
  into a wall and defeated was run again with the same input: he doesn't move.
- **Quick switching with the suits:** `tests/coop/suits.py`, also run by
  `tools/port_checks.py`. The order with L and with R, with no suit, one or
  both, for each character; a switch leaves the same suit, weapon, charge time,
  colours, graphics and pose as the menu; the partner in co-op doesn't change;
  and switches in a jump, in flight, on a ladder, in a slide, with a held
  charge and during a punch. The charging sound stops on a switch and starts
  again with a new charge; those cases fail on the build before the fix.
- **Proto Man's suit sprites:** the same file plays every suit animation, with
  each "Character behavior" setting and "No sprite flicker" on and off, and the
  suit-up scenes. The cartridge's suit red never shows on him; all nine cases
  fail on the build before. `tools/suit_art.py check` compares each frame's
  position and likeness with the cartridge's. Looked at by eye: ladders,
  flight, punches, charging, and co-op in the shared, split and single views.
- **Known, not changed:** in the split view, the other player's half of the
  menu is garbled. It is in the oldest build at hand too.

- **Blizzard Man hand test,** replayed: the boss bar stays after player 1 is
  defeated, and Proto Man stays until the scene fades out. `tests/coop/options.py`
  checks the bar with each player leading; both fail on the previous build.
  The weapon scene was checked by picture only.
- **Boss doors:** `tests/coop/options.py` walks each player through both doors of
  one stage with the partner out: option on, off, and defeated between the
  doors. The two "on" cases fail on the previous build. A player
  coming back onto Blizzard Man's ice has its own case, which fails without the
  fix. A one-off script then had each player leave and come back in all 18 boss
  corridors: they always landed on the floor and could walk.
- **Hit burst:** `tools/coop_pictures.py` in this repository checks it in co-op,
  with each player, plain and in both suits; every case fails on the build
  before the fix. Solo was checked by picture.

- **New test:** `tests/coop/options.py`, also run by `tools/port_checks.py`:
  respawn on and off with each player surviving, and held charges through a
  ladder, a sideways exit and a boss shutter with each player leading, with
  both, only the leader or only the partner charging, with "Wait for both
  players", and in the Power suit. On the previous build, every case where a
  partner or waiting player holds a charge goes wrong.
- **New test:** `tests/coop/shared_screen.py`: each player walking away left and
  right and after either led a room change (the other never moves, the gap
  stops at 208 pixels), ladders and drops with the partner far away, and the
  camera returning to a lone survivor. On the previous build 18 of its 22
  results fail.
- **MM6 checks:** all 26 pass. Twelve co-op routes no longer match the older
  run: the players start 24 pixels apart, so the centred camera starts 12
  pixels further right. The rest match.
- Both options saved in the mod settings; a boss cleared with player 1 out and
  respawn off, then the next stage; two copies online on one PC with different
  respawn settings, which used the host's; a co-op save state from the
  previous build; a room change during the partner's Power punch.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
