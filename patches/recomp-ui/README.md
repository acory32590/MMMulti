# recomp-ui changes

MMMulti's changes to
[recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), the launcher,
at `cd56e05b7fc41c590b3fc583800bcbc881ae7f74`. They are MMMulti's own and are
not sent upstream. Apply them in this order:

| Patch | Adds |
|-------|------|
| `mm2-coop.patch` | The launcher shows mod features in the order set by the engine's `order` field (`patches/mm2/README.md`) |
| `rom-card.patch` | The game name, window title and picture follow the selected ROM (`rom_card_cb`), and a `rom:PATH` command for scripted tests. Does nothing in a program that doesn't set the callback. Also the online lobby fixes below |

**Online lobbies** (in `rom-card.patch`; plan 8):

- `recomp_netplay_host_set_content`: rooms follow a newly selected ROM. A
  room that is open at that moment is closed first.
- After a match, a guest takes over the host's mods again. Before, a second
  match didn't start if their mods differed.
- On Windows, local rooms are announced on every network with a private
  address, each with that network's own address. Before, only on the network
  Windows prefers. Radmin VPN's addresses are not private ones: use Join
  Direct there.
- Script commands `mod-enable:` and `mod-rom:`, for
  `tools/online_lobby_check.py`.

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
