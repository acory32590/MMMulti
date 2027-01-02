"""Play co-op with 2, 3, 4, 5 and 8 players offline and check each run.

usage: python tools/players_check.py --exe PATH --out DIR [--games mm2 ...]
       [--players mp mpm ...] [--frames N] [--keep] [--jobs N]

Each run starts a stage with the given players (--players letters: m, p or -)
and every player presses different buttons. It passes when the program ends
normally, the co-op code reports no failure, and a second run gives the same
memory. Prints the time per frame. Pictures are kept only with --keep or after
a failure. DIR holds ROM-derived output: keep it out of git.
"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROMS = {f'mm{n}': ROOT / 'base roms' / f'Mega Man{"" if n == 1 else f" {n}"} (USA).nes' for n in range(1, 7)}
PACKAGE = {f'mm{n}': f'mega-man-{"" if n == 1 else f"{n}-"}usa.coop' for n in range(1, 7)}
LOG = {'mm2': ['--mm2bp-log'], 'mm3': ['--mm3-coop-log'], 'mm1': ['--coop-report'], 'mm6': ['--mm6-controls-log'],
       'mm4': ['--mm4-controls-log'], 'mm5': ['--mm5-log']}
# First frame of random play, a little after every player has landed.
PLAY = 2300


def start_input(players, frames, seed):
    """Menus by the first player, then random play by everybody."""
    first = next(i for i, c in enumerate(players) if c != '-') + 1
    lines = ['0 -']
    for f in range(300, 1500, 150):
        lines += [f'{f} {first}:START', f'{f + 5} {first}:-']
    lines += [f'1550 {first}:RIGHT', f'1555 {first}:-', f'1620 {first}:START', f'1625 {first}:-']
    rng = random.Random(seed)
    for f in range(PLAY, frames, 20):
        for seat, c in enumerate(players, 1):
            if c == '-':
                continue
            held = rng.choice(['RIGHT', 'RIGHT', 'RIGHT', 'LEFT', ''])
            if rng.random() < .4:
                held += ('+' if held else '') + 'A'
            if rng.random() < .5:
                held += ('+' if held else '') + 'B'
            lines.append(f'{f} {seat}:{held or "-"}')
    return '\n'.join(lines) + '\n'


def run(a, game, players, take):
    folder = a.out / f'{game}-{players}-{take}'
    shutil.rmtree(folder, ignore_errors=True)
    root = folder / 'mods'
    shutil.copytree(a.exe.parent / 'mods' / game / 'packages', root / 'packages')
    proto = PACKAGE[game].replace('.coop', '.character.protoman')
    (root / 'state.toml').write_text('format_version = 1\n' + ''.join(
        f'\n[[feature]]\npackage_id = "{p}"\nid = "{f}"\nenabled = true\n'
        for p, f in ((PACKAGE[game], 'coop'), (proto, 'protoman'))))
    (folder / 'input.txt').write_text(start_input(players, a.frames, a.seed))
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', NESRECOMP_NO_LAUNCHER='1')
    began = time.time()
    with (folder / 'run.log').open('w') as log:
        code = subprocess.run([str(a.exe), str(ROMS[game]), '--frames', str(a.frames), '--input', str(folder / 'input.txt'),
            '--players', players, '--no-save', '--config', str(folder / 'config.ini'), '--mods-root', str(root),
            *LOG[game], str(folder / 'state.json'), '--mem-frame', str(a.frames - 1), '--mem-out', str(folder / 'mem.txt'),
            '--present-out', str(folder / 'last.png')], cwd=a.exe.parent, env=env, stdout=log,
            stderr=subprocess.STDOUT, timeout=900, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).returncode
    return folder, code, (time.time() - began) * 1000 / a.frames


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--games', nargs='+', default=list(ROMS))
    ap.add_argument('--players', nargs='+', default=['mp', 'mpm', 'mpmp', 'mpmpm', 'mpmpmpmp', 'pppppppp', 'm-p--p'])
    ap.add_argument('--frames', type=int, default=3600)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()
    bad = 0
    with ThreadPoolExecutor(a.jobs) as pool:
        jobs = {(g, p): [pool.submit(run, a, g, p, t) for t in 'ab'] for g in a.games for p in a.players}
        for (game, players), pair in jobs.items():
            (one, c1, ms), (two, c2, _) = [j.result() for j in pair]
            rams = [(f / 'mem.txt').read_bytes() if (f / 'mem.txt').exists() else None for f in (one, two)]
            state = (one / 'state.json').read_text(errors='replace').strip().splitlines()[-1:] if (one / 'state.json').exists() else []
            state = json.loads(state[0]) if state else {}
            state = state.get('coop', state)
            notes = []
            if c1 or c2:
                notes.append(f'exit codes {c1}, {c2}')
            if rams[0] is None or rams[0] != rams[1]:
                notes.append('two runs differ')
            if state.get('failures'):
                notes.append(f'{state["failures"]} co-op failures')
            bad += bool(notes)
            print(f'{game} {players:8} {"FAIL: " + "; ".join(notes) if notes else "pass"}  {ms:.2f} ms a frame  '
                  f'alive {state.get("alive")} deaths {state.get("deaths")}', flush=True)
            shutil.rmtree(two, ignore_errors=True)
            if not notes and not a.keep:
                shutil.rmtree(one, ignore_errors=True)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
