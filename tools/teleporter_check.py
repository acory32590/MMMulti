"""Check the teleporters to the boss rematches in co-op, in all six games.

usage:
  python tools/teleporter_check.py --exe build/mmmulti/MMMulti.exe --out DIR
                                   [--game mm4 ...] [--case alone ...] [--players N] [--keep]

The rule, in every game and with every setting: a teleporter works only when
every living player stands in it, so nobody starts a boss fight alone. Each case
runs once with each of players 1 and 2 first in the teleporter. With --players 3
to 8 the others go with the first one: 'alone' then means one player is missing.


alone     One player stands in it; the other elsewhere in the room. Nobody goes.
wait      The same with "Wait for both players" on.
both      Both stand in it: both go.
dead      The partner is dead, so one is enough. With "Respawn at checkpoints"
          the partner returns on arrival in Mega Man 5 and 6; in the other
          games the arrival is no checkpoint and they stay out.
dead-off  As dead, with that setting off: they stay out.
back      Both go and beat the boss. One player at the way back is not enough;
          both together return. In Mega Man 1 the way back leads to the next
          boss, which is what every case above tests. Mega Man 6 has no
          teleporter back: the item the boss leaves returns both.
lost      Mega Man 3: the partner dies in the rematch and must be back when the
          survivor returns to the teleporter room, its checkpoint.
lost-off  The same with "Respawn at checkpoints" off: they stay out.
final     Mega Man 6: the teleporter to the final stage, first alone, then both.

After every trip both must be on the same screen, close together, each with
their own health (20 and 9 units before the trip). In Mega Man 6 each must also
keep their own weapon energy.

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

OWN = (20, 9, 12, 15, 18, 11, 14, 17)       # health before the trip
CASES = ('alone', 'wait', 'both', 'dead', 'dead-off', 'back', 'lost', 'lost-off', 'final')
AMMO = (20, 7, 9, 11, 13, 15, 17, 19)      # Mega Man 6: the first weapon's energy

# Each hall says how to get there and how to read the game's log:
#   first   number of player 1 in the test pokes
#   set/go  frames: own health; the first player steps into the teleporter
#   there   frame by which the trip is over
#   near    frame at which the partner joins in `both`
#   fight   frames in which the boss may be shot
#   back    where the way back stands in the boss room
# `see` returns each player's screen, x, health and whether they are alive.


class Hall:
    first, flags, wait, respawns, fight = 0, [], ['--coop-wait-both', 'on'], False, None
    away = None

    @staticmethod
    def shoot(first, last):
        """Both shoot both ways: the boss may stand anywhere."""
        return [x for s in (0, 1) for i, f in enumerate(range(first, last, 16))
                for x in tap(s, ('RIGHT+B', 'LEFT+B')[(i // 3 + s) % 2], [f], 6)]


class MM1Hall(Hall):
    """Wily 4, screen 29: a beaten rematch boss leaves the teleporter to the next one, on screen 30."""
    log, poke, hall, room, first = '--coop-report', '--coop-test-poke', 0x1D, 0x1E, 1
    set, go, there = 2190, 2200, 2480
    flags = ['--charge', 'off', '--slide', 'off', '--widescreen', 'off']
    shield = {0x55: 0xFF}
    health = staticmethod(lambda n: {0x6A: n})
    tube, out = {0x480: 16, 0x600: 180}, {0x6A: 1, 0x480: 136}

    @staticmethod
    def lines():
        return ['0 -', '0 2:-', '180 START', '181 -', '340 HOLD 0031 09', '360 START', '361 -', '361 HOLD 00AB 0C',
                '1300 UNHOLD 00AB', '1300 UNHOLD 0031', '1600 HOLD_MAX 06C1 01', '2000 UNHOLD 06C1',
                *Hall.shoot(1610, 1980)]

    @staticmethod
    def see(row):
        return [(x >> 8, x & 255, h, not d) for x, h, d in zip(row['x'], row['hp'], row['dead'])]


class MM2Hall(Hall):
    """Wily 5, screen 24. The teleporter at the bottom left."""
    log, poke, hall, room, first = '--mm2bp-log', '--coop-test-poke', 24, 25, 1
    set, go, there = 2090, 2100, 2500
    flags = ['--protoman', 'on']
    health = staticmethod(lambda n: {0x6C0: n})
    tube, out = {0x460: 32, 0x4A0: 196}, {0x4A0: 0xF0, 0x640: 0xFC}

    @staticmethod
    def lines():
        return [x for x in route('mm2', 'coop_p2_capsule.route') if at(x) < 1990 and 'SAVESTATE' not in x]

    @staticmethod
    def see(row):
        c = row['coop']
        return [(p[0] >> 8, p[0] & 255, h, bool(a)) for p, h, a in zip(c['positions'], c['hp'], c['alive'])]


class MM3Hall(Hall):
    """Wily 4, screen 8. The teleporter at the bottom left leads to screen 14."""
    log, poke, hall, room, first = '--mm3-coop-log', '--coop-test-poke', 8, 14, 1
    set, go, there, fight, back = 7440, 7450, 7760, (7840, 8600), {0x360: 32, 0x3C0: 180, 0x3E0: 0}
    flags = [x for s, px in ((1, 100), *((s, 140) for s in range(2, 9))) for a, v in {0x360: px, 0x380: 8, 0x3C0: 180, 0x3E0: 0, 0x300: 0x80}.items()
             for x in ('--coop-test-poke', f'7347:{s}:{a:X}:{v:X}')]
    health = staticmethod(lambda n: {0xA2: 0x80 | n})
    tube, out = {0x360: 48, 0x3C0: 180}, {0xA2: 0x80}
    away = {0x360: 208}
    shield, boss = {0x39: 127}, ('04FE', '04FF')

    @staticmethod
    def lines():
        return ['0 -', '6000 START', '6010 -', '6200 UP', '6210 -', '6400 START', '6410 -', '6405 HOLD 0022 0F',
                *[f'7345 POKE {k}' for k in ('F9 08', 'FC 00', '2A 60', '2B 08', '2C 00', '2D 00')]]

    @staticmethod
    def see(row):
        return [(p['x'] >> 8, p['x'] & 255, p['hp'], p['hp'] > 0 and p['state'] != 14) for p in row['players']]


def later(row):
    """Mega Man 4, 5 and 6 share one shape of log."""
    c = row['coop']
    pages = c.get('pages') or [p[5] for p in c['players']]
    return [(g, p[0], p[2], 0 < p[2] <= 28 and not d) for g, p, d in zip(pages, c['players'], c.get('dead', [0, 0]))]


class MM4Hall(Hall):
    """Stage 14's hall, screen 9. The pad at the top right leads to screen 10."""
    log, poke, hall, room, wait = '--mm4-controls-log', '--mm4-coop-poke', 9, 10, ['--coop-wait', 'both']
    set, go, there, fight, back = 2500, 2600, 2990, (3040, 3600), {0x330: 32, 0x378: 180}
    flags = ['--protoman', 'on', '--mm4-qa-entry', '14,9,9,0,0,1']
    health = staticmethod(lambda n: {0xB0: 0x80 | n})
    tube = {0x330: 224, 0x378: 64, 0x390: 0, 0x30: 0}
    out = {0x378: 250, 0x390: 0, 0x30: 1, 0x3F0: 0xFC}
    away = {0x330: 200}
    shield, boss = {0x3C: 60}, ('0467',)
    see = staticmethod(later)

    @staticmethod
    def lines():
        return [x for x in route('mm4', 'coop-boss.route') if at(x) < 2390 and '001F' not in x]


class MM5Hall(Hall):
    """Stage 14's hall, screen 3, reached through its checkpoint. The pod at the bottom left leads to screen 10."""
    log, poke, hall, room, respawns = '--mm5-log', '--coop-test-poke', 3, 10, True
    set, go, there, fight, back = 2900, 2950, 3340, (3350, 4000), {0x330: 53, 0x378: 180}
    flags = [x for s in range(8) for a, v in {0x378: 240, 0x390: 0, 0x30: 1, 0x3F0: 0xFC, 0xB0: 0x80}.items()
             for x in ('--coop-test-poke', f'2400:{s}:{a:X}:{v:X}')]
    health = staticmethod(lambda n: {0xB0: 0x80 | n})
    tube = {0x330: 32, 0x378: 168, 0x390: 0, 0x30: 0}
    out = {0x378: 240, 0x390: 0, 0x30: 1, 0x3F0: 0xFC}
    away = {0x330: 200}
    shield, boss = {0x5B8: 0x7F}, ('0458',)
    back_many = ({0x330: 149, 0x378: 180}, {0x330: 174, 0x378: 180})    # the way back is where the boss died
    see = staticmethod(later)

    @staticmethod
    def lines():
        return [*tap(0, 'START', [300, 600, 900], 2), *tap(0, 'RIGHT', [1500], 50), *tap(0, 'A', [1570], 20),
                *tap(0, 'B', [1620], 2), '1571 HOLD 0026 0E', '2130 UNHOLD 0026', '2380 HOLD 006C 0E',
                '2390 HOLD 0069 03', '3600 UNHOLD 0069']


class MM6Hall(Hall):
    """Stage 14's hall, screen 8. The tube at the top right leads to screen 9."""
    log, poke, hall, room, respawns = '--mm6-controls-log', '--mm6-coop-poke', 8, 9, True
    wait = ['--coop-wait', 'both']
    set, go, there, fight = 2990, 3050, 3240, (3500, 4300)
    health = staticmethod(lambda n: {0x3E5: n})
    tube = {0x486: 225, 0x4CB: 64}
    out = {0x3E5: 255}
    shield, boss = {0xA2: 60}, ('03ED',)
    see = staticmethod(later)

    @staticmethod
    def lines():
        return [x for x in route('mm6', 'proto-fixture.route') if at(x) < 2800] + [
            '2690 HOLD 0051 0E', '2690 HOLD 0684 08', '2810 UNHOLD 0051', '2810 UNHOLD 0684']


HALLS = {'mm1': MM1Hall, 'mm2': MM2Hall, 'mm3': MM3Hall, 'mm4': MM4Hall, 'mm5': MM5Hall, 'mm6': MM6Hall}


def cases(game):
    """The cases a game has."""
    skip = {'final'} if game != 'mm6' else set()
    if game != 'mm3':
        skip |= {'lost', 'lost-off'}
    if not HALLS[game].fight:
        skip.add('back')
    return [c for c in CASES if c not in skip]


def energy(path, seat):
    """A player's own energy for the first weapon in Mega Man 6's save state."""
    data = path.read_bytes()
    start = data.index(b'M6C8') + 36 + 320 * seat
    return data[start + MM6.INDEX[0x689]]


def play(a, game, case, seat):
    """Run one case. Returns what was wrong and what was seen."""
    g, other = HALLS[game], seat ^ 1
    everyone, extra = range(a.players), range(2, a.players)     # extra: players 3 to 8 go with the first one
    flags, lines = list(g.flags), g.lines()
    d = a.out / f'{game}-{case}-{seat + 1}'
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)

    def poke(frame, who, values):
        flags.extend(x for k, v in values.items() for x in (g.poke, f'{frame}:{who + g.first}:{k:X}:{v:X}'))
    for s in (seat,) if game == 'mm1' and case.startswith('dead') else everyone:
        poke(g.set, s, g.health(OWN[s]) | ({0x689: 0x80 | AMMO[s]} if game == 'mm6' else {}))
    end, joins = g.there, None
    back = g.back_many[seat] if a.players > 2 and hasattr(g, 'back_many') else getattr(g, 'back', None)
    if case == 'final':     # all eight bosses beaten: the middle tube, x 128
        lines.append(f'{g.go} HOLD 0348-034C FF')
        poke(g.go - 10, seat, {0x486: 190, 0x4CB: 148})
        poke(g.go - 10, other, {0x486: 60, 0x4CB: 148})
        joins, end = g.go + 150, g.there + 150
        poke(g.go, seat, {0x486: 128, 0x4CB: 60})
        poke(joins, other, {0x486: 128, 0x4CB: 60})
        for s in extra:
            poke(g.go - 10, s, {0x486: 60, 0x4CB: 148})
            poke(g.go, s, {0x486: 128, 0x4CB: 60})
    else:
        poke(g.go, seat, g.tube)
        for s in extra if not case.startswith('dead') else ():
            poke(g.go, s, g.tube)
    if case in ('both', 'back', 'lost', 'lost-off'):
        poke(g.go, other, g.tube)
    if case == 'wait':
        flags += g.wait
    if case.startswith('dead') and game != 'mm1':
        for s in (other, *extra):
            poke(g.set + 5, s, g.out)
    if game == 'mm1':       # the boss defeats the partner: this room has no pit
        for f in range(1360, 2150, 105):
            poke(f, seat, g.shield)
            for s in (other, *extra) if not case.startswith('dead') else ():
                poke(f, s, g.shield)
        if case.startswith('dead'):
            for s in (other, *extra):
                poke(1360, s, g.out)
    if case.endswith('-off'):
        flags += ['--coop-checkpoint-respawn', 'off']
    if case in ('back', 'lost', 'lost-off'):
        first, last = g.fight
        lines += [f'{first} HOLD_MAX {b} 01' for b in g.boss] + [f'{last} UNHOLD {b}' for b in g.boss]
        lines += g.shoot(first, last)
        end = last + 500
        guarded = everyone
        if case != 'back':
            for s in (other, *extra):
                poke(first - 5, s, g.out)
            guarded = (seat,)
            poke(first - 5, seat, g.away)
        elif g.away:        # Mega Man 6 has no teleporter back
            joins = last + 200
            for f in (first - 20, first - 10):
                for s in (other, *extra):
                    poke(f, s, g.away)
            poke(last + 20, other, g.away)
            poke(joins, other, back)
            for s in extra:
                poke(last + 20, s, back)
        if g.away:
            poke(last + 20, seat, back)
        elif a.players > 2:     # somebody walks to the item the boss left
            lines += [f'{last + 10} {seat + 1}:RIGHT', f'{last + 130} {seat + 1}:-']
        for f in range(g.there - 60, last, 50):
            for s in guarded:
                poke(f, s, g.shield)
    (d / 'input.txt').write_text('\n'.join(sorted(lines, key=at)) + '\n')
    r = subprocess.run([str(a.exe), str(ROMS / GAMES[game][1]), '--no-save', '--config', str(d / 'config.ini'),
                        '--frames', str(end + 1), '--input', str(d / 'input.txt'), '--coop', 'on',
                        '--players', ('mp' * 4)[:a.players], '--no-flicker', 'on', g.log, str(d / 'frames.jsonl'), *flags,
                        '--save-state', f'{end}:{d}/end.cycstate', '--present-out', str(d / 'end.png')],
                       cwd=a.exe.parent, env=env(), capture_output=True, text=True, timeout=150)
    (d / 'run.log').write_text(r.stdout + r.stderr)
    if r.returncode:
        return [f'exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}'], {}
    rows = {x['frame']: g.see(x) for x in map(json.loads, (d / 'frames.jsonl').read_text().splitlines())}
    last, bad = rows[max(rows)], []
    pages, xs, health, alive = ([p[i] for p in last] for i in range(4))
    info = {'pages': pages, 'x': xs, 'health': health, 'alive': [int(x) for x in alive]}

    def need(ok, text):
        if not ok:
            bad.append(text)

    def screens(frame):
        return [p[0] for p in rows[frame]]
    if not case.startswith('dead'):
        need(screens(g.go - 1) == [g.hall] * a.players, 'did not start in the hall')
    if joins:
        need(screens(joins) == ([g.hall] * a.players if case == 'final' else [g.room] * a.players), 'one player alone was enough')
    if case == 'final':
        need(any(screens(f) == [0] * a.players for f in rows if f > joins), 'the final stage did not start')
    elif case in ('alone', 'wait'):
        need(pages == [g.hall] * a.players and all(alive), 'one player alone was enough')
        need(health == list(OWN[:a.players]), 'health changed')
    elif case == 'dead-off' or case == 'dead' and not g.respawns or case == 'lost-off':
        need(alive[seat] and not any(alive[s] for s in (other, *extra)), 'the dead partner must stay out')
        need(pages[seat] == (g.hall if case == 'lost-off' else g.room), 'did not arrive')
        need(case == 'lost-off' or health[seat] == OWN[seat], 'the survivor lost their own health')
    else:
        goal = g.hall if case in ('back', 'lost') else g.room
        need(all(alive), 'both must be alive')
        need(pages == [goal] * a.players and max(xs) - min(xs) <= max(32, 24 * a.players), f'both must be together on screen {goal}')
        need(health[seat] >= OWN[seat] and (case != 'both' or health == list(OWN[:a.players])), 'lost their own health')
        need(case != 'back' or health[other] >= OWN[other], 'the partner lost their own health')
    if case in ('back', 'lost', 'lost-off'):
        need(any(screens(f) == [g.room] * a.players for f in rows), 'never reached the rematch')
    if game == 'mm6' and case != 'final':
        info['energy'] = [energy(d / 'end.cycstate', s) & 31 for s in everyone]
        need(case == 'back' or info['energy'] == list(AMMO[:a.players]), 'weapon energy was not kept')
    if not bad and not a.keep:
        shutil.rmtree(d)
    return bad, info


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--game', nargs='+', choices=list(HALLS), default=list(HALLS))
    p.add_argument('--case', nargs='+', choices=CASES, default=CASES)
    p.add_argument('--players', type=int, default=2, choices=range(2, 9))
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = [(g, c, s) for g in a.game for c in cases(g) if c in a.case for s in (0, 1)]
    report = []
    with ThreadPoolExecutor(8) as pool:
        for job, done in [(j, pool.submit(play, a, *j)) for j in jobs]:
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
