# 2026-12-22 — Four-player co-op design

**Status:** Draft, 2026-12-22. Split from plan 5 (goals 4 and 5). Starts
after plan 5b (the combined program), plan 6 (the co-op rules in every
game) and plan 6b (Proto Man's Rush suits in MM6).

Every port has 2-player co-op of the same design (plan 4): each player has a
personal copy of the player-owned RAM, the game's world code runs once per
frame, and the partner runs a private step. This plan designs the move to
four players, per game, and the order of the work. It implements nothing;
it produces one implementation plan per game.

## Goals

1. **Roster:** up to four players, each choosing Mega Man or Proto Man
   (DESIGN.md, Features: Local co-op, four players).
2. **Seats and input:** four local seats; online seats on top (DESIGN.md:
   netplay two players first, then four). The engine allows it: recomp-net
   handles up to 8 peers (`RNET_LOBBY_MAX_PLAYERS`) and the host up to 8
   pads (`CYC_INPUT_MAX_PADS`).
3. **Work per game,** from plan 4's two-player counts: the limit is each
   game's co-op code, with 26–58 two-element arrays, 18–44 two-player
   loops, and 7–60 "the other player" expressions per game. The design says,
   per game, how each kind generalises (the camera between four players,
   room-exit waiting, respawn, the HUD, contact and damage).
4. **Memory and slots:** no NES object slots are needed, since each player's
   slots are already saved per player; each added player costs one more
   personal copy (384–768 bytes, by game). Confirm per game.
5. **Netplay and save states:** each game's netplay settings record and
   co-op save-state records (plan 4, goal 4 table) grow by seat; versions
   bump.
6. **P1–P4 labels** above each player, drawn in the compositor layer used by
   No sprite flicker, so they use no NES sprite slots and can't desync
   netplay.
7. **Separate E-tanks in every game,** as MM2's co-op option (developer,
   2026-12-27; left out of plan 6).
8. **Settle MM1's netplay test items** (PLANS.md): 5 (`coop/net_admission`,
   recovery after a refused online join) and 10 (`coop/net_seat`, online
   co-op over LAN with lag).

## Non-goals

- Writing the 4-player code: each game gets its own implementation plan
  from this one.
- The co-op rules themselves (plan 6) and plan 4's open cells (plan 7).

## Approach

1. Start from MM2, the most mature: map each two-player site in its co-op
   to what it becomes with four players, and group them into patterns.
2. Check the patterns against the other five, which share the design
   (MM1–MM3 project personal RAM; MM4–MM6 add personal execution contexts
   and a "scene" camera; plan 4, Outcome).
3. Design the shared parts once: the roster in the launcher, seats and
   input, netplay seat admission, the labels.
4. Write one implementation plan per game, in the agreed order (open
   question 1).

## Open questions

1. **Order of the games.** With plan 4's maturity ratings: MM2, then MM1
   and MM5 (Partial), then MM4, MM6 and MM3 (Thin; MM3 last because of
   question 2). *Recommendation:* this order.
2. **Co-op requires No sprite flicker, but MM3 has none.** DESIGN.md makes
   No sprite flicker a requirement of co-op, built first; no port enforces
   it, and MM3 has no such feature (its widescreen has its own compositor,
   `mm3_widescreen.c`). *Options:* (a) build No sprite flicker for MM3
   before its 4-player work, giving it the compositor layer for P1–P4
   labels too; (b) exempt MM3 and draw its labels another way; (c) drop the
   requirement everywhere. *Recommendation:* (a), so every game follows the
   same rule.
3. **Camera with four players:** the shared view today keeps two players
   in frame. With four, the camera can't always fit everyone. *Options:*
   (a) follow the group's average and limit how far apart players can get,
   as with two; (b) follow the leader and pull stragglers along. To be
   designed per game; the question is which to try first.
   *Recommendation:* (a), the closest to how the games work now.

## Affected games

All six.

## Testing

The design cites its evidence (plan findings, files and lines, counts). Each
game's implementation plan defines its own tests.

## Outcome

(Filled in afterwards.)
