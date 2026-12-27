#!/usr/bin/env python3
"""Add RAM names from a Mega Man disassembly to its symbols.sym.

Plan 3 (plans/plan-03-2026-12-21-disassemblies-and-symbols.md), goal 3. The label
file ld65 writes carries few RAM names, because the disassemblies declare
most RAM as constant equates (`ent_status = $0300`), not labels. This reads
those equates and adds the ones that name RAM ($0000-$07FF) to the
`symbols.sym` that tools/build_disasm.py and nesrecomp's
build_symbols_from_lbl.py produced, in a generated block like nesrecomp's
tools/ingest_smbdis.py writes for Super Mario Bros.

    python tools/import_ram_symbols.py mm1 [mm2 ...]     # or: all

Everything stays in the disassembly's build/ folder under disasm/ (ignored
by git). Output is names and addresses only.

Per-source rules:

- Equates are `Name = $X` or `Name := $X` at column 0, in include/*.inc and
  src/**/*.asm (ca65), or `define Name $X` (xkas, MM6).
- `:=` makes a label, so MM4's and MM5's RAM names already reach the label
  file; they are kept, and their duplicates here are skipped.
- `Name = $33` looks the same for RAM at $0033 and for the value $33 (MM5's
  constants.inc mixes both). As in ingest_smbdis.py, use decides: a bare
  instruction operand is an address; a name anywhere after `#` (as in
  `#BTN_A|BTN_UP`) or in a .byte entry is a value.
  Values are left out; this file is for RAM.
- A `:=` constant (MM4 declares BTN_A := $80) also reaches the label file,
  where the converter calls it RAM; it is removed there.
- Unused names take the kind of used names with the same prefix in their
  file (STAGE_, BTN_), or RAM if declared as a `:=` label; otherwise they count as RAM only if declared in
  ram.inc, zeropage.inc or vars.asm.
- Auto-generated names (`L00B0`, `L1004`) carry no meaning. The ones the
  label converter wrote below $8000 (and tagged `ram`) are removed, so a real
  name can take the address.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DISASM = ROOT / "disasm"
GAMES = {
    "mm1": "megaman1-disassembly-ca65",
    "mm2": "megaman2-disassembly-ca65",
    "mm3": "megaman3-disassembly-ca65",
    "mm4": "megaman4-disassembly-ca65",
    "mm5": "megaman5-disassembly-ca65",
    "mm6": "megaman6-disassembly",
}
RAM_END = 0x0800
BEGIN = "# --- BEGIN imported RAM symbols (MMMulti tools/import_ram_symbols.py) ---"
END = "# --- END imported RAM symbols ---"

CA65_EQU = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:?=\s*\$([0-9A-Fa-f]{1,4})\s*(?:;.*)?$")
XKAS_EQU = re.compile(r"^define\s+([A-Za-z_][A-Za-z0-9_]*)\s+\$([0-9A-Fa-f]{1,4})\s*(?:;.*)?$")
RAM_FILES = {"ram.inc", "zeropage.inc", "vars.asm"}
AUTO = re.compile(r"^L[0-9A-Fa-f]{4}$")
DATA = re.compile(r"^\s*(?:[A-Za-z_@][A-Za-z0-9_]*:)?\s*\.(byte|word|dbyt|addr|lobytes|hibytes|db|dw)\b", re.I)
WORD = re.compile(r"(#[<>]?)?(?<![A-Za-z0-9_.@])([A-Za-z_][A-Za-z0-9_]*)")


def sources(src: Path) -> list[Path]:
    files = sorted((src / "include").glob("*.inc")) + sorted((src / "src").rglob("*.asm"))
    return files or sorted(src.glob("*.asm"))


def parse(files: list[Path]):
    """Equates below RAM_END: [(addr, name, file, line)]."""
    out = []
    for f in files:
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = CA65_EQU.match(line) or XKAS_EQU.match(line)
            if m:
                addr = int(m.group(2), 16)
                if addr < RAM_END and not AUTO.match(m.group(1)):
                    out.append((addr, m.group(1), f, i, ":=" in line.split(";", 1)[0]))
    return out


def classify(files: list[Path], equates) -> tuple[dict[str, str], dict[str, int]]:
    names = {n for _, n, *_ in equates}
    decl = {(f, i) for _, _, f, i, _ in equates}
    addr = defaultdict(int)
    value = defaultdict(int)
    for f in files:
        for i, raw in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if (f, i) in decl:
                continue
            line = raw.split(";", 1)[0].split("//", 1)[0]
            is_data = bool(DATA.match(line))
            # Everything after `#` is one immediate expression (`#BTN_A|BTN_UP`).
            hash_at = line.find("#")
            for m in WORD.finditer(line):
                n = m.group(2)
                if n not in names:
                    continue
                if is_data or (hash_at >= 0 and m.start(2) > hash_at):
                    value[n] += 1
                else:
                    addr[n] += 1
    kind = {}
    for n in names:
        if addr[n]:
            kind[n] = "ram"
        elif value[n]:
            kind[n] = "value"
        else:
            kind[n] = "unused"
    # Unreferenced names: same prefix (STAGE_, BTN_) as used names in their
    # file, else RAM only if declared in a RAM file. Otherwise left out.
    labels = {e[1] for e in equates if e[4]}
    by_file = defaultdict(list)
    for _, n, f, *_ in equates:
        by_file[f].append(n)
    for f, rows in by_file.items():
        for n in rows:
            if kind[n] != "unused":
                continue
            prefix = n.split("_", 1)[0] + "_"
            same = [kind[x] for x in rows if "_" in n and x.startswith(prefix)
                    and kind[x] in ("ram", "value")]
            if n in labels:
                kind[n] = "ram"  # an unused `:=` label (MM5's NO_RESPAWN_BUF)
            elif same:
                kind[n] = max(set(same), key=same.count)
            elif f.name in RAM_FILES:
                kind[n] = "ram"
            else:
                kind[n] = "value"
    refs = {n: addr[n] + value[n] for n in names}
    return kind, refs


def strip_block(text: str) -> list[str]:
    out, inside = [], False
    for line in text.splitlines():
        if line.strip() == BEGIN:
            inside = True
        elif line.strip() == END:
            inside = False
        elif not inside:
            out.append(line)
    return out


def run(game: str, dry_run: bool) -> None:
    src = DISASM / GAMES[game]
    sym = src / "build" / "symbols.sym"
    if not sym.exists():
        raise SystemExit(f"{sym} missing: run tools/build_disasm.py and "
                         "build_symbols_from_lbl.py first")
    files = sources(src)
    equates = parse(files)
    kind, refs = classify(files, equates)

    kept, removed_auto, removed_values, claimed = [], 0, 0, set()
    for line in strip_block(sym.read_text(encoding="utf-8")):
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            try:
                a = int(parts[0], 16)
            except ValueError:
                a = None
            if a is not None and a < 0x8000 and AUTO.match(parts[1]):
                removed_auto += 1  # meaningless anywhere below ROM
                continue
            if a is not None and a < RAM_END:
                if kind.get(parts[1], "ram") != "ram":
                    removed_values += 1  # a `:=` constant (MM4's BTN_A)
                    continue
                claimed.add(a)
        kept.append(line)

    by_addr = defaultdict(set)
    values = set()
    for a, n, *_ in equates:
        if kind[n] == "ram":
            by_addr[a].add(n)
        else:
            values.add(n)
    rows, skipped = [], 0
    for a in sorted(by_addr):
        if a in claimed:
            skipped += 1
            continue
        names = sorted(by_addr[a], key=lambda n: (-refs[n], n))
        rows += [f"{a:04X} {n} ram" for n in names]

    block = [
        "", BEGIN,
        f"# RAM equates from {GAMES[game]}, names and addresses only.",
        "# Regenerate with: python tools/import_ram_symbols.py " + game,
        "# Several names on one address are aliases; the first is the one",
        "# the disassembly uses most. Do not hand-edit inside this block.",
        "", *rows, "", END, "",
    ]
    while kept and not kept[-1].strip():
        kept.pop()
    print(f"{game}: {len(equates)} RAM-range equates ({len(values)} values left out); "
          f"added {len(rows)} names on {len({r[:4] for r in rows})} addresses; "
          f"{skipped} addresses already named by labels; "
          f"{removed_auto} auto names and {removed_values} constants removed; "
          f"RAM addresses named in total {len(claimed) + len({r[:4] for r in rows})}")
    if not dry_run:
        sym.write_text("\n".join(kept + block), encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("games", nargs="+", help="mm1 .. mm6, or all")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    for game in (list(GAMES) if args.games == ["all"] else args.games):
        run(game, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
