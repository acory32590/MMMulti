"""Check that co-op always uses the shared screen, whatever view was saved.

usage: python tools/shared_view_check.py --exe PATH --out DIR [--mods DIR]

MMMulti offers no "Two-player view" setting. For every game this turns co-op on
through its saved mod settings, with a view saved by an earlier build ("split",
then "p2"), plays past the title and compares the last picture with the one
from a run whose saved view is "shared". It also checks that no co-op manifest
offers the setting. --mods picks another mods folder (its mmN/packages), such
as one from an earlier build. DIR holds ROM-derived output: keep it out of git.
"""
import argparse
import os
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROMS = {f'mm{n}': ROOT / 'base roms' / f'Mega Man{"" if n == 1 else f" {n}"} (USA).nes' for n in range(1, 7)}
PACKAGE = {f'mm{n}': f'mega-man-{"" if n == 1 else f"{n}-"}usa.coop' for n in range(1, 7)}
INPUT = '\n'.join(['0 -'] + [f'{f} START\n{f + 5} -' for f in range(300, 1500, 150)]) + '\n'


def run(a, game, view):
    folder = a.out / f'{game}-{view}'
    folder.mkdir(parents=True, exist_ok=True)
    root = folder / 'mods'
    packages = (a.mods or a.exe.parent / 'mods') / game / 'packages'
    for old in packages.rglob('*'):
        if old.is_file():
            new = root / 'packages' / old.relative_to(packages)
            new.parent.mkdir(parents=True, exist_ok=True)
            new.write_bytes(old.read_bytes())
    (root / 'state.toml').write_text('format_version = 1\n\n[[feature]]\n'
        f'package_id = "{PACKAGE[game]}"\nid = "coop"\nenabled = true\n\n[feature.values]\ncoop-view = "{view}"\n\n'
        f'[[feature]]\npackage_id = "{PACKAGE[game].replace(".coop", ".character.protoman")}"\nid = "protoman"\nenabled = true\n')
    (folder / 'input.txt').write_text(INPUT)
    picture = folder / 'last.png'
    picture.unlink(missing_ok=True)
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', NESRECOMP_NO_LAUNCHER='1')
    with (folder / 'run.log').open('w') as log:
        code = subprocess.run([str(a.exe), str(ROMS[game]), '--frames', '1800', '--input', str(folder / 'input.txt'),
            '--no-save', '--config', str(folder / 'config.ini'), '--mods-root', str(root), '--present-out', str(picture)],
            cwd=a.exe.parent, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=300,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).returncode
    data = picture.read_bytes() if picture.exists() else b''
    size = struct.unpack('>II', data[16:24]) if data else None
    offered = any('id = "coop-view"' in m.read_text(encoding='utf-8')
                  for m in (root / 'packages' / PACKAGE[game]).rglob('manifest.toml'))
    return game, view, code, size, data, offered


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--mods', type=Path)
    a = ap.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()
    with ThreadPoolExecutor(6) as pool:
        jobs = [pool.submit(run, a, game, view) for game in ROMS for view in ('shared', 'split', 'p2')]
        rows = {(r[0], r[1]): r[2:] for r in (j.result() for j in jobs)}
    bad = 0
    for game in ROMS:
        code, size, data, offered = rows[game, 'shared']
        ok = code == 0 and size and size[0] == 256
        notes = [f'shared {size}']
        for view in ('split', 'p2'):
            vcode, vsize, vdata, _ = rows[game, view]
            same = vcode == 0 and vdata == data and bool(data)
            ok = ok and same
            notes.append(f'{view} {vsize} {"same picture" if same else "DIFFERENT"}')
        if offered:
            notes.append('SETTING STILL OFFERED')
        ok = ok and not offered
        bad += not ok
        print(f'{game}: {"pass" if ok else "FAIL"}  ' + '; '.join(notes))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
