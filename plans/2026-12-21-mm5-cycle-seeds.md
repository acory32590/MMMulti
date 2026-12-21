# 2026-12-21 — MM5 cycle seed file

**Status:** Draft, 2026-12-21.

Comes from `plans/2026-12-21-port-builds.md`, issue 4.

## Background

nesrecomp compiles ahead of time the code it can find by following the ROM
from its entry points. Code it can't find that way (reached through jump
tables or computed addresses) runs in the interpreter instead, which is
slower. A port lists the addresses of such code in a **seed file**, so the
recompiler compiles it too.

MM1, MM2, MM3, MM4 and MM6 each have one (`cyc_seeds*.txt`, 4,500–14,300
lines). MM5 has none. In plan 2's checks MM5 ran 81–85% of its cycles
compiled; the other five ran 99.8–100%. MM5's results still matched the
interpreter frame for frame, so this costs speed, not correctness.

## Goals

1. **Make a seed file for MM5** that brings its native coverage up to the
   other ports' level (at least 99.5% in every check).
2. **Keep behavior identical:** every MM5 check gives the same result and
   frame hashes as before.
3. **Keep it pinned:** the change is a patch in `patches/mm5/`, listed in
   `upstream.toml` and checked by `tools/check_pins.py`, like MM2's.

## Non-goals

- Changing any MM5 game code or mods.
- Seeds for the other ports (they already have them).

## Approach

1. **Collect.** Run MM5's developer build through every check with the
   host's `--miss-log FILE` option, which writes the ROM addresses that ran
   in the interpreter, merging across runs. Add `tools/port_checks.py`
   support for passing it through. Also play-through routes if the checks
   don't reach every stage (see open question 2).
2. **Seed.** Save the merged list as `cyc_seeds_usa.txt` in the MM5 port and
   set `cycle_seed_file = "cyc_seeds_usa.txt"` under `[game]` in its
   `game.toml` (the setting `prepare_project.py` reads).
3. **Rebuild and check.** Rebuild MM5's player, developer and
   shared-version (`5f75fee`) builds, rerun every check, and compare with
   plan 2's results using `port_checks.py compare`. Native coverage should
   rise; results and frame hashes should stay the same. Repeat step 1 with
   the new build until coverage stops rising.
4. **Record** the patch in `patches/mm5/` with a README and add it to
   `upstream.toml`.

## Open questions

1. **Can the seed file be committed?** It lists ROM addresses (for example
   `4k:36:87F1 1`), not ROM bytes; upstream ports commit theirs. But DESIGN.md
   says no ROM-derived data is ever committed. Option A: commit it in the
   patch, as upstream does. Option B: commit only the steps (a script that
   regenerates it from the checks), and keep the list local.
   *Recommendation:* A, since it holds no game content and matches upstream
   practice; B if you'd rather keep the rule strict.
2. **Which runs to collect from?** MM5's 21 checks may not reach every stage,
   so some code would still run in the interpreter. Option A: checks only.
   Option B: also record a full play-through by hand and replay it with
   `--miss-log`. *Recommendation:* A first; look at what's left, then decide.

## Affected games

MM5 only.

## Testing

- Native coverage per check, before and after.
- `port_checks.py compare` between plan 2's MM5 results and the new build:
  same results, same frame hashes.
- `tools/check_pins.py` passing with the new patch.

## Risks

- **A seed that is not really code** (data the game jumps over) could make
  the recompiler compile garbage. The seeds come only from addresses that
  actually began an instruction at run time, and the frame hash comparison
  would show any change in behavior.

## Outcome

(Filled in afterwards.)
