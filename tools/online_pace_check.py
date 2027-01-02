"""Check that both online players keep seeing every picture after a hiccup.

usage: python tools/online_pace_check.py --exe build/mmmulti/MMMulti.exe --out DIR [--games mm1 mm2 ...]
           [--pause host guest] [--ms 280] [--net PROFILE] [--jobs 6]

Two hidden copies of the program play a match on this PC with the default
settings (VSync on). One of them is stopped for a moment, as when a window is
dragged or the disk is busy. Before and after, both must run the game and show
pictures at its full rate.
--net simulates a connection (recomp-net's RNET_SIM_PROFILE), such as
same-region, cross-country, transatlantic or wifi. Needs a display. DIR holds
ROM-derived output and must stay out of git; put it on C:. Passing runs'
folders are deleted. Exits 1 on a failure.
"""
import argparse
import ctypes
import os
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from online_lobby_check import ORDER, setup, start
from port_checks import GAMES, ROMS

TICKS = 1500
PAUSE_AT = 500                             # frame
BEFORE, AFTER = (150, 450), (900, 1450)    # frames measured
RATE = 60.0988
NTDLL = ctypes.WinDLL('ntdll')


def frames(here):
    """{frame: seconds} for every frame run, and the frames whose picture was shown."""
    ran, freq = {}, 1
    for line in (here / 'frames.csv').read_text(errors='replace').splitlines():
        part = line.split(',')
        if part[0] == 'frequency':
            freq = int(part[1])
        elif len(part) == 3 and part[2]:
            ran[int(part[0])] = int(part[1]) / freq
    shown = re.findall(r'^(\d+) frame:', (here / 'pictures.txt').read_text(errors='replace'), re.M)
    return ran, [int(f) for f in shown]


def check(exe, out, game, paused, ms, net, port):
    name = f'{game}-{paused}'
    # setup() makes DIR/<name>/<role>, last used with this game
    rom, room = ROMS / GAMES[game][1], f'127.0.0.1:{port}'
    controls = ['netplay:controls', 'netplay:controls-done', 'wait:10']
    ready = ['netplay:wait-players=2', *controls, 'netplay:wait-rtt=0', 'netplay:hint=', 'netplay:play', 'netplay:wait-start', 'wait:30', 'quit']
    scripts = {'host': ['wait:20', f'rom:{rom}', 'wait:20', f'netplay:host={room}', *ready],
               'guest': ['wait:20', f'rom:{rom}', 'wait:150', f'netplay:join={room},0.0.0.0:{port + 1}',
                         *controls, 'netplay:ready', 'netplay:wait-start', 'wait:30', 'quit']}
    here = {r: setup(exe, out, name, r, game) for r in scripts}
    procs = {}
    for role, script in scripts.items():
        extra = {'NESRECOMP_PACING_LOG': str(here[role] / 'frames.csv'), 'CYC_PACING_LOG': str(here[role] / 'pictures.txt')}
        procs[role] = start(here[role], script, None, TICKS, {**extra, **({'RNET_SIM_PROFILE': net} if net else {})})
    stopped, deadline = False, time.monotonic() + 75
    while any(p.poll() is None for p in procs.values()) and time.monotonic() < deadline:
        pictures = here[paused] / 'pictures.txt'
        if not stopped and pictures.exists():
            last = re.findall(r'^(\d+) frame:', pictures.read_text(errors='replace')[-400:], re.M)
            if last and int(last[-1]) >= PAUSE_AT:
                handle = int(procs[paused]._handle)
                NTDLL.NtSuspendProcess(handle)
                time.sleep(ms / 1000)
                NTDLL.NtResumeProcess(handle)
                stopped = True
        time.sleep(0.05)
    problems, seen = [], []
    for role, p in procs.items():
        if p.poll() is None:
            p.kill()
            p.wait()
            problems.append(f'{role} did not finish')
            continue
        ran, shown = frames(here[role])
        for when, (a, b) in (('before', BEFORE), ('after', AFTER)):
            if a not in ran or b not in ran:
                problems.append(f'{role} did not play the whole match')
                break
            seconds = ran[b] - ran[a]
            game_rate, pictures = (b - a) / seconds, sum(a < f <= b for f in shown) / seconds
            seen.append(f'{role} {when} {game_rate:.1f}/{pictures:.1f}')
            if game_rate < 0.97 * RATE or pictures < 0.9 * RATE:
                problems.append(f'{role} {when} the pause: game {game_rate:.1f}, pictures {pictures:.1f} a second')
    if not stopped:
        problems.append('nothing was paused')
    if not problems:
        shutil.rmtree(out / name)
    return problems, ', '.join(seen)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--games', nargs='+', choices=ORDER, default=ORDER)
    ap.add_argument('--pause', nargs='+', choices=('host', 'guest'), default=['host', 'guest'])
    ap.add_argument('--ms', type=int, default=280)
    ap.add_argument('--net')
    ap.add_argument('--port', type=int, default=18200)
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    exe, out = Path(a.exe).resolve(), Path(a.out).resolve()
    cases = [(g, p) for p in a.pause for g in a.games]
    with ThreadPoolExecutor(a.jobs) as pool:
        runs = {c: pool.submit(check, exe, out, *c, a.ms, a.net, a.port + 10 * i) for i, c in enumerate(cases)}
    bad = 0
    for (g, p), run in runs.items():
        problems, seen = run.result()
        bad += bool(problems)
        print(f'{g}, {p} paused: ' + ('; '.join(problems) if problems else f'ok ({seen}; game/pictures a second)'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
