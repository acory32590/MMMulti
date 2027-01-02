# 2026-12-22 — Eight-player co-op design

**Status:** Reviewed against the v0.5 code and all questions answered by the
developer, 2027-01-01; built in nine chunks by 2027-01-02. Playtesting
by hand is next. Written 2026-12-22 for four players;
raised to **eight** for v1.0 on 2027-01-01. Split from plan 5 (goals 4 and 5).
The plans it waited for (5b, 6, 6b, 7 and 8) are done.

Every port has 2-player co-op of the same design (plan 4): each player has a
personal copy of the player-owned RAM, the game's world code runs once per
frame, and the partner runs a private step. This plan designs the move to
up to eight players, per game, and the order of the work. It implements nothing;
it produces one implementation plan per game.

## Goals

1. **Roster:** up to eight players, each choosing Mega Man or Proto Man
   (DESIGN.md, Features: Co-op, eight players). Several players can be the same
   character. Today only player 1's character can be chosen, and player 2 gets
   the other one. See "Choosing a character".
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
6. **P1–P8 labels** above each player with three or more players, drawn in the
   compositor layer used by No sprite flicker, so they use no NES sprite slots
   and can't desync netplay.
7. **Separate E-tanks in MM3 to MM6,** as MM2's co-op option (developer,
   2026-12-27; left out of plan 6). See "Separate tanks".
8. **Settle MM1's netplay test items** (PLANS.md): 5 (`coop/net_admission`,
   recovery after a refused online join) and 10 (`coop/net_seat`, online
   co-op over LAN with lag).
9. **Speed with eight players.** Every added player is one more step of the
   game's player code each frame. Online, rollback repeats several frames at
   once, so that cost is multiplied. Measure it early, on one game. See "First
   speed measurement".
10. **A match goes on when a player leaves.** Today one player leaving ends it
   for everyone. See "When a player leaves".
11. **Pause menus and teleporter hints** work with more than two players: each
   game's co-op menu code has two seats, and MM2's hint names the character to
   join ("JOIN PROTO MAN"), which isn't enough when several players share one.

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
| Players the engine reads controls for | 2 as built, at most **4** | `CYC_INPUT_PLAYERS`, `cyc_input.h`; `NESRECOMP_INPUT_SEATS`, `logical_input.h` |
| Players in an online match | at most **4** | `nes_netplay.c`, `cyc_net.c` |
| LAN and Direct Join rooms | **4** seats: 2 players and a spare seat for trades | `RNET_LAN_ROOM_MAX`, `lan_room.h`; also written as a plain 4 in `rnet_lan_room.c` and `recomp_netplay_host.c` |
| Online lobbies and rollback | **8** | `RNET_LOBBY_MAX_PLAYERS`, `RNET_RB_MAX_SLOTS` |
| Controllers on one computer | **8** | `CYC_INPUT_MAX_PADS` |
| Launcher's players and lobby rows | **8** | `RECOMP_LAUNCHER_MAX_PLAYERS` |

- The engine's own tests went up to 4 players online. None was run with 8.
- The limits in `nesrecomp` can be raised in our patch. The LAN one is in
  `recomp-net`, a submodule of `nesrecomp` that MMMulti has kept unmodified.
  The developer agreed to change it (2027-01-01). It needs a patch of its own in
  `patches/`, and `tools/check_pins.py` and `docs/building.md` must know it.
- Eight is also the most `recomp-net` allows, so v1.0 uses all of it.
- **LAN seat trades:** the newer rooms can't trade two taken seats, so MMMulti
  opens each room with one seat nobody sees and trades through it (plan 8, chunk
  4). Eight players would need a ninth seat. Since `recomp-net` is changed
  anyway, add a real trade there and remove the spare seat.

### First speed measurement

2027-01-01, `tools/shared_view_check.py`'s start-up with a stage chosen, hidden
window, on the developer's computer: a frame takes about 1 to 2 ms, and a second
player adds up to about 0.35 ms. The runs differ by about as much, so this is a
rough size, not a result per game. Eight players should fit in a frame's 16.6 ms
offline. Online, rollback repeats several frames within one, so that is the part
to test first.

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
- **Height, as today:** the top row starts 20 pixels from the top and the bottom
  row 96, in all six games.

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

**With three or more players,** the label "P1" to "P8" stands above each
character, and the same label above that player's health bar. Two-player co-op
has no labels. There are only two characters, so several players look alike.

- **Above a character:** the label with a small down arrow under it. The arrow is
  at most as wide as the label.
- **Style:** pixel art like the games' own lettering.
- **Behind the game's sprites,** like the bars: enemies, shots and moving
  platforms are drawn over labels and arrows, so they never hide a danger.
- **Above a bar:** no arrow. A half-width bar has 16 pixels of room and the top
  row 20 pixels above it. MM2's co-op hint already has lettering of 5 by 7 pixels
  a letter, so a label is 11 wide and fits.

### Choosing a character

- **Lobby:** a column named **Character**, with a button in each player's row
  like Kick. It shows the character's 1-up life icon and switches between Mega
  Man and Proto Man. Players can press only their own.
- **On one computer:** the same button beside each player's button on the main
  screen.
- Odd players start as Mega Man and even players as Proto Man. This replaces the
  co-op mods' "Player one character" option.
- **The icons:** Mega Man's is read from the player's own ROM while the program
  runs, because ROM graphics can't be in the repository or a release. Proto Man's
  comes from the sprite sheet the program already has.
- The choices are part of what every player in a room must agree on before the
  match starts.

### Camera and players far apart

The camera follows the middle of the group, and everyone stays on one screen, as
with two players. A player who stands still can therefore hold up the others.
**Nothing is done about that for now:** it is to be playtested first (developer,
2027-01-01).

### Doors and teleporters

- The "Room transitions" option's second choice becomes **"Wait for everyone"**,
  and the first "Any player can lead".
- Teleporters in the last stages need every player who is alive and hasn't
  withdrawn.

### When a player leaves

- The others play on. The player who left disappears from the match, as if they
  had withdrawn.
- The match ends if the host leaves, or if only one player is left online.
- Nobody can join or rejoin during a match in v1.0.
- Done in `recomp-net`, in our patch. The guests are connected through the host, so
  the host decides the frame: the first one the leaver's buttons never arrived for.
  It sends everyone the leaver's last buttons and that frame, until each has
  answered.

### Separate tanks

| Game | Today | With the option |
|---|---|---|
| MM1 | The game has no tanks | Nothing to do |
| MM2 | Option "Separate E-tanks", on by default | Done |
| MM3 | Was one shared stock of E-tanks | Done |
| MM4, MM6 | One shared stock of E-tanks | The same option |
| MM5 | One shared stock of E-tanks, and one of M-tanks | The same option, for both kinds |

With it on, a tank goes only to the player who picks it up, and only they can use
it. Each player can carry as many as the game allows. Off is one shared stock, as
now.

### No sprite flicker

Co-op turns it on in every game. MM1, MM2 and MM4 to MM6 have it on the Mods page.
MM3 has "Remove sprite flicker" in the in-game menu, on by default, written for
enemies: check that players, shots and items are covered, and add what is missing.

### Difficulty

Enemies and bosses stay as they are. This may change after playtesting.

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
   Include one player leaving.
5. Write one implementation plan per game, in this order: **MM2, MM3, MM1, MM6,
   MM4, MM5.** Games with similar co-op code are together, and the best tested of
   each group is first. Write the code for any number of players up to eight, not for
   four first, so nothing is done twice.

## Open questions

None.

### Answered

- **Players on one computer:** up to eight, 2027-01-01.
- **Eight players on a local network:** yes, by changing `recomp-net` in a patch
  of our own, 2027-01-01.
- **Where the bars go:** see "Health and weapon bars", 2027-01-01.
- **Sprites over the bars with two players too:** yes, as part of this plan,
  2027-01-01.
- **Telling eight players apart:** a label above each character and above each
  health bar, 2027-01-01. Only with three or more players, with a small arrow
  above characters, and behind the game's sprites.
- **Order of the games:** MM2, MM3, MM1, MM6, MM4, MM5, 2027-01-01.
- **No sprite flicker:** co-op turns it on in every game, and MM3's own setting is
  extended, 2027-01-01.
- **Camera:** the middle of the group, everyone on one screen, 2027-01-01.
- **Idle players and stragglers:** nothing for now; playtest first, 2027-01-01.
- **Doors and teleporters:** wait for everyone, 2027-01-01.
- **A player leaving a match:** the others play on, 2027-01-01.
- **Choosing a character:** each player, with a button in the lobby's "Character"
  column, 2027-01-01.
- **MM5's M-tanks:** separate together with the E-tanks, 2027-01-01.
- **Difficulty:** unchanged, perhaps again after playtesting, 2027-01-01.

## Choices to revisit

Questions that came up while the code was written (from 2027-01-01). Each has the
answer that was built, so nothing waits on them; the developer decides after
playtesting whether to keep it.

| # | Question | Built | Why |
|---|---|---|---|
| 1 | The bars' layout when seats are skipped, such as players 1, 3 and 6 | The highest player number present decides: 3-4 uses full-width bars, 5-8 half-width | A player's bar is always at the place of their number, so "P6" is where it is in any match |
| 2 | Who takes part offline | Every player who has a device. With fewer than two, players 1 and 2 | Nothing to set up for two players; a third joins by choosing a device |
| 3 | Who can use a pause menu on the shared screen | Only the player who opened it. Its player label is shown above it with three or more players | Eight people pressing buttons in one menu would fight over it |
| 4 | Save states from a match with other players or characters | Refused, and nothing changes | Loading one would leave players without a character, or characters without a player |
| 5 | The camera when the player at the edge of the group is defeated or withdraws | It jumps to the new middle at once | Same as with two players; easing would be a new camera rule |
| 6 | Labels when players stand on the same spot | They overlap; the lowest number is in front | Moving labels apart makes them point at the wrong character |
| 7 | Where players start a stage | Side by side, 24 pixels apart, odd players to the left and even ones to the right of player 1 | All eight fit on the screen and can be told apart at once |
| 8 | Who leads the menus and the stage select when player 1 isn't there | The lowest player number present | Somebody always can |
| 9 | How long a player can be silent before they count as gone | Five seconds, with three or more players. The game waits for them meanwhile. With two players 1.5 seconds, as before | A short Wi-Fi drop shouldn't remove somebody who can't come back |
| 10 | A player whose connection returns after that | They go back to the launcher, which says the others play on without them | No rejoining in v1.0 |
| 11 | The place of a player who left | Their health bar and label go; the other bars stay where they are | Bars that move in the middle of a fight are confusing |
| 12 | Internet lobbies that go through the relay server instead of the host | One player leaving still ends the match for everyone | Without the host in the middle, nobody can decide for all of them |
| 13 | Whether your character choice in a lobby is remembered | Yes, for every game and room. Until you press the button, your slot decides (odd Mega Man, even Proto Man) | Nobody has to choose again in each room |
| 14 | Changing your character after pressing Ready | Allowed, and everybody stays ready | It changes nothing the others must check; the match reads it at the start |
| 15 | The character buttons on the main screen while co-op is off | Shown grey, with a hint to turn co-op on | Alone, the Proto Man mod still decides who you play |
| 16 | Who steers the title, stage select and password in Mega Man 3 | With two players both, as before; with three or more only the first | In Mega Man 1 and 2 the leader does. Eight people on one cursor would be a mess |
| 17 | Your own E-tanks when a stage ends | You keep them. After a password or a new game everybody gets the number the game shows | A password can only hold one number |
| 18 | Two groups waiting at two different exits ("Wait for everyone") | The first group waits out of sight; anyone at another exit is only held there | So somebody can always still walk to the exit the others wait at |
| 19 | Everybody standing on one spot after a door or a ladder | Left as it is with two players: all arrive where the leader does | Spreading them out could push somebody into a pit or a wall |
| 20 | Mega Man 1's start with three or more | Side by side on the nearest floor, which can be lower than the leader's (Cut Man's stage starts on a pile of blocks) | The pile has room for two |
| 21 | Slowdown in Mega Man 6 with many players | With three or more the game always gets the extra processor time of "Slowdown reduction", whatever that option says, and with five or more three times as much | Without it eight players lose one frame in eight |
| 22 | Arriving at a rematch boss with seven or eight | Players 7 and 8 share a spot with others, away from the boss | The boss lands on the right; the rest of the floor has room for six |
| 23 | A very bad connection | The game pauses, two seconds at most, until a late correction is done | Before, the correction was dropped and the players' games drifted apart |
| 24 | How players go through a door in Mega Man 4 | In a line, 16 pixels apart, where there is floor; otherwise on one spot | With two players the partner already walks 16 pixels behind there |
| 25 | A rematch boss's entrance in Mega Man 5 | Only the leader is seen until the boss's bar is full; then the others appear | Left as it was with two players. Nobody can act before that |
| 26 | Online play over slow connections | Guests see each other a little later than they see the host, and the automatic input delay goes up with the distance | Guests are connected through the host, which keeps the match going when somebody leaves |

## Affected games

All six.

## Testing

The design cites its evidence (plan findings, files and lines, counts). Each
game's implementation plan defines its own tests. All of them include:

- pictures with 2, 3, 4, 5 and 8 players, with and without weapons selected, and
  during a boss fight;
- an enemy and a moving platform passing in front of the bars;
- every label readable, above the characters and above the bars, and none with two
  players; an enemy, a shot and a moving platform passing in front of a label;
- every mix of characters, including eight of the same;
- a player leaving, and the host leaving, in the middle of a stage, a room change
  and a boss fight;
- a teleporter and "Wait for everyone" with players alive, defeated and withdrawn;
- an E-tank picked up by one player doesn't appear in another's menu;
- a LAN room with eight players where two trade seats;
- one player standing still while the others go on, by hand, to decide whether
  something must be done;
- the launcher with no, one and eight controllers: players 3 to 8 start
  disconnected, and an old settings file keeps players 1 and 2.

## Outcome

**Chunk 1, the engine** (2027-01-01): seats for eight players everywhere, LAN rooms
of eight. `recomp-net` keeps its spare seat for trades: a ninth seat was a smaller
change than a new trade.

**Chunk 2, Mega Man 2** (2027-01-02): two to eight players, offline and online.

- A frame takes 1.65 ms with two players and 2.7 ms with eight, of 16.6 ms.
- Eight copies of the program played one match on the developer's computer, with
  a simulated connection (40 ms each way): the same state on all eight, at 59
  frames a second.
- The full Mega Man 2 checks (121) give the same results as before for one and
  two players.
- New: `tools/players_check.py` and `tools/online_players_check.py`;
  `tools/teleporter_check.py` takes `--players`.

**Chunk 3, a player leaving** (2027-01-02): with three or more players the others
play on.

- Tested with real matches on one computer: one and two players leaving, three of
  eight at almost the same time, a program stopped, a connection frozen for seven
  seconds, the host leaving, and everyone but the host leaving, with simulated
  delay up to transatlantic. Those who stayed were in the same state every time.
- In Mega Man 2 also: while the others wait for them at a door, as the leader
  walking and during a room change, with their pause menu open, on the title
  screen and the stage select, and with the only other player defeated.
- New: `--player-left FRAME:PLAYER` makes a player leave without a network.

**Chunk 4, the launcher** (2027-01-02): two rows of four player buttons, and the
Character button on the main screen and in the lobby.

- Checked with pictures at 1100x880 to 1920x1080, with co-op on and off, and by
  pressing the buttons: the choice is saved in `config.ini`.
- Eight copies of the program in one LAN room: player 1 chose Proto Man and
  player 2 Mega Man, every other player saw it in the room, and all eight played
  the match with those characters.
- In internet lobbies the choice travels with the list of mods each player has,
  which the server already passes on. This needs a test with real players.
- Mega Man 2 uses the choices. The other games follow with their own chunks.

**Chunk 5, Mega Man 3** (2027-01-02): two to eight players, offline and online,
with separate E-tanks.

- A frame takes 1.1 ms with two players and 1.5 ms with eight, of 16.6 ms.
- New tests in `tests/coop/many.py`: 29 cases with four to eight players, for the
  start, the camera, every kind of exit with both "Room transitions" choices,
  players leaving, checkpoints, the pause menu and E-tanks.
- They found one bug before it reached anyone: when the leader left the match
  while holding at a door, the others were taken through it.
- The full Mega Man 3 checks give the same results as before for one and two
  players.
- Eight copies of the program played one match on the developer's computer with a
  simulated connection, in the same state at 60 frames a second. With four, one left
  and the others played on.

**Chunk 6, Mega Man 1** (2027-01-02): two to eight players, offline and online.

- A frame takes 1.1 ms with two players and 1.5 ms with eight.
- New check for the rules that need three players or more, for this game and the
  ones after it: `tools/many_players_check.py`. It found one bug before it reached
  anyone: with "Wait for everyone", if the player everybody waited for left the
  match, the others stayed held at the exit.
- The full Mega Man 1 checks give the same results as before for one and two
  players. Two of its tests checked rules that plan 9 changed (the "Player one
  character" option, and blinking sprites in co-op) and now check the new ones.
- Online, eight copies stayed in the same state at 60 frames a second on the
  developer's computer, and with four, one left and the others played on.
- **Net test item 5 is settled, without a change.** MMMulti compares the mods of
  both sides first, so the join is refused before any setting changes and there
  is nothing to put back. The old test expects a later step.
- **Net test item 10 is settled:** `tools/online_players_check.py` plays online
  co-op with a delayed connection in every game (`--net`).

**Chunk 7, Mega Man 6** (2027-01-02): two to eight players, offline and online.

- A frame takes 1.1 ms with two players and 1.5 ms with eight.
- The original's processor was too slow for eight players: one game frame in
  eight was lost. With more processor time it is at most 4 of 1340.
- Found and fixed on the way, also wrong with two players before: during a rematch
  boss's entrance only one player was shown.
- **Online, games could drift apart** when a player's buttons arrived late and
  frames had to be replayed. This concerned every game and existed before
  plan 9. Both causes are fixed, and a third, harmless difference in Mega Man 2
  no longer cancels corrections.
- New checks: `tools/replay_check.py` (replays frames offline and compares
  everything that is saved), and `--guess-wrong N` in
  `tools/online_players_check.py`. Eight copies of Mega Man 6 stayed in
  the same state while each replayed about 2,500 frames.

**Chunk 8, Mega Man 4** (2027-01-02): two to eight players, offline and online.

- A frame takes about 2 ms, with two players and with eight, and the original's
  processor keeps up: no game frame was lost with eight players.
- The ten cases that need three or more players, the teleporters with two and
  eight, boss endings, room changes and replayed frames all pass.
- Online, eight copies stayed in the same state at 60 frames a second, and while
  each replayed about 2,700 frames. With four, one left and the others played on.
- The full Mega Man 4 checks give the same results as before for one and two
  players.

**Chunk 9, Mega Man 5** (2027-01-02): two to eight players, offline and online.

- A frame takes 1.2 ms with two players and 1.7 ms with eight, and the original's
  processor keeps up.
- The ten cases that need three or more players, the teleporters with two and
  eight, boss endings, room changes and replayed frames all pass, and so do
  separate E-tanks and M-tanks with four players.
- Online, eight copies stayed in the same state at 60 frames a second, and while
  each replayed about 2,600 frames. With four, one left and the others played on.
- The full Mega Man 5 checks give the same results as before for one and two
  players, apart from two intended changes: both players steer the title and
  menus, and each has their own tanks.
- `tools/online_pace_check.py` didn't know the Ready button yet (plan 8). It does
  now, and passes in all six games.

With this chunk all six games play with two to eight players. What only people
can check is open: eight real computers, internet lobbies, and whole stages
played by many.
