# MM2 co-op fixes

`mmmulti-coop-fixes.patch` holds MMMulti's changes to
[MegaMan2NESRecomp](https://github.com/mstan/MegaMan2NESRecomp), found in
playtests from 2026-12-16 to 2026-12-19. They are MMMulti's own changes and are
not sent upstream.

**Base:** MegaMan2NESRecomp `dd29adc91e7f94b4a1b2680418614ce37c9c7264`
(v1.0.2), with the nesrecomp submodule at `5f75fee`, as pinned in
`upstream.toml`. The patch holds source changes only, no ROM data.
`tools/check_pins.py` confirms the local clone is at the pin with exactly
this patch applied.

## Apply

From a clean clone of the port at the base commit:

```
git apply <path-to-MMMulti>/patches/mm2/mmmulti-coop-fixes.patch
```

Then build as usual (see the plan doc's task 2). To refresh the patch after
more changes, run `git diff dd29adc91e -- .` in the port and save the output
here.

## What it changes

| Fix | Where | Playtest |
|-----|-------|----------|
| **Pit death:** a player who falls into a pit dies; they were held at the bottom edge. | `limit_shared_player` in `src/mm2_coop.c` | 1 |
| **Ladder exits:** climbing a ladder into the room above works. A climber is still held below the top where the room has no exit upward. | `limit_shared_player` | 2 (Wood Man) |
| **Instant room loading:** room transitions start right away instead of after MM2's ~0.5 s freeze while it draws the next room. Co-op only. | `fast_nametable` in `src/mm2_coop.c`, hook `mm2.coop.fast-nametable` in `game.toml` | 2 |
| **Respawn at checkpoints option:** a dead player rejoins when a survivor reaches a checkpoint (on by default). With it off, they stay out until both players are defeated or the stage ends. | `src/mm2_coop.c`, `src/mm2_coop.h`, `src/mm2_net.c` (netplay settings version 4 → 5), `mods/coop_plugin.c`, the co-op `manifest.toml`; command-line option `--coop-checkpoint-respawn on\|off` | 3 |
| **Smooth transitions:** during a room transition the picture follows the game's scroll, not the players. It used to slow halfway, then jump. | `src/mm2_ws.c` | 3 |
| **No jump ceiling:** jumps can go above the top of the screen, as in the original. A 16-pixel ceiling stopped them while both players were alive (Metal Man's large gap). | `limit_shared_player` | 3 (Metal Man) |

The transition fixes keep upstream's design: when one player changes rooms,
the others move onto that player and copy their climbing or falling.

## Testing

- **Retested by hand:** the transition fixes and the jump fix (Metal Man run,
  2026-12-19).
- **Checked with replays** of the recorded playtests: each fix changes play
  only at the moments it targets.
- **Not yet tested:**
  - the respawn option in the in-game menu;
  - with respawn off, both players being defeated;
  - moving left into a room;
  - transitions with widescreen on;
  - falling in a pit while the partner is alive.
