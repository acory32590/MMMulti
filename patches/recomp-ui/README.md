# recomp-ui changes

MMMulti's changes to
[recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), the launcher,
at `cd56e05b7fc41c590b3fc583800bcbc881ae7f74`. They are MMMulti's own and are
not sent upstream. Apply them in this order:

| Patch | Adds |
|-------|------|
| `mm2-coop.patch` | The launcher shows mod features in the order set by the engine's `order` field (`patches/mm2/README.md`) |
| `rom-card.patch` | The game name, window title and picture follow the selected ROM (`rom_card_cb`), and a `rom:PATH` command for scripted tests. Does nothing in a program that doesn't set the callback |

To apply them: `docs/building.md`. To refresh `rom-card.patch` after editing
the clone, in Git Bash from the MMMulti folder:

```sh
export GIT_INDEX_FILE=$(mktemp -u)
git -C recomp-ui read-tree HEAD
git -C recomp-ui apply --cached "$PWD/patches/recomp-ui/mm2-coop.patch"
base=$(git -C recomp-ui write-tree)
git -C recomp-ui add -u
git -C recomp-ui diff --cached $base > patches/recomp-ui/rom-card.patch
unset GIT_INDEX_FILE
```
