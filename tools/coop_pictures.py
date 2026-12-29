"""Check what co-op's shared view shows in Mega Man 1, 2, 4, 5 and 6.

usage:
  python tools/coop_pictures.py --exe build/mmmulti/MMMulti.exe --out DIR [--game mm4 ...]

Mega Man 3 has the same check in its port (tests/coop/pictures.py). These two
bugs were found there by hand: the game ran correctly, only the picture was
wrong, so the ports' own checks passed.

bars   Each player's health bar is drawn, player 2's below player 1's, and
       follows that player's own energy; a defeated player's is empty.
hit    An enemy hits one player. If that is Proto Man, no frame may show Mega
       Man, and the white burst must flash as it does for Mega Man. The same
       hit on Mega Man is the reference: it must show his blue and the burst,
       or the check sees nothing.
suit   Mega Man 6 only: the same in the Power and Jet suits, where only Proto
       Man's head is drawn. It must not cover the burst.
out    The same hit at the last unit of energy: that player's bar goes empty
       and the other player's stays full.

Only the players, one enemy and energy are set up; the game does the hit.
Reads ROMs from `base roms/`. DIR holds ROM-derived pictures and must stay out
of git.
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'ports/MegaMan2NESRecomp/tools')]
import qa_route  # noqa: E402
from port_checks import GAMES, ROMS, env  # noqa: E402

# Mega Man 6: suit, its weapon and its fuel, for no suit, Jet and Power.
SUIT = ({}, {0x9B: 1, 0x699: 1, 0x9C: 27}, {0x9B: 2, 0x699: 7, 0x9C: 27})
CONTACT = 6     # frames the enemy stays: it must be gone before the pictures count


def route(game, name, before):
    path = ROOT / 'ports' / GAMES[game][0] / 'tests/routes' / name
    return [x for x in qa_route.expand(path)[1] if int(x.split()[0]) < before and 'SAVESTATE' not in x]


def enemy(frame, slot, fields):
    return [f'{frame} POKE {address + slot:04X} {value:02X}' for address, value in fields.items()]


# at: where the hit player and the other one stand, in pixels.
# boot: input up to a stage with both players standing. ready: frame to save.
# pose: a player's fields besides x. foe: the enemy that hits, given the hit
# player's x. gone: the byte that says the enemy is there, cleared after the hit.
# roster: option values for Mega Man first and Proto Man first.
SETUP = {
    'mm1': dict(
        boot=lambda: ['0 -', '0 2:-', '180 START', '181 -', '360 START', '361 -'], ready=1480, first_seat=1, at=(112, 40), gone=0x432,
        poke='--coop-test-poke', x=0x480, hp=0x6A, pose={0x55: 0},
        foe=lambda f, x: enemy(f, 18, {0x400: 255, 0x420: 6, 0x440: 0, 0x460: 0, 0x480: x, 0x4A0: 0, 0x4C0: 0,
                                       0x4E0: 0, 0x600: 176, 0x620: 0, 0x640: 127, 0x660: 0, 0x680: 0, 0x6A0: 1,
                                       0x6C0: 8, 0x6E0: 0x21}),
        flags=[], roster=('--coop-p1', 'megaman', 'protoman')),
    'mm2': dict(
        boot=lambda: route('mm2', 'coop_combat.route', 1690), ready=1690, first_seat=1, at=(181, 70), gone=0x430,
        poke='--coop-test-poke', x=0x460, hp=0x6C0, pose={},
        foe=lambda f, x: enemy(f, 16, {0x400: 0x35, 0x420: 0x81, 0x440: 0, 0x460: x - 4, 0x480: 0, 0x4A0: 0xA4,
                                       0x4C0: 0, 0x4E0: 0, 0x600: 0, 0x620: 0, 0x640: 0, 0x660: 0, 0x680: 0,
                                       0x6A0: 0, 0x6C0: 0x14, 0x6E0: 4}),
        flags=['--protoman', 'on'], roster=('--coop-p1', 'megaman', 'protoman')),
    'mm4': dict(
        boot=lambda: route('mm4', 'coop-contact-guest.route', 2440), ready=2440, first_seat=0, at=(176, 80), gone=0x308,
        poke='--mm4-coop-poke', x=0x330, hp=0xB0, pose={0x3C: 0},
        foe=lambda f, x: enemy(f, 8, {0x300: 0x51, 0x330: x, 0x348: 0, 0x378: 0xB4, 0x390: 0, 0x408: 0x8F,
                                      0x420: 2, 0x438: 0xFF, 0x528: 0xD0, 0x558: 0x18, 0x588: 0xCD, 0x5A0: 0xA6,
                                      0x3A8: 0, 0x3C0: 0, 0x3D8: 0, 0x3F0: 0, 0x5B8: 0}),
        flags=[], roster=('--coop-roster', 'megaman-protoman', 'protoman-megaman')),
    'mm5': dict(
        boot=lambda: route('mm5', 'coop-combat.input', 2440), ready=2440, first_seat=0, at=(176, 80), gone=0x308,
        poke='--coop-test-poke', x=0x330, hp=0xB0, pose={0x5B8: 0},
        foe=lambda f, x: [f'{f} UNHOLD 0308', *enemy(f, 8, {
            0x300: 0x55, 0x330: x, 0x348: 0, 0x378: 0xB4, 0x390: 0, 0x408: 0x87, 0x450: 8, 0x528: 0x80,
            0x558: 1, 0x540: 0, 0x570: 0, 0x588: 0x2C, 0x5A0: 0xF3})],
        flags=[], roster=('--coop-roster', 'megaman', 'protoman')),
    'mm6': dict(
        boot=lambda: route('mm6', 'coop-life.route', 4130), ready=4130, first_seat=0, at=(128, 48), gone=0x3A8,
        poke='--mm6-coop-poke', x=0x486, hp=0x3E5, pose={},
        foe=lambda f, x: ['4140 UNHOLD 03A8-03B6', *enemy(f, 8, {
            **{a: 0 for a in range(0x486, 0x640, 0x17)}, 0x3A0: 0x14, 0x3B7: 1, 0x3CE: 0x0C, 0x3E5: 0, 0x3FC: 0xFF,
            0x413: 0x83, 0x42A: 0x12, 0x441: 0x30, 0x458: 0x20, 0x46F: 0, 0x486: x, 0x4CB: 0x70})],
        flags=[], roster=('--coop-roster', 'megaman-protoman', 'protoman-megaman')),
}


def read_png(path):
    data, at, packed = path.read_bytes(), 8, b''
    while at < len(data):
        size, kind = struct.unpack('>I4s', data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        at += 12 + size
        if kind == b'IHDR':
            width, height, _, color = struct.unpack('>IIBB', body[:10])
        elif kind == b'IDAT':
            packed += body
    raw, step = zlib.decompress(packed), {2: 3, 6: 4}[color]
    span, rows = width * step, []
    last = bytearray(span)
    for y in range(height):
        how, line = raw[y * (span + 1)], bytearray(raw[y * (span + 1) + 1:(y + 1) * (span + 1)])
        for x in range(span if how else 0):
            a = line[x - step] if x >= step else 0
            b, c = last[x], last[x - step] if x >= step else 0
            p = a + b - c
            near = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            line[x] = (line[x] + (0, a, b, (a + b) // 2, near)[how]) & 255
        last = line
        rows.append([tuple(line[x:x + 3]) for x in range(0, span, step)])
    return rows


def meter(rows, seat):
    """Lit lines of a bar, one per unit of energy; None when no bar is drawn."""
    part = [rows[y][8:16] for y in range(20 + 76 * seat, 76 + 76 * seat)]
    if not all(r.count((0, 0, 0)) >= 2 for r in part):
        return None
    return sum(r.count((0, 0, 0)) < 4 for r in part)


def count(rows, x, test):
    """Pixels around the hit player, wide enough for the knock-back."""
    return sum(test(*p) for row in rows[90:200] for p in row[x - 32:x + 40])


def blue(r, g, b):
    return b > 200 and r < 100


def white(r, g, b):
    return min(r, g, b) > 240


def red(r, g, b):
    return r > 180 and g < 90 and b < 90


def check(game, exe, out):
    s, results = SETUP[game], []
    rom = ROMS / GAMES[game][1]
    out = out / game
    shutil.rmtree(out, ignore_errors=True)
    hit_at = s['ready'] + 20
    full = 0x80 if game in ('mm4', 'mm5') else 0    # flag kept with the energy
    base = 1 if game == 'mm6' else 0                # Mega Man 6 counts from 0: 27 is full

    def run(name, lines, flags, frames):
        d = out / name
        d.mkdir(parents=True)
        (d / 'input.txt').write_text('\n'.join(sorted(lines, key=lambda x: int(x.split()[0]))) + '\n')
        r = subprocess.run([str(exe), str(rom), '--no-save', '--config', str(d / 'config.ini'), '--frames', str(frames),
                            '--input', str(d / 'input.txt'), '--coop', 'on', *s['flags'], *flags],
                           cwd=exe.parent, env=env(), capture_output=True, text=True, timeout=110)
        (d / 'run.log').write_text(r.stdout + r.stderr)
        if r.returncode:
            raise RuntimeError(f'{game} {name}: exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}')
        return d

    def poke(frame, seat, fields):
        return [x for a, v in fields.items()
                for x in (s['poke'], f'{frame}:{seat + s["first_seat"]}:{a:X}:{v:X}')]

    def boot(first):
        flags = [s['roster'][0], s['roster'][1 + first]]
        d = run(f'boot-{first}', s['boot'](), [*flags, '--save-state', f'{s["ready"]}:{out}/{first}.cycstate'],
                s['ready'] + 1)
        return d and flags

    with ThreadPoolExecutor(2) as pool:
        rosters = list(pool.map(boot, (0, 1)))

    def shots(name, first, lines, pokes, frames):
        d = run(name, [f'{s["ready"]} -', *lines],
                [*rosters[first], '--load-state', f'{out}/{first}.cycstate', *pokes,
                 '--present-out', str(out / name / 'p.png'), '--present-every', '1'], max(frames) + 2)
        pictures = {int(re.search(r'_(\d+)\.png$', p.name)[1]): p for p in d.glob('p_*.png')}
        return [read_png(pictures[f]) for f in frames]

    def bars(name, energy):
        pokes = [x for seat in (0, 1) for x in poke(s['ready'] + 5, seat, {s['hp']: energy[seat]})]
        rows = shots(name, 0, [], pokes, [s['ready'] + 12])[0]
        got = [meter(rows, 0), meter(rows, 1)]
        want = [(v & 0x1F) + base for v in energy]
        return name, got == want, {'want': want, 'got': got}

    def hit(seat, first, suit=0):
        name = f'{("hit", "suit-jet", "suit-power")[suit]}-{"proto" if seat != first else "mega"}-as-{seat + 1}'
        x, place = s['at'][0], s['ready'] + 5
        pokes = poke(place, seat, {s['x']: s['at'][0], **s['pose'], **SUIT[suit]}) + poke(place, seat ^ 1, {s['x']: s['at'][1]})
        pictures = shots(name, first, [*s['foe'](hit_at, x), f'{hit_at + CONTACT} POKE {s["gone"]:04X} 00'], pokes,
                         range(hit_at + CONTACT + 2, hit_at + 34))
        return name, *([count(p, x, test) for p in pictures] for test in (blue, red, white))

    def defeat(seat):
        x, place = s['at'][0], s['ready'] + 5
        pokes = poke(place, seat, {s['x']: x, s['hp']: full | (1 - base), **s['pose']}) + poke(place, seat ^ 1, {s['x']: s['at'][1]})
        end = hit_at + 40
        rows = shots(f'out-{seat + 1}', 0, [*s['foe'](hit_at, x), f'{hit_at + CONTACT} POKE {s["gone"]:04X} 00'], pokes, [end])[0]
        got = [meter(rows, 0), meter(rows, 1)]
        want = [28, 28]
        want[seat] = 0
        return f'out-{seat + 1}', got == want, {'want': want, 'got': got}

    with ThreadPoolExecutor(3) as pool:
        work = [pool.submit(bars, 'bars-energy', (full | 10, full | 20)), pool.submit(bars, 'bars-full', (full | (28 - base),) * 2),
                *(pool.submit(defeat, seat) for seat in (0, 1))]
        # first: who is player 1 (0 Mega Man, 1 Proto Man)
        hits = {(seat, first): pool.submit(hit, seat, first) for seat in (0, 1) for first in (0, 1)}
        suits = {(suit, seat, first): pool.submit(hit, seat, first, suit)
                 for suit in (1, 2) for seat in (0, 1) for first in (0, 1)} if game == 'mm6' else {}
        results += [w.result() for w in work]
        for seat in (0, 1):
            _, seen, _, burst = hits[seat, seat].result()              # Mega Man in this seat
            name, blues, reds, whites = hits[seat, seat ^ 1].result()   # Proto Man in this seat
            # The scenery can be blue or red too, so compare how much each colour
            # comes and goes: a body appears and is replaced by the burst.
            body, stray = max(seen) - min(seen), max(blues) - min(blues)
            ok = body > 40 and stray < body / 4 and max(reds) - min(reds) > 20
            results.append((name, ok, {'mega_blue': seen, 'proto_blue': blues, 'proto_red': reds}))
            flash, own = max(burst) - min(burst), max(whites) - min(whites)
            results.append((name.replace('hit', 'burst'), flash > 100 and own > flash * 0.7,
                            {'mega_white': burst, 'proto_white': whites}))
        for suit, seat in sorted({k[:2] for k in suits}):
            _, _, _, burst = suits[suit, seat, seat].result()
            name, _, _, whites = suits[suit, seat, seat ^ 1].result()
            results.append((name, max(burst) - min(burst) > 100 and abs(max(whites) - max(burst)) < 12,
                            {'mega_white': burst, 'proto_white': whites}))
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--game', nargs='+', choices=list(SETUP), default=list(SETUP))
    a = p.parse_args()
    good = True
    with ThreadPoolExecutor(2) as pool:
        for game, work in [(g, pool.submit(check, g, a.exe.resolve(), a.out.resolve())) for g in a.game]:
            try:
                results = work.result()
            except Exception as e:  # one game's failure must not hide the others
                results = [('setup', False, str(e))]
            for name, ok, detail in results:
                good &= ok
                print('ok  ' if ok else 'FAIL', game, name, json.dumps(detail), flush=True)
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
