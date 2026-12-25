# nesrecomp changes

MMMulti's changes to [nesrecomp](https://github.com/mstan/nesrecomp) at
`5f75feebe70be032e3f6f6a9c5824dbf70c65560`. They are MMMulti's own and are
not sent upstream. Apply them in this order:

| Patch | Adds | Used by |
|-------|------|---------|
| `mm2-coop.patch` | An `order` field for mod features, and a way for a game to block fast-forward (`patches/mm2/README.md`) | the combined program and MM2's separate build |
| `titles.patch` | Several different games in one program | the combined program |

## titles.patch

A *title* is one game in the program; the ROM selects it. The interface and
the rules are in `runner/cyc/cyc_titles.h`. In short:

- **Held registrations:** each game's sources are compiled with
  `cyc_title_defer.h`, so its mod hooks, save-state sections and options are
  registered when it is selected, not before `main`.
- **Switching:** the old title's reset callbacks run, then its registrations
  are removed. The engine's own stay.
- **Startup check:** if a game registered anything on its own, the program
  stops and names it.
- **Folders:** `mods/<title>/` and `saves/<title>/`.
- **Launcher:** shows the selected ROM's game name and box art; needs
  `patches/recomp-ui/rom-card.patch`.
- **`--then`:** plays several games in one process, for
  `tools/one_process_check.py`.

It is built only with `NESRECOMP_CYC_TITLES` on. Without it the engine
behaves as before, so the ports' separate builds can use the same clone.
MSVC only so far.

## Refresh a patch

`titles.patch` is the clone's changes on top of `mm2-coop.patch`. After
editing the clone, in Git Bash from the MMMulti folder:

```sh
export GIT_INDEX_FILE=$(mktemp -u)
git -C nesrecomp read-tree HEAD
git -C nesrecomp apply --cached "$PWD/patches/nesrecomp/mm2-coop.patch"
base=$(git -C nesrecomp write-tree)
git -C nesrecomp add -u
git -C nesrecomp add runner/cyc/cyc_title*
git -C nesrecomp diff --cached $base > patches/nesrecomp/titles.patch
unset GIT_INDEX_FILE
```

Then run `python tools/check_pins.py`.
