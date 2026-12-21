# 2026-12-21 — Disassemblies and symbols for MM1 and MM3–MM6

**Status:** Approved, 2026-12-21.

Moved here from `plans/2026-12-15-upstream-survey.md`: task 4 (disassembly
ROM identity for the other five games) and task 5's open gap (RAM symbols).
It can run alongside plan 4. Plan 5 depends on it.

## Goals

1. **Verify each disassembly against our ROM.** For MM1 and MM3–MM6, build
   the disassembly and confirm its PRG+CHR data is byte-identical to our dump
   (DESIGN.md section 2), as was done for MM2.
2. **Generate `symbols.sym` ourselves** for each game with `ld65 -Ln` and
   nesrecomp's `build_symbols_from_lbl.py`, recording label and collision
   counts.
3. **Close the RAM-symbol gap.** The label file carries only a few RAM names
   (4 for MM2), because RAM names are constant equates. Write an importer that
   reads the disassemblies' RAM equate files (MM2: `include/ram.inc` and
   `include/zeropage.inc`, 215 names), like nesrecomp's
   `tools/ingest_smbdis.py` does for Super Mario Bros.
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

## Approach

1. Clone each disassembly into `disasm/` and pin its commit in
   `upstream.toml`.
2. Build with the cc65 already built here (`disasm/cc65`), running the
   Makefile's steps directly (GNU Make isn't installed). Use `ca65 -g`, or the
   label file is empty.
3. Compare the built PRG+CHR with our dump, ignoring the 16-byte header.
4. Convert the label file; record total labels, unique symbols and address
   collisions.
5. Write the RAM importer as `tools/import_ram_symbols.py` in MMMulti, run it
   for all six games (MM2 included), and record how many RAM names each gains.
6. Diff our symbols against MM3's `symbols.sym`, and spot-check the RAM
   addresses the other ports name in their source.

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
   is Mega Man-specific.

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
- **Equate formats differ between disassemblies**, so the importer may need
  per-source rules.

## Outcome

(Filled in afterwards.)
