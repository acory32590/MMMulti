# 2026-12-15 — Upstream survey and MM2 build spike

**Status:** Draft

Covers phases 0–2 of the coop-anything workflow (triage, research, workspace)
and gathers what phase 4 (choose) needs: how six separate upstream ports become
one MMMulti binary with 4-player co-op.

## Goals

1. **Build and run one port.** Build
   [MegaMan2NESRecomp](https://github.com/mstan/MegaMan2NESRecomp) from source
   with our MM2 dump, and play it solo and in local 2-player co-op.
2. **Confirm ROM identity for all six games.** Check that each upstream port
   and each disassembly targets the exact dumps in DESIGN.md section 2.
3. **Prove the symbol pipeline.** Generate MM2's `symbols.sym` ourselves from
   the plasticsmoke MIT disassembly with nesrecomp's
   `build_symbols_from_lbl.py`.
4. **Survey upstream code.** Record how co-op, netplay, save states, logging and
   display scaling work, and where they assume two players.
5. **Detail the integration approach** for one binary: approach A, six title
   modules on one shared nesrecomp (see Open questions).

## Non-goals

- Writing MMMulti runtime code or a launcher.
- Changing any upstream repository (forks and upstream PRs come later).
- Building all six ports. Only MM2 is built; the other five are checked by
  reading their code and configuration.

## What we already know

| Port | Version | nesrecomp pin | ROM match with our dump |
|------|---------|---------------|-------------------------|
| [MegaMan1NESRecomp](https://github.com/mstan/MegaMan1NESRecomp) | v0.3.0 | `3bf283f` (Dec 2) | unknown |
| [MegaMan2NESRecomp](https://github.com/mstan/MegaMan2NESRecomp) | v1.0.2 | `5f75fee` (current master) | **yes**: headerless CRC32 `0FCFC04D` |
| [Megaman3NESRecomp](https://github.com/mstan/Megaman3NESRecomp) | v0.2.1 preview | `3bf283f` | unknown |
| [MegaMan4NESRecomp](https://github.com/mstan/MegaMan4NESRecomp) | v0.3.0 | `3bf283f` | unknown (our dump is Rev 1) |
| [MegaMan5NESRecomp](https://github.com/mstan/MegaMan5NESRecomp) | v0.3.0 | `3bf283f` | unknown |
| [MegaMan6NESRecomp](https://github.com/mstan/MegaMan6NESRecomp) | v0.3.0 | `3bf283f` | unknown |

- All six ports pin the same nesrecomp history. MM2's pin is 18 commits
  (43 files) ahead of the other five, so a single shared nesrecomp version for
  one binary looks feasible. To verify.
- Every port has 2-player local and online co-op with Proto Man as the second
  character. nesrecomp's Super Mario Bros. port has 4-player co-op over
  rollback netplay: the closest precedent for our 4-player goal.
- Upstream ports enable widescreen "Fit" by default. DESIGN.md makes
  widescreen a non-goal, so it must be fully disableable.
- Local headerless CRC32s of our dumps, for matching against port configs:

  | Game | CRC32 |
  |------|-------|
  | MM1 | `6EE4BB0A` |
  | MM2 | `0FCFC04D` |
  | MM3 | `603AAA57` |
  | MM4 (Rev 1) | `18A2E74F` |
  | MM5 | `3EDCF7E8` |
  | MM6 | `988798A8` |

## Workspace

**Toolchain:** none of the build tools is installed on this PC yet. Installing
them needs the developer's approval.

| Tool | Needed for | Status |
|------|------------|--------|
| Visual Studio Build Tools (MSVC, C/C++) | Building ports; MSVC is the chosen compiler and nesrecomp's primary platform | missing |
| CMake (+ Ninja, optional) | Building ports | missing |
| Python 3 | nesrecomp tools, including `build_symbols_from_lbl.py` | missing (only the Microsoft Store placeholder) |
| cc65 (`ca65`, `ld65`) | Assembling the plasticsmoke disassemblies | missing |
| git | Cloning | installed |

**Folders:**
- Clone upstream ports into `ports/` (one folder per port, with submodules)
  and disassemblies into `disasm/`. Add both to `.gitignore` before cloning.
- Build output stays in each port's build folder; nothing ROM-derived is
  committed.
- Notes go in this plan as work proceeds (coop-anything: "notes written at
  the end are notes lost").

## Tasks

1. **Toolchain.** With approval, install the tools above and record versions
   here.
2. **MM2 build.** Clone MegaMan2NESRecomp with submodules, build it with our
   MM2 dump following its README, and record every step and problem.
3. **MM2 play check.** Boot to the title screen, clear one stage solo, then
   enable co-op and play the same stage with two local controllers. Note:
   - where logs are written and whether logging is on by default;
   - save-state and rewind behavior;
   - whether widescreen can be fully turned off, with black bars on the sides.
4. **ROM identity.** For each of the six ports, find the expected hash or CRC
   in `game.toml` or its ROM verification code and compare it with the table
   above. Do the same for each plasticsmoke and refreshing-lemonade
   disassembly (build output or documented hashes). Also read each port's
   `LICENSE` and `PERMISSIONS.md`.
5. **Symbol pipeline.** Assemble plasticsmoke's MM2 disassembly with
   `ld65 -Ln`, confirm it rebuilds a ROM byte-identical to our dump, convert
   the label file with `build_symbols_from_lbl.py`, and record the
   label-collision count the converter reports.
6. **Code survey.** For MM2, plus a quick comparison with one MMC3 port (MM5):
   - **co-op:** where the player count is fixed at 2 (player arrays, HUD,
     camera, room transitions, death/respawn, and the rule that P2 gets
     whichever character P1 did not pick);
   - **player indicators:** whether upstream already draws any per-player
     marker, how extra sprites are drawn alongside the game's own (sprite
     slots, the 8-sprites-per-scanline limit and the "No sprite flicker"
     option), and how palettes are chosen, so P1–P4 labels can be added.
     Co-op will require "No sprite flicker" to be on, so also check how
     upstream ties mods together (co-op already turns on Proto Man as a
     dependency) and whether the flicker option can be forced on and locked;
   - **netplay:** how recomp-net and rollback are wired in, and the seat
     limit;
   - **save states and logging:** which parts are nesrecomp and which are
     per game;
   - **launcher:** how recomp-ui is used, and what the game-specific parts
     are.
7. **SMB 4-player study.** Read SuperMarioBrosNESRecomp's simultaneous co-op
   and netplay docs and code. Note what is generic nesrecomp code that Mega
   Man co-op could reuse.
8. **Pins.** Diff nesrecomp `3bf283f` against `5f75fee` and list anything a
   one-binary build would have to reconcile.
9. **Upstream contact.** The developer messages mstan to ask permission
   (see Open questions 3) and records the reply.
10. **Integration details.** Approach A is chosen. Write up what it takes
    with evidence: which nesrecomp version to pin, how per-game code is
    brought in from the ports, and what the 4-player roster and P1–P4
    indicators (Open questions 2) need. Then update DESIGN.md's roadmap.

## Open questions

1. **How do six ports become one binary?** Options:
   - **A.** Six title modules linked against one shared nesrecomp, with
     per-game code taken from the upstream ports (submodules or vendored).
   - **B.** Contribute a multi-title launcher and 4-player co-op upstream,
     and build MMMulti on top.
   - **C.** A full fork of all six ports.

   *Developer answer:* **A.** Six title modules on one shared nesrecomp.
2. **Who is player 3 and 4?** Upstream uses Mega Man and Proto Man. Options
   include palette-swapped Mega Man, Bass, or Roll, per game.
   *Developer answer:* Every player, 1 through 4, chooses Mega Man or Proto
   Man. Each player shows an indicator so players can tell who is who: a
   "P1"–"P4" label above the character's head with an arrow pointing down at
   them, drawn in the style of NES Mega Man pixel art.
3. **Do we contact mstan before building anything?**
   *Developer answer:* The developer messages mstan to ask permission.
   **MMMulti is not released publicly until permission is granted.** Record
   the reply here.
4. **Which C compiler?** MSVC matches nesrecomp's primary platform; another
   compiler would be less tested.
   *Developer answer:* Yes, MSVC.

## Affected games

All six for ROM identity (task 4). MM2 for the build, play check and symbol
pipeline. MM5 for the MMC3 code comparison.

## Testing

This plan produces findings, not code. Each claim it records needs a check
that actually ran: a build log, a screenshot, a hash, or a file and line
reference. Anything not checked is written as **unknown**.

## Deploy

None. No public release of MMMulti until mstan grants permission.

## Risks

- **Upstream moves fast.** All six repos were pushed in December 2026;
  findings can go stale within weeks. Record commit SHAs for everything read.
- **Different nesrecomp pins** may not reconcile cleanly in one binary.
- **ROM revision mismatch.** If a port targets a different revision than our
  dump (MM4 Rev 1 is the most likely case), we must pick which dump to
  support.
- **Licenses.** nesrecomp is PolyForm Noncommercial. Each port has its own
  `LICENSE` and `PERMISSIONS.md`, not yet read (check in task 4).
  refreshing-lemonade has no license. Nothing from upstream is copied into
  MMMulti during this survey.

## Outcome

To be filled in when the survey is done: what was found, the recommended
approach, and links to the PRs that follow from it.
