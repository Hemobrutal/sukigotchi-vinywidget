"""Draws the pixel art of Sukigotchi: sprites/*.png, sprites/atlas.json and preview.png.

Suki is drawn by hand, row by row: the outline of each part of her body is written below as
the columns it fills on each row, and her face, halo, wings and patch as small pixel grids.
Change a row here and draw her again:

    python tools/sprites.py

It needs Pillow (pip install pillow).
"""

import json
import math
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "sprites"

# The palette: white, soft sky blue, halos, wings, ribbons and hearts.
P = {
    "white": (255, 255, 255),
    "snow": (238, 243, 251),
    "mist": (214, 223, 239),
    "shadow": (190, 202, 225),
    "patch": (176, 187, 208),
    "patch_dark": (152, 164, 190),
    "line": (82, 98, 140),
    "soft_line": (150, 166, 200),
    "eye": (31, 39, 64),
    "iris": (74, 90, 133),
    "blush": (247, 190, 206),
    "tongue": (240, 138, 160),
    "halo": (191, 224, 255),
    "halo_line": (143, 181, 232),
    "wing": (222, 236, 255),
    "ribbon": (169, 196, 239),
    "heart": (255, 143, 177),
    "sky": (142, 197, 255),
    "night": (43, 53, 102),
    "dirt": (150, 140, 128),
}

# --- Suki -------------------------------------------------------------------------------------

W, H = 46, 39  # One frame.
ANCHOR_X, GROUND = 24.0, 38.0  # She shrinks towards this point when she is smaller.
STAGES = {"baby": 0.72, "little": 0.86, "grown": 1.0}


def spans(first_row, rows):
    """The pixels of a part: on each row from `first_row`, the columns from..to it fills."""
    return {(x, first_row + r) for r, (a, b) in enumerate(rows) for x in range(a, b + 1)}


# Her round head, with chubby cheeks.
HEAD = spans(6, [
    (11, 17), (8, 20), (7, 21), (6, 22), (5, 23), (4, 24), (4, 24), (3, 25), (3, 25), (3, 25),
    (3, 25), (3, 25), (3, 25), (3, 25), (3, 25), (4, 24), (4, 24), (5, 23), (7, 21), (9, 19),
])
# Her body, lying behind her head, getting thinner towards the tail.
BODY = spans(10, [
    (22, 27), (21, 31), (21, 33), (21, 35), (21, 36), (21, 37), (21, 38), (21, 39), (21, 39),
    (21, 39), (21, 39), (20, 38), (19, 38), (16, 37), (6, 37), (5, 37), (5, 36), (5, 36),
    (5, 35), (5, 35), (6, 34), (6, 33), (7, 32), (8, 30), (11, 27),
])
# The two lobes of her tail flippers, raised like a seal's.
TAIL = spans(12, [(41, 43), (40, 44), (39, 45), (38, 45), (38, 44), (39, 42)]) | spans(
    19, [(39, 43), (39, 45), (39, 45), (39, 44), (40, 42)]
)
# Her front flippers: down, a little raised, and waving beside her cheek.
LEFT_FLIPPER = {
    0: spans(28, [(3, 7), (2, 8), (2, 9), (3, 10), (5, 10)]),
    1: spans(25, [(2, 6), (1, 7), (1, 8), (2, 9), (4, 9)]),
    2: spans(17, [(1, 3), (0, 4), (0, 4), (0, 5), (1, 6), (2, 7), (4, 8)]),
}
RIGHT_FLIPPER = spans(30, [(18, 24), (17, 25), (17, 26), (18, 26), (20, 25)])

# Pixel grids. Letters are colours; '.' is nothing.
COLOURS = {
    "e": P["eye"], "i": P["iris"], "w": P["white"], "n": P["line"], "o": P["soft_line"],
    "p": P["tongue"], "b": P["blush"], "h": P["heart"], "y": P["halo"], "Y": P["white"],
    "l": P["halo_line"], "v": P["wing"], "V": P["halo_line"], "g": P["patch"],
    "G": P["patch_dark"], "r": P["ribbon"], "s": P["sky"], "d": P["dirt"], "m": P["mist"],
}
HALO = ["...lllllll...", ".llYYYYYYYll.", "ly.........yl", ".llyyyyyyyll.", "...lllllll..."]
BACK_WING = [
    "......VV.", "....VVvvV", "..VVvvvvV", ".VvvvvVvV", "VvvvVvvV.", "VvvvvvV..", ".VvvvV...",
    "..VVV....",
]
FAR_WING = [".VV", "VvV", "VvV", ".VV"]
PATCH = ["...gggg..", ".ggGggggg", "ggggGGggg", ".gggggGg.", "..ggg...."]
BOW = ["rr.rr", "rrhrr", ".r.r."]
EYES = {
    "open": [".ee.", "ewee", "eeie", "eiie", ".ee."],
    "half": ["....", "....", "eeee", "eiie", ".ee."],
    "closed": ["....", "....", "....", "eeee", "...."],
    "happy": ["....", ".ee.", "e..e", "....", "...."],
    "sad": [".ee.", "eeee", "eiwe", "eiie", ".ee."],
    "wide": [".ee.", "ewwe", "eeie", "eiie", ".ee."],
}
NOSE = ["nnn", ".n."]
MOUTHS = {
    "smile": ["n.n", "..."],
    "tongue": ["n.n", ".p."],
    "open": ["nnn", "npn"],
    "flat": ["nnn", "..."],
    "chew": [".n.", "..."],
    "wavy": [".n.", "n.n"],
}


def stamp(image, grid, x, y, colours=COLOURS, inside=None):
    for row, line in enumerate(grid):
        for col, char in enumerate(line):
            px, py = x + col, y + row
            if char in colours and 0 <= px < image.width and 0 <= py < image.height:
                if inside is None or (px, py) in inside:
                    image.putpixel((px, py), colours[char] + (255,))


def draw_suki(stage, pose):
    scale = STAGES[stage]
    # Everything sits 3 pixels lower than written, so the halo floats free above her head.
    dx, dy = pose.get("dx", 0), pose.get("dy", 0) + 3
    squash = pose.get("squash", 1.0)
    head_dy = -1 if squash > 1.02 else (1 if squash < 0.97 else 0)
    flap = pose.get("flap", 0)

    def place(x, y, ox=0, oy=0):
        """Where a point of the grown Suki lands in this frame."""
        return (
            round(ANCHOR_X + (x - ANCHOR_X) * scale) + dx + ox,
            round(GROUND + (y - GROUND) * scale) + dy + oy,
        )

    def scaled(part, ox=0, oy=0):
        """A part, at the size of this stage, in pixels of this frame."""
        if scale == 1.0:
            moved = {(x + dx + ox, y + dy + oy) for x, y in part}
            return {(x, y) for x, y in moved if 0 <= x < W and 0 <= y < H}
        pixels = set()
        for py in range(H):
            for px in range(W):
                x = math.floor(ANCHOR_X + (px + 0.5 - dx - ox - ANCHOR_X) / scale)
                y = math.floor(GROUND + (py + 0.5 - dy - oy - GROUND) / scale)
                if (x, y) in part:
                    pixels.add((px, py))
        return pixels

    image = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    filled = {}  # pixel -> name of the part that drew it

    def body_part(name, pixels, soft=False):
        """Fills a part in white with soft shade at its bottom, and outlines it: dark against
        nothing, soft against the parts already drawn behind it."""
        for x, y in pixels:
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) in pixels or not (0 <= nx < W and 0 <= ny < H):
                    continue
                colour = P["soft_line"] if (nx, ny) in filled else P["line"]
                image.putpixel((nx, ny), colour + (255,))
                filled.setdefault((nx, ny), "line")
        for x, y in pixels:
            depth = 0
            while (x, y + depth + 1) in pixels:
                depth += 1
            colour = P["white"]
            if depth == 0:
                colour = P["mist"]
            elif depth <= 2 and not soft:
                colour = P["snow"]
            image.putpixel((x, y), colour + (255,))
            filled[(x, y)] = name

    # From the back to the front.
    fx, fy = place(1, 10, 0, head_dy - flap)
    stamp(image, FAR_WING, fx, fy)
    tail = scaled(TAIL, 0, -pose.get("tail", 0))
    body_part("tail", tail)
    body = scaled(BODY)
    body_part("body", body)
    px_, py_ = place(29, 13)
    stamp(image, PATCH, px_, py_, inside=body)
    bx, by = place(34, 22)
    stamp(image, BOW, bx, by)
    wx, wy = place(28, 6, 0, -flap)
    stamp(image, BACK_WING, wx, wy)
    head = scaled(HEAD, 0, head_dy)
    body_part("head", head)
    # A soft shadow on her body under her chin.
    for x, y in body:
        if (x, y) not in head and filled.get((x, y)) == "body" and ((x, y - 1) in head or (x, y - 2) in head):
            image.putpixel((x, y), P["snow"] + (255,))
    level = pose.get("flipper", 0)
    body_part("flipper", scaled(LEFT_FLIPPER[level]), soft=True)
    right = pose.get("right_flipper", level)
    body_part("flipper", scaled(RIGHT_FLIPPER, right, -2 * right), soft=True)

    # The halo floats above her head.
    hx, hy = place(8, 0, pose.get("halo_tilt", 0), head_dy - 2 + round(pose.get("halo_lift", 0)))
    stamp(image, HALO, hx, hy)

    # Her face, in whole pixels at every size.
    eyes = pose.get("eyes", "open")
    for ex in (10.5, 19.5):
        x, y = place(ex, 17, 0, head_dy)
        stamp(image, EYES[eyes], x - 2, y - 2)
    nx, ny = place(15, 21, 0, head_dy)
    stamp(image, NOSE, nx - 1, ny - 1)
    stamp(image, MOUTHS[pose.get("mouth", "smile")], nx - 1, ny + 1)
    blush = "bbbb" if pose.get("blush_big") else "bbb"
    for bx_ in (7, 23):
        x, y = place(bx_, 21, 0, head_dy)
        stamp(image, [blush], x - len(blush) // 2, y)
    # Whiskers: two soft dots on each side of her nose.
    for wx_ in (11, 12, 18, 19):
        x, y = place(wx_, 22, 0, head_dy)
        stamp(image, ["o"], x, y)
    if pose.get("tear"):
        x, y = place(9, 21, 0, head_dy)
        stamp(image, ["s", "s"], x, y + pose["tear"] - 1)
    if pose.get("sweat"):
        x, y = place(24, 10, 0, head_dy)
        stamp(image, [".s", "ss", "ss"], x, y + pose["sweat"] - 1)
    if pose.get("dirt"):
        for x, y in ((24, 27), (31, 29), (8, 14), (34, 25))[: 2 + pose["dirt"]]:
            stamp(image, ["dd"], *place(x, y))
    return image


def frames_for(name):
    """The poses of each animation."""
    if name == "idle":
        return [
            {"squash": 1.0},
            {"squash": 1.03, "dy": 0},
            {"squash": 1.05, "halo_lift": -0.5},
            {"squash": 1.03},
        ]
    if name == "blink":
        return [{"eyes": "half"}, {"eyes": "closed"}]
    if name == "walk":
        return [
            {"flipper": 1, "right_flipper": 0, "tail": 1},
            {"dy": -1, "squash": 1.03, "flap": 1},
            {"flipper": 0, "right_flipper": 1, "tail": 0},
            {"dy": -1, "squash": 1.03, "flap": 1},
        ]
    if name == "eat":
        return [
            {"mouth": "open", "eyes": "wide"},
            {"mouth": "chew", "eyes": "happy", "squash": 0.97},
            {"mouth": "open", "eyes": "happy"},
            {"mouth": "tongue", "eyes": "happy", "blush_big": True},
        ]
    if name == "happy":
        return [
            {"squash": 0.92, "eyes": "happy", "mouth": "open"},
            {"dy": -3, "squash": 1.06, "eyes": "happy", "mouth": "open", "flipper": 2, "flap": 1},
            {"dy": -4, "squash": 1.04, "eyes": "happy", "mouth": "tongue", "flipper": 2, "flap": 2},
            {"dy": -2, "eyes": "happy", "mouth": "open", "flipper": 1, "flap": 1},
        ]
    if name == "sad":
        return [
            {"eyes": "sad", "mouth": "wavy", "halo_tilt": 1, "squash": 0.96, "tear": 1},
            {"eyes": "sad", "mouth": "wavy", "halo_tilt": 1, "squash": 0.96, "tear": 2},
        ]
    if name == "sleep":
        return [
            {"eyes": "closed", "mouth": "flat", "squash": 0.95, "halo_lift": 0.5},
            {"eyes": "closed", "mouth": "chew", "squash": 0.99, "halo_lift": 0.5},
        ]
    if name == "bath":
        return [
            {"eyes": "happy", "mouth": "tongue", "flipper": 2, "right_flipper": 0},
            {"eyes": "happy", "mouth": "open", "flipper": 1, "right_flipper": 1, "dy": -1},
            {"eyes": "happy", "mouth": "tongue", "flipper": 0, "right_flipper": 2},
            {"eyes": "happy", "mouth": "open", "flipper": 1, "right_flipper": 1, "dy": -1},
        ]
    if name == "dance":
        return [
            {"dx": -1, "eyes": "happy", "mouth": "tongue", "flipper": 2, "right_flipper": 0, "tail": 1},
            {"dy": -1, "eyes": "happy", "mouth": "open", "flipper": 1, "right_flipper": 1, "flap": 1},
            {"dx": 1, "eyes": "happy", "mouth": "tongue", "flipper": 0, "right_flipper": 2, "tail": 1},
            {"dy": -1, "eyes": "happy", "mouth": "open", "flipper": 1, "right_flipper": 1, "flap": 1},
        ]
    if name == "hot":
        return [
            {"eyes": "half", "mouth": "open", "sweat": 1, "blush_big": True},
            {"eyes": "half", "mouth": "tongue", "sweat": 2, "blush_big": True, "squash": 0.98},
        ]
    if name == "dirty":
        return [
            {"eyes": "half", "mouth": "flat", "dirt": 1},
            {"eyes": "half", "mouth": "wavy", "dirt": 2, "squash": 0.98},
        ]
    if name == "love":
        return [
            {"eyes": "happy", "mouth": "smile", "blush_big": True, "flap": 1},
            {"eyes": "happy", "mouth": "tongue", "blush_big": True, "squash": 1.04, "flap": 2},
        ]
    raise ValueError(name)


ANIMATIONS = {
    # name: frames per second, and whether it loops.
    "idle": (3, True),
    "blink": (10, False),
    "walk": (6, True),
    "eat": (5, False),
    "happy": (8, False),
    "sad": (2, True),
    "sleep": (1, True),
    "bath": (5, True),
    "dance": (6, True),
    "hot": (3, True),
    "dirty": (2, True),
    "love": (3, True),
}


# Colours of the 8 x 8 grids of the items.
ITEM_COLOURS = {
    "#": P["eye"],
    "o": P["white"],
    "i": P["iris"],
    "p": P["tongue"],
    "b": P["blush"],
    "h": P["heart"],
    "w": P["sky"],
    "d": P["dirt"],
    "n": P["line"],
    "l": P["halo_line"],
    "m": P["mist"],
    "y": P["halo"],
    "k": P["night"],
    "g": P["patch"],
    "r": P["ribbon"],
    "s": P["sky"],
}


# --- Items: 8 x 8 grids ----------------------------------------------------------------------

ITEMS = {
    # Menu icons.
    "icon_food": ["........", "..ssss.s", ".s#sssss", "ssssssss", ".sssss.s", "..ssss..", "........", "........"],
    "icon_play": ["..yyyy..", ".yhhyyy.", "yhhyyyyy", "yyyyyhhy", "yyyyyhhy", "yyyhhyyy", ".yyhhyy.", "..yyyy.."],
    "icon_bath": ["...s....", "...s....", "..sss...", ".sssss..", ".ssosss.", ".sssss..", "..sss.o.", "......o."],
    "icon_sleep": ["..kkk...", ".kkk....", "kkk.....", "kkk...k.", "kkk..kkk", ".kkk..k.", "..kkkk..", "........"],
    "icon_pet": ["........", ".hh.hh..", "hhhhhhh.", "hhhohhh.", ".hhhhh..", "..hhh...", "...h....", "........"],
    "icon_stats": ["........", "h.......", "h..h....", "h..h..h.", "h..h..h.", "h..h..h.", "nnnnnnnn", "........"],
    "icon_album": ["nnnnnnn.", "nmmmmmn.", "nmyymmn.", "nmmyymn.", "nmsssmn.", "nssssmn.", "nnnnnnn.", "........"],
    "icon_radio": ["...ss...", "...sss..", "...s.ss.", "...s..s.", ".sss....", "sssss...", "sssss...", ".sss...."],
    # Things.
    "fish": ["........", "..ssss.s", ".s#sssss", "ssssssss", ".sssss.s", "..ssss..", "........", "........"],
    "heart": ["........", ".hh.hh..", "hhhhhhh.", "hohhhhh.", ".hhhhh..", "..hhh...", "...h....", "........"],
    "heart_empty": ["........", ".nn.nn..", "n..n..n.", "n.....n.", ".n...n..", "..n.n...", "...n....", "........"],
    "star": ["...y....", "...y....", "..yyy...", "yyyoyyy.", "..yyy...", ".yy.yy..", ".y...y..", "........"],
    "bubble": ["........", "..lll...", ".l.o.l..", ".l...l..", ".l...l..", "..lll...", "........", "........"],
    "note": ["...nnnn.", "...n..n.", "...n..n.", "...n..n.", ".nnn.nn.", "nnnnnnn.", ".nn.nn..", "........"],
    "zz": ["........", ".kkkk...", "...k....", "..k.....", ".kkkk.kk", "......k.", ".....kk.", "........"],
    "parcel": ["........", ".rrrrrr.", "rmmhmmmr", "rmmhmmmr", "rhhhhhhr", "rmmhmmmr", ".rrrrrr.", "........"],
    # Gifts Suki brings.
    "gift_shell": ["........", "...hh...", "..hbbh..", ".hbhbbh.", ".hbhbbh.", "hbhbhbbh", ".hhhhhh.", "........"],
    "gift_star": ["...y....", "..yyy...", "yyyyyyy.", ".yyoyy..", "..yyy...", ".yy.yy..", "yy...yy.", "........"],
    "gift_ribbon": ["........", "rr...rr.", "rmr.rmr.", "rmmhmmr.", "rmr.rmr.", "rr.r.rr.", "...r....", "...r...."],
    "gift_pearl": ["........", "..mmm...", ".mooom..", ".moomm..", ".mommm..", "..mmm...", "........", "........"],
    "gift_snow": ["...s....", ".s.s.s..", "..sss...", "sssosss.", "..sss...", ".s.s.s..", "...s....", "........"],
    "gift_feather": [".....ll.", "....lwl.", "...lwwl.", "..lwwl..", ".lwwl...", ".lwl....", "l.l.....", "........"],
    # Weather.
    "sun": ["...y....", ".y.y.y..", "..yyy...", "yyyoyyy.", "..yyy...", ".y.y.y..", "...y....", "........"],
    "cloud": ["........", "...mm...", "..mooom.", ".mooooom", "mooooooo", ".mmmmmm.", "........", "........"],
    "rain": ["...mm...", "..mooom.", ".mmmmmm.", "........", ".s..s..s", "s..s..s.", "........", "........"],
    "snow": ["...mm...", "..mooom.", ".mmmmmm.", "........", ".o..o..o", "........", "o..o..o.", "........"],
}


# --- The device: a classic egg, in the Cloud Angel style -----------------------------------------

DW, DH = 210, 144
SCREEN = (69, 48, 72, 60)  # x, y, width, height
BUTTONS = [(89, 118), (105, 121), (121, 118)]
EGG = (105, 77, 60, 65, 0.1)  # centre x, centre y, half width, half height, how much wider below
RIM = (4, 7)  # The accent ring: from 4 to 7 pixels inside the edge of the egg, all the way round.
STAR = ["..y..", ".yYy.", "yYYYy", ".yYy.", "..y.."]
HEART = [".h.h.", "hhhhh", ".hhh.", "..h.."]


def egg(cx, cy, rx, ry, wider):
    """An egg: round on top, a little wider at the bottom."""

    def inside(x, y):
        t = (y - cy) / ry
        if abs(t) >= 1:
            return False
        return abs(x - cx) <= rx * (1 + wider * t) * math.sqrt(1 - t * t)

    return inside


def ring(cx, cy, rx, ry, width):
    def inside(x, y):
        outer = ((x - cx) / (rx + width / 2)) ** 2 + ((y - cy) / (ry + width / 2)) ** 2 <= 1
        inner = ((x - cx) / (rx - width / 2)) ** 2 + ((y - cy) / max(ry - width / 2, 0.1)) ** 2 <= 1
        return outer and not inner

    return inside


def leaf(bx, by, angle, length, width, bend):
    """A feather: from its base along `angle`, round, then pointed, its tip bending upward.
    Returns whether a point is in it, and how far along it (0 at the base, 1 at the tip)."""
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx

    def along(x, y):
        px, py = x - bx, y - by
        t = (px * dx + py * dy) / length
        if not 0 <= t <= 1:
            return None
        s = px * nx + py * ny - bend * length * t * t
        # Full width most of the way, then a pointed tip.
        half = width * (1.0 if t < 0.55 else math.sqrt(max(0.0, (1 - t) / 0.45)))
        return t if abs(s) <= half else None

    return along


TIERS = {
    # The feathers behind are bluer, the ones in front whiter: that gives the wing its depth.
    "long": [P["halo"], P["wing"], P["white"]],
    "middle": [P["wing"], P["white"], P["white"]],
    "small": [P["white"], P["white"], P["white"]],
}


def draw_wing(image, rx, ry, size=1.0):
    """A left angel wing, its shoulder at (rx, ry): long feathers behind, middle ones over
    them and small ones along its top edge. A strong line goes round the outside, and a
    soft one between feathers."""
    owner = {}

    def layer(along, tones, name):
        pixels = {}
        for y in range(image.height):
            for x in range(image.width):
                t = along(x + 0.5, y + 0.5)
                if t is not None:
                    pixels[(x, y)] = t
        for (x, y) in pixels:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in pixels or not (0 <= q[0] < image.width and 0 <= q[1] < image.height):
                    continue
                if q in owner and owner[q] != "edge":
                    image.putpixel(q, P["halo"] + (255,))
                else:
                    image.putpixel(q, P["halo_line"] + (255,))
                    owner[q] = "edge"
        for (x, y), t in pixels.items():
            tone = tones[0] if t < 0.3 else (tones[1] if t < 0.65 else tones[2])
            image.putpixel((x, y), tone + (255,))
            owner[(x, y)] = name

    def arm(s):
        """The top edge of the wing: an arc from the shoulder, up and out to the tip."""
        return rx - 34 * size * s, ry - (32 * s + 10 * s * (1 - s)) * size

    rows = [
        # (tier, feathers, from, to along the arm, angle at the shoulder, at the tip,
        #  length there, there, width)
        ("long", 7, 0.10, 1.0, 135, 208, 30, 24, 3.6),
        ("middle", 6, 0.06, 0.80, 128, 192, 18, 14, 3.4),
        ("small", 7, 0.0, 0.92, 118, 178, 9, 7, 3.0),
    ]
    for tier, count, start, end, first, last, near, far, width in rows:
        # From the tip to the shoulder: each feather lies over the one above it.
        for i in reversed(range(count)):
            k = i / (count - 1)
            bx, by = arm(start + (end - start) * k)
            along = leaf(bx, by, first + (last - first) * k, (near + (far - near) * k) * size, width * size, 0.12)
            layer(along, TIERS[tier], tier)


def draw_device():
    """The shell, and apart its trim, which the page paints in the accent colour."""
    shell = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    trim = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))

    # Wings behind the egg, coming out of its shoulders.
    left_wing = Image.new("RGBA", (DW // 2, DH), (0, 0, 0, 0))
    draw_wing(left_wing, 60, 64)
    shell.alpha_composite(left_wing)
    shell.alpha_composite(left_wing.transpose(Image.FLIP_LEFT_RIGHT), (DW - DW // 2, 0))

    # The halo above it.
    halo = ring(105, 7, 22, 3.4, 3)
    for y in range(DH):
        for x in range(DW):
            if halo(x + 0.5, y + 0.5):
                shell.putpixel((x, y), (P["white"] if y < 6 else P["halo"]) + (255,))
    for y in range(DH):
        for x in range(DW):
            if not halo(x + 0.5, y + 0.5) and any(
                halo(x + 0.5 + ox, y + 0.5 + oy) for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            ):
                shell.putpixel((x, y), P["halo_line"] + (255,))

    # The egg, and how far each of its pixels is from its edge: the rim follows the edge.
    cx, cy, rx, ry, wider = EGG
    shape = egg(cx, cy, rx, ry, wider)
    inside = {(x, y) for y in range(DH) for x in range(DW) if shape(x + 0.5, y + 0.5)}
    edge = [
        (x, y)
        for x, y in inside
        if any((x + ox, y + oy) not in inside for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    ]

    def depth(x, y):
        return min(math.hypot(x - ex, y - ey) for ex, ey in edge)

    rim_out, rim_in = RIM
    for x, y in inside:
        d = depth(x, y)
        if d < rim_out:
            # The pearl shell, lit from the top left.
            light = -0.55 * (x - cx) / rx - 0.75 * (y - cy) / ry
            colour = P["white"] if light > -0.3 else (P["snow"] if light > -0.62 else P["mist"])
        elif d < rim_in:
            colour = P["white"]
            trim.putpixel((x, y), (255, 255, 255, 255))
        else:
            # The face plate: soft sky at the top, white at the bottom.
            t = max(0.0, min(1.0, (y - 14) / 110))
            colour = tuple(round(a + (b - a) * t) for a, b in zip(P["wing"], P["white"]))
        shell.putpixel((x, y), colour + (255,))
    for x, y in inside:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in inside and 0 <= nx < DW and 0 <= ny < DH:
                shell.putpixel((nx, ny), P["halo_line"] + (255,))

    # The screen must sit well inside the rim, and the buttons too.
    sx, sy, sw, sh = SCREEN
    for corner in ((sx - 2, sy - 2), (sx + sw + 1, sy - 2), (sx - 2, sy + sh + 1), (sx + sw + 1, sy + sh + 1)):
        assert depth(*corner) >= rim_in + 3, f"the screen does not fit inside the rim at {corner}"
    for bx, by in BUTTONS:
        assert depth(bx, by) >= rim_in + 9, f"the button at {(bx, by)} does not fit inside the rim"

    # Little stars and hearts printed on the plate, above the screen.
    for x, y in ((79, 30), (126, 30)):
        stamp(shell, STAR, x, y)
    for x, y in ((91, 36), (114, 36)):
        stamp(shell, HEART, x, y)
    stamp(shell, ["..lllll..", ".l.....l.", "..lllll..", "....h....", "...hhh...", "....h...."], 101, 25)
    # The bezel of the screen, and the screen itself, a hole the page paints behind.
    for x in range(sx - 2, sx + sw + 2):
        for y in range(sy - 2, sy + sh + 2):
            corner = x in (sx - 2, sx + sw + 1) and y in (sy - 2, sy + sh + 1)
            if not corner:
                shell.putpixel((x, y), P["soft_line"] + (255,))
    for x in range(sx, sx + sw):
        for y in range(sy, sy + sh):
            shell.putpixel((x, y), (0, 0, 0, 0))
    # Three round buttons, in the accent colour with a white shine.
    for bx, by in BUTTONS:
        for x in range(bx - 7, bx + 8):
            for y in range(by - 7, by + 8):
                d = math.hypot(x + 0.5 - bx, y + 0.5 - by)
                if d <= 6.6:
                    shell.putpixel((x, y), P["halo_line"] + (255,))
                if d <= 5.8:
                    trim.putpixel((x, y), (255, 255, 255, 255))
                if math.hypot(x + 0.5 - bx + 2, y + 0.5 - by + 2) <= 1.6:
                    shell.putpixel((x, y), P["white"] + (255,))
                    trim.putpixel((x, y), (0, 0, 0, 0))
    return shell, trim


def main():
    OUT.mkdir(exist_ok=True)
    atlas = {"suki": {"frame": [W, H], "stages": {}}, "items": {}, "device": {}}
    rows = []
    for stage in STAGES:
        animations = {}
        for name, (fps, loop) in ANIMATIONS.items():
            poses = frames_for(name)
            animations[name] = {"row": len(rows), "frames": len(poses), "fps": fps, "loop": loop}
            rows.append([draw_suki(stage, pose) for pose in poses])
        atlas["suki"]["stages"][stage] = animations
    columns = max(len(row) for row in rows)
    suki = Image.new("RGBA", (W * columns, H * len(rows)), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        for c, image in enumerate(row):
            suki.paste(image, (c * W, r * H))
    suki.save(OUT / "suki.png")
    images = []
    for index, name in enumerate(ITEMS):
        image = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
        stamp(image, ITEMS[name], 0, 0, ITEM_COLOURS)
        images.append(image)
        atlas["items"][name] = [(index % 8) * 8, (index // 8) * 8]
    item_sheet = Image.new("RGBA", (64, 8 * math.ceil(len(images) / 8)), (0, 0, 0, 0))
    for index, image in enumerate(images):
        item_sheet.paste(image, ((index % 8) * 8, (index // 8) * 8))
    item_sheet.save(OUT / "items.png")
    shell, trim = draw_device()
    shell.save(OUT / "device.png")
    trim.save(OUT / "device_trim.png")
    atlas["device"] = {"size": [DW, DH], "screen": list(SCREEN), "buttons": BUTTONS}
    (OUT / "atlas.json").write_text(json.dumps(atlas, indent=1) + "\n", encoding="utf-8")
    make_preview(shell, trim, rows)
    print("sprites/ and preview.png drawn")


def make_preview(shell, trim, rows):
    """preview.png, 512 x 512: the device on a soft sky, with Suki happy inside."""
    scale = 2
    sky = Image.new("RGBA", (512, 512))
    for y in range(512):
        colour = tuple(round(a + (b - a) * y / 511) for a, b in zip(P["white"], P["halo"]))
        sky.paste(colour + (255,), (0, y, 512, y + 1))
    device = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    sx, sy, sw, sh = SCREEN
    for y in range(sy, sy + sh):
        t = (y - sy) / sh
        colour = tuple(round(a + (b - a) * t) for a, b in zip((205, 230, 255), P["white"]))
        device.paste(colour + (255,), (sx, y, sx + sw, y + 1))
    device.paste(P["white"] + (255,), (sx, sy + sh - 16, sx + sw, sy + sh - 10))
    accent = Image.new("RGBA", (DW, DH), (93, 157, 246, 255))
    device.alpha_composite(shell)
    device.paste(accent, (0, 0), trim)
    love = rows[len(ANIMATIONS) * 2 + list(ANIMATIONS).index("love")][1]
    device.alpha_composite(love, (sx + 13, sy + 10))
    big = device.resize((DW * scale, DH * scale), Image.NEAREST)
    sky.alpha_composite(big, ((512 - DW * scale) // 2, (512 - DH * scale) // 2))
    sky.convert("RGB").save(ROOT / "preview.png")


if __name__ == "__main__":
    main()
