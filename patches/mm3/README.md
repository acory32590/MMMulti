# MM3 changes

This patch holds MMMulti's change to
[Megaman3NESRecomp](https://github.com/mstan/Megaman3NESRecomp). It is
MMMulti's own and is not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `249b9963cfb53ff79d1061ce9a1dca356b42514c` (v0.2.1 preview) |

**What it changes:** `mm3_widescreen.c` registers its hooks with
`NES_MOD_CONSTRUCTOR`, as every other file in the six ports does, instead of
raw compiler directives. In the combined program each game's registrations
wait until that game is selected, and the program can only hold back the ones
made with that macro. Without the patch it stops at startup and names MM3's
hook. MM3 itself plays the same.

To apply it: `docs/building.md`. To refresh it after more changes, save the
output of `git diff --ignore-submodules=all` in the port here.
