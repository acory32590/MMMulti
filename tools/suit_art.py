"""Proto Man's Rush suit frames for Mega Man 6 (plan 6b): reference, pictures and checks.

reference  Reads the cartridge's own suit frames from your ROM and writes a list
           (frames.json) and pictures of them. ROM graphics: keep the output in
           build/, never in git. Also writes Proto Man's plain poses from the
           port's credited sheet, as text grids, for style and his helmet.
draw       Turns text-grid art into pictures: ours beside the cartridge's.
export     Writes the text-grid art as the port's mm6_suit_art.h. That header is
           then the art's home; draw and check read it too.
check      Lists what is wrong with text-grid art: missing frames, unknown
           letters, size, feet and body position, and frames too close to the
           cartridge's.

Text-grid art: one block per frame, one letter per pixel.
    [04A] x=-14 y=-11
    ..KKK..
    .KRRRK.
04A is the frame number in frames.json (a scene frame is 093/5, with its
graphics set; 034+shield is a second version that shows his shield). x and y place the grid's top-left pixel from the player's
position, facing left as in the reference. "." is see-through; the letters are
in COLORS below. A line starting with ";" is a comment.
"""
import argparse
import json
import pathlib
import re
import struct
import sys
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from coop_pictures import read_png  # noqa: E402
from port_checks import GAMES, ROMS  # noqa: E402

JET, POWER = 1, 2
# The game's animation number for each pose of each suit: tables $E111-$E143
# (standing to jumping, plain and firing), $802A (landing), $852E (hurt) and
# the menu's suit-up scene ($9761-$9975).
MOVES = ('stand', 'step', 'run', None, 'climb', 'climb-top', 'fly', 'jump')
SCENE = {JET: {0x39: 'on-a', 0x3A: 'on-b', 0x3B: 'on-c', 0x38: 'on-d', 0x41: 'swap-a', 0x42: 'swap-b', 0x43: 'swap-c'},
         POWER: {0x3C: 'on-a', 0x3D: 'on-b', 0x3F: 'on-c', 0x3E: 'swap-a', 0x40: 'swap-b'}}
# The graphics sets the game loads for the suit itself and for each scene.
SCENE_SET = {0x38: 4, 0x39: 4, 0x3A: 4, 0x3B: 4, 0x3C: 5, 0x3D: 5, 0x3F: 5, 0x3E: 6, 0x40: 6, 0x41: 7, 0x42: 7, 0x43: 7}
RGB = [0x626262, 0x001fb2, 0x2404c8, 0x5200b2, 0x730076, 0x800024, 0x730b00, 0x522800, 0x244400, 0x005700, 0x005c00, 0x005324, 0x003c76, 0, 0, 0,
       0xababab, 0x0d57ff, 0x4b30ff, 0x8a13ff, 0xbc08d6, 0xd21269, 0xc72e00, 0x9d5400, 0x607b00, 0x209800, 0x00a300, 0x009942, 0x007db4, 0, 0, 0,
       0xffffff, 0x53aeff, 0x9085ff, 0xd365ff, 0xff57ff, 0xff5dcf, 0xff7757, 0xfa9e00, 0xbdc700, 0x7ae700, 0x43f611, 0x26ef7e, 0x2cd5f6, 0x4e4e4e, 0, 0,
       0xffffff, 0xb6e1ff, 0xced1ff, 0xe9c3ff, 0xffbcff, 0xffbdf4, 0xffc6c3, 0xffd59a, 0xe9e681, 0xcef481, 0xb6fb9a, 0xa9fac3, 0xa9f0f4, 0xb8b8b8, 0, 0]

# Proto Man's own six colours, from the port's sheet.
COLORS = {'K': 0x000000, 'R': 0xD82800, 'G': 0xB8B8B8, 'W': 0xF8F8F8, 'S': 0xF8E0A0, 'Y': 0xF0B838}
# Jumping and falling need two versions: with his shield, and without it for when he
# plays like Mega Man.
SHIELD = {'jet': '034', 'power': '05F'}
SHEET = 'ports/MegaMan6NESRecomp/mods/preloaded/packages/mega-man-6-usa.character.protoman/1.0.0/assets/protoman.png'
# Crops used by nesrecomp/content/megaman/cyc_protoman_atlas.c: x, y, w, h, origin x, y adjust.
PROTO = {'idle': (60, 270, 24, 32, 12, 1), 'run-1': (193, 270, 32, 32, 16, 1), 'run-2': (226, 270, 24, 32, 12, 1), 'run-3': (251, 278, 32, 24, 16, 1),
         'fire-stand': (284, 270, 32, 32, 21, 1), 'fire-run': (350, 270, 32, 32, 16, 1), 'jump-shield': (160, 270, 32, 32, 16, 0),
         'jump-fire': (317, 270, 32, 32, 20, 8), 'ladder': (67, 303, 24, 32, 12, 0), 'ladder-fire': (99, 303, 26, 32, 19, 0),
         'ladder-top': (165, 303, 24, 32, 12, 0), 'hurt': (51, 336, 32, 32, 16, 6)}


class Cart:
    def __init__(self, path):
        self.d = pathlib.Path(path).read_bytes()[16:]

    def b(self, bank, address):
        return self.d[bank * 8192 + (address & 8191)]

    def w(self, bank, lo, hi):
        return self.b(bank, lo) | self.b(bank, hi) << 8

    def graphics(self, chr_ram, number):
        """$C95C: copies one graphics set into the tile memory."""
        count, dest, low, flags = (self.b(0x37, 0x8000 + 4 * number + i) for i in range(4))
        dest = (dest * 16) | (flags & 128) << 5
        source = ((flags & 126) >> 1) * 8192 + (low | (flags & 1) << 8) * 16
        chr_ram[dest:dest + count * 16] = self.d[source:source + count * 16]

    def palette(self, number, colors):
        """$C9EF: bit 6 puts the shared black first, bit 7 ends the packet."""
        pointer = self.w(0x37, 0x9000 + number, 0x9100 + number)
        at = self.b(0x37, pointer)
        for i in range(1, 66):
            v = self.b(0x37, pointer + i)
            if v & 64:
                colors[at] = 15
                at += 1
            colors[at] = v & 63
            at += 1
            if v & 128:
                return

    def sequence(self, anim):
        """An animation: [(frame, time shown)]."""
        p = self.w(0x20, 0x8600 + anim, 0x8700 + anim)
        at = lambda i: self.b(0x20 + (p >= 0xA000), p + i)
        high = at(0) >> 7
        return [(at(1 + i) | high << 8, at(2 + i)) for i in range(0, at(0) & 127, 2)]

    def frame(self, number, chr_ram):
        """One frame as {(x, y): colour index 1-7}, relative to the player's position."""
        half = 0x100 if number > 255 else 0
        p = self.w(0x20, 0x8000 + half + (number & 255), 0x8200 + half + (number & 255))
        read = lambda a: self.b(0x20 + (a >= 0xA000), a)
        offsets = self.w(0x20, 0x8400 + read(p + 1), 0x8500 + read(p + 1))
        signed = lambda v: v - 256 if v > 127 else v
        out = {}
        for i in range(read(p) + 1):
            tile, attr = read(p + 2 + 2 * i), read(p + 3 + 2 * i)
            top, left = signed(read(offsets + 2 * i)) + 1, signed(read(offsets + 1 + 2 * i))
            for y in range(8):
                row = 7 - y if attr & 128 else y
                lo, hi = chr_ram[0x1000 + tile * 16 + row], chr_ram[0x1008 + tile * 16 + row]
                for x in range(8):
                    bit = x if attr & 64 else 7 - x
                    v = (lo >> bit & 1) | (hi >> bit & 1) << 1
                    if v:
                        out.setdefault((left + x, top + y), (attr & 1) * 4 + v)
        return out


def animations(cart, form):
    found = {}
    for shot, table in ((0, 0xE114), (1, 0xE12C)):
        for i, move in enumerate(MOVES):
            anim = cart.b(0x3F, table + 8 * form + i)
            if move and anim != 0xFF:
                found.setdefault(anim, []).append(move + ('-attack' if shot else ''))
    found.setdefault(cart.b(0x38, 0x802A + form), []).append('land')
    found.setdefault(cart.b(0x38, 0x852E + form), []).append('hurt')
    for anim, name in SCENE[form].items():
        found.setdefault(anim, []).append(name)
    return found


def write_png(path, width, rows):
    raw = b''.join(b'\0' + bytes(r) for r in rows)
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, len(rows), 8, 2, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def sheet(path, cells, columns, scale=6, box=(-24, -28, 24, 20)):
    """Pictures of frames side by side; each cell is {(x, y): 0xRRGGBB}. Lines mark the player's position."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0 + 1, y1 - y0 + 1
    lines = -(-len(cells) // columns) * h
    grid = [[0x303848] * (w * columns) for _ in range(lines)]
    for n, cell in enumerate(cells):
        ox, oy = n % columns * w, n // columns * h
        for y in range(h):
            for x in range(w):
                edge = x == w - 1 or y == h - 1
                grid[oy + y][ox + x] = 0x000000 if edge else cell.get((x + x0, y + y0), 0x3c4658 if x + x0 == 0 or y + y0 == 0 else 0x303848)
    rows = []
    for line in grid:
        row = b''.join(bytes((c >> 16, c >> 8 & 255, c & 255)) * scale for c in line)
        rows += [row] * scale
    write_png(path, w * columns * scale, rows)


def name(frame, scene):
    return f'{frame:03X}' + (f'/{scene}' if scene else '')


def cartridge(path):
    """Every suit frame: {suit: {name: dict(uses, times, pixels, kinds)}}, from the ROM."""
    cart, out = Cart(path or ROMS / GAMES['mm6'][1]), {}
    for form, suit in ((JET, 'jet'), (POWER, 'power')):
        frames = out[suit] = {}
        for anim, uses in sorted(animations(cart, form).items()):
            chr_ram, colors, scene = bytearray(8192), [15] * 32, SCENE_SET.get(anim, 0)
            cart.graphics(chr_ram, cart.b(0x38, 0x96C7 + form))
            cart.palette(cart.b(0x38, 0x96CA + form), colors)
            if scene:
                cart.graphics(chr_ram, scene)
                cart.palette(0x19, colors)
            for n, (number, time) in enumerate(cart.sequence(anim)):
                kinds = cart.frame(number, chr_ram)
                f = frames.setdefault(name(number, scene), dict(uses=[], kinds=kinds, pixels={xy: RGB[colors[16 + v]] for xy, v in kinds.items()}))
                f['uses'].append(f'{"/".join(uses)} {n + 1} ({time} frames)')
    return out


def write_grid(title, pixels, letters):
    """{(x, y): value} as one text-grid block."""
    xs, ys = [x for x, _ in pixels], [y for _, y in pixels]
    lines = [f'[{title}] x={min(xs)} y={min(ys)}']
    for y in range(min(ys), max(ys) + 1):
        lines.append(''.join(letters.get(pixels.get((x, y)), '.') for x in range(min(xs), max(xs) + 1)))
    return '\n'.join(lines) + '\n'


def read_grids(path, suit=None):
    frames, current, inside = {}, None, False
    for n, line in enumerate(pathlib.Path(path).read_text(encoding='utf-8').splitlines(), 1):
        line = line.rstrip()
        if str(path).endswith('.h'):  # the port's header: one quoted row per line, a section per suit
            section = re.fullmatch(r'static const char mm6_suit_(\w+)\[\]=', line)
            inside = section[1] == suit if section else inside
            quoted = re.fullmatch(r'"(.*)\\n";?', line)
            if not inside or not quoted:
                continue
            line = quoted[1]
        head = re.fullmatch(r'\[([0-9A-F]{3}(?:/\d|\+shield)?)\] x=(-?\d+) y=(-?\d+)', line)
        if head:
            if head[1] in frames:
                raise SystemExit(f'{path}:{n}: frame {head[1]} is there twice')
            current = frames[head[1]] = {}
            left, y = int(head[2]), int(head[3])
        elif line and not line.startswith(';'):
            if current is None or set(line) - set(COLORS) - {'.'}:
                raise SystemExit(f'{path}:{n}: expected a frame header or a row of . and {"".join(COLORS)}, got {line!r}')
            current.update({(left + i, y): c for i, c in enumerate(line) if c != '.'})
            y += 1
    return frames


def reference(args):
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    listing = {}
    for suit, frames in cartridge(args.rom).items():
        order = sorted(frames, key=lambda k: (k[4:], k[:3]))
        rows = listing[suit] = {}
        for k in order:
            xs, ys = [x for x, _ in frames[k]['pixels']], [y for _, y in frames[k]['pixels']]
            rows[k] = dict(uses=frames[k]['uses'], left=min(xs), right=max(xs), top=min(ys), bottom=max(ys))
        sheet(out / f'{suit}.png', [frames[k]['pixels'] for k in order], 7, 4)
        print(suit, len(rows), 'frames, in the picture\'s order, 7 a row:', ' '.join(order))
    (out / 'frames.json').write_text(json.dumps(listing, indent=1) + '\n', encoding='utf-8')
    pixels = read_png(pathlib.Path(__file__).resolve().parents[1] / SHEET)
    empty, by_color, grids, cells = {pixels[269][465], pixels[270][60]}, {(c >> 16, c >> 8 & 255, c & 255): k for k, c in COLORS.items()}, [], []
    for pose, (x, y, w, h, origin, adjust) in PROTO.items():
        cell = {(i - origin, j - h + 12 + adjust): by_color[pixels[y + j][x + i]] for j in range(h) for i in range(w) if pixels[y + j][x + i] not in empty}
        grids.append(write_grid(pose, cell, {k: k for k in COLORS}))
        cells.append({xy: COLORS[c] for xy, c in cell.items()})
    (out / 'proto-man.txt').write_text('\n'.join(grids), encoding='utf-8')
    sheet(out / 'proto-man.png', cells, 6, 4)


def export(args):
    lines = ['/* MMMulti: Proto Man in the Rush Jet and Power suits (plan 6b). Original art,', ' * except his head, which follows the plain poses of the credited sheet.',
             ' * One row of pixels per line; the format is described in MMMulti\'s', ' * tools/suit_art.py, which also draws and checks it. */', '#pragma once']
    for suit, path in (('jet', args.jet), ('power', args.power)):
        ours = read_grids(path, suit)
        lines.append(f'static const char mm6_suit_{suit}[]=')
        for k in sorted(ours, key=lambda k: (k[4:].startswith('s'), k[4:], k[:3])):
            lines += [f'"{row}\\n"' for row in write_grid(k, ours[k], {c: c for c in COLORS}).splitlines()]
        lines[-1] += ';'
    pathlib.Path(args.out).write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def draw(args):
    """Rows of pairs: the cartridge's frame, then ours."""
    ours, theirs = read_grids(args.art, args.suit), cartridge(args.rom)[args.suit]
    picked = [k for k in sorted(ours, key=lambda k: (k[4:], k[:3])) if not args.only or k in args.only]
    cells = []
    for k in picked:
        cells += [theirs.get(k.removesuffix('+shield'), {}).get('pixels', {}), {xy: COLORS[c] for xy, c in ours[k].items()}]
    sheet(pathlib.Path(args.out), cells, 6, 5, (-32, -28, 24, 22))
    print(len(picked), 'frames, 3 pairs a row:', ' '.join(picked))


def same(ours, theirs):
    """How much of the two frames is the same pixel in the same tone, 0 to 1."""
    # Cartridge tones: 1 and 5 black, 2 white, 3 red, 6 and 7 the face.
    tone = {1: 'K', 5: 'K', 2: 'W', 3: 'R', 6: 'W', 7: 'S'}
    return sum(tone.get(theirs.get(xy)) == c for xy, c in ours.items()) / max(1, len(set(ours) | set(theirs)))


def check(args):
    ours, theirs, wrong = read_grids(args.art, args.suit), cartridge(args.rom)[args.suit], 0
    for k in sorted(ours, key=lambda k: (k[4:], k[:3])):
        base = k.removesuffix('+shield')
        if base not in theirs or (base != k and base != SHIELD[args.suit]):
            print('WRONG', k, 'is not a frame of this suit')
            wrong += 1
            continue
        a, b, notes = ours[k], theirs[base]['kinds'], []
        ys, yt = [y for _, y in a], [y for _, y in b]
        shield = base != k  # it may reach out in front and move the middle
        if max(ys) != max(yt):
            notes.append(f'lowest pixel at y={max(ys)}, the cartridge\'s at y={max(yt)}')
        middle = lambda p: sum(x for x, _ in p) / len(p)
        if not shield and abs(middle(a) - middle(b)) > 2:
            notes.append(f'body is {middle(a) - middle(b):+.1f} pixels to the side')
        # The scarf may reach out; everything else stays near the cartridge's outline.
        far = [xy for xy, c in a.items() if c not in 'SYK' and min(max(abs(xy[0] - x), abs(xy[1] - y)) for x, y in b) > 2]
        if far and not shield:
            notes.append(f'{len(far)} pixels more than 2 away from the cartridge\'s outline, first {far[0]}')
        alike = same(a, b)
        if set(a.values()) == {'W'}:
            # A white flash has no drawing in it, so only its shape can be checked: it must be one of our poses.
            shape = any(set(o) == set(a) and set(o.values()) != {'W'} for o in ours.values())
            notes = [] if shape else ['a white flash that is not the shape of a drawn frame']
        elif alike > args.alike:
            notes.append(f'{alike:.0%} the same as the cartridge\'s frame')
        wrong += bool(notes)
        print('WRONG' if notes else 'ok   ', k, f'alike {alike:.0%}', '; '.join(notes))
    left = [k for k in [*theirs, SHIELD[args.suit] + '+shield'] if k not in ours]
    print(len(ours), 'drawn,', wrong, 'wrong,', len(left), 'not drawn:', ' '.join(left))
    return 1 if wrong else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='command', required=True)
    for run in (reference, draw, check):
        q = s.add_parser(run.__name__)
        q.add_argument('--rom', help='default: the one tools/port_checks.py uses')
        q.set_defaults(run=run)
        if run is not check:
            q.add_argument('--out', required=True)
        if run is not reference:
            q.add_argument('--suit', choices=('jet', 'power'), required=True)
            q.add_argument('--art', required=True, help='text-grid file')
        if run is draw:
            q.add_argument('--only', nargs='*', help='frame numbers')
        if run is check:
            q.add_argument('--alike', type=float, default=0.8, help='report frames more alike than this')
    q = s.add_parser('export')
    q.add_argument('--jet', required=True)
    q.add_argument('--power', required=True)
    q.add_argument('--out', required=True)
    q.set_defaults(run=export)
    a = p.parse_args()
    return a.run(a) or 0


if __name__ == '__main__':
    raise SystemExit(main())
