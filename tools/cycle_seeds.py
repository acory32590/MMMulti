"""Make a port's cycle seed file locally, from the ROM addresses its checks ran in the interpreter.

usage:
  python tools/cycle_seeds.py --game mm5 --exe PATH [--work DIR] [--jobs N] [--fresh]
  python tools/cycle_seeds.py --game mm5 --from DIR [DIR ...] [--fresh]

nesrecomp compiles ahead of time the code it finds by following the ROM; code
reached only through jump tables runs in the interpreter. A seed file lists
that code's addresses so the next build compiles it too. MMMulti does not
commit seed lists (plans/plan-02b-2026-12-21-mm5-cycle-seeds.md): this script makes
one on this PC instead.

With --exe it runs every check of the game through tools/port_checks.py
(output in --work, default build/cycle-seeds/<game>), then merges each
check's miss.txt (the host's --miss-log) into the port's seed file. With
--from it only merges the miss.txt files under existing port_checks output.
An existing seed file is kept and added to, so rerunning with a build made
from it adds whatever that build still interprets; --fresh starts over.

Rebuild the game afterwards (its CMakeLists.txt uses the file when present),
and repeat until a run adds nothing. The seed file lists ROM addresses and is
ROM-derived: it stays in the port folder, out of git.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from port_checks import GAMES, PORTS  # noqa: E402

# The seed file each game's CMakeLists.txt reads (MM5's through patches/mm5).
SEED_FILES = {'mm5': 'cyc_seeds_usa.txt'}
LINE = re.compile(r'^4k:([0-9A-Fa-f]{2}):([0-9A-Fa-f]{4})(?:\s+(\d+))?\s*$')


def read(path, into):
    """Add path's seed lines to into ({(bank, addr): count}); return how many it had."""
    n = 0
    for line in path.read_text(encoding='utf-8').splitlines():
        m = LINE.match(line)
        if m:
            key = (int(m.group(1), 16), int(m.group(2), 16))
            into[key] = into.get(key, 0) + int(m.group(3) or 1)
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game', choices=sorted(SEED_FILES), required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--exe', help='run the checks with this build first')
    src.add_argument('--from', dest='dirs', nargs='+', help='merge existing port_checks output folders')
    ap.add_argument('--work', help='port_checks output folder for --exe (default build/cycle-seeds/<game>)')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--fresh', action='store_true', help='ignore the existing seed file')
    a = ap.parse_args()

    seed = PORTS / GAMES[a.game][0] / SEED_FILES[a.game]
    dirs = [Path(d) for d in a.dirs or []]
    if a.exe:
        work = Path(a.work) if a.work else ROOT / 'build' / 'cycle-seeds' / a.game
        r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'port_checks.py'), 'run', '--game', a.game,
                            '--exe', a.exe, '--out', str(work), '--jobs', str(a.jobs)])
        if r.returncode:
            raise SystemExit(f'port_checks failed ({r.returncode})')
        dirs = [work]

    seeds = {}
    before = read(seed, seeds) if seed.exists() and not a.fresh else 0
    known = set(seeds)
    files = sorted(f for d in dirs for f in d.glob('*/miss.txt'))
    if not files:
        raise SystemExit('no miss.txt found under ' + ', '.join(map(str, dirs)))
    for f in files:
        read(f, seeds)
    added = len(set(seeds) - known)
    seed.write_text(''.join(f'4k:{b:02X}:{x:04X} {c}\n' for (b, x), c in sorted(seeds.items())),
                    encoding='utf-8', newline='\n')
    print(f'{len(files)} miss files; {seed.name}: {before} -> {len(seeds)} addresses ({added} new) at {seed}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
