# MM6 changes

This patch holds MMMulti's changes to
[MegaMan6NESRecomp](https://github.com/mstan/MegaMan6NESRecomp). They are
MMMulti's own and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `439c8e1fbf3db11607a5908e362347e1ed0c5e68` (v0.3.0) |

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game. "L/R weapon
switching" is now "Quick weapon switching", as in the other games. Only `manifest.toml` files change.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
