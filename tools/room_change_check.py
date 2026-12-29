"""Check co-op room changes in Mega Man 1, 3, 4 and 6.

usage:
  python tools/room_change_check.py --exe build/mmmulti/MMMulti.exe --out DIR
                                    [--game mm1 ...] [--keep]

mm1  A ladder scrolls at once, without the original's half-second pauses
     before and after, and ends on the same picture as solo.
mm3  After a ladder, a drop, or a camera jump right after a ladder, every
     background column on screen is the stage's own, in every frame.
mm4  The one exit that leads back to an earlier screen (stage 11, screen 22
     to 12) takes both players, whoever leads and with either wait setting.
mm6  A ladder, an open exit and a boss door take as long as in solo.

The test only places the players and presses buttons. A case that passes
deletes its files; a failed one keeps them (--keep keeps all). Results go to
DIR/results.txt. DIR holds ROM-derived output: keep it out of git. Reads ROMs
from `base roms/`.
"""
import argparse
import json
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

from boss_clear_check import ROOT, at, route
from port_checks import GAMES, ROMS, env

sys.path.insert(0, str(ROOT / 'ports/Megaman3NESRecomp/tests/coop'))
import coop_run  # noqa: E402


def records(path):
    """RAM and nametable memory at the end of each frame of a --frame-log."""
    data, pos = path.read_bytes(), 12
    while pos < len(data):
        h = struct.unpack_from('<9I', data, pos)
        pos += 324
        yield h[0] + 1, data[pos:pos + 2048], data[pos + h[3]:pos + h[3] + h[4]]
        pos += sum(h[3:])


class Check:
    def __init__(self, a):
        self.exe, self.out = a.exe, a.out

    def play(self, name, game, lines, flags, first, last):
        d = self.out / name
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / 'input.txt').write_text('\n'.join(sorted(lines, key=at)) + '\n')
        r = subprocess.run([str(self.exe), str(ROMS / GAMES[game][1]), '--no-save', '--config', str(d / 'config.ini'),
                            '--frames', str(last), '--input', str(d / 'input.txt'), '--frame-log', str(d / 'log.bin'),
                            '--frame-log-frames', f'{first}:{last - 1}', *flags],
                           cwd=self.exe.parent, env=env(), capture_output=True, text=True, timeout=150)
        (d / 'run.log').write_text(r.stdout + r.stderr)
        assert not r.returncode, (r.stdout + r.stderr)[-300:]
        return list(records(d / 'log.bin'))

    # Each case returns what went wrong (an empty list when nothing did) and the numbers.
    def mm1(self, name, link):
        down = link == 'down'
        screen, first, room = (4, 4, 1) if down else (3, 0, 0)
        lines = ['0 -', '180 START', '181 -', '360 START', '361 -', '1490 POKE 001A 00', f'1490 POKE 001B {screen:02X}',
                 f'1490 POKE 0027 {first:02X}', f'1490 POKE 0028 {screen:02X}', f'1490 POKE 0029 {room:02X}',
                 f'1491 {"DOWN" if down else "UP"}', '1520 -', *[f'1490 POKE {0x600 + s:04X} F8' for s in range(16, 32)]]
        body = {0x460: screen, 0x480: 216, 0x600: 232 if down else 8, 0x400: 21, 0x420: 80, 0x440: 0, 0x640: 0, 0x680: 0,
                0x660: 0, 0x4A0: 0, 0x620: 0, 0x30: 12, 0x55: 255}
        ends, info = [], {}
        for mode in ('solo', 'coop'):
            flags, extra = ['--coop', 'off'], [f'1490 POKE {a:04X} {v:02X}' for a, v in body.items()]
            if mode == 'coop':
                stand = {**body, 0x600: 180, 0x400: 0, 0x420: 64, 0x30: 0}
                flags, extra = ['--coop', 'on'], []
                for seat, values in ((1, body), (2, stand)):
                    flags += [x for a, v in values.items() for x in ('--coop-test-poke', f'1490:{seat}:{a:X}:{v:X}')]
            log = self.play(f'{name}/{mode}', 'mm1', lines + extra, flags, 1488, 1750)
            begin = next(i for i, x in enumerate(log) if x[1][0x26])
            scroll = next(i for i, x in enumerate(log) if x[1][0x1E])
            end = next(i for i, x in enumerate(log) if i > scroll and not x[1][0x26])
            info[mode] = dict(pause=scroll - begin, total=end - begin)
            ends.append((log[end][2], log[end][1][0x1B]))
        bad = [] if info['coop']['pause'] <= 2 and info['coop']['total'] <= 66 else ['the room change pauses']
        return bad + ([] if ends[0] == ends[1] else ['not the same picture as solo']), info

    def mm6(self, name, link):
        stage, page, go, x, y = dict(ladder=(2, 3, 'UP', 216, 24), right=(2, 8, 'RIGHT', 214, 180), door=(5, 21, 'RIGHT', 228, 148))[link]
        lines = [x for x in route('mm6', 'proto-fixture.route') if at(x) < 2800]
        lines += [f'2690 HOLD 0051 {stage:02X}', f'2690 HOLD 0684 {page:02X}', '2810 UNHOLD 0051', '2810 UNHOLD 0684',
                  '2810 HOLD 03A8-03B5 00', f'3010 {go}', '3055 -']
        when, seen = 3009 if link == 'ladder' else 2890, []
        for mode in ('solo', 'coop'):
            flags, extra = ['--coop', 'off'], [f'{when} POKE 0486 {x:02X}', f'{when} POKE 04CB {y:02X}']
            if mode == 'coop':
                flags, extra = ['--coop', 'on'], []
                for seat in (0, 1):
                    flags += ['--mm6-coop-poke', f'{when}:{seat}:486:{x:X}', '--mm6-coop-poke', f'{when}:{seat}:4CB:{y:X}']
            log = self.play(f'{name}/{mode}', 'mm6', lines + extra, flags, 3000, 3300)
            seen.append([(m[0x57], m[0x56], m[0x58]) for _, m, _ in log])      # screen, x and y of the camera
        moved = [next((i for i, v in enumerate(s) if v != s[0]), None) for s in seen]
        info = dict(first_move=moved, screens=[[s[0][0], s[-1][0]] for s in seen])
        return ([] if seen[0] == seen[1] and seen[1][-1][0] == page + 1 else ['not the same scroll as solo']), info

    def mm4(self, name, leader, both):
        me, peer = ('2:', '') if leader else ('', '2:')
        lines = [x for x in route('mm4', 'coop-boss.route') if at(x) < 2390 and '001F' not in x]
        lines += ['2390 POKE 002E 01', '2390 HOLD 0305-0317 00', f'2600 {me}RIGHT', f'2900 {me}-']
        if both:
            lines += [f'2700 {peer}RIGHT', f'2900 {peer}-']
        flags = ['--protoman', 'on', '--no-flicker', 'on', '--mm4-qa-entry', '11,22,12,0,0,1', '--coop', 'on',
                 '--coop-wait', 'both' if both else 'either', '--mm4-controls-log', str(self.out / name / 'frames.jsonl')]
        for seat in (0, 1):
            x = 200 if seat == leader else 210 if both else 40
            for a, v in {0x330: x, 0x378: 150, 0x390: 0, 0x30: 0, 0x3D8: 0, 0x3F0: 0, 0x3C: 60}.items():
                flags += ['--mm4-coop-poke', f'2390:{seat}:{a:X}:{v:X}']
        log = self.play(name, 'mm4', lines, flags, 2380, 2950)
        rows = {r['frame']: r['coop'] for r in map(json.loads, (self.out / name / 'frames.jsonl').read_text().splitlines())}
        last, left = rows[2949], next((f for f, m, _ in log if f > 2602 and m[0xF9] != 22), None)
        info = dict(left=left, screens=[p[5] for p in last['players']], dead=last['dead'], failed=last['failed'])
        ok = info['screens'] == [12, 12] and last['dead'] == [0, 0] and not last['failed'] and left and (left >= 2700) == both
        return ([] if ok else ['not both on screen 12']), info

    def mm3(self, name, link, leader):
        run, other, end = self.runner, leader ^ 1, 8100
        me, place, pokes, lines = coop_run.pad(leader), coop_run.place, [], []
        ladder = link != 'drop'
        room, x = (coop_run.FIRST, 984) if ladder else (coop_run.PIPES, 1960)
        # The counters as the game leaves them with this screen loaded.
        lines += ['7345 POKE 24 1F', f'7345 POKE 29 {room[1]:02X}', '7345 POKE 23 01', '7345 POKE 25 00']
        for f in (7347, 7372, 7396):
            pokes += place(f, leader, x, 40, state=3, climb=0x4C, climb_page=1, pose=10) if ladder else place(f, leader, x, 60)
            pokes += place(f, other, 776 if ladder else 1765, 90 if ladder else 100)
        if ladder:      # up to screen 4, then a fall back down to screen 3
            lines += [f'7398 {me}UP', f'7470 {me}-']
            pokes += place(7640, leader, 1240, 232, state=1, climb=0, climb_page=0)
        else:
            pokes += place(7398, leader, x, 232, state=1, climb=0, climb_page=0)
        if link == 'jump':      # both more than a screen away at once, as an old save state can have them
            pokes += place(7760, 0, 500, 90) + place(7760, 1, 508, 90)
        for pad in ('1:', '2:'):
            go = 'LEFT' if ladder else 'RIGHT'
            for f in range(7800, end, 40):
                lines += [f'{f} {pad}{go}+A', f'{f + 28} {pad}{go}']
        pokes += [x for f in range(7399, end, 100) for seat in (0, 1) for x in coop_run.poke(f, seat, hurt=127)]
        d, rows = run.case(name, 'plain', room, lines, pokes, end,
                           ['--frame-log', str(self.out / name / 'log.bin'), '--frame-log-frames', f'7350:{end - 1}'])
        wrong, checked, cameras = [], 0, set()
        for f, m, c in records(d / 'log.bin'):
            if m[0x50] or m[0xFA] or m[0xF8] or rows.get(f, {}).get('scene') or f == 7761:
                continue
            camera = m[0xF9] * 256 + m[0xFC]
            first = camera // 8
            # The column at the left edge may arrive one frame late, as it leaves the picture's border.
            checked += 1
            cameras.add(camera)
            if min(sum(bytes(c[nt + y * 32 + (w & 31)] for y in range(28)) != self.column(w) for w in range(first + 2, first + 31))
                   for nt in (0, 1024)):
                wrong.append(f)
        info = dict(checked=checked, wrong=len(wrong), first=wrong[:3], camera=[min(cameras), max(cameras)])
        ok = checked > 500 and not wrong and not rows[end - 1]['failures'] and len(cameras) > 20
        return ([] if ok else ['wrong background columns' if wrong else 'the run did not go as planned']), info

    def boot_mm3(self):
        rom = ROMS / GAMES['mm3'][1]
        self.runner = coop_run.Runner(SimpleNamespace(exe=self.exe, rom=rom, out=self.out))
        self.runner.boot('plain', [])
        prg, stage = rom.read_bytes()[16:], 5
        level, bank = prg[stage * 0x2000:], prg[0x1E * 0x2000 + 0x8B9 + stage] * 0x2000
        tiles, known = prg[bank:bank + 0x2000], {}

        def column(w):
            """The 28 tiles of a background column, from the stage data (as level_tile in mm3_widescreen.c)."""
            if w not in known:
                c, cells = w & 31, []
                for y in range(28):
                    big = tiles[0xF00 + level[0xA00 + (w >> 5)] * 64 + (y >> 2) * 8 + (c >> 2)]
                    small = tiles[0x1700 + big * 4 + (y >> 1 & 1) * 2 + (c >> 1 & 1)]
                    cells.append(tiles[(0x1D00 if y & 1 else 0x1B00) + (c & 1) * 256 + small])
                known[w] = bytes(cells)
            return known[w]
        self.column = column


CASES = {
    'mm1': {'ladder-up': ('up',), 'ladder-down': ('down',)},
    'mm3': {f'{link}-lead-{s + 1}': (link, s) for link in ('ladder', 'drop', 'jump') for s in (0, 1)},
    'mm4': {f'back-{"both" if both else "either"}-lead-{s + 1}': (s, both) for both in (False, True) for s in (0, 1)},
    'mm6': {link: (link,) for link in ('ladder', 'right', 'door')},
}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--game', nargs='+', choices=list(CASES), default=list(CASES))
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()
    check, report = Check(a), []

    def run(game, case):
        name = f'{game}-{case}'
        try:
            if game == 'mm3':
                boot.result()
            bad, info = getattr(check, game)(name, *CASES[game][case])
        except Exception as e:      # one failure must not hide the others
            bad, info = [f'{type(e).__name__}: {str(e)[:300]}'], {}
        if not bad and not a.keep:
            shutil.rmtree(a.out / name)
        return bad, info

    with ThreadPoolExecutor(1) as first, ThreadPoolExecutor(5) as pool:
        boot = first.submit(check.boot_mm3) if 'mm3' in a.game else None
        # Mega Man 3 waits for its boot, so its cases go last.
        order = sorted(((g, c) for g in a.game for c in CASES[g]), key=lambda j: j[0] == 'mm3')
        for (game, case), job in [(j, pool.submit(run, *j)) for j in order]:
            bad, info = job.result()
            report.append(f'{"FAIL" if bad else "ok  "} {game} {case} {"; ".join(bad)} {json.dumps(info)}')
            print(report[-1], flush=True)
    failed = any(x.startswith('FAIL') for x in report)
    if boot and not failed and not a.keep:
        shutil.rmtree(a.out / 'boot-plain')
    (a.out / 'results.txt').write_text('\n'.join(report) + '\n')
    return failed


if __name__ == '__main__':
    sys.exit(main())
