"""Check that replaying frames, as online matches do, changes nothing.

usage:
  python tools/replay_check.py --exe build/mmmulti/MMMulti.exe --out DIR
                               [--games mm1 ...] [--players mpmp ...] [--keep]

Online, each player's program guesses the others' buttons for a few frames. When
a guess was wrong it goes back and plays those frames again. Anything that
going back forgets to restore makes the players' games differ from then on.

This does the same on one computer, without a connection: it plays a co-op
stage with fixed buttons twice, once straight through and once going back every
ten frames after nine frames with other buttons (--replay-test). Both must
pass through the same states. On a difference it names the saved part and the
place in it. A game that passes deletes its files. DIR holds ROM-derived output:
keep it out of git. Reads ROMs from `base roms/`.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from players_check import PACKAGE, ROMS, start_input
from port_checks import env


def parts(data):
    """A saved state as {part: bytes}. Every mod record is a part of its own."""
    out, pos = {}, 32
    while pos + 8 <= len(data):
        tag, n = struct.unpack_from('<4sI', data, pos)
        if pos + 8 + n > len(data):
            break
        body, name = data[pos + 8:pos + 8 + n], tag.decode('latin-1').strip()
        if name == 'MOD':
            text = re.search(rb'[ -~]{4,}', body[:80])
            name = f'mod {sum(k.startswith("mod ") for k in out) + 1} ({text.group().decode() if text else ""})'
        out[name] = body
        pos += 8 + n
    out['end'] = data[pos:]
    return out


def play(a, game, players):
    d = a.out / f'{game}-{players}'
    shutil.rmtree(d, ignore_errors=True)
    runs = {}
    for name, length in (('straight', 0), ('back', 9)):
        r = d / name
        (r / 'states').mkdir(parents=True)
        root = r / 'mods'
        shutil.copytree(a.exe.parent / 'mods' / game / 'packages', root / 'packages')
        (root / 'state.toml').write_text(f'format_version = 1\n\n[[feature]]\npackage_id = "{PACKAGE[game]}"\nid = "coop"\nenabled = true\n')
        (r / 'input.txt').write_text(start_input(players, a.frames, a.seed))
        with open(r / 'run.log', 'w') as log:
            runs[name] = subprocess.run(
                [str(a.exe), str(ROMS[game]), '--frames', str(a.frames), '--input', str(r / 'input.txt'), '--players', players,
                 '--no-save', '--config', str(r / 'c.ini'), '--mods-root', str(root), '--replay-test', f'{a.every}:{length}:{r / "states"}'],
                cwd=a.exe.parent, env=env(), stdout=log, stderr=subprocess.STDOUT, timeout=300).returncode
    if any(runs.values()):
        return f'the program stopped: {runs}'
    count = 0
    for f in sorted((d / 'straight/states').iterdir()):
        one, two = f.read_bytes(), (d / 'back/states' / f.name).read_bytes()
        count += 1
        x, y = parts(one), parts(two)
        bad = []
        for k in x:
            if k.startswith(('PIC', 'AOUT', 'MOUT')) or x[k] == y.get(k):     # picture and sound output, which online matches leave out too
                continue
            at = [i for i, (p, q) in enumerate(zip(x[k], y[k])) if p != q] or [-1]
            bad.append(f'{k}: {len(at)} bytes, the first at {at[0]}')
        if bad:
            return f'different from frame {int(f.stem)} on: ' + '; '.join(bad)
    if not count:
        return 'no states'
    if not a.keep:
        shutil.rmtree(d)
    return ''


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--games', nargs='+', choices=PACKAGE, default=list(PACKAGE))
    p.add_argument('--players', nargs='+', default=['mp', 'mpmp', 'mpmpmpmp'])
    p.add_argument('--frames', type=int, default=3600)
    p.add_argument('--every', type=int, default=10)
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--jobs', type=int, default=6)
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = [(g, s) for g in a.games for s in a.players]

    def one(job):
        try:
            return play(a, *job)
        except Exception as e:
            return repr(e)[:300]
    failed, text = 0, []
    with ThreadPoolExecutor(a.jobs) as pool:
        for (g, s), bad in zip(jobs, pool.map(one, jobs)):
            failed += bool(bad)
            text.append(f'{"FAIL" if bad else "ok  "} {g} {s} {bad}')
            print(text[-1], flush=True)
    (a.out / 'results.txt').write_text('\n'.join(text) + '\n')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
