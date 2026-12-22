# MM5 changes

This patch holds MMMulti's changes to
[MegaMan5NESRecomp](https://github.com/mstan/MegaMan5NESRecomp): a locally
made cycle seed file, so MM5 runs fully compiled like the other five ports
(plan `plans/2026-12-21-mm5-cycle-seeds.md`), and fixes from the first MM5
co-op playtest (2026-12-21). They are MMMulti's own changes and are not sent
upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti.patch` | the port | `8ae23be308320e1db84b489289e4e7fc46d556c6` (v0.3.0) |

The base commit is pinned in `upstream.toml`. The patch holds source changes
only, no ROM data. `tools/check_pins.py` confirms that the port is at its pin
with exactly this patch applied.

## Apply

From a clean clone of the port at the base commit, with submodules checked
out:

```
git apply <path-to-MMMulti>/patches/mm5/mmmulti.patch
```

Then make the seed file (below) and build as usual. To refresh the patch
after more changes, save the output of `git diff --ignore-submodules=all` in
the port here.

## Cycle seeds

nesrecomp compiles ahead of time the code it finds by following the ROM. Code
reached only through jump tables runs in the interpreter instead, which is
slower. A seed file lists that code's addresses so the build compiles it too.
The other five ports ship one; MM5 has none.

The patch makes MM5's `CMakeLists.txt` pass `cyc_seeds_usa.txt` from the port
folder as the build's `SEED_FILE` (as MM4 does) **only when the file
exists**. Without it, MM5 builds as upstream does, with less compiled.

The seed list itself is not committed: it lists ROM addresses, so MMMulti
treats it as ROM-derived. `tools/cycle_seeds.py` makes it on this PC:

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

Results (2026-12-21): the list holds 5,408 addresses. Every MM5 check runs
100.0% compiled (before 81.2–85.3%), with the same results and frame hashes
on MM5's own nesrecomp and on the shared one (`5f75fee`). In the playtest,
99.9% of 12,760 frames of play ran compiled. The checks don't visit every
stage; code that only runs elsewhere still uses the interpreter (plan 2b,
open question 2, option B).

## Co-op fixes

Found in the first MM5 co-op playtest (two players, widescreen off,
no-flicker on). Addresses and names are from plasticsmoke's MM5 disassembly
(`megaman5-disassembly-ca65`). Replaying the playtest on builds with and
without the seed file matched the recording on every frame: none of these
come from the seeds.

| Fix | Where | Cause |
|-----|-------|-------|
| **Boss intro sprites draw correctly:** Star Man's lower half was scrambled during his intro. | `mm5_wide.c`, `mm5_coop.c` | With no-flicker (and in co-op), the mods redraw each actor from a scratch run of the per-actor renderer (`$DFC3`) and capture its tiles with the CHR banks it leaves. The native pass `entity_render_all` (`$DF5E`) marks R2/R4/R5 unclaimed (`$FF`) and ends (`$DFB8`) by giving an unclaimed R5 the bank after R4; the scratch run never reaches that tail, so R5 tiles were read from bank `$FF`. Both captures now apply that tail. |
| **Music keeps playing when one player dies and the other survives.** | `mm5_coop.c`, `game.toml` | Both player deaths queue sound op `$F0` (stop everything) before the death sound: damage (`$1C:8332`) and pits (`$E025`). Alone, the stage restart restarts the music; in co-op the survivor played on in silence. A new hook on `queue_sound_param` (`$EC5B`, id `mm5.coop.death-music`) drops that op, recognised by its return address (`$8336` with bank `$1C` mapped, or `$E03B`), only while the other player is alive. The death sound still plays, and a full wipe still stops the music before the retry. The hook also runs inside the partner's private update, so the partner's death is covered. |
| **No black strip or broken terrain in the shared co-op view:** a box around P1's area, visible as Proto Man pulled the camera. | `mm5_wide.c`, `mm5_view.c` | The shared view centres between the players and places the console's 256-pixel picture (which follows P1) inside terrain rebuilt from the level map. MM5 hides its leftmost 8 columns (PPUMASK) while it draws the next scroll column there; placed mid-screen, that column showed as a black strip with half-drawn tiles. It is now rebuilt from the level map like the margins. The sprite clip for those columns now applies only at the real left edge of the picture, so sprites (Proto Man included) are no longer cut in that strip. |

The co-op state layout is unchanged, so existing save states still load. The
new hook changes the game's mod identity, so recordings and online sessions
are per build, as usual.

## Testing (2026-12-21)

- **Playtest replays:** the boss intro and the shared-view seams were
  compared picture by picture before and after: the intro now matches the
  console's own picture exactly (0 pixels differ), and the strip is gone with
  Proto Man fully drawn. Both recorded deaths (Mega Man at frame 6193, Proto
  Man at 8685) now keep the music: near-silent 50 ms windows after the death
  fell from 40% to 15% and from 23% to 0%; audio before the death is
  identical. Picture fixes don't change game state, so those segments still
  match the recording frame for frame.
- **MM5 checks:** 21 of 21 pass. Against plan 2b's run, 17 are unchanged and
  4 differ from the first co-op death with a living partner, as intended:
  `coop-checkpoint` and `coop-combat` (contact deaths), `coop-pit` (a pit
  death) and `coop-boss` (the first death of a full wipe). Native and
  interpreter still match in all four.
- `check_pins` passes; the patch applies to a clean checkout of the base
  commit.

Replay hashes cover the console's state, not what the compositor draws or
the partner's personal state, so retest by hand: a boss intro, a co-op death
with the partner surviving (damage and pit), and the shared view with the
players apart, at the left and right edges.
