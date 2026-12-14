"""Building blocks for the icon scenes: materials, shapes, framing, lights, render.

Runs inside Blender (bpy). Every shape is built in metres-like units around the
origin, Z up; scenes place them and `render()` frames the camera on whatever
is in the scene, so a scene never sets a camera by hand. All randomness comes
from seeded generators: a scene renders the same image every time.
"""

import itertools
import math
import random

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector, noise


# ---------------------------------------------------------------- scene setup


def reset():
    """An empty scene with the shared render settings."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATERIALS.clear()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True
    scene.cycles.seed = 1
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.6
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.06, 0.075, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    scene.world = world
    return scene


# ------------------------------------------------------------------ materials


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b, strict=False))


_MATERIALS = {}


def _rgb(c):
    """sRGB 0-255 tuple to linear RGBA."""

    def lin(v):
        v = v / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    return (lin(c[0]), lin(c[1]), lin(c[2]), 1.0)


def material(
    name,
    c1,
    c2=None,
    *,
    kind="noise",
    scale=6.0,
    rough=0.7,
    bump=0.25,
    detail=6.0,
    specular=0.5,
    coat=0.0,
    metallic=0.0,
    emission=None,
    emission_strength=0.0,
    axis="Z",
    contrast=2.2,
    transmission=0.0,
    sss=0.0,
    depth=0.8,
):
    """A Principled material whose colour mixes c1 and c2 by a pattern.

    kind: "noise" (stone, clay, hide), "wood" (grain along `axis`), "strata"
    (horizontal earth layers: c1 top, c2 bottom), "voronoi" (flaked or cellular
    surfaces), "streaks" (short c2 dashes on a c1 ground, thin across `axis`: birch-bark lenticels),
    "flat" (c1 only).
    """
    key = (name, tuple(c1), tuple(c2 or ()), kind, scale, rough, bump)
    if key in _MATERIALS:
        return _MATERIALS[key]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = specular
    bsdf.inputs["Coat Weight"].default_value = coat
    if transmission:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if sss:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Radius"].default_value = (0.05, 0.03, 0.02)
    if emission:
        bsdf.inputs["Emission Color"].default_value = _rgb(emission)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    coords = nodes.new("ShaderNodeTexCoord")
    c2 = c2 or c1
    if kind == "flat":
        bsdf.inputs["Base Color"].default_value = _rgb(c1)
        pattern = None
    else:
        mapping = nodes.new("ShaderNodeMapping")
        links.new(coords.outputs["Object"], mapping.inputs["Vector"])
        if kind == "wood":
            stretch = {"X": (0.15, 1, 1), "Y": (1, 0.15, 1), "Z": (1, 1, 0.15)}[axis]
            mapping.inputs["Scale"].default_value = [s * scale for s in stretch]
            tex = nodes.new("ShaderNodeTexNoise")
            tex.inputs["Detail"].default_value = detail
            tex.inputs["Distortion"].default_value = 1.5
            links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
            wave = nodes.new("ShaderNodeTexWave")
            wave.wave_type = "RINGS"
            wave.inputs["Scale"].default_value = 3.0
            wave.inputs["Distortion"].default_value = 6.0
            wave.inputs["Detail"].default_value = 3.0
            links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "FLOAT"
            mix.inputs["Factor"].default_value = 0.5
            links.new(tex.outputs["Fac"], mix.inputs["A"])
            links.new(wave.outputs["Fac"], mix.inputs["B"])
            pattern = mix.outputs["Result"]
        elif kind == "strata":
            # depth below world z = 0, in units of `depth`, wavy: 0 at the surface, 1 at `depth`
            geometry = nodes.new("ShaderNodeNewGeometry")
            sep = nodes.new("ShaderNodeSeparateXYZ")
            links.new(geometry.outputs["Position"], sep.inputs["Vector"])
            tex = nodes.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = scale
            tex.inputs["Detail"].default_value = detail
            links.new(geometry.outputs["Position"], tex.inputs["Vector"])
            add = nodes.new("ShaderNodeMath")
            add.operation = "MULTIPLY_ADD"
            links.new(tex.outputs["Fac"], add.inputs[0])
            add.inputs[1].default_value = -0.05
            links.new(sep.outputs["Z"], add.inputs[2])
            depth_div = nodes.new("ShaderNodeMath")
            depth_div.operation = "MULTIPLY"
            links.new(add.outputs["Value"], depth_div.inputs[0])
            depth_div.inputs[1].default_value = -1.0 / depth
            pattern = depth_div.outputs["Value"]
        elif kind == "streaks":
            # short dark dashes lying across `axis` on a pale ground (birch bark lenticels): c1 ground, c2 dash
            stretch = {"X": (2.0, 0.12, 0.12), "Y": (0.12, 2.0, 0.12), "Z": (0.12, 0.12, 2.0)}[axis]
            mapping.inputs["Scale"].default_value = [s * scale for s in stretch]
            tex = nodes.new("ShaderNodeTexNoise")
            tex.inputs["Detail"].default_value = 2.0
            links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
            pattern = tex.outputs["Fac"]
        else:
            if kind == "voronoi":
                tex = nodes.new("ShaderNodeTexVoronoi")
                tex.inputs["Scale"].default_value = scale
                out = tex.outputs["Distance"]
            else:
                tex = nodes.new("ShaderNodeTexNoise")
                tex.inputs["Scale"].default_value = scale
                tex.inputs["Detail"].default_value = detail
                tex.inputs["Roughness"].default_value = 0.6
                out = tex.outputs["Fac"]
            links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
            pattern = out
        ramp = nodes.new("ShaderNodeValToRGB")
        elements = ramp.color_ramp.elements
        if kind == "strata":
            # humus, then the light subsoil (c1) darkening and banded down to c2
            stops = [
                (0.0, (62, 46, 34)),
                (0.1, (96, 72, 50)),
                (0.16, c1),
                (0.55, _mix(c1, c2, 0.45)),
                (0.6, _mix(c1, c2, 0.7)),
                (0.63, _mix(c1, c2, 0.4)),
                (1.0, c2),
            ]
            elements[0].position, elements[0].color = stops[0][0], _rgb(stops[0][1])
            elements[1].position, elements[1].color = stops[-1][0], _rgb(stops[-1][1])
            for pos, colour in stops[1:-1]:
                element = elements.new(pos)
                element.color = _rgb(colour)
        elif kind == "streaks":
            elements[0].position, elements[1].position = 0.6, 0.64
            elements[0].color, elements[1].color = _rgb(c1), _rgb(c2)
        else:
            half = 0.5 / max(contrast, 0.01)
            elements[0].position, elements[1].position = max(0.0, 0.5 - half / 2), min(1.0, 0.5 + half / 2)
            elements[0].color, elements[1].color = _rgb(c1), _rgb(c2)
        links.new(pattern, ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if bump:
            bmp = nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            bmp.inputs["Distance"].default_value = 0.02
            links.new(pattern, bmp.inputs["Height"])
            links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    _MATERIALS[key] = mat
    return mat


# A shared palette, so that a material looks the same in every icon.
def palette():
    return {
        "oak": material("oak", (120, 84, 52), (78, 52, 32), kind="wood", scale=3, rough=0.75, bump=0.3),
        "oak_dark": material("oak_dark", (86, 60, 38), (52, 36, 24), kind="wood", scale=3, rough=0.8, bump=0.35),
        "oak_fresh": material("oak_fresh", (196, 160, 112), (150, 112, 70), kind="wood", scale=3, rough=0.7, bump=0.2),
        "bark": material("bark", (78, 62, 48), (40, 32, 26), kind="voronoi", scale=18, rough=0.95, bump=0.8),
        "birch_bark": material(
            "birch_bark", (216, 200, 172), (150, 120, 92), scale=14, rough=0.8, bump=0.3, contrast=2
        ),
        "flint": material(
            "flint",
            (66, 66, 72),
            (120, 118, 122),
            kind="voronoi",
            scale=7,
            rough=0.35,
            bump=0.6,
            specular=0.6,
            sss=0.15,
            contrast=1.0,
        ),
        "flint_honey": material(
            "flint_honey", (150, 116, 74), (96, 72, 46), kind="voronoi", scale=9, rough=0.3, bump=0.5, specular=0.7
        ),
        "cortex": material("cortex", (176, 164, 138), (126, 112, 88), scale=6, rough=0.95, bump=0.15, contrast=1.4),
        "obsidian": material(
            "obsidian",
            (20, 20, 26),
            (44, 44, 54),
            kind="voronoi",
            scale=5,
            rough=0.04,
            bump=0.4,
            specular=1.0,
            coat=1.0,
            contrast=1.0,
        ),
        "amphibolite": material(
            "amphibolite", (46, 62, 52), (88, 106, 92), scale=14, rough=0.55, bump=0.35, contrast=1.6
        ),
        "amphibolite_polished": material(
            "amphibolite_polished", (40, 58, 48), (78, 98, 84), scale=10, rough=0.2, bump=0.05, coat=0.4, contrast=1.4
        ),
        "amphibolite_rough": material(
            "amphibolite_rough", (78, 92, 80), (40, 52, 44), scale=40, rough=0.85, bump=0.5, detail=8
        ),
        "serpentinite": material(
            "serpentinite", (60, 84, 70), (24, 40, 34), scale=8, rough=0.25, bump=0.05, coat=0.5, contrast=1.5
        ),
        "sandstone": material("sandstone", (176, 148, 116), (140, 112, 86), scale=14, rough=0.95, bump=0.5),
        "granite": material("granite", (128, 124, 118), (86, 82, 78), kind="voronoi", scale=20, rough=0.85, bump=0.4),
        "clay": material("clay", (150, 112, 80), (118, 86, 60), scale=5, rough=0.85, bump=0.15),
        "clay_dark": material("clay_dark", (92, 74, 60), (66, 54, 44), scale=5, rough=0.8, bump=0.15),
        "clay_fired": material("clay_fired", (170, 122, 82), (132, 92, 60), scale=4, rough=0.75, bump=0.1),
        "daub": material("daub", (178, 150, 110), (138, 112, 80), scale=7, rough=0.95, bump=0.6),
        "bone": material("bone", (232, 222, 196), (196, 182, 150), scale=8, rough=0.55, bump=0.15, sss=0.1),
        "antler": material("antler", (176, 150, 114), (110, 86, 60), scale=10, rough=0.6, bump=0.4),
        "hide": material("hide", (164, 120, 80), (126, 88, 56), scale=5, rough=0.8, bump=0.2),
        "hide_dark": material("hide_dark", (118, 82, 52), (86, 58, 38), scale=5, rough=0.8, bump=0.25),
        "fur": material("fur", (120, 92, 64), (84, 62, 44), scale=30, rough=0.95, bump=0.6),
        "cord": material("cord", (170, 146, 100), (120, 98, 64), kind="wood", axis="Z", scale=20, rough=0.9, bump=0.6),
        "linen": material("linen", (214, 200, 168), (176, 160, 126), kind="voronoi", scale=60, rough=0.9, bump=0.3),
        "soil": material("soil", (110, 82, 56), (74, 54, 38), scale=9, rough=1.0, bump=0.6),
        "loess": material("loess", (204, 166, 108), (150, 110, 70), kind="strata", scale=6, rough=1.0, bump=0.4),
        "loess_flat": material("loess_flat", (186, 150, 100), (156, 122, 80), scale=9, rough=1.0, bump=0.5),
        "fill": material("fill", (70, 54, 40), (42, 32, 24), scale=10, rough=1.0, bump=0.6),
        "grass": material("grass", (98, 118, 52), (64, 86, 34), scale=14, rough=0.9, bump=0.5),
        "thatch": material(
            "thatch", (178, 146, 86), (120, 92, 52), kind="wood", axis="Y", scale=7, rough=0.9, bump=0.7
        ),
        "grain": material("grain", (214, 170, 96), (170, 126, 64), scale=30, rough=0.6, bump=0.2),
        "straw": material(
            "straw", (222, 186, 110), (178, 140, 72), kind="wood", axis="Z", scale=8, rough=0.7, bump=0.2
        ),
        "emmer_green": material("emmer_green", (120, 140, 60), (88, 108, 42), scale=10, rough=0.8, bump=0.2),
        "pea": material("pea", (126, 156, 64), (96, 124, 46), scale=12, rough=0.45, bump=0.1),
        "lentil": material("lentil", (156, 110, 60), (120, 80, 44), scale=12, rough=0.5, bump=0.1),
        "apple": material("apple", (178, 168, 64), (156, 40, 30), scale=22, rough=0.4, bump=0.03, contrast=1.2),
        "berry": material("berry", (110, 24, 40), (60, 10, 26), scale=6, rough=0.25, bump=0.02),
        "hazel": material("hazel", (150, 98, 50), (110, 68, 34), kind="wood", scale=10, rough=0.45, bump=0.1),
        "leaf": material("leaf", (82, 112, 40), (54, 82, 30), scale=8, rough=0.6, bump=0.1),
        "milk": material("milk", (240, 236, 222), (226, 220, 200), scale=4, rough=0.15, bump=0.02, sss=0.3),
        "spondylus": material("spondylus", (176, 44, 26), (236, 120, 64), scale=7, rough=0.35, bump=0.3),
        "spondylus_white": material("spondylus_white", (242, 230, 214), (224, 150, 112), scale=9, rough=0.3, bump=0.1),
        "ochre": material("ochre", (168, 50, 28), (120, 30, 18), scale=12, rough=0.95, bump=0.5),
        "charcoal": material("charcoal", (26, 22, 20), (48, 40, 34), kind="voronoi", scale=14, rough=0.9, bump=0.6),
        "ember": material(
            "ember",
            (40, 16, 8),
            (255, 120, 30),
            kind="voronoi",
            scale=10,
            rough=0.9,
            bump=0.3,
            emission=(255, 110, 30),
            emission_strength=6.0,
            contrast=2.0,
        ),
        "fire": material("fire", (255, 120, 30), kind="flat", rough=1.0, emission=(255, 80, 10), emission_strength=4.0),
        "fire_core": material(
            "fire_core", (255, 220, 120), kind="flat", rough=1.0, emission=(255, 190, 80), emission_strength=6.0
        ),
        "water": material("water", (40, 66, 70), (26, 44, 50), scale=3, rough=0.05, bump=0.05, specular=0.8),
        "feather": material(
            "feather", (220, 214, 200), (150, 140, 124), kind="wood", axis="X", scale=30, rough=0.8, bump=0.1
        ),
        "dark": material("dark", (16, 12, 10), kind="flat", rough=1.0),
    }


# --------------------------------------------------------------------- shapes


def mesh_object(name, verts, faces, mat=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat is not None:
        mesh.materials.append(mat)
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    return obj


def place(obj, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    """Set location, rotation in degrees (XYZ Euler) and scale; returns obj."""
    obj.location = loc
    obj.rotation_euler = [math.radians(a) for a in rot]
    if scale is not None:
        obj.scale = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    return obj


def modifier_subsurf(obj, levels=2):
    mod = obj.modifiers.new("subsurf", "SUBSURF")
    mod.levels = mod.render_levels = levels
    return obj


def modifier_bevel(obj, width=0.01, segments=2):
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    return obj


def lathe(name, profile, mat, segments=48, smooth=True):
    """Revolve a profile [(radius, z), ...] about Z. A radius of 0 makes a pole."""
    verts, faces, rings = [], [], []
    for r, z in profile:
        if r < 1e-5:
            rings.append([len(verts)])
            verts.append((0, 0, z))
        else:
            ring = []
            for i in range(segments):
                a = 2 * math.pi * i / segments
                ring.append(len(verts))
                verts.append((r * math.cos(a), r * math.sin(a), z))
            rings.append(ring)
    for a, b in itertools.pairwise(rings):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            faces += [(a[0], b[i], b[(i + 1) % segments]) for i in range(segments)]
        elif len(b) == 1:
            faces += [(a[i], b[0], a[(i + 1) % segments]) for i in range(segments)]
        else:
            faces += [(a[i], a[(i + 1) % segments], b[(i + 1) % segments], b[i]) for i in range(segments)]
    return mesh_object(name, verts, faces, mat, smooth)


def vessel(name, outer, mat, wall=0.03, segments=56):
    """A pot from its outer profile [(r, z)] bottom to rim: wall thickness inward, rounded rim."""
    inner = [(max(r - wall, 0.0), z + (wall if i == 0 else 0)) for i, (r, z) in enumerate(outer)]
    rim_r, rim_z = outer[-1]
    profile = [*list(outer), (rim_r - wall / 2, rim_z + wall * 0.35), *list(reversed(inner))]
    return lathe(name, profile, mat, segments)


def prism(name, outline, thickness, mat, smooth=False):
    """Extrude a 2D outline (XY, counter-clockwise) to +-thickness/2 in Z."""
    n = len(outline)
    verts = [(x, y, -thickness / 2) for x, y in outline] + [(x, y, thickness / 2) for x, y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh_object(name, verts, faces, mat, smooth)


def lens(name, outline, thickness, mat, rings=3, ridge=None, smooth=False, seed=0):
    """A knapped piece: the outline in XY, faces rising in steps to a ridge.

    `ridge` scales each ring toward the centroid on X and Y separately: (1, 0.2)
    pinches the ring to a ridge along X (a blade), None to a central point.
    The facet heights jitter a little, like flake scars.
    """
    rng = random.Random(seed)
    n = len(outline)
    cx = sum(p[0] for p in outline) / n
    cy = sum(p[1] for p in outline) / n
    verts, faces = [], []
    sx, sy = ridge or (0.0, 0.0)
    layers = []
    for side in (1, -1):
        layer = []
        for k in range(rings + 1):
            t = k / rings
            row = []
            for x, y in outline:
                px = cx + (x - cx) * (1 - t * (1 - sx))
                py = cy + (y - cy) * (1 - t * (1 - sy))
                h = thickness / 2 * math.sin(t * math.pi / 2)
                h *= 1 + (rng.random() - 0.5) * 0.25 * (1 if k > 0 else 0)
                row.append(len(verts))
                verts.append((px, py, side * h))
            layer.append(row)
        layers.append(layer)
    top, bottom = layers
    bottom[0] = top[0]
    for layer, flip in ((top, False), (bottom, True)):
        for a, b in itertools.pairwise(layer):
            for i in range(n):
                f = (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])
                faces.append(tuple(reversed(f)) if flip else f)
        last = layer[-1]
        faces.append(tuple(reversed(last)) if not flip else tuple(last))
    used = sorted({i for f in faces for i in f})
    remap = {old: new for new, old in enumerate(used)}
    obj = mesh_object(name, [verts[i] for i in used], [tuple(remap[i] for i in f) for f in faces], mat, smooth)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def tube(name, points, radius, mat, segments=12, caps=True, smooth=True):
    """A tube along a polyline; radius is a number or one value per point."""
    pts = [Vector(p) for p in points]
    radii = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    verts, faces = [], []
    normal = None
    for i, p in enumerate(pts):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = ((pts[i + 1] - pts[i]).normalized() + (pts[i] - pts[i - 1]).normalized()).normalized()
        if normal is None:
            ref = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
            normal = tangent.cross(ref).normalized()
        else:
            normal = (normal - tangent * normal.dot(tangent)).normalized()
        binormal = tangent.cross(normal)
        for k in range(segments):
            a = 2 * math.pi * k / segments
            verts.append(p + (normal * math.cos(a) + binormal * math.sin(a)) * radii[i])
    for i in range(len(pts) - 1):
        for k in range(segments):
            a, b = i * segments + k, i * segments + (k + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    if caps:
        faces.append(tuple(reversed(range(segments))))
        last = (len(pts) - 1) * segments
        faces.append(tuple(range(last, last + segments)))
    return mesh_object(name, verts, faces, mat, smooth)


def arc_points(radius, start, end, n=16, z=0.0, centre=(0, 0)):
    """Points on a circle arc in XY, angles in degrees."""
    return [
        (
            centre[0] + radius * math.cos(math.radians(start + (end - start) * i / (n - 1))),
            centre[1] + radius * math.sin(math.radians(start + (end - start) * i / (n - 1))),
            z,
        )
        for i in range(n)
    ]


def box(name, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    sx, sy, sz = (s / 2 for s in size)
    verts = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    obj = mesh_object(name, verts, faces, mat)
    if bevel:
        modifier_bevel(obj, bevel, 2)
    return place(obj, loc, rot)


def cylinder(name, radius, height, mat, loc=(0, 0, 0), rot=(0, 0, 0), segments=24, top=None, smooth=True):
    """A cylinder standing on its base at loc; `top` radius for a cone frustum."""
    top = radius if top is None else top
    obj = lathe(name, [(0, 0), (radius, 0), (top, height), (0, height)], mat, segments, smooth)
    return place(obj, loc, rot)


def blob(name, radius, mat, seed=0, squash=(1, 1, 1), rough=0.25, freq=1.6, subdiv=4, smooth=True, deform=None):
    """A lumpy sphere: stones, nodules, lumps of clay or ochre, fruit."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    offset = Vector((seed * 7.31, seed * 3.17, seed * 5.53))
    for v in bm.verts:
        d = v.co.normalized()
        n = noise.fractal(d * freq + offset, 0.6, 2.0, 4)
        v.co = Vector((d.x * squash[0], d.y * squash[1], d.z * squash[2])) * radius * (1 + rough * n)
        if deform is not None:
            v.co = Vector(deform(v.co))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = smooth
    return obj


def cut(obj, planes, cap=None):
    """Cut a mesh by planes [(point, normal)], keeping the side opposite the normal, filling the holes.

    `cap`: a material for the cut faces (the inside of a split stone).
    """
    index = 0
    if cap is not None:
        obj.data.materials.append(cap)
        index = len(obj.data.materials) - 1
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for point, normal in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=point, plane_no=normal, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            new = bmesh.ops.edgeloop_fill(bm, edges=edges)
            for f in new["faces"]:
                f.smooth = False
                if cap is not None:
                    f.material_index = index
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def knapped_stone(name, radius, mat, seed=0, squash=(1, 1, 1), cuts=9):
    """A stone with flat fracture faces (a core, a quarried block)."""
    obj = blob(name, radius, mat, seed, squash, rough=0.18, subdiv=3, smooth=True)
    rng = random.Random(seed)
    planes = []
    for _ in range(cuts):
        n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 1))).normalized()
        d = radius * rng.uniform(0.55, 0.85)
        planes.append((Vector((n.x * squash[0], n.y * squash[1], n.z * squash[2])) * d, n))
    return cut(obj, planes)


def boolean(obj, cutter, operation="DIFFERENCE"):
    """Carve (or intersect) obj with cutter; the cutter is hidden from the render."""
    mod = obj.modifiers.new("boolean", "BOOLEAN")
    mod.operation = operation
    mod.solver = "EXACT"
    mod.object = cutter
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    return obj


def join(name, objects):
    """Join objects into the first one (keeping materials)."""
    ctx = bpy.context
    for o in ctx.scene.objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    ctx.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = name
    return objects[0]


def group(objects, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Parent objects to an empty and place it: moves a composed prop as one."""
    empty = bpy.data.objects.new("group", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in objects:
        o.parent = empty
    return place(empty, loc, rot, scale)


def ground_block(name, size, mat, top_mat=None, loc=(0, 0, 0), top_thickness=0.04):
    """A cut block of ground (a section): sides show the strata, the top grass or soil."""
    w, d, h = size
    body = box(name, (w, d, h), mat, loc=(loc[0], loc[1], loc[2] - h / 2))
    if top_mat is not None:
        box(
            name + "_top",
            (w + 0.002, d + 0.002, top_thickness),
            top_mat,
            loc=(loc[0], loc[1], loc[2] - top_thickness / 2 + 0.001),
        )
    return body


def scatter(points, make):
    return [make(i, p) for i, p in enumerate(points)]


# ---------------------------------------------------------- camera and lights


def nofit(*objects):
    """Leave objects out of the camera fit: they may run out of the frame (a long handle, a shaft)."""
    for obj in objects:
        obj["nofit"] = True
        for child in obj.children:
            nofit(child)
    return objects[0] if len(objects) == 1 else objects


def _scene_points():
    depsgraph = bpy.context.evaluated_depsgraph_get()
    points = []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or obj.hide_render or obj.get("nofit"):
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        matrix = obj.matrix_world
        step = max(1, len(mesh.vertices) // 4000)
        points += [matrix @ mesh.vertices[i].co for i in range(0, len(mesh.vertices), step)]
        evaluated.to_mesh_clear()
    return points


def frame(azimuth=-30.0, elevation=25.0, lens=70.0, margin=0.06, shift=(0.0, 0.0), crop_bottom=0.0, roll=0.0):
    """Put a camera looking at every mesh from (azimuth, elevation) degrees and fit them in the frame.

    Azimuth 0 looks along +Y (from the -Y side); positive turns the camera to
    the right of the subject. `shift` moves the subject in the frame
    (fractions of the frame, +x right, +y up). `crop_bottom` leaves that fraction
    of the subject's height, from the ground up, out of the fit (a portrait from the knees up). `roll` turns the
    camera about its view axis (degrees, positive turns the picture clockwise): a long, flat subject then
    lies on the diagonal of the square frame and fills it.
    """
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("camera")
    cam_data.lens = lens
    cam_data.sensor_width = 36
    camera = bpy.data.objects.new("camera", cam_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    points = _scene_points()
    if crop_bottom:
        z0 = min(p.z for p in points)
        z1 = max(p.z for p in points)
        points = [p for p in points if p.z >= z0 + (z1 - z0) * crop_bottom]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    target = (lo + hi) / 2
    az, el = math.radians(azimuth), math.radians(elevation)
    direction = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    distance = (hi - lo).length * 3
    rot = direction.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")
    camera.rotation_euler = rot.to_euler()
    aspect = scene.render.resolution_x / scene.render.resolution_y
    for _ in range(8):
        camera.location = target + direction * distance
        bpy.context.view_layer.update()
        proj = [world_to_camera_view(scene, camera, p) for p in points]
        x0, x1 = min(p.x for p in proj), max(p.x for p in proj)
        y0, y1 = min(p.y for p in proj), max(p.y for p in proj)
        extent = max(x1 - x0, (y1 - y0) / aspect)
        width = 2 * distance * math.tan(cam_data.angle / 2)
        right = camera.matrix_world.to_3x3() @ Vector((1, 0, 0))
        up = camera.matrix_world.to_3x3() @ Vector((0, 1, 0))
        target = (
            target
            + right * ((x0 + x1) / 2 - 0.5 - shift[0]) * width
            + up * ((y0 + y1) / 2 - 0.5 - shift[1]) * width / aspect
        )
        distance *= extent / (1 - 2 * margin)
    camera.location = target + direction * distance
    return camera


def lights(camera, key=1.0, rim=1.0, fill=1.0, warm=True, sun=0.0, kicker=0.0):
    """The shared lighting: a warm key from the upper left, a cool rim behind right, a soft fill.

    `kicker`: a warm back light from the upper left that outlines the subject against the dark backdrop.
    """
    scene = bpy.context.scene
    matrix = camera.matrix_world
    target_dist = camera.location.length

    def light(name, offset, power, colour, size):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.color = colour
        data.size = size
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        # offset is in camera space (x right, y up, z back toward the camera)
        world_target = matrix @ Vector((0, 0, -target_dist))
        obj.location = matrix @ Vector(offset)
        obj.rotation_euler = (world_target - obj.location).to_track_quat("-Z", "Y").to_euler()
        return obj

    d = max(target_dist, 1.0)
    scale = d * d / 9.0
    light("key", (-d * 0.8, d * 0.9, -d * 0.35), 650 * key * scale, (1.0, 0.9, 0.78) if warm else (1, 1, 1), d * 0.4)
    light("rim", (d * 1.0, d * 0.6, -d * 1.7), 700 * rim * scale, (0.75, 0.85, 1.0), d * 0.3)
    light("fill", (d * 0.7, -d * 0.2, -d * 0.1), 160 * fill * scale, (0.85, 0.9, 1.0), d * 0.8)
    if kicker:
        light("kicker", (-d * 0.9, d * 0.8, -d * 1.8), 700 * kicker * scale, (1.0, 0.8, 0.55), d * 0.3)
    if sun:
        # for scenes with a distant background, which the area lights do not reach
        data = bpy.data.lights.new("sun", "SUN")
        data.energy = 3.0 * sun
        data.color = (1.0, 0.93, 0.82)
        obj = bpy.data.objects.new("sun", data)
        scene.collection.objects.link(obj)
        obj.rotation_euler = (matrix.to_3x3() @ Vector((-0.8, 0.9, 0.6))).to_track_quat("Z", "Y").to_euler()


def render(path, size=256, samples=96, look="None"):
    scene = bpy.context.scene
    scene.view_settings.look = look
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
