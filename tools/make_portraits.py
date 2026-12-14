#!/usr/bin/env python3
"""Render the Linear Pottery portraits: technology, unit and structure icons.

Blender (headless, CPU) renders each scene on a transparent background:
technologies are small modelled scenes (tools/blender/tech_icons.py), units
and structures their own actors as the game shows them
(tools/blender/portrait_scenes.py, tools/blender/actor_lib.py). This script
lays each render on the shared dark backdrop of 0 A.D.'s portraits and writes
it at the game's size under mod/art/textures/ui/session/portraits/:

    technologies/lbk/<name>.png         128 x 128
    units/lbk/<template>.png            256 x 256
    structures/lbk/<template>.png       256 x 256

    tools/make_portraits.py [--blender /usr/sbin/blender] [--keep DIR] [NAME ...]

NAME is a technology scene (`flint_sickles`) or a portrait path
(`units/lbk/infantry_adze.png`); without names, everything. Rendering is
deterministic (fixed seeds), so a rerun only changes the icons whose scene or
model changed. Rerun after a model changes. The output is committed.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


REPO = Path(__file__).resolve().parent.parent
PORTRAITS = REPO / "mod/art/textures/ui/session/portraits"
BLENDER_SCRIPT = REPO / "tools/blender/render_icons.py"


def backdrop(size):
    """The dark slate backdrop of 0 A.D.'s portraits: lighter behind the subject, darker in the corners."""
    image = Image.new("RGB", (size, size))
    cx, cy = size * 0.45, size * 0.38
    data = []
    for y in range(size):
        for x in range(size):
            d = (((x - cx) / size) ** 2 + ((y - cy) / size) ** 2) ** 0.5 / 0.75
            t = min(d, 1.0) ** 1.3
            data.append(tuple(int(a + (b - a) * t) for a, b in zip((74, 84, 92), (16, 19, 24), strict=False)))
    image.putdata(data)
    return image


def compose(render, size):
    """Lay a transparent render on the backdrop, with a soft shadow so that it reads on the dark."""
    render = render.convert("RGBA")
    shadow = Image.new("RGBA", render.size, (0, 0, 0, 0))
    shadow.putalpha(render.getchannel("A").point(lambda a: int(a * 0.55)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(render.size[0] / 90))
    out = backdrop(render.size[0]).convert("RGBA")
    offset = Image.new("RGBA", render.size, (0, 0, 0, 0))
    offset.paste(shadow, (render.size[0] // 120, render.size[0] // 80))
    out = Image.alpha_composite(out, offset)
    out = Image.alpha_composite(out, render)
    out = out.resize((size, size), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(out)
    draw.rectangle((0, 0, size - 1, size - 1), outline=(10, 12, 14, 255))
    return out.convert("RGB")


def draw_badge(image, numeral):
    """A bronze plaque with the phase numeral in the top left corner, as on 0 A.D.'s phase icons."""
    scale = 4
    size = image.size[0]
    w, h = int(size * 0.34) * scale, int(size * 0.26) * scale
    plaque = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(plaque)
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=3 * scale, fill=(70, 44, 20, 255))
    draw.rounded_rectangle(
        (2 * scale, 2 * scale, w - 1 - 2 * scale, h - 1 - 2 * scale), radius=2 * scale, fill=(150, 100, 46, 255)
    )
    stroke = max(2, int(h * 0.09))
    gap = int(w * 0.17)
    x0 = (w - gap * (len(numeral) - 1)) // 2
    gold = (250, 214, 120, 255)
    for k in range(len(numeral)):  # the numerals used are made of I only
        x = x0 + k * gap
        draw.rectangle((x - stroke // 2, int(h * 0.22), x + stroke // 2, int(h * 0.78)), fill=gold)
        draw.rectangle(
            (x - stroke * 3 // 2, int(h * 0.2), x + stroke * 3 // 2, int(h * 0.2) + stroke * 2 // 3), fill=gold
        )
        draw.rectangle(
            (x - stroke * 3 // 2, int(h * 0.8) - stroke * 2 // 3, x + stroke * 3 // 2, int(h * 0.8)), fill=gold
        )
    plaque = plaque.resize((w // scale, h // scale), Image.Resampling.LANCZOS)
    image.paste(plaque, (4, 4), plaque)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*", help="scenes or portrait paths to render (default: all)")
    parser.add_argument("--blender", default="/usr/sbin/blender")
    parser.add_argument("--zip", default="/usr/share/0ad/data/mods/public/public.zip")
    parser.add_argument("--keep", type=Path, help="keep the transparent renders in this directory")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        renders = args.keep or Path(tmp)
        env = dict(os.environ, PATH="/usr/bin:/bin")
        cmd = [
            args.blender,
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            str(BLENDER_SCRIPT),
            "--",
            str(renders),
            args.zip,
            *args.names,
        ]
        result = subprocess.run(cmd, check=False, env=env, capture_output=True, text=True)
        done = [line.split()[1:] for line in result.stdout.splitlines() if line.startswith("[ICON] ")]
        if result.returncode or (args.names and len(done) != len(args.names)):
            sys.stdout.write(result.stdout[-4000:])
            sys.stderr.write(result.stderr[-4000:])
            sys.exit("blender failed")
        for path, size, *badge in done:
            icon = compose(Image.open(renders / path), int(size))
            if badge:
                draw_badge(icon, badge[0])
            (PORTRAITS / path).parent.mkdir(parents=True, exist_ok=True)
            icon.save(PORTRAITS / path)
        print(f"{len(done)} icons written under {PORTRAITS.relative_to(REPO)}")


if __name__ == "__main__":
    main()
