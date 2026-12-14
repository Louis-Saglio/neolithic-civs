#!/usr/bin/env python3
"""Make the mod's generated icons: the flint subtypes, the civilisations' emblems and minimap frames.

0 A.D. ships its icons only as cached DDS in public.zip. This script writes the
GUI icon definitions of the flint subtypes (the mod keeps the engine code
`metal` and shows it as Flint; the stone and flint icons themselves are
rendered by tools/make_portraits.py), copies a plain minimap
frame for each civilisation code and draws the emblems: Linear Pottery's
(a round-bottomed bowl with incised curved bands, the pottery the culture is
named after) and the Yamnaya's (a solid wheel of three doweled planks on red
ochre).
The output is committed; rerun only to change the icons.

    tools/make_icons.py [--zip /usr/share/0ad/data/mods/public/public.zip]
"""

import argparse
import io
import json
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw


REPO = Path(__file__).resolve().parent.parent
MOD = REPO / "mod"
GUI_OUT = MOD / "gui/common/resources"
MINIMAP_BACKGROUND_IN_ZIP = "art/textures/ui/session/icons/bkg/background_circle_germ.png.cached.dds"
MINIMAP_BACKGROUND_OUT = MOD / "art/textures/ui/session/icons/bkg/background_circle_{civ}.png"
EMBLEM_OUT = MOD / "art/textures/ui/session/portraits/emblems/emblem_{civ}.png"
CIVS = ("lbk", "yamn")


GUI_ICON = """<?xml version="1.0" encoding="utf-8"?>

<setup>
\t<icon name="icon_{name}"
\t\tsprite="stretched:session/icons/resources/{icon}_small.png"
\t\tsize="16 16"
\t/>
</setup>
"""


def draw_emblem():
    """A 128 x 128 emblem: a clay disc with a dark rim and an incised bowl."""
    scale = 4
    size = 128 * scale
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    def s(*values):
        return [v * scale for v in values]

    draw.ellipse(s(4, 4, 124, 124), fill=(92, 64, 40, 255))
    draw.ellipse(s(10, 10, 118, 118), fill=(176, 138, 96, 255))
    # The bowl (Kumpf): three-quarters of a sphere, flat rim.
    draw.chord(s(26, 18, 102, 110), start=0, end=180, fill=(122, 92, 62, 255))
    draw.rectangle(s(26, 60, 102, 64), fill=(122, 92, 62, 255))
    draw.line(s(28, 62, 100, 62), fill=(70, 50, 32, 255), width=2 * scale)
    # Incised bands: two parallel curved lines in volutes.
    band = (232, 214, 180, 255)
    for offset in (0, 7):
        draw.arc(s(34, 66 + offset, 64, 96 + offset), start=180, end=360, fill=band, width=2 * scale)
        draw.arc(s(64, 66 + offset, 94, 96 + offset), start=0, end=180, fill=band, width=2 * scale)
    image.resize((128, 128), Image.Resampling.LANCZOS).save(str(EMBLEM_OUT).format(civ="lbk"))


def draw_emblem_yamn():
    """A 128 x 128 emblem: a solid wheel of three planks, doweled, on a red ochre disc."""
    scale = 4
    size = 128 * scale
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    def s(*values):
        return [v * scale for v in values]

    draw.ellipse(s(4, 4, 124, 124), fill=(84, 34, 22, 255))
    draw.ellipse(s(10, 10, 118, 118), fill=(168, 74, 44, 255))
    # The wheel: three vertical planks cut to a disc, the seams darker.
    draw.ellipse(s(22, 22, 106, 106), fill=(58, 40, 26, 255))
    draw.ellipse(s(26, 26, 102, 102), fill=(150, 112, 70, 255))
    for x in (51, 77):
        draw.line(s(x, 27, x, 101), fill=(78, 56, 36, 255), width=2 * scale)
    # Two dowels across the planks, and the hub.
    for y in (44, 84):
        draw.line(s(34, y, 94, y), fill=(98, 72, 46, 255), width=4 * scale)
    draw.ellipse(s(54, 54, 74, 74), fill=(78, 56, 36, 255))
    draw.ellipse(s(59, 59, 69, 69), fill=(36, 26, 18, 255))
    image.resize((128, 128), Image.Resampling.LANCZOS).save(str(EMBLEM_OUT).format(civ="yamn"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", default="/usr/share/0ad/data/mods/public/public.zip", type=Path)
    args = parser.parse_args()

    for directory in (GUI_OUT, MINIMAP_BACKGROUND_OUT.parent, EMBLEM_OUT.parent):
        directory.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.zip) as archive:
        for civ in CIVS:
            background = Image.open(io.BytesIO(archive.read(MINIMAP_BACKGROUND_IN_ZIP)))
            background.save(str(MINIMAP_BACKGROUND_OUT).format(civ=civ))
    metal = json.loads((MOD / "simulation/data/resources/metal.json").read_text())
    for subtype in metal["subtypes"]:
        name = f"metal_{subtype}"
        (GUI_OUT / f"{name}.xml").write_text(GUI_ICON.format(name=name, icon="metal"))
    draw_emblem()
    draw_emblem_yamn()
    print(f"icons written to {GUI_OUT}, {EMBLEM_OUT.parent} and {MINIMAP_BACKGROUND_OUT.parent}")


if __name__ == "__main__":
    main()
