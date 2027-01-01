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
   network, and up to eight on one computer with enough controllers. The
   launcher gets a button for each player. See "Design"; the engine doesn't
   allow this yet, see "Engine limits".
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
  `recomp-net`, a submodule of `nesrecomp` that MMMulti has kept unmodified.
  The developer agreed to change it (2027-01-01). It needs a patch of its own in
  `patches/`, and `tools/check_pins.py` and `docs/building.md` must know it.
- Eight is also the most `recomp-net` allows, so v1.0 uses all of it.

## Design

From the developer's answers, 2027-01-01.

### Player buttons in the launcher

- Two rows of four on the main screen. Each button is half as wide as the
  player 1 and player 2 buttons are now:

  | | | | |
  |---|---|---|---|
  | Player 1 | Player 2 | Player 3 | Player 4 |
  | Player 5 | Player 6 | Player 7 | Player 8 |

- Players 3 to 8 are disconnected, with no keys or buttons mapped, until someone
  sets them up. Players 1 and 2 keep their defaults and saved controls.
- The buttons appear together with the co-op code that uses them, so the
  launcher never offers a player the games can't show.

### Health and weapon bars

Odd players are in the top row and even players in the bottom row, where player
1's and player 2's bars are now:

| Row | | | | |
|---|---|---|---|---|
| Top | Player 1 | Player 3 | Player 5 | Player 7 |
| Bottom | Player 2 | Player 4 | Player 6 | Player 8 |

- **Every player keeps a gap for their weapon bar,** also while none is
  selected, so nothing moves when one appears.
- **2 players:** the same places and size as today. A bar is 8 pixels wide and 56 high; health starts 8
  pixels from the left and the weapon bar 24.
- **3 or 4 players:** the same size, with player 3 and 4 to the right of player 1
  and 2.
- **5 to 8 players:** bars are half as wide, for everyone.
- **The number of players in the match decides the size,** not how many are alive,
  so the bars don't change size during a stage.

Positions in the original 256-pixel picture, from the left:

| Players | Health bars at | Weapon bars at | Right edge |
|---|---|---|---|
| 3-4 (8 wide) | 8, 40 | 24, 56 | 64 |
| 5-8 (4 wide) | 8, 24, 40, 56 | 16, 32, 48, 64 | 68 |

The boss's bar stays at the right edge (240), clear of both. Half-width bars need
a picture of their own: squeezing the original loses its outline.

**Sprites are drawn over the bars:** characters, enemies, shots and moving
platforms, so the extra bars never hide them. The bars stay in front of the
background. This applies with any number of players, so two-player co-op changes
too: today the games' co-op draws the bars last, over everything. Platforms that a game draws as background, not as sprites, would
still be behind the bars: list them per game.

### Telling players apart

The label "P1" to "P8" stands above each character, and the same label above
that player's health bar. There are only two characters, so several players look
alike. The label above a half-width bar has 16 pixels of room, and the top row's
bars start as little as 8 pixels from the top of the picture, so its lettering
must be small: try it in MM2 first.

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

### Answered

- **Players on one computer:** up to eight, 2027-01-01.
- **Eight players on a local network:** yes, by changing `recomp-net` in a patch
  of our own, 2027-01-01.
- **Where the bars go:** see "Health and weapon bars", 2027-01-01.
- **Sprites over the bars with two players too:** yes, as part of this plan,
  2027-01-01.
- **Telling eight players apart:** a label above each character and above each
  health bar, 2027-01-01.

## Affected games

All six.

## Testing

The design cites its evidence (plan findings, files and lines, counts). Each
game's implementation plan defines its own tests. All of them include:

- pictures with 2, 3, 4, 5 and 8 players, with and without weapons selected, and
  during a boss fight;
- an enemy and a moving platform passing in front of the bars;
- every label readable, above the characters and above the bars;
- the launcher with no, one and eight controllers: players 3 to 8 start
  disconnected, and an old settings file keeps players 1 and 2.

## Outcome

(Filled in afterwards.)
