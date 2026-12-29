"""Check that both players start the next stage after a boss is beaten in co-op.

usage:
  python tools/boss_clear_check.py --exe build/mmmulti/MMMulti.exe --out DIR
                                   [--game mm4 ...] [--case p1-out ...] [--keep]

For every game, in a robot master stage and a fortress stage: the two players
reach a boss, one of them (or, in the robot master stage, neither) is defeated,
the other beats it, and the next stage starts. There, both players must be alive with full health, and each in turn
must walk, jump and shoot. "Respawn at checkpoints" is off, so the defeated
player is still out when the boss falls.

Set up by the test: where the players stand, the boss's health (one hit left),
and protection for whoever must survive. A defeated player falls off the
screen or is hit at one unit of health; the last hit on the boss, the clear,
the menus and the next stage are the game's own (except Mega Man 2's fortress
boss, see fort2).

A case that passes deletes its files; a failed one keeps them (--keep keeps
all). Results go to DIR/results.txt. DIR holds ROM-derived output: keep it out
of git. Reads ROMs from `base roms/`.
"""
import argparse
import importlib.util
import json
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'ports/MegaMan2NESRecomp/tools')]
import qa_route  # noqa: E402
from port_checks import GAMES, ROMS, env  # noqa: E402

# Who is out, and whether it is a fortress stage.
CASES = {'p1-out': (0, 0), 'p2-out': (1, 0), 'both-alive': (None, 0), 'fortress-p1-out': (0, 1), 'fortress-p2-out': (1, 1)}
PAD = ('', '2:')


def route(game, name):
    return qa_route.expand(ROOT / 'ports' / GAMES[game][0] / 'tests/routes' / name)[1]


def at(line):
    return int(line.split()[0])


def tap(seat, keys, frames, hold=3):
    return [x for f in frames for x in (f'{f} {PAD[seat]}{keys}', f'{f + hold} {PAD[seat]}-')]


# Each game returns its input lines, its flags and `go`: a frame at which the
# next stage has started. `out` is the defeated player (0, 1 or None).

def mm1(out):
    """Cut Man's last door to his room, then the stage select's next choice."""
    alive = 1 if out is None else out ^ 1
    lines = ['0 -', '0 2:-', '180 START', '181 -', '360 START', '361 -', '1490 POKE 001A 00', '1490 POKE 001B 16',
             '1490 POKE 0027 14', '1490 POKE 0028 16', '1490 POKE 0029 0C', '1491 RIGHT', '1520 -',
             *[f'1490 POKE {0x600 + s:04X} F8' for s in range(16, 32)], '2200 POKE 06C1 01',
             *tap(alive, 'B', range(2208, 2500, 8)), *[f'{f} POKE 0055 FF' for f in range(2210, 2700, 20)],
             *tap(0, 'RIGHT', [4840], 1), *tap(0, 'START', [4900], 1),
             '5690 HOLD 0610-061F F8']      # no enemies during the last part
    pokes = []

    def poke(frame, seat, values):
        for a, v in values.items():
            pokes.extend(('--coop-test-poke', f'{frame}:{seat + 1}:{a:X}:{v:X}'))
    for seat in (0, 1):
        poke(1490, seat, {0x460: 22, 0x480: 248, 0x600: 148, 0x55: 255})
    if out is not None:
        poke(2150, out, {0x600: 0xEC, 0x680: 0xFE})
    else:
        # Player 1 shoots back at the corner player 2 shoots from: the boss may stand on either.
        poke(2200, 0, {0x480: 66, 0x600: 148, 0x420: 0, 0x55: 0xFF})
        lines += tap(0, 'B', range(2208, 2500, 8))
    poke(2200, alive, {0x480: 28, 0x600: 148, 0x420: 64, 0x680: 0, 0x55: 255})
    # The reward falls below the room's raised blocks; skip that short walk.
    poke(2600, alive, {0x480: 128, 0x600: 180, 0x55: 255})
    return lines, ['--charge', 'off', '--slide', 'off', '--widescreen', 'off', *pokes], 5700


def mm2(out):
    """Air Man's door to his room, then the stage select's next choice."""
    alive = 1 if out is None else out ^ 1
    lines = [x for x in route('mm2', 'coop_p1_door.route') if at(x) < 1580]
    lines += [f'1580 {PAD[alive]}RIGHT', f'2100 {PAD[alive]}-', '1900 HOLD_MAX 06C1 01 IF 00B1 >= 02',
              '1580 HOLD_MIN 004B 10', '3000 UNHOLD 004B']
    lines += [x for f in range(2200, 2900, 32) for x in (*tap(alive, 'RIGHT+B', [f]), *tap(alive, 'LEFT+B', [f + 16]))]
    pokes = [] if out is None else ['--coop-test-poke', f'1560:{out + 1}:4A0:F0', '--coop-test-poke', f'1560:{out + 1}:640:FC']
    # After the new weapon: PASSWORD / STAGE SELECT, then the stage select.
    lines += [*tap(0, 'SELECT', [5500]), *tap(0, 'START', [5560, 6000]), *tap(0, 'LEFT', [5900])]
    return lines, ['--protoman', 'on', *pokes], 7000


def mm3(out):
    """Snake Man's last door to his room, then the stage select's next choice."""
    alive = 1 if out is None else out ^ 1
    key = PAD[alive]
    lines = ['0 -', '6000 START', '6010 -', '6200 UP', '6210 -', '6400 START', '6410 -',
             '7345 POKE F9 17', '7345 POKE FC 00', '7345 POKE 2A A0', '7345 POKE 2B 0B', '7345 POKE 2C 04', '7345 POKE 2D 04',
             f'7460 {key}RIGHT', f'8000 {key}-', '8000 HOLD_MAX 04FF 81', '9700 UNHOLD 04FF',
             *tap(alive, 'B', range(8300, 9600, 16)), *tap(0, 'START', [10100, 10900]), *tap(0, 'RIGHT', [10700])]
    pokes = []

    def poke(frame, seat, values):
        for a, v in values.items():
            pokes.extend(('--coop-test-poke', f'{frame}:{seat + 1}:{a:X}:{v:X}'))
    for seat in (0, 1):
        x, y = (5896, 60) if seat == out else (6088, 100)      # over a pit, or by the door
        poke(7347, seat, {0x360: x & 255, 0x380: x >> 8, 0x3C0: y, 0x3E0: 0, 0x300: 0x80})
        if seat != out:
            for f in range(7400, 10000, 110):
                poke(f, seat, {0x39: 127})
    return lines, pokes, 11600


def mm4(out):
    """Bright Man's checkpoint to his room, then the stage select's next choice."""
    alive = 1 if out is None else out ^ 1
    lines = []
    for x in route('mm4', 'coop-boss.route'):
        frame, rest = x.split(' ', 1)
        if '003C' in rest or frame == '2960' and '0467' not in rest and '00BF' not in rest:
            continue
        if 2960 < int(frame) < 6000 and rest in ('2:B', '2:-'):
            rest = PAD[alive] + rest[2:]
        lines.append(f'{int(frame) + (450 if 2960 <= int(frame) < 6000 else 0)} {rest}')
    pokes = []

    def poke(frame, seat, values):
        for a, v in values.items():
            pokes.extend(('--mm4-coop-poke', f'{frame}:{seat}:{a:X}:{v:X}'))
    if out is not None:
        poke(2980, out, {0x378: 250, 0x30: 1, 0x3F0: 0xFC})
    for seat in (0, 1):
        for f in range(2400, 2950 if seat == out else 3950, 50):
            poke(f, seat, {0x3C: 0x3C})
    lines += [*tap(0, 'UP', [6420]), *tap(0, 'START', [6480])]
    return lines, pokes, 7700


def mm5(out):
    """The second checkpoint to the boss's room, then the stage select's next choice."""
    alive = 1 if out is None else out ^ 1
    lines = []
    for x in route('mm5', 'coop-boss.input'):
        frame, rest = x.split(' ', 1)
        if int(frame) >= 4360 and rest in ('2:B', '2:-'):
            rest = PAD[alive] + rest[2:]
        lines.append(f'{frame} {rest}')
    pokes = []

    def poke(frame, seat, address, value):
        pokes.extend(('--coop-test-poke', f'{frame}:{seat}:{address:X}:{value:X}'))
    for seat in (0, 1):
        if seat == out:
            poke(4505, seat, 0xB0, 0x80)
        else:
            for f in range(4510, 5400, 60):
                poke(f, seat, 0x5B8, 0x7F)
    return lines, pokes, 9850


def mm6(out):
    """Stage 5's corridor to its boss room, then the stage select's next choice."""
    alive = 1 if out is None else out ^ 1
    key = PAD[alive]
    lines = [x for x in route('mm6', 'proto-fixture.route') if at(x) < 2800]
    lines += ['2690 HOLD 0051 05', '2690 HOLD 0684 15', '2810 UNHOLD 0051', '2810 UNHOLD 0684', '2810 HOLD 03A8-03B5 00',
              f'3010 {key}RIGHT', f'3055 {key}-', f'3220 {key}RIGHT', f'3450 {key}-', '3440 UNHOLD 03A8-03B5',
              '4300 HOLD_MAX 03ED 01', *tap(alive, 'RIGHT+B', range(4300, 5800, 16), 4), '6500 UNHOLD 03ED',
              *tap(0, 'START', range(6600, 8200, 130)), *tap(0, 'A', range(6660, 8200, 130)),
              *tap(0, 'UP', [8400], 4), *tap(0, 'A', [8450], 4), *tap(0, 'START', range(8600, 9000, 130))]
    pokes = []

    def poke(frame, seat, values):
        for a, v in values.items():
            pokes.extend(('--mm6-coop-poke', f'{frame}:{seat}:{a:X}:{v:X}'))
    for seat in (0, 1):
        if seat == out:
            poke(2900, seat, {0x4CB: 0xF4})
        else:
            poke(2890, seat, {0x486: 0xE4 if seat == alive else 0xC8, 0x4CB: 0x94})
            for f in range(3500, 5900, 50):
                poke(f, seat, {0x3E5: 27})
    return lines, pokes, 9150


# Fortress stages move on by themselves, without a stage select in most games.

def poker(option, base):
    return lambda frame, seat, values: [x for a, v in values.items() for x in (option, f'{frame}:{seat + base}:{a:X}:{v:X}')]


def fight(seat, first, last):
    """Jump and shoot to the right, then to the left, over and over."""
    lines, k = [], PAD[seat]
    for i, f in enumerate(range(first, last, 40)):
        d = ('RIGHT', 'LEFT')[i % 2]
        for after, keys in ((0, 'B'), (3, ''), (8, 'B+A'), (11, 'A'), (16, 'A+B'), (19, 'A'), (24, 'A+B'), (27, ''), (34, 'B')):
            lines.append(f'{f + after} {k}{d}{"+" + keys if keys else ""}')
        lines.append(f'{f + 37} {k}-')
    return lines


def fort1(out):
    """Wily stage 3: its checkpoint is outside the boss room."""
    alive, poke = out ^ 1, poker('--coop-test-poke', 1)
    lines = ['0 -', '0 2:-', '180 START', '181 -', '340 HOLD 0031 08', '360 START', '361 -', '361 HOLD 00AB 0C',
             '1300 UNHOLD 00AB', '1300 UNHOLD 0031', f'1700 {PAD[alive]}RIGHT',
             f'1960 {PAD[alive]}-', '2050 HOLD_MAX 06D0 01', *fight(alive, 2050, 3900), '3950 UNHOLD 06D0',
             *[f'{f} POKE 0055 FF' for f in range(1640, 3900, 90)], '4290 HOLD 0610-061F F8']
    return lines, ['--charge', 'off', '--slide', 'off', '--widescreen', 'off', *poke(1620, out, {0x600: 0xEC, 0x680: 0xFE})], 4330


def fort2(out):
    """Wily stage 3: the port's own route from the last checkpoint. The buster can't reach Guts Tank's
    head from there, so the route writes the state the game writes on the last hit."""
    alive, key, early = out ^ 1, PAD[out ^ 1], 1150
    whole = route('mm2', 'wily_3.route')
    lines = [x for x in whole if at(x) < 1560 and '06C0' not in x and '004B' not in x]
    lines += ['1300 HOLD 00B0 04', '1700 UNHOLD 00B0', '1700 UNHOLD 002A', '2000 HOLD_MIN 004B 10', '3900 UNHOLD 004B']
    for x in whole:
        frame, rest = x.split(' ', 1)
        if 3050 <= at(x) < 4890 and 'HOLD' not in rest:
            lines.append(f'{at(x) - early} {key}{rest}')
        elif at(x) == 4890 and 'POKE' in rest:
            lines.append(f'{at(x) - early} {rest}')
    lines.append(f'3760 {key}-')
    # The other player is put on the spikes beside the ledge both start on.
    return lines, poker('--coop-test-poke', 1)(1834, out, {0x460: 0x60}), 5450


def fort3(out):
    """Needle Man's Doc Robot stage: the corridor before the second Doc Robot."""
    alive, key, poke = out ^ 1, PAD[out ^ 1], poker('--coop-test-poke', 1)
    lines = ['0 -', '6000 START', '6010 -', '6200 UP', '6210 -', '6400 START', '6410 -', '6405 HOLD 0022 08', '7000 UNHOLD 0022',
             '7345 POKE F9 1C', '7345 POKE FC 00', '7345 POKE 2A 20', '7345 POKE 2B 0D', '7345 POKE 2C 01', '7345 POKE 2D 01',
             f'7460 {key}RIGHT', f'7722 {key}RIGHT+A', f'7740 {key}RIGHT', f'7760 {key}RIGHT+A', f'7790 {key}RIGHT',
             f'8000 {key}-', '8200 HOLD_MAX 04FF 81', *fight(alive, 8300, 9860), '9850 UNHOLD 04FF']
    flags = []
    for seat in (0, 1):
        flags += poke(7347, seat, {0x360: 200, 0x380: 28, 0x3C0: 140, 0x3E0: 0, 0x300: 0x80})
    flags += poke(7400, out, {0x3E0: 1, 0x3C0: 20})
    for f in range(7347, 9800, 60):
        flags += poke(f, alive, {0x39: 127})
    return lines, flags, 9950


def fort4(out):
    """Dr. Cossack stage 1: the corridor before Mothraya, who is only hurt high up: the player is
    placed there for each shot."""
    alive, key, poke = out ^ 1, PAD[out ^ 1], poker('--mm4-coop-poke', 0)
    lines = [x for x in route('mm4', 'coop-boss.route') if at(x) < 2390 and '001F' not in x]
    lines += ['2390 POKE 002E 00', '2390 HOLD 0305-0317 00', f'2600 {key}RIGHT', '3000 UNHOLD 0305-0317', f'3300 {key}-',
              '3700 HOLD_MAX 0467 01', '6000 UNHOLD 0467']
    stand = {0x378: 180, 0x390: 0, 0x30: 0, 0x3D8: 0, 0x3F0: 0, 0x3C: 60}
    flags = ['--mm4-qa-entry', '8,16,5,0,0,1', *poke(2390, alive, {0x330: 200, **stand}), *poke(2390, out, {0x330: 100, **stand}),
             *poke(2450, out, {0x378: 250, 0x30: 1, 0x3F0: 0xFC})]
    for f in range(2500, 3700, 150):
        flags += poke(f, alive, {0xB0: 0x9C, 0x3C: 0x96})
    for f in range(3760, 4160, 40):
        lines += [f'{f - 4} {key}RIGHT', f'{f - 1} {key}-', f'{f + 1} {key}B', f'{f + 4} {key}-']
        flags += poke(f, alive, {0x378: 104, 0x3F0: 0})
    for f in (3700, 3930, 4160):
        flags += poke(f, alive, {0x3C: 0xF0})
    return lines, flags, 5850


def fort5(out):
    """Proto Man's castle 1: the corridor before Dark Man 1."""
    alive, key, poke = out ^ 1, PAD[out ^ 1], poker('--coop-test-poke', 0)
    lines = ['300 START', '302 -', '600 START', '602 -', '900 START', '902 -', '1400 HOLD 006E FF', '1570 A', '1590 -', '2300 UNHOLD 006E',
             '2750 HOLD 0308-0317 00', *[f'2800 POKE {a:04X} {v:02X}' for a, v in {
                 0x29: 0x28, 0x2A: 0, 0x2B: 0, 0x28: 1, 0xFC: 0, 0xF9: 21, 0x69: 21}.items()],
             f'3000 {key}RIGHT', '3050 UNHOLD 0308-0317', f'3450 {key}-', '3800 HOLD_MAX 0458 01', *fight(alive, 3800, 4600), '5000 UNHOLD 0458']
    stand = {0x330: 190, 0x378: 180, 0x348: 21, 0x390: 0, 0x30: 0, 0x360: 0, 0x3D8: 0, 0x3F0: 0}
    flags = [*poke(2800, 0, stand), *poke(2800, 1, stand), *poke(2850, out, {0x378: 250, 0x390: 1, 0x30: 1})]
    for f in range(2820, 4900, 120):
        flags += poke(f, alive, {0xB0: 0x9C, 0x5B8: 0x7F})
    return lines, flags, 9000


def fort6(out):
    """Stage 12, in Dr. Wily's castle: the corridor before the boss, who is only hurt at the head: the
    player is placed at its height for each shot. The castle isn't unlocked in this run, so the game
    goes to the stage select afterwards."""
    alive, key, poke = out ^ 1, PAD[out ^ 1], poker('--mm6-coop-poke', 0)
    lines = [x for x in route('mm6', 'proto-fixture.route') if at(x) < 2800]
    lines += ['2690 HOLD 0051 0C', '2690 HOLD 0684 11', '2810 UNHOLD 0051', '2810 UNHOLD 0684', '2810 HOLD 03A8-03B5 00',
              f'3010 {key}RIGHT', '3500 UNHOLD 03A8-03B5', f'3600 {key}-', '4300 HOLD_MAX 03ED 01', '5000 UNHOLD 03ED',
              *tap(0, 'UP', [5400], 4), *tap(0, 'A', [5460], 4), *tap(0, 'START', [5700, 5830])]
    flags = [*poke(2900, out, {0x4CB: 0xF4, 0x4B4: 0, 0x94: 7}), *poke(2890, alive, {0x486: 0xC0, 0x4CB: 0x94})]
    for f in range(2900, 5400, 50):
        flags += poke(f, alive, {0x3E5: 27})
    for i, f in enumerate(range(4300, 4700, 40)):
        lines += [f'{f - 4} {key}RIGHT', f'{f - 1} {key}-', f'{f + 1} {key}B', f'{f + 4} {key}-']
        flags += poke(f, alive, {0x486: 60, 0x4CB: 48 + 8 * (i % 5)})
    return lines, flags, 6500


def native(path):
    """The console's 2 KB of memory in a save state."""
    b, pos = path.read_bytes(), 32
    while pos < len(b):
        tag, n = struct.unpack_from('<4sI', b, pos)
        if tag == b'HW  ':
            return b[pos + 31:pos + 31 + 2048]
        pos += 8 + n
    raise ValueError('no console memory in the save state')


PLAN = dict(mm1=(mm1, fort1), mm2=(mm2, fort2), mm3=(mm3, fort3), mm4=(mm4, fort4), mm5=(mm5, fort5), mm6=(mm6, fort6))
LOG = dict(mm1='--coop-report', mm2='--mm2bp-log', mm3='--mm3-coop-log', mm4='--mm4-controls-log', mm5='--mm5-log',
           mm6='--mm6-controls-log')


# Memory address of the stage number, and a frame before the clear in each stage.
STAGE = dict(mm1=(0x31, 2190, 1900), mm2=(0x2A, 1600, 1800), mm3=(0x22, 7400, 7400), mm4=(0x22, 2950, 2950),
             mm5=(0x26, 4500, 3200), mm6=(0x51, 3000, 3000))
TURN = 170      # frames each player gets in the next stage
SHOT = 106      # when in them the shot must be on screen


def load(path):
    spec = importlib.util.spec_from_file_location('port_' + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def shots(game, row, state, seat):
    """How many shots a player has on screen."""
    if game == 'mm1':
        return sum(b[2] < 248 for b in row['special'][seat]['buster'])
    if game == 'mm2':       # player 1 leads a new stage, so theirs are in memory
        return sum(b >> 7 for b in native(state)[0x422:0x42F]) if not seat else int(any(row['coop']['p2_shot']))
    if game == 'mm3':
        return row['players'][seat]['shots']
    if game == 'mm4':
        return sum(MM4.personal(state, seat, 0x300 + i) > 0 for i in range(1, 5))
    if game == 'mm5':
        return sum(n > 0 for n in row['coop']['shots'][seat])
    own = MM6.personal(state, seat)
    return sum(own(0x3A0 + i) > 0 for i in range(1, 8))


def read(game, row):
    """One log row as ready, and x, y, health and dead for each player."""
    c = row.get('coop', row)
    if game == 'mm1':
        return dict(ready=c['ready'], x=c['x'], y=c['y'], hp=c['hp'], dead=c['dead'])
    if game == 'mm2':
        return dict(ready=int(not c['scene_active']), x=[p[0] for p in c['positions']], y=[p[1] for p in c['positions']],
                    hp=c['hp'], dead=[1 - v for v in c['alive']])
    p = c['players']
    if game == 'mm3':
        return dict(ready=c['ready'], x=[q['x'] for q in p], y=[q['y'] for q in p], hp=[q['hp'] for q in p],
                    dead=[int(q['state'] == 14) for q in p])
    return dict(ready=c['ready'], x=[q[0] for q in p], y=[q[1] for q in p], hp=[q[2] for q in p],
                dead=[int(v > 0) for v in c['dead']] if 'dead' in c else [int(not q[2]) for q in p])


def judge(game, case, d, go):
    """What went wrong (an empty list when nothing did), and the numbers."""
    rows, bad = {}, []
    for row in map(json.loads, (d / 'frames.jsonl').read_text().splitlines()):
        if 'coop' in row or game in ('mm1', 'mm3'):
            rows[row['frame']] = row
    out, fortress = CASES[case]
    address, fight = STAGE[game][0], STAGE[game][1 + fortress]
    clear = next((f for f in sorted(rows) if f > fight + 100 and not read(game, rows[f])['ready']), None)
    if clear is None:
        return ['the boss was not beaten'], {}
    before, new = read(game, rows[clear - 1]), read(game, rows[go])
    stage = [native(d / f'{f}.cycstate')[address] for f in (fight, go)]
    info = dict(cleared=clear, out=before['dead'], stage=stage, health=new['hp'], dead=new['dead'], walked=[], jumped=[], shots=[])
    if before['dead'] != [int(out == s) for s in (0, 1)]:
        bad.append('wrong player out when the boss fell')
    if stage[0] == stage[1] or not new['ready']:
        bad.append('no new stage')
    if new['dead'] != [0, 0] or new['hp'] != [FULL.get(game, 28)] * 2:
        bad.append('not both back with full health')
    for seat in (0, 1):
        base = go + seat * TURN
        see = {f: read(game, rows[f]) for f in range(base, base + TURN)}
        info['walked'].append(see[base + 32]['x'][seat] - see[base]['x'][seat])
        info['jumped'].append(see[base + 38]['y'][seat] - min(see[f]['y'][seat] for f in range(base + 38, base + 90)))
        info['shots'].append(shots(game, rows[base + SHOT + 1], d / f'{base + SHOT}.cycstate', seat))
        for name, low in (('walked', 20), ('jumped', 6), ('shots', 1)):
            if info[name][seat] < low:
                bad.append(f'player {seat + 1} {name} {info[name][seat]}')
    return bad, info


FULL = dict(mm6=27)
MM4 = load(ROOT / 'ports/MegaMan4NESRecomp/tools/qa_coop_targets.py')
MM6 = load(ROOT / 'ports/MegaMan6NESRecomp/tests/coop/options.py')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--exe', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--game', nargs='+', choices=list(PLAN), default=list(PLAN))
    p.add_argument('--case', nargs='+', choices=list(CASES), default=list(CASES))
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    a.exe, a.out = a.exe.resolve(), a.out.resolve()

    def run(game, case):
        out, fortress = CASES[case]
        lines, flags, go = PLAN[game][fortress](out)
        saves = [STAGE[game][1 + fortress], go]
        for seat in (0, 1):
            base = go + seat * TURN
            lines += [f'{base} {PAD[seat]}RIGHT', f'{base + 30} {PAD[seat]}-', *tap(seat, 'A', [base + 40], 14),
                      *tap(seat, 'B', [base + 100])]
            saves.append(base + SHOT)
        d = a.out / f'{game}-{case}'
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / 'input.txt').write_text('\n'.join(sorted(lines, key=at)) + '\n')
        r = subprocess.run([str(a.exe), str(ROMS / GAMES[game][1]), '--no-save', '--config', str(d / 'config.ini'),
                            '--frames', str(go + 2 * TURN + 1), '--input', str(d / 'input.txt'), '--coop', 'on',
                            '--coop-checkpoint-respawn', 'off', LOG[game], str(d / 'frames.jsonl'), *flags,
                            *[x for f in saves for x in ('--save-state', f'{f}:{d}/{f}.cycstate')],
                            '--present-out', str(d / 'v.png'), '--present-every', '250'],
                           cwd=a.exe.parent, env=env(), capture_output=True, text=True, timeout=150)
        (d / 'run.log').write_text(r.stdout + r.stderr)
        if r.returncode:
            return [f'exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}'], {}
        bad, info = judge(game, case, d, go)
        if not bad and not a.keep:
            shutil.rmtree(d)
        return bad, info

    report = []
    with ThreadPoolExecutor(6) as pool:
        for (game, case), job in [((g, c), pool.submit(run, g, c)) for g in a.game for c in a.case]:
            try:
                bad, info = job.result()
            except Exception as e:      # one failure must not hide the others
                bad, info = [f'{type(e).__name__}: {e}'], {}
            report.append(f'{"FAIL" if bad else "ok  "} {game} {case} {"; ".join(bad)} {json.dumps(info)}')
            print(report[-1], flush=True)
    (a.out / 'results.txt').write_text('\n'.join(report) + '\n')
    return any(x.startswith('FAIL') for x in report)


if __name__ == '__main__':
    sys.exit(main())
