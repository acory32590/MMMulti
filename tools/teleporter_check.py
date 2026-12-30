"""Check the teleporters to the boss rematches in co-op (Mega Man 4, 5 and 6).

usage:
  python tools/teleporter_check.py --exe build/mmmulti/MMMulti.exe --out DIR
                                   [--game mm4 ...] [--case alone ...] [--keep]

Each case runs once with each player in the teleporter:

alone     One player takes it; the other stands elsewhere in the room.
both      Both stand in it.
wait      As alone, with "Wait for both players": nobody goes (not Mega Man 4,
          whose teleporters don't follow that setting).
dead      The partner is dead. With "Respawn at checkpoints" they come back on
          arrival (not in Mega Man 4, where they stay out).
dead-off  As dead, with that setting off: they stay out.
win       As alone, then the player beats the boss and both return to the room.

After every trip both must be on the same screen, close together, each with
their own health (20 and 9 units before the trip). In Mega Man 6 each must also
keep their own weapon energy, and the final teleporter must work for one player.

The test places the players, gives the boss one unit of health left, and
protects both from hits. A case that passes deletes its files; a failed one
keeps them (--keep keeps all). Results go to DIR/results.txt. DIR holds
ROM-derived output: keep it out of git. Reads ROMs from `base roms/`.
"""
import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from boss_clear_check import MM6, PAD, at, route, tap
from port_checks import GAMES, ROMS, env

OWN = (20, 9)       # health before the trip
CASES = ('alone', 'both', 'wait', 'dead', 'dead-off', 'win')


class MM4Hall:
    """Stage 14's hall, screen 9. The pad at the top right leads to screen 10."""
    log, poke, hall, room = '--mm4-controls-log', '--mm4-coop-poke', 9, 10
    set, go, there, fight, end = 2500, 2600, 2990, (3010, 3500), 3900
    flags = ['--protoman', 'on', '--mm4-qa-entry', '14,9,9,0,0,1']
    health = staticmethod(lambda n: {0xB0: 0x80 | n})
    tube = {0x330: 224, 0x378: 64, 0x390: 0, 0x30: 0}
    out = {0x378: 250, 0x390: 0, 0x30: 1, 0x3F0: 0xFC}
    shield, boss = {0x3C: 60}, '0467'
    page = staticmethod(lambda c: [p[5] for p in c['players']])

    @staticmethod
    def lines():
        return [x for x in route('mm4', 'coop-boss.route') if at(x) < 2390 and '001F' not in x]


class MM5Hall:
    """Stage 14's hall, screen 3, reached through its checkpoint. The pod at the bottom left leads to screen 10."""
    log, poke, hall, room = '--mm5-log', '--coop-test-poke', 3, 10
    set, go, there, fight, end = 2900, 2950, 3340, (3350, 4000), 4200
    flags = [x for s in (0, 1) for a, v in {0x378: 240, 0x390: 0, 0x30: 1, 0x3F0: 0xFC, 0xB0: 0x80}.items()
             for x in ('--coop-test-poke', f'2400:{s}:{a:X}:{v:X}')]
    health = staticmethod(lambda n: {0xB0: 0x80 | n})
    tube = {0x330: 32, 0x378: 168, 0x390: 0, 0x30: 0}
    out = {0x378: 240, 0x390: 0, 0x30: 1, 0x3F0: 0xFC}
    shield, boss = {0x5B8: 0x7F}, '0458'
    page = staticmethod(lambda c: c['pages'])

    @staticmethod
    def lines():
        return [*tap(0, 'START', [300, 600, 900], 2), *tap(0, 'RIGHT', [1500], 50), *tap(0, 'A', [1570], 20),
                *tap(0, 'B', [1620], 2), '1571 HOLD 0026 0E', '2130 UNHOLD 0026', '2380 HOLD 006C 0E',
                '2390 HOLD 0069 03', '3600 UNHOLD 0069']


class MM6Hall:
    """Stage 14's hall, screen 8. The tube at the top right leads to screen 9."""
    log, poke, hall, room = '--mm6-controls-log', '--mm6-coop-poke', 8, 9
    set, go, there, fight, end = 2990, 3050, 3240, (3500, 4500), 4900
    flags = []
    health = staticmethod(lambda n: {0x3E5: n})
    tube = {0x486: 225, 0x4CB: 64}
    out = {0x3E5: 255}
    shield, boss = {0xA2: 60}, '03ED'
    page = staticmethod(lambda c: c['pages'])

    @staticmethod
    def lines():
        return [x for x in route('mm6', 'proto-fixture.route') if at(x) < 2800] + [
            '2690 HOLD 0051 0E', '2690 HOLD 0684 08', '2810 UNHOLD 0051', '2810 UNHOLD 0684']


HALLS = {'mm4': MM4Hall, 'mm5': MM5Hall, 'mm6': MM6Hall}
AMMO = (20, 7)      # Mega Man 6: the first weapon's energy


def energy(path, seat):
    """A player's own energy for the first weapon in Mega Man 6's save state."""
    data = path.read_bytes()
    start = data.index(b'M6CD') + 17 + 320 * seat
    return data[start + MM6.INDEX[0x689]]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--game', nargs='+', choices=list(HALLS), default=list(HALLS))
    p.add_argument('--case', nargs='+', choices=[*CASES, 'final'], default=[*CASES, 'final'])
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()

    def run(game, case, seat):
        g, other, flags, lines = HALLS[game], seat ^ 1, list(HALLS[game].flags), HALLS[game].lines()
        d = a.out / f'{game}-{case}-{seat + 1}'
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)

        def poke(frame, who, values):
            flags.extend(x for k, v in values.items() for x in (g.poke, f'{frame}:{who}:{k:X}:{v:X}'))
        for s in (0, 1):
            poke(g.set, s, g.health(OWN[s]))
            if game == 'mm6':
                poke(g.set, s, {0x689: 0x80 | AMMO[s]})
        poke(g.go, seat, g.tube)
        end = g.there
        if case == 'both':
            poke(g.go, other, g.tube)
        if case == 'wait':
            flags += ['--coop-wait-both', 'on'] if game == 'mm5' else ['--coop-wait', 'both']
        if case.startswith('dead'):
            poke(g.set + 5, other, g.out)
            flags += ['--coop-checkpoint-respawn', 'off' if case == 'dead-off' else 'on']
        if case == 'final':     # all eight bosses beaten: the middle tube, x 128
            lines.append(f'{g.go} HOLD 0348-034C FF')
            poke(g.go - 10, seat, {0x486: 190, 0x4CB: 148})
            poke(g.go - 10, other, {0x486: 60, 0x4CB: 148})
            poke(g.go, seat, {0x486: 128, 0x4CB: 60})
        if case == 'win':
            first, last = g.fight
            end = g.end
            lines += [f'{first} HOLD_MAX {g.boss} 01', f'{last} UNHOLD {g.boss}']
            for i, f in enumerate(range(first, last, 16)):
                lines += tap(seat, ('RIGHT+B', 'LEFT+B')[i // 3 % 2], [f], 6)
            for f in range(g.there - 60, last, 50):
                for s in (0, 1):
                    poke(f, s, g.shield)
        (d / 'input.txt').write_text('\n'.join(sorted(lines, key=at)) + '\n')
        r = subprocess.run([str(a.exe), str(ROMS / GAMES[game][1]), '--no-save', '--config', str(d / 'config.ini'),
                            '--frames', str(end + 1), '--input', str(d / 'input.txt'), '--coop', 'on',
                            '--no-flicker', 'on', g.log, str(d / 'frames.jsonl'), *flags,
                            '--save-state', f'{end}:{d}/end.cycstate'],
                           cwd=a.exe.parent, env=env(), capture_output=True, text=True, timeout=150)
        (d / 'run.log').write_text(r.stdout + r.stderr)
        if r.returncode:
            return [f'exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}'], {}
        rows = {x['frame']: x['coop'] for x in map(json.loads, (d / 'frames.jsonl').read_text().splitlines())}
        last = rows[max(rows)]
        pages, health = g.page(last), [x[2] for x in last['players']]
        dead = last.get('dead', [0, 0])
        alive = [0 < h <= 28 and not k for h, k in zip(health, dead)]
        info = {'pages': pages, 'health': health, 'x': [x[0] for x in last['players']]}
        bad = []

        def need(ok, text):
            if not ok:
                bad.append(text)
        need(g.page(rows[g.go - 1]) == [g.hall] * 2 or case.startswith('dead'), 'did not start in the hall')
        if case == 'final':
            need(any(g.page(rows[f]) == [0, 0] for f in rows if f > g.go), 'the final stage did not start')
            return finish(d, bad, info)
        together = alive[0] and alive[1]
        if case == 'dead-off' or case == 'dead' and game == 'mm4':
            need(alive[seat] and not alive[other], 'the dead partner must stay out')
            need(pages[seat] == g.room, 'did not arrive')
        else:
            need(together, 'both must be alive')
            goal = g.hall if case in ('wait', 'win') else g.room
            need(pages == [goal] * 2, f'both must be on screen {goal}')
            need(case == 'wait' or abs(info['x'][0] - info['x'][1]) <= 32, 'not together')
        if case == 'win':
            need(any(g.page(rows[f]) == [g.room] * 2 for f in rows), 'never reached the rematch')
            need(all(h >= o for h, o in zip(health, OWN)), 'lost health')
        else:
            need(health[seat] == OWN[seat], 'the leader lost their own health')
            need(case.startswith('dead') or health[other] == OWN[other], 'the partner lost their own health')
        if game == 'mm6':
            info['energy'] = [energy(d / 'end.cycstate', s) & 31 for s in (0, 1)]
            need(case == 'win' or info['energy'] == list(AMMO), 'weapon energy was not kept')
        return finish(d, bad, info)

    def finish(d, bad, info):
        if not bad and not a.keep:
            shutil.rmtree(d)
        return bad, info

    jobs = [(g, c, s) for g in a.game for c in a.case for s in (0, 1)
            if not (c == 'final' and g != 'mm6' or c == 'wait' and g == 'mm4')]
    report = []
    with ThreadPoolExecutor(6) as pool:
        for job, done in [(j, pool.submit(run, *j)) for j in jobs]:
            try:
                bad, info = done.result()
            except Exception as e:      # one failure must not hide the others
                bad, info = [f'{type(e).__name__}: {e}'], {}
            report.append(f'{"FAIL" if bad else "ok  "} {job[0]} {job[1]} player {job[2] + 1} {"; ".join(bad)} {json.dumps(info)}')
            print(report[-1], flush=True)
    (a.out / 'results.txt').write_text('\n'.join(report) + '\n')
    return any(x.startswith('FAIL') for x in report)


if __name__ == '__main__':
    sys.exit(main())
