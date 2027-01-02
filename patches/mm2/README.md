# MM2 co-op fixes

These patches hold MMMulti's changes to
[MegaMan2NESRecomp](https://github.com/mstan/MegaMan2NESRecomp), found in
playtests from 2026-12-16 to 2026-12-21. They are MMMulti's own changes and are
not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti-coop-fixes.patch` | the port | `dd29adc91e7f94b4a1b2680418614ce37c9c7264` (v1.0.2) |
| `../nesrecomp/mm2-coop.patch` | the port's `nesrecomp` submodule | `5f75feebe70be032e3f6f6a9c5824dbf70c65560` |
| `../recomp-ui/mm2-coop.patch` | the port's `recomp-ui` submodule | `cd56e05b7fc41c590b3fc583800bcbc881ae7f74` |

The base commits are pinned in `upstream.toml`. The patches hold source
changes only, no ROM data. `tools/check_pins.py` confirms that the port and
both submodules are at their pins with exactly these patches applied. The two
submodule patches are shared: the combined program uses them for every game
(`docs/building.md`).

## Apply

From a clean clone of the port at the base commit, with submodules checked
out:

```
git apply <path-to-MMMulti>/patches/mm2/mmmulti-coop-fixes.patch
git -C nesrecomp apply <path-to-MMMulti>/patches/nesrecomp/mm2-coop.patch
git -C recomp-ui apply <path-to-MMMulti>/patches/recomp-ui/mm2-coop.patch
```

Then build as usual (see the plan doc's task 2). To refresh the patches after
more changes, save the output of `git diff --ignore-submodules=all` in the
port, and of `git diff` in each submodule, here.

The submodule patches add two small engine features: an `order` field for
mod features, and a way for the game to block fast-forward. A build with these
patches reads manifests that an unpatched build rejects, since an unpatched
build does not know the `order` field.

## What it changes

| Fix | Where | Playtest |
|-----|-------|----------|
| **Pit death:** a player who falls into a pit dies; they were held at the bottom edge. | `limit_shared_player` in `src/mm2_coop.c` | 1 |
| **Ladder exits:** climbing a ladder into the room above works. A climber is still held below the top where the room has no exit upward. | `limit_shared_player` | 2 (Wood Man) |
| **Instant room loading:** room transitions start right away instead of after MM2's ~0.5 s freeze while it draws the next room. Co-op only. | `fast_nametable` in `src/mm2_coop.c`, hook `mm2.coop.fast-nametable` in `game.toml` | 2 |
| **Respawn at checkpoints option:** a dead player rejoins when a survivor reaches a checkpoint (on by default). With it off, they stay out until both players are defeated or the stage ends. | `src/mm2_coop.c`, `src/mm2_coop.h`, `src/mm2_net.c` (netplay settings version 4 → 5, now 6), `mods/coop_plugin.c`, the co-op `manifest.toml`; command-line option `--coop-checkpoint-respawn on\|off` | 3 |
| **Smooth transitions:** during a room transition the picture follows the game's scroll, not the players. It used to slow halfway, then jump. | `src/mm2_ws.c` | 3 |
| **No jump ceiling:** jumps can go above the top of the screen, as in the original. A 16-pixel ceiling stopped them while both players were alive (Metal Man's large gap). | `limit_shared_player` | 3 (Metal Man) |
| **Slide keeps a held charge:** holding B through a slide no longer fires a regular shot when the slide ends. The slide hid B from the game for the frame, and MM2 then took the next frame's "previous buttons" from that edited byte, so B looked newly pressed. The real buttons are now put back after each slide frame. | `src/mm2_bp_slide.c` | 4 (solo) |
| **Both players keep their charge through a co-op room change,** whoever leads. Before, the player carried along lost theirs: their combat state was reset, charge included. Shots already in flight are still cleared, and dying, beaming out or changing weapon still drops the charge. | `clear_for_room` in `src/mm2_coop.c`, `mm2_charge_room_enter` in `src/mm2_bp_charge.c` | 2026-12-27 |
| **Disable fast forward option:** in co-op, neither player can fast-forward (on by default). Solo play is unaffected; online play already blocked it. | `src/mm2_coop.c`, `src/mm2_coop.h`, `src/mm2_host.c`, `mods/coop_plugin.c`, the co-op `manifest.toml`; `cyc_host_extras.h` and `cyc_sdl.c` in the nesrecomp patch; command-line option `--coop-no-fast-forward on\|off` | 4 |
| **Room transitions option** (2026-12-31): the same name, description and two choices in all six games, "Either player can lead" (the default) and "Wait for both players". It was an on/off switch; a saved choice carries over. What it does is unchanged. | the co-op `manifest.toml` |
| **Gameplay menu order:** Co-op, Charged Mega Buster, Slide, Proto Man, Quick weapon switching, Slowdown reduction. Features get an optional `order` number; features without one follow, sorted by name. | the six Gameplay `manifest.toml` files; `mod_runtime.cpp` in the nesrecomp patch; `recomp_launcher.h` and `launcher_imgui.cpp` in the recomp-ui patch | 4 |
| **No longer experimental:** Proto Man, Slide and Charged Mega Buster; the package is now "Mega Man 4 Backports". | their `manifest.toml` files, `docs/BACKPORTS.md`, `docs/SPRITE_FLICKER.md` | 4 |
| **Same mod names in every game:** "Slowdown reduction" (was "Reduce Slowdown"), "Slide" and "Charged Mega Buster" (were "… (from Mega Man 4)"), "No sprite flicker" (capitals). | their `manifest.toml` files | – |
| **Player 2 Learner Mode removed:** MMMulti doesn't maintain it (developer, 2026-12-27). Netplay settings go to version 6. Co-op save states keep their layout (three reserved bytes), so ones made without Learner Mode still load. | its mod package, `mods/coop_plugin.c`, `src/mm2_coop.c`, `src/mm2_coop.h`, `src/mm2_coop_view.c`, `src/mm2_net.c`, `src/mm2_proto.c`, `README.md` | – |

**Up to eight players** (plan 9, 2027-01-02). Every list of two players in
`src/mm2_coop*.c` and the files around it now has eight places, and every "the
other player" goes over all others. With two players nothing changes except the
bars.

- **Who plays** comes from the engine's list of players (`g_nes_seats`). The
  co-op mod's "Player one character" option is gone; a saved one is ignored.
- **Bars, labels and the boss's bar** are drawn between the background and the
  sprites, so nothing dangerous is hidden behind them (`mm2_coop_hud_back`).
  Places and labels are shared by all games: `coop_cue.h` in the nesrecomp patch.
- **Camera:** with three or more players, the middle between the two outermost.
- **"Wait for everyone"** and the teleporters need every living player who hasn't
  withdrawn. The hint at a teleporter says who is missing ("WAIT FOR P3 P5");
  with two players it still names the character.
- **No sprite flicker** is always on in co-op.
- **A player who left** an online match beams out and doesn't return.
- Versions: netplay settings 7, co-op save-state record `CO22`. Older co-op save
  states are refused.

The transition fixes keep upstream's design: when one player changes rooms,
the others move onto that player and copy their climbing or falling.

**Co-op always uses the shared screen** (developer, 2026-12-28). The "Two-player
view" setting is gone from the Mods page, and a split or
single-player view saved earlier is ignored. The code for those views stays in
place, and the `--coop-view` switch still reaches it for tests. Where:
`mods/coop_plugin.c`, `src/mm2_net.c` and the co-op `manifest.toml`. Checked by
`tools/shared_view_check.py`.

## Testing

- **Retested by hand:** every fix except keeping the charge through a room change.
  - Metal Man co-op run, 2026-12-19: the transition fixes and the jump fix.
  - Solo Metal Man clear, 2026-12-21: the respawn option is on the co-op menu,
    and transitions work with widescreen on.
  - Wood Man co-op run, 2026-12-21: respawn on and off, a pit death with a
    living partner, fast-forward blocked in co-op and working solo, the new
    Gameplay order and labels, and the slide keeping a held charge. Rewind and
    the save-state browser also work in co-op.
- **Checked with replays** of the recorded playtests: each fix changes play
  only at the moments it targets. For the slide fix, all 12 recorded segments
  with a slide change at their first slide frame and the other 26 match
  exactly. The stray regular shot is gone, and the charged shots are the same.
- **Charge through a room change:** `tests/charge/coop_room.py` (new). Both
  players charge and drop into the next room in Bubble Man's stage, with each
  one leading, with and without "Wait for both players". Both keep a full charge
  and fire it on release, with no other shot. It fails on the build before the fix.
  In the 2026-12-27 co-op session
  (`build/diagnostics_backup/2026-12-27-mm2-coop`, local), player 1 lost a full
  charge when player 2 led; they now keep it, and all 57 segments play back as
  recorded.
- **Not possible in MM2:** moving left into a room. When MM2 checks a
  leftward exit during a horizontal scroll, the mask is `$00`
  (`check_screen_transition` in the disassembly's bank $0E), so it never
  happens.
