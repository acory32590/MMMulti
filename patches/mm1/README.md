# MM1 co-op fixes

This patch holds MMMulti's changes to
[MegaMan1NESRecomp](https://github.com/mstan/MegaMan1NESRecomp), found in the
first MM1 co-op playtest (2026-12-21, co-op with widescreen). They are
MMMulti's own changes and are not sent upstream.

| Patch | Applies to | Base commit |
|-------|------------|-------------|
| `mmmulti-coop-fixes.patch` | the port | `5fabffc085960b4e892a7932e11cf5b87df82a3f` (v0.3.0) |

The base commit is pinned in `upstream.toml`. The patch holds source changes
only, no ROM data. `tools/check_pins.py` confirms that the port is at its pin
with exactly this patch applied.

## Apply

From a clean clone of the port at the base commit, with submodules checked
out:

```
git apply <path-to-MMMulti>/patches/mm1/mmmulti-coop-fixes.patch
```

Then build as usual. To refresh the patch after more changes, save the output
of `git diff --ignore-submodules=all` in the port here.

## What it changes

Addresses and names are from plasticsmoke's MM1 disassembly
(`megaman1-disassembly-ca65`).

| Fix | Where | Cause |
|-----|-------|-------|
| **A refill keeps a held charge:** picking up energy while charging no longer fires the charged shot when the refill ends. | `mm1_charge.c` | At the end of a refill MM1 clears the held buttons (`refill_done` stores 0 in `controller_1`, `$14`), so for one frame B looks released. The charge code read that as a release and fired. The charge now notes a refill (`$AD`) while charging and keeps the charge through that one frame. Uses the spare byte in the charge record, so save states keep their format. |
| **Partner revives properly after a stage clear:** a partner who was dead when the stage was cleared now arrives and can move at the next stage. They were frozen in the arrival pose until the other player died. | `initialize` in `mm1_coop.c` | At stage start the partner is cloned from P1's actor. After a boss clear MM1 can leave P1's slot-0 animation timer (`ent_timer`, `$6A0`) above zero. The game's main loop counts it down for P1, but the partner's update runs in isolation and never does, so the partner's teleport-in animation never finished. The partner's timer now starts at zero. |

**Mods page (plan 6):** the Gameplay mods are in the order agreed for every
game, and mods have the same names as in the other games: "Slowdown reduction"
(was "Reduce slowdown") and the package "Mega Man 4 Backports" (was "Mega Man 4
Abilities"). Only `manifest.toml` files change.

## Testing

- **Replays of the playtest** (`build/diagnostics_backup/1`, local): the
  three recorded refill shots (frames 16171, 16419, 24983) no longer fire;
  each replay changes at exactly that frame, and continuing from there the
  charge stays full while B is held. At the Guts Man stage start (frame 29927)
  the partner now goes through the arrival poses and walks with the recorded
  input.
- **Automated checks:** all 59 MM1 checks (`tools/port_checks.py`) give the
  same results and frame hashes as the unpatched build.
- **Replay comparisons don't cover the partner's own state.** It lives in the
  co-op module, outside the console memory that replays compare, so a matching
  replay doesn't show the partner behaved the same. The partner check above
  used the co-op report instead.
- **Retest by hand:** both fixes, in co-op and (for the charge) solo.
