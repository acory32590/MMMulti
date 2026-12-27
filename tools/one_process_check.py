"""Check that games played one after another in one process play as they do alone.

usage: python tools/one_process_check.py --exe build/mmmulti/MMMulti.exe --out DIR [--games mm1 mm2 ...]

Each game plays the fixed boot input from port_checks.py: alone, then in a
chain ("ROM_A options --then ROM_B options"), forwards and backwards with
co-op in every other game, and forwards with co-op in all. Every frame's hash
and every 200th picture must match. Exits 1 if anything differs. ROMs come from
`base roms/`; DIR holds ROM-derived output and must stay out of git.
"""
import argparse
import subprocess
import sys
from pathlib import Path

from port_checks import BOOT, BOOT_FRAMES, GAMES, ROMS, TIMEOUT, env


def leg(game, tag, coop, out):
    return [str(ROMS / GAMES[game][1]), '--frames', str(BOOT_FRAMES), '--input', str(out / 'input.txt'), '--no-save',
            *(['--coop', 'on'] if coop else []), '--hash-out', str(out / f'{tag}.hash'),
            '--present-out', str(out / f'{tag}.png'), '--present-every', '200']


def play(exe, args, tag, out):
    r = subprocess.run([str(exe), *args], capture_output=True, text=True, env=env(), timeout=TIMEOUT)
    (out / f'{tag}.log').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode:
        raise SystemExit(f'{tag}: exit {r.returncode}\n{(r.stdout + r.stderr)[-800:]}')


def result(tag, out):
    pictures = {p.name[len(tag):]: p.read_bytes() for p in out.glob(f'{tag}*.png')}
    return (out / f'{tag}.hash').read_text().splitlines(), pictures


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--games', nargs='+', choices=sorted(GAMES), default=sorted(GAMES))
    a = ap.parse_args()
    exe, out = Path(a.exe).resolve(), Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob('*.png'), *out.glob('*.hash')]:
        old.unlink()
    (out / 'input.txt').write_text('\n'.join(BOOT) + '\n')
    for game in a.games:
        for coop in (False, True):
            tag = f'alone-{game}-{"coop" if coop else "solo"}'
            play(exe, leg(game, tag, coop, out), tag, out)
    bad = 0
    runs = [('forward', a.games, lambda i: i % 2 == 0), ('backward', a.games[::-1], lambda i: i % 2 == 0),
            ('coop', a.games, lambda i: True)]
    for name, order, coop in runs:
        chain = []
        for i, game in enumerate(order):
            chain += (['--then'] if chain else []) + leg(game, f'{name}-{game}', coop(i), out)
        play(exe, chain, name, out)
        for i, game in enumerate(order):
            hashes, pictures = result(f'alone-{game}-{"coop" if coop(i) else "solo"}', out)
            hashes2, pictures2 = result(f'{name}-{game}', out)
            same = len(hashes) == BOOT_FRAMES and pictures and hashes == hashes2 and pictures == pictures2
            bad += not same
            print(f'{name:9} {game} {"co-op" if coop(i) else "solo "} {len(hashes2)} frames, '
                  f'{len(pictures2)} pictures: {"SAME" if same else "DIFFERENT"}')
    print(f'{bad} differ')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
