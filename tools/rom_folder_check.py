"""Check the launcher's ROM folder and game list with hidden copies of the program.

usage: python tools/rom_folder_check.py --exe build/mmmulti/MMMulti.exe --out DIR

Makes small ROM folders from `base roms/` and checks which games the launcher
finds, which one it selects, what it remembers the next time, and that mods get
their Mega Man 4 ROM from the folder. DIR holds ROM copies and must stay out of
git; it is deleted when everything passes. Exits 1 on a failure.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from port_checks import GAMES, ROMS

ORDER = sorted(GAMES)
ROM = {g: ROMS / GAMES[g][1] for g in ORDER}
REV1 = ROMS / 'Mega Man 4 (USA) (Rev 1).nes'


class Copy:
    def __init__(self, exe, out, name, files):
        self.here = out / name
        self.roms = self.here / 'my roms'
        self.roms.mkdir(parents=True)
        for file, source in files.items():
            shutil.copy2(source, self.roms / file)
        for f in [exe, *exe.parent.glob('*.dll')]:
            shutil.copy2(f, self.here)
        shutil.copytree(exe.parent / 'assets', self.here / 'assets')
        for g in ORDER:
            shutil.copytree(exe.parent / 'mods' / g / 'packages', self.here / 'mods' / g / 'packages')

    def run(self, *script):
        """Runs launcher commands; returns (found, current, states, ROM name) for each library-print."""
        env = {k: v for k, v in os.environ.items() if not k.startswith(('LNG_', 'NES_', 'NESRECOMP_'))}
        env.update(LNG_SCRIPT=';'.join(['wait:10', *script, 'quit']), LNG_TEST_HIDDEN='1', SDL_AUDIODRIVER='dummy')
        r = subprocess.run([str(self.here / 'MMMulti.exe'), '--hidden'], cwd=self.here, env=env, timeout=60,
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        self.log = r.stderr + r.stdout
        return [(int(a), int(b), c, re.split(r'[\\/]', d.strip())[-1]) for a, b, c, d in
                re.findall(r'\[dbg\] library found=(\d) current=(-?\d+) games=(\d+) rom=(.*)', self.log)]


def all_games(c):
    """Every game can be picked, and the last one is remembered."""
    got = c.run(f'library-folder:{c.roms}', 'library-print',
                *[x for i in range(6) for x in (f'library-game:{i}', 'library-print')], 'library-game:2')
    want = [(1, 0, '222222', ROM['mm1'].name)] + [(1, i, '222222', ROM[g].name) for i, g in enumerate(ORDER)]
    return got == want and c.run('library-print') == [(1, 2, '222222', ROM['mm3'].name)], got


def some_games(c):
    """Only MM2 and MM5: another game can't be picked."""
    got = c.run(f'library-folder:{c.roms}', 'library-print', 'library-game:0', 'library-print')
    return got == [(1, 1, '020020', ROM['mm2'].name)] * 2, got


def empty(c):
    got = c.run(f'library-folder:{c.roms}', 'library-print')
    return got == [(1, -1, '000000', '')], got


def wrong_version(c):
    """MM4 Rev 1 alone is a wrong version; the charge mod of MM3 then can't be switched on."""
    got = c.run(f'library-folder:{c.roms}', 'library-print')
    return got == [(1, 2, '002100', ROM['mm3'].name)], got


def both_versions(c):
    """Rev 1 beside the right MM4: the right one is used."""
    got = c.run(f'library-folder:{c.roms}', 'library-print')
    return got == [(1, 3, '000200', ROM['mm4'].name)], got


def duplicates(c):
    got = c.run(f'library-folder:{c.roms}', 'library-print')
    return got == [(1, 1, '020000', 'Mega Man 2 (USA) a.nes')], got


def renamed(c):
    got = c.run(f'library-folder:{c.roms}', 'library-print')
    return got == [(1, 5, '000002', 'my favourite.nes')], got


def moved(c):
    """The folder is gone the next time: nothing is started in its place; then it is chosen again."""
    c.run(f'library-folder:{c.roms}', 'library-game:4')
    new = c.roms.with_name('moved')
    c.roms.rename(new)
    (c.here / 'rom.cfg').write_text(str(ROM['mm1']) + '\n')
    gone = c.run('library-print')
    back = c.run(f'library-folder:{new}', 'library-print')
    return gone == [(0, -1, '000000', '')] and back == [(1, 0, '222222', ROM['mm1'].name)], (gone, back)


def from_v04(c):
    """No folder was ever chosen: the last ROM played gives it, and is selected."""
    (c.here / 'rom.cfg').write_text(str(c.roms / ROM['mm6'].name) + '\n')
    got = c.run('library-print')
    return got == [(1, 5, '222222', ROM['mm6'].name)], got


def mod_rom(c):
    """MM3's charge finds Mega Man 4 by itself; a choice made before changing games is kept."""
    ids = [(f, x) for f in sorted((c.here / 'mods/mm3/packages').glob('*/*/manifest.toml'))
           for x in re.findall(r'\[\[feature\]\]\s+id = "(.+?)"', f.read_text(encoding='utf-8'))]
    charge = next(i for i, (f, x) in enumerate(ids) if 'backport.mm4' in str(f))
    c.run(f'library-folder:{c.roms}', 'library-game:2', f'mod-select:{charge}', 'mod-enable:1', 'library-game:0')
    saved = (c.here / 'mods/mm3/state.toml').read_text(encoding='utf-8')
    on = re.search(rf'id = "{ids[charge][1]}"\nenabled = true', saved) is not None
    return on and 'my roms' in saved and 'mod not switched' not in c.log, saved


def no_mod_rom(c):
    """Without Mega Man 4 the same mod can't be switched on."""
    ids = [(f, x) for f in sorted((c.here / 'mods/mm3/packages').glob('*/*/manifest.toml'))
           for x in re.findall(r'\[\[feature\]\]\s+id = "(.+?)"', f.read_text(encoding='utf-8'))]
    charge = next(i for i, (f, x) in enumerate(ids) if 'backport.mm4' in str(f))
    c.run(f'library-folder:{c.roms}', f'mod-select:{charge}', 'mod-enable:1')
    return 'mod not switched' in c.log, c.log[-400:]


def names(*games):
    return {ROM[g].name: ROM[g] for g in games}


CASES = {all_games: names(*ORDER), some_games: names('mm2', 'mm5'), empty: {},
         wrong_version: {**names('mm3'), REV1.name: REV1}, both_versions: {**names('mm4'), REV1.name: REV1},
         duplicates: {'Mega Man 2 (USA) b.nes': ROM['mm2'], 'Mega Man 2 (USA) a.nes': ROM['mm2']},
         renamed: {'my favourite.nes': ROM['mm6']}, moved: names(*ORDER), from_v04: names(*ORDER),
         mod_rom: names(*ORDER), no_mod_rom: names('mm3')}


def check(exe, out, case, files):
    try:
        ok, got = case(Copy(exe, out, case.__name__, files))
    except Exception as e:
        ok, got = False, repr(e)
    if ok:
        shutil.rmtree(out / case.__name__, ignore_errors=True)
    return ok, got


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    exe, out = Path(a.exe).resolve(), Path(a.out).resolve()
    with ThreadPoolExecutor(a.jobs) as pool:
        runs = {c: pool.submit(check, exe, out, c, files) for c, files in CASES.items()}
    bad = 0
    for c, run in runs.items():
        ok, got = run.result()
        bad += not ok
        print(f'{c.__name__}: ' + ('ok' if ok else f'FAILED: {got}'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
