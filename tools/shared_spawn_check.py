"""Check that enemies and platforms appear on the shared co-op screen, and that a boss's health bar is seen filling up.

usage:
  python tools/shared_spawn_check.py --exe build/mmmulti/MMMulti.exe --out DIR [--keep]

Mega Man 4 and 5 start actors for the shared screen in the port, because the
cartridge only looks at the leading player's own camera. Cases:

  edge      a spawn point comes over the picture's edge; the actor first moves
            away from it and must still be there
  scroll    an actor only the partner's half of the picture shows must stay
            while both players walk and new scenery is loaded
  return    a spawn point leaves the picture but not the leader's camera; when
            it comes back, so must its actor
  boss-bar  while the boss's bar fills up, the picture must show its height

Set up by the test: the stage, where the players stand, protection from harm,
and (return) emptying the actor slots while the spawn point is out of sight.
In `return` both walk until it is in view, then the partner walks back and
forth.
A case that passes deletes its files; a failed one keeps them (--keep keeps
all). DIR holds ROM-derived output: keep it out of git.
"""
import argparse
import shutil
import struct
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from boss_clear_check import PLAN, at, native
from port_checks import GAMES, ROMS, env

POKE = dict(mm4='--mm4-coop-poke', mm5='--coop-test-poke')
BOOT5 = ['300 START', '302 -', '600 START', '602 -', '900 START', '902 -', '1500 RIGHT', '1550 -', '1570 A', '1590 -', '1620 B', '1622 -']
# Case, stage, spawn point, and the two players' places relative to it, one pair every 40 frames.
CASES = [('mm4', 'edge', 3, 1, [(-144, -144), (-122, -122)]),
         ('mm4', 'scroll', 5, 1, [(-190, -10)]),
         ('mm4', 'return', 5, 1, []), ('mm5', 'return', 5, 0, []),
         *[(g, 'boss-bar', 0, 0, []) for g in ('mm4', 'mm5', 'mm6')]]


def spawn_x(game, stage, index):
    rom = (ROMS / GAMES[game][1]).read_bytes()[16:]
    bank, screen, x = (stage | 0x20, 0x1100, 0x1180) if game == 'mm4' else (stage, 0xA00, 0xA80)
    return rom[bank * 0x2000 + screen + index] * 256 + rom[bank * 0x2000 + x + index]


def picture(path):
    """Rows of (r, g, b) from a PNG the program wrote."""
    b, pos, data = path.read_bytes(), 8, b''
    while pos < len(b):
        n, tag = struct.unpack_from('>I4s', b, pos)
        body = b[pos + 8:pos + 8 + n]
        if tag == b'IHDR':
            width, height, _, kind = struct.unpack_from('>IIBB', body)
        elif tag == b'IDAT':
            data += body
        pos += 12 + n
    n = {2: 3, 6: 4}[kind]
    data, rows, up = zlib.decompress(data), [], bytearray(width * n)
    for y in range(height):
        start = y * (width * n + 1)
        how, line = data[start], bytearray(data[start + 1:start + 1 + width * n])
        for i in range(width * n):
            a, c = (line[i - n], up[i - n]) if i >= n else (0, 0)
            b_ = up[i]
            guess = a + b_ - c
            paeth = min((abs(guess - a), 0, a), (abs(guess - b_), 1, b_), (abs(guess - c), 2, c))[2]
            line[i] = (line[i] + (0, a, b_, (a + b_) // 2, paeth)[how]) & 255
        rows.append([tuple(line[x * n:x * n + 3]) for x in range(width)])
        up = line
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()

    def run(game, case, lines, frames, flags, saves=()):
        d = a.out / f'{game}-{case}'
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / 'input.txt').write_text('\n'.join(sorted(lines, key=at)) + '\n')
        r = subprocess.run([str(a.exe), str(ROMS / GAMES[game][1]), '--no-save', '--config', str(d / 'config.ini'), '--frames', str(frames),
                            '--input', str(d / 'input.txt'), '--coop', 'on', '--no-flicker', 'on', *flags,
                            *[x for f in saves for x in ('--save-state', f'{f}:{d}/{f}.cycstate')]],
                           cwd=a.exe.parent, env=env(), capture_output=True, text=True, timeout=150)
        (d / 'run.log').write_text(r.stdout + r.stderr)
        if r.returncode:
            raise RuntimeError(f'exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}')
        return d

    def spawns(game, case, stage, index, places):
        x = spawn_x(game, stage, index)
        if game == 'mm4':
            lines = [s for s in PLAN['mm4'][0](None)[0] if at(s) < 2390 and '001F' not in s]
            flags = ['--mm4-qa-entry', f'{stage},0,0,0,0,0']
        else:
            lines, flags = BOOT5 + [f'1640 HOLD 0026 {stage:02X}', '2300 UNHOLD 0026'], []
        back = 2445 + int((x - 250) / 1.3)      # both stand 120 pixels before it
        if case == 'return':
            places = [(130 - x, 130 - x)]
        for i, place in enumerate(places):
            for seat, offset in enumerate(place):
                for address, value in {0x330: (x + offset) & 255, 0x348: (x + offset) >> 8, 0x378: 100, 0x390: 0, 0x3D8: 0, 0x3F0: 0,
                                       0x30: 0, 0x3C: 120}.items():
                    flags += [POKE[game], f'{2440 + 40 * i}:{seat}:{address:X}:{value:X}']
        end = 2440 + 40 * len(places)
        saves = [end - 20]
        if case == 'scroll':
            lines += ['2445 RIGHT', '2445 2:RIGHT']
            saves = range(2450, end, 3)
        if case == 'return':
            lines += ['2445 RIGHT', '2445 2:RIGHT', f'{back} -', f'{back} 2:LEFT', *[f'{f} POKE {what}' for f in range(back + 60, back + 70) for what in ('0308-0317 00', '0440-044F FF')],
                      f'{back + 72} 2:RIGHT', f'{back + 165} 2:-']
            for seat in (0, 1):
                flags += [x for f in range(2500, back + 165, 60) for x in (POKE[game], f'{f}:{seat}:3C:78')]
            saves, end = [back - 5, back + 71, back + 165], back + 167
        d = run(game, case, lines, end, flags, saves)
        there = [any(ram[0x300 + s] and ram[0x438 + s] == index for s in range(8, 24)) for ram in (native(d / f'{f}.cycstate') for f in saves)]
        want = [True, False, True] if case == 'return' else [True] * len(there)
        return d, there == want, f'there: {"".join(".x"[v] for v in there)}'

    def bar(game):
        lines, flags, _ = PLAN[game][0](None)
        first, last, every = dict(mm4=(2700, 3000, 10), mm5=(4080, 4260, 10), mm6=(3850, 3980, 10))[game]
        d = run(game, 'boss-bar', lines, last + 1, [*flags, '--present-out', str(a.out / f'{game}-boss-bar/v.png'), '--present-every', str(every),
                                                  '--present-size', '256x240'], range(first, last, every))
        seen = []
        for f in range(first, last, every):
            ram = native(d / f'{f}.cycstate')
            on = ram[dict(mm4=0x132, mm5=0x2F, mm6=0x642)[game]] & 129
            health = ram[dict(mm4=0xBF, mm5=0x450 + ram[0x56], mm6=0x3ED)[game]] & 127
            if on:      # white pixels down the bar's middle: one row in two is lit
                rows = picture(d / f'v_{f:05d}.png')
                seen.append((health, sum(rows[y][244] != (0, 0, 0) for y in range(20, 76))))
        rising = [s for s in seen if s[0] < 27]
        # The picture may be one step (one health unit) behind the memory.
        good = len({s[0] for s in rising}) >= 4 and all(abs(lit - hp) <= 1 for hp, lit in seen)
        return d, good, f'health and lit rows: {seen}'

    def job(c):
        game, case, stage, index, places = c
        try:
            d, good, info = bar(game) if case == 'boss-bar' else spawns(*c)
            if good and not a.keep:
                shutil.rmtree(d)
        except Exception as e:      # one failure must not hide the others
            good, info = False, f'{type(e).__name__}: {e}'
        return good, f'{"ok  " if good else "FAIL"} {game} {case} {info}'

    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(job, CASES))
    print('\n'.join(line for _, line in done))
    (a.out / 'results.txt').write_text('\n'.join(line for _, line in done) + '\n')
    return any(not good for good, _ in done)


if __name__ == '__main__':
    sys.exit(main())
