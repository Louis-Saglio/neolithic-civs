#!/usr/bin/env python3
"""Render the Linear Pottery portraits: technology, unit and structure icons.

Blender (headless, CPU) renders each scene on a transparent background:
technologies are small modelled scenes (tools/blender/tech_icons.py), units
and structures their own actors as the game shows them
(tools/blender/portrait_scenes.py, tools/blender/actor_lib.py). This script
lays each render on the shared dark backdrop of 0 A.D.'s portraits and writes
it at the game's size under mod/art/textures/ui/session/portraits/:

    technologies/<civ>/<name>.png       128 x 128
    units/lbk/<template>.png            256 x 256
    structures/<civ>/<template>.png     256 x 256 (other civilisations: modelled scenes,
                                        `structure()` in tech_icons.py)

and the resource icons (`resource_icon()` in tech_icons.py) under
mod/art/textures/ui/session/icons/resources/: <name>.png 64 x 64 and
<name>_small.png 16 x 16, transparent.

    tools/make_portraits.py [--blender /usr/sbin/blender] [--keep DIR] [NAME ...]

NAME is a technology scene (`flint_sickles`, `yamn/plank_wheels`) or a portrait path
(`units/lbk/infantry_adze.png`); without names, everything. Rendering is
deterministic (fixed seeds), so a rerun only changes the icons whose scene or
model changed. Rerun after a model changes. Each template and technology with a
portrait then gets its Identity/Icon or `icon` pointed at it (`--icons-only`
does only that). The output is committed.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


REPO = Path(__file__).resolve().parent.parent
PORTRAITS = REPO / "mod/art/textures/ui/session/portraits"
TEMPLATES = REPO / "mod/simulation/templates"
TECHNOLOGIES = REPO / "mod/simulation/data/technologies"
# Templates shown with another template's portrait (the ditch lengths and the wall set: the medium ditch).
SHARED_ICONS = {
    "structures/lbk/ditch_short": "structures/lbk/ditch_medium.png",
    "structures/lbk/ditch_long": "structures/lbk/ditch_medium.png",
    "structures/lbk/wallset_ditch": "structures/lbk/ditch_medium.png",
    "structures/tryp/ditch_short": "structures/tryp/ditch_medium.png",
    "structures/tryp/ditch_long": "structures/tryp/ditch_medium.png",
    "structures/tryp/wallset_ditch": "structures/tryp/ditch_medium.png",
    # The Yamnaya Ditch and bank is the plain ditch of the cores, drawn by Cucuteni-Trypillia's models.
    "structures/yamn/ditch_short": "structures/tryp/ditch_medium.png",
    "structures/yamn/ditch_medium": "structures/tryp/ditch_medium.png",
    "structures/yamn/ditch_long": "structures/tryp/ditch_medium.png",
    "structures/yamn/wallset_ditch": "structures/tryp/ditch_medium.png",
    "structures/yamn/ditch_end": "structures/tryp/ditch_end.png",
    "structures/yamn/causeway": "structures/tryp/causeway.png",
    "structures/card/palisade_short": "structures/card/palisade_medium.png",
    "structures/card/palisade_long": "structures/card/palisade_medium.png",
    "structures/card/wallset_palisade": "structures/card/palisade_medium.png",
}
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


def compose(render, size, saturation=1.0):
    """Lay a transparent render on the backdrop, with a soft shadow so that it reads on the dark.

    `saturation` scales the colours of the render (technology icons are livelier, like 0 A.D.'s painted ones).
    """
    render = render.convert("RGBA")
    if saturation != 1.0:
        alpha = render.getchannel("A")
        render = ImageEnhance.Color(render.convert("RGB")).enhance(saturation).convert("RGBA")
        render.putalpha(alpha)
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


def write_resource_icon(render, target):
    """A resource icon as 0 A.D.'s: the subject on a transparent ground with a thin dark outline, at 64 px,
    and a 16 px copy `<name>_small.png`."""
    render = render.convert("RGBA")
    alpha = render.getchannel("A")
    outline = Image.new("RGBA", render.size, (14, 12, 10, 0))
    outline.putalpha(alpha.filter(ImageFilter.MaxFilter(5)).point(lambda a: min(255, int(a * 0.9))))
    out = Image.alpha_composite(outline, render)
    target.parent.mkdir(parents=True, exist_ok=True)
    out.resize((64, 64), Image.Resampling.LANCZOS).save(target)
    out.resize((16, 16), Image.Resampling.LANCZOS).save(target.with_name(f"{target.stem}_small.png"))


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


def draw_rank_badge(image, level):
    """The game's rank mark in the top left corner: two silver chevrons for the advanced rank (level 2),
    three gold ones for the elite rank (level 3), as 0 A.D. draws them over its units."""
    scale = 4
    size = image.size[0]
    count = 2 if level == 2 else 3
    colour, edge = ((214, 216, 222, 255), (60, 62, 70, 255)) if level == 2 else ((246, 196, 64, 255), (92, 60, 10, 255))
    w = int(size * 0.3) * scale
    step = int(w * 0.2)
    h = int(w * 0.38) + step * (count - 1) + 4 * scale
    badge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)
    thick = int(w * 0.16)
    for k in range(count):
        top = 2 * scale + k * step
        peak, left, right = (w / 2, top), (2 * scale, top + w * 0.38), (w - 2 * scale, top + w * 0.38)
        outer = [
            left,
            peak,
            right,
            (right[0], right[1] + thick * 0.6),
            (w / 2, top + thick),
            (left[0], left[1] + thick * 0.6),
        ]
        draw.polygon(outer, fill=edge)
        inset = 1.6 * scale
        inner = [
            (left[0] + inset, left[1] - inset * 0.2),
            (peak[0], peak[1] + inset),
            (right[0] - inset, right[1] - inset * 0.2),
            (right[0] - inset, right[1] + thick * 0.6 - inset),
            (w / 2, top + thick - inset * 0.6),
            (left[0] + inset, left[1] + thick * 0.6 - inset),
        ]
        draw.polygon(inner, fill=colour)
    badge = badge.resize((w // scale, h // scale), Image.Resampling.LANCZOS)
    image.paste(badge, (4, 4), badge)


# 0 A.D. technology icons laid beside the mod's in the contact sheet (`--sheet`).
SHEET_VANILLA = (
    "anvil",
    "amphore",
    "archery_tradition",
    "wood_axe_01",
    "sickle_2",
    "grain_harvesting",
    "armor_leather",
    "arrow_01",
    "gather_basket",
    "cornucopia",
    "breeding_herd",
    "plow",
    "wheel",
    "special_treasure",
    "battle_axe",
    "wooden_walls",
)


def contact_sheet(out, zip_path, civs, size=48, cols=12):
    """Technology icons at `size` px, each row of the mod's icons under a row of 0 A.D.'s, to judge them together."""
    vanilla = []
    with zipfile.ZipFile(zip_path) as archive:
        for name in SHEET_VANILLA:
            member = f"art/textures/ui/session/portraits/technologies/{name}.png.cached.dds"
            if member in archive.namelist():
                with archive.open(member) as f:
                    vanilla.append(Image.open(f).convert("RGB"))
    rows = []
    for civ in civs:
        icons = [Image.open(f).convert("RGB") for f in sorted((PORTRAITS / "technologies" / civ).glob("*.png"))]
        for i in range(0, len(icons), cols):
            rows.append([vanilla[(len(rows) // 2 * cols + k) % len(vanilla)] for k in range(cols)] if vanilla else [])
            rows.append(icons[i : i + cols])
    step = size + 4
    sheet = Image.new("RGB", (cols * step + 4, len(rows) * step + 4), (30, 30, 30))
    for r, row in enumerate(rows):
        for c, icon in enumerate(row):
            sheet.paste(icon.resize((size, size), Image.Resampling.LANCZOS), (4 + c * step, 4 + r * step))
    sheet.save(out)
    print(f"contact sheet written to {out}")


def set_template_icon(path, icon):
    """Point a template's Identity/Icon at a portrait (adding the element, or the Identity, if missing)."""
    text = path.read_text()
    element = f"<Icon>{icon}</Icon>"
    if re.search(r"<Icon>[^<]*</Icon>", text):
        new = re.sub(r"<Icon>[^<]*</Icon>", element, text, count=1)
    elif "</Identity>" in text:
        indent = re.search(r"\n(\s*)</Identity>", text).group(1)
        new = text.replace("</Identity>", f"  {element}\n{indent}</Identity>", 1)
    elif re.search(r"<Entity[^>]*/>", text):
        new = re.sub(r"(<Entity[^>]*)/>", rf"\1>\n  <Identity>\n    {element}\n  </Identity>\n</Entity>", text, count=1)
    else:
        new = text.replace("</Entity>", f"  <Identity>\n    {element}\n  </Identity>\n</Entity>", 1)
    if new != text:
        path.write_text(new)
        return True
    return False


def set_icons():
    """Point every Linear Pottery template and technology at its portrait, where one exists."""
    changed = []
    for kind in ("units", "structures"):
        for png in sorted((PORTRAITS / kind).glob("*/*.png")):
            civ = png.parent.name
            for stem in (png.stem + "_b", png.stem):
                template = TEMPLATES / kind / civ / f"{stem}.xml"
                if template.exists():
                    if set_template_icon(template, f"{kind}/{civ}/{png.name}"):
                        changed.append(template)
                    break
    for template, icon in SHARED_ICONS.items():
        path = TEMPLATES / f"{template}.xml"
        if path.exists() and (PORTRAITS / icon).exists() and set_template_icon(path, icon):
            changed.append(path)
    for png in sorted((PORTRAITS / "technologies").glob("*/*.png")):
        name, civ = png.stem, png.parent.name
        candidates = [
            TECHNOLOGIES / f"{civ}_{name}.json",
            TECHNOLOGIES / f"{name}_{civ}.json",
            TECHNOLOGIES / "civbonuses" / f"{civ}_{name}.json",
        ]
        for tech in candidates:
            if tech.exists():
                text = tech.read_text()
                icon = f"{civ}/{png.name}"
                if json.loads(text).get("icon") != icon:
                    text = re.sub(r'"icon":\s*"[^"]*"', f'"icon": "{icon}"', text, count=1)
                    tech.write_text(text)
                    changed.append(tech)
                break
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*", help="scenes or portrait paths to render (default: all)")
    parser.add_argument("--blender", default="/usr/sbin/blender")
    parser.add_argument("--zip", default="/usr/share/0ad/data/mods/public/public.zip")
    parser.add_argument("--keep", type=Path, help="keep the transparent renders in this directory")
    parser.add_argument("--icons-only", action="store_true", help="only point templates and technologies at portraits")
    parser.add_argument(
        "--sheet", type=Path, help="only write a contact sheet of the technology icons at 48 px beside 0 A.D.'s"
    )
    parser.add_argument("--sheet-size", type=int, default=48)
    args = parser.parse_args()
    if args.sheet:
        civs = sorted(d.name for d in (PORTRAITS / "technologies").iterdir() if d.is_dir())
        contact_sheet(args.sheet, args.zip, civs, args.sheet_size)
        return
    if args.icons_only:
        for path in set_icons():
            print(f"icon set in {path.relative_to(REPO)}")
        return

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
            if path.startswith("icons/"):
                write_resource_icon(Image.open(renders / path), REPO / "mod/art/textures/ui/session" / path)
                continue
            icon = compose(Image.open(renders / path), int(size), 1.2 if path.startswith("technologies/") else 1.0)
            if badge and badge[0].startswith("rank"):
                draw_rank_badge(icon, int(badge[0][4:]))
            elif badge:
                draw_badge(icon, badge[0])
            (PORTRAITS / path).parent.mkdir(parents=True, exist_ok=True)
            icon.save(PORTRAITS / path)
        print(f"{len(done)} icons written under {PORTRAITS.relative_to(REPO)}")
    for path in set_icons():
        print(f"icon set in {path.relative_to(REPO)}")


if __name__ == "__main__":
    main()
