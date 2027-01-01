# 2026-12-22 — Eight-player co-op design

**Status:** Draft, waiting for review. Written 2026-12-22 for four players;
raised to **eight** for v1.0 on 2027-01-01 (developer). Split from plan 5
(goals 4 and 5). Starts after plan 5b (the combined program), plan 6 (the co-op
rules in every game) and plan 6b (Proto Man's Rush suits in MM6).

Every port has 2-player co-op of the same design (plan 4): each player has a
personal copy of the player-owned RAM, the game's world code runs once per
frame, and the partner runs a private step. This plan designs the move to
up to eight players, per game, and the order of the work. It implements nothing;
it produces one implementation plan per game.

## Goals

1. **Roster:** up to eight players, each choosing Mega Man or Proto Man
   (DESIGN.md, Features: Co-op, eight players). Several players can be the same
   character.
2. **Seats and input:** lobbies for up to eight players, online and on a local
   network, and the same eight on one computer if enough controllers are
   connected (open question 4). The engine doesn't allow this yet; see
   "Engine limits".
3. **Work per game,** from plan 4's two-player counts: the limit is each
   game's co-op code, with 26–58 two-element arrays, 18–44 two-player
   loops, and 7–60 "the other player" expressions per game. The design says,
   per game, how each kind generalises (the camera between eight players,
   room-exit waiting, respawn, the HUD, contact and damage).
4. **Memory and slots:** no NES object slots are needed, since each player's
   slots are already saved per player; each added player costs one more
   personal copy (384–768 bytes, by game), so about 3-6 KB for eight. Confirm
   per game.
5. **Netplay and save states:** each game's netplay settings record and
   co-op save-state records (plan 4, goal 4 table) grow by seat; versions
   bump.
6. **P1–P8 labels** above each player, drawn in the compositor layer used by
   No sprite flicker, so they use no NES sprite slots and can't desync
   netplay.
7. **Separate E-tanks in every game,** as MM2's co-op option (developer,
   2026-12-27; left out of plan 6).
8. **Settle MM1's netplay test items** (PLANS.md): 5 (`coop/net_admission`,
   recovery after a refused online join) and 10 (`coop/net_seat`, online
   co-op over LAN with lag).
9. **Speed with eight players.** Every added player is one more step of the
   game's player code each frame. Online, rollback repeats several frames at
   once, so that cost is multiplied. Measure it early, on one game.

## Non-goals

- Writing the code for more players: each game gets its own implementation plan
  from this one.
- The co-op rules themselves (plan 6) and plan 4's open cells (plan 7).
- Chaos Coop (v2.0): more than eight players, or a screen for each player.

## Engine limits (checked 2027-01-01)

Going from four to eight is more than a bigger number: several parts stop at
four today.

| Part | Limit today | Where |
|---|---|---|
| Co-op code in every game | **2** | the six ports (goal 3) |
| Players the engine reads controls for | 2 as built, at most **4** | `CYC_INPUT_PLAYERS`, `cyc_input.h` |
| Players in an online match | at most **4** | `nes_netplay.c`, `cyc_net.c` |
| LAN and Direct Join rooms | **2** as used, **4** in the newer kind | `RNET_LAN_ROOM_MAX`, `lan_room.h` |
| Online lobbies and rollback | **8** | `RNET_LOBBY_MAX_PLAYERS`, `RNET_RB_MAX_SLOTS` |
| Controllers on one computer | **8** | `CYC_INPUT_MAX_PADS` |
| Launcher's players and lobby rows | **8** | `RECOMP_LAUNCHER_MAX_PLAYERS` |

- The engine's own tests went up to 4 players online. None was run with 8.
- The limits in `nesrecomp` can be raised in our patch. The LAN one is in
  `recomp-net`, a submodule MMMulti keeps unmodified (open question 5).
- Eight is also the most `recomp-net` allows, so v1.0 uses all of it.

## Approach

1. Start from MM2, the most mature: map each two-player site in its co-op
   to what it becomes with up to eight players, and group them into patterns.
2. Check the patterns against the other five, which share the design
   (MM1–MM3 project personal RAM; MM4–MM6 add personal execution contexts
   and a "scene" camera; plan 4, Outcome).
3. Design the shared parts once: the roster in the launcher, seats and
   input, netplay seat admission, the labels, and the engine limits above.
4. **Test the risky parts early in MM2:** eight players' speed and rollback
   cost, and what eight characters and their shots do to one screen.
5. Write one implementation plan per game, in the agreed order (open
   question 1). Write the code for any number of players up to eight, not for
   four first, so nothing is done twice.

## Open questions

1. **Order of the games.** With plan 4's maturity ratings: MM2, then MM1
   and MM5 (Partial), then MM4, MM6 and MM3 (Thin; MM3 last because of
   question 2). *Recommendation:* this order.
2. **Co-op requires No sprite flicker, but MM3 has none.** DESIGN.md makes
   No sprite flicker a requirement of co-op, built first; no port enforces
   it, and MM3 has no such feature (its widescreen has its own compositor,
   `mm3_widescreen.c`). *Options:* (a) build No sprite flicker for MM3
   before its work for more players, giving it the compositor layer for P1–P8
   labels too; (b) exempt MM3 and draw its labels another way; (c) drop the
   requirement everywhere. *Recommendation:* (a), so every game follows the
   same rule.
3. **Camera with eight players:** the shared view today keeps two players
   in frame. With up to eight, the camera can't always fit everyone. *Options:*
   (a) follow the group's average and limit how far apart players can get,
   as with two; (b) follow the leader and pull stragglers along. To be
   designed per game; the question is which to try first.
   *Recommendation:* (a), the closest to how the games work now.
4. **How many on one computer?** The developer's goal is lobbies of eight.
   *Options:* (a) also up to eight locally, with that many controllers; (b) at
   most four locally. *Recommendation:* (a). Every computer in an online match
   runs all eight players anyway, so the game code is the same.
5. **Eight players on a local network.** `recomp-net`'s LAN rooms stop at four.
   *Options:* (a) change `recomp-net` in our own patch, which breaks the rule
   that submodules stay unmodified; (b) write our own LAN room beside it; (c)
   eight players only through the online lobby server, four on LAN.
   *Recommendation:* (a), a small change to code that is already tested. Needs
   the developer's agreement.
6. **What the screen shows.** Two health bars fit today. Where do eight go, and
   how do eight characters stay recognisable? *Recommendation:* try layouts as
   pictures in MM2 first.

## Affected games

All six.

## Testing

The design cites its evidence (plan findings, files and lines, counts). Each
game's implementation plan defines its own tests.

## Outcome

(Filled in afterwards.)
