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
- **Mod files in a room** (2026-12-31): the room's Mods window shows each mod's
  file, such as the Mega Man 4 ROM, with a button to choose it. Switching on a
  mod whose file is missing asks for the file, there and on the Mods page.
- **Volume** (2027-01-01): a slider from 0 to 100 and a box to type in, in the
  launcher and the in-game menu (`launcher_volume.h`). The box takes only the
  digits 0 to 9 and refuses a number above 100. While it is being typed in, the
  in-game menu ignores its own keys. Test: `tests/launcher_volume_test.cpp`.
- **Game list** (2027-01-01): a program that sets `game_library` gets a list of
  its games and a ROM folder instead of a file button. Mods then show whether
  their file was found instead of asking for it. Script commands
  `library-folder:`, `library-game:` and `library-print`.
- **Characters** (2027-01-02): with `character_icon` set, every player button and
  lobby row has a button with the character's picture. The choices are
  `player_character` (one computer) and `online_character`; automatic means odd
  players are the first character and even ones the second. LAN rooms carry the
  choice in each member; internet lobbies as one more row of the mod offer
  (`mmmulti.character.N`).
- **Lobby controls** (2027-01-01): with `online_controls` set, every lobby row
  has a Controls button; your own opens the controller page for that slot's
  online set (`launcher_model_open_online_controls`). Script commands
  `netplay:controls`, `controls-pad=`, `controls-source=`, `controls-done` and
  `move=`.
- Script commands `mod-enable:` and `mod-rom:`, for
  `tools/online_lobby_check.py`.
- **Eight players** (2027-01-02): the NES profile allows eight, so the launcher has
  eight player buttons and rooms up to eight players.
- **Emoji on Windows** (2027-01-01): the Windows imaging library is opened for
  each emoji drawn. It used to be kept, and a second launcher in the same
  program crashed when it used it.
- **Ready button** (2027-01-01): with the host hooks `ready_button`,
  `lan_max_players` and `lan_seat_swaps` set, a guest is ready only after
  pressing READY, and red text beside READY or PLAY says what is missing
  (`np_ready_step`, `np_ready_hint`). It uses `recomp-net`'s newer LAN rooms
  (`recomp_netplay_lan_room.inc`), with seat trades, a return to the same room
  after a match, announcing on every network and clear refusals added. Closing
  the program now tells the room. Script commands `netplay:ready`, `hint=`,
  `swap`, `swap-yes`, `swap-no`, `slot=`, `kick`, `password=`, `list` and
  `wait-out`.

To apply them: `docs/building.md`. To refresh `rom-card.patch` after editing
the clone, in Git Bash from the MMMulti folder:

```sh
export GIT_INDEX_FILE=$(mktemp -u)
git -C recomp-ui read-tree HEAD
git -C recomp-ui apply --cached "$PWD/patches/recomp-ui/mm2-coop.patch"
base=$(git -C recomp-ui write-tree)
git -C recomp-ui add -u
git -C recomp-ui add src/common/backends/imgui/launcher_volume.h tests/launcher_volume_test.cpp
git -C recomp-ui diff --cached $base > patches/recomp-ui/rom-card.patch
unset GIT_INDEX_FILE
```
