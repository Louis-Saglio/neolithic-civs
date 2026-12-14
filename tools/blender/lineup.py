"""Render rows of people as the game's camera sees them (run by tools/render_lineup.py).

    blender -b --factory-startup -P tools/blender/lineup.py -- SPEC.json

SPEC is {"out", "zip", "mods" (directories read before the mod), "rows": [{"actors": [...],
"player": [r, g, b]}], "spacing", "gap", "pitch", "zoom", "fov", "ground", "size", "seed",
"samples", "turn", "back", "face"}. Each person picks the variants of its
actor at random, weighted by frequency, as the engine does for every new entity
(tools/blender/actor_lib.py, `rng`), so a row of one unit shows that unit's variety without
the game. People face the camera within a quarter turn either way; one in five turns its back.
"""

import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix


sys.path.insert(0, str(Path(__file__).resolve().parent))

import actor_lib


REPO = Path(__file__).resolve().parent.parent.parent


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def setup(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = spec.get("samples", 24)
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = spec.get("size", (1600, 900))
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.75, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scene.world = world
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.2
    sun.angle = math.radians(2)
    sun_obj = bpy.data.objects.new("sun", sun)
    sun_obj.rotation_euler = (math.radians(40), math.radians(-25), math.radians(-35))
    scene.collection.objects.link(sun_obj)
    ground = bpy.data.materials.new("ground")
    ground.use_nodes = True
    rgb = [_srgb_to_linear(c) for c in spec.get("ground", (0.33, 0.38, 0.2))]
    ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    ground.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    bpy.ops.mesh.primitive_plane_add(size=600)
    bpy.context.object.data.materials.append(ground)


def camera(spec, centre):
    """The game's camera: pitch below the horizon, `zoom` metres from the ground point `centre`
    (Blender x, y), looking along +Y (the game's +Z)."""
    pitch = math.radians(spec.get("pitch", 35.0))
    zoom = spec.get("zoom", 60.0)
    cam = bpy.data.cameras.new("camera")
    cam.sensor_fit = "VERTICAL"
    cam.angle_y = math.radians(spec.get("fov", 45.0))
    obj = bpy.data.objects.new("camera", cam)
    obj.location = (centre[0], centre[1] - zoom * math.cos(pitch), zoom * math.sin(pitch))
    obj.rotation_euler = (math.pi / 2 - pitch, 0, 0)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.scene.camera = obj


def main():
    spec = json.loads(Path(sys.argv[sys.argv.index("--") + 1 :][0]).read_text())
    setup(spec)
    assets = actor_lib.Assets(
        [*spec.get("mods", []), REPO / "mod"], spec["zip"], Path(spec["out"]).parent / ".lineup-assets"
    )
    rng = random.Random(spec.get("seed", 1))
    spacing, gap = spec.get("spacing", 2.4), spec.get("gap", 7.0)
    rows = spec["rows"]
    for r, row in enumerate(rows):
        z = (r - (len(rows) - 1) / 2) * gap  # the game's z: away from the camera
        player = tuple(row.get("player", (60, 90, 200)))
        for i, actor in enumerate(row["actors"]):
            x = (i - (len(row["actors"]) - 1) / 2) * spacing
            turn = (
                spec.get("face", 0.0)
                + rng.uniform(-1, 1) * spec.get("turn", 0.8)
                + (math.pi if rng.random() < spec.get("back", 0.2) else 0.0)
            )
            transform = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(turn, 4, "Y")
            actor_lib.load_actor(assets, actor, transform, animation="idle", frame=rng.random(), player=player, rng=rng)
    camera(spec, spec.get("look", (0.0, 0.0)))
    bpy.context.scene.render.filepath = spec["out"]
    bpy.ops.render.render(write_still=True)
    print(f"[LINEUP] {spec['out']}", flush=True)


main()
