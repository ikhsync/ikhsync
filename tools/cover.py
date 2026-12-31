"""Reframe the finished GIF for narrow screens and export the two posters.

Run `python tools/cover.py` with Python 3.10+, Pillow and NumPy. This uses
the Segoe UI, Georgia and Consolas fonts installed on Windows. On other
systems, set DARK_MATTER_FONTS to a directory containing the same fonts.
No network access or original gas renderer is required.
"""

import os
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
FONTS = Path(os.environ.get("DARK_MATTER_FONTS", "C:/Windows/Fonts"))
AA = 3
PAPER = "#f4edff"
LILAC = "#dcbeff"
INK = "#070510"


def lettering(size, *, social):
    layer = Image.new("RGBA", tuple(AA * s for s in size))
    brush = ImageDraw.Draw(layer)

    def text(x, baseline, s, font, pts, color, spacing=0):
        face = ImageFont.truetype(str(FONTS / (font + ".ttf")), int(pts * AA))
        for char in s:
            brush.text((round(AA * x), AA * baseline), char, fill=color, anchor="ls", font=face)
            x += face.getlength(char) / AA + spacing

    def spark(x, y, radius):
        points = [(0, -1), (.24, -.26), (1, 0), (.24, .26),
                  (0, 1), (-.24, .26), (-1, 0), (-.24, -.26)]
        brush.polygon([(AA * (x + a * radius), AA * (y + b * radius))
                       for a, b in points], fill=LILAC)

    if social:
        spark(95, 176, 14)
        text(132, 185, "IKHSYNC", "consola", 31, LILAC, 7)
        text(76, 313, "Dark Matter", "seguisb", 94, PAPER, -2)
        text(80, 385, "One flash. Two arrivals.", "georgiai", 39, "#ded2ee")
        # Two instances of the same sharply rising pulse with a smaller shoulder.
        for x, color in [(84, "#e5ccff"), (280, "#b782f8")]:
            points = [(0, 0), (30, 0), (42, -3), (48, -14), (56, -49),
                      (63, -16), (71, -8), (81, -21), (90, -15), (102, -5),
                      (116, -2), (132, 0), (196, 0)]
            brush.line([(AA * (x + u), AA * (480 + v)) for u, v in points],
                       fill=color, width=AA * 3, joint="curve")
    else:
        spark(50, 119, 12)
        text(78, 130, "DARK MATTER", "consola", 34, LILAC, 3)
        text(34, 216, "IKHSYNC", "seguisb", 73, PAPER, 3.6)
        text(38, 276, "Beyond the event horizon.", "georgiai", 29, "#deceec")
    return layer.resize(size, Image.Resampling.LANCZOS)


def framing(size, x_center, y_center, scale, *, social=False):
    """Use the same crop, star field and feather for every frame."""
    width, height = size
    origin = (x_center - 736 * scale, y_center - 195 * scale)
    matrix = (1 / scale, 0, -origin[0] / scale, 0, 1 / scale, -origin[1] / scale)
    y, x = np.mgrid[:height, :width]
    u, v = (x - origin[0]) / scale, (y - origin[1]) / scale
    edge = np.minimum(np.minimum(v, 390 - v) / 42, (u - 404) / 112)
    # Keep the last letter clear of the brightest part of the accretion disk.
    edge = np.minimum(edge, (x - 497) / 222 if social else (x - 325) / 117)
    ramp = np.clip(edge, 0, 1)
    ramp *= ramp * (3 - 2 * ramp)
    mask = Image.fromarray(np.rint(ramp * 255).astype(np.uint8))
    base = Image.new("RGB", size, INK)
    sky = ImageDraw.Draw(base)
    rng = Random(1207)
    for _ in range(width * height // 920):
        px, py = rng.randrange(width), rng.randrange(height)
        value = int(13 + 83 * rng.random() ** 5)
        sky.point((px, py), fill=(value, int(value * .73), int(value * 1.52)))
    type_layer = lettering(size, social=social)

    def draw(frame):
        art = frame.convert("RGB").transform(size, Image.Transform.AFFINE, matrix,
                                             Image.Resampling.BICUBIC, fillcolor=INK)
        picture = Image.composite(art, base, mask)
        picture.paste(type_layer, mask=type_layer.getchannel("A"))
        return picture

    return draw


def save_still(frame, filename):
    frame.save(OUT / filename, "JPEG", quality=95, subsampling=0, optimize=True)


def save_lens(frame):
    # A transparent edge lets the same disk sit between the two paths on Pages.
    disk = frame.convert("RGBA").crop((406, 0, 1024, 390))
    y, x = np.mgrid[:disk.height, :disk.width]
    edge = np.minimum(np.minimum(x, disk.width - x) / 126,
                      np.minimum(y, disk.height - y) / 50)
    a = np.clip(edge, 0, 1)
    disk.putalpha(Image.fromarray(np.rint(255 * a * a * (3 - 2 * a)).astype(np.uint8)))
    pages = ROOT / "docs"
    pages.mkdir(exist_ok=True)
    disk.save(pages / "lens.webp", "WEBP", quality=96, method=6)


def main():
    mobile = framing((720, 392), 543, 188, .83)
    card = framing((1280, 640), 938, 306, 1.55, social=True)
    OUT.mkdir(exist_ok=True)
    with Image.open(ROOT / "dark-matter.gif") as original:
        if original.size != (1024, 390):
            raise ValueError("The framing coordinates refer to the 1024 × 390 render.")
        durations, frames = [], []
        for frame in ImageSequence.Iterator(original):
            durations.append(frame.info["duration"])
            frames.append(mobile(frame))
            if len(frames) == 22:
                save_still(frame.convert("RGB"), "poster.jpg")
                save_still(frames[-1], "mobile.jpg")
                save_still(card(frame), "social.jpg")
                save_lens(frame)

    # A single palette keeps the lettering stationary across all 60 frames.
    swatches = Image.new("RGB", (frames[0].width, frames[0].height * 4))
    for index, sample in enumerate(frames[::15]):
        swatches.paste(sample, (0, sample.height * index))
    palette = swatches.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    indexed[0].save(OUT / "mobile.gif", save_all=True, append_images=indexed[1:],
                    duration=durations, loop=0, optimize=True, disposal=1)


if __name__ == "__main__":
    main()
