"""The technology icon scenes: one function per icon, registered in SCENES.

Each scene builds its props with icon_lib (real-world proportions, metres);
render_icons.py then frames, lights and renders it. Props shared by several
icons (adze, flint blade, pot, longhouse...) are functions here.
"""

import itertools
import math
import random

import actor_lib
from icon_lib import (
    arc_points,
    blob,
    boolean,
    box,
    cut,
    cylinder,
    ground_block,
    group,
    knapped_stone,
    lathe,
    lens,
    material,
    mesh_object,
    nofit,
    place,
    prism,
    tube,
    vessel,
)
from mathutils import Matrix, Vector, noise


SCENES = {}
ASSETS = None  # actor_lib.Assets, set by render_icons.py: scenes may place the game's own actors


def actor(path, loc=(0, 0, 0), heading=0.0, scale=1.0, prefer=(), animation="idle", frame=0.0):
    """Place a game actor: loc in Blender coordinates (game units), heading in degrees about the vertical."""
    m = (
        Matrix.Translation((loc[0], loc[2], loc[1]))
        @ Matrix.Rotation(math.radians(heading), 4, "Y")
        @ Matrix.Scale(scale, 4)
    )
    return actor_lib.load_actor(
        ASSETS, path, m, prefer=(*tuple(prefer), "idle", "alive", "base"), animation=animation, frame=frame
    )


def scene(name, civ=None, **view):
    """Register a technology scene; one of another civilisation than Linear Pottery is named `<civ>/<name>`."""

    def register(fn):
        SCENES[f"{civ}/{name}" if civ else name] = (fn, view)
        return fn

    return register


def resource_icon(name, **view):
    """Register a resource icon of the top bar and the costs (`stone`, `metal` = Flint): rendered to
    art/textures/ui/session/icons/resources/<name>.png (64 px) and <name>_small.png (16 px), on a
    transparent ground like 0 A.D.'s own."""

    def register(fn):
        SCENES[f"icons/resources/{name}"] = (fn, view)
        return fn

    return register


def structure(name, civ, **view):
    """Register a modelled structure portrait (for buildings shown with a 0 A.D. model, or whose model alone
    reads poorly at icon size): rendered to `structures/<civ>/<name>.png` at 256 px, with the technology
    icons' lighting, and set as the Icon of `structures/<civ>/<name>.xml`."""

    def register(fn):
        SCENES[f"structures/{civ}/{name}"] = (fn, view)
        return fn

    return register


def gaia_portrait(name, **view):
    """Register the portrait of a resource of the map that the mod redraws: rendered to
    `gaia/<name>.png` at 256 px, which replaces 0 A.D.'s portrait of the same path (the Icon of its
    templates), with the technology icons' lighting."""

    def register(fn):
        SCENES[f"gaia/{name}"] = (fn, view)
        return fn

    return register


# ---------------------------------------------------------------- shared props


def ellipse(rx, ry, n=32, start=0.0, power=1.0):
    pts = []
    for i in range(n):
        a = start + 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        pts.append((rx * math.copysign(abs(c) ** power, c), ry * math.copysign(abs(s) ** power, s)))
    return pts


def blade_outline(length, width, n=12, tip=0.6):
    """A flint blade from above: long, parallel-sided, tips narrowing (X = length)."""
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = -length / 2 + length * t
        w = width / 2 * (1 - abs(2 * t - 1) ** 6) ** 0.5 * (1 - tip * 0.1 * t)
        pts.append((x, -w))
    for i in range(n - 1, -1, -1):
        t = i / (n - 1)
        x = -length / 2 + length * t
        w = width / 2 * (1 - abs(2 * t - 1) ** 6) ** 0.5 * (1 - tip * 0.1 * t)
        pts.append((x, w * 0.92))
    return pts


def flint_blade(p, length=0.12, width=0.022, seed=0, mat=None):
    """A prismatic blade: one central ridge along its length."""
    obj = lens(
        "blade", blade_outline(length, width), width * 0.35, mat or p["flint"], rings=2, ridge=(0.85, 0.05), seed=seed
    )
    return cut(obj, [((0, 0, -width * 0.02), (0, 0, -1))])


def triangle_point(p, length=0.05, width=0.022, base_notch=0.0, mat=None, seed=0):
    """A triangular arrowhead, tip at +X."""
    outline = [(length / 2, 0), (-length / 2, width / 2), (-length / 2 + base_notch, 0), (-length / 2, -width / 2)]
    dense = []
    for a, b in zip(outline, outline[1:] + outline[:1], strict=False):
        for k in range(4):
            t = k / 4
            dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return lens("point", dense, width * 0.22, mat or p["flint"], rings=2, ridge=(0.6, 0.0), seed=seed)


def arrow(p, head, length=0.75, fletch=True, shaft_mat=None):
    """An arrow along +X with its head object attached at the tip."""
    parts = [tube("shaft", [(-length, 0, 0), (0, 0, 0)], 0.0045, shaft_mat or p["oak_fresh"], segments=8)]
    head.location = (0.018, 0, 0)
    parts.append(head)
    parts.append(tube("binding", [(-0.03, 0, 0), (-0.005, 0, 0)], 0.006, p["cord"], segments=8))
    if fletch:
        for k in range(3):
            a = 2 * math.pi * k / 3
            vane = prism("vane", [(0, 0), (0.12, 0), (0.1, 0.018), (0.02, 0.022)], 0.001, p["feather"])
            vane.location = (-length + 0.02, 0, 0)
            vane.rotation_euler = (a, 0, 0)
            parts.append(vane)
    return parts


def adze_blade(p, length=0.14, width=0.05, height=0.04, mat=None, seed=0):
    """A polished stone adze blade: long axis X, edge at +X, flat underside (D section)."""
    n = 28
    outline = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        # wide at the edge (+X), tapering to the butt (-X)
        x = length / 2 * math.copysign(abs(c) ** 0.45, c)
        taper = 0.75 + 0.25 * (x / (length / 2))
        y = width / 2 * math.copysign(abs(s) ** 0.6, s) * taper
        outline.append((x, y))
    obj = lens(
        "adze_blade",
        outline,
        height * 2,
        mat or p["amphibolite_polished"],
        rings=4,
        ridge=(0.85, 0.55),
        smooth=True,
        seed=seed,
    )
    obj = cut(obj, [((0, 0, 0), (0, 0, -1))])
    modifier_bevel_soft(obj)
    return obj


def modifier_bevel_soft(obj):
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = 0.003
    mod.segments = 2
    return obj


def hafted_adze(p, handle=0.42, blade=None, seed=0, thick=1.0):
    """A knee-shafted adze: handle along Z, bending at the top into a foot that holds the blade, pointing +Y.

    The blade's edge runs across X, at right angles to the swing: an adze, not an axe. `thick` scales the
    handle's girth (an icon close-up reads better with a stouter haft).
    """
    parts = []
    pts = [
        (0, 0, 0),
        (0, -0.004, handle * 0.3),
        (0, -0.006, handle * 0.6),
        (0, -0.002, handle * 0.88),
        (0, 0.02, handle + 0.025),
        (0, 0.065, handle + 0.045),
        (0, 0.11, handle + 0.05),
    ]
    radii = [r * thick for r in (0.016, 0.017, 0.017, 0.019, 0.024, 0.026, 0.024)]
    parts.append(tube("handle", pts, radii, p["oak"], segments=14))
    b = blade or adze_blade(p, length=0.17, width=0.06, height=0.045, seed=seed)
    b.rotation_euler = (0, 0, math.radians(90))
    b.location = (0, 0.17, handle + 0.035)
    parts.append(b)
    for k in range(3):
        ring = tube("lashing", arc_points(0.03 * thick, 0, 360, 16), 0.005, p["hide_dark"], segments=6, caps=False)
        ring.rotation_euler = (math.radians(90), 0, 0)
        ring.location = (0, 0.07 + 0.02 * k, handle + 0.045)
        ring.scale = (1, 1, 1.0)
        parts.append(ring)
    return parts


def kumpf(p, radius=0.1, mat=None, bands=True, band_mat=None, phase=0.0, waves=3, name="kumpf", rim=140):
    """A round-bottomed bowl, three quarters of a sphere, with incised curved bands."""
    profile = []
    for i in range(0, rim + 1, 10):
        a = math.radians(i)
        profile.append((radius * math.sin(a) if i else 0.0, radius * (1 - math.cos(a))))
    obj = vessel(name, profile, mat or p["clay_dark"], wall=radius * 0.08)
    parts = [obj]
    if bands:
        bm = band_mat or material("incision", (226, 208, 170), kind="flat", rough=0.9)
        for offset in (0.0, 0.08):
            pts = []
            for k in range(97):
                phi = 2 * math.pi * k / 96
                zc = radius * (1.0 + 0.32 * math.sin(waves * phi + phase) - offset * 1.4 + 0.02)
                # project onto the sphere
                zc = min(max(zc, 0.25 * radius), radius * 1.6)
                r = math.sqrt(max(radius**2 - (zc - radius) ** 2, 0)) * 1.004
                pts.append((r * math.cos(phi), r * math.sin(phi), zc))
            parts.append(tube("band", pts, radius * 0.018, bm, segments=6, caps=False))
    return parts


def jar(p, height=0.3, mat=None, name="jar"):
    """A coarse storage jar with a flat base, wide belly and short neck, with lug handles."""
    h = height
    profile = [
        (0.0, 0),
        (h * 0.18, 0),
        (h * 0.3, h * 0.15),
        (h * 0.36, h * 0.42),
        (h * 0.33, h * 0.68),
        (h * 0.25, h * 0.86),
        (h * 0.22, h * 0.95),
        (h * 0.235, h),
    ]
    parts = [vessel(name, profile, mat or p["clay"], wall=h * 0.03)]
    for a in (0, 180):
        lug = blob("lug", h * 0.045, mat or p["clay"], seed=a, squash=(1, 0.6, 0.7), rough=0.05, subdiv=2)
        lug.location = (math.cos(math.radians(a)) * h * 0.35, math.sin(math.radians(a)) * h * 0.35, h * 0.5)
        parts.append(lug)
    return parts


def ear(p, length=0.09, mat=None, seed=0, stem=0.35, awns=True):
    """An ear of emmer: two rows of spikelets with awns, along +Z, on a stem."""
    rng = random.Random(seed)
    m = mat or p["straw"]
    parts = [tube("stem", [(0, 0, -stem), (0.006, 0, -stem / 2), (0, 0, 0)], 0.003, m, segments=6)]
    for k in range(8):
        z = k * length / 8
        for side in (-1, 1):
            g = blob(
                "spikelet",
                0.0085,
                p["grain"],
                seed=seed * 31 + k * 2 + side,
                squash=(0.9, 0.65, 1.5),
                rough=0.1,
                subdiv=2,
            )
            g.location = (side * 0.005, 0, z + 0.006)
            g.rotation_euler = (0, side * math.radians(25), 0)
            parts.append(g)
            if awns:
                awn_tip = (side * (0.012 + rng.random() * 0.008), rng.uniform(-0.004, 0.004), z + 0.05)
                parts.append(tube("awn", [(side * 0.006, 0, z + 0.012), awn_tip], 0.0008, m, segments=3, caps=False))
    return parts


def longhouse(p, length=1.0, width=0.3, wall=None, roof=None):
    """A small longhouse: daub walls, a steep long gabled thatch roof hanging low, axis along X."""
    wall = wall if wall is not None else width * 0.45
    roof = roof if roof is not None else width * 0.95
    parts = [box("walls", (length, width, wall), p["daub"], loc=(0, 0, wall / 2))]
    overhang = width * 0.18
    w2 = width / 2 + overhang
    half = length / 2 + width * 0.06
    eave = wall - width * 0.12
    verts = [
        (-half, -w2, eave),
        (half, -w2, eave),
        (half, 0, wall + roof),
        (-half, 0, wall + roof),
        (-half, w2, eave),
        (half, w2, eave),
    ]
    roof_obj = mesh_object("roof", verts, [(0, 1, 2, 3), (3, 2, 5, 4)], p["thatch"])
    solid = roof_obj.modifiers.new("solid", "SOLIDIFY")
    solid.thickness = width * 0.08
    parts.append(roof_obj)
    for sx in (-1, 1):
        x = sx * length / 2
        gable = [(x, -width / 2, wall), (x, width / 2, wall), (x, 0, wall + roof - width * 0.05)]
        parts.append(mesh_object("gable", gable, [(0, 1, 2) if sx < 0 else (2, 1, 0)], p["oak_dark"]))
    door = box("door", (0.004, width * 0.28, wall * 0.75), p["dark"], loc=(length / 2 + 0.002, 0, wall * 0.375))
    parts.append(door)
    ridge = tube(
        "ridge", [(-half, 0, wall + roof + 0.005), (half, 0, wall + roof + 0.005)], width * 0.04, p["straw"], segments=8
    )
    parts.append(ridge)
    return parts


def flame(p, height=0.2, seed=0):
    """A fire: a wide orange body of flame with flickering tongues, around a yellow core."""
    rng = random.Random(seed)
    r = height * 0.28
    body = lathe(
        "flame",
        [(0, 0), (r, height * 0.12), (r * 0.8, height * 0.4), (r * 0.35, height * 0.75), (0, height)],
        p["fire"],
        segments=16,
    )
    for v in body.data.vertices:
        twist = math.sin(v.co.z / height * 5 + seed) * r * 0.25 * v.co.z / height
        v.co.x += twist
    parts = [body]
    for k in range(4):
        h = height * rng.uniform(0.45, 0.8)
        tongue = lathe("flame", [(0, 0), (r * 0.45, h * 0.2), (r * 0.25, h * 0.6), (0, h)], p["fire"], segments=10)
        a = 2 * math.pi * k / 4 + rng.uniform(-0.4, 0.4)
        place(
            tongue,
            (math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, height * 0.1),
            (math.degrees(-math.sin(a)) * 0.2, math.degrees(math.cos(a)) * 0.2, 0),
        )
        parts.append(tongue)
    core = lathe(
        "flame_core",
        [(0, 0), (r * 0.6, height * 0.1), (r * 0.35, height * 0.35), (0, height * 0.55)],
        p["fire_core"],
        segments=12,
    )
    parts.append(core)
    return parts


def posts_row(p, points, height, radius, mat=None, seed=0):
    rng = random.Random(seed)
    out = []
    for x, y in points:
        h = height * rng.uniform(0.92, 1.05)
        post = cylinder("post", radius * rng.uniform(0.85, 1.1), h, mat or p["oak"], loc=(x, y, 0), segments=10)
        tip = cylinder("tip", radius * 0.95, radius * 1.6, mat or p["oak"], loc=(x, y, h), top=0.002, segments=10)
        out += [post, tip]
    return out


# -------------------------------------------------------------------- scenes


@scene("flint_sickles", frame={"azimuth": 0, "elevation": 60, "roll": -28})
def _flint_sickles(p):
    # A wooden sickle: a slightly curved haft with flint blade segments set obliquely in its groove, their
    # edges a serrated row; ears of emmer behind it.
    haft = [(-0.32, 0.0, 0), (-0.15, 0.01, 0), (0.0, 0.015, 0), (0.12, 0.025, 0), (0.22, 0.05, 0), (0.3, 0.1, 0)]
    tube("haft", haft, [0.034, 0.034, 0.032, 0.03, 0.026, 0.02], p["oak"], segments=14)
    tube("grip", [(-0.32, 0.0, 0), (-0.2, 0.006, 0)], 0.038, p["hide_dark"], segments=12)
    segment = [(-0.034, -0.016), (0.034, -0.02), (0.032, 0.012), (-0.032, 0.012)]
    for k, x in enumerate((-0.1, -0.035, 0.03, 0.095, 0.16)):
        y = 0.015 + 0.0004 * (x * 100) ** 2 / 10 - 0.036
        b = lens("segment", segment, 0.01, p["flint"], rings=2, ridge=(0.8, 0.2), seed=k)
        place(b, (x, y, 0.004), (0, 0, -14))
    for k in range(4):
        parts = ear(p, length=0.12, seed=k, stem=0.16)
        nofit(*[o for o in parts if o.name.startswith("stem")])
        group(parts, loc=(-0.08 + k * 0.07, 0.12 + k * 0.012, -0.05), rot=(90, 0, 160 + k * 10), scale=1.3)


@scene("hafted_adzes", frame={"azimuth": 90, "elevation": 8})
def _hafted_adzes(p):
    # The adze held high, ready to strike; wood chips below.
    parts = hafted_adze(p, thick=1.7, blade=adze_blade(p, length=0.2, width=0.07, height=0.05, seed=0))
    group(parts, rot=(-40, 0, 0))
    rng = random.Random(3)
    for _k in range(5):
        chip = prism("chip", ellipse(0.035, 0.015, 10), 0.007, p["oak_fresh"])
        place(
            chip,
            (rng.uniform(-0.05, 0.05), rng.uniform(0.05, 0.3), rng.uniform(-0.02, 0.06)),
            (rng.uniform(-60, 60), rng.uniform(-60, 60), rng.uniform(0, 180)),
        )


@scene("saddle_querns", frame={"azimuth": -20, "elevation": 52, "roll": -22})
def _saddle_querns(p):
    # A long saddle quern (a slab worn hollow) with its hand stone, grain and flour.
    def saddle(v):
        x, y, z = v
        if z > 0:
            z -= 0.03 * (1 - min(abs(x) / 0.28, 1) ** 2) * (1 - min(abs(y) / 0.15, 1) ** 2)
        return (x, y, z)

    slab = blob("quern", 0.3, p["sandstone"], seed=3, squash=(1.0, 0.62, 0.22), rough=0.06, deform=saddle)
    cut(slab, [((0, 0, -0.02), (0, 0, -1))])
    hand = blob("handstone", 0.11, p["granite"], seed=5, squash=(0.6, 1.0, 0.5), rough=0.06)
    place(hand, (0.04, 0.0, 0.08))
    flour = blob(
        "flour",
        0.08,
        material("flour", (244, 238, 220), (222, 212, 188), rough=0.95),
        seed=2,
        squash=(1.3, 0.9, 0.25),
        rough=0.25,
    )
    place(flour, (-0.17, 0.0, 0.04))
    rng = random.Random(4)
    for k in range(60):
        g = blob("grain", 0.012, p["grain"], seed=k, squash=(1.6, 0.9, 0.8), rough=0.1, subdiv=2)
        place(
            g,
            (0.2 + rng.uniform(-0.06, 0.06), rng.uniform(-0.09, 0.09), 0.04 + rng.uniform(0, 0.02)),
            (0, 0, rng.uniform(0, 180)),
        )


def spondylus_valve(p, radius=0.08, seed=0, inside=False):
    """A Spondylus valve: ribbed, spiny, orange-red outside, white inside."""

    def ribs(v):
        x, y, z = v
        a = math.atan2(y, x)
        f = 1 + 0.06 * math.sin(14 * a) * (z / radius + 0.3)
        return (x * f, y * f, z)

    valve = blob("valve", radius, p["spondylus"], seed=seed, squash=(1.0, 0.92, 0.45), rough=0.06, deform=ribs)
    cut(valve, [((0, 0, 0.0), (0, 0, -1))])
    hinge = box(
        "hinge", (radius * 0.6, radius * 0.25, radius * 0.18), p["spondylus"], loc=(0, -radius * 0.95, radius * 0.05)
    )
    hinge.parent = valve
    if inside:
        inner = blob("inner", radius * 0.86, p["spondylus_white"], seed=seed, squash=(1.0, 0.92, 0.36), rough=0.03)
        cut(inner, [((0, 0, 0.0), (0, 0, -1))])
        boolean(valve, inner)
        rim = tube(
            "rim",
            [
                (radius * 0.93 * math.cos(a), radius * 0.86 * math.sin(a), 0.002)
                for a in [2 * math.pi * k / 48 for k in range(49)]
            ],
            radius * 0.05,
            p["spondylus"],
            segments=8,
            caps=False,
        )
        rim.parent = valve
        white = blob("inner_face", radius * 0.84, p["spondylus_white"], seed=seed, squash=(1.0, 0.92, 0.3), rough=0.02)
        cut(white, [((0, 0, 0.0), (0, 0, -1))])
        white.scale = (1, 1, -0.9)
        white.location = (0, 0, 0.004)
        white.parent = valve
        return valve
    rng = random.Random(seed)
    for _s in range(40):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.25, 0.92)
        z = 0.45 * radius * math.sqrt(max(1 - r * r, 0))
        base = Vector((math.cos(a) * r * radius, math.sin(a) * r * radius * 0.92, z))
        tip = base + Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, 0.6)).normalized() * radius * rng.uniform(0.15, 0.3)
        spine = tube("spine", [base, tip], [radius * 0.04, radius * 0.008], p["spondylus"], segments=5)
        spine.parent = valve
    return valve


@scene("spondylus", frame={"azimuth": 0, "elevation": 62, "roll": -12})
def _spondylus(p):
    place(spondylus_valve(p, seed=1), (-0.075, 0.03, 0), (0, 0, 25))
    place(spondylus_valve(p, seed=2), (0.09, 0.06, 0), (0, 0, -30), 0.85)
    ring = tube("arm_ring", arc_points(0.065, 0, 360, 48), 0.012, p["spondylus_white"], segments=10, caps=False)
    place(ring, (0.0, -0.1, 0.012), (8, 0, 0), (1.0, 0.8, 1.6))
    for k in range(7):
        bead = cylinder("bead", 0.009, 0.008, p["spondylus_white"], segments=12)
        a = math.radians(200 + k * 20)
        place(bead, (0.11 + 0.08 * math.cos(a), -0.06 + 0.08 * math.sin(a), 0.0), (0, 90, math.degrees(a)))


@scene("beehive_pits", frame={"azimuth": -22, "elevation": 18})
def _beehive_pits(p):
    # A cut block of loess: a pit narrow at the neck and wide below, half full of grain, sealed with clay.
    w, d, h = 0.9, 0.6, 0.8
    block = ground_block("ground", (w, d, h), p["loess"], top_mat=p["grass"])
    profile = [(0.0, -0.7), (0.25, -0.69), (0.31, -0.52), (0.27, -0.3), (0.15, -0.12), (0.11, 0.02), (0.0, 0.02)]
    hole = lathe("pit", profile, p["fill"], segments=48)
    hole.location = (0, -d / 2, 0)
    boolean(block, hole)
    grain = lathe("pit_grain", [(0, -0.7), (0.25, -0.69), (0.31, -0.52), (0.3, -0.4), (0.0, -0.36)], p["grain"])
    cut(grain, [((0, 0, 0), (0, -1, 0))])
    grain.location = (0, -d / 2 + 0.003, 0)
    plug = lathe("plug", [(0, -0.16), (0.14, -0.15), (0.11, 0.0), (0.16, 0.03), (0.0, 0.06)], p["clay"])
    cut(plug, [((0, 0, 0), (0, -1, 0))])
    plug.location = (0, -d / 2 + 0.003, 0)
    grass = [o for o in block.users_scene[0].objects if o.name.startswith("ground_top")]
    for g in grass:
        boolean(g, hole)


@scene("v_ditch", frame={"azimuth": -32, "elevation": 24})
def _v_ditch(p):
    # The section of a V ditch, the bank thrown up inside it and the palisade behind.
    w, d = 1.2, 0.8
    section = [
        (-w / 2, 0),
        (-0.3, 0),
        (-0.03, -0.52),
        (0.03, -0.52),
        (0.3, 0),
        (0.36, 0.06),
        (w / 2, 0.06),
        (w / 2, -0.75),
        (-w / 2, -0.75),
    ]
    body = prism("ditch", section, d, p["loess"])
    place(body, rot=(90, 0, 0))
    fill = prism("fill", [(-0.09, -0.36), (0.09, -0.36), (0.03, -0.52), (-0.03, -0.52)], d + 0.004, p["fill"])
    place(fill, rot=(90, 0, 0))
    box("grass_l", (w / 2 - 0.3, d, 0.025), p["grass"], loc=(-(w / 2 + 0.3) / 2, 0, 0.012))
    box("grass_r", (w / 2 - 0.36, d, 0.025), p["grass"], loc=((w / 2 + 0.36) / 2, 0, 0.072))
    posts_row(p, [(0.46, -d / 2 + 0.05 + 0.064 * k) for k in range(12)], 0.5, 0.032, seed=1)
    for o in list(body.users_scene[0].objects):
        if o.name.startswith(("post", "tip")):
            o.location.z += 0.06


@scene("elongated_points", frame={"azimuth": 0, "elevation": 70, "roll": -40})
def _elongated_points(p):
    # Long triangular flint points with a hollow base, finely retouched: three large heads, pale grey flint.
    pale = material(
        "flint_pale",
        (150, 148, 150),
        (204, 200, 196),
        kind="voronoi",
        scale=9,
        rough=0.35,
        bump=0.6,
        specular=0.6,
        contrast=1.0,
    )
    for k, (x, y, rot, s) in enumerate([(-0.05, 0.03, 4, 1.0), (0.0, -0.03, -6, 1.1), (0.06, 0.0, 2, 0.95)]):
        head = triangle_point(p, 0.12 * s, 0.034 * s, base_notch=0.014 * s, seed=k, mat=pale)
        place(head, (x, y, 0.0), (0, 0, 90 + rot + (k - 1) * 18))


# --------------------------------------------------------------- stone, flint


@scene("adze_rock", frame={"azimuth": -30, "elevation": 22})
def _adze_rock(p):
    # The quarry face: a big outcrop of dark green amphibolite, a block broken off it with fresh pale faces,
    # and the hammer stone that split it.
    outcrop = knapped_stone("outcrop", 0.42, p["amphibolite_rough"], seed=7, squash=(1.3, 0.8, 0.9), cuts=8)
    place(outcrop, (-0.12, 0.18, 0.05))
    fresh = material("amphibolite_fresh", (104, 128, 108), (60, 80, 66), scale=30, rough=0.5, bump=0.4)
    block = knapped_stone("block", 0.2, fresh, seed=4, squash=(1.3, 0.75, 0.7), cuts=10)
    place(block, (0.22, -0.12, -0.1), (0, 0, 30))
    for k, (x, y) in enumerate([(0.42, 0.05), (-0.05, -0.24), (0.05, -0.32)]):
        spall = knapped_stone("spall", 0.07, fresh, seed=10 + k, squash=(1.3, 0.8, 0.35), cuts=6)
        place(spall, (x, y, -0.2), (0, 0, k * 50))
    hammer = blob("hammer", 0.09, p["granite"], seed=9, squash=(1.2, 1.0, 0.8), rough=0.08)
    place(hammer, (-0.24, -0.22, -0.17))


@scene("blanks_source", frame={"azimuth": -20, "elevation": 48, "roll": -25})
def _blanks_source(p):
    # Rough-outs knapped at the quarry: long, flaked blanks bundled for the way home, the flakes around them.
    for k in range(3):
        b = knapped_stone("blank", 0.15, p["amphibolite_rough"], seed=20 + k, squash=(1.7, 0.42, 0.38), cuts=14)
        place(b, (0.0, -0.11 + k * 0.11, 0.035 + 0.01 * (k == 1)), (0, 0, 4 * (k - 1)))
    for x in (-0.13, 0.13):
        band = tube("tie", arc_points(0.085, 0, 360, 24), 0.009, p["cord"], segments=6, caps=False)
        place(band, (x, 0.0, 0.035), (90, 0, 90), (1.0, 1.0, 2.3))
    rng = random.Random(6)
    for k in range(9):
        flake = knapped_stone("flake", 0.03, p["amphibolite"], seed=40 + k, squash=(1.2, 1, 0.3), cuts=5)
        a = rng.uniform(0, 2 * math.pi)
        place(flake, (0.3 * math.cos(a), 0.2 * math.sin(a), -0.02), (0, 0, k * 40))


@scene("basalt_eifel", frame={"azimuth": -25, "elevation": 34, "roll": -15})
def _basalt_eifel(p):
    # A second adze rock: dark grey basalt, a six-sided column as it breaks from the flow, a block split from
    # it and a ground basalt adze blade beside the green amphibolite one.
    basalt = material("basalt", (40, 40, 44), (22, 22, 26), scale=40, rough=0.7, bump=0.5)
    hexagon = [
        (0.11 * math.cos(math.radians(60 * k + 10)), 0.11 * math.sin(math.radians(60 * k + 10))) for k in range(6)
    ]
    column = prism("column", hexagon, 0.34, basalt)
    place(column, (-0.16, 0.12, 0.0), (90, 0, 25))
    block = knapped_stone("block", 0.11, basalt, seed=5, squash=(1.3, 0.8, 0.7), cuts=9)
    place(block, (0.2, 0.14, 0.02), (0, 0, -20))
    polished = material("basalt_polished", (70, 70, 76), (40, 40, 46), scale=50, rough=0.3, bump=0.15, specular=0.5)
    a = adze_blade(p, 0.24, 0.08, 0.05, seed=3, mat=polished)
    place(a, (0.06, -0.14, 0.0), (0, 0, 15))
    b = adze_blade(p, 0.17, 0.06, 0.04, seed=4, mat=p["amphibolite_polished"])
    place(b, (-0.2, -0.2, 0.0), (0, 0, -25))


@scene("banholt_mines", frame={"azimuth": -20, "elevation": 46, "roll": -10})
def _banholt_mines(p):
    # A mining pit sunk into the red-brown loam down to the band of flint nodules, nodules heaped at its lip
    # for the carriers, and the antler pick left in the spoil.
    loam = material("residual_loam", (150, 82, 48), (98, 50, 30), scale=8, rough=1.0, bump=0.7)
    ground = blob("loam", 0.62, loam, seed=12, squash=(1.2, 1.0, 0.12), rough=0.15)
    cut(ground, [((0, 0, 0), (0, 0, -1))])
    place(ground, (0, 0, -0.06))
    nofit(ground)
    # The pit mouth, dark below the lip, ringed by heaps of the spoil thrown out of it.
    mouth = cylinder(
        "pit",
        0.15,
        0.012,
        material("pit_dark", (30, 18, 12), (14, 8, 6), scale=10),
        loc=(-0.1, 0.06, -0.004),
        segments=40,
    )
    place(mouth, (-0.1, 0.06, -0.004), (0, 0, 0), (1.25, 1.0, 1.0))
    for k in range(6):
        a = math.radians(30 + k * 52)
        spoil = blob("spoil", 0.07, loam, seed=70 + k, squash=(1.3, 1.0, 0.45), rough=0.3)
        place(spoil, (-0.1 + 0.25 * math.cos(a), 0.06 + 0.2 * math.sin(a), 0.0))
    flint_black = material(
        "flint_black", (22, 22, 26), (52, 52, 58), kind="voronoi", scale=6, rough=0.2, bump=0.4, contrast=1.0
    )
    heap = [(0.22, -0.12, 0.04), (0.3, -0.06, 0.04), (0.26, -0.2, 0.04), (0.18, -0.03, 0.04), (0.25, -0.1, 0.11)]
    for k, (x, y, z) in enumerate(heap):
        nod = blob("nodule", 0.06, p["cortex"], seed=60 + k, squash=(1.3, 0.9, 0.8), rough=0.3, freq=1.0)
        if k % 2 == 0:
            cut(nod, [((0, 0, 0), (0, 0, 1))], cap=flint_black)
        place(nod, (x, y, z), (0, 0, 35 * k))
    tube(
        "antler_pick",
        [(-0.38, -0.2, 0.02), (-0.24, -0.16, 0.05), (-0.17, -0.08, 0.11)],
        [0.026, 0.022, 0.012],
        p["antler"],
        segments=12,
    )
    tube("tine", [(-0.31, -0.18, 0.03), (-0.33, -0.05, 0.06)], [0.016, 0.007], p["antler"], segments=10)


def fluted_core(mat):
    """A prismatic blade core: a cone fluted by the scars of the blades taken from it."""
    n = 14
    profile_r = [(0.0, 0.0), (0.03, 0.004), (0.055, 0.06), (0.06, 0.15), (0.058, 0.2), (0.0, 0.205)]
    verts, faces = [], []
    for r, z in profile_r:
        for i in range(n):
            a = 2 * math.pi * i / n
            flute = 1.0 if i % 2 else 0.86
            verts.append((r * flute * math.cos(a), r * flute * math.sin(a), z))
    for j in range(len(profile_r) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return mesh_object("core", verts, [*faces, tuple(range(n))[::-1], tuple(range(5 * n, 6 * n))], mat)


@scene("producer_settlements", frame={"azimuth": -15, "elevation": 42})
def _producer_settlements(p):
    # What the mining villages sent out: a flint nodule in its white cortex, split to show the dark flint,
    # a prepared core and a fan of long blades struck from it.
    flint_black = material(
        "flint_black", (22, 22, 26), (52, 52, 58), kind="voronoi", scale=6, rough=0.2, bump=0.4, contrast=1.0
    )
    nod = blob("nodule", 0.14, p["cortex"], seed=3, squash=(1.2, 0.9, 0.8), rough=0.3, freq=1.0)
    cut(nod, [((0.0, -0.03, 0), (0.3, -1, 0.2))], cap=flint_black)
    place(nod, (-0.13, 0.1, 0.1), (0, 0, 10))
    core = fluted_core(p["flint"])
    place(core, (0.14, 0.12, 0.0), (0, 0, 0), 1.5)
    for k in range(6):
        a = 200 + k * 13
        b = flint_blade(p, 0.3, 0.042, seed=k)
        r = 0.12
        place(
            b,
            (
                0.02 + r * math.cos(math.radians(a)) + 0.15,
                -0.1 + r * math.sin(math.radians(a)) * 0.4,
                0.004 + 0.004 * k,
            ),
            (0, 0, a - 180 + 20),
        )


@scene("residual_loam", frame={"azimuth": -25, "elevation": 40, "roll": -10})
def _residual_loam(p):
    # Big flint nodules dug out of red-brown residual loam, some split to show the black flint, the loam
    # running out of the frame, and the antler pick that dug them.
    loam = material("residual_loam", (150, 82, 48), (98, 50, 30), scale=8, rough=1.0, bump=0.7)
    ground = blob("loam", 0.6, loam, seed=11, squash=(1.2, 1.0, 0.12), rough=0.15)
    cut(ground, [((0, 0, 0), (0, 0, -1))])
    place(ground, (0, 0, -0.06))
    nofit(ground)
    flint_black = material(
        "flint_black", (22, 22, 26), (52, 52, 58), kind="voronoi", scale=6, rough=0.2, bump=0.4, contrast=1.0
    )
    for k, (x, y, rot) in enumerate([(-0.1, 0.06, 20), (0.1, 0.08, -40), (0.0, -0.1, 70), (0.2, -0.08, 10)]):
        nod = blob("nodule", 0.09, p["cortex"], seed=30 + k, squash=(1.3, 0.9, 0.8), rough=0.3, freq=1.0)
        if k != 1:
            cut(nod, [((0, 0, 0), (0, 0, 1))], cap=flint_black)
        place(nod, (x, y, 0.03 if k != 1 else 0.06), (0 if k == 1 else 70, 0, rot))
    tube(
        "antler_pick",
        [(-0.36, -0.22, 0.02), (-0.18, -0.16, 0.04), (-0.1, -0.06, 0.1)],
        [0.028, 0.024, 0.013],
        p["antler"],
        segments=12,
    )
    tube("tine", [(-0.27, -0.19, 0.03), (-0.3, -0.04, 0.05)], [0.017, 0.007], p["antler"], segments=10)


@scene("obsidian_east", frame={"azimuth": -20, "elevation": 40, "roll": -12})
def _obsidian_east(p):
    # Glassy black Carpathian obsidian, a large fluted blade core and a fan of its blades, on a hide that runs
    # out of the frame.
    hide = hide_sheet(p, 0.9, 0.7, seed=2, mat=p["hide"], sag=0.004)
    place(hide, (0.0, 0.0, -0.005))
    nofit(hide)
    core = fluted_core(p["obsidian"])
    place(core, (-0.1, 0.08, 0.0), (0, 0, 0), 1.6)
    for k in range(5):
        a = -55 + k * 15
        b = flint_blade(p, 0.24, 0.04, seed=k, mat=p["obsidian"])
        place(
            b,
            (0.06 + 0.11 * math.cos(math.radians(a)), -0.06 + 0.11 * math.sin(math.radians(a)), 0.003 + 0.003 * k),
            (0, 0, a),
        )


@scene("heavy_adze_heads", frame={"azimuth": -30, "elevation": 34, "roll": -18})
def _heavy_adze_heads(p):
    # A heavy polished adze head, broad and glossy, beside an ordinary one: the weight is the point.
    a = adze_blade(p, 0.36, 0.13, 0.085, seed=1)
    place(a, (-0.02, 0.04, 0.0), (0, 0, 20))
    b = adze_blade(p, 0.17, 0.06, 0.04, seed=2, mat=p["amphibolite"])
    place(b, (0.06, -0.12, 0.0), (0, 0, -20))


def shoe_last_blade(p, length=0.2, seed=0):
    """A shoe-last adze: narrow, tall D section, flat underside."""
    return adze_blade(p, length, 0.038, 0.06, seed=seed)


def d_section_blade(p, length=0.3, width=0.05, height=0.08, mat=None):
    """A shoe-last adze blade built from its cross-sections: flat underneath, a high round back (D section),
    the back sloping down to the edge at +X, rounded at the butt."""
    n, m = 24, 18
    verts, faces = [], []
    for i in range(m + 1):
        t = i / m
        x = -length / 2 + length * t
        to_edge = (length / 2 - x) / (0.35 * length)
        h = height * min(1.0, to_edge) ** 0.8 * (0.75 + 0.25 * min(1.0, t * 4)) + 0.002
        w = width * (0.8 + 0.2 * t) * (0.8 + 0.2 * min(1.0, t * 5))
        for k in range(n):
            a = math.pi * k / (n - 1)
            verts.append((x, w / 2 * math.cos(a), h * math.sin(a) ** 0.8))
    for i in range(m):
        for k in range(n - 1):
            a, b = i * n + k, (i + 1) * n + k
            faces.append((a, b, b + 1, a + 1))
        faces.append((i * n + n - 1, (i + 1) * n + n - 1, (i + 1) * n, i * n))
    faces.append(tuple(range(n)))
    faces.append(tuple(range(m * n + n - 1, m * n - 1, -1)))
    obj = mesh_object("shoe_last", verts, faces, mat or p["serpentinite"], smooth=True)
    return modifier_bevel_soft(obj)


@scene("shoe_last_adzes", frame={"azimuth": 50, "elevation": 26, "roll": -24})
def _shoe_last_adzes(p):
    # Two shoe-last blades close: long and high-backed like a shoemaker's last, flat underneath, D section.
    pale = material("shoe_last_stone", (116, 136, 118), (70, 90, 76), scale=14, rough=0.3, bump=0.1, coat=0.4)
    a = d_section_blade(p, 0.34, 0.06, 0.085, mat=pale)
    place(a, (0.0, -0.04, 0), (0, 0, 0))
    b = d_section_blade(p, 0.28, 0.05, 0.07, mat=pale)
    place(b, (-0.06, 0.08, 0.0), (0, 0, 25))


@scene("bone_points", frame={"azimuth": 0, "elevation": 70, "roll": -35})
def _bone_points(p):
    # Slender polished bone points beside the long bone they are cut from.
    def point(seed, length=0.14):
        pts = [
            (length * 0.5, 0),
            (0.0, 0.011),
            (-length * 0.4, 0.009),
            (-length * 0.45, 0.0),
            (-length * 0.4, -0.009),
            (0.0, -0.011),
        ]
        dense = []
        for a, b in zip(pts, pts[1:] + pts[:1], strict=False):
            for k in range(4):
                t = k / 4
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return lens("bone_point", dense, 0.016, p["bone"], rings=3, smooth=True, seed=seed)

    for k in range(3):
        place(point(k, 0.15 - 0.012 * k), (0.02 + 0.03 * k, -0.04 + 0.04 * k, 0.0), (0, 0, 8 - 6 * k))
    tube("bone", [(-0.12, 0.1, 0.0), (0.12, 0.1, 0.0)], [0.017, 0.013], p["bone"], segments=14)
    for x in (-0.12, 0.12):
        knob = blob("epiphysis", 0.03, p["bone"], seed=int(x * 100) + 20, squash=(0.8, 1.25, 0.8), rough=0.15)
        place(knob, (x, 0.1, 0))
    groove = tube("groove", [(-0.07, 0.083, 0.004), (0.07, 0.083, 0.004)], 0.004, p["dark"], segments=6)
    del groove


@scene("retouched_armatures", frame={"azimuth": 0, "elevation": 62, "roll": -20})
def _retouched_armatures(p):
    # Trapeze armatures of honey flint, finely retouched: one set crosswise at the end of a shaft, two loose.
    def trapeze(seed, s=1.0):
        pts = [(0.012 * s, -0.019 * s), (0.012 * s, 0.019 * s), (-0.013 * s, 0.01 * s), (-0.013 * s, -0.01 * s)]
        dense = []
        for a, b in zip(pts, pts[1:] + pts[:1], strict=False):
            for k in range(3):
                t = k / 3
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return lens("trapeze", dense, 0.007 * s, p["flint_honey"], rings=3, ridge=(0.6, 0.75), seed=seed)

    head = trapeze(0, 2.2)
    shaft = tube("shaft", [(-0.3, 0, 0), (0.0, 0, 0)], 0.011, p["oak_fresh"], segments=10)
    binding = tube("binding", [(-0.06, 0, 0), (-0.005, 0, 0)], 0.014, p["cord"], segments=10)
    head.location = (0.025, 0, 0)
    nofit(shaft)
    group([shaft, binding, head], loc=(0.0, 0.04, 0.0), rot=(0, 0, 0))
    for k in range(2):
        loose = trapeze(10 + k, 2.2)
        place(loose, (-0.03 + k * 0.08, -0.06 - 0.01 * k, 0), (0, 0, 70 + 40 * k))


# ------------------------------------------------------------------ hides, cord


def hide_sheet(p, w=0.5, d=0.36, seed=0, mat=None, sag=0.02):
    """A hide: an irregular sheet with legs, slightly wavy."""
    rng = random.Random(seed)
    outline = []
    n = 28
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.08 * math.sin(4 * a + 0.5) + rng.uniform(-0.04, 0.04)
        outline.append((w / 2 * r * math.cos(a), d / 2 * r * math.sin(a)))
    sheet = prism("hide", outline, 0.008, mat or p["hide"])
    for v in sheet.data.vertices:
        v.co.z += sag * math.sin(v.co.x * 9 + seed) * math.cos(v.co.y * 7)
    return sheet


@scene("hide_scraping", frame={"azimuth": -15, "elevation": 30})
def _hide_scraping(p):
    # A hide stretched on a wooden frame, laced to it, and a flint end scraper.
    w, h = 0.6, 0.5
    for x in (-w / 2, w / 2):
        tube("upright", [(x, 0, -0.05), (x, 0, h + 0.05)], 0.016, p["oak"], segments=10)
    for z in (0.0, h):
        tube("bar", [(-w / 2 - 0.05, 0, z), (w / 2 + 0.05, 0, z)], 0.014, p["oak"], segments=10)
    hide = hide_sheet(p, w - 0.12, h - 0.1, seed=3, sag=0.006)
    place(hide, (0, 0, h / 2), (90, 0, 0))
    rng = random.Random(1)
    for k in range(8):
        a = 2 * math.pi * k / 8
        x0, z0 = (w - 0.12) / 2 * math.cos(a), h / 2 + (h - 0.1) / 2 * math.sin(a)
        x1 = max(min(x0 * 1.35, w / 2), -w / 2)
        z1 = 0.0 if z0 < h / 2 - 0.1 else (h if z0 > h / 2 + 0.1 else z0)
        if abs(math.cos(a)) > 0.5:
            x1 = math.copysign(w / 2, x0)
            z1 = z0
        tube("lace", [(x0, -0.004, z0), (x1, -0.004 + rng.uniform(-0.003, 0.003), z1)], 0.003, p["cord"], segments=5)
    scraper = lens("scraper", ellipse(0.03, 0.022, 20), 0.014, p["flint"], rings=3, seed=2)
    place(scraper, (0.08, -0.025, 0.22), (90, 0, 20))


def wrap_torso(p, thick=False):
    """A hide wrap on a wooden stand: a torso-shaped wrap, shoulder flaps, a belt; thick: a cape over it."""
    parts = [
        tube("pole", [(0, 0, -0.35), (0, 0, 0.62)], 0.014, p["oak"], segments=10),
        tube("bar", [(-0.22, 0, 0.47), (0.22, 0, 0.47)], 0.012, p["oak"], segments=10),
    ]
    profile = [(0.14, -0.05), (0.13, 0.12), (0.15, 0.28), (0.16, 0.38), (0.14, 0.45), (0.09, 0.49), (0.05, 0.5)]
    body = vessel("wrap", profile, p["hide"], wall=0.012, segments=40)
    body.scale = (1, 0.7, 1)
    parts.append(body)
    for side in (-1, 1):
        flap = blob("flap", 0.075, p["hide"], seed=3 + side, squash=(1.0, 0.9, 0.3), rough=0.05)
        place(flap, (side * 0.15, 0, 0.42), (0, side * 40, 0))
        parts.append(flap)
    parts.append(
        place(
            tube("belt", arc_points(0.131, 0, 360, 40, z=0.13), 0.011, p["cord"], segments=6, caps=False),
            scale=(1, 0.72, 1),
        )
    )
    for k in range(4):
        z = 0.4 - k * 0.06
        parts.append(tube("lace", [(-0.02, -0.112, z), (0.02, -0.112, z - 0.03)], 0.004, p["cord"], segments=5))
    if thick:
        cape = vessel(
            "cape",
            [(0.175, 0.22), (0.17, 0.33), (0.155, 0.43), (0.1, 0.5), (0.06, 0.52)],
            p["hide_dark"],
            wall=0.02,
            segments=40,
        )
        cape.scale = (1, 0.76, 1)
        parts.append(cape)
        skirt = vessel("skirt", [(0.17, -0.08), (0.15, 0.08)], p["hide_dark"], wall=0.02, segments=40)
        skirt.scale = (1, 0.74, 1)
        parts.append(skirt)
    return parts


@scene("hide_wraps", frame={"azimuth": -25, "elevation": 12})
def _hide_wraps(p):
    # A hide wrap on its stand, tied with a thong.
    parts = wrap_torso(p)
    nofit(parts[0])


@scene("thick_hide_wraps", frame={"azimuth": 35, "elevation": 14})
def _thick_hide_wraps(p):
    # A wrap of thick hides in overlapping layers, fur at the collar, cross-laced in front, an arrow stopped in it.
    parts = wrap_torso(p, thick=True)
    nofit(parts[0])
    fur = material("fur_collar", (150, 118, 82), (70, 52, 36), kind="voronoi", scale=60, rough=1.0, bump=0.9)
    collar = tube("collar", arc_points(0.13, 0, 360, 40, z=0.49), 0.035, fur, segments=10, caps=False)
    collar.scale = (1, 0.78, 1)
    for k in range(3):
        band = vessel(
            "layer",
            [(0.165 + 0.012 * k, 0.02 + 0.11 * k), (0.158 + 0.012 * k, 0.1 + 0.11 * k)],
            p["hide_dark"] if k % 2 else p["hide"],
            wall=0.012,
            segments=40,
        )
        band.scale = (1, 0.76, 1)
    lace_mat = material("lace", (226, 210, 170), kind="flat", rough=0.8)
    for k in range(5):
        z = 0.42 - k * 0.07
        tube("x_lace", [(-0.035, -0.135, z), (0.035, -0.135, z - 0.06)], 0.005, lace_mat, segments=5)
        tube("x_lace", [(0.035, -0.135, z), (-0.035, -0.135, z - 0.06)], 0.005, lace_mat, segments=5)
    head = triangle_point(p, 0.05, 0.02, seed=3)
    arrow_parts = arrow(p, head, length=0.4)
    nofit(*[o for o in arrow_parts if o.name.startswith(("shaft", "vane"))])
    group(arrow_parts, loc=(0.06, -0.12, 0.3), rot=(0, -15, 120))


def bark_bag(p, w=0.24, d=0.13, h=0.3, seed=0):
    """A folded birch-bark bag: white bark with dark lenticels, a squarish mouth, slightly crushed."""
    birch = material(
        "birch_white", (236, 230, 214), (52, 40, 34), kind="streaks", axis="Z", scale=22, rough=0.75, bump=0.3
    )
    rng = random.Random(seed)
    n, m = 40, 10
    verts, faces = [], []
    for i in range(m + 1):
        t = i / m
        z = h * t
        bulge = 1.0 + 0.12 * math.sin(math.pi * t * 0.9) - 0.06 * t
        for k in range(n):
            a = 2 * math.pi * k / n
            c, s = math.cos(a), math.sin(a)
            x = w / 2 * math.copysign(abs(c) ** 0.45, c) * bulge
            y = d / 2 * math.copysign(abs(s) ** 0.45, s) * bulge * (0.82 + 0.18 * (1 - t))
            dent = noise.noise(Vector((x * 9 + seed, y * 9, z * 9))) * 0.012
            verts.append((x + dent * c, y + dent * s, z + (rng.uniform(-0.004, 0.004) if i == m else 0)))
    for i in range(m):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(reversed(range(n))))
    bag = mesh_object("bag", verts, faces, birch, smooth=True)
    solid = bag.modifiers.new("solid", "SOLIDIFY")
    solid.thickness = 0.006
    parts = [bag]
    # the stitched side seam: a cord zigzag down one corner
    seam = []
    for j in range(15):
        z = 0.02 + (h - 0.04) * j / 14
        seam.append((w / 2 * 1.06 + (0.008 if j % 2 else -0.012), -d * 0.3 + (0.03 if j % 2 else 0.0), z))
    parts.append(tube("seam", seam, 0.0045, p["cord"], segments=6))
    # a rim band of bast and a cord handle
    rim = [
        (
            w / 2 * 1.02 * math.copysign(abs(math.cos(a)) ** 0.45, math.cos(a)),
            d / 2 * 0.86 * math.copysign(abs(math.sin(a)) ** 0.45, math.sin(a)),
            h - 0.012,
        )
        for a in [2 * math.pi * k / 48 for k in range(49)]
    ]
    parts.append(tube("rim", rim, 0.008, p["hide_dark"], segments=6, caps=False))
    handle = [
        (w * 0.42 * math.cos(math.radians(a)), 0, h + 0.13 * math.sin(math.radians(a))) for a in range(0, 181, 12)
    ]
    parts.append(tube("handle", handle, 0.007, p["cord"], segments=6))
    return parts


@scene("bark_bags", frame={"azimuth": -28, "elevation": 22})
def _bark_bags(p):
    # A folded birch-bark bag: white bark with dark lenticels, a stitched side seam, a cord handle; a coil of
    # bast cord beside it.
    bark_bag(p)
    for k in range(5):
        coil = tube("coil", arc_points(0.08 - k * 0.011, 0, 360, 32, z=0.012), 0.009, p["cord"], segments=6, caps=False)
        place(coil, (0.2, -0.12, 0.009 * (k % 2)))


# ------------------------------------------------------------------ food


def bowl_contents(radius, height, mat, name="contents"):
    obj = lathe(name, [(0, height), (radius, height)], mat, segments=40)
    return obj


@scene("wild_apples", frame={"azimuth": -20, "elevation": 42})
def _wild_apples(p):
    # A bark basket of crab apples, hazelnuts and berries from the forest edge.
    vessel("basket", [(0.0, 0.0), (0.14, 0.0), (0.17, 0.03), (0.19, 0.1), (0.2, 0.11)], p["birch_bark"], wall=0.006)
    rng = random.Random(2)
    for k in range(16):
        r = 0.15 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        apple = blob("apple", 0.032, p["apple"], seed=k, squash=(1, 1, 0.85), rough=0.04, subdiv=3)
        place(apple, (r * math.cos(a), r * math.sin(a), 0.1 + rng.uniform(0, 0.03)))
    for k in range(8):
        nut = blob("hazel", 0.016, p["hazel"], seed=50 + k, squash=(1, 1, 1.2), rough=0.05, subdiv=2)
        place(nut, (0.22 + rng.uniform(-0.05, 0.05), -0.12 + rng.uniform(-0.05, 0.05), 0.016))
    for k in range(14):
        berry = blob("berry", 0.009, p["berry"], seed=80 + k, rough=0.02, subdiv=2)
        place(berry, (-0.2 + rng.uniform(-0.05, 0.05), -0.14 + rng.uniform(-0.04, 0.04), 0.009))
    for k in range(3):
        leaf = lens("leaf", ellipse(0.05, 0.022, 20), 0.004, p["leaf"], rings=2, ridge=(0.9, 0.05), seed=k)
        place(leaf, (0.08 + 0.05 * k, 0.12, 0.15), (10, -20, 40 * k))


@scene("dairying", frame={"azimuth": -20, "elevation": 48, "roll": -18})
def _dairying(p):
    # A bowl of milk and a pierced sieve vessel for curds.
    kumpf(p, 0.12, rim=125)
    cylinder("milk", 0.106, 0.004, p["milk"], loc=(0, 0, 0.165), segments=40)
    sieve = vessel(
        "sieve", [(0.0, 0.0), (0.04, 0.0), (0.07, 0.04), (0.08, 0.1), (0.075, 0.12)], p["clay_fired"], wall=0.006
    )
    place(sieve, (0.2, -0.08, 0))
    for row in range(3):
        for k in range(10):
            a = math.radians(-100 + k * 18 + row * 9)
            z = 0.03 + row * 0.03
            r = 0.055 + row * 0.01 + 0.004
            hole = blob("hole", 0.0045, p["dark"], seed=row * 10 + k, rough=0.0, subdiv=1)
            place(hole, (0.2 + r * math.cos(a), -0.08 + r * math.sin(a), z))


@scene("manured_plots", frame={"azimuth": -25, "elevation": 38})
def _manured_plots(p):
    # A cut block of a long-lived plot: dark manured soil, rows of emmer, a heap of dung.
    w, d, h = 0.9, 0.7, 0.18
    ground_block("plot", (w, d, h), material("manured", (60, 44, 30), (88, 66, 44), scale=12, rough=1, bump=0.7))
    rng = random.Random(4)
    for row in range(4):
        y = -0.25 + row * 0.15
        ridge = tube("ridge", [(-0.42, y, 0.0), (0.42, y, 0.0)], 0.03, p["soil"], segments=10)
        ridge.scale = (1, 1, 0.5)
        for k in range(6):
            x = -0.36 + k * 0.14 + rng.uniform(-0.02, 0.02)
            for e in range(2):
                parts = ear(p, length=0.06, seed=row * 20 + k * 2 + e, stem=0.18, mat=p["emmer_green"], awns=False)
                for o in parts:
                    if o.name.startswith("spikelet"):
                        o.data.materials[0] = p["emmer_green"]
                group(parts, loc=(x + e * 0.02, y, 0.2), rot=(rng.uniform(-8, 8), rng.uniform(-8, 8), 0))
    heap = blob(
        "dung",
        0.12,
        material("dung", (52, 38, 26), (76, 58, 38), scale=14, rough=1, bump=0.8),
        seed=6,
        squash=(1.2, 1, 0.45),
        rough=0.2,
    )
    place(heap, (0.4, -0.32, 0.02))


# --------------------------------------------------------------- carpentry


def log(p, length, radius, axis_points=None, name="log"):
    pts = axis_points or [(-length / 2, 0, 0), (length / 2, 0, 0)]
    obj = tube(name, pts, radius, p["bark"], segments=28)
    ends = []
    for k, end in enumerate((pts[0], pts[-1])):
        direction = Vector(pts[-1]) - Vector(pts[0])
        disc = cylinder("end", radius * 0.97, 0.004, p["oak_fresh"], segments=28)
        disc.location = Vector(end) + direction.normalized() * (0.001 if k else -0.004)
        disc.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
        ends.append(disc)
    return [obj, *ends]


@scene("wedges_mauls", frame={"azimuth": -30, "elevation": 32})
def _wedges_mauls(p):
    # An oak trunk being split: two wooden wedges driven into the open crack, the maul beside it.
    parts = log(p, 0.8, 0.14)
    crack = box("crack", (0.7, 0.035, 0.16), p["dark"], loc=(0, 0, 0.09))
    boolean(parts[0], crack)
    for x in (-0.18, 0.14):
        wedge = prism("wedge", [(-0.05, 0.0), (0.05, 0.0), (0.012, -0.2), (-0.012, -0.2)], 0.09, p["oak_fresh"])
        place(wedge, (x, 0, 0.3), (90, 0, 0))
    head = tube("maul", [(0, 0, 0), (0, 0, 0.22)], 0.07, p["oak_dark"], segments=20)
    handle = tube("maul_handle", [(0, 0, 0.11), (0.42, 0, 0.11)], 0.022, p["oak"], segments=10)
    group([head, handle], loc=(-0.15, -0.32, -0.07), rot=(0, 90, -25))


@scene("split_planks", frame={"azimuth": -40, "elevation": 30})
def _split_planks(p):
    # An oak trunk split radially into wedge-shaped planks, seen from its end, two planks pulled out.
    r, length, n = 0.2, 0.5, 8

    def segment(k, size):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        outline = [(0.0, 0.0)] + [
            (r * math.cos(a0 + (a1 - a0) * i / 6), r * math.sin(a0 + (a1 - a0) * i / 6)) for i in range(7)
        ]
        return prism("segment", outline, size, p["oak_fresh"]), (a0 + a1) / 2

    for k in range(n):
        if k in (1, 2):
            continue
        wedge, mid = segment(k, length)
        place(wedge, (0.012 * math.cos(mid), 0, 0.012 * math.sin(mid) + r), (90, 0, 0))
    ring = tube("bark", arc_points(r * 1.01, -180, 0, 40), 0.014, p["bark"], segments=6, caps=False)
    place(ring, (0, 0, r), (90, 0, 0), (1, 1, 1))
    ring.location.y = length / 2 - 0.001
    del ring
    for k in range(2):
        plank, _ = segment(1, length * 1.3)
        plank.rotation_euler = (math.radians(-90 + 20 * k), 0, math.radians(-80))
        plank.location = (0.36, -0.12 + 0.14 * k, 0.03 + 0.06 * k)


@scene("tusk_tenon", frame={"azimuth": -35, "elevation": 30})
def _tusk_tenon(p):
    # A tusk-tenon joint: a beam's tenon through a mortise in a post, locked by a peg.
    post = box("post", (0.16, 0.16, 0.7), p["oak"], loc=(0, 0, 0.35), bevel=0.008)
    mortise = box("mortise", (0.3, 0.06, 0.1), p["dark"], loc=(0, 0, 0.45))
    boolean(post, mortise)
    box("beam", (0.5, 0.14, 0.14), p["oak"], loc=(-0.33, 0, 0.45), bevel=0.008)
    box("tenon", (0.3, 0.055, 0.095), p["oak"], loc=(0.0, 0, 0.45))
    peg = prism("tusk", [(-0.012, 0.0), (0.012, 0.0), (0.02, 0.2), (-0.02, 0.2)], 0.035, p["oak_fresh"])
    place(peg, (0.12, 0, 0.32), (90, 0, 0))
    peg.rotation_euler = (0, 0, 0)
    peg.location = (0.12, 0, 0.36)
    place(peg, (0.12, 0.0, 0.36), (90, 0, 90))


@scene("fire_hollowed", frame={"azimuth": -25, "elevation": 45, "roll": -25})
def _fire_hollowed(p):
    # An oak log being hollowed into a dugout: charred inside, embers and flames along the hollow.
    parts = log(p, 1.0, 0.13)
    hollow = blob("hollow", 0.4, p["charcoal"], seed=1, squash=(1.0, 0.24, 0.3), rough=0.02)
    place(hollow, (0, 0, 0.13))
    boolean(parts[0], hollow)
    inner = blob("char", 0.395, p["charcoal"], seed=1, squash=(1.0, 0.235, 0.295), rough=0.02)
    cut(inner, [((0, 0, 0.0), (0, 0, 1))])
    place(inner, (0, 0, 0.13))
    for k in range(3):
        ember = blob("ember", 0.045, p["ember"], seed=k, squash=(1.4, 1, 0.6), rough=0.3)
        place(ember, (-0.22 + k * 0.22, 0, 0.03))
        group(flame(p, 0.2 + 0.06 * (k % 2), seed=k), loc=(-0.22 + k * 0.22, 0.0, 0.03))


@scene("wattle_daub", frame={"azimuth": -25, "elevation": 15})
def _wattle_daub(p):
    # A wall panel: stakes, rods woven between them, the right half daubed with clay.
    stakes = [-0.32 + 0.16 * k for k in range(5)]
    for _k, x in enumerate(stakes):
        tube("stake", [(x, 0, -0.05), (x, 0, 0.6)], 0.018, p["oak"], segments=10)
    for row in range(10):
        z = 0.02 + row * 0.055
        pts = []
        for i in range(41):
            x = -0.36 + 0.72 * i / 40
            phase = (x + 0.32) / 0.16 * math.pi + row * math.pi
            pts.append((x, 0.022 * math.cos(phase), z))
        tube("rod", pts, 0.012, p["oak_dark"] if row % 2 else p["oak"], segments=8)
    daub = blob("daub", 0.4, p["daub"], seed=3, squash=(0.5, 0.12, 0.9), rough=0.05)
    place(daub, (0.2, 0.0, 0.29))
    cut(
        daub,
        [
            ((-0.04 - 0.2, 0, 0), (-1, 0, 0)),
            ((0, 0, 0.6 - 0.29), (0, 0, 1)),
            ((0, 0, -0.29), (0, 0, -1)),
            ((0.17, 0, 0), (1, 0, 0)),
        ],
    )
    lump = blob("lump", 0.06, p["daub"], seed=5, squash=(1, 0.6, 0.8), rough=0.2)
    place(lump, (-0.02, -0.04, 0.38))


@scene("timber_builders", frame={"azimuth": -35, "elevation": 22})
def _timber_builders(p):
    # A timber frame going up, thick fresh oak: posts, tie beams, rafters, an adze driven into a beam.
    for x in (-0.3, 0.3):
        for y in (-0.14, 0.14):
            tube("post", [(x, y, 0), (x, y, 0.55)], 0.05, p["oak_fresh"], segments=14)
    for y in (-0.14, 0.14):
        tube("tie", [(-0.38, y, 0.57), (0.38, y, 0.57)], 0.045, p["oak_fresh"], segments=14)
    for x in (-0.3, 0.0, 0.3):
        tube("rafter", [(x, -0.3, 0.5), (x, 0.0, 0.85), (x, 0.3, 0.5)], 0.032, p["oak"], segments=12)
    tube("ridge", [(-0.42, 0, 0.85), (0.42, 0, 0.85)], 0.035, p["oak"], segments=12)
    adze = hafted_adze(p, thick=1.4)
    group(adze, loc=(0.08, -0.18, 0.62), rot=(-120, 0, 0), scale=0.85)


# ----------------------------------------------------------- walls and houses


@scene("baffled_gates", frame={"azimuth": -10, "elevation": 58})
def _baffled_gates(p):
    # Two palisade ends overlapping with a passage between them: an enemy must turn to come in.
    w = 0.07
    ground_block("ground", (1.0, 0.8, 0.06), p["grass"])
    left = [(-0.45 + k * w, -0.1) for k in range(10)] + [(0.2, -0.1 + w * k) for k in range(1, 3)]
    right = [(0.45 - k * w, 0.1) for k in range(10)] + [(-0.2, 0.1 - w * k) for k in range(1, 3)]
    posts_row(p, left, 0.34, 0.036, seed=1)
    posts_row(p, right, 0.34, 0.036, seed=2)
    pts = [(0.42, -0.38, 0.003), (0.31, -0.05, 0.003), (0.0, 0.0, 0.003), (-0.31, 0.05, 0.003), (-0.42, 0.38, 0.003)]
    path = tube("path", pts, 0.06, material("path", (150, 120, 84), (120, 92, 64), scale=10), segments=8)
    path.scale = (1, 1, 0.05)


@scene("bowmen_door", frame={"azimuth": -18, "elevation": 10})
def _bowmen_door(p):
    # Close on a longhouse doorway: a large pale bow and a quiver of arrows lean across the dark opening.
    wall = box("wall", (0.9, 0.08, 0.7), p["daub"], loc=(0.0, 0, 0.35))
    door = box("door", (0.3, 0.2, 0.5), p["dark"], loc=(0.0, 0, 0.25))
    boolean(wall, door)
    box("void", (0.3, 0.01, 0.5), p["dark"], loc=(0.0, 0.03, 0.25))
    nofit(wall)
    for x in (-0.17, 0.17):
        cylinder("jamb", 0.04, 0.6, p["oak_dark"], loc=(x, -0.04, 0))
    tube("lintel", [(-0.24, -0.05, 0.56), (0.24, -0.05, 0.56)], 0.04, p["oak_dark"], segments=10)
    bow = [(-0.12 + 0.3 * t + 0.07 * math.sin(math.pi * t), -0.14, 0.03 + 0.6 * t) for t in [i / 16 for i in range(17)]]
    tube("bow", bow, [0.014 + 0.01 * math.sin(math.pi * i / 16) for i in range(17)], p["oak_fresh"], segments=8)
    tube("string", [bow[0], bow[-1]], 0.0035, material("string", (236, 226, 200), kind="flat"), segments=4)
    quiver = vessel("quiver", [(0.0, 0.0), (0.055, 0.0), (0.06, 0.36)], p["hide"], wall=0.004)
    place(quiver, (0.1, -0.17, 0.0), (0, 14, 0))
    for k in range(4):
        top = (0.1 + 0.1 + 0.014 * (k - 1.5), -0.17, 0.5)
        tube("arrow", [(0.1 + 0.05 + 0.012 * (k - 1.5), -0.17, 0.25), top], 0.005, p["oak_fresh"], segments=6)
        vane = prism("vane", [(0, 0), (0.08, 0), (0.07, 0.018), (0.01, 0.022)], 0.001, p["feather"])
        place(vane, (top[0] - 0.01, top[1], top[2] - 0.07), (0, -70, 30 * k))


@scene("extended_households", frame={"azimuth": -18, "elevation": 8, "lens": 80, "crop_bottom": 0.45})
def _extended_households(_p):
    # Three generations of one longhouse: an elder, a man and a woman side by side (a household that raised the
    # next one), seen close as people rather than as a model landscape.
    actor("units/neolithic/lbk/elder_male.xml", (-1.15, 0.5, 0), heading=14)
    actor("units/neolithic/lbk/unarmed_male.xml", (0.0, 0.0, 0), heading=0)
    actor("units/neolithic/lbk/woman.xml", (1.1, 0.45, 0), heading=-14, prefer=("lbk_dress_01",))


@scene("wives", frame={"azimuth": -18, "elevation": 30, "roll": -14})
def _wives(p):
    # Two pots of two village styles, side by side, joined by a Spondylus necklace: women brought their
    # potting to their husbands' households.
    group(kumpf(p, 0.13), loc=(-0.15, 0.03, 0))
    foreign = kumpf(p, 0.12, mat=p["clay_fired"], bands=False, name="foreign")
    dot = material("notenkopf", (40, 28, 20), kind="flat", rough=0.9)
    for row in range(2):
        for k in range(18):
            a = 2 * math.pi * k / 18
            z = 0.12 * (0.95 + 0.25 * row)
            r = math.sqrt(max(0.12**2 - (z - 0.12) ** 2, 0)) * 1.01
            pit = blob("dot", 0.008, dot, seed=k, squash=(1, 1, 1), rough=0.0, subdiv=1)
            place(pit, (r * math.cos(a), r * math.sin(a), z))
            foreign.append(pit)
    group(foreign, loc=(0.15, -0.02, 0))
    rng = random.Random(4)
    pts = [
        (-0.15 + 0.3 * t, -0.11 - 0.05 * math.sin(math.pi * t), 0.24 - 0.13 * math.sin(math.pi * t))
        for t in [i / 15 for i in range(16)]
    ]
    tube("string", pts, 0.0025, p["cord"], segments=5)
    for k, pt in enumerate(pts[1:-1]):
        bead = cylinder("bead", 0.013, 0.012, p["spondylus_white"] if k % 3 else p["spondylus"], segments=12)
        place(bead, pt, (rng.uniform(-10, 10), 90, 0))


@scene("boundary_pots", frame={"azimuth": -20, "elevation": 34, "roll": -10})
def _boundary_pots(p):
    # A Linear Pottery bowl and a Limburg bowl on either side of a line of boundary stakes.
    group(kumpf(p, 0.11), loc=(-0.2, 0.0, 0))
    limburg = vessel(
        "limburg", [(0.0, 0.0), (0.05, 0.002), (0.11, 0.05), (0.13, 0.1), (0.125, 0.16)], p["clay_fired"], wall=0.012
    )
    place(limburg, (0.22, 0.0, 0))
    chevron = material("incision", (226, 208, 170), kind="flat", rough=0.9)
    for row in range(2):
        pts = []
        for k in range(49):
            a = 2 * math.pi * k / 48
            z = 0.11 + row * 0.03 + (0.012 if k % 2 else -0.012)
            pts.append((0.22 + 0.131 * math.cos(a), 0.131 * math.sin(a), z))
        tube("chevron", pts, 0.0028, chevron, segments=5, caps=False)
    for k in range(4):
        cylinder("stake", 0.012, 0.32, p["oak"], loc=(0.01, 0.25 - k * 0.12, -0.02), segments=8)
        cylinder("stake_tip", 0.012, 0.02, p["oak"], loc=(0.01, 0.25 - k * 0.12, 0.3), top=0.002, segments=8)


# -------------------------------------------------------------- the dead, rites


def skull(p, scale=1.0):
    cranium = blob("skull", 0.09 * scale, p["bone"], seed=2, squash=(0.8, 1.0, 0.85), rough=0.03)
    for side in (-1, 1):
        orbit = blob("orbit", 0.022 * scale, p["dark"], seed=3, squash=(1, 0.6, 0.8), rough=0.0, subdiv=2)
        place(orbit, (side * 0.03 * scale, -0.07 * scale, -0.0 * scale))
        boolean(cranium, orbit)
        socket = blob("socket", 0.02 * scale, p["dark"], seed=3, squash=(1, 0.3, 0.8), rough=0.0, subdiv=2)
        place(socket, (side * 0.03 * scale, -0.06 * scale, 0))
    jaw = blob("jaw", 0.05 * scale, p["bone"], seed=4, squash=(0.9, 0.9, 0.5), rough=0.03)
    place(jaw, (0, -0.045 * scale, -0.06 * scale))
    nose = blob("nose", 0.012 * scale, p["dark"], seed=5, squash=(0.7, 0.5, 1.2), rough=0.0, subdiv=2)
    place(nose, (0, -0.075 * scale, -0.03 * scale))
    return [cranium, jaw, nose]


@scene("burial_houses", frame={"azimuth": -20, "elevation": 50})
def _burial_houses(p):
    # A grave dug beside the wall of a longhouse: a crouched burial lying on its side, a bowl at the head.
    nofit(ground_block("ground", (1.0, 0.8, 0.06), p["grass"]))
    grave = blob("grave", 0.36, p["fill"], seed=1, squash=(1.0, 0.62, 0.05), rough=0.02)
    place(grave, (0.0, -0.08, 0.001))
    group(skull(p, 0.75), loc=(-0.22, -0.02, 0.05), rot=(-80, 0, -70))
    spine = [(-0.16, -0.04, 0.02), (-0.06, -0.07, 0.02), (0.04, -0.06, 0.02)]
    tube("spine", spine, 0.014, p["bone"], segments=8)
    for k in range(4):
        rib = tube(
            "rib",
            arc_points(0.04, 200, 340, 6, z=0.02, centre=(-0.12 + 0.035 * k, -0.065)),
            0.006,
            p["bone"],
            segments=6,
        )
        del rib
    tube("thigh", [(0.04, -0.06, 0.02), (0.0, -0.2, 0.02)], 0.014, p["bone"], segments=8)
    tube("shin", [(0.0, -0.2, 0.02), (0.13, -0.24, 0.02)], 0.012, p["bone"], segments=8)
    tube("arm", [(-0.12, -0.08, 0.025), (-0.08, -0.17, 0.025), (-0.02, -0.18, 0.025)], 0.01, p["bone"], segments=8)
    group(kumpf(p, 0.055), loc=(-0.28, -0.17, 0.005))
    house = longhouse(p, 1.2, 0.34)
    group(house, loc=(0.0, 0.42, 0))
    nofit(*house)


@scene("grave_goods", frame={"azimuth": -15, "elevation": 60})
def _grave_goods(p):
    # Goods laid in an old man's grave, cut in the pale loess: a heavy adze, a bowl, Spondylus beads and
    # buckle, red ochre.
    ground_block("ground", (0.78, 0.6, 0.05), p["loess_flat"])
    grave = blob("grave", 0.3, p["fill"], seed=1, squash=(1.0, 0.7, 0.05), rough=0.02)
    place(grave, (0, 0, 0.0))
    blade = adze_blade(p, 0.22, 0.07, 0.05, seed=3)
    place(blade, (-0.09, 0.07, 0.02), (0, 0, 15))
    group(kumpf(p, 0.08), loc=(0.15, 0.07, 0.005))
    for k in range(9):
        bead = cylinder("bead", 0.015, 0.013, p["spondylus_white"], segments=12)
        a = math.radians(200 + k * 17)
        place(bead, (0.0 + 0.12 * math.cos(a), -0.02 + 0.08 * math.sin(a), 0.025), (0, 90, math.degrees(a)))
    buckle = tube("buckle", arc_points(0.035, 0, 360, 24), 0.012, p["spondylus_white"], segments=8, caps=False)
    place(buckle, (0.17, -0.1, 0.02), (0, 0, 0), (1.3, 1, 0.8))
    ochre = blob("ochre", 0.09, p["ochre"], seed=2, squash=(1, 0.8, 0.06), rough=0.4)
    place(ochre, (-0.17, -0.1, 0.012))


@scene("status_by_age", frame={"azimuth": -10, "elevation": 62, "roll": -30})
def _status_by_age(p):
    # Three Spondylus necklaces, each larger and richer than the last: the older, the richer the grave.
    for n_k, (x, radius, beads, buckle) in enumerate(
        [(-0.27, 0.05, 9, False), (-0.07, 0.075, 15, False), (0.21, 0.11, 24, True)]
    ):
        for k in range(beads):
            a = math.radians(90 + 360 * (k + 0.5) / beads)
            mat = p["spondylus"] if (k + n_k) % 4 == 0 else p["spondylus_white"]
            bead = cylinder("bead", 0.014 + 0.003 * n_k, 0.014, mat, segments=12)
            place(bead, (x + radius * math.cos(a), radius * 1.2 * math.sin(a), 0.0), (0, 90, math.degrees(a) + 90))
        if buckle:
            v = prism(
                "buckle",
                [(-0.045, 0.02), (0.0, -0.04), (0.045, 0.02), (0.03, 0.03), (0.0, -0.012), (-0.03, 0.03)][::-1],
                0.012,
                p["spondylus_white"],
            )
            place(v, (x, -radius * 1.2 - 0.01, 0.006))


@scene("red_ochre", frame={"azimuth": -20, "elevation": 55, "roll": -15})
def _red_ochre(p):
    # Lumps of red ochre, the powder ground from them on a stone, and a stained bone spatula.
    slab = blob("slab", 0.22, p["sandstone"], seed=4, squash=(1, 0.8, 0.15), rough=0.05)
    cut(slab, [((0, 0, 0.015), (0, 0, 1))])
    powder = blob("powder", 0.09, p["ochre"], seed=1, squash=(1.2, 1, 0.3), rough=0.25)
    place(powder, (0.02, 0.02, 0.02))
    for k in range(4):
        lump = knapped_stone("lump", 0.05, p["ochre"], seed=k, squash=(1.2, 1, 0.8), cuts=6)
        place(lump, (-0.24 + 0.08 * k, -0.2 + 0.03 * (k % 2), 0.0))
    spatula = tube("spatula", [(0.1, -0.12, 0.03), (0.3, -0.05, 0.03)], [0.012, 0.008], p["bone"], segments=8)
    spatula.scale = (1, 1, 0.5)


@scene("broken_figurines", frame={"azimuth": -15, "elevation": 25})
def _broken_figurines(p):
    # A clay figurine broken at the neck: a body with arm stubs and incised lines, the head lying beside it.
    body = lathe(
        "figure",
        [
            (0.0, 0.0),
            (0.075, 0.0),
            (0.08, 0.04),
            (0.06, 0.1),
            (0.05, 0.15),
            (0.07, 0.2),
            (0.05, 0.225),
            (0.025, 0.235),
            (0.0, 0.235),
        ],
        p["clay_fired"],
        segments=40,
    )
    body.scale = (1, 0.55, 1)
    for side in (-1, 1):
        tube("arm", [(side * 0.05, 0, 0.2), (side * 0.11, -0.012, 0.175)], [0.022, 0.015], p["clay_fired"], segments=12)
    neck = cylinder("break", 0.022, 0.012, p["clay"], loc=(0, 0, 0.232), segments=16)
    del neck
    mark = material("incision", (60, 40, 28), kind="flat", rough=0.9)
    for side in (-1, 1):
        tube("v", [(side * 0.045, -0.034, 0.2), (0.0, -0.03, 0.15)], 0.0028, mark, segments=5)
        tube("v2", [(side * 0.05, -0.044, 0.08), (side * 0.03, -0.042, 0.02)], 0.0028, mark, segments=5)
    tube(
        "belt",
        [
            (0.05 * math.cos(a), -0.03 * abs(math.sin(a)) - 0.0, 0.11)
            for a in [math.pi + math.pi * i / 12 for i in range(13)]
        ],
        0.0028,
        mark,
        segments=5,
    )
    head = blob("head", 0.05, p["clay_fired"], seed=2, squash=(0.9, 0.75, 1.05), rough=0.03)
    cut(head, [((0, 0, -0.035), (0, 0, -1))], cap=p["clay"])
    for side in (-1, 1):
        eye = tube("eye", [(-0.013, 0, 0), (0.013, 0, 0)], 0.004, mark, segments=5)
        eye.parent = head
        eye.location = (side * 0.018, -0.036, 0.01)
        eye.rotation_euler = (0, 0, math.radians(side * 12))
    nose = blob("nose", 0.012, p["clay_fired"], seed=3, squash=(0.6, 0.8, 1.6), rough=0.0, subdiv=2)
    nose.parent = head
    nose.location = (0, -0.04, -0.006)
    place(head, (0.16, -0.08, 0.035), (-75, 0, 25))


@scene("raiding_parties", frame={"azimuth": -10, "elevation": 35})
def _raiding_parties(p):
    # A bow, arrows and a burning torch: the raids of the late phase.
    bow = [(-0.45 + 0.9 * t, 0.1 * math.sin(math.pi * t), 0.0) for t in [i / 20 for i in range(21)]]
    bow_obj = tube(
        "bow", bow, [0.016 + 0.014 * math.sin(math.pi * i / 20) for i in range(21)], p["oak_fresh"], segments=8
    )
    string = tube("string", [bow[0], bow[-1]], 0.0035, p["cord"], segments=4)
    group([bow_obj, string], loc=(0, 0.02, 0), rot=(0, 0, 40))
    torch = [tube("torch", [(0, 0, -0.2), (0, 0, 0.16)], [0.022, 0.03], p["oak_dark"], segments=10)]
    head = blob("torch_head", 0.055, p["charcoal"], seed=1, squash=(1, 1, 1.5), rough=0.2)
    place(head, (0, 0, 0.18))
    fire = flame(p, 0.24)
    for o in fire:
        o.location.z += 0.2
    group([*torch, head, *fire], loc=(0.12, 0.12, 0.2), rot=(0, 25, 0))
    for k in range(3):
        head_k = triangle_point(p, 0.07, 0.03, seed=k)
        parts = arrow(p, head_k, length=0.55)
        for o in parts:
            if o.name.startswith("shaft"):
                o.scale = (1.0, 1.6, 1.6)
        group(parts, loc=(0.25, -0.2 + 0.04 * k, -0.02), rot=(0, 0, -35 + 5 * k))


# ---------------------------------------------------------------- phases


def valley(p, w=1.6, d=1.1):
    ground_block("ground", (w, d, 0.08), p["grass"])
    river = [(-w / 2, -0.35 + 0.1 * math.sin(t * 5), 0.004) for t in [0]]
    del river
    pts = [(-w / 2 + w * t, -d / 2 + 0.12 + 0.06 * math.sin(t * 7), 0.003) for t in [i / 30 for i in range(31)]]
    water = tube("river", pts, 0.06, p["water"], segments=8)
    water.scale = (1, 1, 0.05)


@scene("phase_town", frame={"azimuth": -30, "elevation": 42}, badge="II")
def _phase_town(p):
    # A settlement chamber: farms spread along a stream, each a longhouse.
    valley(p)
    for x, y, r in [(-0.45, 0.28, 10), (0.25, 0.3, -5), (-0.05, -0.02, 0)]:
        group(longhouse(p, 0.7, 0.17, wall=0.1, roof=0.15), loc=(x, y, 0), rot=(0, 0, r + 25))


@scene("phase_city", frame={"azimuth": -25, "elevation": 46}, badge="III")
def _phase_city(p):
    # An agglomeration: many longhouses closed inside a ditch and palisade.
    ground_block("ground", (1.6, 1.4, 0.08), p["grass"])
    ring = tube("ditch", arc_points(0.62, 0, 360, 64, z=0.002), 0.05, p["fill"], segments=8, caps=False)
    ring.scale = (1.15, 0.85, 0.1)
    for k in range(44):
        a = 2 * math.pi * k / 44
        if 0.1 < a < 0.35:
            continue
        x, y = 0.55 * 1.15 * math.cos(a), 0.55 * 0.85 * math.sin(a)
        cylinder("palisade", 0.014, 0.1, p["oak"], loc=(x, y, 0), segments=6)
    rng = random.Random(3)
    for k in range(9):
        x = -0.4 + (k % 3) * 0.38 + rng.uniform(-0.04, 0.04)
        y = -0.25 + (k // 3) * 0.22 + rng.uniform(-0.03, 0.03)
        group(longhouse(p, 0.32, 0.1, wall=0.055, roof=0.09), loc=(x, y, 0), rot=(0, 0, 25 + rng.uniform(-6, 6)))


# ------------------------------------------------------------- herds (game actors)


@scene("mixed_herds", frame={"azimuth": -30, "elevation": 24})
def _mixed_herds(_palette):
    # The village's herd: horned cattle and pigs kept together.
    actor("fauna/neolithic/cow.xml", (0.3, 1.0, 0), heading=110, prefer=("dark_brown",))
    actor("fauna/neolithic/pig.xml", (-1.3, -0.9, 0), heading=60, prefer=("russet",), scale=1.15)
    actor("fauna/neolithic/pig.xml", (1.2, -1.4, 0), heading=150, prefer=("dark",), scale=1.15)


@scene("neighbourhood_herds", frame={"azimuth": -28, "elevation": 22})
def _neighbourhood_herds(p):
    # Each neighbourhood its own herd: a cow on one side of a wattle hurdle, pigs on the other, seen close.
    for x in (-1.6, 0.0, 1.6):
        cylinder("hurdle_post", 0.1, 2.0, p["oak"], loc=(x, 0.0, 0.0), segments=8)
    for z in (0.6, 1.1, 1.6):
        tube("rail", [(-1.8, 0.0, z), (1.8, 0.0, z)], 0.07, p["hazel"], segments=8)
    actor("fauna/neolithic/cow.xml", (-0.4, 1.7, 0), heading=100, prefer=("red_brown",))
    actor("fauna/neolithic/pig.xml", (0.2, -1.2, 0), heading=70, prefer=("russet",), scale=1.2)
    actor("fauna/neolithic/pig.xml", (1.6, -1.8, 0), heading=130, prefer=("dark",), scale=1.2)


# ======================================================================== Yamnaya


def copper_mat():
    return material("copper", (214, 128, 70), (170, 96, 52), scale=12, rough=0.35, bump=0.15, metallic=0.55)


def yamn_pot(p, height=0.3, mat=None, name="yamn_pot"):
    """A Yamnaya pot: egg-shaped with a pointed base, a short rim, rows of comb impressions on the shoulder."""
    h = height
    profile = [
        (0.0, 0.0),
        (h * 0.08, h * 0.02),
        (h * 0.22, h * 0.16),
        (h * 0.31, h * 0.42),
        (h * 0.3, h * 0.66),
        (h * 0.22, h * 0.86),
        (h * 0.19, h * 0.93),
        (h * 0.215, h),
    ]
    parts = [vessel(name, profile, mat or p["clay_dark"], wall=h * 0.03)]
    mark = material("comb", (36, 26, 20), kind="flat", rough=0.9)
    for row in range(3):
        z = h * (0.7 + 0.06 * row)
        r = h * (0.3 - 0.035 * row) * 1.0
        for k in range(30):
            a = 2 * math.pi * k / 30 + row * 0.1
            dash = blob("comb", h * 0.012, mark, seed=k, squash=(0.5, 1.0, 2.0), rough=0.0, subdiv=1)
            place(dash, (r * math.cos(a), r * math.sin(a), z), (0, 0, math.degrees(a)))
            parts.append(dash)
    return parts


def plank_wheel(p, radius=0.4, thickness=0.06, seed=0):
    """A solid wheel of three planks held by dowels, thick at the nave; faces along Y."""
    wood = material("oak_wheel", (168, 124, 80), (122, 86, 52), kind="wood", scale=3, rough=0.75, bump=0.3)
    parts = []
    edges = [-1.0, -0.3, 0.3, 1.0]
    rng = random.Random(seed)
    for k in range(3):
        x0, x1 = edges[k] * radius, edges[k + 1] * radius
        plank = box("plank", (x1 - x0 - 0.006, thickness, 2 * radius + 0.02), wood, loc=((x0 + x1) / 2, 0, 0))
        disc = cylinder("cut", radius, thickness * 3, wood, loc=(0, -thickness * 1.5, 0), rot=(-90, 0, 0), segments=48)
        boolean(plank, disc, "INTERSECT")
        parts += [plank, disc]
        if k < 2:
            for z in (-0.5, 0.0, 0.5):
                peg = cylinder("dowel", radius * 0.035, thickness * 1.2, p["oak_dark"], segments=10)
                place(peg, (x1, -thickness * 0.6, z * radius + rng.uniform(-0.02, 0.02)), (-90, 0, 0))
                parts.append(peg)
    seam = material("seam", (30, 22, 16), kind="flat", rough=1.0)
    for x in edges[1:3]:
        half = math.sqrt(max(radius**2 - (x * radius) ** 2, 0.0)) - 0.01
        parts.append(box("seam", (radius * 0.04, thickness * 1.12, 2 * half), seam, loc=(x * radius, 0, 0)))
    for side in (-1, 1):
        nave = cylinder("nave", radius * 0.26, thickness * 0.9, p["oak_dark"], segments=32)
        place(nave, (0, side * thickness * 0.45, 0), (side * -90, 0, 0))
        parts.append(nave)
    hole = cylinder("axle", radius * 0.08, thickness * 0.1, p["dark"], segments=16)
    place(hole, (0, -thickness * 1.36, 0), (-90, 0, 0))
    parts.append(hole)
    return parts


@scene("plank_wheels", civ="yamn", frame={"azimuth": -32, "elevation": 12})
def _yamn_plank_wheels(p):
    # Doweled plank wheels: a solid wheel of three oak planks pegged together, a thick nave, and a second one
    # behind it, leaning.
    front = plank_wheel(p, 0.42, seed=1)
    group(front, loc=(0, 0, 0.42))
    back = plank_wheel(p, 0.38, seed=2)
    group(back, loc=(0.62, 0.45, 0.38), rot=(0, 0, 35))


@scene("wagon_households", civ="yamn", frame={"azimuth": -125, "elevation": 22})
def _yamn_wagon_households(p):
    # A household's tilt wagon, the cooking pot by its wheel and the fire lit: a home on wheels.
    actor("units/neolithic/yamn/tilt_wagon.xml", (0, 0, 0), heading=0)
    group(yamn_pot(p, 1.0), loc=(-2.3, 1.5, 0.0), rot=(0, 0, 0))
    group(flame(p, 1.2, seed=2), loc=(-2.4, 3.0, 0.0))
    for k in range(5):
        a = 2 * math.pi * k / 5
        tube(
            "firewood",
            [(-2.4 + 0.5 * math.cos(a), 3.0 + 0.5 * math.sin(a), 0.05), (-2.4, 3.0, 0.3)],
            0.08,
            p["charcoal"],
            segments=8,
        )


@scene("silver_rings", civ="yamn", frame={"azimuth": -10, "elevation": 55, "roll": -15})
def _yamn_silver_rings(_p):
    # Spiral hair rings of silver wire, one and a half turns each.
    silver = material("silver", (226, 226, 232), (170, 172, 180), scale=10, rough=0.22, bump=0.05, metallic=1.0)
    for k, (x, y, r, turns) in enumerate(
        [(-0.07, 0.04, 0.05, 1.6), (0.06, 0.05, 0.042, 1.5), (0.0, -0.06, 0.047, 2.2)]
    ):
        pts = []
        n = int(48 * turns)
        for i in range(n + 1):
            t = i / n
            a = 2 * math.pi * turns * t
            pts.append((r * math.cos(a), r * math.sin(a), 0.012 * turns * t))
        coil = tube("ring", pts, 0.0055, silver, segments=8)
        place(coil, (x, y, 0.0), (25 * (k - 1), 15, 40 * k))


@scene("copper_daggers", civ="yamn", frame={"azimuth": 0, "elevation": 65, "roll": -40})
def _yamn_copper_daggers(p):
    # Tanged copper daggers: a leaf-shaped blade with a midrib, one hafted in a wooden grip bound with cord.
    cu = copper_mat()

    def dagger(seed):
        n = 14
        outline = []
        for i in range(n):
            t = i / (n - 1)
            x = -0.08 + 0.2 * t
            w = 0.028 * math.sin(math.pi * min(1.0, 0.15 + t * 0.95)) ** 0.7
            outline.append((x, -w))
        for i in range(n - 1, -1, -1):
            t = i / (n - 1)
            x = -0.08 + 0.2 * t
            w = 0.028 * math.sin(math.pi * min(1.0, 0.15 + t * 0.95)) ** 0.7
            outline.append((x, w))
        outline = [(-0.13, -0.006), *outline[:n], *outline[n:], (-0.13, 0.006)]
        return lens("dagger", outline, 0.01, cu, rings=2, ridge=(0.95, 0.1), seed=seed)

    place(dagger(1), (0.02, 0.05, 0.0), (0, 0, 8))
    blade = dagger(2)
    grip = tube("grip", [(-0.24, 0, 0), (-0.085, 0, 0)], 0.017, p["oak_dark"], segments=12)
    binding = tube("binding", [(-0.11, 0, 0), (-0.075, 0, 0)], 0.02, p["cord"], segments=12)
    group([blade, grip, binding], loc=(0.04, -0.05, 0.005), rot=(0, 0, -6))


@scene("mares_milk", civ="yamn", frame={"azimuth": -25, "elevation": 14})
def _yamn_mares_milk(p):
    # A mare and, before her, a Yamnaya pot full of her milk.
    actor("fauna/horse_brown.xml", (0.6, 2.2, 0), heading=100)
    pot = yamn_pot(p, 2.0)
    group(pot, loc=(-0.9, -0.6, 0.0))
    cylinder("milk", 2.0 * 0.2, 0.02, p["milk"], loc=(-0.9, -0.6, 2.0 * 0.9), segments=40)


@scene("wagon_convoys", civ="yamn", frame={"azimuth": -150, "elevation": 24})
def _yamn_wagon_convoys(_p):
    # Trade wagons in a line, one behind the other, on the steppe.
    actor("units/neolithic/yamn/trade_wagon.xml", (0, 0, 0), heading=0)
    actor("units/neolithic/yamn/trade_wagon.xml", (2.2, -9.5, 0), heading=0)


def kurgan(p, radius=1.0, height=0.3, mat=None, seed=0):
    mound = blob("kurgan", radius, mat or p["grass"], seed=seed, squash=(1.0, 1.0, height / radius), rough=0.04)
    cut(mound, [((0, 0, 0), (0, 0, -1))])
    return mound


@scene("cromlechs", civ="yamn", frame={"azimuth": -25, "elevation": 32})
def _yamn_cromlechs(p):
    # A kurgan inside its ring of standing stones and its ring ditch.
    ground_block("ground", (3.0, 3.0, 0.1), p["grass"])
    kurgan(p, 0.9, 0.42, seed=3)
    ditch = tube("ditch", arc_points(1.25, 0, 360, 80, z=0.0), 0.09, p["fill"], segments=10, caps=False)
    ditch.scale = (1, 1, 0.12)
    rng = random.Random(5)
    for k in range(18):
        a = 2 * math.pi * k / 18
        s = knapped_stone("stone", 0.1, p["granite"], seed=k, squash=(0.6, 0.4, 1.4), cuts=6)
        place(s, (1.02 * math.cos(a), 1.02 * math.sin(a), 0.08), (rng.uniform(-8, 8), 0, math.degrees(a)))


@scene("plateau_kurgans", civ="yamn", frame={"azimuth": -30, "elevation": 28})
def _yamn_plateau_kurgans(p):
    # A row of kurgans on the high plateau, its edge falling to the green valley below.
    box("plateau", (3.2, 2.0, 0.6), p["grass"], loc=(0, 0.4, -0.3))
    box("scarp", (3.2, 0.3, 0.6), p["loess_flat"], loc=(0, -0.72, -0.42), rot=(-35, 0, 0))
    box("valley", (3.2, 0.9, 0.1), p["emmer_green"], loc=(0, -1.25, -0.75))
    for k, (x, y, r, h) in enumerate([(-0.9, 0.5, 0.45, 0.22), (0.15, 0.4, 0.6, 0.32), (1.05, 0.6, 0.38, 0.18)]):
        m = kurgan(p, r, h, seed=10 + k)
        place(m, (x, y, 0))


@scene("carved_stelae", civ="yamn", frame={"azimuth": -20, "elevation": 10})
def _yamn_carved_stelae(p):
    # A stone stela carved as a figure: a rounded head, a belt, arms, a crook and feet in low relief.
    slab = prism(
        "stela",
        [
            (-0.22, 0),
            (0.22, 0),
            (0.24, 0.7),
            (0.2, 0.78),
            (0.14, 0.86),
            (0.05, 0.92),
            (-0.05, 0.92),
            (-0.14, 0.86),
            (-0.2, 0.78),
            (-0.24, 0.7),
        ][::-1],
        0.1,
        p["granite"],
    )
    place(slab, (0, 0, 0), (90, 0, 0))
    groove = material("groove", (54, 50, 46), kind="flat", rough=1.0)
    y = -0.052
    tube("neck", [(-0.2, y, 0.74), (-0.08, y, 0.7), (0.08, y, 0.7), (0.2, y, 0.74)], 0.008, groove, segments=6)
    tube("belt", [(-0.23, y, 0.38), (0.23, y, 0.38)], 0.014, groove, segments=6)
    for s in (-1, 1):
        tube("arm", [(s * 0.2, y, 0.64), (s * 0.17, y, 0.5), (s * 0.06, y, 0.44)], 0.008, groove, segments=6)
        tube("foot", [(s * 0.04, y, 0.06), (s * 0.04, y, 0.16), (s * 0.12, y, 0.16)], 0.009, groove, segments=6)
    tube("crook", [(0.1, y, 0.3), (0.1, y, 0.62), (0.06, y, 0.66), (0.03, y, 0.62)], 0.008, groove, segments=6)
    ground = blob("ground", 0.5, p["grass"], seed=1, squash=(1.0, 0.6, 0.06), rough=0.05)
    place(ground, (0, 0, -0.01))
    nofit(ground)


@scene("smelting", civ="yamn", frame={"azimuth": -20, "elevation": 42})
def _yamn_smelting(p):
    # An open bivalve stone mould with its axe-shaped hollow, and a crucible of glowing copper beside it.
    for k, x in enumerate((-0.13, 0.13)):
        half = box("mould", (0.22, 0.32, 0.06), p["sandstone"], loc=(x, 0.0, 0.03), bevel=0.01)
        hollow = prism("hollow", [(-0.04, -0.12), (0.04, -0.12), (0.06, 0.1), (-0.06, 0.1)], 0.04, p["dark"])
        place(hollow, (x, 0.0, 0.065))
        boolean(half, hollow)
        if k == 0:
            cast = prism("axe", [(-0.035, -0.11), (0.035, -0.11), (0.055, 0.09), (-0.055, 0.09)], 0.02, copper_mat())
            place(cast, (x, 0.0, 0.052))
    crucible = vessel("crucible", [(0.0, 0.0), (0.05, 0.0), (0.075, 0.04), (0.08, 0.08)], p["clay_dark"], wall=0.01)
    place(crucible, (0.05, -0.28, 0))
    melt = cylinder("melt", 0.068, 0.004, p["ember"], loc=(0.05, -0.28, 0.065), segments=32)
    del melt


@scene("drilled_axe_hammers", civ="yamn", frame={"azimuth": -15, "elevation": 22, "roll": 18})
def _yamn_drilled_axe_hammers(p):
    # A polished stone axe-hammer on its haft: a rounded hammer butt, the drilled shaft hole, a flaring blade.
    profile = [
        (0.0, -0.11),
        (0.022, -0.105),
        (0.03, -0.08),
        (0.028, -0.04),
        (0.034, 0.0),
        (0.026, 0.05),
        (0.022, 0.09),
        (0.0, 0.095),
    ]
    head = lathe("axe_hammer", profile, p["serpentinite"], segments=40)
    head.scale = (1.0, 0.75, 1.0)
    blade = lens(
        "blade",
        [(-0.03, -0.02), (-0.03, 0.02), (-0.047, 0.07), (0.0, 0.075), (0.047, 0.07), (0.03, 0.02), (0.03, -0.02)],
        0.04,
        p["serpentinite"],
        rings=3,
        ridge=(0.9, 0.6),
        smooth=True,
    )
    place(blade, (0, 0, 0.06), (90, 0, 0))
    head_group = group([head, blade], loc=(0, 0, 0.5), rot=(0, 90, 0))
    del head_group
    haft = tube("haft", [(0.0, 0.0, -0.1), (0.0, 0.0, 0.56)], 0.02, p["oak"], segments=14)
    nofit(haft)
    wedge = cylinder("wedge", 0.021, 0.02, p["oak_dark"], loc=(0, 0, 0.54), segments=14)
    del wedge


@scene("porphyrite_maces", civ="yamn", frame={"azimuth": -20, "elevation": 26, "roll": -28})
def _yamn_porphyrite_maces(p):
    # A pear-shaped mace head of dark red porphyrite with pale crystals, on a stout haft; a second head beside it.
    porph = material(
        "porphyrite", (104, 36, 42), (214, 178, 164), scale=70, rough=0.3, bump=0.1, coat=0.5, contrast=4.0
    )
    head = lathe("mace", [(0, 0), (0.05, 0.01), (0.07, 0.06), (0.06, 0.11), (0.03, 0.14), (0, 0.145)], porph)
    haft = tube("haft", [(0, 0, -0.45), (0, 0, 0.16)], 0.024, p["oak"], segments=12)
    nofit(haft)
    loose = lathe("mace2", [(0, 0), (0.055, 0.01), (0.075, 0.06), (0.06, 0.12), (0, 0.13)], porph)
    place(loose, (0.15, -0.02, -0.06), (70, 0, 30))
    del head


@scene("chiefs_feasts", civ="yamn", frame={"azimuth": -20, "elevation": 30})
def _yamn_chiefs_feasts(p):
    # A feast: a joint of beef on a spit over the fire, a large pot beside it.
    group(flame(p, 0.3, seed=4), loc=(0, 0, 0))
    for k in range(6):
        a = 2 * math.pi * k / 6
        tube("log", [(0.18 * math.cos(a), 0.18 * math.sin(a), 0.01), (0, 0, 0.08)], 0.02, p["charcoal"], segments=8)
    for x in (-0.3, 0.3):
        tube("fork", [(x, 0, 0), (x, 0, 0.42)], 0.012, p["oak_dark"], segments=8)
    tube("spit", [(-0.36, 0, 0.42), (0.36, 0, 0.42)], 0.01, p["oak_dark"], segments=8)
    meat = blob(
        "joint",
        0.12,
        material("roast", (132, 58, 30), (84, 34, 18), scale=8, rough=0.6, bump=0.4),
        seed=2,
        squash=(1.4, 0.8, 0.8),
        rough=0.15,
    )
    place(meat, (0, 0, 0.42))
    group(yamn_pot(p, 0.3), loc=(0.42, -0.25, 0))


# ============================================================ Cucuteni-Trypillia


def surface_radius(profile, z):
    """The radius of a lathe profile [(r, z)] at height z (linear between points)."""
    for (r0, z0), (r1, z1) in itertools.pairwise(profile):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return profile[-1][0]


def painted_band(profile, z_of, mat, width, name="paint", lift=1.012, n=120):
    """A painted line around a pot: z_of(angle) gives its height; it follows the surface."""
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        z = z_of(a)
        r = surface_radius(profile, z) * lift
        pts.append((r * math.cos(a), r * math.sin(a), z))
    return tube(name, pts, width, mat, segments=6, caps=False)


def cucuteni_pot(_p, height=0.4, name="cucuteni"):
    """A Cucuteni painted pot: biconical, red-slipped, a white running spiral edged in black on the shoulder."""
    h = height
    profile = [
        (0.0, 0.0),
        (h * 0.16, 0.0),
        (h * 0.3, h * 0.25),
        (h * 0.42, h * 0.5),
        (h * 0.36, h * 0.68),
        (h * 0.24, h * 0.84),
        (h * 0.2, h * 0.95),
        (h * 0.22, h),
    ]
    red = material("cucuteni_red", (184, 84, 46), (156, 66, 36), scale=5, rough=0.6, bump=0.05)
    white = material("cucuteni_white", (240, 228, 206), kind="flat", rough=0.7)
    black = material("cucuteni_black", (30, 22, 18), kind="flat", rough=0.7)
    parts = [vessel(name, profile, red, wall=h * 0.025)]
    for offset, mat, w in ((-0.035, black, 0.006), (0.0, white, 0.014), (0.035, black, 0.006)):
        parts.append(
            painted_band(profile, lambda a, o=offset: h * (0.62 + o + 0.1 * math.sin(4 * a)), mat, h * w, lift=1.02)
        )
    for z, mat, w in ((0.86, black, 0.008), (0.4, black, 0.008), (0.34, white, 0.01)):
        parts.append(painted_band(profile, lambda _a, zz=z: h * zz, mat, h * w, lift=1.02))
    return parts


@scene("polychrome_ware", civ="tryp", frame={"azimuth": -18, "elevation": 18})
def _tryp_polychrome_ware(p):
    # Cucuteni painted pottery: a tall red pot with a white running spiral edged in black, and a bowl.
    group(cucuteni_pot(p, 0.46), loc=(-0.08, 0.06, 0))
    bowl = kumpf(
        p,
        0.1,
        mat=material("cucuteni_red", (184, 84, 46), (156, 66, 36), scale=5, rough=0.6, bump=0.05),
        band_mat=material("cucuteni_white", (240, 228, 206), kind="flat", rough=0.7),
        waves=4,
    )
    group(bowl, loc=(0.2, -0.1, 0))


@scene("salt_routes", civ="tryp", frame={"azimuth": -20, "elevation": 30})
def _tryp_salt_routes(p):
    # Salt: white cakes of evaporated brine in a basket, and a tied hide sack for the road.
    salt = material("salt", (246, 244, 238), (214, 210, 200), scale=30, rough=0.5, bump=0.3)
    basket = vessel(
        "basket", [(0.0, 0.0), (0.16, 0.0), (0.2, 0.05), (0.22, 0.12), (0.23, 0.13)], p["straw"], wall=0.008
    )
    del basket
    for k, (x, y) in enumerate([(-0.07, 0.03), (0.07, 0.05), (0.0, -0.08), (0.1, -0.06), (-0.1, -0.06)]):
        cake = lathe("salt_cake", [(0.0, 0.0), (0.06, 0.0), (0.055, 0.05), (0.03, 0.09), (0.0, 0.1)], salt)
        place(cake, (x, y, 0.1 + 0.02 * (k % 2)), (8 * (k - 2), 6, 0))
    sack = blob("sack", 0.16, p["hide"], seed=4, squash=(0.9, 0.8, 1.2), rough=0.1)
    place(sack, (0.35, 0.08, 0.15))
    tube("tie", arc_points(0.05, 0, 360, 20, z=0.0), 0.01, p["cord"], segments=6, caps=False).location = (
        0.35,
        0.08,
        0.31,
    )


def shaft_hole_axe(mat, blade=0.16, width=0.05, collar=0.026, butt=0.04, hammer=False, sleeve=0.0):
    """A shaft-hole axe along +X: a collar round a vertical shaft hole at the origin, the blade flaring to +X,
    a butt (or a hammer knob) behind; `sleeve`: the collar drawn down the haft as a tube of that height."""
    parts = []
    body = lens(
        "axe_blade",
        [(0.0, -collar * 0.8), (blade, -width / 2), (blade + 0.006, 0.0), (blade, width / 2), (0.0, collar * 0.8)],
        collar * 1.4,
        mat,
        rings=3,
        ridge=(0.9, 0.5),
        smooth=True,
    )
    place(body, (0, 0, 0), (90, 0, 0))
    parts.append(body)
    height = max(collar * 2.0, sleeve)
    ring = cylinder("collar", collar, height, mat, loc=(0, 0, collar - height), segments=28)
    parts.append(ring)
    if butt:
        back = blob("butt", butt * (0.7 if hammer else 0.45), mat, seed=3, squash=(1.2, 0.9, 1.0), rough=0.02)
        place(back, (-collar * 0.9 - butt * 0.2, 0, 0))
        parts.append(back)
    return parts


@scene("sandstone_axes", civ="tryp", frame={"azimuth": -10, "elevation": 22, "roll": 12})
def _tryp_sandstone_axes(p):
    # A sandstone shaft-hole axe, ground and drilled, on its haft.
    stone = material("axe_sandstone", (150, 138, 118), (110, 100, 86), scale=30, rough=0.85, bump=0.4)
    parts = shaft_hole_axe(stone, blade=0.17, width=0.07, collar=0.034, butt=0.06, hammer=True)
    haft = tube("haft", [(0, 0, -0.5), (0, 0, 0.06)], 0.019, p["oak"], segments=12)
    nofit(haft)
    group([*parts, haft], rot=(0, 0, 0))


@scene("cast_copper_axes", civ="tryp", frame={"azimuth": -10, "elevation": 20, "roll": 14})
def _tryp_cast_copper_axes(p):
    # A cast copper shaft-hole axe on its haft: the collar round the shaft hole, the long blade flaring to the edge.
    parts = shaft_hole_axe(copper_mat(), blade=0.19, width=0.085, collar=0.026, butt=0.03)
    haft = tube("haft", [(0, 0, -0.5), (0, 0, 0.06)], 0.02, p["oak"], segments=12)
    nofit(haft)
    group([*parts, haft])


@scene("forged_copper", civ="tryp", frame={"azimuth": -20, "elevation": 40, "roll": -10})
def _tryp_forged_copper(p):
    # Copper worked cold and annealed: an axe blank and awls hammered on a flat anvil stone, the hammer stone.
    anvil = blob("anvil", 0.22, p["granite"], seed=6, squash=(1.0, 0.8, 0.35), rough=0.06)
    cut(anvil, [((0, 0, 0.05), (0, 0, 1))])
    cu = copper_mat()
    blank = prism("blank", [(-0.08, -0.025), (0.09, -0.04), (0.1, 0.04), (-0.08, 0.025)], 0.014, cu)
    place(blank, (-0.02, 0.02, 0.058), (0, 0, 15))
    for k in range(3):
        awl = tube("awl", [(-0.07, 0, 0), (0.07, 0, 0)], [0.006, 0.0015], cu, segments=8)
        place(awl, (0.02 + 0.02 * k, -0.11 + 0.025 * k, 0.056), (0, 0, -20 + 8 * k))
    hammer = blob("hammer", 0.08, p["granite"], seed=9, squash=(1.3, 1.0, 0.85), rough=0.08)
    place(hammer, (0.2, 0.12, 0.08))
    for k in range(4):
        spark = blob("spark", 0.006, p["fire_core"], seed=k, rough=0.0, subdiv=1)
        place(spark, (0.08 + 0.03 * k, 0.04 + 0.02 * (k % 2), 0.12 + 0.03 * k))


@scene("crucible_casting", civ="tryp", frame={"azimuth": -20, "elevation": 34})
def _tryp_crucible_casting(p):
    # A clay crucible tipped over an open mould, glowing copper running into the axe-shaped hollow.
    mould = box("mould", (0.36, 0.24, 0.07), p["clay_fired"], loc=(0, 0, 0.035), bevel=0.01)
    hollow = prism("hollow", [(-0.12, -0.03), (0.12, -0.05), (0.12, 0.05), (-0.12, 0.03)], 0.04, p["dark"])
    place(hollow, (0, 0, 0.07))
    boolean(mould, hollow)
    molten = material("molten", (255, 150, 50), kind="flat", rough=0.4, emission=(255, 120, 30), emission_strength=5.0)
    pool = prism("pool", [(-0.11, -0.025), (0.06, -0.04), (0.06, 0.04), (-0.11, 0.025)], 0.006, molten)
    place(pool, (0, 0, 0.06))
    crucible = vessel("crucible", [(0.0, 0.0), (0.05, 0.0), (0.08, 0.05), (0.085, 0.1)], p["clay_dark"], wall=0.012)
    place(crucible, (0.2, 0.0, 0.2), (0, -60, 0))
    stream = tube(
        "stream", [(0.12, 0, 0.17), (0.1, 0, 0.12), (0.07, 0, 0.07)], [0.012, 0.01, 0.012], molten, segments=8
    )
    del stream
    for side in (-1, 1):
        tube("tongs", [(0.34, side * 0.03, 0.36), (0.22, side * 0.07, 0.24)], 0.008, p["oak_dark"], segments=8)


@scene("central_assembly", civ="tryp", frame={"azimuth": -15, "elevation": 34})
def _tryp_central_assembly(p):
    # An assembly: clay figures seated in a ring round a hearth, one larger, facing them.
    def figure(seed):
        body = lathe(
            "figure",
            [(0.0, 0.0), (0.04, 0.0), (0.045, 0.03), (0.03, 0.08), (0.025, 0.1), (0.0, 0.105)],
            p["clay_fired"],
            segments=20,
        )
        head = blob("head", 0.022, p["clay_fired"], seed=seed, squash=(0.9, 0.8, 1.1), rough=0.02)
        place(head, (0, 0, 0.12))
        stool = cylinder("stool", 0.035, 0.02, p["clay_dark"], segments=16)
        place(stool, (0, 0.02, -0.02))
        return [body, head, stool]

    group(flame(p, 0.08, seed=1), loc=(0, 0, 0.0))
    for k in range(9):
        a = math.radians(-90 + 360 * k / 9)
        big = k == 0
        parts = figure(k)
        group(
            parts,
            loc=(0.2 * math.cos(a), 0.2 * math.sin(a), 0.02),
            rot=(0, 0, math.degrees(a) + 90),
            scale=1.5 if big else 1.0,
        )
    disc = cylinder("floor", 0.32, 0.02, material("platform", (196, 120, 70), (160, 92, 54), scale=6), loc=(0, 0, 0))
    del disc


def trypillia_house(p, length=0.8, width=0.5, wall=0.22, storeys=1, horns=False):
    """A Trypillia house: clay walls with small windows, a gabled thatch roof; two storeys with a floor band."""
    daub = material("tryp_daub", (210, 176, 136), (176, 140, 102), scale=7, rough=0.95, bump=0.5)
    parts = []
    total = wall * storeys
    parts.append(box("walls", (length, width, total), daub, loc=(0, 0, total / 2)))
    paint = material("tryp_paint", (150, 50, 30), kind="flat", rough=0.9)
    for s in range(storeys):
        z0 = s * wall
        for k in range(3):
            win = box(
                "window",
                (0.06, 0.01, 0.05),
                p["dark"],
                loc=(-length * 0.3 + k * length * 0.3, -width / 2 - 0.002, z0 + wall * 0.6),
            )
            parts.append(win)
        if s:
            for k in range(9):
                beam = cylinder(
                    "joist",
                    0.012,
                    0.05,
                    p["oak_dark"],
                    loc=(-length / 2 + 0.05 + k * (length - 0.1) / 8, -width / 2, z0),
                    rot=(90, 0, 0),
                    segments=8,
                )
                parts.append(beam)
    parts.append(box("door", (0.004, 0.12, wall * 0.7), p["dark"], loc=(length / 2 + 0.002, 0, wall * 0.35)))
    band = box("band", (0.006, width, 0.02), paint, loc=(length / 2 + 0.003, 0, total - 0.03))
    parts.append(band)
    roof_h = width * 0.6
    w2 = width / 2 + 0.06
    half = length / 2 + 0.04
    verts = [
        (-half, -w2, total - 0.03),
        (half, -w2, total - 0.03),
        (half, 0, total + roof_h),
        (-half, 0, total + roof_h),
        (-half, w2, total - 0.03),
        (half, w2, total - 0.03),
    ]
    roof = mesh_object("roof", verts, [(0, 1, 2, 3), (3, 2, 5, 4)], p["thatch"])
    roof.modifiers.new("solid", "SOLIDIFY").thickness = 0.03
    parts.append(roof)
    for sx in (-1, 1):
        x = sx * length / 2
        gable = [(x, -width / 2, total), (x, width / 2, total), (x, 0, total + roof_h - 0.03)]
        parts.append(mesh_object("gable", gable, [(0, 1, 2) if sx < 0 else (2, 1, 0)], daub))
    if horns:
        for side in (-1, 1):
            horn = tube(
                "horn",
                [
                    (half + 0.01, 0, total + roof_h - 0.02),
                    (half + 0.03, side * 0.05, total + roof_h + 0.08),
                    (half + 0.03, side * 0.09, total + roof_h + 0.14),
                ],
                [0.03, 0.022, 0.008],
                daub,
                segments=10,
            )
            parts.append(horn)
        head = blob("bucranium", 0.04, daub, seed=2, squash=(0.8, 1.0, 1.1), rough=0.05)
        place(head, (half + 0.015, 0, total + roof_h - 0.02))
        parts.append(head)
    return parts


@scene("upper_floors", civ="tryp", frame={"azimuth": -45, "elevation": 16})
def _tryp_upper_floors(p):
    # A two-storey Trypillia house: the joists of the upper floor show between the storeys.
    trypillia_house(p, 0.8, 0.46, 0.26, storeys=2)


@scene("horned_facades", civ="tryp", frame={"azimuth": -70, "elevation": 12})
def _tryp_horned_facades(p):
    # The gable of a house crowned with clay horns, as on the Trypillia house models.
    house = trypillia_house(p, 0.7, 0.5, 0.26, horns=True)
    nofit(*[o for o in house if o.name.startswith(("walls", "roof"))])


@scene("clay_platforms", civ="tryp", frame={"azimuth": -28, "elevation": 26})
def _tryp_clay_platforms(p):
    # A burnt house floor in section: a thick slab of fired orange clay laid over a bed of split logs.
    burnt = material("burnt_clay", (210, 104, 56), (150, 64, 34), scale=9, rough=0.95, bump=0.6)
    box("platform", (0.9, 0.6, 0.12), burnt, loc=(0, 0, 0.16), bevel=0.01)
    box("floor", (0.9, 0.6, 0.02), material("floor_paint", (226, 196, 150), (200, 170, 126), scale=8), loc=(0, 0, 0.23))
    for k in range(9):
        y = -0.27 + k * 0.0675
        log_parts = log(p, 0.95, 0.032, name="joist")
        group(log_parts, loc=(0, y, 0.07))
    box("ground", (1.0, 0.7, 0.04), p["soil"], loc=(0, 0, 0.02))


@scene("neighbourhood_muster", civ="tryp", frame={"azimuth": -8, "elevation": 8, "crop_bottom": 0.3})
def _tryp_neighbourhood_muster(_p):
    # The neighbourhood's men mustered: a copper-axe man, an axe-hammer man and a bowman side by side.
    actor("units/neolithic/tryp/axe_hammer_b.xml", (-1.5, 1.0, 0), heading=12)
    actor("units/neolithic/tryp/bow_b.xml", (1.5, 1.0, 0), heading=-12)
    actor("units/neolithic/tryp/copper_axe.xml", (0.0, -0.4, 0), heading=0)


@scene("ox_ard", civ="tryp", frame={"azimuth": -20, "elevation": 20, "roll": -8})
def _tryp_ox_ard(p):
    # A wooden crook ard, stout and close: the sole cutting a furrow through dark soil, the stilt to guide it,
    # the beam rising to the yoke; clods turned aside.
    field = ground_block("field", (2.0, 1.2, 0.08), p["soil"])
    nofit(field)
    furrow = tube("furrow", [(-1.0, 0.0, 0.0), (0.0, 0.0, 0.0)], 0.09, p["fill"], segments=8)
    furrow.scale = (1, 1, 0.3)
    nofit(furrow)
    oak = material("ard_oak", (176, 124, 74), (132, 88, 50), kind="wood", axis="X", scale=4, rough=0.7, bump=0.3)
    tube("sole", [(-0.1, 0.0, 0.0), (0.22, 0.0, 0.04)], [0.035, 0.07], oak, segments=14)
    tube("share", [(-0.2, 0.0, -0.02), (-0.08, 0.0, 0.0)], [0.01, 0.034], p["oak_fresh"], segments=12)
    tube("stilt", [(0.2, 0.0, 0.04), (0.3, 0.0, 0.34), (0.44, 0.0, 0.48)], [0.05, 0.04, 0.032], oak, segments=14)
    tube("handle", [(0.42, -0.1, 0.48), (0.48, 0.1, 0.48)], 0.024, oak, segments=10)
    beam = tube(
        "beam", [(0.12, 0.0, 0.07), (-0.2, 0.0, 0.26), (-0.75, 0.0, 0.44)], [0.045, 0.04, 0.034], oak, segments=14
    )
    del beam
    tube("lashing", arc_points(0.06, 0, 360, 16), 0.01, p["hide_dark"], segments=6, caps=False).location = (
        0.14,
        0,
        0.07,
    )
    for k in range(7):
        clod = blob("clod", 0.05, p["soil"], seed=k, squash=(1.2, 1, 0.6), rough=0.3)
        place(clod, (-0.2 - 0.11 * k, 0.1 * (1 if k % 2 else -1), 0.015))


@scene("chiefs_retinues", civ="yamn", frame={"azimuth": 0, "elevation": 70, "roll": -30})
def _yamn_chiefs_retinues(p):
    # The arms of a chief's men, crossed: a copper club, a porphyrite mace and a tanged copper dagger.
    cu = copper_mat()
    club = tube("club", [(-0.22, 0, 0), (0.0, 0, 0), (0.2, 0, 0)], [0.016, 0.021, 0.032], cu, segments=14)
    place(club, (0, 0, 0.03), (0, 0, 35))
    porph = material(
        "porphyrite", (104, 36, 42), (214, 178, 164), scale=70, rough=0.3, bump=0.1, coat=0.5, contrast=4.0
    )
    head = lathe("mace", [(0, 0), (0.06, 0.01), (0.085, 0.07), (0.072, 0.13), (0.036, 0.165), (0, 0.17)], porph)
    haft = tube("haft", [(0, 0, -0.28), (0, 0, 0.18)], 0.022, p["oak"], segments=12)
    group([head, haft], loc=(0.0, 0.0, 0.06), rot=(0, 90, -35))
    blade = lens(
        "dagger",
        [
            (-0.13, -0.007),
            (-0.08, -0.024),
            (0.02, -0.03),
            (0.1, -0.012),
            (0.14, 0.0),
            (0.1, 0.012),
            (0.02, 0.03),
            (-0.08, 0.024),
            (-0.13, 0.007),
        ],
        0.012,
        cu,
        rings=2,
        ridge=(0.95, 0.1),
        seed=3,
    )
    place(blade, (0.0, -0.12, 0.01), (0, 0, 0))


@scene("sleeved_axes", civ="yamn", frame={"azimuth": -10, "elevation": 20, "roll": 14})
def _yamn_sleeved_axes(p):
    # A sleeved copper axe: the blade cast with a tubular sleeve round the haft.
    parts = shaft_hole_axe(copper_mat(), blade=0.17, width=0.075, collar=0.03, butt=0.0, sleeve=0.11)
    haft = tube("haft", [(0, 0, -0.5), (0, 0, 0.08)], 0.021, p["oak"], segments=12)
    nofit(haft)
    group([*parts, haft])


@scene("arsenical_copper", civ="yamn", frame={"azimuth": -20, "elevation": 40, "roll": -12})
def _yamn_arsenical_copper(_p):
    # Arsenical copper: a pale, silvery-pink cast blade beside green ore and a lump of red copper.
    arsenical = material("arsenical", (214, 170, 150), (170, 126, 108), scale=12, rough=0.25, bump=0.1, metallic=1.0)
    blade = prism("blade", [(-0.12, -0.03), (0.12, -0.05), (0.13, 0.05), (-0.12, 0.03)], 0.014, arsenical)
    place(blade, (0.0, 0.04, 0.01), (0, 0, 12))
    ore = material("malachite", (54, 132, 96), (20, 70, 50), scale=20, rough=0.5, bump=0.5)
    for k, (x, y) in enumerate([(-0.15, -0.1), (-0.06, -0.14), (0.0, -0.08)]):
        lump = knapped_stone("ore", 0.045, ore, seed=k, squash=(1.2, 1, 0.8), cuts=6)
        place(lump, (x, y, 0.02))
    cu = blob("copper", 0.05, copper_mat(), seed=5, squash=(1.3, 1, 0.5), rough=0.2)
    place(cu, (0.14, -0.1, 0.015))


@scene("flint_axe_adzes", civ="yamn", frame={"azimuth": -25, "elevation": 34, "roll": -20})
def _yamn_flint_axe_adzes(p):
    # Ground flint axe-adzes: long grey-brown flint blades with polished edges.
    honey = p["flint_honey"]
    a = adze_blade(p, 0.24, 0.075, 0.035, mat=honey, seed=4)
    place(a, (0, 0.04, 0), (0, 0, 15))
    b = adze_blade(p, 0.2, 0.065, 0.03, mat=p["flint"], seed=5)
    place(b, (0.04, -0.08, 0), (0, 0, -10))


# ---------------------------------------------------------------- phases of Trypillia and the Yamnaya


def house_ring(p, rx, ry, n, size=0.12, skip=()):
    for k in range(n):
        if k in skip:
            continue
        a = 2 * math.pi * k / n
        house = trypillia_house(p, size * 1.6, size, size * 0.5)
        group(house, loc=(rx * math.cos(a), ry * math.sin(a), 0), rot=(0, 0, math.degrees(a) + 90))


@scene("phase_town", civ="tryp", frame={"azimuth": -25, "elevation": 46}, badge="II")
def _tryp_phase_town(p):
    # A ringed settlement: clay houses set side by side in an oval round an open centre.
    ground_block("ground", (1.7, 1.4, 0.08), p["grass"])
    house_ring(p, 0.62, 0.46, 14)


@scene("phase_city", civ="tryp", frame={"azimuth": -25, "elevation": 50}, badge="III")
def _tryp_phase_city(p):
    # A mega-site: rings within rings of houses, a great hall in the open centre.
    ground_block("ground", (1.9, 1.6, 0.08), p["grass"])
    house_ring(p, 0.8, 0.64, 22, size=0.085)
    house_ring(p, 0.55, 0.42, 16, size=0.085)
    house_ring(p, 0.3, 0.22, 9, size=0.08)
    group(trypillia_house(p, 0.2, 0.11, 0.07), loc=(0, 0, 0))


def mat_tent(_p, r=0.12, h=0.16):
    tent = lathe(
        "tent",
        [(0, 0), (r, 0), (r * 0.9, h * 0.25), (r * 0.25, h * 0.9), (0, h)],
        material("reed_mat", (196, 170, 120), (150, 124, 84), kind="wood", axis="Z", scale=20),
        segments=12,
    )
    return tent


@scene("phase_town", civ="yamn", frame={"azimuth": -30, "elevation": 30}, badge="II")
def _yamn_phase_town(p):
    # The seasonal round: a camp of tilt wagons and mat tents out on the plateau pasture, a kurgan beyond.
    ground = box("ground", (40, 40, 0.2), p["grass"], loc=(0, 0, -0.1))
    nofit(ground)
    actor("units/neolithic/yamn/tilt_wagon.xml", (-2.5, 0.0, 0), heading=60)
    actor("units/neolithic/yamn/tilt_wagon.xml", (3.5, 3.0, 0), heading=-20)
    for k, (x, y) in enumerate([(0.5, -2.5), (3.8, -1.2)]):
        tent = mat_tent(p, 1.6, 2.6)
        place(tent, (x, y, 0), (0, 0, 30 * k))
    group(flame(p, 0.8, seed=3), loc=(1.5, -0.2, 0))
    mound = kurgan(p, 4.0, 1.4, seed=7)
    place(mound, (-1.0, 9.0, 0))
    nofit(mound)


@scene("phase_city", civ="yamn", frame={"azimuth": -25, "elevation": 40}, badge="III")
def _yamn_phase_city(p):
    # The central place: a hilltop camp closed by a dry-stone wall, its houses inside.
    hill = blob("hill", 0.9, p["grass"], seed=4, squash=(1.0, 0.85, 0.25), rough=0.05)
    cut(hill, [((0, 0, 0), (0, 0, -1))])
    rng = random.Random(3)
    for k in range(60):
        a = 2 * math.pi * k / 60
        if 0.2 < a < 0.5:
            continue
        x, y = 0.62 * math.cos(a), 0.52 * math.sin(a)
        z = 0.225 * math.sqrt(max(0.0, 1 - (x / 0.9) ** 2 - (y / 0.765) ** 2))
        for layer in range(2):
            stone = knapped_stone("stone", 0.045, p["granite"], seed=k * 2 + layer, squash=(1.3, 0.8, 0.6), cuts=5)
            place(stone, (x, y, z + 0.01 + layer * 0.045), (0, 0, math.degrees(a) + rng.uniform(-10, 10)))
    daub = material("yamn_daub", (176, 150, 110), (138, 112, 80), scale=7, rough=0.95)
    for k, (x, y) in enumerate([(-0.2, 0.1), (0.15, 0.15), (0.0, -0.18), (0.28, -0.08)]):
        hut = lathe("hut", [(0, 0), (0.08, 0), (0.08, 0.05), (0.0, 0.13)], daub, segments=10)
        z = 0.225 * math.sqrt(max(0.0, 1 - (x / 0.9) ** 2 - (y / 0.765) ** 2))
        place(hut, (x, y, z - 0.01), (0, 0, 20 * k))


# ------------------------------------------------- more Trypillia and Yamnaya technologies


@scene("copper_hoards", civ="tryp", frame={"azimuth": -20, "elevation": 40, "roll": -10})
def _tryp_copper_hoards(p):
    # A hoard: a pot spilling copper beads, spiral bracelets and a small flat axe.
    cu = copper_mat()
    pot = kumpf(p, 0.12, mat=p["clay_fired"], bands=False, name="hoard_pot")
    group(pot, loc=(-0.12, 0.1, 0.06), rot=(60, 0, 20))
    rng = random.Random(3)
    for _k in range(18):
        bead = cylinder("bead", 0.011, 0.01, cu, segments=10)
        place(
            bead,
            (0.0 + rng.uniform(-0.04, 0.14), -0.02 + rng.uniform(-0.08, 0.06), 0.005),
            (90, 0, rng.uniform(0, 180)),
        )
    for k in range(2):
        pts = []
        for i in range(97):
            a = 2 * math.pi * 2.5 * i / 96
            pts.append((0.05 * math.cos(a), 0.05 * math.sin(a), 0.006 * i / 96 * 2.5))
        coil = tube("bracelet", pts, 0.006, cu, segments=8)
        place(coil, (0.12 + 0.06 * k, 0.1 - 0.05 * k, 0.0), (10, 0, 40 * k))
    axe = prism("flat_axe", [(-0.06, -0.018), (0.07, -0.035), (0.075, 0.035), (-0.06, 0.018)], 0.012, cu)
    place(axe, (0.03, -0.14, 0.006), (0, 0, 20))


@scene("ritual_vessels", civ="tryp", frame={"azimuth": -15, "elevation": 14})
def _tryp_ritual_vessels(_p):
    # A Cucuteni binocular vessel: two painted, bottomless cups joined by bridges.
    red = material("cucuteni_red", (184, 84, 46), (156, 66, 36), scale=5, rough=0.6, bump=0.05)
    white = material("cucuteni_white", (240, 228, 206), kind="flat", rough=0.7)
    black = material("cucuteni_black", (30, 22, 18), kind="flat", rough=0.7)
    profile = [(0.075, 0.0), (0.06, 0.1), (0.055, 0.16), (0.08, 0.26)]
    for x in (-0.1, 0.1):
        cup = vessel("cup", profile, red, wall=0.008)
        place(cup, (x, 0, 0))
        for z, mat, w in ((0.2, white, 0.006), (0.215, black, 0.003), (0.185, black, 0.003), (0.06, white, 0.005)):
            band = painted_band(profile, lambda _a, zz=z: zz, mat, w, lift=1.03)
            band.location = (x, 0, 0)
        spiral = painted_band(profile, lambda a: 0.12 + 0.03 * math.sin(3 * a), white, 0.006, lift=1.03)
        spiral.location = (x, 0, 0)
    for z in (0.04, 0.2):
        box("bridge", (0.08, 0.025, 0.03), red, loc=(0, 0, z), bevel=0.006)


@scene("multichannel_kiln", civ="tryp", frame={"azimuth": -25, "elevation": 22})
def _tryp_multichannel_kiln(p):
    # A two-level pottery kiln: the firing chamber below fed through its mouth, the pierced floor with its
    # channels above, painted pots set on it for firing.
    clay = material("kiln_clay", (172, 112, 72), (130, 80, 50), scale=8, rough=0.95, bump=0.5)
    dome = lathe("kiln", [(0.0, 0.0), (0.3, 0.0), (0.3, 0.12), (0.26, 0.2), (0.0, 0.2)], clay, segments=40)
    mouth = box("mouth", (0.14, 0.2, 0.1), p["dark"], loc=(0, -0.28, 0.05))
    boolean(dome, mouth)
    group(flame(p, 0.1, seed=3), loc=(0, -0.2, 0.0))
    for k in range(14):
        a = 2 * math.pi * k / 14
        for r in (0.1, 0.2):
            hole = cylinder("flue", 0.014, 0.01, p["dark"], loc=(r * math.cos(a + r), r * math.sin(a + r), 0.196))
            del hole
    for k, (x, y) in enumerate([(-0.1, 0.05), (0.1, 0.08), (0.0, -0.08)]):
        group(cucuteni_pot(p, 0.16 if k != 1 else 0.2, name=f"pot{k}"), loc=(x, y, 0.2))


@scene("deposition_rites", civ="tryp", frame={"azimuth": -15, "elevation": 50, "roll": -10})
def _tryp_deposition_rites(p):
    # A deposit in a pit: a painted pot laid on its side, clay figurines and a copper axe set beside it.
    ground = ground_block("ground", (1.2, 1.0, 0.05), p["loess_flat"])
    nofit(ground)
    pit = blob("pit", 0.36, p["fill"], seed=2, squash=(1.0, 0.75, 0.05), rough=0.03)
    nofit(pit)
    group(cucuteni_pot(p, 0.24), loc=(-0.12, 0.08, 0.1), rot=(90, 0, 60))
    for k in range(3):
        fig = cucuteni_figurine(p, 0.2)
        group(fig, loc=(0.06 + 0.07 * k, -0.14 + 0.02 * k, 0.03), rot=(-80, 0, 10 * k))
    axe = lens(
        "flat_axe",
        [(-0.07, -0.02), (0.06, -0.04), (0.085, -0.02), (0.09, 0.0), (0.085, 0.02), (0.06, 0.04), (-0.07, 0.02)],
        0.022,
        copper_mat(),
        rings=2,
        ridge=(0.95, 0.1),
    )
    place(axe, (0.18, 0.12, 0.02), (0, 0, -30), 1.8)


@scene("copper_axes", civ="tryp", frame={"azimuth": -10, "elevation": 58, "roll": -20})
def _tryp_copper_axes(p):
    # Flat copper axes hammered from cast blanks: three blades of growing size fanned out on a hide, each with
    # a thick butt, a lens section and an edge spread wide by hammering.
    # half-metallic and rough: seen from above, a metallic face reflects the dark world and reads black
    cu = material("copper_hammered", (214, 128, 70), (176, 100, 56), scale=14, rough=0.5, bump=0.3, metallic=0.25)
    hide = hide_sheet(p, 0.7, 0.5, seed=2, mat=p["hide_dark"], sag=0.004)
    place(hide, (0.02, 0.0, -0.01))
    nofit(hide)
    for k, (x, y, rot, s) in enumerate([(-0.12, 0.02, 100, 0.8), (0.0, 0.0, 88, 1.0), (0.13, 0.0, 76, 1.2)]):
        outline = [
            (-0.09, -0.018),
            (0.03, -0.032),
            (0.085, -0.05),
            (0.106, 0.0),
            (0.085, 0.05),
            (0.03, 0.032),
            (-0.09, 0.018),
        ]
        blade = lens("flat_axe", outline, 0.022, cu, rings=2, ridge=(0.95, 0.1), seed=k)
        place(blade, (x, y, 0.012 * s), (0, 0, rot), s)


@scene("polished_axes", civ="tryp", frame={"azimuth": 90, "elevation": 8})
def _tryp_polished_axes(p):
    # A polished stone axe set in a wooden haft, its edge in line with the haft.
    parts = hafted_adze(p, thick=1.6, blade=adze_blade(p, length=0.2, width=0.07, height=0.05, seed=2))
    blade = parts[1]
    blade.rotation_euler = (math.radians(90), 0, math.radians(90))
    group(parts, rot=(-40, 0, 0))


@scene("flint_sickles", civ="tryp", frame={"azimuth": 0, "elevation": 60, "roll": -28})
def _tryp_flint_sickles(p):
    # Flint blades set in a wooden sickle, ears of grain behind (as Linear Pottery's).
    _flint_sickles(p)


@scene("wedge_split", civ="tryp", frame={"azimuth": -30, "elevation": 32})
def _tryp_wedge_split(p):
    # Timber split with wedges and a maul (as Linear Pottery's).
    _wedges_mauls(p)


@scene("milking", civ="tryp", frame={"azimuth": -20, "elevation": 48, "roll": -18})
def _tryp_milking(p):
    # A bowl of milk and a sieve vessel for curds (as Linear Pottery's).
    _dairying(p)


@scene("milking", civ="yamn", frame={"azimuth": -20, "elevation": 48, "roll": -18})
def _yamn_milking(p):
    # A bowl of milk and a sieve vessel for curds (as Linear Pottery's).
    _dairying(p)


@scene("hide_garments", civ="yamn", frame={"azimuth": -25, "elevation": 12})
def _yamn_hide_garments(p):
    # A hide wrap on its stand (as Linear Pottery's).
    _hide_wraps(p)


@scene("hide_garments", civ="tryp", frame={"azimuth": -25, "elevation": 12})
def _tryp_hide_garments(p):
    # A hide wrap on its stand (as Linear Pottery's).
    _hide_wraps(p)


@scene("layered_hides", civ="yamn", frame={"azimuth": 35, "elevation": 14})
def _yamn_layered_hides(p):
    # Layered hides with a fur collar (as Linear Pottery's thick hide wraps).
    _thick_hide_wraps(p)


@scene("red_ochre", civ="yamn", frame={"azimuth": -20, "elevation": 55, "roll": -15})
def _yamn_red_ochre(p):
    # Lumps of red ochre and the powder ground from them (as Linear Pottery's).
    _red_ochre(p)


@scene("concave_arrowheads", civ="yamn", frame={"azimuth": 0, "elevation": 70, "roll": -40})
def _yamn_concave_arrowheads(p):
    # Triangular flint arrowheads with a deep concave base.
    pale = material(
        "flint_pale",
        (150, 148, 150),
        (204, 200, 196),
        kind="voronoi",
        scale=9,
        rough=0.35,
        bump=0.6,
        specular=0.6,
        contrast=1.0,
    )
    for k, (x, y, rot) in enumerate([(-0.05, 0.03, 4), (0.0, -0.03, -6), (0.06, 0.0, 2)]):
        head = triangle_point(p, 0.075, 0.042, base_notch=0.022, seed=10 + k, mat=pale)
        place(head, (x, y, 0.0), (0, 0, 90 + rot + (k - 1) * 18))


@scene("copper_awls", civ="yamn", frame={"azimuth": 0, "elevation": 62, "roll": -32})
def _yamn_copper_awls(p):
    # Copper awls and a chisel in bone handles, a pierced strip of hide.
    cu = copper_mat()
    for y, length in [(-0.05, 0.12), (0.0, 0.1)]:
        awl = tube("awl", [(0.0, y, 0.0), (length, y, 0.0)], [0.006, 0.0012], cu, segments=8)
        handle = tube("handle", [(-0.1, y, 0.0), (0.005, y, 0.0)], [0.014, 0.012], p["bone"], segments=10)
        del awl, handle
    chisel = prism("chisel", [(0.0, -0.004), (0.11, -0.01), (0.11, 0.01), (0.0, 0.004)], 0.008, cu)
    place(chisel, (0.0, 0.06, 0.0))
    tube("chisel_handle", [(-0.1, 0.06, 0.0), (0.005, 0.06, 0.0)], [0.015, 0.013], p["bone"], segments=10)
    strip = hide_sheet(p, 0.3, 0.08, seed=5, sag=0.002)
    place(strip, (0.02, -0.12, -0.01))
    for k in range(6):
        hole = cylinder("hole", 0.004, 0.012, p["dark"], loc=(-0.08 + 0.035 * k, -0.12, -0.012))
        del hole


@scene("drawknives", civ="yamn", frame={"azimuth": -20, "elevation": 40, "roll": -15})
def _yamn_drawknives(p):
    # A flint spokeshave, a notched flake for shaving shafts, and the shaft it has trimmed, shavings curling off.
    shave = lens(
        "spokeshave",
        [(-0.05, -0.02), (0.05, -0.02), (0.045, 0.015), (0.015, 0.006), (-0.015, 0.006), (-0.045, 0.015)],
        0.012,
        p["flint_honey"],
        rings=2,
        seed=4,
    )
    place(shave, (0.0, 0.03, 0.03), (0, 0, 0), 1.6)
    tube("shaft", [(-0.25, -0.03, 0.02), (0.25, -0.03, 0.02)], 0.02, p["oak_fresh"], segments=12)
    rng = random.Random(2)
    for k in range(6):
        curl = tube(
            "shaving",
            arc_points(0.012 + 0.004 * k % 3, 0, 300, 10, z=0.0),
            0.0025,
            p["oak_fresh"],
            segments=5,
            caps=False,
        )
        place(curl, (-0.12 + 0.05 * k, -0.08 + rng.uniform(-0.02, 0.02), 0.01), (90, 0, rng.uniform(0, 180)))


# ------------------------------------------- Trypillia and Yamnaya: the technologies left on 0 A.D.'s icons


def bucranium(p, scale=1.0, mat=None):
    """A cattle skull with its horn cores, muzzle along -Y, horns spreading up and out."""
    m = mat or p["bone"]
    parts = []
    head = blob("bull_skull", 0.1 * scale, m, seed=6, squash=(0.75, 1.4, 0.55), rough=0.05)
    parts.append(head)
    muzzle = blob("muzzle", 0.06 * scale, m, seed=7, squash=(0.8, 1.2, 0.6), rough=0.05)
    place(muzzle, (0, -0.16 * scale, -0.02 * scale))
    parts.append(muzzle)
    for side in (-1, 1):
        horn = tube(
            "horn",
            [
                (side * 0.06 * scale, 0.08 * scale, 0.02 * scale),
                (side * 0.17 * scale, 0.1 * scale, 0.07 * scale),
                (side * 0.24 * scale, 0.06 * scale, 0.16 * scale),
            ],
            [0.03 * scale, 0.022 * scale, 0.006 * scale],
            m,
            segments=10,
        )
        orbit = blob("orbit", 0.025 * scale, p["dark"], seed=3, squash=(1, 0.8, 0.8), rough=0.0, subdiv=2)
        place(orbit, (side * 0.06 * scale, -0.02 * scale, 0.03 * scale))
        parts += [horn, orbit]
    return parts


def cucuteni_figurine(p, height=0.2, painted=True):
    """A Cucuteni clay figurine: a flat torso with arm stubs, broad hips, legs joined, a beaked head."""
    h = height
    body = lathe(
        "figurine",
        [
            (0.0, 0.0),
            (h * 0.08, 0.0),
            (h * 0.13, h * 0.3),
            (h * 0.17, h * 0.45),
            (h * 0.1, h * 0.6),
            (h * 0.09, h * 0.75),
            (h * 0.05, h * 0.82),
            (h * 0.06, h * 0.9),
            (h * 0.04, h * 0.98),
            (0.0, h),
        ],
        p["clay_fired"],
        segments=28,
    )
    body.scale = (1, 0.55, 1)
    parts = [body]
    for side in (-1, 1):
        parts.append(
            tube(
                "arm",
                [(side * h * 0.07, 0, h * 0.72), (side * h * 0.17, -h * 0.01, h * 0.66)],
                [h * 0.04, h * 0.025],
                p["clay_fired"],
                segments=10,
            )
        )
    if painted:
        paint = material("figurine_paint", (40, 26, 20), kind="flat", rough=0.8)
        for side in (-1, 1):
            parts.append(
                tube(
                    "spiral",
                    [
                        (side * h * (0.06 + 0.05 * math.cos(a)), -h * 0.09, h * (0.42 + 0.05 * math.sin(a)))
                        for a in [math.pi * i / 6 * side for i in range(13)]
                    ],
                    h * 0.008,
                    paint,
                    segments=5,
                    caps=False,
                )
            )
        parts.append(
            tube("belt", [(-h * 0.12, -h * 0.085, h * 0.56), (h * 0.12, -h * 0.085, h * 0.56)], h * 0.008, paint)
        )
    return parts


@scene("figurine_sets", civ="tryp", frame={"azimuth": -12, "elevation": 22})
def _tryp_figurine_sets(p):
    # A set of painted clay figurines standing together in an arc on a clay platform, as kept in the
    # assembly houses: two tall ones behind, three before them.
    disc = cylinder(
        "bench", 0.3, 0.03, material("platform", (196, 120, 70), (160, 92, 54), scale=6), loc=(0, 0.04, -0.03)
    )
    disc.scale = (1.1, 0.7, 1)
    nofit(disc)
    for x, y, h in [
        (-0.07, 0.12, 0.3),
        (0.07, 0.12, 0.3),
        (-0.16, -0.02, 0.24),
        (0.0, -0.04, 0.25),
        (0.16, -0.02, 0.24),
    ]:
        group(cucuteni_figurine(p, h, painted=True), loc=(x, y, 0), rot=(0, 0, -x * 60))


@scene("flint_arrowheads", civ="tryp", frame={"azimuth": 0, "elevation": 66, "roll": -36})
def _tryp_flint_arrowheads(p):
    # Triangular flint arrowheads with straight bases, one hafted on its shaft with sinew.
    heads = [(-0.05, 0.05, 10, p["flint"]), (0.03, 0.07, -20, p["flint_honey"]), (0.07, -0.01, 30, p["flint"])]
    for k, (x, y, rot, mat) in enumerate(heads):
        place(triangle_point(p, 0.07, 0.04, seed=20 + k, mat=mat), (x, y, 0), (0, 0, 90 + rot))
    parts = arrow(p, triangle_point(p, 0.07, 0.04, seed=30, mat=p["flint_honey"]), length=0.4)
    g = group(parts, loc=(0.0, -0.07, 0.01), rot=(0, 0, 8))
    nofit(g)
    for o in parts:
        if o.name.startswith("point"):
            o["nofit"] = False


@scene("flint_mines", civ="tryp", frame={"azimuth": -22, "elevation": 48})
def _tryp_flint_mines(p):
    # A mine shaft sunk into white chalk, a notched log ladder going down into the dark; black flint nodules
    # heaped at the rim, two split, and the antler pick that dug them.
    chalk = material("chalk", (236, 232, 220), (204, 198, 184), scale=10, rough=0.95, bump=0.4)
    block = box("chalk", (1.0, 0.8, 0.5), chalk, loc=(0, 0.05, -0.25))
    nofit(block)
    shaft = cylinder(
        "shaft",
        0.22,
        0.6,
        material("shaft_dark", (40, 36, 32), kind="flat", rough=1.0),
        loc=(-0.08, 0.1, -0.55),
        segments=40,
    )
    boolean(block, shaft)
    cylinder("depth", 0.218, 0.01, p["dark"], loc=(-0.08, 0.1, -0.12), segments=40)
    tube("ladder", [(-0.2, 0.18, -0.4), (0.06, 0.02, 0.16)], 0.03, p["oak"], segments=10)
    for k in range(4):
        t = 0.45 + 0.13 * k
        notch = box(
            "notch",
            (0.05, 0.02, 0.012),
            p["dark"],
            loc=(-0.2 + 0.26 * t, 0.18 - 0.16 * t - 0.025, -0.4 + 0.56 * t),
            rot=(0, -50, 30),
        )
        del notch
    flint_black = material(
        "flint_black", (22, 22, 26), (52, 52, 58), kind="voronoi", scale=6, rough=0.2, bump=0.4, contrast=1.0
    )
    for k, (x, y, split) in enumerate(
        [(0.22, -0.12, True), (0.32, -0.02, False), (0.14, -0.24, False), (0.3, -0.2, True), (0.24, 0.12, False)]
    ):
        nod = blob("nodule", 0.065, p["cortex"], seed=50 + k, squash=(1.3, 0.9, 0.8), rough=0.3, freq=1.0)
        if split:
            cut(nod, [((0, 0, 0), (0, 0, 1))], cap=flint_black)
        place(nod, (x, y, 0.03 if split else 0.05), (0, 0, 40 * k))
    tube(
        "antler_pick",
        [(-0.42, -0.3, 0.02), (-0.28, -0.24, 0.04), (-0.2, -0.14, 0.1)],
        [0.026, 0.022, 0.012],
        p["antler"],
        segments=12,
    )
    tube("tine", [(-0.35, -0.27, 0.03), (-0.38, -0.14, 0.05)], [0.016, 0.006], p["antler"], segments=10)


@scene("fruit_nuts", civ="tryp", frame={"azimuth": -20, "elevation": 42})
def _tryp_fruit_nuts(p):
    # Gathered fruit and nuts: a painted Cucuteni bowl of crab apples and wild pears, acorns and hazelnuts beside.
    red = material("cucuteni_red", (184, 84, 46), (156, 66, 36), scale=5, rough=0.6, bump=0.05)
    white = material("cucuteni_white", (240, 228, 206), kind="flat", rough=0.7)
    kumpf(p, 0.16, mat=red, band_mat=white, waves=4, rim=120)
    pear = material("pear", (190, 170, 70), (140, 120, 40), scale=8, rough=0.5)
    rng = random.Random(5)
    for k in range(11):
        r = 0.1 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        if k % 3 == 2:
            fruit = blob("pear", 0.034, pear, seed=k, squash=(0.9, 0.9, 1.3), rough=0.05, subdiv=3)
        else:
            fruit = blob("apple", 0.036, p["apple"], seed=k, squash=(1, 1, 0.85), rough=0.04, subdiv=3)
        place(fruit, (r * math.cos(a), r * math.sin(a), 0.2 + rng.uniform(0, 0.03)))
    acorn_cap = material("acorn_cap", (104, 84, 52), (70, 54, 34), scale=40, rough=0.9, bump=0.6)
    acorn = material("acorn", (150, 110, 50), (120, 84, 36), scale=6, rough=0.4)
    for k in range(6):
        x, y = 0.24 + rng.uniform(-0.05, 0.05), -0.12 + rng.uniform(-0.05, 0.05)
        nut = blob("acorn", 0.016, acorn, seed=60 + k, squash=(1, 1, 1.5), rough=0.03, subdiv=2)
        cap = blob("cap", 0.017, acorn_cap, seed=70 + k, squash=(1, 1, 0.6), rough=0.1, subdiv=2)
        place(nut, (x, y, 0.022))
        place(cap, (x, y, 0.04))
    for k in range(7):
        nut = blob("hazel", 0.018, p["hazel"], seed=50 + k, squash=(1, 1, 1.2), rough=0.05, subdiv=2)
        place(nut, (-0.24 + rng.uniform(-0.05, 0.05), -0.14 + rng.uniform(-0.05, 0.05), 0.018))


@scene("ground_stone", civ="tryp", frame={"azimuth": -22, "elevation": 36, "roll": -8})
def _tryp_ground_stone(p):
    # Ground stone: a sandstone grinding slab with a shaft-hole axe being ground on it, sand and water, a round
    # hammerstone beside.
    slab = blob("slab", 0.26, p["sandstone"], seed=8, squash=(1.2, 0.8, 0.18), rough=0.06)
    cut(slab, [((0, 0, 0.02), (0, 0, 1))], cap=material("ground_face", (150, 128, 100), (120, 100, 76), scale=20))
    nofit(slab)
    stone = material("axe_serp", (84, 110, 86), (40, 56, 44), scale=14, rough=0.25, bump=0.2, coat=0.5)
    axe = shaft_hole_axe(stone, blade=0.2, width=0.09, collar=0.042, butt=0.07, hammer=True)
    group(axe, loc=(-0.02, 0.0, 0.065), rot=(90, 0, 20))
    hammer = blob(
        "hammerstone",
        0.065,
        material("quartzite", (220, 210, 196), (170, 160, 150), scale=12),
        seed=3,
        squash=(1, 0.95, 0.9),
        rough=0.05,
    )
    place(hammer, (0.2, -0.13, 0.08))


@scene("hammerstones", civ="tryp", frame={"azimuth": -24, "elevation": 34, "roll": -8})
def _tryp_hammerstones(p):
    # Three rounded quartzite hammerstones, their ends battered flat, on a block of sandstone they are breaking:
    # a split face and the chips struck from it.
    block = blob("block", 0.24, p["sandstone"], seed=12, squash=(1.1, 0.9, 0.55), rough=0.08)
    cut(
        block,
        [((0.1, 0, 0), (1, 0.2, 0.1))],
        cap=material("split_face", (198, 168, 132), (160, 130, 98), scale=18, rough=0.9, bump=0.6),
    )
    nofit(block)
    quartzite = material("quartzite", (220, 210, 196), (170, 160, 150), scale=12, rough=0.7, bump=0.4)
    for k, (x, y, z, r) in enumerate([(0.2, -0.1, 0.06, 0.06), (0.06, -0.2, 0.05, 0.052), (0.26, 0.06, 0.05, 0.048)]):
        stone = blob("hammerstone", r, quartzite, seed=20 + k, squash=(1.15, 0.95, 0.9), rough=0.05)
        cut(stone, [((r * 0.95, 0, 0), (1, 0, 0))])
        place(stone, (x, y, z), (0, 0, 30 * k - 20))
    rng = random.Random(9)
    for k in range(7):
        chip = knapped_stone("chip", 0.025 + rng.uniform(0, 0.015), p["sandstone"], seed=40 + k)
        place(
            chip, (0.16 + rng.uniform(-0.08, 0.12), -0.02 + rng.uniform(-0.2, 0.1), 0.01), (0, 0, rng.uniform(0, 360))
        )


@scene("ore_crushers", civ="tryp", frame={"azimuth": -20, "elevation": 30, "roll": -6})
def _tryp_ore_crushers(p):
    # A heavy grooved stone crusher on a flat anvil stone, beside lumps of green copper ore crushed to grit.
    anvil = blob("anvil", 0.25, p["sandstone"], seed=5, squash=(1.2, 0.9, 0.22), rough=0.05)
    cut(anvil, [((0, 0, 0.03), (0, 0, 1))], cap=material("anvil_face", (150, 128, 100), (120, 100, 76), scale=20))
    nofit(anvil)
    granite = material("crusher", (120, 116, 110), (70, 66, 62), kind="voronoi", scale=16, rough=0.8, bump=0.5)
    crusher = blob("crusher", 0.1, granite, seed=7, squash=(1.5, 0.95, 0.9), rough=0.04)
    groove = cylinder("groove", 0.105, 0.02, p["cord"], rot=(0, 90, 0))
    groove.scale = (0.95, 0.92, 1)
    group([crusher, groove], loc=(-0.06, -0.02, 0.12), rot=(0, 0, -20))
    ore = material("malachite", (40, 140, 96), (18, 80, 60), kind="voronoi", scale=22, rough=0.5, bump=0.6)
    rng = random.Random(3)
    for k in range(9):
        lump = blob("ore", 0.022 + rng.uniform(0, 0.02), ore, seed=60 + k, rough=0.2, subdiv=2)
        place(lump, (0.12 + rng.uniform(-0.05, 0.1), -0.12 + rng.uniform(-0.06, 0.1), 0.045))


@scene("spear_points", civ="tryp", frame={"azimuth": 0, "elevation": 64, "roll": -30})
def _tryp_spear_points(p):
    # Broad leaf-shaped flint spear points, one hafted on its hazel shaft with a sinew binding.
    def leaf(mat, seed, length=0.16, width=0.065):
        n = 16
        outline = []
        for i in range(n):
            t = i / (n - 1)
            outline.append((-length / 2 + length * t, -width / 2 * math.sin(math.pi * t**0.8) - 0.002))
        outline.append((length / 2 + 0.004, 0))
        for i in range(n - 1, -1, -1):
            t = i / (n - 1)
            outline.append((-length / 2 + length * t, width / 2 * math.sin(math.pi * t**0.8) + 0.002))
        return lens("point", outline, 0.012, mat, rings=2, ridge=(0.85, 0.08), seed=seed)

    place(leaf(p["flint"], 50), (-0.03, 0.08, 0.0), (0, 0, 8))
    place(leaf(p["flint_honey"], 51, 0.14, 0.058), (0.08, 0.03, 0.0), (0, 0, -12))
    head = leaf(p["flint"], 52)
    head.location = (0.06, 0, 0)
    shaft = tube("shaft", [(-0.6, 0, 0), (0.0, 0, 0)], 0.011, p["hazel"], segments=10)
    binding = tube("binding", [(-0.04, 0, 0), (0.005, 0, 0)], 0.014, p["cord"], segments=10)
    nofit(shaft, binding)
    group([shaft, binding, head], loc=(0.04, -0.09, 0.012), rot=(0, 0, 6))


@scene("hearth_care", civ="tryp", frame={"azimuth": -20, "elevation": 22})
def _tryp_hearth_care(p):
    # A domed clay oven on the red-plastered floor, the fire burning in its mouth, logs ready beside it.
    clay = material("oven_clay", (198, 150, 104), (160, 112, 74), scale=7, rough=0.95, bump=0.5)
    floor = material("red_floor", (172, 66, 42), (140, 50, 32), scale=6, rough=0.9)
    box("floor", (1.0, 0.8, 0.04), floor, loc=(0, 0, -0.02))
    dome = lathe(
        "oven",
        [(0.0, 0.0), (0.3, 0.0), (0.3, 0.08), (0.26, 0.2), (0.17, 0.3), (0.0, 0.34)],
        clay,
        segments=40,
    )
    mouth = cylinder("mouth", 0.1, 0.3, p["dark"], loc=(0, -0.15, 0.0), rot=(90, 0, 0), segments=24)
    mouth.scale = (1, 1.3, 1)
    boolean(dome, mouth)
    inside = cylinder("inside", 0.27, 0.25, p["dark"], loc=(0, 0, 0.0), segments=32)
    boolean(dome, inside)
    group(flame(p, 0.16, seed=6), loc=(0, -0.2, 0.0))
    for k in range(3):
        group(log(p, 0.36, 0.025), loc=(0.28, -0.28 + 0.06 * k, 0.025 + 0.002 * k), rot=(0, 0, 70 + 6 * k))


@scene("herbal_remedies", civ="tryp", frame={"azimuth": -18, "elevation": 26})
def _tryp_herbal_remedies(p):
    # Bundles of herbs tied with cord and laid to dry, a small painted cup of infusion.
    rng = random.Random(8)
    greens = [
        material("herb_sage", (120, 140, 100), (90, 110, 76), scale=12, rough=0.8),
        material("herb_green", (78, 122, 58), (52, 90, 40), scale=12, rough=0.8),
        material("herb_flower", (214, 190, 70), (180, 150, 40), scale=12, rough=0.8),
    ]
    for b, (bx, by, rot) in enumerate([(-0.02, 0.07, 25), (0.04, -0.08, -5)]):
        parts = []
        for k in range(12):
            a = -0.45 + 0.9 * k / 11 + rng.uniform(-0.04, 0.04)
            tip = (0.32 * math.cos(a), math.sin(a) * 0.32, rng.uniform(0.0, 0.06))
            parts.append(tube("stem", [(0, 0, 0), tip], 0.0035, p["straw"], segments=5))
            for i in range(8):
                t = 0.3 + 0.09 * i
                leaf = lens(
                    "leaf",
                    ellipse(0.04, 0.016, 12),
                    0.004,
                    greens[(k + b) % 2],
                    rings=2,
                    ridge=(0.9, 0.05),
                    seed=k * 6 + i,
                )
                place(
                    leaf, (tip[0] * t, tip[1] * t, tip[2] * t + 0.004), (0, 0, math.degrees(a) + (40 if i % 2 else -40))
                )
                parts.append(leaf)
            if k % 3 == 0:
                for i in range(4):
                    fl = blob("flower", 0.008, greens[2], seed=k * 4 + i, rough=0.3, subdiv=2)
                    place(fl, (tip[0] + rng.uniform(-0.015, 0.01), tip[1] + rng.uniform(-0.01, 0.01), tip[2] + 0.005))
                    parts.append(fl)
        parts.append(tube("tie", arc_points(0.022, 0, 360, 16, z=0.0), 0.006, p["cord"], segments=6, caps=False))
        parts[-1].rotation_euler = (0, math.radians(90), 0)
        parts[-1].location = (0.06, 0, 0.005)
        group(parts, loc=(bx - 0.18, by, 0.01), rot=(0, 0, rot))
    red = material("cucuteni_red", (184, 84, 46), (156, 66, 36), scale=5, rough=0.6, bump=0.05)
    cup = vessel("cup", [(0.0, 0.0), (0.04, 0.0), (0.06, 0.03), (0.065, 0.08)], red, wall=0.006)
    place(cup, (0.2, 0.14, 0), (0, 0, 0), 1.4)
    cylinder(
        "infusion", 0.081, 0.003, material("infusion", (110, 96, 40), kind="flat", rough=0.1), loc=(0.2, 0.14, 0.1)
    )


@scene("household_pigs", civ="tryp", frame={"azimuth": -30, "elevation": 26})
def _tryp_household_pigs(p):
    # Pigs at the house: two pigs nosing at a trough of household scraps by a clay house wall.
    actor("fauna/neolithic/pig.xml", (-0.9, 0.4, 0), heading=70, prefer=("russet",), scale=1.15)
    actor("fauna/neolithic/pig.xml", (1.0, -0.6, 0), heading=200, prefer=("dark",), scale=1.15)
    trough = vessel("trough", [(0.0, 0.0), (0.5, 0.0), (0.7, 0.25), (0.75, 0.35)], p["clay_fired"], wall=0.06)
    place(trough, (0.4, 1.0, 0))
    scraps = blob(
        "scraps",
        0.6,
        material("scraps", (120, 100, 60), (80, 70, 40), scale=20, rough=0.9, bump=0.8),
        seed=3,
        squash=(1, 1, 0.25),
        rough=0.3,
    )
    place(scraps, (0.4, 1.0, 0.28))
    daub = material("tryp_daub", (210, 176, 136), (176, 140, 102), scale=7, rough=0.95, bump=0.5)
    wall = box("wall", (9, 0.6, 3.2), daub, loc=(0, 3.2, 1.6))
    nofit(wall)


@scene("household_workers", civ="tryp", frame={"azimuth": -28, "elevation": 12})
def _tryp_household_workers(p):
    # The household: a woman and a man of the house before their two-storey clay house.
    house = trypillia_house(p, 0.8, 0.46, 0.26, storeys=1)
    g = group(house, loc=(0, 4.5, 0), rot=(0, 0, 0), scale=12)
    nofit(g)
    actor("units/neolithic/tryp/worker_female.xml", (-1.0, 0, 0), heading=20)
    actor("units/neolithic/tryp/worker_male.xml", (1.1, -0.4, 0), heading=-15)


@scene("intensive_cattle", civ="tryp", frame={"azimuth": -25, "elevation": 30})
def _tryp_intensive_cattle(p):
    # Cattle kept close: three cows crowded in a small fenced pasture of trodden ground.
    g = ground_block("ground", (9, 7.5, 0.4), p["grass"])
    nofit(g)
    yard = material("yard", (110, 86, 58), (84, 64, 44), scale=2, rough=1)
    nofit(box("trodden", (5.6, 5.0, 0.02), yard, loc=(0, 0, 0.0)))
    ring = [(-2.8 + 5.6 * t, -2.5) for t in [i / 7 for i in range(8)]]
    ring += [(2.8, -2.5 + 5.0 * t) for t in [i / 6 for i in range(1, 7)]]
    ring += [(-2.8, -2.5 + 5.0 * t) for t in [i / 6 for i in range(1, 7)]]
    posts_row(p, ring, 1.3, 0.1, seed=4)
    for y in (0.5, 1.0):
        tube("rail", [(-2.8, -2.5, y), (2.8, -2.5, y)], 0.06, p["oak"], segments=6)
        tube("rail", [(2.8, -2.5, y), (2.8, 2.5, y)], 0.06, p["oak"], segments=6)
        tube("rail", [(-2.8, -2.5, y), (-2.8, 2.5, y)], 0.06, p["oak"], segments=6)
    actor("fauna/neolithic/cow.xml", (-1.0, 0.8, 0), heading=60, prefer=("red_brown",), scale=0.85)
    actor("fauna/neolithic/cow.xml", (1.2, 1.0, 0), heading=140, prefer=("black",), scale=0.85)
    actor("fauna/neolithic/cow.xml", (0.3, -1.1, 0), heading=20, prefer=("fawn",), scale=0.85)


@scene("leather_bags", civ="tryp", frame={"azimuth": -22, "elevation": 22})
def _tryp_leather_bags(p):
    # Tanned leather bags: a full shoulder bag with its flap laced down and a strap, a smaller pouch beside.
    leather = material("tanned", (150, 92, 52), (108, 62, 34), scale=10, rough=0.6, bump=0.3, coat=0.2)
    dark = material("tanned_dark", (96, 58, 34), (70, 40, 24), scale=10, rough=0.6, bump=0.3)
    body = blob("bag", 0.2, leather, seed=4, squash=(1.0, 0.45, 1.0), rough=0.06)
    cut(body, [((0, 0, 0.17), (0, 0, 1))])
    place(body, (0, 0, 0.19))
    flap = blob("flap", 0.19, dark, seed=5, squash=(1.02, 0.5, 0.55), rough=0.03)
    cut(flap, [((0, 0, 0.0), (0, 0, -1))])
    place(flap, (0, -0.005, 0.25), (180, 0, 0))
    place(flap, (0, -0.005, 0.37), (0, 0, 0))
    for k in range(5):
        x = -0.12 + 0.06 * k
        tube("lace", [(x, -0.095, 0.17), (x, -0.1, 0.22)], 0.006, p["cord"], segments=6)
    strap = [(-0.18 + 0.36 * t, 0.0, 0.34 + 0.32 * math.sin(math.pi * t)) for t in [i / 16 for i in range(17)]]
    tube("strap", strap, 0.016, dark, segments=8)
    pouch = blob("pouch", 0.1, leather, seed=9, squash=(1.0, 0.8, 1.1), rough=0.08)
    place(pouch, (0.3, -0.12, 0.1))
    tube("neck", arc_points(0.035, 0, 360, 16, z=0.0), 0.009, p["cord"], segments=6, caps=False).location = (
        0.3,
        -0.12,
        0.2,
    )


@scene("long_blade_cores", civ="tryp", frame={"azimuth": -20, "elevation": 30, "roll": -8})
def _tryp_long_blade_cores(p):
    # A tall prepared core, faceted all round by the blades taken off it, and three long blades beside it.
    core = lathe(
        "core",
        [(0.0, 0.0), (0.02, 0.0), (0.045, 0.08), (0.058, 0.2), (0.06, 0.26), (0.0, 0.27)],
        p["flint"],
        segments=9,
        smooth=False,
    )
    place(core, (-0.06, 0.04, 0.0), (0, 0, 15))
    cortex_top = cylinder("platform", 0.058, 0.006, p["cortex"], loc=(-0.06, 0.04, 0.262), segments=9, smooth=False)
    del cortex_top
    for k in range(3):
        b = flint_blade(
            p, length=0.3 - 0.03 * k, width=0.04, seed=k + 3, mat=p["flint_honey"] if k == 1 else p["flint"]
        )
        place(b, (0.06 + 0.055 * k, -0.02 - 0.015 * k, 0.12), (0, -62, 80 + 6 * k))


@scene("manuring", civ="tryp", frame={"azimuth": -25, "elevation": 38})
def _tryp_manuring(p):
    # Manured soil, rows of grain and a heap of dung (as Linear Pottery's).
    _manured_plots(p)


@scene("neighbourhood_autonomy", civ="tryp", frame={"azimuth": -20, "elevation": 50})
def _tryp_neighbourhood_autonomy(p):
    # A neighbourhood of its own: a cluster of houses gathered round their assembly house, the open yard before it.
    g = ground_block("ground", (3.0, 2.6, 0.08), p["grass"])
    nofit(g)
    yard = material("yard", (176, 148, 108), (150, 124, 88), scale=4, rough=1)
    disc = cylinder("square", 0.4, 0.006, yard, loc=(0, -0.1, 0), segments=40)
    disc.scale = (1.4, 1.0, 1.0)
    group(trypillia_house(p, 0.8, 0.5, 0.26, horns=True), loc=(0, 0.25, 0), rot=(0, 0, 90), scale=0.7)
    for k in range(7):
        a = math.radians(-20 + k * 36.7)
        x, y = 0.85 * math.cos(a), 0.62 * math.sin(a) + 0.05
        group(trypillia_house(p, 0.8, 0.5, 0.26), loc=(x, y, 0), rot=(0, 0, math.degrees(a) + 90), scale=0.4)


@scene("ox_traction", civ="tryp", frame={"azimuth": -35, "elevation": 22})
def _tryp_ox_traction(_p):
    # A pair of oxen on a pole hauling a loaded sledge, seen from ahead.
    actor("units/neolithic/tryp/ox_sledge.xml", (0, 0, 0), heading=0)


@scene("palisaded_bank", civ="tryp", frame={"azimuth": -25, "elevation": 26})
def _tryp_palisaded_bank(p):
    # A ditch, and on its bank a palisade of pointed stakes: the enclosure in section.
    g = ground_block("ground", (1.6, 1.2, 0.2), p["fill"], top_mat=p["grass"])
    del g
    ditch = tube("ditch", [(-0.85, -0.3, 0.0), (0.85, -0.3, 0.0)], 0.13, p["dark"], segments=12)
    ditch.scale = (1, 1, 0.5)
    bank = prism("bank", [(-0.2, 0.0), (0.2, 0.0), (0.08, 0.14), (-0.08, 0.14)], 1.6, p["fill"])
    place(bank, (0, -0.02, 0.0), (90, 0, 90))
    grass_top = prism("bank_top", [(-0.21, 0.0), (0.21, 0.0), (0.09, 0.145), (-0.09, 0.145)], 1.58, p["grass"])
    place(grass_top, (0, -0.02, 0.004), (90, 0, 90))
    xs = [-0.76 + i * 0.068 for i in range(23)]
    for post in posts_row(p, [(x, -0.02) for x in xs], 0.44, 0.03, seed=5):
        post.location.z += 0.1
    tube("rail", [(-0.78, 0.02, 0.46), (0.78, 0.02, 0.46)], 0.012, p["oak_dark"], segments=6)


@scene("radial_streets", civ="tryp", frame={"azimuth": 0, "elevation": 34})
def _tryp_radial_streets(p):
    # A street running out from the centre between the house rings: rows of houses on either side.
    g = ground_block("ground", (2.4, 2.4, 0.08), p["grass"])
    nofit(g)
    street = material("street", (176, 148, 108), (150, 124, 88), scale=4, rough=1)
    box("street", (0.16, 2.2, 0.006), street, loc=(0, 0.0, 0.0))
    for ring, r in enumerate((0.45, 0.8, 1.15)):
        for k in range(-3, 4):
            if k == 0:
                continue
            a = math.radians(90 + k * (22 - ring * 5))
            x, y = r * math.cos(a), r * math.sin(a) - 0.9
            house = trypillia_house(p, 0.22, 0.13, 0.08)
            group(house, loc=(x, y, 0), rot=(0, 0, math.degrees(a) + 90))


@scene("repainted_floors", civ="tryp", frame={"azimuth": -25, "elevation": 30})
def _tryp_repainted_floors(p):
    # A house floor in section: coat over coat of red plaster; a bowl of red paint and a brush on top.
    coats = [
        material("coat_red", (184, 62, 40), (150, 48, 30), scale=8, rough=0.85),
        material("coat_pale", (224, 196, 156), (196, 168, 128), scale=8, rough=0.9),
    ]
    box("base", (0.8, 0.5, 0.1), p["clay_fired"], loc=(0, 0, 0.05))
    z = 0.1
    for k in range(6):
        t = 0.018
        box("coat", (0.8 - 0.03 * k, 0.5 - 0.02 * k, t), coats[k % 2], loc=(0.015 * k, 0.01 * k, z + t / 2))
        z += t
    box("top", (0.62, 0.38, 0.012), coats[0], loc=(0.09, 0.06, z + 0.006))
    z += 0.012
    bowl = vessel("paint_bowl", [(0.0, 0.0), (0.05, 0.0), (0.08, 0.04), (0.09, 0.07)], p["clay_fired"], wall=0.008)
    place(bowl, (0.18, 0.1, z))
    cylinder(
        "paint", 0.082, 0.004, material("red_paint", (176, 40, 26), kind="flat", rough=0.3), loc=(0.18, 0.1, z + 0.06)
    )
    brush = tube("brush", [(-0.1, -0.05, z + 0.01), (0.12, 0.04, z + 0.09)], 0.009, p["oak"], segments=8)
    del brush
    tube("bristles", [(-0.16, -0.07, z + 0.008), (-0.1, -0.05, z + 0.01)], [0.008, 0.016], p["straw"], segments=8)
    stroke = box(
        "stroke",
        (0.2, 0.05, 0.003),
        material("red_paint", (176, 40, 26), kind="flat", rough=0.3),
        loc=(-0.08, -0.08, z + 0.0015),
        rot=(0, 0, 20),
    )
    del stroke


@scene("retouched_points", civ="tryp", frame={"azimuth": 0, "elevation": 66, "roll": -34})
def _tryp_retouched_points(p):
    # Points made on blades: the edges retouched with small regular scars to a sharp point.
    rng = random.Random(4)
    grey = material(
        "flint_grey", (46, 48, 56), (92, 94, 104), kind="voronoi", scale=9, rough=0.3, bump=0.5, contrast=1.0
    )
    for k, (x, y, rot, mat) in enumerate(
        [(-0.035, 0.05, 6, grey), (0.03, -0.005, -4, p["flint_honey"]), (0.0, -0.065, 2, grey)]
    ):
        n = 18
        length, width = 0.17, 0.05
        outline = []
        for i in range(n):
            t = i / (n - 1)
            w = width / 2 * (1 - t**2.6) * (1 + 0.08 * math.sin(t * 60 + k)) + 0.001
            outline.append((-length / 2 + length * t, -w))
        outline.append((length / 2 + 0.006, 0))
        for i in range(n - 1, -1, -1):
            t = i / (n - 1)
            w = width / 2 * (1 - t**2.6) * (1 + 0.08 * math.sin(t * 60 + k + 1)) + 0.001
            outline.append((-length / 2 + length * t, w))
        pt = lens("point", outline, 0.01, mat, rings=2, ridge=(0.9, 0.05), seed=40 + k)
        place(pt, (x, y, 0.0), (0, 0, rot + rng.uniform(-2, 2)))


@scene("rites_at_ruin", civ="tryp", frame={"azimuth": -22, "elevation": 28})
def _tryp_rites_at_ruin(p):
    # The ruin of a burnt house: fired orange clay rubble and charred timbers, a cattle skull laid on it.
    burnt = material("burnt_clay", (210, 104, 56), (150, 64, 34), scale=9, rough=0.95, bump=0.6)
    g = ground_block("ground", (1.4, 1.0, 0.06), p["soil"])
    nofit(g)
    rng = random.Random(3)
    for k in range(16):
        lump = knapped_stone("rubble", rng.uniform(0.06, 0.12), burnt, seed=k, squash=(1.3, 1.0, 0.6), cuts=6)
        place(
            lump, (rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.35), rng.uniform(0.0, 0.05)), (0, 0, rng.uniform(0, 180))
        )
    for k in range(3):
        tube(
            "charred",
            [(-0.5 + 0.2 * k, 0.3, 0.02), (-0.1 + 0.25 * k, -0.2 + 0.1 * k, 0.12 + 0.05 * k)],
            0.035,
            p["charcoal"],
            segments=10,
        )
    group(bucranium(p, 1.3), loc=(0.05, -0.05, 0.16), rot=(10, 0, 15))


@scene("serrated_sickles", civ="tryp", frame={"azimuth": 0, "elevation": 64, "roll": -24})
def _tryp_serrated_sickles(p):
    # A sickle of the late kind: one long flint blade, its edge serrated, set along a curved wooden haft.
    haft = [(-0.22 + 0.44 * t, 0.06 * math.sin(math.pi * t) - 0.03 * t, 0.0) for t in [i / 16 for i in range(17)]]
    tube("haft", [*haft, (0.27, 0.02, 0.0)], 0.02, p["oak"], segments=12)
    tube("grip", [(-0.33, -0.02, 0.0), (-0.21, 0.0, 0.0)], 0.024, p["hide_dark"], segments=12)
    outline = []
    n = 40
    for i in range(n + 1):
        t = i / n
        x = -0.18 + 0.4 * t
        tooth = 0.006 if i % 2 else 0.0
        outline.append((x, -0.03 - tooth))
    outline += [(0.22, -0.012), (-0.18, -0.012)]
    blade = prism("blade", outline[::-1], 0.008, p["flint_honey"])
    place(blade, (0.0, 0.035, 0.002), (0, 0, 2))
    for k in range(5):
        e = ear(p, length=0.1, seed=k, stem=0.3)
        group(e, loc=(0.05 + 0.04 * k, 0.12 + 0.01 * k, -0.02), rot=(-80, 0, -15 + 8 * k))


@scene("shell_copper", civ="tryp", frame={"azimuth": 0, "elevation": 60, "roll": -14})
def _tryp_shell_copper(p):
    # Exchange goods: a Spondylus valve, copper spiral bracelets and a string of copper beads.
    place(spondylus_valve(p, seed=3), (-0.08, 0.04, 0), (0, 0, 20))
    cu = copper_mat()
    for k in range(2):
        pts = []
        for i in range(97):
            a = 2 * math.pi * 2.5 * i / 96
            pts.append((0.055 * math.cos(a), 0.055 * math.sin(a), 0.007 * i / 96 * 2.5))
        coil = tube("bracelet", pts, 0.007, cu, segments=8)
        place(coil, (0.1 + 0.03 * k, 0.07 - 0.1 * k, 0.0), (10, 0, 40 * k))
    for k in range(12):
        a = math.radians(190 + k * 14)
        bead = cylinder("bead", 0.011, 0.012, cu, segments=12)
        place(bead, (0.0 + 0.13 * math.cos(a), -0.02 + 0.1 * math.sin(a), 0.0), (0, 90, math.degrees(a) + 90))


@scene("storage_jars", civ="tryp", frame={"azimuth": -18, "elevation": 18})
def _tryp_storage_jars(p):
    # Large painted storage jars on the house's clay ledge, grain heaped in the open one.
    ledge = box(
        "ledge", (1.0, 0.36, 0.08), material("platform", (196, 120, 70), (160, 92, 54), scale=6), loc=(0, 0, 0.04)
    )
    nofit(ledge)
    group(cucuteni_pot(p, 0.5, name="jar_a"), loc=(-0.2, 0.05, 0.08))
    group(cucuteni_pot(p, 0.42, name="jar_b"), loc=(0.18, 0.02, 0.08))
    grain = blob("grain", 0.085, p["grain"], seed=2, squash=(1, 1, 0.5), rough=0.15)
    place(grain, (0.18, 0.02, 0.08 + 0.42))


@scene("stubble_burning", civ="tryp", frame={"azimuth": -25, "elevation": 30})
def _tryp_stubble_burning(p):
    # A harvested field fired: rows of stubble, a line of flames across it, black burnt ground behind.
    g = ground_block("field", (1.4, 1.0, 0.1), p["soil"])
    nofit(g)
    box("burnt", (1.4, 0.45, 0.004), p["charcoal"], loc=(0, 0.27, 0.002))
    rng = random.Random(6)
    for row in range(7):
        y = -0.45 + row * 0.08
        for k in range(16):
            x = -0.66 + k * 0.088 + rng.uniform(-0.01, 0.01)
            tube("stubble", [(x, y, 0), (x + rng.uniform(-0.01, 0.01), y, 0.05)], 0.006, p["straw"], segments=4)
    for k in range(6):
        group(flame(p, rng.uniform(0.22, 0.34), seed=k), loc=(-0.6 + k * 0.24, 0.02 + rng.uniform(-0.03, 0.03), 0))


@scene("volhynian_flint", civ="tryp", frame={"azimuth": -20, "elevation": 40, "roll": -10})
def _tryp_volhynian_flint(p):
    # Volhynian flint carried far: big black-grey nodules with a white cortex, one split, and a bundle of large
    # blanks tied with cord for the road.
    flint_black = material(
        "flint_black", (34, 36, 42), (70, 72, 80), kind="voronoi", scale=6, rough=0.2, bump=0.4, contrast=1.0
    )
    for k, (x, y) in enumerate([(-0.18, 0.08), (-0.02, 0.14)]):
        nod = blob("nodule", 0.1, p["cortex"], seed=60 + k, squash=(1.3, 0.9, 0.8), rough=0.3, freq=1.0)
        if k == 0:
            cut(nod, [((0, 0, 0), (0, 0, 1))], cap=flint_black)
        place(nod, (x, y, 0.04 if k == 0 else 0.07))
    blanks = []
    for k in range(4):
        b = flint_blade(p, length=0.3, width=0.055, seed=k + 9, mat=p["flint"])
        place(b, (0.0, -0.03 * k + 0.045, 0.012 + 0.006 * (k % 2)), (0, 0, 0))
        blanks.append(b)
    for x in (-0.06, 0.06):
        ring = tube("tie", arc_points(0.075, 0, 360, 20, z=0.0), 0.006, p["cord"], segments=6, caps=False)
        place(ring, (x, 0.0, 0.015), (0, 90, 0), (1.0, 1.0, 0.35))
        blanks.append(ring)
    group(blanks, loc=(0.06, -0.12, 0.0), rot=(0, 0, 25), scale=1.2)


@scene("woven_cloth", civ="tryp", frame={"azimuth": -18, "elevation": 10})
def _tryp_woven_cloth(p):
    # A warp-weighted loom: two uprights and a beam, the woven cloth at the top, the warp hanging down to rows of
    # clay loom weights.
    for x in (-0.4, 0.4):
        tube("upright", [(x, 0.05, 0.0), (x, 0.0, 1.0)], 0.022, p["oak"], segments=10)
    tube("beam", [(-0.46, 0.0, 0.94), (0.46, 0.0, 0.94)], 0.025, p["oak_dark"], segments=12)
    cloth = material("cloth", (214, 196, 160), (180, 160, 124), scale=60, rough=0.95, bump=0.4)
    stripe = material("cloth_stripe", (150, 60, 40), kind="flat", rough=0.9)
    box("cloth", (0.72, 0.01, 0.3), cloth, loc=(0, -0.025, 0.77))
    for z in (0.68, 0.72, 0.84):
        box("stripe", (0.72, 0.012, 0.012), stripe, loc=(0, -0.025, z))
    tube("shed_rod", [(-0.44, -0.04, 0.5), (0.44, -0.04, 0.5)], 0.01, p["oak"], segments=8)
    weight_clay = material("loom_weight", (176, 126, 84), (140, 96, 60), scale=8, rough=0.9)
    for k in range(9):
        x = -0.34 + k * 0.085
        tube("warp", [(x, -0.025, 0.62), (x, -0.03 + 0.012 * (k % 2), 0.2)], 0.003, p["linen"], segments=4)
        w = lathe(
            "weight",
            [(0.0, 0.0), (0.03, 0.0), (0.025, 0.06), (0.012, 0.11), (0.0, 0.115)],
            weight_clay,
            segments=4,
            smooth=False,
        )
        place(w, (x, -0.03 + 0.012 * (k % 2), 0.09), (0, 0, 45))


@scene("tall_robust", civ="yamn", frame={"azimuth": -15, "elevation": 4})
def _yamn_tall_robust(_p):
    # A tall, broad Yamnaya man seen from low down, beside a man of ordinary height.
    actor("units/neolithic/yamn/mace.xml", (0.0, 0.0, 0), heading=-10, scale=1.15)
    actor("units/neolithic/yamn/herder_male.xml", (-1.6, 1.4, 0), heading=15, scale=0.92)


def biface(p, length=0.24, width=0.07, mat=None, seed=0, tang=False):
    """A large bifacial flint knife or dart head: a long leaf, flaked both faces to a central ridge (X = length)."""
    n = 16
    outline = []
    for i in range(n):
        t = i / (n - 1)
        x = -length / 2 + length * t
        w = width / 2 * math.sin(math.pi * min(1.0, 0.08 + t * 0.95)) ** 0.8
        if tang and t < 0.18:
            w = width * 0.14
        outline.append((x, -w))
    outline.append((length / 2 + 0.004, 0.0))
    for i in range(n - 1, -1, -1):
        t = i / (n - 1)
        x = -length / 2 + length * t
        w = width / 2 * math.sin(math.pi * min(1.0, 0.08 + t * 0.95)) ** 0.8
        if tang and t < 0.18:
            w = width * 0.14
        outline.append((x, w))
    return lens("biface", outline, width * 0.26, mat or p["flint"], rings=4, ridge=(0.95, 0.1), seed=seed)


@scene("ancestor_cult", civ="yamn", frame={"azimuth": -22, "elevation": 22})
def _yamn_ancestor_cult(p):
    # Offerings at the ancestors' mound: a stela at the kurgan's foot, a pot and an ox skull laid before it, red
    # ochre spilled on the ground.
    mound = kurgan(p, 1.3, 0.5, seed=12)
    place(mound, (0.2, 1.0, 0))
    nofit(mound)
    g = blob("ground", 1.4, p["grass"], seed=2, squash=(1.0, 0.8, 0.03), rough=0.05)
    nofit(g)
    slab = prism(
        "stela",
        [(-0.14, 0), (0.14, 0), (0.15, 0.5), (0.1, 0.58), (0.0, 0.62), (-0.1, 0.58), (-0.15, 0.5)][::-1],
        0.07,
        p["granite"],
    )
    place(slab, (-0.05, 0.12, 0), (90, 0, 0))
    groove = material("groove", (54, 50, 46), kind="flat", rough=1.0)
    tube("belt", [(-0.15, 0.08, 0.26), (0.05, 0.08, 0.26)], 0.01, groove, segments=6)
    group(bucranium(p, 0.9), loc=(0.22, -0.12, 0.06), rot=(15, 0, -20))
    group(yamn_pot(p, 0.22), loc=(-0.3, -0.12, 0))
    ochre = blob("ochre", 0.14, p["ochre"], seed=4, squash=(1.2, 0.8, 0.05), rough=0.2)
    place(ochre, (0.0, -0.22, 0.0))


@scene("bifacial_knapping", civ="yamn", frame={"azimuth": -15, "elevation": 46, "roll": -18})
def _yamn_bifacial_knapping(p):
    # Bifacial knapping: a half-made flint biface, the antler billet that thins it, flakes struck off around.
    place(biface(p, 0.26, 0.09, mat=p["flint_honey"], seed=3), (0.0, 0.02, 0.02), (0, 0, 10))
    tube(
        "billet",
        [(-0.05, -0.22, 0.03), (0.12, -0.1, 0.04), (0.2, -0.05, 0.06)],
        [0.02, 0.024, 0.03],
        p["antler"],
        segments=12,
    )
    rng = random.Random(5)
    for k in range(7):
        a = rng.uniform(0, 2 * math.pi)
        flake = lens("flake", ellipse(0.022, 0.016, 10), 0.004, p["flint_honey"], rings=2, seed=k)
        place(flake, (0.03 + 0.2 * math.cos(a), 0.02 + 0.13 * math.sin(a), 0.002), (0, 0, rng.uniform(0, 180)))


@scene("caucasian_exchange", civ="yamn", frame={"azimuth": -18, "elevation": 34})
def _yamn_caucasian_exchange(p):
    # Goods from over the Caucasus laid out on a hide: a porphyrite mace head, an arsenical copper dagger and a
    # burnished pot of Maikop shape.
    hide = hide_sheet(p, 0.8, 0.6, seed=4, sag=0.004)
    place(hide, (0.0, 0.0, -0.005))
    nofit(hide)
    porph = material(
        "porphyrite", (104, 36, 42), (214, 178, 164), scale=70, rough=0.3, bump=0.1, coat=0.5, contrast=4.0
    )
    head = lathe("mace", [(0, 0), (0.06, 0.01), (0.085, 0.07), (0.072, 0.13), (0.036, 0.165), (0, 0.17)], porph)
    place(head, (-0.18, 0.02, 0.0))
    hole = cylinder("shaft_hole", 0.018, 0.01, p["dark"], loc=(-0.18, 0.02, 0.168), segments=16)
    del hole
    arsenical = material("arsenical", (214, 170, 150), (170, 126, 108), scale=12, rough=0.25, bump=0.1, metallic=0.6)
    dagger = lens(
        "dagger",
        [
            (-0.13, -0.007),
            (-0.08, -0.024),
            (0.02, -0.03),
            (0.1, -0.012),
            (0.14, 0.0),
            (0.1, 0.012),
            (0.02, 0.03),
            (-0.08, 0.024),
            (-0.13, 0.007),
        ],
        0.012,
        arsenical,
        rings=2,
        ridge=(0.95, 0.1),
        seed=3,
    )
    place(dagger, (0.04, -0.16, 0.01), (0, 0, 15), 1.4)
    pot = vessel(
        "maikop_pot",
        [(0.0, 0.0), (0.05, 0.0), (0.11, 0.08), (0.1, 0.17), (0.05, 0.21), (0.055, 0.24)],
        material("burnished_red", (150, 70, 46), (120, 52, 34), scale=6, rough=0.35, coat=0.4),
        wall=0.008,
    )
    place(pot, (0.16, 0.1, 0))


@scene("fortification_ditches", civ="yamn", frame={"azimuth": -28, "elevation": 30})
def _yamn_fortification_ditches(p):
    # A ditch closing the camp, in section: cut deep into the pale loess, the spoil heaped as a bank inside,
    # huts behind.
    front = ground_block("ground", (1.6, 0.35, 0.3), p["loess"], top_mat=p["grass"], loc=(0, -0.5, 0))
    back = ground_block("ground", (1.6, 0.75, 0.3), p["loess"], top_mat=p["grass"], loc=(0, 0.3, 0))
    floor = ground_block(
        "ditch_floor", (1.6, 0.26, 0.06), material("ditch_fill", (70, 54, 40), scale=6), loc=(0, -0.2, -0.24)
    )
    nofit(front, back, floor)
    bank = prism("bank", [(-0.16, 0.0), (0.16, 0.0), (0.06, 0.12), (-0.06, 0.12)], 1.6, p["loess_flat"])
    place(bank, (0, 0.1, 0.0), (90, 0, 90))
    daub = material("yamn_daub", (176, 150, 110), (138, 112, 80), scale=7, rough=0.95)
    for k, x in enumerate((-0.35, 0.05, 0.42)):
        hut = lathe("hut", [(0, 0), (0.12, 0), (0.12, 0.07), (0.0, 0.2)], daub, segments=10)
        place(hut, (x, 0.45, 0), (0, 0, 20 * k))


@scene("goosefoot", civ="yamn", frame={"azimuth": -18, "elevation": 24})
def _yamn_goosefoot(p):
    # Goosefoot and amaranth: tall plants with toothed leaves and dense seed spikes, a pot of their black seeds.
    rng = random.Random(7)
    leaf_mat = material("goosefoot_leaf", (110, 140, 96), (80, 108, 70), scale=10, rough=0.8)
    seed_mat = material("amaranth_seed", (168, 60, 70), (120, 40, 50), scale=30, rough=0.8, bump=0.5)
    pale_seed = material("goosefoot_seed", (170, 170, 120), (130, 130, 90), scale=30, rough=0.8, bump=0.5)
    for k, (x, y, h) in enumerate([(-0.15, 0.05, 0.7), (0.02, 0.12, 0.85), (0.16, 0.02, 0.62)]):
        lean = rng.uniform(-0.06, 0.06)
        tube("stem", [(x, y, 0), (x + lean, y, h)], 0.01, p["emmer_green"], segments=6)
        for i in range(5):
            z = h * (0.2 + 0.13 * i)
            side = 1 if i % 2 else -1
            leaf = lens(
                "leaf",
                [(0, 0), (0.05, -0.04), (0.09, -0.02), (0.11, 0.0), (0.09, 0.02), (0.05, 0.04)],
                0.004,
                leaf_mat,
                rings=2,
                ridge=(0.9, 0.05),
                seed=k * 5 + i,
            )
            place(
                leaf, (x + lean * z / h, y, z), (0, -20, 90 + side * 90 + rng.uniform(-30, 30)), 0.8 + 0.2 * (5 - i) / 5
            )
        spike = blob(
            "spike", 0.04, seed_mat if k != 1 else pale_seed, seed=k, squash=(0.8, 0.8, 3.0), rough=0.4, freq=6.0
        )
        place(spike, (x + lean, y, h + 0.08), (lean * 200, 0, 0))
    group(yamn_pot(p, 0.22), loc=(0.15, -0.22, 0))
    seeds = blob("seeds", 0.05, p["charcoal"], seed=4, squash=(1, 1, 0.4), rough=0.3, freq=8.0)
    place(seeds, (0.15, -0.22, 0.215))


@scene("great_herds", civ="yamn", frame={"azimuth": -30, "elevation": 26})
def _yamn_great_herds(p):
    # A great herd of cattle on the steppe, packed together.
    g = box("ground", (40, 40, 0.2), p["grass"], loc=(0, 0, -0.1))
    nofit(g)
    rng = random.Random(4)
    looks = ("red_brown", "black", "fawn")
    for k in range(9):
        x = (k % 3) * 3.2 - 3.2 + rng.uniform(-0.6, 0.6)
        y = (k // 3) * 2.6 - 2.6 + rng.uniform(-0.5, 0.5)
        actor("fauna/neolithic/cow.xml", (x, y, 0), heading=rng.uniform(40, 90), prefer=(looks[k % 3],), scale=0.85)


@scene("guest_feasts", civ="yamn", frame={"azimuth": -20, "elevation": 40})
def _yamn_guest_feasts(p):
    # A feast for guests: a ring of cups round a great pot of stew on its fire, joints of beef on a spread hide.
    place(hide_sheet(p, 1.0, 0.8, seed=3, sag=0.01), (0, 0, 0.0))
    group(flame(p, 0.18, seed=5), loc=(0, 0.05, 0.0))
    group(yamn_pot(p, 0.36), loc=(0, 0.05, 0.08))
    cylinder("stew", 0.075, 0.004, material("stew", (120, 70, 40), kind="flat", rough=0.3), loc=(0, 0.05, 0.43))
    for k in range(6):
        a = math.radians(-90 + k * 60 + 30)
        cup = vessel("cup", [(0.0, 0.0), (0.03, 0.0), (0.045, 0.03), (0.05, 0.06)], p["clay_dark"], wall=0.006)
        place(cup, (0.36 * math.cos(a), 0.05 + 0.3 * math.sin(a), 0.005))
    roast = material("roast", (132, 58, 30), (84, 34, 18), scale=8, rough=0.6, bump=0.4)
    for k, (x, y) in enumerate([(-0.18, -0.24), (0.2, -0.26)]):
        joint = blob("joint", 0.07, roast, seed=k, squash=(1.5, 0.9, 0.7), rough=0.15)
        place(joint, (x, y, 0.04), (0, 0, 30 * k - 15))
        tube("bone", [(x - 0.12, y, 0.04), (x - 0.06, y, 0.04)], 0.014, p["bone"], segments=8)


@scene("hammerstones", civ="yamn", frame={"azimuth": -20, "elevation": 36, "roll": -10})
def _yamn_hammerstones(p):
    # A bow drill boring the shaft hole of a stone axe-hammer, a round hammerstone and a flint piercer beside.
    stone = p["serpentinite"]
    head = blob("axe_blank", 0.11, stone, seed=4, squash=(1.6, 0.6, 0.45), rough=0.05)
    place(head, (0, 0, 0.05))
    tube("spindle", [(0, 0, 0.06), (0, 0, 0.42)], 0.012, p["oak_fresh"], segments=10)
    cap = blob("cap", 0.035, p["granite"], seed=2, squash=(1, 1, 0.6), rough=0.05)
    place(cap, (0, 0, 0.44))
    bow = [(-0.04 + 0.42 * t, -0.04 - 0.06 * math.sin(math.pi * t), 0.28) for t in [i / 14 for i in range(15)]]
    tube("bow", bow, 0.012, p["oak"], segments=8)
    tube("string", [bow[0], (0.0, 0.015, 0.28), bow[-1]], 0.003, p["cord"], segments=4)
    hammer = blob(
        "hammerstone",
        0.07,
        material("quartzite", (220, 210, 196), (170, 160, 150), scale=12),
        seed=3,
        squash=(1, 0.95, 0.9),
        rough=0.05,
    )
    place(hammer, (-0.24, -0.08, 0.06))
    piercer = triangle_point(p, 0.09, 0.03, seed=8, mat=p["flint_honey"])
    place(piercer, (-0.12, 0.16, 0.005), (0, 0, 120))


@scene("herding_dogs", civ="yamn", frame={"azimuth": -25, "elevation": 18})
def _yamn_herding_dogs(p):
    # A herding dog bringing in the sheep.
    g = box("ground", (40, 40, 0.2), p["grass"], loc=(0, 0, -0.1))
    nofit(g)
    actor("fauna/neolithic/herd_dog.xml", (-1.2, -1.0, 0), heading=70, prefer=("black_tan",), scale=1.3)
    actor("fauna/neolithic/yamn_sheep.xml", (1.0, 0.6, 0), heading=80, prefer=("Sheep",))
    actor("fauna/neolithic/yamn_sheep.xml", (2.2, -0.6, 0), heading=100, prefer=("Sheep",))
    actor("fauna/neolithic/yamn_sheep.xml", (2.4, 1.6, 0), heading=60, prefer=("Sheep",))


@scene("hide_sacks", civ="yamn", frame={"azimuth": -22, "elevation": 22})
def _yamn_hide_sacks(p):
    # Rawhide sacks of the herds, the fur left on, bulging full and tied at the neck.
    fur = material("cow_fur", (138, 84, 50), (90, 52, 30), scale=30, rough=0.95, bump=0.7)
    pale = material("cow_fur_pale", (214, 196, 166), (170, 150, 120), scale=30, rough=0.95, bump=0.7)
    for k, (x, y, s, m) in enumerate([(-0.12, 0.05, 1.0, fur), (0.16, -0.06, 0.8, pale)]):
        sack = blob("sack", 0.18 * s, m, seed=4 + k, squash=(0.95, 0.85, 1.15), rough=0.12)
        place(sack, (x, y, 0.17 * s))
        neck = cylinder("neck", 0.05 * s, 0.08 * s, m, loc=(x, y, 0.36 * s), top=0.07 * s, segments=14)
        del neck
        tie = tube("tie", arc_points(0.052 * s, 0, 360, 16, z=0.0), 0.012 * s, p["cord"], segments=6, caps=False)
        tie.location = (x, y, 0.38 * s)
        for side in (-1, 1):
            tube(
                "leg",
                [(x + side * 0.1 * s, y - 0.1 * s, 0.24 * s), (x + side * 0.16 * s, y - 0.14 * s, 0.14 * s)],
                0.02 * s,
                m,
                segments=8,
            )


@scene("horse_keeping", civ="yamn", frame={"azimuth": -30, "elevation": 14})
def _yamn_horse_keeping(p):
    # Steppe horses kept by the camp: a mare and a dun stallion grazing.
    g = box("ground", (40, 40, 0.2), p["grass"], loc=(0, 0, -0.1))
    nofit(g)
    actor("fauna/horse_brown.xml", (0.0, 0.0, 0), heading=80)
    actor("fauna/horse_beige.xml", (-1.0, 2.6, 0), heading=110)


@scene("hunting_steppe", civ="yamn", frame={"azimuth": -25, "elevation": 12})
def _yamn_hunting_steppe(p):
    # Hunting on the steppe: a red deer, and before it the hunter's bow and arrows laid in the grass.
    g = box("ground", (40, 40, 0.2), p["grass"], loc=(0, 0, -0.1))
    nofit(g)
    actor("fauna/deer.xml", (0.6, 1.4, 0), heading=60)
    bow = [(-1.4 + 2.8 * t, -0.4 + 0.45 * math.sin(math.pi * t), 0.1) for t in [i / 16 for i in range(17)]]
    tube("bow", bow, [0.07 + 0.04 * math.sin(math.pi * i / 16) for i in range(17)], p["oak_fresh"], segments=8)
    tube("string", [bow[0], bow[-1]], 0.02, p["cord"], segments=4)
    for k in range(2):
        parts = arrow(p, triangle_point(p, 0.07, 0.04, base_notch=0.02, seed=k, mat=p["flint"]), length=0.75)
        group(parts, loc=(-0.2 + 0.9 * k, -0.9 + 0.15 * k, 0.1), rot=(0, 0, 15 + 8 * k), scale=3.2)


@scene("kargaly_ore", civ="yamn", frame={"azimuth": -20, "elevation": 42, "roll": -10})
def _yamn_kargaly_ore(p):
    # Kargaly ore: green malachite and blue azurite lumps, some crushed in a stone mortar with a crushing hammer.
    malachite = material("malachite", (54, 150, 100), (20, 80, 56), scale=20, rough=0.4, bump=0.5)
    azurite = material("azurite", (50, 90, 190), (24, 40, 110), scale=20, rough=0.4, bump=0.5)
    mortar = blob("mortar", 0.2, p["sandstone"], seed=5, squash=(1.2, 1.0, 0.35), rough=0.06)
    hollow = blob("hollow", 0.13, p["dark"], seed=2, squash=(1.1, 0.9, 0.5), rough=0.0)
    place(hollow, (0, 0, 0.08))
    boolean(mortar, hollow)
    powder = blob("powder", 0.11, malachite, seed=3, squash=(1.0, 0.85, 0.2), rough=0.3, freq=6)
    place(powder, (0, 0, 0.035))
    for k, (x, y) in enumerate([(0.26, -0.06), (0.32, 0.08), (0.18, -0.2), (-0.26, -0.16), (0.05, -0.27)]):
        lump = knapped_stone("ore", 0.05, malachite if k % 2 == 0 else azurite, seed=k, squash=(1.2, 1, 0.8), cuts=6)
        place(lump, (x, y, 0.03))
    hammer = blob("hammer", 0.08, p["granite"], seed=9, squash=(1.4, 1.0, 0.85), rough=0.06)
    place(hammer, (-0.08, 0.2, 0.1), (0, 0, 30))


@scene("large_bifaces", civ="yamn", frame={"azimuth": 0, "elevation": 64, "roll": -34})
def _yamn_large_bifaces(p):
    # Large flint bifaces: a long knife-dagger in a bound grip, and broad leaf-shaped dart heads.
    knife = biface(p, 0.3, 0.07, mat=p["flint"], seed=11, tang=True)
    grip = tube("grip", [(-0.27, 0, 0), (-0.11, 0, 0)], 0.02, p["oak_dark"], segments=12)
    wrap = tube("wrap", [(-0.13, 0, 0), (-0.09, 0, 0)], 0.022, p["cord"], segments=12)
    group([knife, grip, wrap], loc=(0.04, 0.05, 0.0), rot=(0, 0, 4))
    for k in range(2):
        head = biface(p, 0.19, 0.08, mat=p["flint_honey"], seed=20 + k)
        place(head, (0.0 + 0.07 * k, -0.07 - 0.08 * k, 0.0), (0, 0, -6 + 8 * k))


@scene("mat_tilts", civ="yamn", frame={"azimuth": -15, "elevation": 26})
def _yamn_mat_tilts(p):
    # A wagon's tilt of reed mats, painted in red, white and black, half unrolled from its roll.
    reed = material("reed_mat", (196, 170, 120), (150, 124, 84), kind="wood", axis="X", scale=40, rough=0.9, bump=0.4)
    paints = [
        material("mat_red", (170, 48, 34), kind="flat", rough=0.9),
        material("mat_white", (236, 226, 206), kind="flat", rough=0.9),
        material("mat_black", (28, 24, 22), kind="flat", rough=0.9),
    ]
    box("mat", (0.9, 0.6, 0.012), reed, loc=(0.0, -0.05, 0.006))
    for k in range(5):
        x = -0.36 + k * 0.18
        zig = [(x + 0.05 * ((i % 2) * 2 - 1), -0.32 + 0.54 * i / 8, 0.0135) for i in range(9)]
        tube("zigzag", zig, 0.016, paints[k % 3], segments=4)
    for y, m in ((-0.33, paints[0]), (0.22, paints[2])):
        box("band", (0.9, 0.04, 0.002), m, loc=(0, y, 0.013))
    roll = cylinder("roll", 0.09, 0.9, reed, loc=(-0.45, 0.3, 0.09), rot=(0, 90, 0), segments=28)
    del roll
    for x in (-0.3, 0.3):
        tie = tube("tie", arc_points(0.093, 0, 360, 20, z=0.0), 0.007, p["cord"], segments=6, caps=False)
        place(tie, (x, 0.3, 0.09), (0, 90, 0))


@scene("ox_teams", civ="yamn", frame={"azimuth": 35, "elevation": 14})
def _yamn_ox_teams(_p):
    # A pair of oxen on the pole of a wagon, seen from the front.
    actor("units/neolithic/yamn/ox_wagon.xml", (0, 0, 0), heading=0)


@scene("reused_mounds", civ="yamn", frame={"azimuth": -12, "elevation": 12})
def _yamn_reused_mounds(p):
    # A kurgan in section: the old mound's dark core with its first grave on the old ground, the newer pale mantle
    # heaped over it, and a later grave dug down into it from the top.
    old = material("old_mound", (110, 82, 58), (86, 64, 44), scale=8, rough=1)
    new = material("new_mantle", (206, 178, 132), (180, 152, 108), scale=8, rough=1)

    def dome(rx, h, n=24):
        return [(rx * math.cos(math.pi * i / n), h * math.sin(math.pi * i / n) ** 0.8) for i in range(n, -1, -1)][::-1]

    def section(name, outline, mat, y):
        obj = prism(name, outline, 0.02, mat)
        return place(obj, (0, y, 0), (90, 0, 0))

    section("mantle", dome(1.0, 0.5), new, 0.0)
    section("core", dome(0.6, 0.28), old, -0.012)
    top = [(math.cos(math.pi * i / 24), 0.0, 0.5 * math.sin(math.pi * i / 24) ** 0.8 + 0.01) for i in range(25)]
    tube("turf", top, 0.025, p["grass"], segments=8)
    grave = material("grave_fill", (60, 44, 34), kind="flat", rough=1)
    box("first_grave", (0.24, 0.01, 0.09), grave, loc=(0.0, -0.025, 0.05))
    box("ochre", (0.18, 0.012, 0.025), p["ochre"], loc=(0.0, -0.028, 0.015))
    box("later_grave", (0.2, 0.01, 0.2), grave, loc=(0.46, -0.025, 0.28), rot=(0, 18, 0))
    box("bones", (0.15, 0.012, 0.025), p["bone"], loc=(0.43, -0.028, 0.2), rot=(0, 18, 0))
    behind = blob("kurgan", 1.0, p["grass"], seed=3, squash=(1.0, 0.6, 0.5), rough=0.04)
    cut(behind, [((0, 0, 0), (0, 0, -1)), ((0, 0.01, 0), (0, -1, 0))])
    g = box("ground", (2.6, 1.4, 0.2), p["soil"], loc=(0, 0.6, -0.1))
    nofit(g)


@scene("soured_milk", civ="yamn", frame={"azimuth": -20, "elevation": 40})
def _yamn_soured_milk(p):
    # Soured milk and cheese: a pot of thick curdled milk, a cloth bag of curds dripping, and fresh cheeses.
    group(yamn_pot(p, 0.3), loc=(-0.12, 0.06, 0))
    curd = blob("curd", 0.07, p["milk"], seed=3, squash=(1, 1, 0.3), rough=0.25, freq=4)
    place(curd, (-0.12, 0.06, 0.28))
    cheese_mat = material("cheese", (240, 226, 180), (214, 194, 140), scale=20, rough=0.6, bump=0.3)
    for x, y in [(0.15, -0.1), (0.25, 0.02), (0.08, -0.22)]:
        c = cylinder("cheese", 0.055, 0.05, cheese_mat, loc=(x, y, 0.0), segments=28)
        modifier_bevel_soft(c)
    bag = blob("bag", 0.09, p["linen"], seed=7, squash=(1, 1, 1.2), rough=0.12)
    place(bag, (0.25, 0.18, 0.1))
    tube("tie", arc_points(0.03, 0, 360, 12, z=0.0), 0.007, p["cord"], segments=6, caps=False).location = (
        0.25,
        0.18,
        0.2,
    )
    hide = hide_sheet(p, 0.8, 0.6, seed=6, sag=0.005)
    place(hide, (0.05, 0, -0.005))
    nofit(hide)


@scene("stockbreeding", civ="yamn", frame={"azimuth": -28, "elevation": 18})
def _yamn_stockbreeding(p):
    # The herds bred in the valleys: a cow with her calf, sheep and a horse together.
    g = box("ground", (40, 40, 0.2), p["grass"], loc=(0, 0, -0.1))
    nofit(g)
    actor("fauna/neolithic/cow.xml", (0.0, 0.8, 0), heading=70, prefer=("red_brown",), scale=0.85)
    actor("fauna/neolithic/cow.xml", (-1.6, -0.4, 0), heading=40, prefer=("fawn",), scale=0.5)
    actor("fauna/horse_brown.xml", (2.4, 3.0, 0), heading=100)
    actor("fauna/neolithic/yamn_sheep.xml", (1.4, -1.2, 0), heading=60, prefer=("Sheep",))


@scene("stone_foundations", civ="yamn", frame={"azimuth": -25, "elevation": 30})
def _yamn_stone_foundations(p):
    # A house on stone foundations: two courses of dry-laid stones, the wattle wall rising on them at one end.
    g = ground_block("ground", (1.5, 1.1, 0.06), p["grass"])
    nofit(g)
    rng = random.Random(9)
    w, d = 1.1, 0.7
    perimeter = []
    for k in range(12):
        perimeter.append((-w / 2 + w * k / 11, -d / 2, 0))
        perimeter.append((-w / 2 + w * k / 11, d / 2, 0))
    for k in range(1, 7):
        perimeter.append((-w / 2, -d / 2 + d * k / 7, 90))
        perimeter.append((w / 2, -d / 2 + d * k / 7, 90))
    for layer in range(2):
        for k, (x, y, rot) in enumerate(perimeter):
            stone = knapped_stone("stone", 0.055, p["granite"], seed=k * 3 + layer, squash=(1.3, 0.8, 0.6), cuts=5)
            place(stone, (x + rng.uniform(-0.01, 0.01), y, 0.03 + layer * 0.06), (0, 0, rot + rng.uniform(-10, 10)))
    for k in range(8):
        y = -d / 2 + 0.05 + k * (d - 0.1) / 7
        tube("stake", [(w / 2, y, 0.1), (w / 2, y, 0.42)], 0.014, p["oak"], segments=6)
    for z in (0.18, 0.26, 0.34):
        tube(
            "wattle", [(w / 2 + 0.01, -d / 2 + 0.04, z), (w / 2 + 0.01, d / 2 - 0.04, z)], 0.012, p["bark"], segments=6
        )


@scene("tanged_arrowheads", civ="yamn", frame={"azimuth": 0, "elevation": 66, "roll": -36})
def _yamn_tanged_arrowheads(p):
    # Tanged flint arrowheads: a leaf-shaped point on a narrow tang for the shaft, one hafted.
    for k, (x, y, rot) in enumerate([(-0.04, 0.05, 6), (0.04, 0.03, -10), (0.0, -0.03, 3)]):
        head = biface(p, 0.08, 0.034, mat=p["flint"] if k != 1 else p["flint_honey"], seed=30 + k, tang=True)
        place(head, (x, y, 0.0), (0, 0, 90 + rot + (k - 1) * 15))
    parts = arrow(p, biface(p, 0.08, 0.034, mat=p["flint"], seed=40, tang=True), length=0.4)
    g = group(parts, loc=(0.02, -0.1, 0.01), rot=(0, 0, 4))
    nofit(g)
    for o in parts:
        if o.name.startswith("biface"):
            o["nofit"] = False


@scene("joint_decisions", civ="tryp", frame={"azimuth": -10, "elevation": 22})
def _tryp_joint_decisions(p):
    # Deciding together: elders of the neighbourhood, women and men, standing in a ring round the assembly
    # house's hearth.
    floor = cylinder("floor", 3.4, 0.05, material("red_floor", (172, 66, 42), (140, 50, 32), scale=6, rough=0.9))
    nofit(floor)
    group(flame(p, 0.9, seed=2), loc=(0, 0, 0.05))
    actor("units/neolithic/tryp/elder_male.xml", (0.0, 1.7, 0), heading=0)
    actor("units/neolithic/tryp/elder_female.xml", (-1.7, 0.4, 0), heading=-70)
    actor("units/neolithic/tryp/elder_male.xml", (1.7, 0.3, 0), heading=70)


# ---------------------------------------------------------------- Yamnaya structure portraits
# The Great kurgan and the Exchange ground keep a modelled scene (the small mounds at the great one's foot, the
# goods of the exchange read better than the models from afar); the other Yamnaya structures show their actors
# (`EXTRA_STRUCTURES` in portrait_scenes.py).


@structure("great_kurgan", "yamn", frame={"azimuth": -30, "elevation": 26})
def _yamn_great_kurgan_portrait(p):
    # The Great kurgan: a class 1 mound in its ring of standing stones and ditch, two smaller mounds at its
    # foot, a stela facing the viewer.
    g = ground_block("ground", (3.4, 3.4, 0.1), p["grass"])
    nofit(g)
    kurgan(p, 1.0, 0.55, seed=21)
    for k, (x, y, r, h) in enumerate([(-1.05, -0.85, 0.28, 0.12), (1.05, -0.8, 0.22, 0.1)]):
        place(kurgan(p, r, h, seed=30 + k), (x, y, 0))
    ditch = tube("ditch", arc_points(1.32, 0, 360, 96, z=0.0), 0.08, p["fill"], segments=10, caps=False)
    ditch.scale = (1, 1, 0.12)
    rng = random.Random(9)
    for k in range(24):
        a = 2 * math.pi * k / 24
        s = knapped_stone("stone", 0.085, p["granite"], seed=k, squash=(0.6, 0.4, 1.4), cuts=6)
        place(s, (1.15 * math.cos(a), 1.15 * math.sin(a), 0.07), (rng.uniform(-8, 8), 0, math.degrees(a)))
    slab = prism("stela", [(-0.07, 0), (0.07, 0), (0.075, 0.26), (0.0, 0.31), (-0.075, 0.26)][::-1], 0.04, p["granite"])
    place(slab, (0.0, -1.0, 0), (90, 0, 0))


@structure("exchange_ground", "yamn", frame={"azimuth": -20, "elevation": 42})
def _yamn_exchange_ground_portrait(p):
    # The Exchange ground: goods laid out on hides between the herders' camp and the visitors (pots of
    # soured milk, a bundle of hides, copper rings), a wagon wheel for the herders who came by wagon.
    dark_hide = material("dark_hide", (104, 70, 44), (64, 42, 28), scale=5, rough=0.85, bump=0.2)
    for k, (x, y, rot) in enumerate([(-0.32, 0.0, 8), (0.3, 0.05, -12)]):
        hide = hide_sheet(p, 0.55, 0.42, seed=10 + k, sag=0.004, mat=dark_hide if k == 0 else None)
        place(hide, (x, y, -0.005), (0, 0, rot))
    group(yamn_pot(p, 0.24), loc=(-0.42, 0.1, 0))
    group(yamn_pot(p, 0.17), loc=(-0.22, -0.08, 0))
    for k in range(3):
        roll = cylinder("hide_roll", 0.05, 0.36, p["hide"], loc=(0.3, 0.18 - 0.09 * k, 0.05), rot=(0, 90, 6 * k))
        del roll
    ring_mat = copper_mat()
    for k in range(3):
        ring = tube("ring", arc_points(0.045, 0, 330, 20, z=0.0), 0.007, ring_mat, segments=6)
        place(ring, (0.22 + 0.1 * k, -0.12, 0.01))
    wheel = plank_wheel(p, radius=0.26, thickness=0.05, seed=4)
    group(wheel if isinstance(wheel, list) else [wheel], loc=(0.62, 0.38, 0.26), rot=(0, 0, -30))


# ---------------------------------------------------------------- shared by the mod's civilisations


@scene("phase_village", civ="neolithic", frame={"azimuth": -25, "elevation": 34}, badge="I")
def _neolithic_phase_village(p):
    # The first phase of every civilisation of the mod: a hearth lit in a clearing, a pot by it, firewood:
    # a household settling (the vanilla gold "I" plaque was the 0 A.D. leftover).
    g = blob("ground", 0.62, p["grass"], seed=3, squash=(1.0, 0.8, 0.05), rough=0.05)
    nofit(g)
    rng = random.Random(4)
    for k in range(8):
        a = 2 * math.pi * k / 8
        s = knapped_stone("hearth_stone", 0.06, p["granite"], seed=70 + k, squash=(1.0, 0.8, 0.6), cuts=6)
        place(s, (0.17 * math.cos(a), 0.17 * math.sin(a), 0.02), (0, 0, rng.uniform(0, 180)))
    for part in flame(p, 0.3, seed=2):
        place(part, (part.location.x, part.location.y, part.location.z + 0.02))
    for k in range(3):
        a = math.radians(30 + 120 * k)
        tube(
            "brand",
            [(0.05 * math.cos(a), 0.05 * math.sin(a), 0.03), (0.2 * math.cos(a), 0.2 * math.sin(a), 0.01)],
            0.02,
            p["oak_dark"],
            segments=8,
        )
    group(kumpf(p, 0.09), loc=(0.3, -0.12, 0))
    for k in range(4):
        log_obj = cylinder("firewood", 0.025, 0.32, p["oak"], loc=(-0.3, 0.1 + 0.055 * k, 0.025), rot=(0, 90, 0))
        del log_obj


# ---------------------------------------------------------------- resource icons


@resource_icon("stone", frame={"azimuth": -30, "elevation": 46})
def _resource_stone(p):
    # Stone: a heap of rough fieldstones and a grinding slab, not dressed blocks (no masonry in the mod's
    # civilisations).
    rng = random.Random(2)
    slab = blob("slab", 0.34, p["sandstone"], seed=1, squash=(1.0, 0.6, 0.22), rough=0.08)
    place(slab, (0.05, 0.08, 0.05))
    for k, (x, y, z, r) in enumerate(
        [
            (-0.22, -0.08, 0.12, 0.17),
            (0.12, -0.14, 0.11, 0.15),
            (-0.02, 0.06, 0.26, 0.14),
            (0.3, 0.05, 0.1, 0.12),
            (-0.36, 0.14, 0.08, 0.1),
        ]
    ):
        s = knapped_stone("stone", r, p["granite"], seed=10 + k, squash=(1.0, 0.85, 0.75), cuts=7)
        place(s, (x, y, z), (rng.uniform(0, 30), 0, rng.uniform(0, 180)))


@resource_icon("metal", frame={"azimuth": -25, "elevation": 42})
def _resource_flint(p):
    # Flint (the engine's `metal`): a dark knapped core, a nodule still in its white chalky cortex behind it,
    # and two long blades struck from the core.
    cortex = material("cortex", (226, 220, 204), (178, 170, 152), scale=18, rough=0.95, bump=0.6)
    nodule = blob("nodule", 0.15, cortex, seed=20, squash=(1.2, 0.9, 0.8), rough=0.3, freq=2.2)
    place(nodule, (0.2, 0.2, 0.11))
    core = knapped_stone("core", 0.24, p["flint"], seed=31, squash=(1.0, 0.8, 0.9), cuts=11)
    place(core, (-0.1, 0.05, 0.18))
    place(flint_blade(p, length=0.5, width=0.085, seed=4), (0.08, -0.22, 0.02), (0, 0, 18))
    place(flint_blade(p, length=0.42, width=0.075, seed=5), (0.2, -0.08, 0.02), (0, 0, 32))


@gaia_portrait(
    "geology_metal",
    frame={"azimuth": -20, "elevation": 22, "margin": -0.12},
    lights={"key": 0.55, "fill": 0.45, "rim": 0.7, "kicker": 0.3},
)
def _gaia_flint_mine(_p):
    # The flint mine of the map (0 A.D.'s metal mine redrawn, tools/blender/flint_mines.py): the chalk outcrop
    # with its bands of flint nodules, its worked face and the heap of nodules at its foot.
    actor("geology/metal_temperate_small.xml")


@gaia_portrait(
    "cockle_bed",
    frame={"azimuth": -25, "elevation": 30, "margin": -0.05},
    lights={"key": 0.55, "fill": 0.45, "rim": 0.7, "kicker": 0.3},
)
def _gaia_cockle_bed(_p):
    # The Cockle bed of the Cardial shores (tools/blender/card_shore.py): a bank of sand strewn with cockles.
    actor("structures/neolithic/card/cockle_bed.xml")


@resource_icon("population", frame={"azimuth": -8, "elevation": 6, "lens": 90, "crop_bottom": 0.76, "margin": 0.0})
def _resource_population(_p):
    # Population: a man and a woman of the mod's people, head and shoulders (the vanilla icon is a classical
    # couple).
    actor("units/neolithic/lbk/woman.xml", (0.42, 0.45, 0), heading=-14, prefer=("lbk_dress_02",))
    actor("units/neolithic/lbk/unarmed_male.xml", (-0.38, 0.0, 0), heading=12)


# ---------------------------------------------------------------- rank technologies

# The technologies that make a soldier type trained at a higher rank (docs/civs/*.md, section 6): two
# soldiers of that type in the clothes of the rank (rank 2: the advanced actor, rank 3: the elite one),
# the front one striking; the rank's chevrons (make_portraits.py, badge "rank2" or "rank3") tell the two
# levels apart at 48 px, as the game's rank marks do over the units.
# (civilisation, technology key) -> (actor stem, pose of the front soldier: animation, fraction of it,
# heading in degrees).
RANK_ICONS = {
    ("lbk", "adze"): ("adze", "attack_melee", 0.22, -12),
    ("lbk", "bow"): ("bow", "attack_ranged", 0.45, -12),
    ("lbk", "club"): ("club", "attack_melee", 0.2, -30),
    ("tryp", "axe_hammer"): ("axe_hammer", "attack_melee", 0.22, -12),
    ("tryp", "bow"): ("bow", "attack_ranged", 0.45, -12),
    ("tryp", "spear"): ("spear", "idle", 0.0, -30),
    ("tryp", "dart"): ("dart", "idle", 0.0, -20),
    ("yamn", "bow"): ("archer", "attack_ranged", 0.45, -12),
    ("yamn", "axe_hammer"): ("axe_hammer", "attack_melee", 0.22, -12),
    ("yamn", "staff"): ("staff", "attack_melee", 0.3, -12),
    ("yamn", "dart"): ("dart", "idle", 0.0, -20),
}


def rank_pair(civ, stem, rank, animation, fraction, heading):
    """Two soldiers of one type and rank: one in front, striking, and one standing further back on the left
    (low enough in the frame to leave the corner to the rank badge), each its own look."""
    path = f"units/neolithic/{civ}/{stem}_{rank}.xml"
    for loc, turn, anim, frame, seed in (
        ((-0.8, 2.2, 0), 18, "idle", 0.0, 7),
        ((0.35, -0.2, 0), heading, animation, fraction, 3),
    ):
        m = Matrix.Translation((loc[0], loc[2], loc[1])) @ Matrix.Rotation(math.radians(turn), 4, "Y")
        actor_lib.load_actor(
            ASSETS, path, m, prefer=("idle", "alive", "base"), animation=anim, frame=frame, rng=random.Random(seed)
        )


def _register_rank_icons():
    for (civ, key), (stem, animation, fraction, heading) in RANK_ICONS.items():
        for level, rank in ((2, "a"), (3, "e")):

            def build(_p, c=civ, st=stem, r=rank, a=animation, f=fraction, h=heading):
                rank_pair(c, st, r, a, f, h)

            scene(
                f"rank{level}_{key}",
                civ=None if civ == "lbk" else civ,
                frame={"azimuth": -18, "elevation": 6, "lens": 80, "crop_bottom": 0.42},
                badge=f"rank{level}",
            )(build)


_register_rank_icons()
