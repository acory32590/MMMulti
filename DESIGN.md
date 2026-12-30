# MMMulti design

> **Status (2026-12-30):** v0.1, the first test release, is out: all six games
> in one program, with two-player co-op, locally and online. MMMulti's changes
> to the upstream ports are kept as patches (see
> [Changing upstream code](#changing-upstream-code)). This document sets
> direction, scope and conventions for the repository; `README.md` is the
> overview for players.

Play the six NES *Mega Man* games natively on PC from a single launcher, using
static recompilation of the original 6502 code — no emulator core in the main
loop. The long-term goal is to follow the path proven by
[MegaManXSNESRecomp](https://github.com/mstan/MegaManXSNESRecomp): faithful
native ports first, then quality-of-life features, local co-op, netplay and
cross-game mods.

Players supply their own legally-dumped ROMs. **No ROM or ROM-derived data is
ever committed to this repository, and no release includes a ROM or graphics,
music or other data extracted from one.** The one ROM-derived thing a release
may contain is the translated game code, compiled into the program, as in the
upstream ports' releases. The player still selects their own ROM to play.

---

## 1. Goals

### Primary goals
1. **One launcher, six games.** *Mega Man* 1 through 6 (USA) selectable from a
   shared launcher, each verified against a known-good ROM dump.
2. **Static recompilation.** Translate known 6502 code blocks to C at build
   time; fall back to a linked interpreter for anything untranslated, and
   report native vs. interpreted execution at exit (as MMX Recomp does for 65816).
3. **Accuracy first.** Every game must be completable and behave like the
   original before any enhancement lands. Enhancements are opt-in mods.
4. **Shared engine, thin titles.** NES hardware (CPU glue, PPU, APU, mappers,
   input) lives in one shared framework; each game supplies only its
   declarations, hooks and game-specific code.
5. **Robust logging.** Logs are **on by default** so users can attach them to
   bug reports for any recompilation problem (crash, desync, graphical or audio
   glitch, interpreter fallback). Users can turn logging off in the launcher.

### Milestones
Set by the developer, 2026-12-30.

| Version | Milestone |
|---------|-----------|
| v0.1 | First test release: six games, two-player co-op. *Released 2026-12-30.* |
| v1.0 | First release with four-player co-op (plan 9). |
| v2.0 | First release with [Chaos Coop](#chaos-coop). |

Work before four-player co-op, such as the launcher (plan 8), goes into v0.x
releases.

### Features beyond the original games (opt-in via **Mods**)
A tick means it works in v0.1, apart from what the text says is still to come.

| Done | Feature | What it adds |
|:-------:|---------|--------------|
| &#9745; | **Save states** | Save and load state at any point, and rewind. Remembering passwords (MM2–MM6) is an optional extra, not built. |
| &#9745; | **Sprite-flicker / slowdown fixes** | Optional removal of the 8-sprites-per-scanline limit and lag frames. In every game but MM3 (plan 9, open question 2). |
| &#9745; | **Local co-op, two players** | Mega Man and Proto Man with independent health/weapons, in all six games; see [Co-op rules](#co-op-rules). |
| &#9744; | **Local co-op, four players** | v1.0. Up to four players with independent health/weapons. Every player chooses Mega Man or Proto Man, and each shows a "P1"–"P4" label with a down arrow above their head, in NES Mega Man pixel-art style. Requires the sprite-flicker fix to be on. Design: plan 9. |
| &#9745; | **Netplay, two players** | Online co-op over a local network or the internet. Little tested between real computers. |
| &#9744; | **Netplay, four players** | Follows four-player local co-op. |
| &#9744; | **Chaos Coop** | v2.0. Up to 50 players in one online lobby; see [Chaos Coop](#chaos-coop). |
| &#9745; | **Cross-game mods** | MM4's charge shot in MM1–MM3 and slide in MM1–MM2. Weapons imported between games are still an idea. |

### Non-goals
- Shipping ROMs, extracted graphics, music or any copyrighted game data.
- Supporting ROM hacks, translations or non-USA revisions in the first release
  (JP *Rockman* variants may be added later as separate targets, as MMX does
  with *Rockman X*).
- A general-purpose NES emulator.
- Widescreen. When the window is enlarged, the game keeps its original aspect
  ratio and the sides are padded with black. The upstream ports include an
  optional widescreen mod; MMMulti leaves it off the Mods page and doesn't
  support it (decided 2026-12-27). Its code stays in place, so a build with
  `-DMMMULTI_WIDESCREEN=ON` can bring it back.
- Split screen or a separate view per player in regular co-op. It always uses
  one shared screen (decided 2026-12-28), with two players or four.
  [Chaos Coop](#chaos-coop) is the exception: online only, with each player's
  screen following their own character (decided 2026-12-30). The upstream
  ports' other views had many glitches; their setting is removed, and their
  code stays in place unused.
- Enhanced or replacement audio (remixes, music packs).
- Boss Rush modes.

---

## 2. Supported ROMs

Each title targets exactly one dump. The launcher strips the 16-byte iNES
header before checking, so the hashes below are for the **headerless** PRG+CHR
data. Mapper/size values are as reported by the local dumps' iNES headers and
should be confirmed against No-Intro / NesCartDB before they are locked in.

| Game | Expected file (No-Intro) | Mapper | PRG | CHR | SHA-256 (headerless) |
|------|--------------------------|:------:|----:|----:|----------------------|
| Mega Man   | `Mega Man (USA).nes`         | 2 (UxROM) | 128 KiB | RAM     | `5314ad0c406161195b6bb100ee11304bab8af121bba85992be896d5cb26b109e` |
| Mega Man 2 | `Mega Man 2 (USA).nes`       | 1 (MMC1)  | 256 KiB | RAM     | `1e588d435e75d80c5c0b578b4fa8d196f2cf4346c11c9a7b7e435d768828ad01` |
| Mega Man 3 | `Mega Man 3 (USA).nes`       | 4 (MMC3)  | 256 KiB | 128 KiB | `5b85c1ff632c6ac34742ac87b9c8ddee9a13827caf1212ecfa1d11f1f9dece50` |
| Mega Man 4 | `Mega Man 4 (USA).nes`       | 4 (MMC3)  | 512 KiB | RAM     | `a1fda74d03a9dd0c168b1ecae66803d78723cf7ccd85a482dedf017b97e660e8` |
| Mega Man 5 | `Mega Man 5 (USA).nes`       | 4 (MMC3)  | 256 KiB | 256 KiB | `4ddb728c3a007f1aa7184b60a1355cfd376cae46edc007fd48e6bcf41207cdb7` |
| Mega Man 6 | `Mega Man 6 (USA).nes`       | 4 (MMC3)  | 512 KiB | RAM     | `2037babe50fed7a13b6f6559914cb81497245c9477592e6f8da183df09a3609a` |

Mega Man 4 is the original USA release, not Rev 1: the upstream MM4 port and
the other ports' MM4-based features (slide, charge shot) accept only this
revision. All six dumps match their upstream ports (headerless CRC32 checked
2026-12-15; see `plans/plan-01-2026-12-15-upstream-survey.md`).

SHA-1 (headerless), for bug reports:

| Game | SHA-1 |
|------|-------|
| Mega Man   | `6047e52929dfe8ed4708d325766ccb8d3d583c7d` |
| Mega Man 2 | `2ec08f9341003ded125458df8697ca5ef09d2209` |
| Mega Man 3 | `6780b3fcc547c013ee45afac6bb30c6fc6d8b46e` |
| Mega Man 4 | `673a888c468abe33fb0b3f063c6837dd21d5d32b` |
| Mega Man 5 | `36842491bb513c80beb9f2fb2aa30edaa1121ca4` |
| Mega Man 6 | `26d33987cff21c651fe3d638f4a739c33a18c240` |

Like MMX Recomp, the launcher should **refuse** an unrecognized dump and say
what it got versus what it needs (wrong revision, wrong region, Legacy
Collection extract, patched ROM, archive not extracted, etc.).

Only three mappers are required for all six games: **UxROM (2), MMC1 (1) and
MMC3 (4)**. MMC3 scanline IRQs (used for status bars and split scrolling in
MM3–MM6) are the main timing-sensitive hardware feature to get right.

---

## 3. Architecture

```
            ┌──────────────────────────── build time ───────────────────────────┐
 user ROM ─►│ ROM verify ─► 6502 recompiler ─► generated C (build/generated/)   │
            │                 ▲                                                  │
            │    per-bank decls / hints (recomp/<game>/bank*.cfg, symbols/)      │
            └───────────────────────────────────┬────────────────────────────────┘
                                                ▼
 ┌──────────────────────────────── runtime ─────────────────────────────────────┐
 │ Launcher UI (game select, ROM picker, controls, mods, hotkeys)               │
 │   └─► Title (MM1…MM6): generated code + the port's hand-written code         │
 │         └─► Shared NES framework                                             │
 │               CPU state glue · interpreter fallback · mappers (UxROM/MMC1/   │
 │               MMC3) · PPU renderer · APU audio · input · saves/states ·      │
 │               logging/diagnostics/replay · (later) co-op, netplay            │
 └──────────────────────────────────────────────────────────────────────────────┘
```

### Key components
- **Recompiler (6502 → C).** Translates known code blocks per PRG bank. Bank
  switching makes control flow bank-relative, so declarations are keyed by
  `(bank, address)`. Indirect jumps (`JMP ($xxxx)`, jump tables via `RTS`
  tricks) need hand-written hints.
- **Interpreter fallback.** Runs anything not statically translated; counts
  are logged so coverage can be driven toward 100% native.
- **PPU.** Start with a scanline-accurate (LLE-style) renderer as the
  correctness reference; consider a cached high-level (HLE) compositor later
  for performance, selectable at build time as MMX does. Output is scaled to
  the window at the original aspect ratio, with black bars on the sides.
- **APU.** 2A03 pulse/triangle/noise/DMC. No expansion audio is needed for
  the USA releases.
- **Titles.** One per game: the code compiled from its ROM plus the upstream
  port's hand-written code, described in `games/mmN/game.cmake`. The program
  picks the title from the ROM the player selects, and only that game's
  hooks, mods and options are active. Another game can start without
  restarting the program. Design: plan 5
  (`plans/plan-05-2026-12-21-integration-design.md`, "Design").
- **Launcher.** Single executable; pick a game, then configure ROM, controls,
  mods, hotkeys and logging. Reopen in-game via a hotkey.
- **Logging.** On by default for the **whole play session**, not just startup
  (upstream logs only startup unless a developer option is on), with a
  launcher toggle to disable it. Each log
  records the build version, game and ROM hash, settings and enabled mods, so
  a user's log is enough to start investigating their report.

### Decisions
- **Framework source:** [nesrecomp](https://github.com/mstan/nesrecomp) for
  recompilation and the NES runtime (6502→C, PPU, APU, mappers, save states,
  rollback netplay). [MegaManXSNESRecomp](https://github.com/mstan/MegaManXSNESRecomp)
  is the model for features and UI interaction (launcher, mods, co-op,
  netplay, diagnostics).
- **One binary:** the goal is a single executable containing all six title
  modules, linked against one shared nesrecomp, with per-game code taken
  from the upstream Mega Man ports (approach A in
  `plans/plan-01-2026-12-15-upstream-survey.md`).
- **Disassembly sources:** nesrecomp has the tooling but no Mega Man
  disassemblies of its own. `tools/build_symbols_from_lbl.py` converts a
  ca65/ld65 `-Ln` label file into the `symbols.sym` format that `game.toml`
  reads through `symbol_file`. Community disassemblies exist for every game:

  | Game | Primary: plasticsmoke, ca65, MIT | Fallback: refreshing-lemonade, no license |
  |------|----------------------------------|-------------------------------------------|
  | MM1 | [plasticsmoke/megaman1-disassembly-ca65](https://github.com/plasticsmoke/megaman1-disassembly-ca65) | — |
  | MM2 | [plasticsmoke/megaman2-disassembly-ca65](https://github.com/plasticsmoke/megaman2-disassembly-ca65) | — |
  | MM3 | [plasticsmoke/megaman3-disassembly-ca65](https://github.com/plasticsmoke/megaman3-disassembly-ca65) | [refreshing-lemonade/megaman3-disassembly](https://github.com/refreshing-lemonade/megaman3-disassembly) (source of the MM3 port's `symbols.sym`) |
  | MM4 | [plasticsmoke/megaman4-disassembly-ca65](https://github.com/plasticsmoke/megaman4-disassembly-ca65) | [refreshing-lemonade/megaman4-disassembly](https://github.com/refreshing-lemonade/megaman4-disassembly) |
  | MM5 | [plasticsmoke/megaman5-disassembly-ca65](https://github.com/plasticsmoke/megaman5-disassembly-ca65) | [refreshing-lemonade/megaman5-disassembly](https://github.com/refreshing-lemonade/megaman5-disassembly) |
  | MM6 | — | [refreshing-lemonade/megaman6-disassembly](https://github.com/refreshing-lemonade/megaman6-disassembly) |

  - **plasticsmoke** disassemblies are MIT-licensed. They are the primary
    source and are credited in `docs/`, keeping their MIT notice.
  - **refreshing-lemonade** disassemblies have no license. They are a
    fallback source, credited in `docs/`. Permission to use them has been
    requested from the author; record the answer here when it arrives. MM6
    has only this source.
  - **Generate `symbols.sym` ourselves first.** For each game, build the
    primary ca65 disassembly with `ld65 -Ln` and convert the label file with
    nesrecomp's `build_symbols_from_lbl.py`. Use the fallback only where the
    primary source has no coverage, and do not copy `symbols.sym` files from
    other ports.
  - Confirm that each disassembly matches the ROM revision in section 2
    before generating symbols from it. *Done 2026-12-22 (plan 3): all six
    rebuild our dumps byte for byte. `tools/build_disasm.py` builds them and
    `tools/import_ram_symbols.py` adds their RAM names.*
  - MM6's disassembly is in xkas-plus syntax, so it is assembled with
    xkas-plus built from its public-domain source
    ([devinacker/xkas-plus](https://github.com/devinacker/xkas-plus)). Its
    labels are auto-generated (`code_298009`) and it names no RAM, so for MM6
    the port's own source is the better guide.
- **Licensing:** decided. MMMulti's own code is under the PolyForm
  Noncommercial License 1.0.0 (`LICENSE`), with additional permissions in
  `PERMISSIONS.md`. Upstream code such as nesrecomp keeps its own license.
- **Release terms:** decided 2026-12-21. nesrecomp and all six ports are
  PolyForm Noncommercial 1.0.0 with an additional-permissions statement,
  which together allow a free derivative. No separate permission from the
  upstream author is needed. A release must:
  - stay free: no payment to download, use or play, no paid early access and
    no paid content;
  - ship each upstream `LICENSE` and `PERMISSIONS.md` alongside MMMulti's own.

### Changing upstream code
MMMulti changes upstream code only through local patches against pinned
commits, so its builds stay reproducible while upstream moves.

- **Pins:** `upstream.toml` records the exact commit of every upstream repo
  MMMulti builds from (the six ports, their nesrecomp and recomp-ui
  submodules, nesrecomp, the disassemblies and cc65). A pin moves only on
  purpose, in its own commit: re-apply the patches, rebuild, replay a saved
  session, then update the pin and regenerate the patches.
- **Patches:** `patches/<game>/` holds MMMulti's changes as `git diff`
  output, one patch per repo or submodule, with a README listing each fix and
  how it was tested. The fixes are MMMulti's own and are not sent upstream.
- **Check:** `tools/check_pins.py` confirms every local clone is at its pin
  with exactly its patches applied. It changes nothing.
- **Replay backups:** a recorded play session can be copied into a numbered
  `build/diagnostics_backup/<n>/` folder beside the port's build and
  replayed against later builds, to show a fix changes play only where it
  should. Replays contain ROM data, so they stay local and are never
  committed.

### Co-op rules
Decided during the MM2 playtests (2026-12-16 to 2026-12-21). The other games
follow the same rules unless a game needs otherwise.

- **Room transitions:** when one player triggers a room transition, the
  other players disappear, are moved onto that player, and copy their
  movement (scrolling, climbing or falling) until the new room is reached.
  The camera follows the game's own scroll during the transition.
- **Respawn at checkpoints:** a defeated player rejoins at full health when
  a surviving player reaches the next checkpoint. It is an option, on by
  default; with it off, defeated players stay out until every player is
  defeated or the stage ends.
- **Disable fast forward:** while co-op is on, no player can fast-forward,
  so one player can't speed up the game for everyone. It is an option, on by
  default. Solo play keeps fast-forward; online play never allows it.
- **Screen edges:** players may jump above the top of the screen, as in the
  original, and a player who falls into a pit dies, even while a partner is
  alive.

### Chaos Coop
The goal of v2.0. Decided so far (developer, 2026-12-30):

- up to 50 players in one lobby;
- online only, with no local version;
- each player's screen follows their own character, not one shared screen;
- a mode of its own: regular co-op keeps its rules.

Everything else is to be decided, in a plan of its own after four-player
co-op. What that plan has to solve first:

- **One game world, many screens.** Regular co-op runs the original game once
  per frame, for one screen, and the players share its room, enemies and
  camera. Players far apart need enemies and rooms the game doesn't have
  loaded, and an NES game has few enemy slots.
- **Players per lobby.** The online code allows 8 today
  (`RNET_MAX_SLOTS` and `RNET_LOBBY_MAX_PLAYERS` in recomp-net), and every
  computer runs the same game from everyone's inputs. Whether that can work
  for 50 has to be tested, or replaced, before anything is built on it.
- **Rules.** For example room changes, bosses, respawns and pausing, which all
  assume a small team that stays together.

---

## 4. Proposed repository layout

| Path | Purpose |
|------|---------|
| `DESIGN.md` | This document. |
| `plans/` | One plan doc per milestone feature, written before the work starts (see [Plan docs](#plan-docs)). |
| `upstream.toml` | Exact upstream commits MMMulti builds from (see [Changing upstream code](#changing-upstream-code)). |
| `patches/` | MMMulti's changes to upstream code: one folder per game, plus `nesrecomp/` and `recomp-ui/`. |
| `README.md` | Overview for players: what works, goals and how to start. |
| `CMakeLists.txt` | The program: options, the shared engine and the list of games. |
| `games/mm1/` … `games/mm6/` | `game.cmake`: each game's port folder, sources, game ID and ROM checksum. |
| `src/` | MMMulti's own code, shared by all games. |
| `tools/` | Build, ROM-verify, packaging and diagnostic scripts. |
| `tests/` | ROM-backed tests (run only with user-supplied ROMs). |
| `docs/` | Per-feature and per-game documentation. |
| `third_party/` | Vendored dependencies with their own licenses. |
| `build/` | Build output, including `build/generated/`. **Never committed.** |

### Not checked in (external / local-only)
These live in the working directory for reference but are excluded via
`.gitignore`:

| Path | Why |
|------|-----|
| `base roms/` | Copyrighted ROMs — never committed or redistributed. |
| `MegaManXSNESRecomp/` | Reference project (its own repository). |
| `coop-anything/` | Reference project for co-op research (its own repository). |
| `nesrecomp/`, `recomp-ui/`, `ports/`, `disasm/` | Upstream clones at the commits in `upstream.toml` (their own repositories). |
| `bugs/` | Local playtest screenshots and bug notes. |
| `build/`, `*.nes`, save files, logs, replay backups | Generated or ROM-derived. |

---

## 5. Roadmap

`plans/PLANS.md` is the roadmap: the plans in the order we work on them,
with their status. The original roadmap at the end of this section predates
the decision to build on the upstream ports (approach A) and is kept for
reference. The plans so far:

1. `plans/plan-01-2026-12-15-upstream-survey.md`: survey and MM2 build. *Done.*
2. `plans/plan-02-2026-12-21-port-builds.md`: build the other five ports, then all six
   on one nesrecomp. *Done:* nesrecomp `5f75fee` works for all six.
   - 2b. `plans/plan-02b-2026-12-21-mm5-cycle-seeds.md`: a seed file so MM5 runs fully
     compiled, as the other ports do. *Done:* 100% compiled in every MM5
     check; the seed list is made locally by `tools/cycle_seeds.py`.
3. `plans/plan-03-2026-12-21-disassemblies-and-symbols.md`: verified disassemblies
   and symbols for MM1 and MM3–MM6. *Done:* all six rebuild our ROMs.
4. `plans/plan-04-2026-12-21-coop-and-launcher-survey.md`: co-op code in all six
   games, and the launcher. *Done:* three fixes needed in every game; one
   recomp-ui for all six.
5. `plans/plan-05-2026-12-21-integration-design.md`: six games in one executable.
   *Done.*
   - 5b. `plans/plan-05b-2026-12-22-build-one-program.md`: build that program
     (`docs/building.md`).
6. `plans/plan-06-2026-12-22-coop-rules-in-every-game.md`: the three missing co-op
   fixes in MM1 and MM3–MM6. *Done.*
   - 6b. `plans/plan-06b-2026-12-28-proto-man-rush-suits.md`: Proto Man's own
     Rush suits in MM6. *Done.*
7. `plans/plan-07-2026-12-22-coop-open-checks.md`: plan 4's open cells. *Done.*
8. `plans/plan-08-2026-12-22-one-launcher.md`: one launcher for six games. Its
   online fixes are done; the launcher is next.
9. `plans/plan-09-2026-12-22-four-player-coop.md`: the 4-player co-op design,
   for v1.0.

Chaos Coop (v2.0) gets its plan after these.

Original roadmap:

1. **Bootstrap** — repo, `.gitignore`, this design doc, ROM verification tool.
2. **Framework** — 6502 recompiler, interpreter fallback, UxROM mapper, PPU,
   APU, input, logging. Target: *Mega Man* (MM1) boots to the title screen.
3. **MM1 parity** — fully completable, native-code coverage tracked.
4. **MMC1 → MM2**, then **MMC3 → MM3–MM6**, reaching parity for each.
5. **Launcher** — unified game select, controls, settings, hotkeys.
6. **Quality of life** — save states (rewind and passwords optional),
   diagnostics/replay, flicker fix (required before co-op).
7. **Enhancements** — local co-op (2 then 4 players), netplay (2 then 4
   players), cross-game mods.

---

## 6. Conventions

- **No ROM data in Git.** Generated C and anything extracted from a ROM stays
  in the build directory.
- **Accuracy before features.** Every enhancement is a toggleable mod and must
  not change behavior when disabled.
- **Reproducible bugs.** Aim for MMX-style diagnostics: logs, input replays and
  state checkpoints that a developer can replay against the same build and ROM.
- **Credit sources.** Disassemblies, art and code from others are credited in
  `docs/` and keep their own licenses.

### Plan docs
Every build request that adds or enables a milestone feature starts with a
plan doc in `plans/`, written and agreed before implementation begins.

- **Filename:** `plan-NN-YYYY-MM-DD-<goal>.md`, with the plan's number from
  `plans/PLANS.md`, e.g. `plans/plan-05b-2026-12-22-build-one-program.md`.
- **Suggested sections:** a guideline, not a fixed template. Use the ones that
  fit the work, and add or skip sections as needed.
  - **Goals** — what the work delivers.
  - **Open questions** — with the developer's answers recorded inline.
  - **Deploy** — release and packaging steps, if needed.
  - **Testing** — how the work is verified, including which games and ROMs.
- **Other sections to consider:**
  - **Status** — Draft, Approved, In progress, Done or Abandoned.
  - **Non-goals / scope** — what the work deliberately leaves out.
  - **Affected games** — which of MM1–MM6 the work touches, and what was
    verified on each. The games share engine code, so a change for one can
    break another.
  - **Accuracy check** — for mods, confirmation that the game behaves exactly
    like the original when the mod is off.
  - **Logging** — new log output the feature adds, so user reports stay useful.
  - **Risks and rollback** — what could go wrong and how to back the change out.
  - **Outcome** — filled in afterwards: what shipped, what changed from the
    plan, and links to the PRs.

---

## References
- [MegaManXSNESRecomp](https://github.com/mstan/MegaManXSNESRecomp) — direction
  and structure for this project (static recompilation, launcher, mods, netplay).
- [nesrecomp](https://github.com/mstan/nesrecomp) — the NES static
  recompilation framework this project builds on.
- [snesrecomp](https://github.com/mstan/snesrecomp) — the shared framework MMX
  Recomp builds on.
- [coop-anything](https://github.com/cranebeaker/coop-anything) — research and
  playbook for adding co-op to single-player games.
