"""Ambient occlusion baked for each Linear Pottery building, as 0 A.D.'s own buildings have.

The shared atlas cannot hold the shading of one building (every building maps the
same thatch and daub), so each building gets a second UV set (`ao`, unwrapped with
Blender's Smart UV Project) and its own grey texture `<stem>_ao.png`, baked with
Cycles over a ground plane: dark under the eaves, at the foot of walls and banks,
between stacked logs and pots. The actor gives it to the engine as `aoTex` with the
material `player_trans_ao_norm_spec.xml`, whose shader multiplies the ambient light
by it (shaders/glsl/common/shading.h).

A bake takes tens of seconds, so it is cached: `ao_cache.json` (next to this file)
keeps a hash of each mesh, its unwrap and the bake settings, plus a hash of the
texture written; a mesh whose hash and texture are unchanged keeps its texture.
The unwrap is redone every time (it is deterministic and the COLLADA file needs
it). Every other object of the scene is hidden during a bake: a structure script
builds all its meshes in one scene, at the same origin.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np


CACHE = Path(__file__).with_name("ao_cache.json")
SETTINGS = {
    "version": 5,
    "samples": 64,
    "distance": 4.0,
    "margin": 8,
    "ground": True,
    "contrast": 1.0,
    # Lowest value written: the engine multiplies the ambient light by the map, and a dark texture (daub under
    # the eaves, the palisade's inner face) times a deep occlusion turns black.
    "floor": 0.35,
    "blur": 1.0,  # px: occlusion is smooth, the bake's noise is not (and compresses badly)
    "levels": 32,  # grey levels kept: the PNG stays a third of the size, no banding shows in game
}


def _mesh_hash(obj) -> str:
    mesh = obj.data
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    loops = np.empty(len(mesh.loops), dtype=np.int64)
    mesh.loops.foreach_get("vertex_index", loops)
    # The unwrap too: a texture baked for another layout of the same mesh puts other faces' shading on the roof.
    uv = np.empty(len(mesh.loops) * 2)
    mesh.uv_layers["ao"].data.foreach_get("uv", uv)
    h = hashlib.sha256()
    h.update(np.round(co, 4).tobytes())
    h.update(loops.tobytes())
    h.update(np.round(uv, 4).tobytes())
    h.update(json.dumps(SETTINGS, sort_keys=True).encode())
    return h.hexdigest()[:24]


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def unwrap(obj) -> None:
    """Add the `ao` UV layer, unwrapped with Smart UV Project; the atlas layer stays first."""
    import bpy

    mesh = obj.data
    layer = mesh.uv_layers.new(name="ao")
    mesh.uv_layers.active = layer
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.004, area_weight=0.0, correct_aspect=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(obj, path: Path, size: int) -> bool:
    """Unwrap `obj` and bake its occlusion into `path` (a grey PNG of `size` px) unless the cache says the
    texture there is already this mesh's. Returns whether a bake ran."""
    import bpy

    unwrap(obj)
    digest = _mesh_hash(obj)
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if path.exists() and cache.get(path.stem) == f"{digest}:{_file_hash(path)}":
        return False

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SETTINGS["samples"]
    scene.cycles.seed = 0
    scene.render.bake.margin = SETTINGS["margin"]
    if scene.world is None:
        scene.world = bpy.data.worlds.new("ao_world")
    scene.world.light_settings.distance = SETTINGS["distance"]

    # The ground the building stands on occludes the foot of everything.
    lo = np.array([min(v.co[i] for v in obj.data.vertices) for i in range(3)])
    hi = np.array([max(v.co[i] for v in obj.data.vertices) for i in range(3)])
    extent = float(max(hi[0] - lo[0], hi[1] - lo[1])) + 40.0
    ground_mesh = bpy.data.meshes.new("ao_ground")
    ground_mesh.from_pydata(
        [(-extent, -extent, -0.03), (extent, -extent, -0.03), (extent, extent, -0.03), (-extent, extent, -0.03)],
        [],
        [[0, 1, 2, 3]],
    )
    ground = bpy.data.objects.new("ao_ground", ground_mesh)
    scene.collection.objects.link(ground)

    # Bake on a copy whose faces are cut apart and pushed 2 cm out along their normals: two-sided surfaces
    # (wattle, hides, cards) are pairs of coincident faces, and a ray leaving one would hit its twin at once
    # (black blotches). The copy keeps every loop's UVs, so the texture fits the original.
    import bmesh

    target = obj.copy()
    target.data = obj.data.copy()
    scene.collection.objects.link(target)
    bm = bmesh.new()
    bm.from_mesh(target.data)
    bmesh.ops.split_edges(bm, edges=list(bm.edges))
    for face in bm.faces:
        offset = face.normal * 0.02
        for vert in face.verts:
            vert.co += offset
    bm.to_mesh(target.data)
    bm.free()
    # Only the building and the ground may occlude: a structure script builds all its meshes in one scene, at
    # the same origin, and the roof of the Longhouse's stage 1 standing inside the stage 2 bake stained its
    # roof with black shards wherever the two thatch surfaces cross.
    hidden = [o for o in scene.objects if o not in (target, ground) and not o.hide_render]
    for o in hidden:
        o.hide_render = True

    image = bpy.data.images.new(f"{path.stem}_bake", size, size, alpha=False, float_buffer=True)
    material = bpy.data.materials.new(f"{path.stem}_bake")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    node = nodes.new("ShaderNodeTexImage")
    node.image = image
    nodes.active = node
    target.data.materials.clear()
    target.data.materials.append(material)

    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.bake(type="AO", margin=SETTINGS["margin"], use_clear=True)

    pixels = np.empty(size * size * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    ao = pixels.reshape(size, size, 4)[::-1, :, 0]  # Blender rows run upwards
    ao = np.clip(ao, 0.0, 1.0) ** SETTINGS["contrast"]
    ao = SETTINGS["floor"] + (1.0 - SETTINGS["floor"]) * ao
    from PIL import Image, ImageFilter

    path.parent.mkdir(parents=True, exist_ok=True)
    grey = Image.fromarray((ao * 255 + 0.5).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(SETTINGS["blur"]))
    step = 256 // SETTINGS["levels"]
    grey = grey.point(lambda v: v // step * step + step // 2)
    grey.convert("RGB").save(path, optimize=True)

    for o in hidden:
        o.hide_render = False
    bpy.data.objects.remove(target)
    bpy.data.objects.remove(ground)
    # The texture's own hash is kept too: a map written by another run (an older mesh, a parallel build) no
    # longer matches and is baked again.
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    cache[path.stem] = f"{digest}:{_file_hash(path)}"
    CACHE.write_text(json.dumps(dict(sorted(cache.items())), indent=1) + "\n")
    return True
