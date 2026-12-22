# 2026-12-21 — Disassemblies and symbols for MM1 and MM3–MM6

**Status:** Approved, 2026-12-21. Updated 2026-12-22 after a review of the
sources (see "Review, 2026-12-22").

Moved here from `plans/2026-12-15-upstream-survey.md`: task 4 (disassembly
ROM identity for the other five games) and task 5's open gap (RAM symbols).
It can run alongside plan 4. Plan 5 depends on it.

## Goals

1. **Verify each disassembly against our ROM.** For MM1 and MM3–MM6, build
   the disassembly and confirm its PRG+CHR data is byte-identical to our dump
   (DESIGN.md section 2), as was done for MM2.
2. **Generate `symbols.sym` ourselves** for each game, recording label and
   collision counts. For the ca65 disassemblies: `ld65 -Ln` and nesrecomp's
   `build_symbols_from_lbl.py`. For MM6, which only has an xkas-plus
   disassembly: xkas-plus's label export (`-e`) and a small converter of our
   own.
3. **Close the RAM-symbol gap.** The label file carries only a few RAM names
   (4 for MM2), because RAM names are constant equates. Write an importer,
   `tools/import_ram_symbols.py`, that reads the disassemblies' equate files
   (MM2: `include/ram.inc` and `include/zeropage.inc`, 215 names), like
   nesrecomp's `tools/ingest_smbdis.py` does for Super Mario Bros. Where a
   file mixes RAM names with other constants (MM5), keep only names whose
   value is a RAM address (`$0000`–`$07FF`).
4. **Compare with the ports' own symbols.** Of the six ports, only MM3 ships
   a `symbols.sym` (from refreshing-lemonade, named by `symbol_file` in its
   `game.toml`); the others name RAM addresses in their own source. List where
   ours and theirs disagree, so plan 5 knows which to trust.

## Non-goals

- Committing any disassembly output. Built ROMs, label files and
  `symbols.sym` are ROM-derived and stay in `disasm/`.
- Changing how the ports use symbols (plan 5).

## Sources

From DESIGN.md section 3, Disassembly sources:

| Game | Primary: plasticsmoke, ca65, MIT | Fallback: refreshing-lemonade, no license |
|------|----------------------------------|-------------------------------------------|
| MM1 | megaman1-disassembly-ca65 | — |
| MM3 | megaman3-disassembly-ca65 | megaman3-disassembly |
| MM4 | megaman4-disassembly-ca65 | megaman4-disassembly |
| MM5 | megaman5-disassembly-ca65 | megaman5-disassembly |
| MM6 | — | megaman6-disassembly (the only source) |

The plasticsmoke disassemblies use ca65. The refreshing-lemonade ones use
**xkas-plus**, an assembler that writes the ROM straight from the source
(`xkas -o mm6.nes assemble.asm`). Their repos include a prebuilt `xkas.exe`
with no license; we don't run it. Instead we build xkas-plus from its own
source, which is public domain:

| Tool | Repo | License | Use |
|------|------|---------|-----|
| xkas-plus | `devinacker/xkas-plus` (last change 2018) | Public domain | Assemble MM6, and the MM3–MM5 fallbacks if needed; export labels with `-e` |

## Approach

1. **Clone and pin.** Clone each disassembly into `disasm/` and pin its commit
   in `upstream.toml`. State on 2026-12-22: MM1 and MM5 (ca65) are cloned but
   not pinned yet; MM3 and MM4 (ca65) and MM6 (refreshing-lemonade) still need
   cloning. Clone the MM3–MM5 fallbacks only if the primary doesn't match.
2. **Build xkas-plus** from `devinacker/xkas-plus` into `disasm/xkas-plus`,
   pinned in `upstream.toml` like cc65. It is C++ with a GNU Makefile; no GCC
   is installed here, so build it with Visual Studio 2022's compiler (already
   used for the ports), running the Makefile's steps directly.
3. **Assemble.** ca65 sources with the cc65 already built here
   (`disasm/cc65`), running the Makefile's steps directly (GNU Make isn't
   installed); use `ca65 -g`, or the label file is empty. MM6 with xkas-plus,
   adding `-e` to export its labels.
4. Compare the built PRG+CHR with our dump, ignoring the 16-byte header. Our
   MM4 dump is the original USA release, not Rev 1 (DESIGN.md section 2); if
   the MM4 disassembly builds Rev 1, try its fallback.
5. **Convert the labels.** ca65: `build_symbols_from_lbl.py`. MM6: a converter
   from xkas-plus's export to `symbols.sym`, in MMMulti's `tools/` (open
   question 4). Record total labels, unique symbols and address collisions.
6. Write the RAM importer as `tools/import_ram_symbols.py` in MMMulti, run it
   for all six games (MM2 included), and record how many RAM names each
   gains. Per-source rules: MM1 and MM2 have `ram.inc` and `zeropage.inc`;
   MM5 has no `ram.inc`, and its RAM names sit in `zeropage.inc` and
   `constants.inc` among other constants; MM6 has `vars.asm` (xkas syntax).
7. Diff our symbols against MM3's `symbols.sym`, and spot-check the RAM
   addresses the other ports name in their source. MM3's file is small (258
   lines, picked by hand from refreshing-lemonade), so this is a spot check,
   not a full comparison.

## Open questions

1. **refreshing-lemonade (no license).** MM6 has no other source, and the
   MM3 port's symbols came from it. Options:
   - A. Use it locally only, to build and generate symbols. Nothing from it
     is committed or shipped.
   - B. Don't use it until its author grants permission (requested earlier;
     no answer recorded). MM6 then has no verified disassembly.
   *Recommendation:* A. The output stays local like all ROM-derived data, and
   DESIGN.md already credits it. *Developer answer (2026-12-21):* A. Use it
   locally, with nothing from it committed.
2. **Cloning.** May I clone the five disassembly repositories? *Developer
   answer (2026-12-21):* yes.
3. **Where the importer lives.** MMMulti's `tools/` (its own code, under its
   license) or a patch to nesrecomp? *Recommendation:* MMMulti's `tools/`; it
   is Mega Man-specific. *Developer answer (2026-12-22):* `tools/`.
4. **How to assemble the refreshing-lemonade sources.** They need xkas-plus.
   Option A: run the `xkas.exe` included in each repo (no license, a binary
   we can't inspect). Option B: build xkas-plus from its public-domain
   source. *Recommendation:* B. *Developer answer (2026-12-22):* B, build it
   from source. The MM6 label converter goes in `tools/` too.

## Review, 2026-12-22

Before starting, the sources were checked again. What changed in the plan:

- **MM6 can't use the ca65 steps.** Its only disassembly is in xkas-plus
  syntax, so it gets its own assembler (built from source, open question 4)
  and its own label converter. plasticsmoke still has no MM6 disassembly
  (checked 2026-12-22).
- **Clone and pin state** recorded in Approach step 1.
- **MM5's equates** confirmed the "formats differ" risk: no `ram.inc`, and RAM
  names mixed with other constants. The importer filters by address.
- **MM4 revision** spelled out in Approach step 4.
- **MM3's `symbols.sym`** is small, so goal 4 is a spot check for MM3.
- **Open question 3** answered.

## Affected games

MM1 and MM3–MM6 for disassemblies and symbols; all six for the RAM importer.

## Testing

- A byte comparison of each built ROM with our dump (hash of PRG+CHR).
- Converter output counts per game.
- The importer checked by hand on a sample of addresses per game against the
  disassembly source.

## Risks

- **A disassembly doesn't match our dump** (another revision, or an
  incomplete disassembly). Record it, and use the fallback if it has one.
- **Equate formats differ between disassemblies.** Confirmed for MM5 and MM6;
  the importer has per-source rules and filters by address.
- **xkas-plus doesn't build with Visual Studio** without changes (it was
  written for GCC). Keep any fixes small and record them as a patch in
  `patches/xkas-plus/`; if that fails, ask before installing a GCC toolchain.
- **xkas-plus's label export misses some labels** (for example local or
  anonymous ones). Record the counts; MM6's RAM names come from `vars.asm`
  through the importer either way.

## Outcome

(Filled in afterwards.)
