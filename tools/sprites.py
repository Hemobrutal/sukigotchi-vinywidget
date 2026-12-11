"""Turns the art in art/ into the sprites of the widget: sprites/*.png, sprites/atlas.json
and preview.png.

The art is drawn big, on a flat magenta background:

    art/suki.png     Suki in 12 poses, 4 columns x 3 rows
    art/device.png   the egg with its halo and wings, with a magenta screen
    art/icons.png    the icons, gifts and weather, in rows

This script cuts each piece out of the magenta, shrinks it to real pixels and lays out the
sheets the page uses. Change a picture in art/ and run:

    python tools/sprites.py

It needs Pillow and NumPy (pip install pillow numpy).
"""

import json
import pathlib
from collections import deque

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / "art"
OUT = ROOT / "sprites"


def load(name):
    """The picture, and where its magenta background is."""
    image = np.asarray(Image.open(ART / name).convert("RGB")).astype(float)
    r, g, b = image[..., 0], image[..., 1], image[..., 2]
    return image, ((r - g) > 90) & ((b - g) > 90)


def shrink(image, background, box, factor):
    """Shrinks the art in `box` by `factor`. A pixel is kept when most of its block is art,
    with the mean colour of that art; the rest is transparent."""
    x0, y0, x1, y1 = box
    width, height = int(np.ceil((x1 - x0) / factor)), int(np.ceil((y1 - y0) / factor))
    out = np.zeros((height, width, 4), np.uint8)
    for j in range(height):
        for i in range(width):
            ys = slice(max(0, int(y0 + j * factor)), int(y0 + (j + 1) * factor))
            xs = slice(max(0, int(x0 + i * factor)), int(x0 + (i + 1) * factor))
            art = ~background[ys, xs]
            if art.size and art.mean() >= 0.5:
                out[j, i, :3] = image[ys, xs][art].mean(0)
                out[j, i, 3] = 255
    return Image.fromarray(out, "RGBA")


def on_canvas(image, size):
    """`image` at the bottom centre of a transparent canvas of `size`."""
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(image, ((size[0] - image.width) // 2, size[1] - image.height))
    return canvas


def breathe(image, cut=0.55):
    """The same pose a breath later: everything above `cut` of its height one pixel higher."""
    line = int(image.height * cut)
    out = Image.new("RGBA", image.size, (0, 0, 0, 0))
    out.alpha_composite(image.crop((0, 1, image.width, line + 1)), (0, 0))
    out.alpha_composite(image.crop((0, line, image.width, image.height)), (0, line))
    return out


def lifted(image, pixels):
    """The same pose, `pixels` higher."""
    out = Image.new("RGBA", image.size, (0, 0, 0, 0))
    out.alpha_composite(image.crop((0, pixels, image.width, image.height)), (0, 0))
    return out


# --- Suki ----------------------------------------------------------------------------------------

POSES = [
    "idle", "blink", "eat", "jump", "sad", "sleep",
    "dance_left", "dance_right", "hot", "dirty", "love", "walk",
]
# The part of each cell of art/suki.png that holds her, with her halo and what floats around her.
CELL_BOX = (18, 88, 313, 366)
FRAME = (51, 48)  # One frame, in pixels.
# How much the art shrinks at each stage: the grown Suki fills the frame.
STAGES = {"baby": 8.2, "little": 6.8, "grown": 5.8}
ANIMATIONS = {
    # name: (frames, frames per second, loops). `+` is a breath later, `^n` n pixels higher.
    "idle": (["idle", "idle+"], 2, True),
    "blink": (["blink", "blink"], 10, False),
    "walk": (["walk", "idle"], 4, True),
    "eat": (["eat", "eat+", "eat", "love"], 5, False),
    "happy": (["jump", "jump^2", "jump^3", "jump^1"], 8, False),
    "sad": (["sad", "sad+"], 2, True),
    "sleep": (["sleep", "sleep+"], 1, True),
    "bath": (["dance_left", "eat", "dance_right", "eat"], 5, True),
    "dance": (["dance_left", "dance_right"], 4, True),
    "hot": (["hot", "hot+"], 3, True),
    "dirty": (["dirty", "dirty+"], 2, True),
    "love": (["love", "love+"], 3, True),
}


def suki_poses(factor):
    image, background = load("suki.png")
    height, width = background.shape
    cell_w, cell_h = width / 4, height / 3
    poses = {}
    for index, name in enumerate(POSES):
        row, col = divmod(index, 4)
        x0, y0 = col * cell_w, row * cell_h
        box = (x0 + CELL_BOX[0], y0 + CELL_BOX[1], x0 + CELL_BOX[2], y0 + CELL_BOX[3])
        poses[name] = on_canvas(shrink(image, background, box, factor), FRAME)
    return poses


def frame(poses, name):
    """A pose, maybe a breath later (`+`) or lifted (`^n`)."""
    if name.endswith("+"):
        return breathe(poses[name[:-1]])
    if "^" in name:
        pose, up = name.split("^")
        return lifted(poses[pose], int(up))
    return poses[name]


# --- The device ----------------------------------------------------------------------------------

DEVICE_SCALE = 4  # The page draws each pixel of the device as 4 x 4 pixels of the screen.
DEVICE_PITCH = 10.7  # Pixels of art/device.png in one pixel of the device.
DEVICE_PHASE = (7.1, 3.0)  # Where its pixel grid starts, x and y.
# The three buttons, in pixels of the device: centre x, centre y, radius.
BUTTONS = [(57, 72, 5), (70, 76, 5), (83, 72, 5)]


def device_pixels():
    """art/device.png on its own pixel grid: each pixel is the median of the centre of its
    block, so the outlines stay sharp."""
    image, _ = load("device.png")
    height, width = image.shape[:2]
    xs = np.arange(DEVICE_PHASE[0] + DEVICE_PITCH / 2, width, DEVICE_PITCH)
    ys = np.arange(DEVICE_PHASE[1] + DEVICE_PITCH / 2, height, DEVICE_PITCH)
    out = np.zeros((len(ys), len(xs), 4), np.uint8)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            block = image[int(y - 2) : int(y + 3), int(x - 2) : int(x + 3)].reshape(-1, 3)
            r, g, b = np.median(block, 0)
            if (r - g) > 90 and (b - g) > 90:
                continue  # magenta: nothing
            if (r - g) > 35 and (b - g) > 35 and r > 90:
                r, g, b = 39, 66, 150  # a magenta fringe on the outline: the outline's navy
            out[j, i] = (r, g, b, 255)
    return out


def holes(alpha):
    """The holes of the device: transparent areas that do not touch its border."""
    height, width = alpha.shape
    seen = np.zeros_like(alpha, bool)
    found = []
    for y in range(height):
        for x in range(width):
            if alpha[y, x] or seen[y, x]:
                continue
            queue, pixels, border = deque([(y, x)]), [], False
            seen[y, x] = True
            while queue:
                cy, cx = queue.popleft()
                pixels.append((cy, cx))
                border |= cy in (0, height - 1) or cx in (0, width - 1)
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < height and 0 <= nx < width and not alpha[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        queue.append((ny, nx))
            if not border:
                found.append(pixels)
    return found


def tint_mask(pixels, screen):
    """What the accent colour paints: inside the egg, from the screen out to its dark
    outline (the plate, its ring, the buttons and the little prints), with their own colours
    so the page can change their hue and keep their light. Only what is on both sides of the
    egg counts, so the wings, which touch the egg, stay as they are."""
    height, width = pixels.shape[:2]
    lum = pixels[..., :3].astype(float) @ [0.3, 0.59, 0.11]
    solid = pixels[..., 3] > 0
    x, y, w, h = screen
    mask = np.zeros((height, width), bool)
    queue = deque()
    for cx in range(x - 1, x + w + 1):
        queue.extend(((y - 1, cx), (y + h, cx)))
    for cy in range(y, y + h):
        queue.extend(((cy, x - 1), (cy, x + w)))
    while queue:
        cy, cx = queue.popleft()
        if not (0 <= cy < height and 0 <= cx < width) or mask[cy, cx]:
            continue
        if not solid[cy, cx] or lum[cy, cx] < 100:
            continue
        mask[cy, cx] = True
        queue.extend(((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)))
    centre = 2 * x + w - 1  # x + mirror x, around the middle of the screen
    mirrored = np.zeros_like(mask)
    for cx in range(width):
        if 0 <= centre - cx < width:
            mirrored[:, cx] = mask[:, centre - cx]
    mask &= mirrored
    out = np.zeros((height, width, 4), np.uint8)
    out[mask] = pixels[mask]
    return out


# --- Icons ---------------------------------------------------------------------------------------

ICON_ROWS = [
    ["icon_food", "icon_play", "icon_bath", "icon_sleep", "icon_pet", "icon_stats", "icon_album", "icon_radio"],
    ["fish", "heart", "heart_empty", "star", "bubble", "note", "zz", "parcel"],
    ["gift_shell", "gift_star", "gift_ribbon", "gift_pearl", "gift_snow", "gift_feather"],
    ["sun", "cloud", "rain", "snow"],
]
ICON = 12  # One icon, in pixels of the screen.


def runs(present, gap=8):
    """The stretches where `present` is true, joined across gaps narrower than `gap`."""
    where = np.where(present)[0]
    out, start, last = [], where[0], where[0]
    for value in where[1:]:
        if value - last > gap:
            out.append((start, last))
            start = value
        last = value
    out.append((start, last))
    return out


def icons():
    image, background = load("icons.png")
    art = ~background
    found = {}
    for names, (y0, y1) in zip(ICON_ROWS, runs(art.any(1))):
        for name, (x0, x1) in zip(names, runs(art[y0 : y1 + 1].any(0))):
            ys = np.where(art[y0 : y1 + 1, x0 : x1 + 1].any(1))[0]
            top, bottom = y0 + ys[0], y0 + ys[-1]
            side = max(x1 - x0 + 1, bottom - top + 1)
            cx, cy = (x0 + x1) / 2, (top + bottom) / 2
            box = (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
            found[name] = on_canvas(shrink(image, background, box, side / ICON), (ICON, ICON))
    return found


# --- Everything ----------------------------------------------------------------------------------


def main():
    OUT.mkdir(exist_ok=True)
    for old in ("device_trim.png", "small.png"):
        (OUT / old).unlink(missing_ok=True)
    atlas = {"suki": {"frame": list(FRAME), "stages": {}}, "item": ICON, "items": {}, "device": {}}

    rows = []
    for stage, factor in STAGES.items():
        poses = suki_poses(factor)
        animations = {}
        for name, (names, fps, loop) in ANIMATIONS.items():
            animations[name] = {"row": len(rows), "frames": len(names), "fps": fps, "loop": loop}
            rows.append([frame(poses, pose) for pose in names])
        atlas["suki"]["stages"][stage] = animations
    columns = max(len(row) for row in rows)
    sheet = Image.new("RGBA", (FRAME[0] * columns, FRAME[1] * len(rows)), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        for c, image in enumerate(row):
            sheet.alpha_composite(image, (c * FRAME[0], r * FRAME[1]))
    sheet.save(OUT / "suki.png", optimize=True)

    found = icons()
    names = [name for row in ICON_ROWS for name in row]
    items = Image.new("RGBA", (ICON * 8, ICON * ((len(names) + 7) // 8)), (0, 0, 0, 0))
    for index, name in enumerate(names):
        place = ((index % 8) * ICON, (index // 8) * ICON)
        items.alpha_composite(found[name], place)
        atlas["items"][name] = list(place)
    items.save(OUT / "items.png", optimize=True)

    pixels = device_pixels()
    screen_pixels = max(holes(pixels[..., 3] > 0), key=len)
    ys = [p[0] for p in screen_pixels]
    xs = [p[1] for p in screen_pixels]
    screen = (min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
    assert len(screen_pixels) == screen[2] * screen[3], "the screen of the device is not a rectangle"
    Image.fromarray(pixels, "RGBA").save(OUT / "device.png", optimize=True)
    Image.fromarray(tint_mask(pixels, screen), "RGBA").save(OUT / "device_tint.png", optimize=True)
    atlas["device"] = {"size": [pixels.shape[1], pixels.shape[0]], "screen": list(screen), "buttons": BUTTONS, "scale": DEVICE_SCALE}
    (OUT / "atlas.json").write_text(json.dumps(atlas, indent=1) + "\n", encoding="utf-8")

    device = Image.fromarray(pixels, "RGBA")
    make_preview(device, screen, suki_poses(STAGES["grown"])["love"], items, atlas)
    print("sprites/ and preview.png drawn; screen", screen)


def make_preview(device, screen, suki, items, atlas):
    """preview.png: the whole device, on a transparent background, as the page shows it: Suki
    happy on its sky, between its two bars of icons."""
    scale = DEVICE_SCALE
    width, height = device.width * scale, device.height * scale
    x, y, w, h = (value * scale for value in screen)
    bar = ICON + 1
    glass = Image.new("RGBA", (w, h))
    for row in range(h):
        t = row / h
        glass.paste((round(205 + 50 * t), round(230 + 25 * t), 255, 255), (0, row, w, row + 1))
    glass.paste((255, 255, 255, 255), (0, h - bar - 6, w, h - bar))
    glass.alpha_composite(suki, (12, h - bar - suki.height + 2))
    bars = Image.new("RGBA", (w, h))
    bars.paste((255, 255, 255, 190), (0, 0, w, bar))
    bars.paste((255, 255, 255, 190), (0, h - bar, w, h))
    bars.paste((191, 224, 255, 255), (0, 0, round(w / 4), bar))
    glass.alpha_composite(bars)
    for index, name in enumerate(ICON_ROWS[0]):
        ix, iy = atlas["items"][name]
        icon = items.crop((ix, iy, ix + ICON, iy + ICON))
        glass.alpha_composite(icon, (round((index % 4) * w / 4 + (w / 4 - ICON) / 2), 1 if index < 4 else h - bar + 1))
    picture = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    picture.alpha_composite(glass, (x, y))
    picture.alpha_composite(device.resize((width, height), Image.NEAREST))
    picture.save(ROOT / "preview.png", optimize=True)


if __name__ == "__main__":
    main()
