"""Check the co-op rules that need three players or more (Mega Man 1, 4, 5 and 6).

usage:
  python tools/many_players_check.py --exe build/mmmulti/MMMulti.exe --out DIR
                                     [--game mm1 ...] [--case exit ...] [--keep]

Mega Man 2 has its own checks, and Mega Man 3's are in its port
(tests/coop/many.py).

exit     One of four takes an exit, each of two players leading: all arrive.
wait     "Wait for everyone": the room changes only when the last one is there.
missing  The player everybody waits for leaves the match: the others go on.
waiter   A player who waits leaves the match: the others still wait, then go.
leader   The leader leaves in the middle of a room change: the others arrive.
walk     One of five walks off: the others stay where they are, and the walker
         stops at the edge of the shared view (in Mega Man 1, of the room).
alone    The only player alive leaves: the stage starts again for the others.

The test only places the players and presses buttons. A case that passes
deletes its files; a failed one keeps them (--keep keeps all). Results go to
DIR/results.txt. DIR holds ROM-derived output: keep it out of git. Reads ROMs
from `base roms/`.
"""
import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from boss_clear_check import at, route
from port_checks import GAMES, ROMS, env

CASES = ('exit-1', 'exit-3', 'wait-1234', 'wait-4132', 'missing', 'waiter', 'leader', 'walk-1', 'walk-3', 'alone')


class MM1:
    """A ladder up from screen 3 of Cut Man's stage."""
    log, poke, first = '--coop-report', '--coop-test-poke', 1
    wait, flags = ['--coop-wait-both', 'on'], []
    mid, tries = 12, 3
    go, end, go_key, new, walk, wide = 1500, 2000, 'UP', 4, (942, 180), 160
    guard = {0x55: 255}
    dead = {0x6A: 0, 0x600: 244}

    @staticmethod
    def lines(walking):
        return ['0 -', '180 START', '181 -', '360 START', '361 -', '1490 POKE 001A 00', '1490 POKE 001B 03',
                '1490 POKE 0027 00', '1490 POKE 0028 03', '1490 POKE 0029 00',
                *[f'{f} POKE {0x600 + s:04X} F8' for s in range(16, 32) for f in range(1480, 1700, 20)]]

    @staticmethod
    def stand(x, y=180):
        return {0x460: x >> 8, 0x480: x & 255, 0x600: y, 0x400: 0, 0x420: 64, 0x440: 0, 0x640: 0, 0x680: 0, 0x660: 0,
                0x4A0: 0, 0x620: 0, 0x30: 0, 0x55: 255}

    @classmethod
    def idle(cls, i):
        return cls.stand(3 * 256 + 150 + 12 * i)

    @classmethod
    def at_exit(cls):
        return {**cls.stand(3 * 256 + 216, 8), 0x400: 21, 0x420: 80, 0x30: 12}

    @staticmethod
    def see(row):
        return dict(x=row['x'], alive=row['alive'], hp=row['hp'], leader=row['anchor'], failures=row['failures'],
                    waiting=row['waiting'], gone=row['withdrawn'], lives=row['lives'], ready=row['ready'])


class MM6:
    """The ladder up from screen 3 of stage 2, and the wide first room of that stage."""
    log, poke, first = '--mm6-controls-log', '--mm6-coop-poke', 0
    wait, flags = ['--coop-wait', 'both'], []
    mid, tries = 30, 3        # the room change runs by then
    go, end, go_key, new, walk, wide = 3060, 3560, 'UP', 4, (230, 180), 208
    guard = {0xA2: 60}
    dead = {0x3E5: 255}

    @staticmethod
    def lines(walking):
        return [x for x in route('mm6', 'proto-fixture.route') if at(x) < 2800] + [
            '2690 HOLD 0051 02', f'2690 HOLD 0684 {0 if walking else 3:02X}', '2810 UNHOLD 0051', '2810 UNHOLD 0684',
            '2810 HOLD 03A8-03B5 00']

    @staticmethod
    def stand(x, y=116):
        return {0x486: x & 255, 0x4CB: y}

    @classmethod
    def idle(cls, i):
        return cls.stand((80, 128, 152, 176)[i])

    @classmethod
    def at_exit(cls):
        return cls.stand(216, 24)

    @staticmethod
    def see(row):
        c = row['coop']
        return dict(x=[g * 256 + p[0] for g, p in zip(c['pages'], c['players'])], alive=c['alive'], hp=[p[2] for p in c['players']],
                    leader=c['anchor'], failures=0, waiting=c['waiting'], gone=c['withdrawn'], lives=c['lives'], ready=c['ready'])


class MM4:
    """The ladder up from screen 7 of stage 0, and the long room that stage starts with."""
    log, poke, first = '--mm4-controls-log', '--mm4-coop-poke', 0
    wait = ['--coop-wait', 'both']
    mid, tries = 30, 3
    go, end, go_key, new, walk, wide = 2500, 3000, 'UP', 8, (56, 180), 208
    walk_key = 'RIGHT'
    guard = {0x3C: 60, 0xB0: 0x9C}
    dead = {0x378: 250, 0x390: 0, 0x30: 1, 0x3F0: 0xFC}

    @staticmethod
    def flags(walking):
        return ['--protoman', 'on', *([] if walking else ['--mm4-qa-entry', '0,7,2,0,0,0'])]

    @staticmethod
    def lines(walking):
        file = 'coop-gallery.route' if walking else 'coop-boss.route'
        return [x for x in route('mm4', file) if at(x) < 2390 and '001F' not in x] + ['2390 HOLD 0305-0317 00']

    @staticmethod
    def stand(x, y=164):
        page = {0x348: x >> 8} if x > 255 else {}
        return {**page, 0x330: x & 255, 0x378: y, 0x390: 0, 0x30: 0, 0x318: 0, 0x360: 0, 0x3D8: 0, 0x3F0: 0, 0x3C: 60}

    @classmethod
    def idle(cls, i):
        return cls.stand(104 + 16 * i)

    @classmethod
    def at_exit(cls):
        return cls.stand(216, 40)

    @staticmethod
    def see(row):
        c = row['coop']
        return dict(x=[p[5] * 256 + p[0] for p in c['players']], alive=[not d and not c['withdrawn'] >> i & 1 for i, d in enumerate(c['dead'])],
                    hp=[p[2] for p in c['players']], leader=c['anchor'], failures=c['failed'], waiting=c['wait'][1], gone=c['withdrawn'], lives=c['lives'], ready=c['ready'])


class MM5:
    """The first drop of Napalm Man's stage, on screen 3, and the long room before it."""
    log, poke, first = '--mm5-log', '--coop-test-poke', 0
    wait, flags = ['--coop-wait-both', 'on'], []
    mid, tries = 30, 1        # a second try would catch the leader in the scroll
    go, end, go_key, new, walk, wide = 2400, 2900, 'DOWN', 4, (232, 164), 208
    walk_key = 'RIGHT'
    guard = {0x5B8: 60, 0xB0: 0x9C}
    dead = {0x378: 240, 0x390: 0, 0x30: 1, 0x3F0: 0xFC, 0xB0: 0x80}

    @staticmethod
    def lines(walking):
        room = {0x29: 0x20, 0x2A: 3, 0x2B: 3, 0x28: 1, 0xFC: 0, 0xF9: 3}
        return ['300 START', '302 -', '600 START', '602 -', '900 START', '902 -', '1500 RIGHT', '1550 -', '1570 A', '1590 -', '1620 B', '1622 -',
                '2350 HOLD 0308-0317 00', *([] if walking else [f'2390 POKE {a:04X} {v:02X}' for a, v in room.items()])]

    @staticmethod
    def stand(x, y=180):
        return {0x348: x >> 8, 0x330: x & 255, 0x378: y, 0x390: 0, 0x30: 0, 0x318: 0, 0x360: 0, 0x3D8: 0, 0x3F0: 0, 0x37: 0}

    @classmethod
    def idle(cls, i):
        return cls.stand(3 * 256 + 48 + 16 * i)

    @classmethod
    def at_exit(cls):
        return {**cls.stand(3 * 256 + 208, 232), 0x30: 1}

    @staticmethod
    def see(row):
        c = row['coop']
        return dict(x=[g * 256 + p[0] for g, p in zip(c['pages'], c['players'])], alive=[not d and not c['withdrawn'] >> i & 1 for i, d in enumerate(c['dead'])],
                    hp=[p[2] for p in c['players']], leader=c['anchor'], failures=c['failed'], waiting=c['waiting'], gone=c['withdrawn'], lives=c['lives'], ready=c['ready'])


PLAN = {'mm1': MM1, 'mm4': MM4, 'mm5': MM5, 'mm6': MM6}


def play(a, game, case):
    """Run one case. Returns what was wrong and what was seen."""
    g, (kind, _, arg) = PLAN[game], case.partition('-')
    n = 5 if kind == 'walk' else 4
    flags, lines, d = list(g.flags(kind == 'walk') if callable(g.flags) else g.flags), list(g.lines(kind == 'walk')), a.out / f'{game}-{case}'
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)

    def poke(frame, seat, values):
        flags.extend(x for k, v in values.items() for x in (g.poke, f'{frame}:{seat + g.first}:{k:X}:{v:X}'))

    def press(seat, first, last, key):
        lines.extend([f'{first} {seat + 1}:{key}', f'{last} {seat + 1}:-'])

    def leave(seat, frame):
        flags.extend(['--player-left', f'{frame}:{seat + 1}'])

    def step_in(seat, frame):       # into the exit, and through it
        for i in range(g.tries):
            poke(frame - 5 * (g.tries - 1 - i), seat, g.at_exit())
        press(seat, frame, frame + 30, g.go_key)

    T, leaver, lead, due = g.go, None, 0, None
    if kind == 'walk':
        lead, (x, y) = int(arg) - 1, g.walk
        for s in range(n):
            poke(T - 10, s, g.stand(x - (20 if s == lead else 4 * ((s - lead) % n)), y))
            for f in range(T, T + 400, 60):
                poke(f, s, g.guard)
        press(lead, T, T + 300, getattr(g, 'walk_key', 'LEFT'))
    elif kind == 'alone':
        for s in range(n):
            poke(T - 10, s, g.idle(s))
        for s in (0, 2, 3):
            poke(T, s, g.dead)
        leaver = 1
        leave(1, T + 100)
    else:
        order = [0, 1, 2, 3]
        if kind == 'wait':
            order = [int(c) - 1 for c in arg]
        elif kind in ('missing', 'waiter'):
            order = [1, 0, 3, 2]
        if kind in ('exit', 'leader'):
            lead = int(arg) - 1 if arg else 2
            order = [lead]
            if kind == 'leader':
                leaver = lead
                leave(lead, T + g.mid)
        else:
            flags += g.wait
        if kind == 'missing':
            leaver, due = order.pop(), T + 240
            leave(leaver, due)
        elif kind == 'waiter':
            leaver = 0
            leave(0, T + 100)
        for s in range(4):
            last = T + 60 * order.index(s) if s in order else T + 400
            for f in range(T - 10, max(T - 9, min(last, T + 300) - 11), 25):
                poke(f, s, g.idle(s) if f == T - 10 else g.guard)
            if s in order:
                step_in(s, last)
        due = due or T + 60 * (len(order) - 1)
    (d / 'input.txt').write_text('\n'.join(sorted(lines, key=at)) + '\n')
    r = subprocess.run([str(a.exe), str(ROMS / GAMES[game][1]), '--no-save', '--config', str(d / 'config.ini'),
                        '--frames', str(g.end + 400 * (kind == 'alone')), '--input', str(d / 'input.txt'), '--coop', 'on', '--players', 'mpmpm'[:n],
                        g.log, str(d / 'frames.jsonl'), '--present-out', str(d / 'end.png'), *flags],
                       cwd=a.exe.parent, env=env(), capture_output=True, text=True, timeout=150)
    (d / 'run.log').write_text(r.stdout + r.stderr)
    if r.returncode:
        return [f'exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}'], {}
    rows = {x['frame']: g.see(x) for x in map(json.loads, (d / 'frames.jsonl').read_text().splitlines()) if x.get('frame')}
    end, bad = rows[max(rows)], []
    stay = [s for s in range(n) if s != leaver]

    def need(ok, text):
        if not ok:
            bad.append(text)
    need(not end['failures'], 'the program counted failures')
    if leaver is not None:
        need(end['gone'] >> leaver & 1 and end['leader'] != leaver, 'the player who left is still there')
    if kind == 'walk':
        xs = [rows[f]['x'] for f in range(T, T + 300)]
        info = dict(still=[len({x[s] for x in xs}) for s in stay if s != lead], wide=max(max(x) - min(x) for x in xs))
        need(all(v == 1 for v in info['still']), 'the others were moved')
        need(info['wide'] == g.wide, 'not stopped at the right place')
    elif kind == 'alone':
        info = dict(lives=[rows[T]['lives'], end['lives']], alive=end['alive'], ready=end['ready'])
        need(info['lives'][1] == info['lives'][0] - 1 and end['ready'], 'the stage did not start again')
        need([bool(v) for v in end['alive'][:n]] == [s != leaver for s in range(n)], 'not everybody else is back')
    else:
        moved = next((f for f in sorted(rows) if f >= T and rows[f]['x'][stay[0]] >> 8 == g.new), None)
        info = dict(due=due, moved=moved, screens=[v >> 8 for v in end['x']], waiting=sorted({r['waiting'] for r in rows.values()}))
        need(moved and all(end['x'][s] >> 8 == g.new for s in stay), 'not everybody arrived')
        need(all(end['alive'][s] for s in stay), 'somebody is out')
        need(not end['waiting'], 'somebody still waits')
        if kind in ('wait', 'missing', 'waiter') and moved:
            need(moved >= due, 'did not wait')
    if not bad and not a.keep:
        shutil.rmtree(d)
    return bad, info


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--game', nargs='+', choices=PLAN, default=list(PLAN))
    p.add_argument('--case', nargs='+', choices=CASES, default=CASES)
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = [(g, c) for g in a.game for c in a.case]

    def one(job):
        try:
            return play(a, *job)
        except Exception as e:
            return [repr(e)[:300]], {}
    failed, text = 0, []
    with ThreadPoolExecutor(5) as pool:
        for (g, c), (bad, info) in zip(jobs, pool.map(one, jobs)):
            failed += bool(bad)
            text.append(f'{"FAIL" if bad else "ok  "} {g} {c} {"; ".join(bad)} {json.dumps(info)}')
            print(text[-1], flush=True)
    (a.out / 'results.txt').write_text('\n'.join(text) + '\n')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
