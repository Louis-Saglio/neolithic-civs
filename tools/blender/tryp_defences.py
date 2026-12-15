"""The Enclosure Ditch of Cucuteni-Trypillia: its long, medium and short pieces, the ditch end and the
Causeway, with foundations, ruins and ground decals.

    blender -b --factory-startup --python tools/blender/tryp_defences.py -- --out mod/art

Archaeology (docs/research/cucuteni-trypillia.md, section 3.4; docs/civs/cucuteni-trypillia.md, sections 4
and 14): a perimeter ditch at Nebelivka, about 4 m wide and 2.5 m deep, and at Maidanetske a causewayed
enclosure of segmented elongated pits; no bastion, gate or tower is known. The ditch here is 4 m wide on
the outer side (+Y, the piece's front), its spoil thrown up into a bank of black earth on the inner side
(-Y), 2.4 m high (about twice the real), turfed over; the ditch stops short of each piece's end, so that the
joints are causeways. The Causeway is an undug strip 8 m wide between two lines of segmented pits, the
bank cut through and its ends rounded. *Palisaded Bank* (palisades per Videiko, contested) doubles the
health only: no fence is drawn.

Sizes: pieces of 36, 24 and 12 m (the template's), the ditch end 6 m, the Causeway 24 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from lbk_defences import bank as lbk_bank
from neolithic_art import lbk_ground as ground
from neolithic_art import tryp_atlas
from neolithic_art import tryp_parts as tp
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import stake, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main


BANK = (-0.6, -1.4, -2.9, -4.6)  # its foot towards the ditch, the edges of its top, its inner foot (Y)
BANK_TOP = 2.4
DITCH_Y, DITCH_HALF = 2.4, 2.0  # centre line and half width of the ditch
DEPTH = 10.0  # decal depth (the footprint's)
PIECES = {"ditch_long": 36.0, "ditch_medium": 24.0, "ditch_short": 12.0}
GAP = 4.0  # half width of the Causeway's strip
CAUSEWAY = 24.0
END = 6.0


def bank(b: MeshBuilder, atlas, x0: float, x1: float, profile, height: float, seed: int = 0, ends=(True, True)) -> None:
    """Linear Pottery's bank (`lbk_defences.bank`) with its profile given from the inner foot outwards, so that
    its faces turn up and out (given the other way, they face into the ground)."""
    lbk_bank(b, atlas, x0, x1, tuple(reversed(profile)), height, seed=seed, ends=ends)


def build_piece(length: float, ends: tuple[bool, bool] = (False, False)):
    def build(atlas):
        b = MeshBuilder()
        bank(b, atlas, -length / 2, length / 2, BANK, BANK_TOP, seed=int(length) * 3, ends=ends)
        return b

    return build


def build_causeway(atlas):
    b = MeshBuilder()
    for sx in (-1, 1):
        x0, x1 = sorted((sx * GAP, sx * CAUSEWAY / 2))
        bank(b, atlas, x0, x1, BANK, BANK_TOP, seed=2000 + sx, ends=(sx > 0, sx < 0))
        # A post at each side of the way in, a pair of cattle horns on it (a hypothesis, from the horned façades).
        b.post(
            (sx * (GAP + 0.6), 0.2, 0.0),
            5.4,
            0.3,
            8,
            atlas.uv("post"),
            top_radius=0.24,
            cap=atlas.uv("log_ends"),
            wobble=0.08,
            seed=2010 + sx,
        )
        tp.horn_finial(b, atlas, sx * (GAP + 0.6), 0.2, 5.0, 1.6, 1, seed=2012 + sx)
    return b


def build_end(atlas):
    b = MeshBuilder()
    bank(b, atlas, -END / 2, END / 2, BANK, BANK_TOP, seed=2020, ends=(True, True))
    return b


def paint_ditch(length: float, gap: float = 0.0, segments: bool = False, scorch: bool = False, stop: float = 1.4):
    """The trodden strip by the bank and the ditch on the outer side, its ends rounded `stop` short of the
    piece's ends (and of the Causeway's strip); `segments` breaks it into elongated pits (Maidanetske)."""

    def paint(h, w):
        c = tp.canvas(
            h,
            w,
            length + 2.0,
            DEPTH,
            seed=int(length * 7 + gap),
            half_x=length / 2 + 0.6,
            half_y=4.7,
            sharp=6.0,
            opacity=0.75,
        )
        ends = length / 2 - stop - np.abs(c.x)
        if gap:
            ends = np.minimum(ends, np.abs(c.x) - gap - 0.6)
        if segments:
            cell = 4.2
            local = np.abs(((c.x + cell / 2) % cell) - cell / 2)
            ends = np.minimum(ends, cell / 2 - 0.6 - local)
        past = np.clip((DITCH_HALF - ends) / DITCH_HALF, 0, None) * (ends < DITCH_HALF)
        d = np.sqrt(((c.y - DITCH_Y) / DITCH_HALF) ** 2 + past**2)
        ditch = ground.smoothstep(1.0, 0.85, d + (c.noise(2.0, 1) - 0.5) * 0.15)
        v = np.clip(1 - d, 0, 1)
        colour = ground.mix(ground.hex_rgb("#3E3226"), ground.hex_rgb("#15110D"), (v**1.2)[..., None])
        c.rgb = ground.mix(c.rgb, colour, ditch[..., None])
        wet = ditch * ground.smoothstep(0.75, 0.9, v) * ground.smoothstep(0.55, 0.7, c.noise(2.5, 3))
        c.rgb = ground.mix(c.rgb, ground.hex_rgb("#2C3030"), wet[..., None] * 0.6)
        c.height = c.height - ditch * v * 14.0
        c.alpha = np.maximum(c.alpha, ditch)
        if scorch:
            burn = ground.smoothstep(2.6, 0.6, np.abs(c.y + 2.0) + (c.noise(2.2, 21) - 0.5) * 2.0)
            c.rgb = ground.mix(c.rgb, ground.hex_rgb("#231D17"), burn[..., None] * 0.6)
            c.alpha = np.maximum(c.alpha, burn * 0.8)
        return c.done()

    return paint


def build_piece_foundation(length: float):
    def build(atlas):
        b = MeshBuilder()
        n = max(2, round(length / 4.0))
        for k in range(n + 1):
            stake(b, atlas, -length / 2 + length * k / n, DITCH_Y - DITCH_HALF, 2.2, 0.12, seed=int(length) + k)
        b.tube(
            [(-length / 2, DITCH_Y - DITCH_HALF, 1.8), (length / 2, DITCH_Y - DITCH_HALF, 1.8)],
            [0.035, 0.035],
            4,
            atlas.uv("cord"),
        )
        bank(b, atlas, -length / 2 + 1.0, length / 2 - 1.0, BANK, 0.9, seed=int(length) + 40)
        if length > 10:
            woodstack(
                b,
                atlas,
                Place(0.0, -4.0, math.pi / 2),
                length=min(4.0, length / 3),
                rows=2,
                radius=0.24,
                seed=int(length) + 50,
            )
        return b

    return build


def build_piece_ruin(length: float, seed: int):
    """Earth does not burn: the bank slumped, trampled lower; a streak of soot where a fight left fires."""

    def build(atlas):
        b = MeshBuilder()
        bank(b, atlas, -length / 2, length / 2, (0.4, -1.6, -2.6, -4.8), 1.2, seed=seed, ends=(False, False))
        b.prop_point("smoke", (0.0, -2.0, 1.0))
        b.prop_point("embers", (length * 0.15, -2.0, 0.6))
        return b

    return build


GROUNDS = {}
ACTORS = []
MESHES = {}
for name, length in PIECES.items():
    GROUNDS[f"tryp_{name}_ground"] = Ground(
        f"tryp_{name}_ground", length + 2.0, DEPTH, paint_ditch(length), pixels_per_metre=14.0
    )
    GROUNDS[f"tryp_{name}_rubble_ground"] = Ground(
        f"tryp_{name}_rubble_ground", length + 2.0, DEPTH, paint_ditch(length, scorch=True), pixels_per_metre=12.0
    )
    MESHES[f"tryp_{name}"] = build_piece(length)
    MESHES[f"fndn_tryp_{name}"] = build_piece_foundation(length)
    MESHES[f"tryp_{name}_rubble"] = build_piece_ruin(length, int(length) + 70)
    ACTORS += [
        Actor(
            f"tryp/{name}",
            f"tryp_{name}",
            ground=GROUNDS[f"tryp_{name}_ground"],
            garrison=False,
            destruction="medium",
            comment=f"Enclosure Ditch, {length:.0f} m: a ditch 4 m wide and its bank of black earth.",
        ),
        Actor(
            f"tryp/fndn_{name}",
            f"fndn_tryp_{name}",
            kind="foundation",
            ground=GROUNDS[f"tryp_{name}_ground"],
            comment="Foundation of the Enclosure Ditch: the line staked out, the bank begun.",
        ),
        Actor(
            f"tryp/{name}_rubble",
            f"tryp_{name}_rubble",
            kind="rubble",
            ground=GROUNDS[f"tryp_{name}_rubble_ground"],
            comment="Ruin of the Enclosure Ditch: the bank slumped.",
        ),
    ]


def build_causeway_ruin(atlas):
    """The Causeway's banks slumped either side of the way in, one horned post fallen, the other a stump."""
    b = MeshBuilder()
    for sx in (-1, 1):
        x0, x1 = sorted((sx * GAP, sx * CAUSEWAY / 2))
        bank(b, atlas, x0, x1, (0.4, -1.6, -2.6, -4.8), 1.2, seed=2040 + sx, ends=(sx > 0, sx < 0))
    b.post((GAP + 0.6, 0.2, 0.0), 1.6, 0.3, 8, atlas.uv("charred"), top_radius=0.26, seed=2043)
    b.beam((-GAP - 0.6, 0.6, 0.3), (-GAP - 0.4, 5.6, 0.25), 0.26, 7, atlas.uv("charred"))
    b.prop_point("smoke", (0.0, -2.0, 1.0))
    b.prop_point("embers", (-GAP - 0.5, 3.0, 0.4))
    return b


GROUNDS["tryp_causeway_ground"] = Ground(
    "tryp_causeway_ground", CAUSEWAY + 2.0, DEPTH, paint_ditch(CAUSEWAY, gap=GAP, segments=True), pixels_per_metre=14.0
)
GROUNDS["tryp_ditch_end_ground"] = Ground(
    "tryp_ditch_end_ground", END + 2.0, DEPTH, paint_ditch(END, stop=0.4), pixels_per_metre=16.0
)
GROUNDS["tryp_causeway_rubble_ground"] = Ground(
    "tryp_causeway_rubble_ground",
    CAUSEWAY + 2.0,
    DEPTH,
    paint_ditch(CAUSEWAY, gap=GAP, segments=True, scorch=True),
    pixels_per_metre=12.0,
)
GROUNDS["tryp_ditch_end_rubble_ground"] = Ground(
    "tryp_ditch_end_rubble_ground", END + 2.0, DEPTH, paint_ditch(END, stop=0.4, scorch=True), pixels_per_metre=14.0
)
MESHES["tryp_causeway_rubble"] = build_causeway_ruin
MESHES["tryp_ditch_end_rubble"] = build_piece_ruin(END, 2030)
MESHES["tryp_causeway"] = build_causeway
MESHES["fndn_tryp_causeway"] = build_piece_foundation(CAUSEWAY)
MESHES["tryp_ditch_end"] = build_end
MESHES["fndn_tryp_ditch_end"] = build_piece_foundation(END)
ACTORS += [
    Actor(
        "tryp/causeway",
        "tryp_causeway",
        ground=GROUNDS["tryp_causeway_ground"],
        garrison=False,
        destruction="medium",
        comment="Causeway of the Enclosure Ditch: an undug strip between segmented pits, two horned posts.",
    ),
    Actor(
        "tryp/fndn_causeway",
        "fndn_tryp_causeway",
        kind="foundation",
        ground=GROUNDS["tryp_causeway_ground"],
        comment="Foundation of the Causeway.",
    ),
    Actor(
        "tryp/ditch_end",
        "tryp_ditch_end",
        ground=GROUNDS["tryp_ditch_end_ground"],
        garrison=False,
        destruction="medium",
        comment="End of the Enclosure Ditch: the bank's rounded end.",
    ),
    Actor(
        "tryp/fndn_ditch_end",
        "fndn_tryp_ditch_end",
        kind="foundation",
        ground=GROUNDS["tryp_ditch_end_ground"],
        comment="Foundation of a ditch end.",
    ),
    Actor(
        "tryp/causeway_rubble",
        "tryp_causeway_rubble",
        kind="rubble",
        ground=GROUNDS["tryp_causeway_rubble_ground"],
        comment="Ruin of the Causeway: the banks slumped, a horned post fallen.",
    ),
    Actor(
        "tryp/ditch_end_rubble",
        "tryp_ditch_end_rubble",
        kind="rubble",
        ground=GROUNDS["tryp_ditch_end_rubble_ground"],
        comment="Ruin of a ditch end: the bank slumped.",
    ),
]

STRUCTURE = Structure("tryp_defences", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=tryp_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
