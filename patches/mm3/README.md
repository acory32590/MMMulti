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

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
