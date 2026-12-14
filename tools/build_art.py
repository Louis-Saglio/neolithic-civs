#!/usr/bin/env python3
"""Rebuild the models of tools/blender into mod/art with Blender (headless).

    tools/build_art.py                          # every model
    tools/build_art.py lbk_longhouses lbk_pits  # some of them
    tools/build_art.py --blend-dir DIR lbk_pits # also keep the .blend scenes

A model script is a tools/blender/<name>.py that ends with `main(STRUCTURE)`
(a building and its foundation, ruin, decals and actors, see
tools/blender/neolithic_art/structures.py), `main(MODEL)` (one mesh with
its own atlas, neolithic_art/model.py) or `main(GEOLOGY)` (the flint mines,
tools/blender/flint_mines.py). The driver runs

    blender -b --factory-startup --python tools/blender/<name>.py -- --out mod/art

once per script. The atlas shared by the buildings is painted by the first
structure script only (the others get `--skip-atlas`). Blender is started with
a minimal PATH: if a Python virtualenv is first on PATH, Blender picks up that
interpreter's standard library instead of its own and fails with "No module
named 'math'".
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
BLENDER_DIR = REPO / "tools" / "blender"


def is_model(path: Path) -> bool:
    text = path.read_text()
    return any(f"main({kind})" in text for kind in ("MODEL", "STRUCTURE", "GEOLOGY"))


def models() -> list[str]:
    """Names of the model scripts: every tools/blender/*.py that calls main(STRUCTURE), main(MODEL) or main(GEOLOGY)."""
    return sorted(p.stem for p in BLENDER_DIR.glob("*.py") if is_model(p))


def build(name: str, out: Path, blend_dir: Path | None, extra: list[str]) -> None:
    cmd = ["blender", "-b", "--factory-startup", "--python", str(BLENDER_DIR / f"{name}.py"), "--", "--out", str(out)]
    cmd += extra
    if blend_dir:
        blend_dir.mkdir(parents=True, exist_ok=True)
        cmd += ["--blend", str(blend_dir / f"{name}.blend")]
    env = {**os.environ, "PATH": "/usr/local/bin:/usr/bin:/bin"}
    print(f"== {name}")
    result = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)
    for line in result.stdout.splitlines():
        if line.startswith("[art]") or "Error" in line or "Traceback" in line:
            print(line)
    if result.returncode != 0 or "Traceback" in result.stdout + result.stderr:
        print(result.stdout[-3000:], result.stderr[-3000:], sep="\n", file=sys.stderr)
        raise SystemExit(f"building {name} failed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="models to build (default: all)")
    ap.add_argument("--out", type=Path, default=REPO / "mod" / "art", help="the mod's art/ directory")
    ap.add_argument("--blend-dir", type=Path, help="also save the Blender scenes here")
    args = ap.parse_args()
    atlas_painted = False
    for name in args.names or models():
        structure = "main(STRUCTURE)" in (BLENDER_DIR / f"{name}.py").read_text()
        build(name, args.out, args.blend_dir, ["--skip-atlas"] if structure and atlas_painted else [])
        atlas_painted = atlas_painted or structure


if __name__ == "__main__":
    main()
