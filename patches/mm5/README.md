# MM5 changes

This patch holds MMMulti's changes to
[MegaMan5NESRecomp](https://github.com/mstan/MegaMan5NESRecomp): a locally
made cycle seed file, so MM5 runs fully compiled like the other five ports
(plan `plans/plan-02b-2026-12-21-mm5-cycle-seeds.md`), and fixes from the first MM5
co-op playtest (2026-12-21), plus the co-op options and room change of plan 6.
They are MMMulti's own changes and are not sent
upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `8ae23be308320e1db84b489289e4e7fc46d556c6` (v0.3.0) |

The base commit is pinned in `upstream.toml`. The patch holds source changes
only, no ROM data. `tools/check_pins.py` confirms that the port is at its pin
with exactly this patch applied.

## Apply

From a clean clone of the port at the base commit, with submodules checked
out:

```
git apply <path-to-MMMulti>/patches/mm5/mmmulti.patch
```

The patch also puts the Gameplay mods in the order agreed for every game
(plan 6).

Then make the seed file (below) and build as usual. To refresh the patch
after more changes, save the output of `git diff --ignore-submodules=all` in
the port here.

## Cycle seeds

nesrecomp compiles ahead of time the code it finds by following the ROM. Code
reached only through jump tables runs in the interpreter instead, which is
slower. A seed file lists that code's addresses so the build compiles it too.
The other five ports ship one; MM5 has none.

The patch makes MM5's `CMakeLists.txt` pass `cyc_seeds_usa.txt` from the port
folder as the build's `SEED_FILE` (as MM4 does) **only when the file
exists**. Without it, MM5 builds as upstream does, with less compiled.

The seed list itself is not committed: it lists ROM addresses, so MMMulti
treats it as ROM-derived. `tools/cycle_seeds.py` makes it on this PC:

1. Build the developer build as usual (no seed file yet).
2. From the MMMulti folder, run every MM5 check with that build and merge the
   addresses it interpreted into the port's `cyc_seeds_usa.txt`:
   ```
   python tools/cycle_seeds.py --game mm5 --exe ports/MegaMan5NESRecomp/build-dev/MegaMan5Recomp.exe
   ```
3. Configure and build again (rerun CMake configure: a newly created seed
   file is picked up at configure time).
4. Repeat steps 2–3 until the script reports `0 new`. On 2026-12-21 one pass
   was enough.

Results (2026-12-21): the list holds 5,408 addresses. Every MM5 check runs
100.0% compiled (before 81.2–85.3%), with the same results and frame hashes
on MM5's own nesrecomp and on the shared one (`5f75fee`). In the playtest,
99.9% of 12,760 frames of play ran compiled. The checks don't visit every
stage; code that only runs elsewhere still uses the interpreter (plan 2b,
open question 2, option B).

## Co-op fixes

Found in the first MM5 co-op playtest (two players, widescreen off,
no-flicker on). Addresses and names are from plasticsmoke's MM5 disassembly
(`megaman5-disassembly-ca65`). Replaying the playtest on builds with and
without the seed file matched the recording on every frame: none of these
come from the seeds.

| Fix | Where | Cause |
|-----|-------|-------|
| **Boss intro sprites draw correctly:** Star Man's lower half was scrambled during his intro. | `mm5_wide.c`, `mm5_coop.c` | With no-flicker (and in co-op), the mods redraw each actor from a scratch run of the per-actor renderer (`$DFC3`) and capture its tiles with the CHR banks it leaves. The native pass `entity_render_all` (`$DF5E`) marks R2/R4/R5 unclaimed (`$FF`) and ends (`$DFB8`) by giving an unclaimed R5 the bank after R4; the scratch run never reaches that tail, so R5 tiles were read from bank `$FF`. Both captures now apply that tail. |
| **Music keeps playing when one player dies and the other survives.** | `mm5_coop.c`, `game.toml` | Both player deaths queue sound op `$F0` (stop everything) before the death sound: damage (`$1C:8332`) and pits (`$E025`). Alone, the stage restart restarts the music; in co-op the survivor played on in silence. A new hook on `queue_sound_param` (`$EC5B`, id `mm5.coop.death-music`) drops that op, recognised by its return address (`$8336` with bank `$1C` mapped, or `$E03B`), only while the other player is alive. The death sound still plays, and a full wipe still stops the music before the retry. The hook also runs inside the partner's private update, so the partner's death is covered. |
| **No black strip or broken terrain in the shared co-op view:** a box around P1's area, visible as Proto Man pulled the camera. | `mm5_wide.c`, `mm5_view.c`, `mm5_world.c` | The shared view centres between the players and places the console's 256-pixel picture (which follows P1) inside terrain rebuilt from the level map. Two causes. (1) MM5 hides its leftmost 8 columns (PPUMASK) while it draws the next scroll column there; placed mid-screen, that column showed as a black strip with half-drawn tiles. It is now rebuilt from the level map like the margins, and the sprite clip for those columns applies only at the real left edge, so sprites (Proto Man included) are no longer cut there. (2) The rebuild placed the level map by comparing the picture's scroll with the camera over 512 pixels, as if the scroll's nametable bit followed the page. MM5 scrolls inside one 256-pixel nametable (it keeps that bit 0), so on every odd page the rebuilt sides came from one screen to the left: the wrong terrain, or black outside the room. The comparison is now modulo 256 (also in the terrain audit, which had the same mistake). |
| **The level stays right after climbing between screens:** later in Star Man's stage, spikes went unseen and enemies stood on nothing. | `mm5_coop.c` | When a player heads for a room exit, co-op re-centres the camera (`scene_camera`) and rebuilds MM5's scroll position `$24`/`$25` as an unsigned column. In vertical rooms MM5 leaves `$25` = `$FF` (−1), so `$24` came out 7 screens ahead; MM5's climb then drew that screen's rows (screen 20) into the visible nametable while the game, its collision and its enemies were on screen 13. Until the next room change, the picture showed the wrong room. Co-op now leaves `$24`/`$25` alone when the camera doesn't move, and reads `$25` as signed when it does. This one changes game state, so the recording diverges at the climb (frame 7425); the replay of that segment then shows the right room. |
| **Enemies no longer go missing on the shared screen** (2026-12-30). | `spawn_margin` and `spawn` in `mm5_wide.c`, `mm5_coop_shared_camera` in `mm5_coop.c` | As gaps 2 and 3 in MM4 (`patches/mm4/README.md`): actors started 24 pixels outside the picture, and a spawn point that left the picture but not the leader's camera was never tried again. |
| **The boss's health bar shows from the moment it switches on** (2026-12-30), also while still empty. | `mm5_hud_capture` in `mm5_hud.c` | It was drawn only once the boss had health. It now follows the cartridge's switch (`$2F`, bit 7). |
| **The picture stays right when a player is defeated** (2026-12-31). Before, it jumped by up to 76 pixels and showed another part of the stage until the survivor had walked a screen further. | `mm5_coop_shared_left`, `hand_over_camera`, `ease_camera` and `source_camera` in `mm5_coop.c` | The console's picture follows the leader. When the survivor took over, only the camera's position moved; the scenery in video memory was still the other player's. It is now redrawn from the stage's map at the hand-over, and the shared picture glides to the survivor. |
| **Proto Man disappears when he is the last to be defeated,** or plays solo (2026-12-31). Before, his body stayed on screen until the stage restarted. | `mm5_proto_body` in `mm5_proto.c` | State 7, defeated, had no case of its own, so the standing body was drawn. |
| **A player returning above a ladder lands** (2026-12-31). | `safe_position` in `mm5_coop.c` | As in MM4 (`patches/mm4/README.md`), where it was found. |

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
  E-tanks (`$BD`) and M-tanks (`$BE`). After a password or a new game everybody
  starts with the game's number.
- **Helpers:** everybody can ride a player's Super Arrow, Rush Coil or Rush Jet.
- **Title, stage select and menus:** two players both steer, where only player 1
  did before; with three or more only the first does.
- **Pause menu:** only its owner's, marked "P3" and so on with three or more.
- **No sprite flicker** is always on in co-op.
- **Rematch bosses:** with three or more, players arrive on the leader's side of
  the room; the boss lands on the other side (`initialize_moved`).
- **A player who left** an online match beams out and doesn't return.
- Versions: netplay settings 4, co-op save-state records `MC08`, `MHp8`, `MH08`,
  `MP08` and `MW08`. Older co-op save states are refused.
- The tests are in `tools/many_players_check.py`.

## Co-op options

Both are on by default, in the co-op mod's settings (plan 6, goals 1 and 2).

| Option | Where | Notes |
|--------|-------|-------|
| **Respawn at checkpoints:** a dead player rejoins when a survivor reaches a checkpoint. With it off, they stay out until both players are defeated or the stage ends. | `mm5_coop.c`, `mm5_net.c`, the co-op `manifest.toml`; `--coop-checkpoint-respawn on\|off` | Both online players use the host's setting. Netplay settings go to version 3, so both players need the same build. |
| **Disable fast forward:** in co-op, neither player can fast-forward. Solo play is unaffected. | `mm5_coop.c`, `mm5_host.c`, the co-op `manifest.toml`; `--coop-no-fast-forward on\|off` | Uses `fast_forward_allowed` from the nesrecomp patch. Not shared online, where fast-forward is always blocked. |
| **Room transitions option** (2026-12-31): the same name, description and two choices in all six games, "Either player can lead" (the default) and "Wait for both players". What it does is unchanged. | the co-op `manifest.toml`, and the in-game menu in `mm5_host.c` |
| **Proto Man leaps after beating a boss** (2026-12-31), as Mega Man does. Before, he rose and hung in the air in his standing pose. | `mm5_proto_body` in `mm5_proto.c` |

**No longer marked experimental** (developer, 2026-12-29): Co-op and Proto Man.

**Co-op always uses the shared screen** (developer, 2026-12-28). The "Two-player
view" setting is gone from the Mods page and the in-game menu, and a split or
single-player view saved earlier is ignored. The code for those views stays in
place, and the `--coop-view` switch still reaches it for tests. Where:
`mm5_host.c`, `mm5_net.c` and the co-op `manifest.toml`. Checked by
`tools/shared_view_check.py`.

## Co-op room changes

As in MM2 (decided 2026-12-27).

| Change | Where | Notes |
|--------|-------|-------|
| **The partner joins the leader as soon as a room change starts** and scrolls along, whoever leads. Before, they beamed out and beamed back in afterwards. Holding Select to leave or rejoin still uses the beam. | `scene_start`, `follow_body`, `follow_arrivals` and `mm5_coop_build` in `mm5_coop.c` | The partner copies the leader's body and script state until the leader has control again. Health, weapon, energy and colors stay their own. A partner who left with Select stays out; one on the way back joins the leader. If the leader dies on the way in, the partner carries on. |
| **Both players keep a held charge** into the next room. Before, the partner lost theirs. | `follow_body` | The buster charge (`$38`) isn't copied from the leader. |
| **The shared view follows a sideways room change.** Before, it stood still at the edge of the old room while the players walked out of the picture, then jumped to the new one. | `geometry` in `mm5_wide.c`, `mm5_coop_scrolling` | The view was kept inside the old room. While the room scrolls it now shows the console's own picture. |
| **Both keep their own health, weapon and energy through the teleporters to the boss rematches** (2026-12-29). Before, the partner got the leader's. A defeated partner now returns only with "Respawn at checkpoints" on, and the partner no longer arrives inside the wall. | `initialize_moved` in `mm5_coop.c` | The teleporter reloads the stage, and co-op started over from the leader's state. |
| **A teleporter works only when both living players stand in it** (2026-12-29), whatever the options say, as in MM2, so nobody starts a boss fight alone. "JOIN MEGA MAN" or "JOIN PROTO MAN" at the bottom of the screen says who is waiting. A player whose partner is defeated or gone (Select) can go alone. This covers the orb that leads back from a rematch too. | `pod_wait` and `mm5_coop_pod_waiter` in `mm5_coop.c`; hooks `mm5.coop.pod` (`$A41D`) and `mm5.coop.pod-back` (`$A4B0`); message in `coop_cue.h` (nesrecomp) | One player at a pod (`$AF`) or the orb (`$B0`) took both along. |

The co-op state layout is unchanged, so existing save states still load. The
new hooks change the game's mod identity, so recordings and online sessions
are per build, as usual.

## Testing (2026-12-31): defeat

- **New test:** `tests/coop/death.py`, also run by `tools/port_checks.py`. Each
  player is defeated ahead of and behind the other: the picture moves at most 5
  pixels a frame and is redrawn in one. Each player is also the last to die on
  Napalm Man's spikes, and nothing of them stays. Five of the six cases fail on
  the previous build (Mega Man already disappeared).

## Testing (2026-12-29): teleporters

- `tools/teleporter_check.py` in this repository, with each player: alone, both,
  "Wait for both players", a defeated partner with respawn on and off, and the
  return after the win. On the previous build 10 of the 12 cases fail; the
  other two are a defeated partner returning with respawn on.
- **MM5 checks:** all 22 pass and match the previous run.

## Testing (2026-12-27): options and room changes

- **New test:** `tests/coop/room_change.py`, also run by `tools/port_checks.py`.
  A drop and a sideways exit, each player leading, in shared and split view:
  the players stay together, the view follows the camera, and both held
  charges fire in the next room with no extra shot. Also "Wait for both
  players", a leader who dies on the way in, and respawn on and off. The room
  change cases fail on the previous build.
- **MM5 checks:** all 22 pass. Of the 21 older ones, 17 match the previous run
  and 4 differ from the frame a room change starts, as intended (`coop-boss`,
  `coop-horizontal`, `coop-lead-right`, `coop-room`).
- Tried with scripts, each player leading: climbing up, and a leftward exit,
  whose movement and camera match a solo player's. Also a boss door.
- Leaving with Select before a room change, and being on the way back when it
  starts.
- Both options saved in the mod settings; a boss cleared with player 1 out and
  respawn off; two copies online on one PC, which used the host's setting with
  no desync; a co-op save state from the previous build.

## Testing (2026-12-21)

Two playtests (two players, shared view, widescreen off, no-flicker on).

- **First playtest:** the boss intro and the shared-view strip were compared
  picture by picture before and after: the intro now matches the console's
  own picture exactly (0 pixels differ), and the strip is gone with Proto Man
  fully drawn. Both recorded deaths (Mega Man at frame 6193, Proto Man at
  8685) now keep the music: near-silent 50 ms windows after the death fell
  from 40% to 15% and from 23% to 0%; audio before the death is identical.
- **Second playtest (Star Man):** with the scroll fixed, MM5's terrain audit
  (the level-map decoder against the console's picture) passes on odd pages,
  where it failed on every frame before, and the rebuilt sides now continue
  the console's picture instead of showing another screen. From the climb at
  frame 7425, the console showed screen 20 while the game was on screen 13:
  the audit failed on every frame (about 29,000 pixels each) until the end of
  the session. With the fix, the replay of that segment shows screen 13 and
  the audit passes on every frame after the climb. Picture fixes don't change
  game state, so every other segment still matches the recording frame for
  frame.
- **MM5 checks:** 21 of 21 pass. Against plan 2b's run, 17 are unchanged and
  4 differ from the first co-op death with a living partner, as intended:
  `coop-checkpoint` and `coop-combat` (contact deaths), `coop-pit` (a pit
  death) and `coop-boss` (the first death of a full wipe). Native and
  interpreter still match in all four.
- `check_pins` passes; the patch applies to a clean checkout of the base
  commit.

Single player with the normal view draws only the console's picture, so the
shared-view fixes don't touch it; single player in widescreen uses the same
side rebuild and gets the scroll fix. The column fix is co-op only.

Replay hashes cover the console's state, not what the compositor draws or
the partner's personal state, so retest by hand: a boss intro, a co-op death
with the partner surviving (damage and pit), the shared view with the
players apart at the left and right edges, and Star Man's stage past the
climb out of the shaft.

**Enemies on the shared screen (2026-12-30):** `tools/shared_spawn_check.py` in
this repository; its MM5 cases fail on the previous build. A one-off random
walk through the start of the stages found 12 of 130 spawn points empty before,
and none of 169 now. Of the 22 MM5 checks, 20 match the previous run;
`coop-checkpoint` and `coop-select` start an actor at another moment.
