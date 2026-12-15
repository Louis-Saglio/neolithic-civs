"""Dugout canoe of the Linear Pottery civilisation: one oak trunk, hollowed by fire and adze.

    blender -b --factory-startup --python tools/blender/dugout.py -- --out mod/art

No LBK boat survives (docs/civs/linear-pottery.md, sections 12 and 13: the
canoe is a marked hypothesis), but oak felling and fire-hollowing skills are
attested. The shape is the plain European logboat: a split-off trunk, the
round bottom of the log kept, thick blunt ends left solid, the inside charred
and dressed with the adze, a low rim. It carries a hide bundle in the owner's
colour and two crew members (prop points `paddler_front`, `paddler_back`;
the actor puts people with paddles there).

Units are the game's (the person next to it is 3.85 tall): the boat is
11.5 long and 1.6 wide, about 5 m by 0.7 m at the people's scale.

`build_hull` takes the shape as a `Hull`, so that tools/blender/card_dugouts.py
builds the Cardial canoes of La Marmotta from the same trunk.
"""

import math
import os
import sys
from dataclasses import dataclass


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import materials
from neolithic_art.geometry import MeshBuilder
from neolithic_art.model import Model, main
from neolithic_art.texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


@dataclass
class Hull:
    """The shape of a dugout (game units; the waterline is z = 0, the bow at +Y)."""

    length: float = 11.5
    radius: float = 0.82  # of the trunk, at the stern
    bow_ratio: float = 1.0  # width at the bow over width at the stern
    axis_z: float = -0.12  # height of the trunk's axis
    rim_z: float = 0.5  # where the trunk was split off
    wall: float = 0.13
    floor: float = 0.18
    solid_end: float = 0.75  # length of the solid block left at each end
    ribs: tuple[float, ...] = ()  # transverse reinforcements left in the trunk, at these fractions of the length
    crew: tuple[float, ...] = (0.5 + 2.9 / 11.5, 0.5 - 3.4 / 11.5)  # where the crew kneels (of the length), bow first
    bundles: tuple[float, ...] = (0.5 + 0.6 / 11.5,)  # rolled hides in the owner's colour amidships
    pole: bool = True  # a short mooring pole
    catch: float = 0.5 - 0.8 / 11.5  # where the catch lies when fishing


LBK = Hull()

REGIONS = {
    "hewn": (8, 8, 240, 240),
    "charred": (264, 8, 240, 240),
    "rim": (8, 264, 240, 112),
    "endgrain": (264, 264, 112, 112),
    "hide": (392, 264, 112, 112),
    "cord": (8, 392, 112, 112),
    "bark": (136, 392, 112, 112),
}


def hewn(h: int, w: int, seed: int = 401) -> Painted:
    """Outside of the hull: oak dressed with an adze, rows of shallow facets across the grain, weathered grey-brown."""
    grain = fbm((h, w), beta=1.3, seed=seed, stretch=(1.0, 12.0))
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    facets = (np.sin(xx / w * 2 * math.pi * 9 + fbm((h, w), beta=2.0, seed=seed + 1) * 3) + 1) / 2
    rgb = mix(hex_rgb("#4A3A2A"), hex_rgb("#8C7356"), np.clip(grain * 0.7 + facets * 0.4, 0, 1))
    wet = smoothstep(0.75, 1.0, yy / h)  # the lower part darkened by water (v = 0 at the keel)
    rgb = mix(rgb, hex_rgb("#2E271F"), wet[..., None] * 0.5)
    return Painted(np.clip(rgb, 0, 1), facets * 1.5 + grain * 0.5)


def charred(h: int, w: int, seed: int = 411) -> Painted:
    """Inside: wood charred black by the hollowing fires, scraped back to brown where the adze took the char off."""
    char = fbm((h, w), beta=2.2, seed=seed)
    scrape = smoothstep(0.55, 0.75, fbm((h, w), beta=1.4, seed=seed + 1, stretch=(1.0, 4.0)))
    rgb = mix(hex_rgb("#17130F"), hex_rgb("#3A2C20"), np.clip(char * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#7A5E40"), scrape * 0.7)
    return Painted(np.clip(rgb, 0, 1), char * 0.8 - scrape)


def paint(atlas: Atlas) -> None:
    for name, painted in [
        ("hewn", hewn(*atlas.size_of("hewn"))),
        ("charred", charred(*atlas.size_of("charred"))),
        ("rim", materials.grain_wood(*atlas.size_of("rim"), seed=421, light="#A88B63", dark="#5E4630")),
        ("endgrain", materials.log_ends(*atlas.size_of("endgrain"))),
        ("hide", materials.hide(*atlas.size_of("hide"))),
        ("cord", materials.cord(*atlas.size_of("cord"))),
        ("bark", materials.bark_post(*atlas.size_of("bark"))),
    ]:
        atlas.paint(name, painted, wrap_x=True, wrap_y=True)


def taper(t: float, hull: Hull = LBK) -> float:
    """Radius factor along the trunk (t from 0 at the stern to 1 at the bow): the bow narrows more."""
    k = 1.0 - (1.0 - hull.bow_ratio) * t
    if t < 0.12:
        return k * (0.72 + 0.28 * math.sin(t / 0.12 * math.pi / 2))
    if t > 0.85:
        return k * (0.55 + 0.45 * math.cos((t - 0.85) / 0.15 * math.pi / 2))
    return k


def rise(t: float, hull: Hull = LBK) -> float:
    """The bow sweeps up a little (the trunk's butt end)."""
    return 0.25 * hull.radius / 0.82 * max(0.0, (t - 0.8) / 0.2) ** 2


def section_angle(z_cut: float, r: float) -> float:
    """Half-angle (from the bottom) of a circle of radius r cut at height z_cut above its centre."""
    return math.pi - math.acos(max(-1.0, min(1.0, z_cut / r)))


def build(atlas: Atlas) -> MeshBuilder:
    return build_hull(atlas, LBK)


def build_hull(atlas: Atlas, hull: Hull) -> MeshBuilder:
    b = MeshBuilder()
    nu, nv = 18, 40
    hewn_uv, charred_uv = atlas.uv("hewn"), atlas.uv("charred")
    length, radius, axis_z, rim_z, wall, floor = (
        hull.length,
        hull.radius,
        hull.axis_z,
        hull.rim_z,
        hull.wall,
        hull.floor,
    )

    def outer(s: float, t: float):
        """s: 0 = port rim, 1 = starboard rim, round the bottom; t: stern to bow."""
        k = taper(t, hull)
        r = radius * k
        half = section_angle(rim_z - axis_z, r)
        a = -half + 2 * half * s  # 0 = straight down
        y = (t - 0.5) * length
        return (r * math.sin(a), y, axis_z + rise(t, hull) - r * math.cos(a))

    b.grid(outer, nu, nv, hewn_uv, flip=True, smooth="hull")

    # The hollow: an inner surface from rim to rim, between the solid ends.
    t0, t1 = hull.solid_end / length, 1 - hull.solid_end / length

    def inner(s: float, t: float):
        tt = t0 + (t1 - t0) * t
        k = taper(tt, hull)
        r = radius * k - wall
        bottom = axis_z - radius * k + floor
        half = section_angle(rim_z - axis_z, r)
        a = -half + 2 * half * s
        y = (tt - 0.5) * length
        z = axis_z + rise(tt, hull) - r * math.cos(a)
        return (r * math.sin(a), y, max(z, bottom + rise(tt, hull)))

    b.grid(inner, nu, nv, charred_uv, smooth="hollow")

    # The rim: a flat strip between the outer and inner edges, along both sides.
    rim_uv = atlas.uv("rim")
    for side in (0.0, 1.0):

        def rim(s: float, t: float, side=side):
            o = np.array(outer(side, t))
            inside = t0 <= t <= t1
            i = np.array(inner(side, (t - t0) / (t1 - t0))) if inside else np.array([0.0, o[1], o[2]])
            return o + (i - o) * s

        b.grid(rim, 1, nv, rim_uv, flip=side == 1.0)

    # The flat tops of the solid ends, and the cut end faces of the trunk.
    end_uv = atlas.uv("endgrain")
    for t_end, t_in in ((0.0, t0), (1.0, t1)):
        deck = [
            np.array(outer(0, t_end)),
            np.array(outer(1, t_end)),
            np.array(outer(1, t_in)),
            np.array(outer(0, t_in)),
        ]
        b.polygon(deck, _rect(rim_uv), outward_from=(0, deck[0][1], -5))
        ring = [np.array(outer(s, t_end)) for s in np.linspace(0, 1, nu + 1)]
        centre = np.mean(ring, axis=0)
        u0, v0, u1, v1 = end_uv
        for k in range(nu):
            b.polygon(
                [centre, ring[k], ring[k + 1]],
                [((u0 + u1) / 2, (v0 + v1) / 2), (u0, v0), (u1, v0)],
                outward_from=(0, -length if t_end == 0 else length, axis_z),
            )
        # The inner end wall of the hollow, from the rim down to the floor.
        inner_ring = [np.array(inner(s, 0.0 if t_end == 0 else 1.0)) for s in np.linspace(0, 1, nu + 1)]
        top_mid = (inner_ring[0] + inner_ring[-1]) / 2
        cu0, cv0, cu1, cv1 = charred_uv
        for k in range(nu):
            b.polygon(
                [top_mid, inner_ring[k], inner_ring[k + 1]],
                [((cu0 + cu1) / 2, cv1), (cu0, cv0), (cu1, cv0)],
                outward_from=(0, -length if t_end == 0 else length, top_mid[2]),
            )

    # Transverse reinforcements: bulkheads of the trunk left standing across the hollow, below the rim.
    for at in hull.ribs:
        tt = (at - t0) / (t1 - t0)
        top = axis_z + rise(at, hull) + 0.55 * (rim_z - axis_z)
        for dy, face in ((-0.12, -1), (0.12, 1)):
            section = [np.array(inner(s, tt)) for s in np.linspace(0, 1, nu + 1)]
            low = [p + np.array([0.0, dy, 0.0]) for p in section if p[2] <= top]
            if len(low) < 2:
                continue
            outline = [np.array([low[0][0], low[0][1], top]), *low, np.array([low[-1][0], low[-1][1], top])]
            centre = np.mean(outline, axis=0)
            u0, v0, u1, v1 = hewn_uv
            for i in range(len(outline) - 1):
                b.polygon(
                    [centre, outline[i], outline[i + 1]],
                    [((u0 + u1) / 2, (v0 + v1) / 2), (u0, v0), (u1, v0)],
                    outward_from=(0, centre[1] - face * 5, centre[2]),
                )
        half_w = (radius * taper(at, hull) - wall) * 0.95
        y = (at - 0.5) * length
        b.box((-half_w * 0.8, y - 0.12, top - 0.02), (half_w * 0.8, y + 0.12, top), rim_uv)

    # Rolled hides in the owner's colour, tied with cord, and a short mooring pole.
    hide = atlas.uv("hide")
    width = 0.45 * radius / 0.82
    floor_z = lambda at: axis_z + rise(at, hull) - radius * taper(at, hull) + floor  # noqa: E731
    for k, at in enumerate(hull.bundles):
        y = (at - 0.5) * length
        z = max(0.0, floor_z(at) + 0.25)
        b.tube(
            [(-width, y, z), (0.0, y, z + 0.02), (width, y, z)],
            [0.2, 0.22, 0.2],
            10,
            hide,
            up=(0, 1, 0),
            cap=atlas.uv("hide", 0.3, 0.3, 0.7, 0.7),
            seed=5 + 10 * k,
        )
        for x in (-0.2, 0.2):
            ring = [
                (x, y + 0.235 * math.cos(a), z + 0.01 + 0.235 * math.sin(a))
                for a in np.linspace(0, 2 * math.pi, 10)[:-1]
            ]
            b.tube(ring, [0.02] * 9, 5, atlas.uv("cord"), closed=True, seed=6 + 10 * k)
    if hull.pole:
        y = -2.6 / 11.5 * length
        b.tube(
            [(0.25, y, -0.1), (0.3, y + 0.3, 0.9), (0.33, y + 0.5, 1.6)],
            [0.05, 0.045, 0.04],
            6,
            atlas.uv("bark"),
            up=(0, 1, 0),
            cap=atlas.uv("bark", 0.3, 0.3, 0.7, 0.7),
            seed=7,
        )
    # The crew kneels on the floor of the hollow (vanilla's kneeling fisher pose has its root 0.19 below it).
    names = (
        ["paddler_front", "paddler_back"]
        if len(hull.crew) == 2
        else [f"paddler_{k + 1}" for k in range(len(hull.crew))]
    )
    for name, at in zip(names, hull.crew, strict=True):
        b.prop_point(name, (0.0, (at - 0.5) * length, floor_z(at) - 0.19))
    b.prop_point("catch", (0.0, (hull.catch - 0.5) * length, 0.0))
    return b


def _rect(uv):
    u0, v0, u1, v1 = uv
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


MODEL = Model(
    name="dugout",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    build=build,
)

if __name__ == "__main__":
    main(MODEL)
