#!/usr/bin/env python3
"""Render rows of units as the game's camera sees them, with Blender, without the game.

    tools/render_lineup.py OUT.png --row units/lbk/infantry_bow_b*12 --row units/lbk/infantry_adze_b*12
    tools/render_lineup.py OUT.png --variety lbk                  # every class of a civilisation, 12 each
    tools/render_lineup.py OUT.png --classes lbk --zoom 90        # two of each class, then the ranks
    tools/render_lineup.py OUT.png --row "units/lbk/infantry_adze_b,units/lbk/infantry_adze_a,units/lbk/infantry_adze_e"

A row is a comma-separated list of templates (or actors, ending in .xml), each optionally followed by
`*N`. Every person picks the variants of its actor at random as the engine does for a new entity
(tools/blender/lineup.py), so a row of one unit shows its variety. The camera is the game's (pitch 35°,
`--zoom` metres from the middle of the rows: 50 is the closest zoom of the game, 120 its default). The
classes and ranks are those of the art preview's line-ups (tools/art-preview/scenes.py). For a quick
look while the screen is busy; the game itself stays the reference (`tools/art-preview/preview.py
--scene variety_lbk`).
"""

import argparse
import json
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import check_assets


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools/art-preview"))
import scenes  # noqa: E402


GROUNDS = {"temperate": (0.34, 0.39, 0.2), "steppe": (0.62, 0.56, 0.38)}


def actor_of(files, name: str, rng: random.Random) -> str:
    if name.endswith(".xml"):
        return name
    entity = check_assets.template(files, name)
    actor = entity.findtext("VisualActor/Actor") or ""
    if "{phenotype}" in actor:
        phenotypes = (entity.findtext("Identity/Phenotype") or "male").split()
        actor = actor.replace("{phenotype}", rng.choice(phenotypes))
    return actor


def parse_row(text: str) -> list[str]:
    out = []
    for part in text.split(","):
        name, _, count = part.strip().partition("*")
        out += [name] * int(count or 1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--row", action="append", default=[], help="templates or actors, comma-separated, NAME*N")
    ap.add_argument("--variety", metavar="CIV", help="a row of --count of every class of the civilisation")
    ap.add_argument("--classes", metavar="CIV", help="two of each class, then the ranks, beside 0 A.D.'s")
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--zoom", type=float, default=60.0)
    ap.add_argument("--pitch", type=float, default=35.0)
    ap.add_argument("--ground", choices=sorted(GROUNDS), default="temperate")
    ap.add_argument("--spacing", type=float, default=2.4)
    ap.add_argument("--gap", type=float, default=7.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--turn", type=float, default=0.8, help="people turn at random up to this many radians")
    ap.add_argument("--back", type=float, default=0.2, help="the share of people turning their back")
    ap.add_argument("--face", type=float, default=0.0, help="everyone turned this many radians from the camera")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--size", default="1600x900")
    ap.add_argument("--blender", default="/usr/sbin/blender")
    ap.add_argument(
        "--mod-dir", action="append", default=[], type=Path, help="a directory of art read before the mod's (trials)"
    )
    ap.add_argument("--zip", default=check_assets.ZIP)
    args = ap.parse_args()

    rows = [parse_row(r) for r in args.row]
    if args.variety:
        rows += [[f"units/{args.variety}/{t}"] * args.count for t in scenes.CLASSES[args.variety]]
    if args.classes:
        civ = args.classes
        rows.append([*scenes.VANILLA[:2], *(f"units/{civ}/{t}" for t in scenes.CLASSES[civ] for _ in range(2))])
        rows.append([scenes.VANILLA[2], *(f"units/{civ}/{t}_{r}" for t in scenes.RANKED[civ] for r in "bae")])
    if not rows:
        ap.error("give --row, --variety or --classes")
    files = check_assets.Files()
    rng = random.Random(args.seed)
    spec = {
        "out": str(args.out.resolve()),
        "zip": args.zip,
        "mods": [str(m.resolve()) for m in args.mod_dir],
        "rows": [{"actors": [actor_of(files, n, rng) for n in row]} for row in rows],
        "spacing": args.spacing,
        "gap": args.gap,
        "pitch": args.pitch,
        "zoom": args.zoom,
        "ground": GROUNDS[args.ground],
        "size": [int(v) for v in args.size.split("x")],
        "seed": args.seed,
        "samples": args.samples,
        "turn": args.turn,
        "back": args.back,
        "face": args.face,
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
        json.dump(spec, handle)
    cmd = [
        args.blender,
        "-b",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "-P",
        str(REPO / "tools/blender/lineup.py"),
    ]
    result = subprocess.run(
        [*cmd, "--", handle.name],
        check=False,
        env=dict(os.environ, PATH="/usr/bin:/bin"),
        capture_output=True,
        text=True,
    )
    Path(handle.name).unlink()
    if result.returncode or "[LINEUP]" not in result.stdout:
        sys.stdout.write(result.stdout[-3000:])
        sys.stderr.write(result.stderr[-3000:])
        sys.exit("blender failed")
    print(args.out)


if __name__ == "__main__":
    main()
