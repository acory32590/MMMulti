"""Check local upstream clones against upstream.toml.

usage: python tools/check_pins.py

For each pinned repo whose clone exists, reports whether it is at the pinned
commit, whether its own submodule pins match, and whether its local changes
are exactly our patch. Read-only: it never changes a clone. Exits 1 if
anything differs.
"""
import pathlib
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git(path, *args):
    r = subprocess.run(['git', '-c', 'safe.directory=*', '-C', str(path), *args],
                       capture_output=True, text=True)
    return r.returncode, r.stdout.rstrip('\n')


def check(name, pin):
    path = ROOT / pin['path']
    if not path.exists():
        return [f'{name}: no clone at {pin["path"]} (skipped)'], True
    problems = []
    _, head = git(path, 'rev-parse', 'HEAD')
    if head != pin['commit']:
        problems.append(f'at {head[:12]}, pinned {pin["commit"][:12]}')
    _, tree = git(path, 'ls-tree', pin['commit'])
    links = {line.split('\t')[1]: line.split()[2] for line in tree.splitlines() if line.split()[1] == 'commit'}
    for sub, want in pin.get('submodules', {}).items():
        if links.get(sub) != want:
            problems.append(f'submodule {sub} is {links.get(sub, "missing")[:12]}, pinned {want[:12]}')
    _, changed = git(path, 'status', '--porcelain', '--untracked-files=no', '--ignore-submodules=none')
    if 'patch' in pin:
        patch = ROOT / pin['patch']
        code, _ = git(path, 'apply', '--reverse', '--check', str(patch))
        patched = {line.split(' b/', 1)[1] for line in patch.read_text(encoding='utf-8').splitlines()
                   if line.startswith('diff --git ')}
        extra = {line[3:] for line in changed.splitlines()} - patched
        if code:
            problems.append(f'{pin["patch"]} is not applied as committed')
        if extra:
            problems.append(f'changes outside the patch: {", ".join(sorted(extra))}')
    elif changed:
        problems.append(f'{len(changed.splitlines())} modified files and no patch pinned')
    if problems:
        return [f'{name}: ' + '; '.join(problems)], False
    return [f'{name}: ok'], True


def main():
    pins = tomllib.loads((ROOT / 'upstream.toml').read_text(encoding='utf-8'))
    ok = True
    for group in ('ports', 'tools'):
        for name, pin in pins.get(group, {}).items():
            lines, good = check(name, pin)
            ok &= good
            print('\n'.join(lines))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
