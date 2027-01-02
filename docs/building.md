# Building MMMulti

One program with Mega Man 1–6. It is compiled from **your own ROMs**; no ROM
or generated code is in this repository, and none may be committed.

Windows only so far.

## You need

- Visual Studio 2022 Build Tools with the C++ workload (includes CMake and
  Ninja).
- Python 3.11 or newer, and Git.
- Your ROMs in `base roms/`, with these names (section 2 of `DESIGN.md` lists
  the exact versions):

  `Mega Man (USA).nes`, `Mega Man 2 (USA).nes` … `Mega Man 6 (USA).nes`

You don't need all six: a game whose ROM is missing is left out. A file that
is there but isn't the supported version stops the build with a message.

## Get the upstream code

The repositories and exact commits are in `upstream.toml`. You need
`nesrecomp/` with its submodules, `recomp-ui/`, and the ports of the games you
build. In PowerShell, from this folder:

```powershell
git clone https://github.com/mstan/nesrecomp nesrecomp
git -C nesrecomp checkout 5f75feebe70be032e3f6f6a9c5824dbf70c65560
git -C nesrecomp submodule update --init --recursive
git -C nesrecomp apply "$PWD/patches/nesrecomp/mm2-coop.patch"
git -C nesrecomp apply "$PWD/patches/nesrecomp/titles.patch"
git -C nesrecomp/lib/recomp-net apply "$PWD/patches/nesrecomp/recomp-net.patch"

git clone https://github.com/RetroPortingToolKit/recomp-ui recomp-ui
git -C recomp-ui checkout cd56e05b7fc41c590b3fc583800bcbc881ae7f74
git -C recomp-ui apply "$PWD/patches/recomp-ui/mm2-coop.patch"
git -C recomp-ui apply "$PWD/patches/recomp-ui/rom-card.patch"
```

For each port: clone it to its `path`, check out its `commit`, and apply its
`patch` if it has one. For example:

```powershell
git clone https://github.com/mstan/Megaman3NESRecomp ports/Megaman3NESRecomp
git -C ports/Megaman3NESRecomp checkout 249b9963cfb53ff79d1061ce9a1dca356b42514c
git -C ports/Megaman3NESRecomp apply "$PWD/patches/mm3/mmmulti.patch"
```

The ports' own submodules aren't used. **MM5** also needs its seed file, made
locally; without it the build warns and part of MM5 runs in the slower
interpreter. Build once without it, then run this and build again
(`patches/mm5/README.md` explains it):

```
python tools/cycle_seeds.py --game mm5 --exe build/mmmulti/MMMulti.exe
```

Then check everything:

```
python tools/check_pins.py
```

## Build

From the *x64 Native Tools Command Prompt for VS 2022*, in this folder:

```
cmake -S . -B build/mmmulti -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/mmmulti -j 8
```

About 6 minutes for all six games. The result is `build/mmmulti/MMMulti.exe`.
If the compiler stops with an internal error (C1001), it ran short of memory:
use a lower `-j`.

| Option | Default | Meaning |
|--------|---------|---------|
| `-DMMMULTI_GAMES="mm2;mm4"` | all six | Build only these games |
| `-DMMMULTI_ROM_DIR=<folder>` | `base roms` | Where your ROMs are |
| `-DMMMULTI_LAUNCHER_ART=<file>` | `art/launcher.jpg` | The launcher's picture while no ROM is selected (JPEG, PNG or TGA). Not in this repository; without it a plain cartridge is shown |
| `-DMMMULTI_WIDESCREEN=ON` | off | Shows the upstream Widescreen mod on the Mods page. Not supported |
| `-DMMMULTI_RELEASE=ON` | off | Requires all six games and leaves out the debug server |

## Run

Start `MMMulti.exe`, choose your ROM folder and pick a game from the list,
and the launcher shows that game's name and box art.
It opens on the last game played.

| Folder beside the program | Holds |
|---------------------------|-------|
| `mods/mmN/` | That game's mods and which ones are on |
| `saves/mmN/` | That game's save states |
| `config.ini` | Window, sound and controls, for all games |

Save states from a game's separate port build also work: copy them into
`saves/mmN/`.

## Check a build

```
python tools/port_checks.py run --game mm4 --exe build/mmmulti/MMMulti.exe --out build/port-checks/mm4 --jobs 6
python tools/port_checks.py compare <earlier run> build/port-checks/mm4
python tools/coop_pictures.py --exe build/mmmulti/MMMulti.exe --out build/coop-pictures
python tools/one_process_check.py --exe build/mmmulti/MMMulti.exe --out build/one-process
python tools/shared_view_check.py --exe build/mmmulti/MMMulti.exe --out build/shared-view
python tools/boss_clear_check.py --exe build/mmmulti/MMMulti.exe --out build/boss-clear
python tools/room_change_check.py --exe build/mmmulti/MMMulti.exe --out build/room-change
python tools/teleporter_check.py --exe build/mmmulti/MMMulti.exe --out build/teleporters
python tools/shared_spawn_check.py --exe build/mmmulti/MMMulti.exe --out build/shared-spawn
python tools/online_lobby_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/online-lobby --jobs 6
python tools/return_to_launcher_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/return
python tools/online_pace_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/online-pace --net cross-country
python tools/players_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/players
python tools/many_players_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/many-players
python tools/online_players_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/online-players --games mm2
python tools/online_players_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/online-leave --games mm2 --players 4 --leave 3
python tools/online_players_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/online-replay --players 4 --guess-wrong 15
python tools/replay_check.py --exe build/mmmulti/MMMulti.exe --out C:/Temp/replay
```

The first runs a game's own automated checks, the second compares two runs
frame by frame, the third checks what co-op's shared view shows in every game
but Mega Man 3 (whose own checks cover it), the fourth plays all six games in
a row in one process, the fifth checks that co-op always uses the shared
screen, even if an earlier build saved another view, the sixth beats bosses
with one player out and checks that both can play the next stage, the seventh
checks room changes in co-op, the eighth checks that the teleporters to the
boss rematches need both players in every game, the ninth checks that
enemies appear on the shared screen (Mega Man 4 and 5) and that a boss's health
bar is seen filling up (4 to 6), the tenth plays two local
online matches in a row between two hidden copies of the program, and the next
checks that both online players keep seeing 60 pictures a second. The last three
play with up to eight players, on one computer and in a real match, and with
somebody leaving the match. All but the first four
take a minute or less each and delete the files of every case that passes.
Ten of MM1's 63 checks don't pass or don't run; `plans/PLANS.md` lists
them ("MM1 test failures from plan 2").
