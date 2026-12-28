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

## Co-op options

Both are on by default, in the co-op mod's settings (plan 6, goals 1 and 2).

| Option | Where | Notes |
|--------|-------|-------|
| **Respawn at checkpoints:** a dead player rejoins when a survivor reaches a checkpoint. With it off, they stay out until both players are defeated or the stage ends. | `mm6_coop.c`, `mm6_net.c`, the co-op `manifest.toml`; `--coop-checkpoint-respawn on\|off` | Both online players use the host's setting. Netplay settings go to version 3, so both players need the same build. |
| **Disable fast forward:** in co-op, neither player can fast-forward. Solo play is unaffected. | `mm6_coop.c`, `mm6_host.c`, the co-op `manifest.toml`; `--coop-no-fast-forward on\|off` | Uses `fast_forward_allowed` from the nesrecomp patch. Not shared online, where fast-forward is always blocked. |

## Co-op fix

| Fix | Where | Cause |
|-----|-------|-------|
| **Each player keeps their own charge through a room change.** Before, the partner always lost theirs, and so did a player waiting at an exit with "Wait for both players" on. | `keep_charge`, used by `follow_room` and `room_check` in `mm6_coop.c` | Both places cleared the charge counter (`$9E`) and the Power suit's arm frame (`$A5`). They are now kept, unless `$9E` is above the suit's full charge (`$6AB`): that marks a Power punch in progress, which ends with the room change as before. |

## Testing (2026-12-27)

- **New test:** `tests/coop/options.py`, also run by `tools/port_checks.py`:
  respawn on and off with each player surviving, and held charges through a
  ladder, a sideways exit and a boss shutter with each player leading, with
  both, only the leader or only the partner charging, with "Wait for both
  players", and in the Power suit. On the previous build, every case where a
  partner or waiting player holds a charge goes wrong.
- **MM6 checks:** all 25 pass, and the 24 older ones match the previous run.
- Both options saved in the mod settings; a boss cleared with player 1 out and
  respawn off, then the next stage; two copies online on one PC with different
  respawn settings, which used the host's; a co-op save state from the
  previous build; a room change during the partner's Power punch.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
