"""Render icon scenes to transparent PNGs (run by tools/make_portraits.py).

    blender -b --factory-startup -P tools/blender/render_icons.py -- OUT_DIR ZIP [NAME ...]

NAME is a technology scene of tech_icons.py (`flint_sickles`, `yamn/plank_wheels`) or a portrait
path of portrait_scenes.py (`units/lbk/infantry_adze.png`); without names,
everything. Each render goes to OUT_DIR/<portrait path>, and one line
`[ICON] <portrait path> <size> [badge]` is printed per render.
"""

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))

import actor_lib
import icon_lib
import portrait_scenes
import tech_icons


# Technology icons fill the frame and are lit harder than the portraits, as 0 A.D.'s painted icons are:
# a stronger key, less fill, a warm back light that outlines pale objects on the dark backdrop.
TECH_FRAME = {"margin": 0.03}
TECH_LIGHTS = {"key": 1.25, "fill": 0.45, "rim": 1.2, "kicker": 0.8}
TECH_LOOK = "Medium High Contrast"


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    out, zip_path, names = Path(args[0]), args[1], set(args[2:])
    assets = actor_lib.Assets(portrait_scenes.REPO / "mod", zip_path, out / ".assets")
    tech_icons.ASSETS = assets
    jobs = []
    for name, (build, view) in tech_icons.SCENES.items():
        view = {
            **view,
            "frame": {**TECH_FRAME, **view.get("frame", {})},
            "lights": {**TECH_LIGHTS, **view.get("lights", {})},
            "look": view.get("look", TECH_LOOK),
        }
        if name.startswith(("structures/", "gaia/")):
            jobs.append((f"{name}.png", name, build, view, 256))
            continue
        if name.startswith("icons/"):
            jobs.append((f"{name}.png", name, build, view, 64))
            continue
        path = f"technologies/{name}.png" if "/" in name else f"technologies/lbk/{name}.png"
        jobs.append((path, name, build, view, 128))
    for path, actor, view, kind, pose in portrait_scenes.portraits(assets):

        def build(_palette, a=actor, k=kind, ps=pose):
            portrait_scenes.build(assets, a, k, ps)

        jobs.append((path, path, build, {"frame": view, "lights": portrait_scenes.LIGHTS.get(kind, {})}, 256))
    for path, name, build, view, size in jobs:
        if names and name not in names and path not in names:
            continue
        icon_lib.reset()
        actor_lib._IMAGES.clear()
        build(icon_lib.palette())
        camera = icon_lib.frame(**view.get("frame", {}))
        icon_lib.lights(camera, **view.get("lights", {}))
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        icon_lib.render(target, size=size * 2, samples=view.get("samples", 96), look=view.get("look", "None"))
        print(f"[ICON] {path} {size} {view.get('badge', '')}".rstrip(), flush=True)


main()
