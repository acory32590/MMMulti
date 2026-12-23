# 2026-12-21 — Integration design: one program, six games, four players

**Status:** Draft (round 2, 2026-12-22): updated after plans 2–4 finished;
see "Review, 2026-12-22". Waiting for review.

Moved here from `plans/2026-12-15-upstream-survey.md`, task 10. Approach A is
decided: six title modules linked against one shared nesrecomp, with per-game
code taken from the upstream ports.

**Starting point (2026-12-22).** Plans 2, 2b, 3 and 4 are done:

- **nesrecomp:** all six ports build and pass their checks on `5f75fee`
  (plan 2). MM2 already uses it, and `patches/mm2/nesrecomp.patch` applies
  to it cleanly.
- **recomp-ui:** the five other ports build and pass identically on MM2's
  `cd56e05` plus `patches/mm2/recomp-ui.patch` (plan 4, goal 3).
- **Symbols:** verified disassemblies and `symbols.sym` exist for all six;
  use ours for MM1–MM5 and the port's own names for MM6 (plan 3).
- **Co-op:** every game has 2-player co-op of the same design. Each needs
  the same three MMMulti fixes (checkpoint-respawn option, disable fast
  forward, menu order). Maturity: MM1, MM2, MM5 Partial; MM3, MM4, MM6 Thin
  (plan 4, PLANS.md).

## Goals

Write up, with evidence from plans 2–4, how MMMulti becomes one program:

1. **One nesrecomp and one recomp-ui version** for all six games, and how
   they are pinned and patched: nesrecomp `5f75fee` plus MM2's patch, and
   recomp-ui `cd56e05` (or newer) plus MM2's patch (plans 2 and 4).
2. **How each game's code comes in** from its port: submodules plus patches,
   or vendored copies; how six title modules link into one executable;
   how the game is chosen at startup. What exists to build on:
   - nesrecomp can already put several compiled programs in one executable:
     `nesrecomp_add_cycle_image` (`runner/cyc/project.cmake:501`) compiles
     each ROM image under a symbol prefix (`prepare_project.py
     --program-prefix`) and the launcher picks one
     (`cyc_native_program_select`). It is built for regional dumps of **one**
     game, sharing one game's configuration and hand-written code.
   - The ports' hand-written C mostly doesn't clash: of 912 external function
     names across the six, only one is defined by more than one game,
     `cyc_host_extras`, the single hook through which a game adds its
     picture, menu rows and options to the host
     (`runner/cyc/cyc_host_extras.h`). One program needs a dispatcher there,
     plus a way to register each game's mods and hooks only for the game
     being played.
3. **One launcher** for six games: game select, per-game ROM check, mods
   and settings. recomp-ui `cd56e05` adds what this needs (plan 4, goal 3):
   the launcher can run on a window the program owns
   (`recomp_launcher_run_on_window`), a shared save-state browser, and
   online lobbies that keep the whole mod list (it was cut at 512 bytes).
   nesrecomp `5f75fee` uses none of them yet.
4. **4-player co-op:** the roster (every player picks Mega Man or Proto Man),
   per-seat input and netplay settings, the object-slot budget, and the work
   per game (from plan 4's comparison). Every port already has 2-player
   co-op. From plan 4:
   - the engine allows it: recomp-net handles up to 8 peers
     (`RNET_LOBBY_MAX_PLAYERS`) and the host up to 8 pads
     (`CYC_INPUT_MAX_PADS`);
   - the limit is each game's co-op code: 26–58 two-element arrays, 18–44
     two-player loops, and 7–60 "the other player" expressions per game;
   - no NES object slots are needed: each player's slots are already saved
     per player, so each added player costs one more personal copy
     (384–768 bytes, by game);
   - each game's netplay settings record and save-state records grow by
     seat (plan 4, goal 4 table).
5. **P1–P4 indicators** drawn in the compositor layer used by No sprite
   flicker, so they use no NES sprite slots and can't desync netplay. MM3
   has no No sprite flicker feature (plan 4), so it has no such layer; see
   open question 4.
6. **MMMulti defaults that differ from upstream:** full-session logging on by
   default, widescreen off by default, co-op requiring No sprite flicker, and
   the co-op rules in DESIGN.md (transitions, respawn, fast forward) in every
   game. Plan 4 found:
   - no port's co-op requires No sprite flicker today (they all require
     Proto Man), and MM3 has none (open question 4);
   - the respawn rule is met but always on in MM1 and MM3–MM6; the option,
     fast-forward blocking and menu order are missing there, and MM2's
     patches are the template (plan 4, "MM2 fixes in the other games").
7. **Update DESIGN.md's roadmap** into a sequence of implementation plans.
   It also places the work earlier plans left open:
   - plan 4's unknown cells, which need longer runs (MM1/MM6 instant room
     loading, MM4 leftward exits, MM3 camera re-centring, MM6 shared-view
     terrain, partner revival after a stage clear in MM2–MM6);
   - the MM1 test items (PLANS.md): 4 (update the test), 5 and 10
     (netplay), 6, 7, 8 and 11 (widescreen; 11 needs Pillow, not installed);
   - the hand retests of the MM1 and MM5 fixes, and MM5's optional
     full-play-through seeds (PLANS.md).
8. **Build settings** (from plan 2's issues, agreed 2026-12-21):
   - developer builds set `-DNESRECOMP_DEBUG_TCP=ON` explicitly, because
     `5f75fee`'s `AUTO` turns the TCP debug server off in windowed Release
     builds and the test scripts need it;
   - games are compiled one at a time, not in parallel, to avoid the MSVC
     out-of-memory internal compiler error seen in plan 2;
   - the TCP setting matters in every build folder: plan 4's recomp-ui
     builds left it on `AUTO` and MM1's `coop-view_window` failed until it
     was set.
9. **Symbols for patching** (from plan 3): use our `symbols.sym` for
   MM1–MM5 and the port's own names for MM6. `symbols.sym` keys on the
   16-bit address only, so banked addresses ($8000–$BFFF) can show another
   bank's name; look them up in the `.lbl` files (plan 4, goal 1).

## Non-goals

- Implementing any of it. This plan produces the design and the roadmap.

## Inputs

| From | Needed for |
|------|------------|
| Plan 2: builds and the shared nesrecomp result | goals 1 and 2 |
| Plan 3: verified disassemblies and symbols | goals 4 and 9 (patching each game's 6502 code) |
| Plan 4: co-op and launcher comparison, maturity ratings | goals 1, 3, 4, 5, 6 and 7 |
| PLANS.md: open retests, MM1 test items, Pillow | goal 7 |
| `patches/mm2/` and the MM2 playtests | goal 6, and the template for porting fixes |

## Open questions

1. **If one nesrecomp version doesn't work for all six** (plan 2): pin a
   different version, or allow one per game inside one program?
   *Answered by plan 2:* `5f75fee` works for all six, so this question is
   closed.
2. **Submodules or vendored copies** of the ports' game code? Submodules keep
   the upstream history and the pin-and-patch workflow; vendoring makes
   larger changes easier. Plan 4's evidence: today's patches are small (MM1
   15 changed lines, MM5 76, MM2 148 plus 21 for nesrecomp and recomp-ui),
   but 4-player co-op touches every two-player site in every game's co-op
   (goal 4), which will be far larger than a patch file handles well.
   *Options:* (a) submodules plus patches throughout; (b) submodules plus
   patches for integration, then **forks** of the six ports in your GitHub
   account for 4-player work (history kept, upstream changes merged in when
   wanted); (c) vendor the game code now. *Recommendation:* (b). Forking
   creates public or private repos in your account, so it would be your
   call when the time comes.
3. **Order of the games** for 4-player co-op: MM2 first (most mature and
   playtested), then the rest by plan 4's maturity ratings? With the ratings
   in: MM2, then MM1 and MM5 (Partial), then MM4, MM6 and MM3 (Thin; MM3
   last because of question 4). *Recommendation:* this order.
4. **Co-op requires No sprite flicker, but MM3 has none.** DESIGN.md makes
   No sprite flicker a requirement of co-op, built first; no port enforces
   it, and MM3 has no such feature (its widescreen has its own compositor,
   `mm3_widescreen.c`). *Options:* (a) build No sprite flicker for MM3
   before its 4-player work, giving it the compositor layer for P1–P4
   labels too; (b) exempt MM3 and draw its labels another way; (c) drop the
   requirement everywhere. *Recommendation:* (a), so every game follows the
   same rule.
5. **A two-game prototype build?** The goal 2 evidence suggests one
   executable is feasible, but nobody has linked two different games
   together. *Options:* (a) as part of this plan, a local-only build of MM2
   and MM4 in one executable through the multi-image path, nothing
   committed, to confirm the design before writing it down; (b) leave it to
   the first implementation plan. *Recommendation:* (a): it's short, and it
   would show early whether the multi-image path needs changes in
   nesrecomp.

## Affected games

All six.

## Review, 2026-12-22

Round 2, after plans 2–4 finished:

- Added the starting point, and plan 2–4 evidence to every goal (versions,
  multi-image support, launcher API, player limits, two-player counts, MM3's
  missing No sprite flicker).
- Goal 7 now places the work earlier plans left open; goal 8 adds the TCP
  setting lesson from plan 4; new goal 9 on symbols.
- Open question 2 has options and a recommendation; question 3 uses the
  maturity ratings; new questions 4 (MM3 and No sprite flicker) and 5 (a
  prototype build).
- Non-goals unchanged: this plan designs; it implements nothing (question 5
  is a throwaway build for evidence).

## Testing

The design cites its evidence (plan findings, files and lines, counts). The
implementation plans it produces each define their own tests.

## Outcome

(Filled in afterwards.)
