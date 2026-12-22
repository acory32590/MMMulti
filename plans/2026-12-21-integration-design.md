# 2026-12-21 — Integration design: one program, six games, four players

**Status:** Draft (round 1). Starts after plans 2, 3 and 4.

Moved here from `plans/2026-12-15-upstream-survey.md`, task 10. Approach A is
decided: six title modules linked against one shared nesrecomp, with per-game
code taken from the upstream ports.

## Goals

Write up, with evidence from plans 2–4, how MMMulti becomes one program:

1. **One nesrecomp and one recomp-ui version** for all six games (from plan
   2), and how they are pinned and patched.
2. **How each game's code comes in** from its port: submodules plus patches,
   or vendored copies; how six title modules link into one executable;
   how the game is chosen at startup.
3. **One launcher** for six games (from plan 4): game select, per-game
   ROM check, mods and settings.
4. **4-player co-op:** the roster (every player picks Mega Man or Proto Man),
   per-seat input and netplay settings, the object-slot budget, and the work
   per game (from plan 4's comparison). Every port already has 2-player
   co-op.
5. **P1–P4 indicators** drawn in the compositor layer used by No sprite
   flicker, so they use no NES sprite slots and can't desync netplay.
6. **MMMulti defaults that differ from upstream:** full-session logging on by
   default, widescreen off by default, co-op requiring No sprite flicker, and
   the co-op rules in DESIGN.md (transitions, respawn, fast forward) in every
   game.
7. **Update DESIGN.md's roadmap** into a sequence of implementation plans.
8. **Build settings** (from plan 2's issues, agreed 2026-12-21):
   - developer builds set `-DNESRECOMP_DEBUG_TCP=ON` explicitly, because
     `5f75fee`'s `AUTO` turns the TCP debug server off in windowed Release
     builds and the test scripts need it;
   - games are compiled one at a time, not in parallel, to avoid the MSVC
     out-of-memory internal compiler error seen in plan 2.

## Non-goals

- Implementing any of it. This plan produces the design and the roadmap.

## Inputs

| From | Needed for |
|------|------------|
| Plan 2: builds and the shared nesrecomp result | goals 1 and 2 |
| Plan 3: verified disassemblies and symbols | goal 4 (patching each game's 6502 code) |
| Plan 4: co-op and launcher comparison | goals 3, 4 and 5 |
| `patches/mm2/` and the MM2 playtests | goal 6, and the template for porting fixes |

## Open questions

1. **If one nesrecomp version doesn't work for all six** (plan 2): pin a
   different version, or allow one per game inside one program?
   *Answered by plan 2:* `5f75fee` works for all six, so this question is
   closed.
2. **Submodules or vendored copies** of the ports' game code? Submodules keep
   the upstream history and the pin-and-patch workflow; vendoring makes
   larger changes easier. To be weighed with plan 4's findings.
3. **Order of the games** for 4-player co-op: MM2 first (most mature and
   playtested), then the rest by plan 4's maturity ratings?

## Affected games

All six.

## Testing

The design cites its evidence (plan findings, files and lines, counts). The
implementation plans it produces each define their own tests.

## Outcome

(Filled in afterwards.)
