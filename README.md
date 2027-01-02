# MMMulti

Play the six NES *Mega Man* games on PC, together, in one program.

MMMulti turns each game's original code into a native Windows program and adds
co-op, Proto Man and online play. Every extra is optional: turn them all off
and you have the original games.

**[Download](https://github.com/acory32590/MMMulti/releases)** ·
[Getting started](#getting-started) · [Goals](#goals) ·
[Design](DESIGN.md) · [Plans](plans/PLANS.md)

> **Early test version.** Co-op works in all six games, but expect bugs, above
> all with more than two players, which is new. Online play has had little testing between real computers so far.

You need your own ROM of each game you want to play. **No ROMs are included.**

## What works now

- **Six games, one program:** *Mega Man* 1 to 6. Pick one from the list; your
  ROMs stay in one folder.
- **Co-op for two to eight players** on one shared screen. Everyone picks Mega Man
  or Proto Man and has their own health and weapons. (Releases up to v0.5: two
  players.)
- **Online play:** co-op over your local network or the internet, set up in
  the launcher.
- **Proto Man:** play as him alone too, and press Select to swap with Mega Man.
- **Newer moves in older games:** the charge shot in *Mega Man* 1 to 3 and the
  slide in 1 and 2. These need your own *Mega Man 4* ROM in
  the same folder.
- **Conveniences:** save states, rewind, fast-forward, controller support and
  quick weapon switching. Every game can also reduce sprite flicker and
  slowdown.

## Goals

- **Faithful first.** With the extras off, each game should play like the
  original.
- **Better with friends.** Co-op should follow the same rules in all six games.
- **One place to play.** One launcher for choosing a game, its options and the
  people you play with.
- **Free.** MMMulti costs nothing and must stay that way.

| Version | Milestone |
|---------|-----------|
| **v0.1** | First test release: six games, two-player co-op |
| **v1.0** | First release with **eight-player co-op** |
| **v2.0** | **Chaos Coop**: up to 50 players in one online lobby |

**Chaos Coop** will be separate from regular co-op. It is online only, and each
player's screen follows their own character instead of everyone sharing one
screen. The details are still to be decided.

## Getting started

You need 64-bit Windows.

1. Download `MMMulti-…-windows-x64.zip` from the
   [releases page](https://github.com/acory32590/MMMulti/releases). The "Source
   code" files are not the program.
2. Extract the whole zip to a normal folder and run `MMMulti.exe`. Windows may
   show "Windows protected your PC", because the program isn't signed.
3. Put your ROMs in one folder, press **Choose ROM Folder** and pick a game
   from the list. Extras are on the **Mods** page.

Only these versions of the games work. The CRC32 is of the ROM without its
16-byte header; `DESIGN.md` has the SHA-1 and SHA-256.

| Game | CRC32 |
|------|-------|
| Mega Man (USA) | `6EE4BB0A` |
| Mega Man 2 (USA) | `0FCFC04D` |
| Mega Man 3 (USA) | `603AAA57` |
| Mega Man 4 (USA), not Rev 1 | `2BC67AA8` |
| Mega Man 5 (USA) | `3EDCF7E8` |
| Mega Man 6 (USA) | `988798A8` |

**Playing online:** everyone needs the same MMMulti release and their own ROM of
the game. Internet lobbies may ask you to sign in with Discord; local network
play doesn't. In the lobby, open **Controls** in your row and press Done; then
guests press **Ready**, and the host can press Play. The button under **Character**
switches you between Mega Man and Proto Man. With three or more players,
the others play on when a guest leaves. The match ends when the host leaves.

**Changing games:** open the in-game menu, choose System, then **Return to
launcher**, and press it twice. Save first: unsaved progress is lost.

## Reporting a problem

Open an [issue](https://github.com/acory32590/MMMulti/issues) with the MMMulti
version, the game, which mods were on and what happened. If it can happen again,
turn on **Replay capture** on that game's Mods page first: it records your play
so the bug can be repeated exactly. It is off by default. Keep the `diagnostics`
folder beside `MMMulti.exe`, but **don't attach it to a public issue**: its
recordings of your play can contain data from your ROM.

## Building it yourself

See [docs/building.md](docs/building.md). The program is compiled from your own
ROMs.

## Credits

MMMulti is by Andrew Cory and builds on the work of others:

- **[mstan](https://github.com/mstan):**
  [NESRecomp](https://github.com/mstan/nesrecomp), which translates the games,
  and the six game ports MMMulti combines:
  [1](https://github.com/mstan/MegaMan1NESRecomp),
  [2](https://github.com/mstan/MegaMan2NESRecomp),
  [3](https://github.com/mstan/Megaman3NESRecomp),
  [4](https://github.com/mstan/MegaMan4NESRecomp),
  [5](https://github.com/mstan/MegaMan5NESRecomp) and
  [6](https://github.com/mstan/MegaMan6NESRecomp). Co-op, Proto Man and most
  other extras started there.
- **[recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui):** the launcher.
- **Mister Man:** ripped and edited the Proto Man sprites, via
  [The Spriters Resource](https://www.spriters-resource.com/wii/mm9/asset/68438/).
  Original character graphics by Capcom.
- **plasticsmoke** and **refreshing-lemonade:** disassemblies of the games.

## License

Free for noncommercial use under the
[PolyForm Noncommercial License 1.0.0](LICENSE), with
[additional permissions](PERMISSIONS.md). The projects it builds on keep their
own licenses, which come with each release.

MMMulti is an unofficial fan project, not affiliated with or endorsed by Capcom.
*Mega Man* and its characters belong to Capcom.
