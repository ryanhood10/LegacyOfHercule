"""Stone statues for the Time Chamber's trophy hall (docs/time-chamber.md 14): a character's standing frame turned to grey
stone in the stock statues' style (the Capsule Corp pedestals' Vegeta, Piccolo, Trunks and Gohan on zone 6 area 3's sheet:
greyscale, light from the top left, a dark rim). Our art, drawn from the stock ROM's own sprite frames.

obj(NAME) -> a 16 x 32 RGBA frame for mapbuild's "objects" parts ({"draw": "statueart", "arg": NAME}); NAME is one of
STATUES. draw("hall") -> the trophy hall's BG2 (its carpet and six pedestals; a png op). Preview: python -I
tools/statueart.py roms/log2.gba OUT.png (the new statues beside the stock five, 4x).
"""
import os
import struct
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maplib as L        # noqa: E402
import sprites as S       # noqa: E402

ROM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "roms", "log2.gba")

# name -> (stock sprite id, pose group, facing, frame): Krillin's stock body 76, Hercule's 72, Android 16's 8; all idle, facing down
STATUES = {
    "krillin": (76, 0, 0, 0),
    "hercule": (72, 0, 0, 0),
    "a16": (8, 0, 0, 0),
}

# the stock statues' stone, dark to light (sampled from 6/3's Vegeta statue, decoration 1)
STONE = [(56, 56, 56), (88, 88, 88), (120, 120, 120), (152, 152, 152), (184, 184, 184), (216, 216, 216)]

_rom = None


def _rom_bytes():
    global _rom
    if _rom is None:
        _rom = open(ROM, "rb").read()
    return _rom


def _frame(name):
    sid, group, facing, fi = STATUES[name]
    sp = S.Sprites(_rom_bytes())
    arr = sp.groups(sp.record(sid))[group][facing]
    w, h, px = sp.frame_pixels(arr, fi)
    return w, h, [[sp.pal[c] if c else None for c in row] for row in px]


def obj(name):
    w, h, px = _frame(name)
    lum = [[None if c is None else (0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]) for c in row] for row in px]
    vals = sorted(v for row in lum for v in row if v is not None)
    lo, hi = vals[len(vals) // 20], vals[-1 - len(vals) // 20]
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    ox, oy = (16 - w) // 2, 32 - h
    for y in range(h):
        for x in range(w):
            v = lum[y][x]
            if v is None:
                continue
            edge = any(not (0 <= x + dx < w and 0 <= y + dy < h) or lum[y + dy][x + dx] is None
                       for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            t = 0.0 if hi <= lo else min(1.0, max(0.0, (v - lo) / (hi - lo)))
            k = 1 + int(t * (len(STONE) - 2) + 0.5)          # 1..4: the body's greys
            if edge:
                k = 0                                       # the dark rim, as the stock statues have
            elif (x + y) % 7 == 0 and k > 1:
                k -= 1                                      # a little grain
            im.putpixel((ox + x, oy + y), STONE[k] + (255,))
    return im


PEDESTALS = [(x, 24) for x in (8, 56, 152, 200)] + [(56, 96), (152, 96)]   # top-left px, 32 x 32 each (trophy_hall.json)
HALL_W, HALL_H = 240, 160


def pedestal():
    """A 32 x 32 stone block: a light top, a darker front, a grey rim and a shadow at the foot (the stock pedestals' look)."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    top, front, rim, shade, dark = (216, 216, 216), (168, 168, 168), (120, 120, 120), (88, 88, 88), (56, 56, 56)
    for y in range(32):
        for x in range(32):
            if y < 2 or y > 29 or x < 1 or x > 30:
                continue
            if y < 12:
                c = top if 1 < x < 30 and y > 2 else rim
            elif y < 14:
                c = rim
            elif y < 27:
                c = front if 2 < x < 29 else shade
                if y in (18, 23) and 4 < x < 27:
                    c = shade                           # two grooves across the front
            else:
                c = dark
            im.putpixel((x, y), c + (255,))
    for x in range(4, 30):                              # the shadow on the floor
        im.putpixel((x, 30), (196, 196, 210, 255))
    return im


def carpet(h):
    """The red carpet up the middle, 32 px wide with gold edges."""
    im = Image.new("RGBA", (32, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(32):
            if x < 2 or x > 29:
                c = (232, 184, 48)
            elif x < 3 or x > 28:
                c = (152, 24, 24)
            else:
                c = (200, 32, 32) if (y // 2 + x) % 9 else (176, 24, 24)
            im.putpixel((x, y), c + (255,))
    return im


def draw(name="hall"):
    """BG art for mapbuild's png op: "hall" the whole trophy hall's BG2 (the carpet from the door to the back, the six
    pedestals)."""
    if name != "hall":
        raise ValueError(name)
    im = Image.new("RGBA", (HALL_W, HALL_H), (0, 0, 0, 0))
    c = carpet(HALL_H)
    im.paste(c, (104, 0), c)
    p = pedestal()
    for x, y in PEDESTALS:
        im.paste(p, (x, y), p)
    return im


def footprint():
    return {}


def stock(i):
    """The stock statue decoration i (1-5) of zone 6 area 3, as RGBA (for the preview)."""
    rom = L.Rom(_rom_bytes())
    v = L.find_entry(rom, 6, 3).variation(1)
    sheet = rom.resource(v.sheet)
    pal = L.bg_palette(rom, 0x081DA6C8)
    x1, y1, x2, y2, a0, a1, tile, pr, vis = struct.unpack_from("<iiiiHHHBB", rom.read(v.decos + 0x18 * i, 0x18))
    w, h = x2 - x1, y2 - y1
    im = Image.new("RGBA", (w, h))
    n = 0
    for ty in range(h // 8):
        for tx in range(w // 8):
            t = sheet[tile * 32 + n * 64:tile * 32 + n * 64 + 64]
            n += 1
            for p, c in enumerate(t):
                if c:
                    im.putpixel((tx * 8 + p % 8, ty * 8 + p // 8), L.bgr555_to_rgb(pal[c]) + (255,))
    return im


if __name__ == "__main__":
    if len(sys.argv) > 1:
        ROM = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "statues_preview.png"
    ims = [stock(i) for i in range(1, 6)] + [obj(n) for n in STATUES]
    sheet = Image.new("RGBA", (sum(i.width for i in ims) + 6 * len(ims), 34), (48, 96, 48, 255))
    x = 2
    for i in ims:
        sheet.paste(i, (x, 34 - i.height - 1), i)
        x += i.width + 6
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(out)
    print(out)
