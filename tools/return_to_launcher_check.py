"""Check that a game plays the same after returning to the launcher as in a fresh program.

usage: python tools/return_to_launcher_check.py --exe build/mmmulti/MMMulti.exe --out DIR [--games mm1 mm2 ...] [--jobs N]

For each game, one hidden copy of the program plays, always from the launcher:
the game, the same game again, the next game, and the first game once more.
Between them it uses "Return to launcher". Each is compared with that game's
first play in a fresh program: memory, the picture and the save state after
the boot input of port_checks.py, at full speed and for a short time at normal
speed (in-between pictures are only drawn then). At full speed every mod except
widescreen and replay capture is on in all games.

Also: Mega Man 3's "Slowdown reduction", a setting only that game has, is on by
default, and stays as saved whichever game was used last or plays in between.

DIR holds ROM-derived output and must stay out of git; put it on C:. Passing
games' folders are deleted. Exits 1 on a failure.
"""
import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from online_lobby_check import ORDER, packages, setup
from port_checks import BOOT, BOOT_FRAMES

SHORT = 400          # frames at normal speed
TIMEOUT = 150


class Window:
    def __init__(self, port):
        self.port, self.sock, self.n = port, None, 0

    def connect(self, deadline):
        while True:
            try:
                self.sock = socket.create_connection(('127.0.0.1', self.port), 1)
                self.sock.settimeout(TIMEOUT)
                self.file = self.sock.makefile('r', encoding='utf-8')
                if self.ask('ping')['frame'] == 0:      # else: the last game, still closing
                    return
                raise OSError('not started again yet')
            except OSError:
                if time.monotonic() > deadline:
                    raise SystemExit('the game did not open')
                time.sleep(0.1)

    def ask(self, cmd, **args):
        self.n += 1
        self.sock.sendall((json.dumps({'id': self.n, 'cmd': cmd, **args}) + '\n').encode())
        while True:
            line = self.file.readline()
            if not line:
                raise OSError('the game closed')
            reply = json.loads(line)
            if reply.get('id') == self.n:
                if not reply.get('ok', True):
                    raise OSError(f'{cmd}: {line.strip()}')
                return reply


def play(exe, out, game, port, fast):
    """What each of the four games looked like at the end."""
    i = ORDER.index(game)
    order = [game, game, ORDER[(i + 1) % 6], game]
    speed = 'fast' if fast else 'normal'
    here = setup(exe, out / speed, game, 'run', game)
    if fast:
        for g in ORDER:
            mods = [p for p in packages(here / 'mods' / g) if 'replay' not in p[1] and 'wide' not in p[1]]
            (here / 'mods' / g / 'state.toml').write_text(
                'format_version = 1\n' +
                ''.join(f'\n[[package]]\nid = "{p}"\nversion = "1.0.0"\n' for p in dict.fromkeys(m[0] for m in mods)) +
                ''.join(f'\n[[feature]]\npackage_id = "{p}"\nid = "{f}"\nenabled = true\n\n[feature.values]\n'
                        for p, f, _ in mods), encoding='utf-8')
    frames = BOOT_FRAMES if fast else SHORT
    (here / 'input.txt').write_text('\n'.join(BOOT) + '\n')
    script = ';'.join(f'wait:20;library-game:{ORDER.index(g)};wait:10;play' for g in order)
    env = dict(os.environ, LNG_SCRIPT=script, LNG_TEST_HIDDEN='1', SDL_AUDIODRIVER='dummy', NESRECOMP_REPLAY_RECORD='0')
    args = [str(here / 'MMMulti.exe'), '--hidden', '--paused', '--tcp', str(port), '--window-input', str(here / 'input.txt')]
    if fast:
        args += ['--uncapped', '--exit-after', str(10 * BOOT_FRAMES)]
    seen = []
    with open(here / 'log.txt', 'w') as log:
        p = subprocess.Popen(args, cwd=here, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for k, g in enumerate(order):
                w = Window(port)
                w.connect(time.monotonic() + 15)
                w.ask('step', frames=frames)
                picture, state = here / f'{k}.png', here / f'{k}.state'
                w.ask('screenshot', layer='picture', path=str(picture))
                w.ask('save_state', path=str(state))
                ram = ''.join(json.dumps(w.ask('read_ram', addr=a, len=256)['hex']) for a in range(0, 0x800, 256))
                seen.append((g, hashlib.sha256(ram.encode()).hexdigest(), hashlib.sha256(picture.read_bytes()).hexdigest(),
                             hashlib.sha256(state.read_bytes()).hexdigest()))
                try:
                    w.ask('launcher' if k + 1 < len(order) else 'quit')
                except OSError:
                    pass          # it may close the connection before its answer arrives
                w.sock.close()
            p.wait(30)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
    if p.returncode:
        raise OSError(f'exit {p.returncode}')
    return seen


def keeps_setting(exe, out, last, saved, port):
    """Mega Man 3's setting in its first play, and in the file after Mega Man 1 played too."""
    here = setup(exe, out / 'setting', last, f'saved-{saved}', last)
    if saved is not None:
        (here / 'config.ini').write_text(f'[Game]\nViewMode = 0\nReduceSlowdown = {saved}\nNoSpriteFlicker = 1\n')
    script = ';'.join(f'wait:20;library-game:{i};wait:10;play' for i in (2, 0, 2))
    env = dict(os.environ, LNG_SCRIPT=script, LNG_TEST_HIDDEN='1', SDL_AUDIODRIVER='dummy', NESRECOMP_REPLAY_RECORD='0')
    seen = []
    with open(here / 'log.txt', 'w') as log:
        p = subprocess.Popen([str(here / 'MMMulti.exe'), '--hidden', '--paused', '--tcp', str(port)], cwd=here, env=env,
                             stdout=log, stderr=subprocess.STDOUT)
        try:
            for game in (2, 0, 2):
                w = Window(port)
                w.connect(time.monotonic() + 30)
                if game == 2:
                    seen.append(w.ask('mm3_slowdown')['enabled'])
                w.ask('step', frames=5)
                try:
                    w.ask('launcher' if len(seen) < 2 else 'quit')
                except OSError:
                    pass
                w.sock.close()
            p.wait(30)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
    want = saved != 0
    text = (here / 'config.ini').read_text(encoding='utf-8')
    ok = seen == [want, want] and text.count(f'ReduceSlowdown = {int(want)}') == 1 and text.count('ReduceSlowdown') == 1
    return 'ok' if ok else f'FAILED: in use {seen}, file {[x for x in text.splitlines() if "Slowdown" in x]}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--games', nargs='+', choices=ORDER, default=ORDER)
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    exe, out = Path(a.exe).resolve(), Path(a.out).resolve()
    with ThreadPoolExecutor(a.jobs) as pool:
        runs = {(g, fast): pool.submit(play, exe, out, g, 17700 + 2 * ORDER.index(g) + fast, fast)
                for fast in (True, False) for g in a.games}
        settings = {(last, saved): pool.submit(keeps_setting, exe, out, last, saved, 17750 + n)
                    for n, (last, saved) in enumerate((last, s) for last in ('mm3', 'mm1') for s in (None, 0, 1))}
    seen, bad = {}, 0
    for (last, saved), run in settings.items():
        try:
            result = run.result()
        except (OSError, SystemExit, subprocess.SubprocessError) as e:
            result = f'FAILED {e}'
        bad += result != 'ok'
        print(f'slowdown setting, saved {saved}, last game {last}: {result}')
    for key, run in runs.items():
        try:
            seen[key] = run.result()
        except (OSError, SystemExit, subprocess.SubprocessError) as e:
            bad += 1
            print(f'{key[0]} {"fast" if key[1] else "normal"}: FAILED {e}')
    for (game, fast), plays in seen.items():
        problems = []
        for when, (g, *got) in zip(('again', 'next', 'after another'), plays[1:]):
            fresh = seen.get((g, fast))
            if not fresh:
                continue          # only part of the games were run
            wrong = [n for n, x, y in zip(('memory', 'picture', 'state'), got, fresh[0][1:]) if x != y]
            if wrong:
                problems.append(f'{g} ({when}) differs: {", ".join(wrong)}')
        bad += bool(problems)
        print(f'{game} {"fast" if fast else "normal"}: ' + ('; '.join(problems) or 'ok'))
    if not bad:
        shutil.rmtree(out)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
