"""The technology icon scenes: one function per icon, registered in SCENES.

Each scene builds its props with icon_lib (real-world proportions, metres);
render_icons.py then frames, lights and renders it. Props shared by several
icons (adze, flint blade, pot, longhouse...) are functions here.
"""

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
from mathutils import Matrix, Vector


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


def scene(name, **view):
    def register(fn):
        SCENES[name] = (fn, view)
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


def hafted_adze(p, handle=0.42, blade=None, seed=0):
    """A knee-shafted adze: handle along Z, bending at the top into a foot that holds the blade, pointing +Y.

    The blade's edge runs across X, at right angles to the swing: an adze, not an axe.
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
    parts.append(tube("handle", pts, [0.016, 0.017, 0.017, 0.019, 0.024, 0.026, 0.024], p["oak"], segments=14))
    b = blade or adze_blade(p, length=0.17, width=0.06, height=0.045, seed=seed)
    b.rotation_euler = (0, 0, math.radians(90))
    b.location = (0, 0.17, handle + 0.035)
    parts.append(b)
    for k in range(3):
        ring = tube("lashing", arc_points(0.03, 0, 360, 16), 0.005, p["hide_dark"], segments=6, caps=False)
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
    """A fire: a few tongues of orange flame around a yellow core."""
    rng = random.Random(seed)
    parts = []
    for k in range(5):
        h = height * rng.uniform(0.6, 1.0)
        r = height * 0.22
        tongue = lathe(
            "flame", [(0, 0), (r, h * 0.15), (r * 0.75, h * 0.45), (r * 0.3, h * 0.8), (0, h)], p["fire"], segments=12
        )
        a = 2 * math.pi * k / 5
        place(
            tongue, (math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, 0), (rng.uniform(-12, 12), rng.uniform(-12, 12), 0)
        )
        parts.append(tongue)
    core = lathe(
        "flame_core",
        [(0, 0), (height * 0.15, height * 0.1), (height * 0.08, height * 0.4), (0, height * 0.6)],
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


@scene("flint_sickles", frame={"azimuth": 0, "elevation": 70})
def _flint_sickles(p):
    # A wooden sickle: a curved haft with flint blades set in a groove, their edges a serrated row;
    # ears of emmer behind it.
    haft = [(-0.3, -0.06, 0), (-0.15, -0.02, 0), (0.0, 0.0, 0), (0.12, 0.03, 0), (0.22, 0.08, 0), (0.28, 0.15, 0)]
    tube("haft", haft, [0.03, 0.03, 0.028, 0.025, 0.021, 0.016], p["oak"], segments=14)
    for k, (x, y, rot) in enumerate([(-0.06, -0.03, 6), (0.04, -0.012, 12), (0.13, 0.012, 22), (0.21, 0.05, 38)]):
        b = flint_blade(p, 0.1, 0.045, seed=k)
        place(b, (x, y - 0.02, 0.006), (0, 0, rot + 8))
    tube("grip", [(-0.3, -0.06, 0), (-0.18, -0.035, 0)], 0.034, p["hide_dark"], segments=12)
    for k in range(3):
        parts = ear(p, length=0.1, seed=k, stem=0.12)
        nofit(*[o for o in parts if o.name.startswith("stem")])
        group(parts, loc=(0.06 + k * 0.05, 0.12 + k * 0.01, -0.05), rot=(90, 0, 160 + k * 12), scale=1.2)


def _flint_sickles(p):
    # A wooden sickle: a slightly curved haft with flint blades set in a groove, their edges a serrated row;
    # a bunch of emmer ears beside it.
    haft = [(-0.3, -0.05, 0), (-0.15, -0.02, 0), (0.0, 0.0, 0), (0.12, 0.03, 0), (0.22, 0.08, 0), (0.28, 0.14, 0)]
    tube("haft", haft, [0.024, 0.024, 0.022, 0.02, 0.017, 0.013], p["oak"], segments=14)
    for k, (x, y, rot) in enumerate([(-0.03, -0.022, 6), (0.05, -0.008, 12), (0.13, 0.012, 22), (0.2, 0.045, 35)]):
        b = flint_blade(p, 0.085, 0.032, seed=k)
        place(b, (x, y - 0.012, 0.004), (0, 0, rot + 8))
    tube("grip", [(-0.3, -0.05, 0), (-0.18, -0.03, 0)], 0.028, p["hide_dark"], segments=12)
    for k in range(4):
        group(
            ear(p, length=0.11, seed=k, stem=0.2),
            loc=(0.02 + k * 0.03, -0.14 - k * 0.01, 0.03),
            rot=(90, 0, 250 + k * 10),
            scale=1.4,
        )


def _flint_sickles(p):
    # A curved wooden haft with flint blades set obliquely along its inner edge, and ears of emmer.
    arc = arc_points(0.2, 200, 40, 16)
    radii = [0.022] * 10 + [0.02, 0.018, 0.016, 0.013, 0.011, 0.009]
    tube("haft", [(-0.26, -0.17, 0), (-0.23, -0.1, 0), *arc], [0.024, 0.024, *radii], p["oak"], segments=14)
    for k, a in enumerate(range(165, 45, -24)):
        r = 0.175
        b = flint_blade(p, 0.075, 0.034, seed=k)
        place(b, (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0.006), (0, 0, a + 90 + 18))
    for k in range(3):
        group(
            ear(p, length=0.1, seed=k, stem=0.12),
            loc=(0.1 + k * 0.04, -0.12 - k * 0.012, 0.03),
            rot=(90, 0, 215 + k * 14),
            scale=1.5,
        )


@scene("hafted_adzes", frame={"azimuth": 90, "elevation": 8})
def _hafted_adzes(p):
    # The adze held high, ready to strike; wood chips below.
    parts = hafted_adze(p)
    group(parts, rot=(-40, 0, 0))
    rng = random.Random(3)
    for _k in range(5):
        chip = prism("chip", ellipse(0.03, 0.013, 10), 0.006, p["oak_fresh"])
        place(
            chip,
            (rng.uniform(-0.05, 0.05), rng.uniform(0.05, 0.3), rng.uniform(-0.02, 0.06)),
            (rng.uniform(-60, 60), rng.uniform(-60, 60), rng.uniform(0, 180)),
        )


def _hafted_adzes(p):
    parts = hafted_adze(p)
    nofit(parts[0])
    group(parts, rot=(-25, 0, 0))
    log = tube("log", [(-0.3, 0.3, 0.12), (0.3, 0.3, 0.12)], 0.1, p["bark"], segments=24)
    nofit(log)
    rng = random.Random(3)
    for _k in range(5):
        chip = prism("chip", ellipse(0.028, 0.012, 10), 0.005, p["oak_fresh"])
        place(
            chip,
            (rng.uniform(-0.08, 0.08), rng.uniform(0.15, 0.3), 0.06),
            (rng.uniform(-40, 40), 0, rng.uniform(0, 180)),
        )


@scene("saddle_querns", frame={"azimuth": -20, "elevation": 38})
def _saddle_querns(p):
    # A long saddle quern (a slab worn hollow) with its hand stone, grain and flour.
    def saddle(v):
        x, y, z = v
        if z > 0:
            z -= 0.03 * (1 - min(abs(x) / 0.28, 1) ** 2) * (1 - min(abs(y) / 0.15, 1) ** 2)
        return (x, y, z)

    slab = blob("quern", 0.3, p["sandstone"], seed=3, squash=(1.0, 0.5, 0.2), rough=0.06, deform=saddle)
    cut(slab, [((0, 0, -0.02), (0, 0, -1))])
    hand = blob("handstone", 0.1, p["granite"], seed=5, squash=(0.6, 1.0, 0.45), rough=0.06)
    place(hand, (0.04, 0.0, 0.07))
    flour = blob(
        "flour",
        0.07,
        material("flour", (240, 232, 210), (220, 210, 186), rough=0.95),
        seed=2,
        squash=(1.3, 0.9, 0.2),
        rough=0.25,
    )
    place(flour, (-0.17, 0.0, 0.035))
    rng = random.Random(4)
    for k in range(45):
        g = blob("grain", 0.011, p["grain"], seed=k, squash=(1.6, 0.9, 0.8), rough=0.1, subdiv=2)
        place(
            g,
            (0.2 + rng.uniform(-0.05, 0.05), rng.uniform(-0.07, 0.07), 0.035 + rng.uniform(0, 0.015)),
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


@scene("spondylus", frame={"azimuth": 0, "elevation": 50})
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


@scene("elongated_points", frame={"azimuth": 0, "elevation": 80})
def _elongated_points(p):
    for k, (y, rot) in enumerate([(-0.045, 6), (0.045, -4)]):
        head = triangle_point(p, 0.075, 0.022, base_notch=0.008, seed=k)
        parts = arrow(p, head, length=0.34)
        nofit(*[o for o in parts if o.name.startswith(("shaft", "vane"))])
        group(parts, loc=(0.12, y, 0), rot=(0, 0, rot))
    loose = triangle_point(p, 0.075, 0.022, base_notch=0.008, seed=7)
    place(loose, (0.07, -0.09, 0), (0, 0, 25), 1.0)


@scene("sealed_jars", frame={"azimuth": -22, "elevation": 20})
def _sealed_jars(p):
    # A storage jar sunk into the house floor, its mouth sealed with clay, shown in section.
    w, d, h = 0.8, 0.6, 0.5
    floor = ground_block(
        "floor",
        (w, d, h),
        p["loess"],
        top_mat=material("floor", (120, 94, 68), (96, 72, 50), scale=9, rough=1, bump=0.4),
    )
    y0 = -d / 2
    hole = lathe("jar_hole", [(0, -0.38), (0.19, -0.37), (0.2, 0.05), (0, 0.05)], p["fill"])
    hole.location = (0, y0, 0)
    boolean(floor, hole)
    for g in [o for o in floor.users_scene[0].objects if o.name.startswith("floor_top")]:
        boolean(g, hole)
    parts = jar(p, 0.42, mat=p["clay_fired"])
    for o in parts:
        o.location = (o.location.x, o.location.y, o.location.z - 0.37)
    cut(parts[0], [((0, 0, 0), (0, -1, 0))])
    for o in parts[1:]:
        o.hide_render = True
    group(parts, loc=(0, y0 + 0.002, 0))
    stores = lathe("stores", [(0, -0.36), (0.1, -0.35), (0.14, -0.3), (0.145, -0.15), (0, -0.14)], p["grain"])
    cut(stores, [((0, 0, 0), (0, -1, 0))])
    stores.location = (0, y0 + 0.004, 0)
    seal = lathe("seal", [(0, 0.06), (0.09, 0.055), (0.115, 0.03), (0.1, 0.0), (0.09, -0.02), (0, -0.02)], p["clay"])
    cut(seal, [((0, 0, 0), (0, -1, 0))])
    seal.location = (0, y0 + 0.003, 0)


# --------------------------------------------------------------- stone, flint


@scene("adze_rock", frame={"azimuth": -30, "elevation": 22})
def _adze_rock(p):
    # A quarried block of amphibolite with fresh green-black fracture faces, spalls and a hammer stone.
    knapped_stone("block", 0.3, p["amphibolite_rough"], seed=4, squash=(1.2, 0.8, 0.75), cuts=10)
    for k, (x, y) in enumerate([(0.36, -0.12), (0.3, -0.3), (-0.3, -0.3)]):
        spall = knapped_stone("spall", 0.08, p["amphibolite"], seed=10 + k, squash=(1.3, 0.8, 0.35), cuts=6)
        place(spall, (x, y, -0.18), (0, 0, k * 50))
    hammer = blob("hammer", 0.085, p["granite"], seed=9, squash=(1.2, 1.0, 0.8), rough=0.08)
    place(hammer, (0.08, -0.36, -0.16))


@scene("blanks_source", frame={"azimuth": -20, "elevation": 40})
def _blanks_source(p):
    # Adze blanks roughed out at the quarry, laid out on the loam beside the hammer stone.
    ground_block("ground", (0.8, 0.6, 0.06), p["loess_flat"])
    for k in range(4):
        b = knapped_stone("blank", 0.11, p["amphibolite_rough"], seed=20 + k, squash=(1.6, 0.45, 0.4), cuts=12)
        place(b, (-0.24 + k * 0.15, 0.06 - (k % 2) * 0.05, 0.035), (0, 0, 70 + k * 8))
    finished = adze_blade(p, 0.18, 0.06, 0.045, seed=3)
    place(finished, (0.0, -0.2, 0.0), (0, 0, 8))
    hammer = blob("hammer", 0.07, p["granite"], seed=9, squash=(1.2, 1.0, 0.8), rough=0.08)
    place(hammer, (0.3, -0.18, 0.05))
    for k in range(6):
        flake = knapped_stone("flake", 0.025, p["amphibolite"], seed=40 + k, squash=(1.2, 1, 0.3), cuts=5)
        place(flake, (-0.25 + k * 0.09, -0.08 + (k % 3) * 0.05, 0.005), (0, 0, k * 40))


def _blanks_source(p):
    # Adze blanks roughed out at the quarry, lying on the rock beside the hammer stone.
    slab = knapped_stone("slab", 0.4, p["amphibolite_rough"], seed=2, squash=(1.2, 0.9, 0.2), cuts=8)
    cut(slab, [((0, 0, 0.03), (0, 0, 1))])
    for k in range(4):
        b = knapped_stone("blank", 0.1, p["amphibolite"], seed=20 + k, squash=(1.5, 0.45, 0.35), cuts=12)
        place(b, (-0.2 + k * 0.13, -0.05 + (k % 2) * 0.08, 0.07), (0, 0, 70 + k * 12))
    finished = adze_blade(p, 0.16, 0.055, 0.04, seed=3)
    place(finished, (0.05, -0.27, 0.06), (0, 0, 10))
    hammer = blob("hammer", 0.075, p["granite"], seed=9, squash=(1.2, 1.0, 0.8), rough=0.08)
    place(hammer, (0.32, 0.12, 0.08))


@scene("specialist_knappers", frame={"azimuth": -15, "elevation": 40})
def _specialist_knappers(p):
    # A prismatic flint core, fluted by the blades taken from it, a fan of long regular blades, an antler punch.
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
    core = mesh_object("core", verts, [*faces, tuple(range(n))[::-1], tuple(range(5 * n, 6 * n))], p["flint"])
    place(core, (-0.14, 0.06, 0.0))
    for k in range(6):
        a = -35 + k * 14
        b = flint_blade(p, 0.22, 0.03, seed=k)
        place(
            b,
            (0.04 + 0.11 * math.cos(math.radians(a)), -0.06 + 0.11 * math.sin(math.radians(a)), 0.003 + k * 0.002),
            (0, 0, a),
        )
    tube(
        "punch",
        [(-0.3, -0.2, 0.02), (-0.18, -0.15, 0.03), (-0.07, -0.13, 0.035)],
        [0.02, 0.017, 0.011],
        p["antler"],
        segments=10,
    )


def _specialist_knappers(p):
    # A prismatic flint core with the scars of removed blades, a fan of long regular blades, an antler punch.
    core = lathe(
        "core",
        [(0, 0), (0.03, 0.005), (0.055, 0.06), (0.06, 0.14), (0.05, 0.18), (0, 0.185)],
        p["flint"],
        segments=12,
        smooth=False,
    )
    place(core, (-0.12, 0.08, 0.0), (0, 0, 0))
    cortex = blob("cortex", 0.06, p["cortex"], seed=3, squash=(1.0, 1.0, 0.5), rough=0.15)
    place(cortex, (-0.12, 0.1, 0.18))
    for k in range(6):
        b = flint_blade(p, 0.2, 0.026, seed=k)
        place(b, (0.08, -0.04, 0.004 + k * 0.002), (0, 0, -40 + k * 16))
        b.location.x += math.cos(math.radians(-40 + k * 16)) * 0.08
        b.location.y += math.sin(math.radians(-40 + k * 16)) * 0.08
    punch = tube(
        "punch",
        [(-0.28, -0.2, 0.02), (-0.15, -0.14, 0.03), (-0.02, -0.11, 0.035)],
        [0.018, 0.016, 0.01],
        p["antler"],
        segments=10,
    )
    del punch


@scene("producer_settlements", frame={"azimuth": -25, "elevation": 32})
def _producer_settlements(p):
    # A heap of flint nodules brought from the mines, some split to show the dark flint inside.
    rng = random.Random(5)
    positions = [
        (0, 0.04, 0.09),
        (-0.17, 0.08, 0.05),
        (0.16, 0.1, 0.05),
        (-0.03, -0.1, 0.05),
        (0.14, -0.06, 0.05),
        (-0.22, -0.08, 0.04),
        (0.02, 0.2, 0.05),
        (-0.06, 0.06, 0.17),
    ]
    for k, loc in enumerate(positions):
        nod = blob(
            "nodule", rng.uniform(0.07, 0.095), p["cortex"], seed=k, squash=(1.3, 0.9, 0.75), rough=0.3, freq=1.0
        )
        place(nod, loc, (0, 0, rng.uniform(0, 360)))
    for k, (x, y, rz) in enumerate([(0.08, -0.26, 20), (-0.16, -0.27, -30)]):
        half = blob("split", 0.1, p["cortex"], seed=30 + k, squash=(1.3, 0.9, 0.8), rough=0.3, freq=1.0)
        cut(
            half,
            [((0, 0, 0), (0, 0, 1))],
            cap=material(
                "flint_black", (22, 22, 26), (52, 52, 58), kind="voronoi", scale=6, rough=0.2, bump=0.4, contrast=1.0
            ),
        )
        place(half, (x, y, 0.06), (60, 0, rz))


def _producer_settlements(p):
    # A heap of flint nodules brought from the mines, some split to show the black flint inside.
    rng = random.Random(5)
    positions = [
        (0, 0, 0.09),
        (-0.16, 0.05, 0.05),
        (0.15, 0.06, 0.05),
        (-0.05, -0.12, 0.05),
        (0.1, -0.12, 0.05),
        (-0.2, -0.12, 0.03),
        (0.0, 0.15, 0.05),
        (0.24, -0.04, 0.03),
        (-0.06, 0.02, 0.16),
    ]
    for k, loc in enumerate(positions):
        nod = blob("nodule", rng.uniform(0.07, 0.1), p["cortex"], seed=k, squash=(1.2, 0.9, 0.8), rough=0.3, freq=2.2)
        place(nod, loc, (0, 0, rng.uniform(0, 360)))
    for k, (x, y) in enumerate([(0.05, -0.3), (-0.17, -0.3)]):
        half = blob("split", 0.09, p["cortex"], seed=30 + k, squash=(1.2, 0.9, 0.8), rough=0.3, freq=2.2)
        cut(half, [((0, 0, 0), (0, 0, 1))])
        face = blob("face", 0.084, p["flint"], seed=30 + k, squash=(1.2, 0.9, 0.8), rough=0.3, freq=2.2)
        cut(face, [((0, 0, 0.0), (0, 0, 1))])
        face.scale = (1, 1, 0.02)
        face.location = (0, 0, 0.001)
        face.parent = half
        place(half, (x, y, 0.0), (-62, 0, 20 - 40 * k))


@scene("residual_loam", frame={"azimuth": -22, "elevation": 22})
def _residual_loam(p):
    # A pit dug into the loam, with flint nodules showing in its section and a heap of them on the edge.
    w, d, h = 0.9, 0.6, 0.7
    block = ground_block("ground", (w, d, h), p["loess"], top_mat=p["grass"])
    hole = lathe("pit", [(0, -0.55), (0.18, -0.54), (0.24, -0.3), (0.26, 0.05), (0, 0.05)], p["fill"])
    hole.location = (-0.12, -d / 2, 0)
    boolean(block, hole)
    for g in [o for o in block.users_scene[0].objects if o.name.startswith("ground_top")]:
        boolean(g, hole)
    rng = random.Random(2)
    for k in range(9):
        nod = blob("nodule", rng.uniform(0.03, 0.05), p["cortex"], seed=k, squash=(1.3, 1, 0.8), rough=0.35, freq=2.5)
        x = rng.choice([rng.uniform(-0.42, -0.4), rng.uniform(0.16, 0.42)])
        place(nod, (x, -d / 2 + 0.01, rng.uniform(-0.6, -0.15)))
    for k in range(5):
        nod = blob("nodule", 0.055, p["cortex"], seed=40 + k, squash=(1.3, 1, 0.8), rough=0.35, freq=2.5)
        place(nod, (0.22 + (k % 3) * 0.08, -0.05 + (k // 3) * 0.1, 0.04 + (k // 3) * 0.04))
    pick = tube(
        "antler_pick",
        [(-0.1, 0.18, 0.02), (0.05, 0.12, 0.05), (0.15, 0.15, 0.04)],
        [0.02, 0.018, 0.01],
        p["antler"],
        segments=10,
    )
    del pick


@scene("obsidian_east", frame={"azimuth": -20, "elevation": 45})
def _obsidian_east(p):
    # Glassy black Carpathian obsidian: a core and its blades, on a hide.
    hide = hide_sheet(p, 0.62, 0.46, seed=2, mat=p["hide"], sag=0.004)
    place(hide, (0.0, 0.0, -0.005))
    core = knapped_stone("core", 0.1, p["obsidian"], seed=7, squash=(1.0, 0.9, 1.1), cuts=14)
    place(core, (-0.12, 0.06, 0.09))
    for k in range(4):
        b = flint_blade(p, 0.17, 0.03, seed=k, mat=p["obsidian"])
        place(b, (0.09 + k * 0.035, -0.05 + k * 0.03, 0.004), (0, 0, 60 - k * 15))
    chunk = knapped_stone("chunk", 0.05, p["obsidian"], seed=11, squash=(1.2, 0.8, 0.6), cuts=8)
    place(chunk, (-0.12, -0.13, 0.02))


def _obsidian_east(p):
    # Glassy black Carpathian obsidian: a core and its blades.
    core = knapped_stone("core", 0.11, p["obsidian"], seed=7, squash=(1.0, 0.9, 1.2), cuts=12)
    place(core, (-0.08, 0.06, 0.1))
    for k in range(4):
        b = flint_blade(p, 0.15, 0.024, seed=k, mat=p["obsidian"])
        place(b, (0.08 + k * 0.03, -0.06 + k * 0.02, 0.004), (0, 0, 60 - k * 18))
    chunk = knapped_stone("chunk", 0.05, p["obsidian"], seed=11, squash=(1.2, 0.8, 0.6), cuts=8)
    place(chunk, (-0.1, -0.12, 0.02))


@scene("heavy_adze_heads", frame={"azimuth": -25, "elevation": 35})
def _heavy_adze_heads(p):
    # Two heavy polished adze heads on a sandstone grinding slab.
    slab = blob("slab", 0.3, p["sandstone"], seed=3, squash=(1.0, 0.7, 0.16), rough=0.06)
    cut(slab, [((0, 0, 0.02), (0, 0, 1)), ((0, 0, -0.02), (0, 0, -1))])
    a = adze_blade(p, 0.26, 0.085, 0.06, seed=1)
    place(a, (-0.02, 0.06, 0.02), (0, 0, 20))
    b = adze_blade(p, 0.22, 0.06, 0.07, seed=2, mat=p["serpentinite"])
    place(b, (0.04, -0.1, 0.02), (0, 0, -15))


def shoe_last_blade(p, length=0.2, seed=0):
    """A shoe-last adze: narrow, tall D section, flat underside."""
    return adze_blade(p, length, 0.038, 0.06, seed=seed)


@scene("shoe_last_adzes", frame={"azimuth": 90, "elevation": 8})
def _shoe_last_adzes(p):
    # The weapon adze: tall, narrow shoe-last blades of D section, two adzes crossed.
    for k in range(2):
        parts = hafted_adze(p, blade=shoe_last_blade(p, 0.22, seed=k))
        group(parts, loc=(0.05 * (1 - 2 * k), -0.2 * (1 - 2 * k), 0), rot=(-35, 0, 180 * k))


def _shoe_last_adzes(p):
    # The weapon adze: a tall, narrow shoe-last blade of D section; a second blade shows its section.
    parts = hafted_adze(p, blade=shoe_last_blade(p, 0.22))
    group(parts, rot=(-40, 0, 0))
    loose = shoe_last_blade(p, 0.22, seed=4)
    place(loose, (0.0, 0.06, 0.02), (0, -90, 10))


def _shoe_last_adzes(p):
    parts = hafted_adze(p, blade=shoe_last_blade(p, 0.2))
    nofit(parts[0])
    group(parts, rot=(-20, 0, 0))
    loose = shoe_last_blade(p, 0.2, seed=4)
    place(loose, (0.05, 0.12, 0.12), (0, 0, 70))


@scene("drilled_stone", frame={"azimuth": -20, "elevation": 25})
def _drilled_stone(p):
    # The disc mace head: a polished stone disc drilled through, on its haft, and a second one beside it.
    def disc(name):
        d = lathe(
            name,
            [
                (0.012, -0.028),
                (0.05, -0.026),
                (0.075, -0.01),
                (0.078, 0.0),
                (0.075, 0.01),
                (0.05, 0.026),
                (0.012, 0.028),
                (0.012, -0.028),
            ],
            p["serpentinite"],
            segments=48,
        )
        return d

    head = disc("mace_head")
    place(head, (0, 0, 0.5))
    shaft = tube("shaft", [(0, 0, -0.1), (0, 0, 0.56)], 0.0115, p["oak"], segments=12)
    nofit(shaft)
    loose = disc("disc")
    place(loose, (0.2, -0.05, 0.43), (70, 0, 20))


@scene("bone_points", frame={"azimuth": 0, "elevation": 80})
def _bone_points(p):
    # Slender bone arrowheads, hafted and loose, beside the bone they were cut from.
    def point(seed):
        pts = [(0.06, 0), (0.0, 0.007), (-0.05, 0.006), (-0.055, 0.0), (-0.05, -0.006), (0.0, -0.007)]
        dense = []
        for a, b in zip(pts, pts[1:] + pts[:1], strict=False):
            for k in range(4):
                t = k / 4
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return lens("bone_point", dense, 0.011, p["bone"], rings=3, smooth=True, seed=seed)

    for k, (y, rot) in enumerate([(-0.045, 6), (0.045, -4)]):
        head = point(k)
        parts = arrow(p, head, length=0.34)
        head.location = (0.05, 0, 0)
        nofit(*[o for o in parts if o.name.startswith(("shaft", "vane"))])
        group(parts, loc=(0.12, y, 0), rot=(0, 0, rot))
    loose = point(5)
    place(loose, (0.08, -0.11, 0), (0, 0, 20))
    bone = tube("bone", [(0.0, 0.14, 0), (0.18, 0.12, 0)], [0.014, 0.011], p["bone"], segments=12)
    for x in (0.0, 0.18):
        knob = blob("epiphysis", 0.024, p["bone"], seed=int(x * 10), squash=(0.8, 1.2, 0.8), rough=0.15)
        place(knob, (x, 0.14 - x * 0.11, 0))
    del bone


@scene("retouched_armatures", frame={"azimuth": 0, "elevation": 80})
def _retouched_armatures(p):
    # Trapeze armatures, finely retouched, set crosswise at the tip of the shafts (transverse arrowheads).
    def trapeze(seed):
        pts = [(0.012, -0.017), (0.012, 0.017), (-0.012, 0.009), (-0.012, -0.009)]
        dense = []
        for a, b in zip(pts, pts[1:] + pts[:1], strict=False):
            for k in range(3):
                t = k / 3
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return lens("trapeze", dense, 0.005, p["flint_honey"], rings=2, ridge=(0.6, 0.75), seed=seed)

    for k, (y, rot) in enumerate([(-0.05, 5), (0.05, -5)]):
        head = trapeze(k)
        parts = arrow(p, head, length=0.34)
        head.location = (0.01, 0, 0)
        nofit(*[o for o in parts if o.name.startswith(("shaft", "vane"))])
        group(parts, loc=(0.12, y, 0), rot=(0, 0, rot))
    for k in range(3):
        loose = trapeze(10 + k)
        place(loose, (0.06 + k * 0.045, -0.12, 0), (0, 0, 30 * k), 1.4)


def _retouched_armatures(p):
    # Trapeze armatures, finely retouched, set crosswise at the tip of the shafts (transverse arrowheads).
    def trapeze(seed):
        pts = [(0.012, -0.016), (0.012, 0.016), (-0.012, 0.009), (-0.012, -0.009)]
        dense = []
        for a, b in zip(pts, pts[1:] + pts[:1], strict=False):
            for k in range(3):
                t = k / 3
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return lens("trapeze", dense, 0.006, p["flint_honey"], rings=2, seed=seed)

    for k, (y, rot) in enumerate([(-0.05, 5), (0.05, -5)]):
        head = trapeze(k)
        parts = arrow(p, head, length=0.34)
        head.location = (0.01, 0, 0)
        nofit(*[o for o in parts if o.name.startswith(("shaft", "vane"))])
        group(parts, loc=(0.12, y, 0), rot=(0, 0, rot))
    for k in range(3):
        loose = trapeze(10 + k)
        place(loose, (0.06 + k * 0.045, -0.12, 0), (0, 0, 30 * k), 1.4)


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


def _hide_wraps(p):
    # A hide wrap folded and tied with a thong.
    body = blob("wrap", 0.2, p["hide"], seed=4, squash=(1.3, 0.8, 0.3), rough=0.06)
    fold = blob("fold", 0.19, p["hide_dark"], seed=5, squash=(1.2, 0.75, 0.2), rough=0.05)
    place(fold, (0.02, -0.02, 0.05), (0, 0, 8))
    for x in (-0.12, 0.12):
        ring = tube("thong", arc_points(0.08, 0, 360, 24), 0.007, p["cord"], segments=6, caps=False)
        place(ring, (x, 0, 0.02), (0, 90, 0), (1.0, 2.0, 1.0))
    tie = tube("tie", [(0.12, -0.17, 0.05), (0.16, -0.24, 0.0), (0.12, -0.3, -0.03)], 0.006, p["cord"], segments=6)
    del body, tie


@scene("thick_hide_wraps", frame={"azimuth": -25, "elevation": 12})
def _thick_hide_wraps(p):
    # A wrap of thick, layered hides on its stand, an arrow stopped in it.
    parts = wrap_torso(p, thick=True)
    nofit(parts[0])
    head = triangle_point(p, 0.05, 0.02, seed=3)
    arrow_parts = arrow(p, head, length=0.4)
    nofit(*[o for o in arrow_parts if o.name.startswith(("shaft", "vane"))])
    group(arrow_parts, loc=(0.03, -0.1, 0.3), rot=(0, -15, 120))


def _thick_hide_wraps(p):
    # Several thick hides laid one on another, an arrow stopped in them.
    for k in range(3):
        layer = blob("layer", 0.22, p["hide" if k % 2 else "hide_dark"], seed=k, squash=(1.3, 0.85, 0.12), rough=0.05)
        place(layer, (0.01 * k, -0.01 * k, 0.045 * k), (0, 0, 6 * k))
    head = triangle_point(p, 0.06, 0.02, seed=3)
    parts = arrow(p, head, length=0.4)
    nofit(*[o for o in parts if o.name.startswith(("shaft", "vane"))])
    group(parts, loc=(0.06, -0.04, 0.1), rot=(0, 50, 150))
    stitch = tube(
        "stitch",
        [(x, -0.18 + 0.01 * math.sin(x * 60), 0.11) for x in [i / 20 * 0.5 - 0.25 for i in range(21)]],
        0.004,
        p["cord"],
        segments=5,
    )
    del stitch


@scene("bark_bags", frame={"azimuth": -20, "elevation": 25})
def _bark_bags(p):
    # A sewn bark bag with a cord handle, and a coil of bast cord.
    bag = vessel(
        "bag",
        [(0.0, 0.0), (0.1, 0.0), (0.12, 0.02), (0.13, 0.15), (0.12, 0.28), (0.125, 0.3)],
        p["birch_bark"],
        wall=0.006,
        segments=40,
    )
    del bag
    for z in (0.06, 0.24):
        tube("seam", arc_points(0.128 + 0.004, 0, 360, 40, z=z), 0.004, p["cord"], segments=6, caps=False)
    handle = [(0.12 * math.cos(math.radians(a)), 0, 0.3 + 0.15 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    tube("handle", handle, 0.006, p["cord"], segments=6)
    for k in range(5):
        coil = tube("coil", arc_points(0.09 - k * 0.012, 0, 360, 32, z=0.012), 0.008, p["cord"], segments=6, caps=False)
        place(coil, (0.25, -0.08, 0.008 * (k % 2)))


@scene("spindle", frame={"azimuth": -20, "elevation": 25})
def _spindle(p):
    # A spindle with its clay whorl and spun thread, and two clay loom weights.
    tube("spindle", [(0, 0, -0.02), (0, 0, 0.3)], [0.005, 0.004], p["oak"], segments=8)
    whorl = lathe(
        "whorl",
        [(0.006, -0.012), (0.035, -0.01), (0.04, 0.0), (0.03, 0.012), (0.006, 0.014), (0.006, -0.012)],
        p["clay_fired"],
        segments=32,
    )
    place(whorl, (0, 0, 0.03))
    spun = lathe(
        "thread", [(0.004, 0.1), (0.02, 0.12), (0.028, 0.17), (0.02, 0.22), (0.004, 0.24)], p["linen"], segments=24
    )
    del spun
    thread = [(0.03 + 0.01 * math.sin(t * 6), -0.01 * t, 0.17 + 0.2 * t) for t in [i / 12 for i in range(13)]]
    tube("loose", [(0.02, 0, 0.17), *thread], 0.0015, p["linen"], segments=4)
    for k, x in enumerate((0.14, 0.24)):
        weight = lathe(
            "loom_weight",
            [(0.012, -0.03), (0.045, -0.028), (0.055, 0.0), (0.045, 0.028), (0.012, 0.03), (0.012, -0.03)],
            p["clay"],
            segments=32,
        )
        place(weight, (x, 0.06 - k * 0.05, 0.04), (90 if k == 0 else 70, 0, 30 - k * 20))


# ------------------------------------------------------------------ food


def bowl_contents(radius, height, mat, name="contents"):
    obj = lathe(name, [(0, height), (radius, height)], mat, segments=40)
    return obj


@scene("lentils_peas", frame={"azimuth": -20, "elevation": 40})
def _lentils_peas(p):
    # A bowl of lentils and peas, and pea pods beside it.
    parts = kumpf(p, 0.11, rim=120)
    del parts
    rng = random.Random(3)
    for k in range(70):
        r = 0.092 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        z = 0.155 + 0.02 * (1 - (r / 0.092) ** 2)
        if k % 2:
            seed_obj = blob("pea", 0.011, p["pea"], seed=k, rough=0.05, subdiv=2)
        else:
            seed_obj = blob("lentil", 0.011, p["lentil"], seed=k, squash=(1, 1, 0.4), rough=0.02, subdiv=2)
        place(seed_obj, (r * math.cos(a), r * math.sin(a), z), (rng.uniform(0, 60), rng.uniform(0, 60), 0))
    lathe("bed", [(0, 0.15), (0.095, 0.145), (0, 0.145)], p["lentil"], segments=32)
    for k in range(3):
        pod = blob("pod", 0.05, p["pea"], seed=k, squash=(1.0, 0.25, 0.18), rough=0.04)
        place(pod, (0.17 + 0.03 * k, -0.1 + 0.06 * k, 0.01), (0, 0, 60 + 20 * k))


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


@scene("dairying", frame={"azimuth": -20, "elevation": 35})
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


def _dairying(p):
    # A bowl of milk and a pierced sieve vessel for curds.
    kumpf(p, 0.12, rim=125)
    lathe("milk", [(0, 0.175), (0.105, 0.175), (0.0, 0.175)], p["milk"], segments=40)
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
    for k in range(3):
        drop = blob("drop", 0.008, p["milk"], seed=k, squash=(1, 1, 1.5), rough=0.0, subdiv=2)
        place(drop, (0.2, -0.08, -0.015 - 0.025 * k))


@scene("manured_plots", frame={"azimuth": -25, "elevation": 30})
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


def _wedges_mauls(p):
    # An oak trunk being split: two wooden wedges driven into the open crack, the maul beside it.
    parts = log(p, 0.8, 0.14)
    crack = prism(
        "crack", [(-0.42, 0.0), (0.42, 0.0), (0.42, 0.006), (0.2, 0.03), (-0.1, 0.03), (-0.42, 0.006)], 0.3, p["dark"]
    )
    place(crack, (0, 0, 0.0), (0, 0, 0))
    crack.rotation_euler = (math.radians(90), 0, 0)
    crack = box("crack", (0.7, 0.035, 0.16), p["dark"], loc=(0, 0, 0.09))
    boolean(parts[0], crack)
    for o in parts[1:]:
        boolean(o, crack)
    for x in (-0.18, 0.14):
        wedge = prism("wedge", [(-0.05, 0.0), (0.05, 0.0), (0.012, -0.2), (-0.012, -0.2)], 0.09, p["oak_fresh"])
        place(wedge, (x, 0, 0.3), (90, 0, 0))
    head = tube("maul", [(0, 0, 0), (0, 0, 0.22)], 0.07, p["oak_dark"], segments=20)
    handle = tube("maul_handle", [(0, 0, 0.11), (0.42, 0, 0.11)], 0.022, p["oak"], segments=10)
    group([head, handle], loc=(-0.15, -0.32, -0.07), rot=(0, 90, -25))


def _wedges_mauls(p):
    # An oak trunk being split: two wooden wedges driven into the crack, the maul beside it.
    parts = log(p, 0.8, 0.14)
    crack = box("crack", (0.82, 0.02, 0.16), p["dark"], loc=(0, 0, 0.09))
    boolean(parts[0], crack)
    for x in (-0.15, 0.12):
        wedge = prism("wedge", [(-0.03, 0.0), (0.03, 0.0), (0.006, -0.17), (-0.006, -0.17)], 0.06, p["oak_fresh"])
        place(wedge, (x, 0, 0.27), (90, 0, 90))
    head = tube("maul", [(0, 0, 0), (0, 0, 0.2)], 0.06, p["oak_dark"], segments=20)
    handle = tube("maul_handle", [(0, 0, 0.1), (0.4, 0, 0.1)], 0.02, p["oak"], segments=10)
    group([head, handle], loc=(-0.1, -0.3, -0.05), rot=(0, 90, -30))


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


def _split_planks(p):
    # An oak trunk split radially into wedge-shaped planks, seen from its end, two planks pulled away.
    r, length = 0.2, 0.5
    n = 8
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        outline = [(0.0, 0.0)] + [
            (r * math.cos(a0 + (a1 - a0) * i / 6), r * math.sin(a0 + (a1 - a0) * i / 6)) for i in range(7)
        ]
        wedge = prism("segment", outline, length, p["oak_fresh"])
        mid = (a0 + a1) / 2
        pull = 0.012 if k not in (1, 2) else 0.0
        place(wedge, (pull * math.cos(mid), 0, pull * math.sin(mid) + r), (90, 0, 0))
        wedge.location.y = 0
        if k in (1, 2):
            wedge.hide_render = True
        bark = tube(
            "bark",
            [
                (r * 1.02 * math.cos(a0 + (a1 - a0) * i / 6), r * 1.02 * math.sin(a0 + (a1 - a0) * i / 6), 0)
                for i in range(7)
            ],
            0.012,
            p["bark"],
            segments=6,
        )
        bark.hide_render = k in (1, 2)
        bark.parent = wedge
        bark.scale = (1, 1, 1)
        bark.location = (0, 0, 0)
        bark.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0)))
        bark.hide_render = True
    for k in range(2):
        a0, a1 = 2 * math.pi * 1 / n, 2 * math.pi * 2 / n
        outline = [(0.0, 0.0)] + [
            (r * math.cos(a0 + (a1 - a0) * i / 6), r * math.sin(a0 + (a1 - a0) * i / 6)) for i in range(7)
        ]
        plank = prism("plank", outline, length * 1.4, p["oak_fresh"])
        place(plank, (0.32 + 0.0 * k, -0.1, 0.0 + 0.0), (0, 90, 70))
        plank.rotation_euler = (math.radians(-90 + 25 * k), 0, math.radians(-90))
        plank.location = (0.35, -0.15 + 0.12 * k, 0.03 + 0.05 * k)
    wedge_tool = prism("wedge", [(-0.03, 0.0), (0.03, 0.0), (0.006, -0.15), (-0.006, -0.15)], 0.06, p["oak_dark"])
    place(wedge_tool, (-0.05, -0.3, 0.0), (0, 0, 30))


def _split_planks(p):
    # Radially split oak planks, wedge-shaped in section, stacked beside the half trunk they came from.
    half = log(p, 0.8, 0.16)
    cut(half[0], [((0, 0, 0), (0, 0, 1))])
    for o in half[1:]:
        cut(o, [((0, 0, 0), (0, 0, 1))])
    for o in half:
        o.location.y += 0.22
    for k in range(4):
        plank = prism("plank", [(-0.04, 0.0), (0.04, 0.0), (0.004, 0.15), (-0.004, 0.15)], 0.9, p["oak_fresh"])
        place(plank, (0.0, -0.06 - k * 0.0, 0.0 + k * 0.05), (0, 90, 0))
        plank.rotation_euler = (math.radians(90), 0, math.radians(90))
        plank.location = (0.04 * k, -0.12, 0.02 + 0.042 * k)
        plank.rotation_euler = (math.radians(0), math.radians(90), 0)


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


@scene("fire_hollowed", frame={"azimuth": -25, "elevation": 50})
def _fire_hollowed(p):
    # An oak log being hollowed into a dugout: charred inside, embers and flames along the hollow.
    parts = log(p, 1.0, 0.13)
    hollow = blob("hollow", 0.4, p["charcoal"], seed=1, squash=(1.0, 0.24, 0.3), rough=0.02)
    place(hollow, (0, 0, 0.13))
    boolean(parts[0], hollow)
    inner = blob("char", 0.395, p["charcoal"], seed=1, squash=(1.0, 0.235, 0.295), rough=0.02)
    cut(inner, [((0, 0, 0.0), (0, 0, 1))])
    place(inner, (0, 0, 0.13))
    for k in range(4):
        ember = blob("ember", 0.035, p["ember"], seed=k, squash=(1.4, 1, 0.6), rough=0.3)
        place(ember, (-0.24 + k * 0.16, 0, 0.03))
        group(flame(p, 0.12 + 0.04 * (k % 2), seed=k), loc=(-0.24 + k * 0.16, 0.0, 0.03))


def _fire_hollowed(p):
    # An oak log being hollowed into a dugout: charred inside, embers and small flames along the hollow.
    parts = log(p, 1.0, 0.13)
    hollow = blob("hollow", 0.4, p["charcoal"], seed=1, squash=(1.0, 0.25, 0.3), rough=0.02)
    place(hollow, (0, 0, 0.11))
    boolean(parts[0], hollow)
    inner = blob("char", 0.39, p["charcoal"], seed=1, squash=(1.0, 0.24, 0.29), rough=0.02)
    cut(inner, [((0, 0, 0.0), (0, 0, 1))])
    place(inner, (0, 0, 0.11))
    for k in range(5):
        ember = blob("ember", 0.03, p["ember"], seed=k, squash=(1.4, 1, 0.6), rough=0.3)
        place(ember, (-0.25 + k * 0.12, 0, 0.0))
        flame = lathe("flame", [(0, 0), (0.018, 0.01), (0.012, 0.05), (0, 0.08)], p["fire"], segments=12)
        place(flame, (-0.25 + k * 0.12, 0.0, 0.0), (0, 0, 0), (1, 1, 0.8 + 0.3 * (k % 2)))
    adze = hafted_adze(p)
    nofit(adze[0])
    group(adze, loc=(0.2, -0.3, -0.1), rot=(-20, 0, 110), scale=0.8)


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


@scene("trench_walls", frame={"azimuth": -25, "elevation": 22})
def _trench_walls(p):
    # The section of a continuous bedding trench, the wall posts standing close in it.
    w, d, h = 0.9, 0.6, 0.45
    block = ground_block(
        "ground",
        (w, d, h),
        p["loess"],
        top_mat=material("floor", (120, 94, 68), (96, 72, 50), scale=9, rough=1, bump=0.4),
    )
    trench = box("trench", (0.16, d + 0.1, 0.3), p["fill"], loc=(0, 0, -0.14))
    boolean(block, trench)
    for g in [o for o in block.users_scene[0].objects if o.name.startswith("ground_top")]:
        boolean(g, trench)
    box("trench_fill", (0.16, d, 0.28), p["fill"], loc=(0, 0, -0.15))
    for k in range(7):
        y = -d / 2 + 0.05 + k * 0.083
        cylinder("wall_post", 0.035, 0.75, p["oak"], loc=(0, y, -0.28), segments=12)
    for row in range(4):
        z = 0.1 + row * 0.08
        tube(
            "rod",
            [(0.0 + 0.03 * ((k + row) % 2 * 2 - 1), -d / 2 + 0.05 + k * 0.083, z) for k in range(7)],
            0.01,
            p["oak_dark"],
            segments=6,
        )


@scene("timber_builders", frame={"azimuth": -35, "elevation": 20})
def _timber_builders(p):
    # A timber frame going up: posts, a tie beam, rafters, and an adze in the beam.
    for x in (-0.35, 0.35):
        for y in (-0.15, 0.15):
            tube("post", [(x, y, 0), (x, y, 0.55)], 0.03, p["oak"], segments=12)
    for y in (-0.15, 0.15):
        tube("tie", [(-0.42, y, 0.55), (0.42, y, 0.55)], 0.03, p["oak"], segments=12)
    for x in (-0.35, 0.0, 0.35):
        tube("rafter", [(x, -0.3, 0.5), (x, 0.0, 0.85), (x, 0.3, 0.5)], 0.02, p["oak_dark"], segments=10)
    tube("ridge", [(-0.45, 0, 0.85), (0.45, 0, 0.85)], 0.022, p["oak_dark"], segments=10)
    adze = hafted_adze(p)
    group(adze, loc=(0.1, -0.16, 0.6), rot=(-120, 0, 0), scale=0.8)


# ----------------------------------------------------------- walls and houses


@scene("communal_digging", frame={"azimuth": -30, "elevation": 32})
def _communal_digging(p):
    # A ditch being dug: the trench in the loess, the spoil heap, an antler pick, a wooden spade, a basket of earth.
    w, d, h = 1.0, 0.7, 0.45
    block = ground_block("ground", (w, d, h), p["loess"], top_mat=p["grass"])
    trench = prism("trench", [(-0.16, 0.06), (0.16, 0.06), (0.05, -0.3), (-0.05, -0.3)], d + 0.2, p["fill"])
    place(trench, (-0.1, 0, 0), (90, 0, 0))
    boolean(block, trench)
    for g in [o for o in block.users_scene[0].objects if o.name.startswith("ground_top")]:
        boolean(g, trench)
    spoil = blob("spoil", 0.2, p["loess_flat"], seed=3, squash=(0.9, 1.6, 0.5), rough=0.2)
    place(spoil, (0.25, 0.0, 0.0))
    tube(
        "antler_pick",
        [(-0.42, -0.2, 0.05), (-0.25, -0.18, 0.12), (-0.08, -0.22, 0.14)],
        [0.022, 0.02, 0.012],
        p["antler"],
        segments=10,
    )
    tine = tube("tine", [(-0.38, -0.2, 0.07), (-0.36, -0.28, 0.02)], [0.016, 0.006], p["antler"], segments=8)
    del tine
    blade = prism("spade", ellipse(0.07, 0.045, 20), 0.012, p["oak_fresh"])
    place(blade, (0.1, -0.3, 0.12), (70, 0, -20))
    tube("spade_handle", [(0.13, -0.27, 0.19), (0.32, -0.12, 0.55)], 0.012, p["oak"], segments=8)
    basket = vessel("basket", [(0.0, 0.0), (0.07, 0.0), (0.1, 0.05), (0.11, 0.09)], p["birch_bark"], wall=0.006)
    place(basket, (0.36, -0.2, 0.0))
    earth = blob("earth", 0.1, p["loess_flat"], seed=5, squash=(1, 1, 0.5), rough=0.2)
    place(earth, (0.36, -0.2, 0.08))


@scene("baffled_gates", frame={"azimuth": -20, "elevation": 45})
def _baffled_gates(p):
    # Two palisade ends overlapping with a passage between them: an enemy must turn to come in.
    w = 0.07
    ground_block("ground", (1.0, 0.8, 0.06), p["grass"])
    left = [(-0.45 + k * w, -0.1) for k in range(10)] + [(0.2, -0.1 + w * k) for k in range(1, 3)]
    right = [(0.45 - k * w, 0.1) for k in range(10)] + [(-0.2, 0.1 - w * k) for k in range(1, 3)]
    posts_row(p, left, 0.32, 0.03, seed=1)
    posts_row(p, right, 0.32, 0.03, seed=2)
    pts = [(0.42, -0.38, 0.003), (0.31, -0.05, 0.003), (0.0, 0.0, 0.003), (-0.31, 0.05, 0.003), (-0.42, 0.38, 0.003)]
    path = tube("path", pts, 0.06, material("path", (150, 120, 84), (120, 92, 64), scale=10), segments=8)
    path.scale = (1, 1, 0.05)


@scene("bowmen_door", frame={"azimuth": -20, "elevation": 12})
def _bowmen_door(p):
    # The doorway of a longhouse, a bow and quiver of arrows standing ready beside it.
    wall = box("wall", (0.9, 0.08, 0.6), p["daub"], loc=(0, 0, 0.3))
    door = box("door", (0.22, 0.2, 0.44), p["dark"], loc=(-0.05, 0, 0.22))
    boolean(wall, door)
    box("void", (0.22, 0.01, 0.44), p["dark"], loc=(-0.05, 0.03, 0.22))
    for x in (-0.18, 0.08):
        cylinder("jamb", 0.03, 0.62, p["oak"], loc=(x, -0.03, 0))
    tube("lintel", [(-0.25, -0.04, 0.46), (0.15, -0.04, 0.46)], 0.028, p["oak"], segments=10)
    roof = box("eaves", (1.0, 0.25, 0.04), p["thatch"], loc=(0, -0.08, 0.66), rot=(-25, 0, 0))
    del roof
    bow = [(0.24 + 0.05 * math.sin(math.pi * t), -0.1, 0.02 + 0.6 * t) for t in [i / 16 for i in range(17)]]
    tube("bow", bow, [0.008 + 0.006 * math.sin(math.pi * i / 16) for i in range(17)], p["oak_fresh"], segments=8)
    tube("string", [bow[0], bow[-1]], 0.0015, p["cord"], segments=4)
    quiver = vessel("quiver", [(0.0, 0.0), (0.04, 0.0), (0.045, 0.3)], p["hide_dark"], wall=0.004)
    place(quiver, (0.34, -0.12, 0.0), (0, 8, 0))
    for k in range(4):
        tube(
            "arrow",
            [(0.34 + 0.01 * (k - 1.5), -0.12, 0.2), (0.38 + 0.012 * (k - 1.5), -0.12, 0.48)],
            0.004,
            p["oak_fresh"],
            segments=6,
        )
        vane = prism("vane", [(0, 0), (0.08, 0), (0.07, 0.015), (0.01, 0.018)], 0.001, p["feather"])
        place(vane, (0.38 + 0.012 * (k - 1.5), -0.12, 0.4), (0, -80, 30 * k))


@scene("extended_households", frame={"azimuth": -30, "elevation": 30})
def _extended_households(p):
    # A full longhouse and, beside it, the frame of the next household's house going up.
    ground_block("ground", (1.6, 1.0, 0.06), p["grass"])
    group(longhouse(p, 1.1, 0.32), loc=(-0.15, 0.18, 0), rot=(0, 0, 0))
    for k in range(5):
        x = -0.1 + k * 0.14
        for y in (-0.28, -0.08):
            cylinder("frame_post", 0.016, 0.16, p["oak_fresh"], loc=(x + 0.18, y, 0), segments=8)
    for y in (-0.28, -0.08):
        tube("plate", [(0.06, y, 0.16), (0.68, y, 0.16)], 0.012, p["oak_fresh"], segments=6)
    for k in range(5):
        x = 0.08 + k * 0.14
        tube("rafter", [(x, -0.33, 0.13), (x, -0.18, 0.3), (x, -0.03, 0.13)], 0.009, p["oak_fresh"], segments=6)


@scene("wives", frame={"azimuth": -15, "elevation": 4, "lens": 35, "crop_bottom": 0.0}, lights={"sun": 1.0})
def _wives(p):
    # A woman walking on the path from another village, whose longhouses stand far behind her.
    actor("units/neolithic/lbk/unarmed_female.xml", (0, 0, 0), heading=-25, animation="walk", frame=0.25)
    houses = longhouse(p, 24, 7) + longhouse(p, 20, 6.5)
    group(houses[: len(houses) // 2], loc=(-11, 24, 0), rot=(0, 0, 35))
    group(houses[len(houses) // 2 :], loc=(12, 34, 0), rot=(0, 0, -30))
    nofit(*houses)
    ground = box("ground", (300, 300, 0.2), p["grass"], loc=(0, 100, -0.1))
    nofit(ground)
    path = tube(
        "path",
        [(-1.0, -8, 0.02), (0.0, 4, 0.02), (-3, 14, 0.02), (-8, 22, 0.02)],
        1.4,
        material("path", (170, 140, 96), (140, 110, 74), scale=1),
        segments=8,
    )
    path.scale = (1, 1, 0.02)
    nofit(path)


@scene("boundary_pots", frame={"azimuth": -20, "elevation": 25})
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


@scene("burial_houses", frame={"azimuth": -25, "elevation": 40})
def _burial_houses(p):
    # A grave dug beside the wall of a longhouse: a crouched burial with a bowl.
    ground_block("ground", (1.2, 0.9, 0.08), p["grass"])
    grave = blob("grave", 0.35, p["fill"], seed=1, squash=(1.0, 0.6, 0.06), rough=0.02)
    place(grave, (-0.1, -0.12, 0.001))
    group(skull(p, 0.8), loc=(-0.3, -0.1, 0.04), rot=(-70, 0, -60))
    for k in range(4):
        bone = tube("long_bone", [(0, 0, 0), (0.18, 0, 0)], 0.012, p["bone"], segments=8)
        place(bone, (-0.15 + 0.06 * k, -0.18 + 0.03 * (k % 2), 0.025), (0, 0, 20 + 30 * k))
    group(kumpf(p, 0.06), loc=(0.12, -0.05, 0.005))
    group(longhouse(p, 1.0, 0.3), loc=(0.0, 0.32, 0))


@scene("grave_goods", frame={"azimuth": -15, "elevation": 55})
def _grave_goods(p):
    # Goods laid in an old man's grave: an adze, a bowl, Spondylus ornaments, red ochre.
    ground_block("ground", (1.0, 0.75, 0.08), p["loess_flat"])
    grave = blob("grave", 0.36, p["fill"], seed=1, squash=(1.0, 0.65, 0.06), rough=0.02)
    place(grave, (0, 0, 0.001))
    blade = adze_blade(p, 0.2, 0.06, 0.045, seed=3)
    place(blade, (-0.12, 0.05, 0.02), (0, 0, 15))
    group(kumpf(p, 0.08), loc=(0.15, 0.06, 0.005))
    for k in range(9):
        bead = cylinder("bead", 0.012, 0.01, p["spondylus_white"], segments=12)
        a = math.radians(200 + k * 17)
        place(bead, (0.0 + 0.12 * math.cos(a), -0.02 + 0.08 * math.sin(a), 0.025), (0, 90, math.degrees(a)))
    buckle = tube("buckle", arc_points(0.035, 0, 360, 24), 0.01, p["spondylus_white"], segments=8, caps=False)
    place(buckle, (0.2, -0.13, 0.02), (0, 0, 0), (1.3, 1, 0.8))
    ochre = blob("ochre", 0.12, p["ochre"], seed=2, squash=(1, 0.8, 0.05), rough=0.4)
    place(ochre, (-0.18, -0.12, 0.012))


@scene("status_by_age", frame={"azimuth": -20, "elevation": 25})
def _status_by_age(p):
    # Three steps, each with richer goods: a bowl; a bowl and an adze; a bowl, an adze and Spondylus.
    for k in range(3):
        box(
            "step",
            (0.3, 0.3, 0.08 + 0.1 * k),
            p["sandstone"],
            loc=(-0.32 + 0.32 * k, 0, (0.08 + 0.1 * k) / 2),
            bevel=0.01,
        )
        top = 0.08 + 0.1 * k
        group(kumpf(p, 0.055), loc=(-0.32 + 0.32 * k - (0.06 if k else 0), 0.05, top))
        if k >= 1:
            blade = adze_blade(p, 0.13, 0.04, 0.03, seed=k)
            place(blade, (-0.32 + 0.32 * k + 0.06, -0.05, top), (0, 0, 70))
        if k == 2:
            ring = tube("arm_ring", arc_points(0.05, 0, 360, 32), 0.01, p["spondylus_white"], segments=8, caps=False)
            place(ring, (0.32 + 0.0, -0.06, top + 0.06), (70, 0, 0))


@scene("red_ochre", frame={"azimuth": -20, "elevation": 40})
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


def _broken_figurines(p):
    # A clay figurine broken at the neck: the body with its arm stubs and incised bands, the head lying beside it.
    body = blob("figure", 0.1, p["clay_fired"], seed=1, squash=(0.75, 0.42, 1.5), rough=0.03)
    cut(body, [((0, 0, 0.1), (0, 0, 1)), ((0, 0, -0.12), (0, 0, -1))], cap=p["clay"])
    place(body, (0, 0, 0.12))
    for side in (-1, 1):
        tube("arm", [(side * 0.04, 0, 0.19), (side * 0.1, -0.01, 0.17)], [0.024, 0.016], p["clay_fired"], segments=12)
    mark = material("incision", (60, 40, 28), kind="flat", rough=0.9)
    for k in range(3):
        z = 0.04 + 0.03 * k
        pts = [
            (0.075 * math.cos(a) * (1 - 0.0 * k), 0.042 * math.sin(a) + 0.0, z)
            for a in [2 * math.pi * i / 40 for i in range(41)]
        ]
        band = tube("band", pts, 0.0028, mark, segments=5, caps=False)
        band.scale = (0.96 + 0.05 * k, 1.02, 1)
    head = blob("head", 0.05, p["clay_fired"], seed=2, squash=(0.9, 0.8, 1.05), rough=0.03)
    cut(head, [((0, 0, -0.035), (0, 0, -1))], cap=p["clay"])
    for side in (-1, 1):
        eye = tube("eye", [(-0.013, 0, 0), (0.013, 0, 0)], 0.004, mark, segments=5)
        eye.parent = head
        eye.location = (side * 0.018, -0.039, 0.008)
        eye.rotation_euler = (0, 0, math.radians(side * 12))
    nose = blob("nose", 0.012, p["clay_fired"], seed=3, squash=(0.6, 0.8, 1.6), rough=0.0, subdiv=2)
    nose.parent = head
    nose.location = (0, -0.043, -0.008)
    place(head, (0.17, -0.07, 0.04), (-80, 0, 20))


def _broken_figurines(p):
    # A clay figurine broken across: the body standing, the head with incised eyes lying beside it.
    body = lathe(
        "figure",
        [(0, 0), (0.06, 0.0), (0.05, 0.08), (0.04, 0.16), (0.032, 0.2), (0.0, 0.21)],
        p["clay_fired"],
        segments=32,
    )
    cut(body, [((0, 0, 0.17), (0.3, 0.2, 1))])
    for side in (-1, 1):
        arm = tube("arm", [(0, 0, 0.15), (side * 0.07, -0.01, 0.12)], [0.02, 0.012], p["clay_fired"], segments=10)
        del arm
    mark = material("incision", (60, 40, 28), kind="flat", rough=0.9)
    for z in (0.04, 0.07):
        tube("band", arc_points(0.056 - z * 0.08, 0, 360, 32, z=z), 0.003, mark, segments=5, caps=False)
    head = blob("head", 0.045, p["clay_fired"], seed=2, squash=(0.9, 0.85, 1.1), rough=0.03)
    place(head, (0.16, -0.06, 0.04), (0, 70, -30))
    for side in (-1, 1):
        eye = tube("eye", [(-0.012, 0, 0), (0.012, 0, 0)], 0.0035, mark, segments=5)
        eye.parent = head
        eye.location = (side * 0.017, -0.04, 0.005)
        eye.rotation_euler = (0, 0, math.radians(side * 12))
    nose = blob("nose", 0.01, p["clay_fired"], seed=3, squash=(0.6, 0.8, 1.6), rough=0.0, subdiv=2)
    nose.parent = head
    nose.location = (0, -0.044, -0.01)
    neck = blob("neck", 0.03, p["clay_fired"], seed=6, squash=(1, 1, 0.6), rough=0.1)
    place(neck, (-0.1, -0.12, 0.01))


@scene("old_men", frame={"azimuth": -20, "elevation": 30})
def _old_men(p):
    # A hearth ringed with stones, and the elders' staffs leaning together over it.
    for k in range(10):
        a = 2 * math.pi * k / 10
        stone = blob("stone", 0.05, p["granite"], seed=k, squash=(1.2, 1, 0.7), rough=0.15)
        place(stone, (0.18 * math.cos(a), 0.18 * math.sin(a), 0.02))
    for k in range(4):
        wood = tube("firewood", [(-0.1, 0, 0.01), (0.1, 0, 0.05)], 0.018, p["charcoal"], segments=8)
        place(wood, (0, 0, 0.0), (0, 0, 45 * k))
    for k in range(3):
        ember = blob("ember", 0.05, p["ember"], seed=k, squash=(1.2, 1, 0.5), rough=0.3)
        place(ember, (0.04 * math.cos(k * 2), 0.04 * math.sin(k * 2), 0.02))
    group(flame(p, 0.22), loc=(0, 0, 0.02))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        foot = (0.34 * math.cos(a), 0.34 * math.sin(a), 0.0)
        top = (0.03 * math.cos(a), 0.03 * math.sin(a), 0.62)
        tube("staff", [foot, top, (top[0] * 0.2, top[1] * 0.2, 0.7)], 0.012, p["oak_dark"], segments=8)
    tube("binding", arc_points(0.035, 0, 360, 16, z=0.6), 0.006, p["cord"], segments=5, caps=False)


@scene("raiding_parties", frame={"azimuth": -10, "elevation": 30})
def _raiding_parties(p):
    # A burning torch, a bow and arrows: the raids of the late phase.
    bow = [(-0.34 + 0.68 * t, 0.08 * math.sin(math.pi * t), 0.0) for t in [i / 16 for i in range(17)]]
    bow_obj = tube(
        "bow", bow, [0.009 + 0.009 * math.sin(math.pi * i / 16) for i in range(17)], p["oak_fresh"], segments=8
    )
    string = tube("string", [bow[0], bow[-1]], 0.002, p["cord"], segments=4)
    group([bow_obj, string], loc=(0, -0.05, 0), rot=(0, 0, 35))
    torch = [tube("torch", [(0, 0, -0.35), (0, 0, 0.2)], [0.016, 0.02], p["oak_dark"], segments=10)]
    head = blob("torch_head", 0.042, p["charcoal"], seed=1, squash=(1, 1, 1.6), rough=0.2)
    place(head, (0, 0, 0.22))
    fire = flame(p, 0.24)
    for o in fire:
        o.location.z += 0.25
    group([*torch, head, *fire], loc=(0.05, 0.08, 0.3), rot=(-15, 20, 0))
    for k in range(3):
        head_k = triangle_point(p, 0.05, 0.02, seed=k)
        parts = arrow(p, head_k, length=0.45)
        group(parts, loc=(0.22, -0.22 + 0.03 * k, -0.02), rot=(0, 0, -40 + 6 * k))


def _raiding_parties(p):
    # A bow and a burning torch crossed over a sheaf of arrows: the raids of the late phase.
    bow = [(-0.34 + 0.68 * t, 0.08 * math.sin(math.pi * t), 0.0) for t in [i / 16 for i in range(17)]]
    bow_obj = tube(
        "bow", bow, [0.009 + 0.009 * math.sin(math.pi * i / 16) for i in range(17)], p["oak_fresh"], segments=8
    )
    string = tube("string", [bow[0], bow[-1]], 0.002, p["cord"], segments=4)
    group([bow_obj, string], rot=(0, 0, 40))
    torch = tube("torch", [(0, 0, -0.3), (0, 0, 0.2)], [0.016, 0.02], p["oak_dark"], segments=10)
    head = blob("torch_head", 0.04, p["charcoal"], seed=1, squash=(1, 1, 1.6), rough=0.2)
    place(head, (0, 0, 0.22))
    fire = group(flame(p, 0.22), loc=(0, 0, 0.24))
    del fire
    group(
        [torch, head] + [o for o in head.users_scene[0].objects if o.name.startswith("flame")],
        loc=(0.0, 0.05, 0.05),
        rot=(0, 0, 0),
    )
    torch_group = [torch, head] + [
        o for o in head.users_scene[0].objects if o.name.startswith("flame") and o.parent is not None
    ]
    del torch_group
    for k in range(3):
        head_k = triangle_point(p, 0.05, 0.02, seed=k)
        parts = arrow(p, head_k, length=0.45)
        group(parts, loc=(0.2, -0.2 + 0.03 * k, -0.02), rot=(0, 0, -45 + 6 * k))


def _raiding_parties(p):
    # A burning torch crossed with a bow, arrows beside them: the raids of the late phase.
    bow = [(-0.3 + 0.6 * t, 0.07 * math.sin(math.pi * t), 0.0) for t in [i / 16 for i in range(17)]]
    bow_obj = tube(
        "bow", bow, [0.008 + 0.008 * math.sin(math.pi * i / 16) for i in range(17)], p["oak_fresh"], segments=8
    )
    string = tube("string", [bow[0], bow[-1]], 0.0018, p["cord"], segments=4)
    group([bow_obj, string], rot=(0, 0, 40))
    torch = tube("torch", [(0, 0, 0), (0, 0, 0.5)], [0.016, 0.02], p["oak_dark"], segments=10)
    head = blob("torch_head", 0.04, p["charcoal"], seed=1, squash=(1, 1, 1.6), rough=0.2)
    place(head, (0, 0, 0.5))
    flame = lathe("flame", [(0, 0), (0.05, 0.03), (0.04, 0.1), (0.02, 0.17), (0, 0.24)], p["fire"], segments=16)
    place(flame, (0, 0, 0.52))
    group([torch, head, flame], loc=(0.0, 0.0, -0.25), rot=(80, 0, -50))
    for k in range(3):
        head_k = triangle_point(p, 0.05, 0.02, seed=k)
        parts = arrow(p, head_k, length=0.4)
        group(parts, loc=(0.0, -0.18 + 0.03 * k, -0.02), rot=(0, 0, -20 + 6 * k))


# ---------------------------------------------------------------- phases


def valley(p, w=1.6, d=1.1):
    ground_block("ground", (w, d, 0.08), p["grass"])
    river = [(-w / 2, -0.35 + 0.1 * math.sin(t * 5), 0.004) for t in [0]]
    del river
    pts = [(-w / 2 + w * t, -d / 2 + 0.12 + 0.06 * math.sin(t * 7), 0.003) for t in [i / 30 for i in range(31)]]
    water = tube("river", pts, 0.06, p["water"], segments=8)
    water.scale = (1, 1, 0.05)


@scene("phase_town", frame={"azimuth": -30, "elevation": 30}, badge="II")
def _phase_town(p):
    # A settlement chamber: farms spread along a stream, each a longhouse.
    valley(p)
    for _k, (x, y, r) in enumerate([(-0.45, 0.28, 10), (0.2, 0.32, -5), (0.48, -0.05, 15), (-0.12, 0.0, 0)]):
        group(longhouse(p, 0.5, 0.17), loc=(x, y, 0), rot=(0, 0, r + 25))


def _phase_town(p):
    # A settlement chamber: farms spread along a stream, each a longhouse with its yard.
    valley(p)
    for _k, (x, y, r) in enumerate([(-0.45, 0.25, 10), (0.15, 0.3, -5), (0.5, -0.05, 15), (-0.15, -0.05, 0)]):
        group(longhouse(p, 0.5, 0.15, wall=0.06, roof=0.13), loc=(x, y, 0), rot=(0, 0, r - 35))


@scene("phase_city", frame={"azimuth": -25, "elevation": 35}, badge="III")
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
        group(longhouse(p, 0.32, 0.1), loc=(x, y, 0), rot=(0, 0, 25 + rng.uniform(-6, 6)))


# ------------------------------------------------------------- herds (game actors)

COW = ("fauna/cow.xml", ("beige", "cattle_horned"))


@scene("mixed_herds", frame={"azimuth": -30, "elevation": 18})
def _mixed_herds(_palette):
    # Cattle, sheep, goats and pigs together: the mixed herd of the first farmers.
    actor(COW[0], (0.0, 1.5, 0), heading=25, prefer=COW[1])
    actor("fauna/sheep1.xml", (-2.6, -0.6, 0), heading=-30)
    actor("fauna/goat.xml", (2.4, -0.8, 0), heading=50)
    actor("fauna/pig1.xml", (0.3, -1.6, 0), heading=-10)


@scene("mature_herds", frame={"azimuth": -40, "elevation": 14})
def _mature_herds(p):
    # A grown cow beside a bowl of milk: herds kept for milk as much as for meat.
    actor(COW[0], (0.0, 0.0, 0), heading=40, prefer=COW[1])
    group(kumpf(p, 0.45), loc=(1.6, -1.6, 0))
    cylinder("milk", 0.42, 0.01, p["milk"], loc=(1.6, -1.6, 0.6), segments=40)


@scene("neighbourhood_herds", frame={"azimuth": -25, "elevation": 35})
def _neighbourhood_herds(p):
    # Three yards side by side, one of sheep, one of pigs, one of cattle: neighbourhoods specialised in a herd.
    ground_block("ground", (18, 9, 0.4), p["grass"])
    for k, x in enumerate((-6, 0, 6)):
        ring = [(x + 2.6 * math.cos(a), 2.6 * math.sin(a)) for a in [2 * math.pi * i / 22 for i in range(22)]]
        posts_row(p, ring, 1.3, 0.09, seed=k)
        box(
            "yard",
            (4.6, 4.6, 0.02),
            material("yard", (128, 104, 72), (104, 82, 56), scale=2, rough=1),
            loc=(x, 0, 0.01),
            rot=(0, 0, 45),
        ).scale = (1, 1, 1)
    actor("fauna/sheep1.xml", (-6.6, 0.6, 0), heading=-20)
    actor("fauna/sheep2.xml", (-5.4, -0.8, 0), heading=40)
    actor("fauna/pig1.xml", (-0.5, 0.5, 0), heading=20)
    actor("fauna/pig1.xml", (0.7, -0.7, 0), heading=-40)
    actor(COW[0], (6.0, 0.0, 0), heading=30, prefer=COW[1], scale=0.8)
