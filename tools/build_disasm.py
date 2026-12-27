#!/usr/bin/env python3
"""Build a Mega Man disassembly and compare it with our ROM dump.

Plan 3 (plans/plan-03-2026-12-21-disassemblies-and-symbols.md). Everything this
writes is ROM-derived and stays in the disassembly's own build/ folder under
disasm/, which git ignores.

    python tools/build_disasm.py mm1 [mm3 ...]      # or: all

ca65 disassemblies (MM1-MM5): runs the Makefile's assemble and link steps
directly (GNU Make isn't installed), with `ca65 -g` so the label file has
names, and writes build/mmN_built.nes, build/mmN.lbl and build/mmN.dbg.
Where the source includes CHR data cut from the ROM (chr/chr.bin, MM3 and
MM5), it is cut from our dump first, so only PRG is checked against source.

xkas-plus disassembly (MM6): assembles assemble.asm with the xkas-plus we
build from source (disasm/xkas-plus), and exports labels with -e to
build/mm6_labels.asm.

Then compares PRG+CHR (the 16-byte header excluded) with our dump, and
converts the label file to build/symbols.sym with nesrecomp's
build_symbols_from_lbl.py. Next step: tools/import_ram_symbols.py.

Building xkas-plus (once; pinned in upstream.toml), from a Visual Studio
2022 x64 prompt in disasm/xkas-plus. The forced includes stop nall from
undefining `interface` before shlobj.h needs it; no source change:

    cl /nologo /EHsc /O2 /std:c++17 /I. /FIwindows.h /FIshlobj.h ^
       xkas.cpp libxkas/libxkas.cpp /Fe:xkas.exe
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DISASM = ROOT / "disasm"
ROMS = ROOT / "base roms"
CA65 = DISASM / "cc65" / "bin" / "ca65.exe"
LD65 = DISASM / "cc65" / "bin" / "ld65.exe"
XKAS = DISASM / "xkas-plus" / "xkas.exe"
LBL_TO_SYM = ROOT / "nesrecomp" / "tools" / "build_symbols_from_lbl.py"

GAMES = {
    "mm1": ("megaman1-disassembly-ca65", "Mega Man (USA).nes"),
    "mm2": ("megaman2-disassembly-ca65", "Mega Man 2 (USA).nes"),
    "mm3": ("megaman3-disassembly-ca65", "Mega Man 3 (USA).nes"),
    "mm4": ("megaman4-disassembly-ca65", "Mega Man 4 (USA).nes"),
    "mm5": ("megaman5-disassembly-ca65", "Mega Man 5 (USA).nes"),
    "mm6": ("megaman6-disassembly", "Mega Man 6 (USA).nes"),
}


def makefile_vars(text: str) -> dict[str, str]:
    """Simple `NAME = value` assignments, with backslash continuations."""
    text = text.replace("\\\n", " ")
    out: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^([A-Z0-9_]+)\s*[:?]?=\s*(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2).split("#")[0].strip()
    return out


def expand(value: str, env: dict[str, str]) -> str:
    for _ in range(10):
        new = re.sub(r"\$\(([A-Z0-9_]+)\)", lambda m: env.get(m.group(1), ""), value)
        if new == value:
            break
        value = new
    return value


def run(cmd: list[str], cwd: Path) -> None:
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit(f"failed: {' '.join(map(str, cmd))}")


def rom_parts(data: bytes) -> tuple[bytes, bytes]:
    prg = data[4] * 16384
    chr_ = data[5] * 8192
    body = data[16:]
    return body[:prg], body[prg:prg + chr_]


def build_ca65(game: str, src: Path, rom: bytes) -> Path:
    env = makefile_vars((src / "Makefile").read_text(encoding="utf-8"))
    sources = expand(env["ALL_SRCS"], env).split()
    cfg = expand(env.get("CFG", "cfg/nes.cfg"), env)
    build = src / "build"
    build.mkdir(exist_ok=True)

    # CHR cut from the ROM (the Makefiles do `tail -c N rom > chr/chr.bin`).
    chr_asm = src / "src" / "chr.asm"
    if chr_asm.exists() and "chr.bin" in chr_asm.read_text(encoding="utf-8"):
        _, chr_data = rom_parts(rom)
        (src / "chr").mkdir(exist_ok=True)
        (src / "chr" / "chr.bin").write_bytes(chr_data)

    objs = []
    for s in sources:
        obj = build / (s[:-4] + ".o")
        obj.parent.mkdir(parents=True, exist_ok=True)
        run([CA65, "-g", "-I", ".", "-o", obj, s], src)
        objs.append(obj)
    out = build / f"{game}_built.nes"
    run([LD65, "-C", cfg, "-o", out, "-Ln", build / f"{game}.lbl",
         "--dbgfile", build / f"{game}.dbg", *objs], src)
    return out


def build_xkas(game: str, src: Path) -> Path:
    if not XKAS.exists():
        raise SystemExit(f"{XKAS} not built yet")
    build = src / "build"
    build.mkdir(exist_ok=True)
    out = build / f"{game}_built.nes"
    out.unlink(missing_ok=True)
    # xkas writes into the output file; the repo's mmN.nes is only the
    # 16-byte iNES header to start from (README: xkas -o mm6.nes ...).
    header = src / f"{game}.nes"
    if header.exists() and header.stat().st_size == 16:
        shutil.copyfile(header, out)
    # The source is in older xkas syntax, where `;` starts a comment; in
    # xkas-plus `;` separates statements and `//` starts a comment. Assemble
    # a copy with each `;` comment rewritten as `//` (the source has no `;`
    # inside a string).
    work = build / "src"
    work.mkdir(exist_ok=True)
    for asm in src.glob("*.asm"):
        text = asm.read_text(encoding="latin-1")
        (work / asm.name).write_text(text.replace(";", "//"), encoding="latin-1")
    labels = build / f"{game}_labels.asm"
    run([XKAS, "-o", out, "-e", labels, "assemble.asm"], work)
    xkas_labels_to_lbl(labels, build / f"{game}.lbl")
    return out


def xkas_labels_to_lbl(src: Path, out: Path) -> None:
    """xkas-plus's `-e` export (`base $8009; code_298009:`) to the NL label
    format ld65 writes (`al 008009 .code_298009`), so both kinds of
    disassembly go through nesrecomp's build_symbols_from_lbl.py."""
    lines = []
    for line in src.read_text(encoding="latin-1").splitlines():
        m = re.match(r"^base \$([0-9A-Fa-f]{1,4}); ([A-Za-z_][A-Za-z0-9_]*):$", line)
        if m:
            lines.append(f"al 00{int(m.group(1), 16):04X} .{m.group(2)}\n")
    out.write_text("".join(lines), encoding="ascii")


def compare(game: str, built: Path, rom: bytes) -> bool:
    b = built.read_bytes()
    bp, bc = rom_parts(b)
    rp, rc = rom_parts(rom)
    same = bp == rp and bc == rc and len(b) == len(rom)
    print(f"{game}: built {len(b)} bytes, crc32 {zlib.crc32(b):08X}; "
          f"PRG {'match' if bp == rp else 'DIFFER'} ({len(bp)} bytes), "
          f"CHR {'match' if bc == rc else 'DIFFER'} ({len(bc)} bytes); "
          f"header {'same' if b[:16] == rom[:16] else 'differs'}")
    if not same:
        body_b, body_r = b[16:], rom[16:]
        diffs = [i for i in range(min(len(body_b), len(body_r))) if body_b[i] != body_r[i]]
        print(f"  {len(diffs)} differing bytes"
              + (f", first at body offset ${diffs[0]:X}" if diffs else "")
              + (f"; sizes {len(body_b)} vs {len(body_r)}" if len(body_b) != len(body_r) else ""))
    print(f"  PRG+CHR sha1 {hashlib.sha1(b[16:]).hexdigest()}")
    return same


def symbols(game: str, src: Path) -> None:
    """Label file to symbols.sym with nesrecomp's converter (shared nesrecomp
    pinned in upstream.toml). tools/import_ram_symbols.py adds RAM names."""
    r = subprocess.run([sys.executable, str(LBL_TO_SYM), "-v",
                        str(src / "build" / f"{game}.lbl"),
                        str(src / "build" / "symbols.sym"),
                        "--header", f"Mega Man {game[2]} (NES)",
                        "--source", src.name],
                       capture_output=True, text=True, check=True)
    print("  symbols: " + "; ".join(r.stderr.strip().splitlines()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("games", nargs="+", help="mm1 .. mm6, or all")
    args = ap.parse_args()
    games = list(GAMES) if args.games == ["all"] else args.games
    ok = True
    for game in games:
        folder, rom_name = GAMES[game]
        src = DISASM / folder
        rom = (ROMS / rom_name).read_bytes()
        built = build_xkas(game, src) if game == "mm6" else build_ca65(game, src, rom)
        ok &= compare(game, built, rom)
        symbols(game, src)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
