"""Check local online rooms with two hidden copies of the program on this PC.

usage: python tools/online_lobby_check.py --exe build/mmmulti/MMMulti.exe --out DIR [--games mm1 mm2 ...] [--jobs N]

For each game, a host and a guest each get their own copy of the program, last
used with two other games. Both pick the same game in the launcher and change
their mods without playing offline first. Then they play a match, go back to
the room, and play a second match. Checks:
- both join and play both matches, under the selected game's name;
- each player's own mod choices and mod ROMs are saved, and are the same in
  the second match; the guest's file never takes the host's;
- Play waits for the host's controls and the guest's Ready, in both matches;
- the guest sets online controls in the room, with Start on another button. They
  are used in the match and saved, and nobody's local controls change;
- the guest's only controller moves the guest's character.

Everything runs on 127.0.0.1. DIR holds ROM-derived output and must stay out of
git; put it on C:. Passing games' folders are deleted. Exits 1 on a failure.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from port_checks import GAMES, ROMS

NAMES = {g: f'Mega Man{"" if g == "mm1" else " " + g[2]}' for g in GAMES}
ORDER = sorted(GAMES)
TICKS = 420          # one match, in frames
DIGEST_TICK = 400    # both players' states are compared after this frame
# Controllers plugged into this PC, so that the virtual one is the only one.
REAL_PADS = ('XINPUT_ENABLED', 'DIRECTINPUT_ENABLED', 'JOYSTICK_HIDAPI', 'JOYSTICK_RAWINPUT', 'JOYSTICK_WGI')
TIMEOUT = 60
PAD_Y = 4             # the launcher's number for a controller's Y button


def packages(folder):
    """(package, feature, ROM it needs) of each mod, in the order the launcher script counts them."""
    found = []
    for manifest in sorted((folder / 'packages').glob('*/*/manifest.toml')):
        text = manifest.read_text(encoding='utf-8')
        roms = dict(re.findall(r'\[\[external_rom\]\]\s+feature = "(.+?)"\s+id = "(.+?)"', text))
        for feature in re.findall(r'\[\[feature\]\]\s+id = "(.+?)"', text):
            found.append((manifest.parent.parent.name, feature, roms.get(feature)))
    return found


def other_value(manifest, prefix):
    """The first option whose id starts so, and a value that isn't its default."""
    part = next(p for p in manifest.split('[[option]]')[1:] if re.search(rf'^id = "{prefix}', p, re.M))
    name = re.search(r'^id = "(.+?)"', part, re.M).group(1)
    default = re.search(r'^default = "?(\w+)', part, re.M).group(1)
    values = re.findall(r'^value = "(.+?)"', part, re.M) or ['true', 'false']
    return name, next(v for v in values if v != default)


def digests(here):
    """The confirmed state after DIGEST_TICK, for each match so far."""
    found = []
    for line in (here / 'log.txt').read_text(errors='replace').splitlines():
        if 'nes_netplay: started transport' in line:
            found.append(None)
        elif line.startswith('NET_TICK_DIGEST') and found:
            found[-1] = line.split('master=')[1]
    return found


def setup(exe, out, game, role, last_game):
    here = out / game / role
    if here.exists():
        shutil.rmtree(here)
    here.mkdir(parents=True)
    src = exe.parent
    shutil.copy2(exe, here)
    for dll in src.glob('*.dll'):
        shutil.copy2(dll, here)
    shutil.copytree(src / 'assets', here / 'assets')
    for g in ORDER:
        shutil.copytree(src / 'mods' / g / 'packages', here / 'mods' / g / 'packages')
        coop = next(p for p in packages(here / 'mods' / g) if p[1] == 'coop')
        (here / 'mods' / g / 'state.toml').write_text(
            f'format_version = 1\n\n[[package]]\nid = "{coop[0]}"\nversion = "1.0.0"\n\n[[feature]]\n'
            f'package_id = "{coop[0]}"\nid = "coop"\nenabled = true\n\n[feature.values]\n'
            'online-input = "device1"\n', encoding='utf-8')      # v0.4 had this option; it must be ignored
    (here / 'rom.cfg').write_text(str(ROMS / GAMES[last_game][1]) + '\n')
    return here


def start(here, script, pad, ticks=TICKS, extra={}):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('NES_NET', 'NES_LOBBY', 'LNG_', 'RNET_'))}
    env.update(LNG_SCRIPT=';'.join(script), LNG_TEST_HIDDEN='1', SDL_AUDIODRIVER='dummy', NESRECOMP_REPLAY_RECORD='0',
               NES_NET_MATCH_TICKS=str(ticks), NES_NET_SHOT_TICK=str(DIGEST_TICK),
               **{f'SDL_{k}': '0' for k in REAL_PADS})
    env.update(extra)
    args = [str(here / 'MMMulti.exe'), '--hidden']
    if pad:
        (here / 'pad.txt').write_text(pad)
        args += ['--virtual-pad', str(here / 'pad.txt')]
    log = open(here / 'log.txt', 'w')
    return subprocess.Popen(args, cwd=here, env=env, stdout=log, stderr=subprocess.STDOUT)


def check(exe, out, game, port):
    i = ORDER.index(game)
    host = setup(exe, out, game, 'host', ORDER[(i + 1) % 6])
    guest = setup(exe, out, game, 'guest', ORDER[(i + 2) % 6])
    rom = ROMS / GAMES[game][1]
    room = f'127.0.0.1:{port}'
    features = packages(host / 'mods' / game)
    coop = [p[1] for p in features].index('coop')
    manifest = next((host / 'mods' / game / 'packages' / features[coop][0]).glob('*/manifest.toml'))
    wait_both, wait_on = other_value(manifest.read_text(encoding='utf-8'), 'wait-')
    charge = next((k for k, p in enumerate(features) if p[2]), None)
    choose = ['wait:20', f'library-game:{i}', 'wait:20', f'mod-select:{coop}']
    charge_rom = []
    if charge is not None:
        charge_rom = [f'mod-select:{charge}', 'mod-enable:1']    # its ROM comes from the folder
    match = ['netplay:wait-players=2', 'netplay:wait-rtt=0']
    # 'hint=' waits for the red text beside Play or Ready; 'hint=' alone: Play can be pressed.
    host_script = [*choose, f'mod-option:{wait_both}:{wait_on}', *charge_rom, 'wait:5',
                   f'netplay:host={room}', 'netplay:hint=Waiting_for_another', *match,
                   'netplay:hint=Configure_controls_before_starting', 'netplay:controls', 'netplay:controls-done',
                   'netplay:hint=Waiting_for_Player', 'netplay:hint=', 'netplay:play', 'netplay:wait-start', 'wait:30',
                   *match, 'netplay:hint=Waiting_for_Player', 'netplay:hint=', 'netplay:play',
                   'netplay:wait-start', 'wait:90', 'quit']
    guest_script = [*choose, 'mod-option:checkpoint-respawn:false', *charge_rom, 'wait:120',
                    f'netplay:join={room},0.0.0.0:{port + 1}', 'netplay:wait-players=2',
                    'netplay:hint=Configure_controls_before_readying',
                    'netplay:controls', f'netplay:controls-pad=6,{PAD_Y}', 'netplay:controls-done', 'wait:60',
                    'netplay:ready', 'netplay:wait-start', 'netplay:wait-players=2', 'wait:180',
                    'netplay:ready', 'netplay:wait-start', 'wait:30', 'quit']
    if game == 'mm3':       # a match uses the host's setting; each player keeps their own
        (guest / 'config.ini').write_text('[Game]\nViewMode = 0\nReduceSlowdown = 0\nNoSpriteFlicker = 1\n')
    procs = [start(host, host_script, None), start(guest, guest_script, '0 -\n60 y\n66 -\n120 y\n126 -\n180 y\n')]
    problems, hands_off = [], False
    deadline = time.monotonic() + TIMEOUT
    while any(p.poll() is None for p in procs) and time.monotonic() < deadline:
        if not hands_off and digests(guest)[:1] not in ([], [None]):     # the second match: hands off
            (guest / 'pad.txt').write_text('0 -\n')
            hands_off = True
        if any(p.poll() is not None for p in procs):
            deadline = min(deadline, time.monotonic() + 15)
        time.sleep(0.1)
    for role, p in zip(('host', 'guest'), procs):
        if p.poll() is None:
            p.kill()
            p.wait()
            problems.append(f'{role} did not finish')
        elif p.returncode:
            problems.append(f'{role}: exit {p.returncode}')
    states = digests(host), digests(guest)
    if any(len(s) != 2 or None in s for s in states):
        return problems + [f'the two matches were not both played: {states}']
    if states[0] != states[1]:
        problems.append(f'host and guest were in different states: {states}')
    if states[1][0] == states[1][1]:
        problems.append("the guest's controller did nothing")
    for role, here, mine in (('host', host, {wait_both: wait_on}),
                             ('guest', guest, {'checkpoint-respawn': 'false'})):
        saved = (here / 'mods' / game / 'state.toml').read_text(encoding='utf-8')
        part = saved.split(f'package_id = "{features[coop][0]}"', 1)[1].split('[[', 1)[0]
        values = dict(re.findall(r'^([\w-]+) = "(.*)"', part.split('[feature.values]')[-1], re.M))
        if {k: v for k, v in values.items() if k not in ('id', 'online-input')} != mine:
            problems.append(f"{role}'s saved co-op choices are {values}, not {mine}")
        if charge is not None and (features[charge][2] not in saved or not re.search(
                rf'package_id = "{re.escape(features[charge][0])}"\nid = "{features[charge][1]}"\nenabled = true', saved)):
            problems.append(f"{role}'s charge or its ROM was not saved")
        if Path((here / 'rom.cfg').read_text().strip()) != rom:
            problems.append(f"{role}'s game was not saved")
        config = (here / 'config.ini').read_text(encoding='utf-8')
        if game == 'mm3' and config.count(f'ReduceSlowdown = {int(role == "host")}') != 1:
            problems.append(f"{role}'s slowdown setting was not kept")
        sections = {name: dict(re.findall(r'^(\w+) = (.*)$', body, re.M))
                    for name, body in re.findall(r'^\[(.+?)\]\n((?:[^\[].*\n)*)', config, re.M)}
        online = {k for k in config.split() if re.fullmatch(r'Online\dSource', k)}
        if online != ({'Online2Source'} if role == 'guest' else set()):
            problems.append(f"{role}'s saved online controls: {online}")
        if role == 'guest' and sections.get('Gamepad.Online2', {}).get('start') != 'y':
            problems.append("the guest's online Start button was not saved")
        if sections['Gamepad.Player2'].get('start') != 'start':
            problems.append(f"{role}'s local controls changed")
        log = (here / 'log.txt').read_text(errors='replace')
        for refused in re.findall(r'(?:Launcher script: |\[dbg\] netplay command ref|\[dbg\] unknown).*', log):
            problems.append(f'{role}: {refused}')
    sealed = re.findall(r'NET_PROFILE_SEALED .*?reference=(\S+)', (host / 'log.txt').read_text(errors='replace'))
    if len(set(sealed)) != 1:
        problems.append(f'the two matches ran with different settings: {sealed}')
    if not problems:
        shutil.rmtree(out / game)
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--games', nargs='+', choices=ORDER, default=ORDER)
    ap.add_argument('--jobs', type=int, default=3)
    a = ap.parse_args()
    exe, out = Path(a.exe).resolve(), Path(a.out).resolve()
    with ThreadPoolExecutor(a.jobs) as pool:
        runs = {g: pool.submit(check, exe, out, g, 17800 + 10 * ORDER.index(g)) for g in a.games}
    bad = 0
    for g, run in runs.items():
        problems = run.result()
        bad += bool(problems)
        print(f'{g}: ' + ('; '.join(problems) if problems else 'ok'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
