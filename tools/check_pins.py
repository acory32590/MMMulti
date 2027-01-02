"""Check local upstream clones against upstream.toml.

usage: python tools/check_pins.py

For each pinned repo whose clone exists, reports whether it is at the pinned
commit, whether its own submodule pins match, and whether its local changes
are exactly our patches, applied in order. A submodule with a pinned patch is
checked the same way.
Read-only: it never changes a clone. Exits 1 if anything differs.
"""
import pathlib
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git(path, *args):
    r = subprocess.run(['git', '-c', 'safe.directory=*', '-C', str(path), *args],
                       capture_output=True, text=True)
    return r.returncode, r.stdout.rstrip('\n')


def lf(data):
    return data.replace(b'\r\n', b'\n')


def patch_problems(path, patch_names, ignore=()):
    """Problems if the changes in `path` are not exactly these patches.

    Rebuilds every patched file from the pinned commit in a temporary folder,
    then compares it with the clone, so patches may touch the same files or add
    new ones. Line endings are ignored: they depend on the clone's git settings.
    """
    patched = set()
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / 'tree').mkdir()
        for name in patch_names:
            text = lf((ROOT / name).read_bytes())
            files = {line.split(' b/', 1)[1] for line in text.decode('utf-8').splitlines()
                     if line.startswith('diff --git ')}
            for file in files - patched:
                show = subprocess.run(['git', '-c', 'safe.directory=*', '-C', str(path), 'show', f'HEAD:{file}'],
                                      capture_output=True)
                if show.returncode == 0:      # else the patch adds it
                    target = tmp / 'tree' / file
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(lf(show.stdout))
            patched |= files
            (tmp / 'patch').write_bytes(text)
            code, _ = git(tmp / 'tree', 'apply', '--whitespace=nowarn', str(tmp / 'patch'))
            if code:
                return [f'{name} does not apply to the pinned commit']
        for file in sorted(patched):
            want, have = tmp / 'tree' / file, path / file
            if want.exists() != have.exists() or (want.exists() and lf(want.read_bytes()) != lf(have.read_bytes())):
                problems.append(f'{file} differs from {" + ".join(patch_names)}')
    _, changed = git(path, 'status', '--porcelain', '--untracked-files=no', '--ignore-submodules=none')
    extra = {line[3:] for line in changed.splitlines()} - patched - set(ignore)
    if extra:
        problems.append(f'changes outside our patches: {", ".join(sorted(extra))}')
    return problems


def check_submodule(path, sub, want, patch_name):
    sub_path = path / sub
    problems = []
    _, head = git(sub_path, 'rev-parse', 'HEAD')
    if head != want:
        problems.append(f'submodule {sub} checked out at {head[:12]}, pinned {want[:12]}')
    problems += [f'submodule {sub}: {p}' for p in patch_problems(sub_path, [patch_name])]
    return problems


def check(name, pin):
    path = ROOT / pin['path']
    if not path.exists():
        return [f'{name}: no clone at {pin["path"]} (skipped)'], True
    problems = []
    sub_patches = pin.get('submodule_patches', {})
    _, head = git(path, 'rev-parse', 'HEAD')
    if head != pin['commit']:
        problems.append(f'at {head[:12]}, pinned {pin["commit"][:12]}')
    _, tree = git(path, 'ls-tree', '-r', pin['commit'])
    links = {line.split('\t')[1]: line.split()[2] for line in tree.splitlines() if line.split()[1] == 'commit'}
    for sub, want in pin.get('submodules', {}).items():
        if links.get(sub) != want:
            problems.append(f'submodule {sub} is {links.get(sub, "missing")[:12]}, pinned {want[:12]}')
    for sub, patch_name in sub_patches.items():
        problems += check_submodule(path, sub, pin['submodules'][sub], patch_name)
    # a submodule with its own pinned patch shows as modified here; it was checked above
    patches = pin.get('patches', [pin['patch']] if 'patch' in pin else [])
    problems += patch_problems(path, patches, ignore=sub_patches)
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
