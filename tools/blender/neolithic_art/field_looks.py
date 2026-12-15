"""Random looks of a field (one variant drawn per field, `structures.Alternative`), for the civilisations
whose field scripts are not Linear Pottery's own (`lbk_field_landing.LOOKS`, where the pattern comes from).

A look is its crops (`lbk_crop.Plot`), the soil they stand on, its paths, an optional burnt stretch, and
what lies about (`dress`, called with the MeshBuilder and the atlas). `ground_of` paints its decal on the
civilisation's own ground canvas; `crop_actor` writes its crop mesh and actor beside the field's own.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np

from . import lbk_ground as ground
from .texture import hex_rgb, mix


PATH = "#5A4632"
UNDER = {  # the soil under each crop
    "emmer": "#6E5E3A",
    "einkorn": "#7A6A42",
    "stubble": "#8C7A52",
    "pulses": "#4C5A2C",
    "flax": "#4E5A3E",
    "weeds": "#55602E",
}


@dataclass
class Look:
    name: str
    plots: list
    soil: str
    paths: list[tuple[float, float, float, float]]
    dress: Callable
    comment: str
    seed: int
    # Rectangles of stubble burnt after the harvest: black ash with grey streaks.
    burnt: list[tuple[float, float, float, float]] = field(default_factory=list)


def painter(look: Look, canvas: Callable, size: float, half: float, tint=(1.0, 1.0, 1.0)):
    """The decal painter of a look: `canvas` is the civilisation's ground canvas (h, w, width, depth, seed, **kw);
    `tint` turns the crops' soils (Linear Pottery's loess) toward the civilisation's own earth."""

    def paint(h, w):
        c = canvas(h, w, size, size, seed=look.seed, half_x=half + 0.6, half_y=half + 0.6, sharp=6.0, opacity=0.95)
        worked = ((np.abs(c.x) < half) & (np.abs(c.y) < half)).astype(float)
        c.rgb = mix(c.rgb, hex_rgb(look.soil), (worked * 0.45)[..., None])
        rows = c.noise(1.2, 11)
        for plot in look.plots:
            x0, y0, x1, y1 = plot.rect
            if plot.kind == "stooks":
                continue
            if plot.kind != "weeds":
                ground.furrows(c, plot.rect, spacing=plot.spacing, colour=look.soil, along=plot.along or "y")
            inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
            share = 0.75 if plot.kind == "weeds" else 0.5
            c.rgb = mix(c.rgb, hex_rgb(UNDER[plot.kind]), (inside * (share + 0.3 * rows))[..., None])
        c.rgb = mix(c.rgb, c.rgb * np.array(tint), worked[..., None])
        for x0, y0, x1, y1 in look.burnt:
            inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
            streaks = c.noise(0.6, 23)
            c.rgb = mix(c.rgb, hex_rgb("#1E1A16"), (inside * (0.55 + 0.35 * streaks))[..., None])
            c.rgb = mix(c.rgb, hex_rgb("#8A8478"), (inside * (streaks > 0.72) * 0.5)[..., None])
        for x0, y0, x1, y1 in look.paths:
            path = (c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)
            c.rgb = mix(c.rgb, hex_rgb(PATH), path[..., None] * 0.8)
        return c.done()

    return paint


def builder(look: Look):
    """The mesh builder of a look: the crop's prop point and what lies about."""
    from .geometry import MeshBuilder

    def build(atlas):
        b = MeshBuilder()
        b.prop_point("crop", (0.0, 0.0, 0.0))
        look.dress(b, atlas)
        return b

    return build


def crop_actors(out, folder: str, stem: str, looks: list[Look], what: str) -> None:
    """Write `<stem>_<look>` crop meshes and their actors `<folder>/field_crop_<look>.xml`."""
    from . import lbk_crop
    from .collada import write_dae
    from .structures import ACTOR_DIR, MESH_DIR

    for look in looks:
        name = f"{stem}_{look.name}"
        b = lbk_crop.crop(look.plots, seed=look.seed + 60)
        b.rotate_z(math.pi)  # like every mesh (structures.main): the prop point is in the field's turned frame
        stats = write_dae(b.to_blender(name), out / MESH_DIR / f"{name}.dae")
        print(f"[art] {name}: {stats['vertices']} vertices, {stats['triangles']} triangles")
        (out / ACTOR_DIR / folder / f"field_crop_{look.name}.xml").write_text(
            lbk_crop.actor_xml(name, f"{what} ({look.comment})")
        )
