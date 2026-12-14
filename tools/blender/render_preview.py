"""Render a model of a building script in Blender (Cycles, CPU), without the game: a quick look while modelling.

    blender -b --factory-startup --python tools/blender/render_preview.py -- \
        --script tools/blender/lbk_longhouses.py --mesh longhouse_stage3 --out shot.png [--view corner]

The mesh is built as the script builds it (before the half turn the export adds), textured with the
structure's atlas already written in mod/art, lit by a sun, and shown next to grey figures 3.8 m tall (the height of a
unit) for scale. The game's own look is checked with tools/art-preview/preview.py.
"""

import argparse
import importlib.util
import math
import os
import sys
from pathlib import Path


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from neolithic_art.structures import TEXTURE_DIR


REPO = Path(__file__).resolve().parent.parent.parent

VIEWS = {  # yaw from the front (+Y), pitch, distance factor
    "corner": (35.0, 30.0, 1.0),
    "front": (0.0, 18.0, 0.9),
    "back": (180.0, 22.0, 0.9),
    "side": (90.0, 20.0, 1.0),
    "top": (0.0, 85.0, 1.2),
    "rts": (45.0, 50.0, 1.25),
}


def parse() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--mesh", required=True, help="a mesh of the script, or several separated by commas")
    ap.add_argument("--out", required=True)
    ap.add_argument("--view", default="corner")
    ap.add_argument("--size", default="960x600")
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--figures", default="", help="x,y;x,y figure spots in the model frame (default: by the front)")
    return ap.parse_args(argv)


def material(name: str, image_path: Path | None, colour=(0.5, 0.5, 0.5, 1.0)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.9
    if image_path:
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image_path))
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = colour
    return mat


def main() -> None:
    args = parse()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = importlib.util.spec_from_file_location("model_script", args.script)
    module = importlib.util.module_from_spec(spec)
    sys.argv = [sys.argv[0]]  # the script must not parse our arguments
    spec.loader.exec_module(module)
    structure = module.STRUCTURE
    atlas = structure.atlas.new_atlas()
    names = args.mesh.split(",")
    builder = structure.meshes[names[0]](atlas)
    for name in names[1:]:  # drawn together, as a building and the props at its points
        builder.extend(structure.meshes[name](atlas))
    obj = builder.to_blender(names[0])
    obj.data.materials.append(material("atlas", REPO / "mod/art" / TEXTURE_DIR / f"{structure.atlas.NAME}.png"))
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    size = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    # Ground and figures for scale.
    bpy.ops.mesh.primitive_plane_add(size=size * 6, location=(cx, cy, -0.01))
    bpy.context.object.data.materials.append(material("grass", None, (0.23, 0.3, 0.12, 1)))
    grey = material("figure", None, (0.75, 0.2, 0.15, 1))
    spots = [tuple(map(float, s.split(","))) for s in args.figures.split(";") if s] or [
        (max(xs) * 0.4, max(ys) + 2.5),
        (max(xs) + 2.0, cy),
    ]
    for fx, fy in spots:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=3.0, location=(fx, fy, 1.5))
        bpy.context.object.data.materials.append(grey)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(fx, fy, 3.4))
        bpy.context.object.data.materials.append(grey)

    yaw, pitch, dist = VIEWS[args.view]
    distance = size * 1.9 * dist
    target = (cx, cy, max(zs) * 0.3)
    a, p = math.radians(yaw), math.radians(pitch)
    cam_loc = (
        target[0] + distance * math.cos(p) * math.sin(a),
        target[1] + distance * math.cos(p) * math.cos(a),
        target[2] + distance * math.sin(p),
    )
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.object
    direction = [target[i] - cam_loc[i] for i in range(3)]
    from mathutils import Vector

    cam.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 40
    bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0.0, math.radians(-35)))
    bpy.context.object.data.energy = 3.5
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.65, 0.8, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
    bpy.context.scene.world = world
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    w, h = (int(v) for v in args.size.split("x"))
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = args.out
    bpy.ops.render.render(write_still=True)
    print(f"[art] rendered {args.out}")


main()
