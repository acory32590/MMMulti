# 2026-12-28 — Proto Man's own Rush Power and Jet suits (MM6)

**Status:** Reviewed 2026-12-28: the developer answered the three open
questions and added quick switching to the suits (goal 5). Comes next, before
the rest of plan 7 (developer, 2026-12-28). It doesn't depend on plan 7 or 8,
and plan 7's Jet suit check is then done on the finished suits. While art waits
for a review, plan 7 can go on. Chunks 1 and 2 are
done (see Outcome).

In MM6, Proto Man in a Rush suit is Mega Man's suit with Proto Man's head
drawn on top. While a suit is put on, the head floats, because it is drawn at
the standing position whatever the body is doing. This plan gives Proto Man
complete sprites for both suits. It also makes "Quick weapon switching" work
with the suits, for both characters.

## Goals

1. **Complete Proto Man sprites for the Power and Jet suits:** standing,
   running, jumping, climbing, sliding if the suit allows it, shooting or
   punching, flying (Jet), and being hurt.
2. **Putting a suit on and taking it off** shows Proto Man throughout, with no
   floating head.
3. **The same in every view:** solo, the shared view, the split view, and
   with "No sprite flicker" on or off.
4. **The new sprites change nothing but the picture:** movement, attacks, hit
   areas, energy and timing stay the cartridge's.
5. **"Quick weapon switching" includes the suits** (developer, 2026-12-28). L
   and R put a suit on, change suits and take one off, without the menu or a
   pause, and the sprites change with it at once. For Mega Man and Proto Man,
   solo and for each player in co-op.

## Non-goals

- A quick fix for the floating head before this plan (developer, 2026-12-28).
- New art for Mega Man, or for Proto Man outside the suits.
- The other five games; only MM6 has these suits.
- Punch, exhaust and charge effects. They stay the cartridge's, unless one no
  longer lines up with the new body.

## What exists today

- `mm6_proto_body` (`mm6_proto.c`) picks Proto Man's pose. In a suit it only
  asks for the head; `mm6_view_draw_adapter_head` (`mm6_view.c`) draws rows
  8–19 of his standing pose. `mm6_sprites.c` and `mm6_coop.c` call it too.
- His normal poses come from a credited sheet that belongs to the upstream
  port. The loader accepts only that exact file, with 6 colours and poses of
  at most 32×32 pixels. The suits need their own sheet and loader.
- The cartridge has about 50 frames for the two suits, including putting them
  on (animation table at `$8600`/`$8700` in bank `$20`). Some are shared or
  repeated. Chunk 2 makes the exact list.
- "Quick weapon switching" (`dispatch` and `safe_for` in `mm6_host.c`) goes
  through the ten weapon slots only, and turns itself off while a suit is on
  (`$9B` isn't 0). So a suit can't be put on, taken off or changed with L or R.
- The game's own menu keeps the suits apart from the weapons (`$9B`: 0 none,
  1 Jet, 2 Power) and offers only those the player has won. It won't change
  suits during a slide, and choosing a weapon takes the suit off. Holding a
  button skips the putting-on animation, so the game already has a way to
  change at once.

## Approach

### Quick switching

- **Order:** the Mega Buster, the weapons, the Power suit, the Jet suit, then
  back to the Mega Buster. R works as today until the last weapon, and one
  press of L from the Mega Buster reaches the suits. Suits and weapons the
  player hasn't won are skipped.
- **The change itself** does what the menu does when its animation is skipped:
  sets the suit, clears the weapon, loads the suit's graphics, colours and
  charge time, restarts the current pose, and cancels a held charge and the
  player's shots, as a weapon change does today.
- **When it is refused:** during a slide, as in the menu, and whenever switching
  is already refused (being hurt, defeated, or in a scene). Chunk 1 also checks
  changes on a ladder, in flight, under a low ceiling and in the middle of a
  punch, and refuses any that leave the player stuck or change the game's rules.
- **The putting-on animation** still plays when a suit is chosen in the menu.

### Who does what

The art is drafted by a second Claude agent; this session puts it in the game
and checks it (developer, 2026-12-28).

| Role | Where | Does |
|---|---|---|
| **Claude Art** | A new herdr tab named "Claude Art", in the same space as this session | Draws the frames and corrects them. Writes only in `build/MMMulti-art/` |
| **This session** | "Claude Dev" | Writes the brief, puts the art in the game, checks it, and sends corrections back |
| **Developer** | | Approves the look (chunk 3) and the finished suits by hand |

Rounds work like this:

1. This session opens the tab, starts the agent and sends it the brief.
2. The agent draws a batch and replies when it is done.
3. This session builds the game with it and compares every frame with the
   cartridge's: feet, body and hand positions, facing left and right, and
   jumps between neighbouring frames.
4. Problems go back to the agent as a list: frame, what is wrong, and by how
   many pixels, with a picture. Then steps 2–4 repeat.
5. A frame that is still wrong after three rounds goes to the developer.

If the agent asks for a permission, this session passes that question to the
developer and doesn't answer it.

### Art format

Each frame is a text grid, one character per pixel, with its anchor point and
size. The agent can write it, changes show up in a pull request, and it fits
in `patches/mm6/mmmulti.patch`, which holds text only. A small tool turns the
grids into pictures for review, and the build turns them into the game's data.

### Chunks

1. **Quick switching with the suits.** Its own pull request, because it needs no
   new art. Until chunk 6, Proto Man in a suit keeps today's drawing.
2. **Frame list and brief.** List every suit frame: which animation uses it,
   its size, anchor and how long it shows. Build the picture tool, and take
   reference pictures (they stay in `build/`). Write the brief.
3. **Look.** The agent draws standing, running and one attack for each suit.
   **Stops for the developer to approve the look.**
4. **Power suit.** All frames, in the game, corrected until the checks pass.
5. **Jet suit.** The same, with flying.
6. **Putting on and taking off,** both suits, from the menu and with L and R. The floating head ends here, and
   the old head drawing is removed.
7. **Checks and pull request,** then the developer's hand test.

Until a suit has all its frames, it keeps today's drawing, so the game never
shows a mix.

## Open questions

All three answered by the developer on 2026-12-28: each recommendation is
accepted.

1. **May the agent look at the cartridge's suit sprites?** `DESIGN.md` allows
   no graphics extracted from a ROM in this repository.
   *Recommendation:* yes, as a reference for pose, size and position only.
   Every pixel is drawn new, and a check reports any frame that matches a
   cartridge frame too closely. The reference pictures are never committed.
2. **How should the suits look?**
   *Recommendation:* the same suit shapes, so they are easy to recognise, with
   Proto Man's helmet, visor and scarf, and his red and grey where Mega Man's
   suits show blue. The scarf should move when he runs and flies.
3. **Should the jumping pose in a suit show Proto Man's shield?** The code that
   blocks small shots in mid-air doesn't check for a suit, so it seems to work
   there already, unseen. Chunk 2 confirms this in the game.
   *Recommendation:* if it does block, show the shield. Otherwise leave it out.
   *Added by the developer, 2026-12-28:* the jumping and falling frames of both
   suits also need a version without the shield, for when the Proto Man mod's
   "Character behavior" is set to "Mega Man behavior (reskin)".

## Affected games

MM6 only.

| File | Change |
|---|---|
| `mm6_host.c`, the mod's `manifest.toml` | Quick switching: include the suits, and say so in the mod's description |
| `mm6_proto.c`, `mm6_proto.h` | Choose the suit pose from the cartridge's current frame; add the art to the online version check |
| `mm6_view.c`, `mm6_sprites.c`, `mm6_coop.c` | Draw the whole body in place of the head |
| New art file and loader | The suit frames |
| `tools/coop_pictures.py` | Suit cases check the whole body |

Online play compares both players' art, and quick switching must behave the
same on both sides, so both players need the same build. Save
states should stay compatible, because the pose is worked out each frame.

## Testing

- **Quick switching:** through the whole order with L and with R; with no suit,
  one suit and both; as each character, solo and as each player in co-op. The
  result must match choosing the same thing in the menu: suit, weapon, colours,
  graphics and charge time. The partner's suit, weapon and colours must not
  change. Also standing, running, jumping, on a ladder, sliding and flying.
- **Every frame covered:** each suit animation from chunk 2's list has a Proto
  Man frame, and none falls back to Mega Man's.
- **Position:** for each frame, facing both ways, the feet and body line up
  with the cartridge's within 1 pixel, except where the brief says otherwise.
- **Putting on and taking off,** frame by frame, for each player: the head is
  never away from the body.
- **Shield, in both suits:** the jumping and falling picture shows it when Proto
  Man plays as himself, and a small shot is blocked. With "Mega Man behavior
  (reskin)", the picture has no shield and the shot hits. Solo, as
  each player in co-op, and after changing the setting.
- **Views:** solo, shared and split, "No sprite flicker" on and off, at the
  screen edges, and behind scenery.
- **Hits:** the white burst still shows (`tools/coop_pictures.py`).
- **Nothing else changed:** all MM6 checks pass and match the previous run.
- **By hand:** a stage with each suit, as each player.

## Outcome

**Chunk 1, quick switching:** done 2026-12-28, see `patches/mm6/README.md`.

**Chunk 2, frame list and brief:** done 2026-12-28.

**Chunk 3, the look:** drawn 2026-12-28 (12 frames, one round of corrections),
approved by the developer the same day.

**Chunks 4 to 6, both suits and the scenes:** done 2026-12-28, see `patches/mm6/README.md`.
87 frames: 28 Power and 23 Jet for play, 20 and 16 for the scenes. The art's home is
`mm6_suit_art.h` in the port. The old head drawing is removed.

**Chunk 7:** checks done (see the patch README). The developer tested both suits by hand on 2026-12-28 and approved them.

From chunk 2:

- `tools/suit_art.py` reads the cartridge's suit frames from the player's own
  ROM (pictures stay in `build/`), draws the text-grid art beside them, and
  checks position and likeness.
- The cartridge has 55 Jet and 64 Power frames, counting the menu's
  suit-up scenes. In play it uses 22 and 27 of them, plus the shared white hit
  burst, which stays. In the scenes, Rush and the beam stay the cartridge's; Proto Man's
  own frames there, and the white flashes in his shape, are for chunk 6.
- Mega Man's suits are red and white, with no blue. So Proto Man's are set
  apart by grey in place of white, his helmet and visor, and the scarf.
- His mid-air shield does block in both suits (tested in the game), so the
  jumping and falling frames show it. Each suit's frame has two versions, with
  and without the shield. The game shows the shield only when it would block:
  never when he plays like Mega Man, attacks in the air or is hurt.
