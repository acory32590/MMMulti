# 2026-12-28 — Proto Man's own Rush Power and Jet suits (MM6)

**Status:** Draft, 2026-12-28, waiting for review. Starts after plan 7 and
before plan 9 (four-player co-op); it doesn't depend on plan 8.

In MM6, Proto Man in a Rush suit is Mega Man's suit with Proto Man's head
drawn on top. While a suit is put on, the head floats, because it is drawn at
the standing position whatever the body is doing. This plan gives Proto Man
complete sprites for both suits.

## Goals

1. **Complete Proto Man sprites for the Power and Jet suits:** standing,
   running, jumping, climbing, sliding if the suit allows it, shooting or
   punching, flying (Jet), and being hurt.
2. **Putting a suit on and taking it off** shows Proto Man throughout, with no
   floating head.
3. **The same in every view:** solo, the shared view, the split view, and
   with "No sprite flicker" on or off.
4. **Nothing but the picture changes:** movement, attacks, hit areas, energy
   and timing stay the cartridge's.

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
  repeated. Chunk 1 makes the exact list.

## Approach

### Who does what

The art is drafted by a second Claude agent; this session puts it in the game
and checks it (developer, 2026-12-28).

| Role | Where | Does |
|---|---|---|
| **Claude Art** | A new herdr tab named "Claude Art", in the same space as this session | Draws the frames and corrects them. Writes only in `build/claude-art/` |
| **This session** | "Claude Dev" | Writes the brief, puts the art in the game, checks it, and sends corrections back |
| **Developer** | | Approves the look (chunk 2) and the finished suits by hand |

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

1. **Frame list and brief.** List every suit frame: which animation uses it,
   its size, anchor and how long it shows. Build the picture tool, and take
   reference pictures (they stay in `build/`). Write the brief.
2. **Look.** The agent draws standing, running and one attack for each suit.
   **Stops for the developer to approve the look.**
3. **Power suit.** All frames, in the game, corrected until the checks pass.
4. **Jet suit.** The same, with flying.
5. **Putting on and taking off,** both suits. The floating head ends here, and
   the old head drawing is removed.
6. **Checks and pull request,** then the developer's hand test.

Until a suit has all its frames, it keeps today's drawing, so the game never
shows a mix.

## Open questions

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
   there already, unseen. Chunk 1 confirms this in the game.
   *Recommendation:* if it does block, show the shield. Otherwise leave it out.

## Affected games

MM6 only.

| File | Change |
|---|---|
| `mm6_proto.c`, `mm6_proto.h` | Choose the suit pose from the cartridge's current frame; add the art to the online version check |
| `mm6_view.c`, `mm6_sprites.c`, `mm6_coop.c` | Draw the whole body in place of the head |
| New art file and loader | The suit frames |
| `tools/coop_pictures.py` | Suit cases check the whole body |

Online play compares both players' art, so both need the same build. Save
states should stay compatible, because the pose is worked out each frame.

## Testing

- **Every frame covered:** each suit animation from chunk 1's list has a Proto
  Man frame, and none falls back to Mega Man's.
- **Position:** for each frame, facing both ways, the feet and body line up
  with the cartridge's within 1 pixel, except where the brief says otherwise.
- **Putting on and taking off,** frame by frame, for each player: the head is
  never away from the body.
- **Views:** solo, shared and split, "No sprite flicker" on and off, at the
  screen edges, and behind scenery.
- **Hits:** the white burst still shows (`tools/coop_pictures.py`).
- **Nothing else changed:** all MM6 checks pass and match the previous run.
- **By hand:** a stage with each suit, as each player.

## Outcome

Not started.
