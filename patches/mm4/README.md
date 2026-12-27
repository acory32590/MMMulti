# MM4 changes

This patch holds MMMulti's changes to
[MegaMan4NESRecomp](https://github.com/mstan/MegaMan4NESRecomp). They are
MMMulti's own and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `6f048a6627bce7a6aff40c560af3d6cae9019c40` (v0.3.0) |

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game. Only `manifest.toml` files change.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
