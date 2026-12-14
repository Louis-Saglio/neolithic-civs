"""Render icon scenes to transparent PNGs (run by tools/make_portraits.py).

    blender -b --factory-startup -P tools/blender/render_icons.py -- OUT_DIR ZIP [NAME ...]

NAME is a technology scene of tech_icons.py (`flint_sickles`) or a portrait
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


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    out, zip_path, names = Path(args[0]), args[1], set(args[2:])
    assets = actor_lib.Assets(portrait_scenes.REPO / "mod", zip_path, out / ".assets")
    tech_icons.ASSETS = assets
    jobs = []
    for name, (build, view) in tech_icons.SCENES.items():
        jobs.append((f"technologies/lbk/{name}.png", name, build, view, 128))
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
        icon_lib.render(target, size=size * 2, samples=view.get("samples", 96))
        print(f"[ICON] {path} {size} {view.get('badge', '')}".rstrip(), flush=True)


main()
