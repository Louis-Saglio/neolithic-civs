#!/usr/bin/env python3
"""Draw the structures of each player at the end of a run, from above.

    tools/plot_layout.py OUT/layout.jsonl village.png [--size 260]

tools/run.py writes OUT/layout.jsonl at the end of a game (one line per player:
every structure with its template, position, angle and footprint). Each
player's village is drawn round its first civic centre, north up, one pixel
per metre times the scale: houses red, fields yellow, centres black, ditches
and walls brown, other structures grey.
"""

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


def colour(name: str) -> tuple[int, int, int]:
    if "field" in name:
        return (225, 200, 80)
    if any(k in name for k in ("house", "longhouse", "mat_tent", "pit_house", "burnt_mound")):
        return (200, 60, 50)
    if any(k in name for k in ("civil_centre", "settlement_hall")):
        return (20, 20, 20)
    if any(k in name for k in ("ditch", "causeway", "palisade", "corner_post", "screened_gate")):
        return (120, 80, 40)
    return (130, 130, 130)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("layout", type=Path)
    parser.add_argument("png", type=Path)
    parser.add_argument("--size", type=float, default=260, help="metres shown round each centre")
    parser.add_argument("--scale", type=float, default=2.0, help="pixels per metre")
    args = parser.parse_args()
    players = [json.loads(line) for line in args.layout.read_text().splitlines() if line.strip()]
    side = int(args.size * args.scale)
    image = Image.new("RGB", (side * len(players), side), (235, 235, 225))
    draw = ImageDraw.Draw(image)
    for i, player in enumerate(players):
        structures = player["structures"]
        centres = [s for s in structures if "civil_centre" in s[0] or "settlement_hall" in s[0]]
        cx, cz = (centres[0][1], centres[0][2]) if centres else (0, 0)
        for name, x, z, angle, width, depth in structures:
            # Local x along (cos a, -sin a), local z along (sin a, cos a); the image has z up.
            corners = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                wx = x + a * width / 2 * math.cos(angle) + b * depth / 2 * math.sin(angle)
                wz = z - a * width / 2 * math.sin(angle) + b * depth / 2 * math.cos(angle)
                corners.append((i * side + side / 2 + (wx - cx) * args.scale, side / 2 - (wz - cz) * args.scale))
            draw.polygon(corners, fill=colour(name), outline=(60, 60, 60))
        draw.text((i * side + 8, 8), f"player {player['player']}", fill=(0, 0, 0))
        draw.line([(i * side, 0), (i * side, side)], fill=(0, 0, 0))
    image.save(args.png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
