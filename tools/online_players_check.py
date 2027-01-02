"""Play an online match with up to eight players on this PC.

usage: python tools/online_players_check.py --exe build/mmmulti/MMMulti.exe --out DIR [--games mm2 ...]
           [--players 8] [--net PROFILE] [--guess-wrong N] [--leave SEAT ...] [--vanish SEAT ...] [--freeze SEAT ...]

The host opens a local room, the others join, everyone sets their controls and
is ready, and the match starts with co-op on. Player 1 chooses Proto Man and
player 2 Mega Man, which is not what they would be; the others see it in the room. The first player enters a stage,
then every player presses different buttons. All players must be in the same
state after the same frame, and the game must run at full speed.
--net simulates a connection (recomp-net's RNET_SIM_PROFILE), such as
same-region, cross-country, transatlantic or wifi.
--guess-wrong N makes every N-th guess of another player's buttons wrong, so
that the players go back and replay frames all the time. Speed isn't judged then.
--leave makes these players leave the match halfway; --vanish stops their
program instead, as when a computer loses its connection; --freeze stops it for
seven seconds. The others must play on, still in the same state, unless player 1
(the host) left or only one is still there: then the match must end for them.
Leavers go 60 frames apart.

Every copy is a hidden window, so it needs a display; eight copies use about
eight processor cores. DIR holds ROM-derived output and must stay out of git;
put it on C:. Passing games' folders are deleted. Exits 1 on a failure.
"""
import argparse
import random
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from online_lobby_check import ORDER, setup, start
from online_pace_check import RATE, frames
from port_checks import GAMES, ROMS

TICKS, LEAVE_AT, DIGEST = 3000, 2450, 2900
PLAY = 2200                     # first frame of random play
START, RIGHT = 0x10, 0x01       # the pad's bits: A B Select Start Up Down Left Right, A highest


def presses(seat, seed):
    """One player's buttons, for NES_NET_TEST_INPUT."""
    rng, lines = random.Random(seed * 10 + seat), ['0 00 0']
    if seat == 1:
        for f in [*range(300, 1500, 150), 1620]:
            lines += [f'{f} {START:02x} 0', f'{f + 5} 00 0']
        lines += [f'1550 {RIGHT:02x} 0', '1555 00 0']
        lines.sort(key=lambda x: int(x.split()[0]))
    for f in range(PLAY, TICKS, 20):
        held = rng.choice([1, 1, 1, 2, 0]) | (rng.random() < .4) * 0x80 | (rng.random() < .5) * 0x40
        lines.append(f'{f} {held:02x} 0')
    return '\n'.join(lines) + '\n'


def check(exe, out, game, a, port):
    name, rom, room = f'{game}-{a.players}', ROMS / GAMES[game][1], f'127.0.0.1:{port}'
    roles = ['host', *(f'guest{i}' for i in range(2, a.players + 1))]
    procs, here, problems = {}, {r: setup(exe, out, name, r, game) for r in roles}, []
    controls = ['netplay:controls', 'netplay:controls-done', 'wait:10']
    for i, role in enumerate(roles):
        (here[role] / 'presses.txt').write_text(presses(i + 1, a.seed))
        script = ['wait:20', f'rom:{rom}', 'wait:20']
        if i == 0:
            script += [f'netplay:host={room}', 'netplay:character=2', f'netplay:wait-players={a.players}', 'netplay:see-character=2,1', *controls,
                       'netplay:wait-rtt=0', 'netplay:hint=', 'netplay:play']
        else:
            script += [f'wait:{150 + 30 * i}', f'netplay:join={room},0.0.0.0:{port + i}',
                       f'netplay:slot={i + 1}', *(['netplay:character=1'] if i == 1 else []), 'netplay:see-character=1,2',
                       *controls, *([f'shot:{here[role] / "room.png"}', 'wait:3'] if a.keep else []), 'netplay:ready']
        script += ['netplay:wait-start', 'wait:30', 'quit']
        procs[role] = start(here[role], script, None, TICKS, {
            **({'NES_RB_FORCE_MISPREDICT': str(a.guess_wrong)} if a.guess_wrong else {}),
            **({'NESRECOMP_REPLAY_RECORD': '1'} if a.keep and i == 0 else {}),
            'NES_NET_TEST_INPUT': str(here[role] / 'presses.txt'), 'NES_NET_SHOT_TICK': str(DIGEST),
            'NES_NET_SHOT_PATH': str(here[role] / 'picture.png'),
            'NESRECOMP_PACING_LOG': str(here[role] / 'frames.csv'), 'CYC_PACING_LOG': str(here[role] / 'pictures.txt'),
            **({'NES_NET_LEAVE_TICK': str(LEAVE_AT + 60 * a.leave.index(i + 1))} if i + 1 in a.leave else {}),
            **({'NES_NET_FREEZE_TICK': str(LEAVE_AT)} if i + 1 in a.freeze else {}),
            **({'RNET_SIM_PROFILE': a.net} if a.net else {})})
    leavers, killed = [roles[s - 1] for s in a.leave + a.vanish + a.freeze], [roles[s - 1] for s in a.vanish]
    deadline = time.monotonic() + 100
    while any(p.poll() is None for p in procs.values()) and time.monotonic() < deadline:
        for role in killed:
            pictures = here[role] / 'pictures.txt'
            if procs[role].poll() is None and pictures.exists():
                last = re.findall(r'^(\d+) frame:', pictures.read_text(errors='replace')[-400:], re.M)
                if last and int(last[-1]) >= LEAVE_AT:
                    procs[role].kill()
        time.sleep(0.05)
    states, seen, seats = {}, [], ('pm' + 'mp' * 3)[:a.players]
    stay = [r for r in roles if r not in leavers]
    end = ('peer_disconnected' if leavers and a.players == 2 else 'host_left' if 'host' in leavers
           else 'everyone_left' if len(stay) == 1 else None)
    for role, p in procs.items():
        if p.poll() is None:
            p.kill()
            p.wait()
            problems.append(f'{role} did not finish')
        log = (here[role] / 'log.txt').read_text(errors='replace')
        over = re.findall(r'match over: (\w+)', log)
        if role in leavers or end:
            want = end if role in stay else 'left_behind' if int(role[5:] or 0) in a.freeze else None
            if want and over != [want]:
                problems.append(f'{role}: the match should end with {want}, not {over}')
            continue
        found = re.findall(rf'NET_TICK_DIGEST tick={DIGEST} .*?(master=.*)', log)
        if not found:
            problems.append(f'{role} did not play to frame {DIGEST}')
            continue
        states[role] = found[-1]
        if not re.search(rf'nes_netplay: players {seats}-*\s', log):
            problems.append(f'{role} did not play as {seats}')
        ran, _ = frames(here[role])
        if PLAY in ran and DIGEST in ran:
            rate = (DIGEST - PLAY) / (ran[DIGEST] - ran[PLAY])
            driver = re.findall(r'NETPLAY_DRIVER .*?episodes=(\d+).*?resim_ticks=(\d+) desyncs=(\d+)', log)
            seen.append(f'{role} {rate:.1f}' + (f' ({driver[-1][1]} replayed)' if driver else ''))
            if rate < 0.97 * RATE and not leavers and not a.guess_wrong:
                problems.append(f'{role} ran at {rate:.1f} frames a second')
            if driver and driver[-1][2] != '0':
                problems.append(f'{role}: {driver[-1][2]} desyncs')
    if len(set(states.values())) > 1:
        problems.append(f'the players were in different states: {states}')
    if not problems and not a.keep:
        shutil.rmtree(out / name)
    return problems, ', '.join(seen)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--games', nargs='+', choices=ORDER, default=ORDER)
    ap.add_argument('--players', type=int, default=8, choices=range(2, 9))
    ap.add_argument('--net')
    ap.add_argument('--guess-wrong', type=int, default=0)
    ap.add_argument('--leave', type=int, nargs='+', default=[])
    ap.add_argument('--vanish', type=int, nargs='+', default=[])
    ap.add_argument('--freeze', type=int, nargs='+', default=[])
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--port', type=int, default=18600)
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    exe, out = Path(a.exe).resolve(), Path(a.out).resolve()
    with ThreadPoolExecutor(a.jobs) as pool:
        runs = {g: pool.submit(check, exe, out, g, a, a.port + 20 * i) for i, g in enumerate(a.games)}
    bad = 0
    for g, run in runs.items():
        problems, seen = run.result()
        bad += bool(problems)
        print(f'{g}, {a.players} players: ' + ('; '.join(problems) if problems else 'ok') + f' ({seen}; frames a second)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
