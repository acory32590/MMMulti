# MM5 cycle seeds

This patch lets [MegaMan5NESRecomp](https://github.com/mstan/MegaMan5NESRecomp)
use a cycle seed file made on this PC, so MM5 runs fully compiled like the
other five ports. It is MMMulti's own change and is not sent upstream. Plan:
`plans/2026-12-21-mm5-cycle-seeds.md`.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti-cycle-seeds.patch` | the port | `8ae23be308320e1db84b489289e4e7fc46d556c6` (v0.3.0) |

The base commit is pinned in `upstream.toml`. `tools/check_pins.py` confirms
that the port is at its pin with exactly this patch applied.

## What it changes

nesrecomp compiles ahead of time the code it finds by following the ROM. Code
reached only through jump tables runs in the interpreter instead, which is
slower. A seed file lists that code's addresses so the build compiles it too.
The other five ports ship one; MM5 has none.

The patch makes MM5's `CMakeLists.txt` pass `cyc_seeds_usa.txt` from the port
folder as the build's `SEED_FILE` (as MM4 does) **only when the file
exists**. Without it, MM5 builds exactly as upstream does.

The seed list itself is not committed: it lists ROM addresses, so MMMulti
treats it as ROM-derived. `tools/cycle_seeds.py` makes it on this PC.

## Apply and make the seed file

From a clean clone of the port at the base commit, with submodules checked
out:

```
git apply <path-to-MMMulti>/patches/mm5/mmmulti-cycle-seeds.patch
```

1. Build the developer build as usual (no seed file yet).
2. From the MMMulti folder, run every MM5 check with that build and merge the
   addresses it interpreted into the port's `cyc_seeds_usa.txt`:
   ```
   python tools/cycle_seeds.py --game mm5 --exe ports/MegaMan5NESRecomp/build-dev/MegaMan5Recomp.exe
   ```
3. Configure and build again (rerun CMake configure: a newly created seed
   file is picked up at configure time).
4. Repeat steps 2–3 until the script reports `0 new`. On 2026-12-21 one pass
   was enough.

To refresh the patch after more changes, save the output of
`git diff --ignore-submodules=all` in the port here.

## Results (2026-12-21)

The seed list from plan 2's check runs holds 5,408 addresses. With it:

- Every MM5 check runs 100.0% compiled (before: 81.2–85.3%); interpreted ROM
  cycles per check drop from 12–52 million to 0.
- All 21 checks pass, with the same results and frame hashes as before, on
  MM5's own nesrecomp and on the shared one (`5f75fee`).
- A second pass with the seeded build found no new addresses.
- The checks took 299 s instead of 321 s in all. Each check also includes an
  interpreter-only run, which seeds don't speed up, and play is capped at
  60 fps, so the gain is CPU headroom, not a visible change.

The checks don't visit every stage. Code that only runs elsewhere still uses
the interpreter until a run that reaches it is added (plan 2b, open
question 2, option B).
