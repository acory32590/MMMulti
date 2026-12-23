"""Run an upstream port's own automated checks headless, and compare two runs.

usage:
  python tools/port_checks.py run --game mm4 --exe PATH --out DIR [--jobs N] [--only NAME ...]
  python tools/port_checks.py compare DIR_A DIR_B

`run` finds the port's checks and runs each one, writing DIR/<check>/ and
DIR/results.json:
- route ports (MM2-MM6): every tests/routes/*.route or *.input, through the
  port's tools/qa_route.py (MM2's copy where a port has none; the three copies
  differ only in defaults, and --exe/--rom are passed explicitly). qa_route
  runs the route natively and again interpreter-only and compares every frame.
  Extra game flags come from a README command for that route when one exists,
  else `--coop on` for routes named coop*, else none.
- script ports (MM1): every tests/<area>/*.py that takes --rom/--exe/--out.
  Each script asserts its own result; exit 0 is a pass.
- every port: a `boot` check that plays a fixed boot input and records a
  hash of every frame.
Route and boot checks also write miss.txt, the ROM addresses that ran in the
interpreter (the host's --miss-log); tools/cycle_seeds.py merges them.

The combined program (docs/building.md) works too: pass its MMMulti.exe. The
port's scripts expect one game's mods beside the program, so for them `run`
copies the program with only that game's mods to DIR/_program/.

`compare` reports, for each check both runs have, whether the results match
and the first frame whose hash differs (every *.hash file in the check's
folder). Read-only apart from DIR.

ROMs come from `base roms/` and never leave this PC; DIR holds ROM-derived
output and must stay out of git.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTS = ROOT / 'ports'
ROMS = ROOT / 'base roms'
GAMES = {
    'mm1': ('MegaMan1NESRecomp', 'Mega Man (USA).nes'),
    'mm2': ('MegaMan2NESRecomp', 'Mega Man 2 (USA).nes'),
    'mm3': ('Megaman3NESRecomp', 'Mega Man 3 (USA).nes'),
    'mm4': ('MegaMan4NESRecomp', 'Mega Man 4 (USA).nes'),
    'mm5': ('MegaMan5NESRecomp', 'Mega Man 5 (USA).nes'),
    'mm6': ('MegaMan6NESRecomp', 'Mega Man 6 (USA).nes'),
}
# The fixed boot input: power on, press Start twice, walk right (as the ports' own boot routes do).
BOOT = ['0 -', '300 START', '305 -', '600 START', '605 -', '900 START', '905 -', '1200 RIGHT', '1500 RIGHT+A',
        '1520 RIGHT', '1800 -']
BOOT_FRAMES = 2000
PY = sys.executable
TIMEOUT = 1800


def env():
    return dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', NESRECOMP_REPLAY_RECORD='0')


def documented_commands(port):
    """README/doc qa_route commands: route file name -> (frames or None, extra args)."""
    found = {}
    docs = [port / 'README.md'] + sorted(port.glob('docs/*.md')) + sorted(port.glob('tests/*.md'))
    for doc in docs:
        for line in doc.read_text(encoding='utf-8', errors='replace').splitlines():
            m = re.search(r'qa_route\.py\s+tests/routes/(\S+)', line)
            if not m:
                continue
            frames = re.search(r'--frames\s+(\d+)', line)
            extra = re.findall(r'--extra=(\S+)', line)
            found.setdefault(m.group(1), (int(frames.group(1)) if frames else None, extra))
    return found


def route_checks(port):
    runner = port / 'tools' / 'qa_route.py'
    if not runner.exists():
        runner = PORTS / 'MegaMan2NESRecomp' / 'tools' / 'qa_route.py'
    docs = documented_commands(port)
    checks = []
    routes = sorted(list(port.glob('tests/routes/*.route')) + list(port.glob('tests/routes/*.input')))
    for route in routes:
        frames, extra = docs.get(route.name, (None, None))
        source = 'README'
        if extra is None:
            extra, source = (['--coop', 'on'], 'name') if route.stem.lower().startswith('coop') else ([], 'none')
        checks.append({'name': route.stem, 'kind': 'route', 'route': str(route), 'runner': str(runner),
                       'frames': frames, 'extra': extra, 'flags_from': source})
    return checks


# Script arguments the tool can fill: name -> value builder (folder is the check's output folder).
KNOWN_ARGS = {
    'rom': lambda ctx: ctx['rom'],
    'exe': lambda ctx: ctx['exe'],
    'out': lambda ctx: ctx['folder'] / 'out',
    'donor': lambda ctx: ROMS / 'Mega Man 4 (USA).nes',
    'mm4': lambda ctx: ROMS / 'Mega Man 4 (USA).nes',
    'mm4-donor': lambda ctx: ROMS / 'Mega Man 4 (USA).nes',
    # a second build to compare against: the port's own player build (same source, no event ring)
    'baseline': lambda ctx: next((ctx['port'] / 'build').glob('*Recomp.exe')),
}


def script_usage(script):
    """Required options of a script from its --help: [(name, choices or None)], and its description."""
    r = subprocess.run([PY, str(script), '--help'], capture_output=True, text=True, env=env(), timeout=120,
                       cwd=str(script.parent))
    text = r.stdout
    usage = text.split('\n\n', 1)[0]
    required = []
    # required options appear outside [...] in the usage line
    depth, plain = 0, ''
    for ch in usage:
        depth += ch == '['
        if depth == 0:
            plain += ch
        depth -= ch == ']'
    for m in re.finditer(r'--([\w-]+)(?:\s+(\{[^}]*\}|[A-Z_][A-Z0-9_]*))?', plain):
        choices = m.group(2)[1:-1].split(',') if m.group(2) and m.group(2).startswith('{') else None
        required.append((m.group(1), choices))
    # optional options the tool knows, only where the usage shows they take a value (not on/off flags)
    optional = [m.group(1) for m in re.finditer(r'--([\w-]+)\s+[A-Z_][A-Z0-9_]*', usage) if m.group(1) in KNOWN_ARGS]
    return required, optional, text, r.returncode


def script_checks(port):
    checks = []
    for script in sorted(port.glob('tests/*/*.py')):
        text = script.read_text(encoding='utf-8', errors='replace')
        if 'argparse' not in text:
            continue  # a helper module
        required, optional, help_text, rc = script_usage(script)
        base = f'{script.parent.name}-{script.stem}'
        check = {'name': base, 'kind': 'script', 'script': str(script), 'extra': [], 'flags_from': 'help'}
        build = re.search(r'requires\s+([A-Z0-9_]+)=ON\s+build', help_text.replace('\n', ' '))
        unknown = [n for n, c in required if n not in KNOWN_ARGS and not c]
        if rc != 0 or not required:
            check.update(skip='no usable --help')
        elif build:
            check.update(skip=f'needs a test build with {build.group(1)}=ON')
        elif unknown:
            check.update(skip='needs arguments the tool cannot fill: ' + ', '.join('--' + n for n in unknown))
        check['args'] = list(dict.fromkeys([n for n, c in required if n in KNOWN_ARGS] + optional))
        variants = [(n, c) for n, c in required if c]
        if variants and 'skip' not in check:
            name, choices = variants[0]
            for choice in choices:
                checks.append(dict(check, name=f'{base}-{choice}', extra=[f'--{name}', choice]))
        else:
            checks.append(check)
    return checks


def run_check(check, exe, rom, out):
    folder = out / check['name']
    folder.mkdir(parents=True, exist_ok=True)
    start = time.time()
    result = {k: check[k] for k in ('name', 'kind', 'extra', 'flags_from')}
    try:
        if check['kind'] == 'route':
            cmd = [PY, check['runner'], check['route'], '--exe', str(exe), '--rom', str(rom), '--out', str(folder)]
            if check['frames']:
                cmd += ['--frames', str(check['frames'])]
            cmd += [f'--extra={e}' for e in check['extra']]
            r = subprocess.run(cmd, capture_output=True, text=True, env=env(), timeout=TIMEOUT)
            result['exit'] = r.returncode
            summary = folder / 'summary.json'
            if summary.exists():
                s = json.loads(summary.read_text())
                for k in ('result', 'frames', 'native_pct', 'interpreted_rom_cycles', 'first_divergence',
                          'rom_miss_lines'):
                    result[k] = s.get(k)
            else:
                result['result'] = 'no summary'
                result['error'] = (r.stdout + r.stderr)[-800:]
        elif check['kind'] == 'script' and check.get('skip'):
            result['result'] = 'SKIPPED'
            result['error'] = check['skip']
        elif check['kind'] == 'script':
            ctx = {'rom': rom, 'exe': exe, 'folder': folder, 'port': Path(check['script']).parents[2]}
            cmd = [PY, check['script']]
            for name in check['args']:
                cmd += [f'--{name}', str(KNOWN_ARGS[name](ctx))]
            cmd += check['extra']
            r = subprocess.run(cmd, capture_output=True, text=True, env=env(), timeout=TIMEOUT,
                               cwd=str(Path(check['script']).parent))
            result['exit'] = r.returncode
            result['result'] = 'pass' if r.returncode == 0 else 'FAIL'
            (folder / 'script.log').write_text(r.stdout + r.stderr, encoding='utf-8')
            if r.returncode:
                result['error'] = (r.stdout + r.stderr)[-800:]
        else:  # boot
            (folder / 'input.txt').write_text('\n'.join(BOOT) + '\n')
            (folder / 'miss.txt').unlink(missing_ok=True)  # --miss-log merges into an existing file
            cmd = [str(exe), str(rom), '--frames', str(BOOT_FRAMES), '--input', str(folder / 'input.txt'), '--no-save',
                   '--hash-out', str(folder / 'native.hash'), '--screenshot', str(folder / 's.png'),
                   '--shot-every', '400', '--miss-log', str(folder / 'miss.txt')]
            r = subprocess.run(cmd, capture_output=True, text=True, env=env(), timeout=TIMEOUT)
            (folder / 'native.log').write_text(r.stdout + r.stderr, encoding='utf-8')
            result['exit'] = r.returncode
            m = re.search(r'native_cycles=(\d+) \(([\d.]+)%\)', r.stdout + r.stderr)
            result['native_pct'] = float(m.group(2)) if m else None
            rows = (folder / 'native.hash').read_text().splitlines() if (folder / 'native.hash').exists() else []
            result['frames'] = len(rows)
            result['result'] = 'ran' if r.returncode == 0 and rows else 'FAIL'
            if r.returncode:
                result['error'] = (r.stdout + r.stderr)[-800:]
    except subprocess.TimeoutExpired:
        result['result'] = 'TIMEOUT'
    except OSError as e:
        result['result'] = 'ERROR'
        result['error'] = str(e)
    result['seconds'] = round(time.time() - start, 1)
    return result


def one_game_copy(exe, game, out):
    """The combined program with just this game's mods, laid out as the port's own build is."""
    own = exe.parent / 'mods' / game
    if not own.is_dir():
        return exe
    folder = out / '_program'
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for f in [exe, *exe.parent.glob('*.dll')]:
        shutil.copy2(f, folder)
    shutil.copytree(own, folder / 'mods')
    return folder / exe.name


def cmd_run(a):
    name, romfile = GAMES[a.game]
    port = PORTS / name
    rom = ROMS / romfile
    exe = Path(a.exe).resolve()
    if not exe.exists():
        raise SystemExit(f'no executable at {exe}')
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    checks = [{'name': 'boot', 'kind': 'boot', 'extra': [], 'flags_from': 'none'}]
    checks += route_checks(port) + script_checks(port)
    if a.only:
        checks = [c for c in checks if c['name'] in a.only]
    script_exe = one_game_copy(exe, a.game, out) if any(c['kind'] == 'script' for c in checks) else exe
    with ThreadPoolExecutor(a.jobs) as pool:
        results = list(pool.map(lambda c: run_check(c, script_exe if c['kind'] == 'script' else exe, rom, out), checks))
    report = {'game': a.game, 'exe': str(exe), 'checks': results}
    (out / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
    for r in results:
        print(f"{r['name']:40} {str(r.get('result')):18} native={r.get('native_pct')} "
              f"div={r.get('first_divergence')} {r['seconds']}s flags={' '.join(r['extra'])}")
    bad = [r for r in results if r.get('result') not in ('parity', 'pass', 'ran', 'native only')]
    print(f'{len(results)} checks, {len(results) - len(bad)} passed, {len(bad)} not passed')
    return 0


def load_hashes(p):
    rows = {}
    for line in p.read_text().splitlines():
        parts = line.split(' ', 1)
        if len(parts) == 2 and parts[0].isdigit():
            rows[int(parts[0])] = parts[1]
    return rows


def cmd_compare(a):
    A, B = Path(a.a), Path(a.b)
    ra = {r['name']: r for r in json.loads((A / 'results.json').read_text())['checks']}
    rb = {r['name']: r for r in json.loads((B / 'results.json').read_text())['checks']}
    differ = 0
    for name in sorted(set(ra) & set(rb)):
        notes = []
        if ra[name].get('result') != rb[name].get('result'):
            notes.append(f"result {ra[name].get('result')} -> {rb[name].get('result')}")
        for ha in sorted((A / name).glob('*.hash')):
            if ha.name == 'native.prev.hash':
                continue
            hb = B / name / ha.name
            if not hb.exists():
                notes.append(f'{ha.name} missing in B')
                continue
            x, y = load_hashes(ha), load_hashes(hb)
            first = next((f for f in sorted(set(x) | set(y)) if x.get(f) != y.get(f)), None)
            if first is not None:
                notes.append(f'{ha.name} differs from frame {first} ({len(x)} vs {len(y)} frames)')
        differ += bool(notes)
        print(f"{name:40} {'SAME' if not notes else 'DIFF: ' + '; '.join(notes)}")
    only = sorted(set(ra) ^ set(rb))
    if only:
        print('only in one run:', ', '.join(only))
    print(f'{len(set(ra) & set(rb))} compared, {differ} differ')
    return 1 if differ else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='command', required=True)
    r = sub.add_parser('run')
    r.add_argument('--game', choices=sorted(GAMES), required=True)
    r.add_argument('--exe', required=True)
    r.add_argument('--out', required=True)
    r.add_argument('--jobs', type=int, default=4)
    r.add_argument('--only', nargs='*')
    c = sub.add_parser('compare')
    c.add_argument('a')
    c.add_argument('b')
    a = ap.parse_args()
    return cmd_run(a) if a.command == 'run' else cmd_compare(a)


if __name__ == '__main__':
    sys.exit(main())
