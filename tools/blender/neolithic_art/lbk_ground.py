"""Ground decals of the Linear Pottery buildings: trampled loess, clay pits, post holes, ash, knapping debris.

A decal is painted on a canvas in the model frame of the building scripts
(metres, x to the right, y towards the front), which `canvas` maps to the
image turned by half a turn, as the meshes are on export. Every function adds one kind of mark to
a `Canvas` and keeps colour, relief and opacity together.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from . import materials
from .texture import Painted, fbm, hex_rgb, mix, smoothstep


@dataclass
class Canvas:
    x: np.ndarray  # (h, w) metres
    y: np.ndarray
    rgb: np.ndarray
    height: np.ndarray
    alpha: np.ndarray
    seed: int

    def noise(self, beta: float = 2.5, k: int = 0) -> np.ndarray:
        return fbm(self.x.shape, beta=beta, seed=self.seed + 17 * k + 5)

    def done(self) -> tuple[Painted, np.ndarray]:
        return Painted(np.clip(self.rgb, 0, 1), self.height), np.clip(self.alpha, 0, 1)


def canvas(
    h: int,
    w: int,
    width: float,
    depth: float,
    seed: int,
    half_x: float | None = None,
    half_y: float | None = None,
    opacity: float = 0.92,
    sharp: float = 2.4,
) -> Canvas:
    """Trampled loess over a rounded rectangle of half-sizes (half_x, half_y) (default: 0.45 of the decal)
    with a ragged border fading into the terrain."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    # The decal is drawn in the entity's frame while meshes are turned by half a turn on export
    # (structures.main): the canvas is turned the same way, so that its marks fall under the mesh.
    x = (0.5 - xx / w) * width
    y = (yy / h - 0.5) * depth
    half_x = half_x or width * 0.43
    half_y = half_y or depth * 0.43
    wobble = fbm((h, w), beta=3.0, seed=seed)
    ragged = fbm((h, w), beta=1.8, seed=seed + 7)
    d = (np.abs(x) / half_x) ** sharp + (np.abs(y) / half_y) ** sharp + (wobble - 0.5) * 0.55 + (ragged - 0.5) * 0.35
    alpha = smoothstep(1.0, 0.5, d) * opacity
    earth = materials.packed_earth(h, w, seed=seed + 1)
    # Trodden, damp loam: darker and cooler than the daub of the walls, so that buildings stand out from their
    # own ground and from sand.
    grey = earth.rgb.mean(axis=2, keepdims=True)
    rgb = (earth.rgb * 0.7 + grey * 0.3) * np.array([0.7, 0.66, 0.6])
    rgb = rgb * (0.8 + 0.25 * fbm((h, w), beta=2.0, seed=seed + 2))[..., None]
    # Paths worn darker towards the middle, grass creeping in at the edge.
    rgb = mix(
        rgb,
        hex_rgb("#45392A"),
        smoothstep(0.9, 0.2, d)[..., None] * 0.3 * fbm((h, w), beta=2.5, seed=seed + 3)[..., None],
    )
    rgb = mix(
        rgb,
        hex_rgb("#5E6B36"),
        (smoothstep(0.5, 1.0, d) * smoothstep(0.55, 0.75, fbm((h, w), beta=1.5, seed=seed + 4)))[..., None] * 0.5,
    )
    return Canvas(x, y, rgb, earth.height * 0.4, alpha, seed)


def pits(c: Canvas, ellipses: Sequence[tuple[float, float, float, float]], depth: float = 9.0) -> None:
    """Clay or rubbish pits: lumpy chains of dark, damp hollows with a lighter rim of spoil.
    Each ellipse is (cx, cy, rx, ry).

    The depth is painted, as a hollow reads from above only by its light: the floor darkest in the
    middle, a shadowed crescent under one lip, the far wall lit, and the spoil thrown out on the lit
    side as a pale, low heap. The outline is ragged (two scales of noise)."""
    pit = np.zeros_like(c.x)
    shade = np.ones_like(c.x)
    spoil = np.zeros_like(c.x)
    wob = c.noise(2.2, 1) - 0.5 + 1.0 * (c.noise(1.3, 4) - 0.5)
    for cx, cy, rx, ry in ellipses:
        u, v = (c.x - cx) / rx, (c.y - cy) / ry
        dd = u**2 + v**2 + wob * 0.6
        w = smoothstep(1.0, 0.55, dd)
        r = np.sqrt(np.clip(dd, 0, None))
        side = np.clip(v / np.maximum(np.hypot(u, v), 1e-3), -1, 1)  # +1: the shadowed lip, -1: the lit wall
        floor = 0.62 + 0.38 * smoothstep(0.0, 0.9, r)
        lip = 1 - 0.6 * smoothstep(0.45, 0.95, r) * np.clip(side, 0, 1)
        lit = 1 + 0.45 * smoothstep(0.4, 0.95, r) * np.clip(-side, 0, 1)
        shade = shade * (1 + (floor * lip * lit - 1) * w)
        out = smoothstep(1.0, 1.15, r) * smoothstep(1.9, 1.25, r) * np.clip(-side, 0, 1) ** 1.5
        spoil = np.maximum(spoil, out)
        pit = np.maximum(pit, w)
    spoil *= 1 - pit
    mud = mix(hex_rgb("#4A3826"), hex_rgb("#7A6347"), c.noise(2.5, 2))
    water = smoothstep(0.85, 1.0, pit) * smoothstep(0.6, 0.75, c.noise(3.0, 3)) * 0.5
    rim = smoothstep(0.0, 0.5, pit) * smoothstep(1.0, 0.5, pit)
    c.rgb = mix(c.rgb, mud, pit[..., None])
    c.rgb = mix(c.rgb, hex_rgb("#3B3A33"), water[..., None])
    c.rgb = c.rgb * (1 + 0.2 * rim)[..., None] * shade[..., None]
    c.rgb = mix(c.rgb, hex_rgb("#9C8462") * (0.85 + 0.3 * c.noise(2.0, 5))[..., None], (spoil * 0.7)[..., None])
    c.height = c.height - pit * depth + rim * 3.0 + spoil * 2.5
    c.alpha = np.maximum(c.alpha, np.maximum(pit, spoil * 0.8))


def lateral_pits(
    c: Canvas, wall_x: float, spans: Sequence[tuple[float, float]], gap: float = 1.2, width: float = 1.5
) -> None:
    """The long clay pits dug beside both long walls, one chain per section of the house."""
    rng = np.random.RandomState(c.seed + 9)
    ellipses = []
    for y0, y1 in spans:
        for side in (-1, 1):
            n = max(1, round((y1 - y0) / 5))
            for k in range(n):
                cy = y0 + (y1 - y0) * (k + 0.5) / n + rng.uniform(-1.2, 1.2)
                ry = (y1 - y0) / n * rng.uniform(0.25, 0.6)
                cx = side * (wall_x + gap + width * rng.uniform(0.5, 1.3))
                ellipses.append((cx, cy, width * rng.uniform(0.55, 1.3), ry))
                if rng.uniform() < 0.4:  # a smaller pit cut beside it: pits were dug and redug
                    ellipses.append(
                        (
                            cx + side * width * rng.uniform(0.3, 0.9),
                            cy + ry * rng.uniform(-1.0, 1.0),
                            width * 0.5,
                            ry * 0.45,
                        )
                    )
    pits(c, ellipses)


def postholes(c: Canvas, points: Sequence[tuple[float, float]], radius: float = 0.38) -> None:
    """Dark round post pits (the plan of a house to come)."""
    hole = np.zeros_like(c.x)
    for px, py in points:
        hole = np.maximum(hole, smoothstep(radius, radius * 0.6, np.hypot(c.x - px, c.y - py)))
    c.rgb = mix(c.rgb, hex_rgb("#3A2C1F"), hole[..., None] * 0.9)
    c.height -= hole * 4
    c.alpha = np.maximum(c.alpha, hole)


def ash(c: Canvas, spots: Sequence[tuple[float, float, float]]) -> None:
    """Grey-black ash and charcoal round fire-places: (x, y, radius)."""
    a = np.zeros_like(c.x)
    wob = c.noise(2.0, 4)
    for hx, hy, hr in spots:
        d = np.hypot(c.x - hx, c.y - hy) + (wob - 0.5) * hr * 0.6
        a = np.maximum(a, smoothstep(hr * 1.6, hr * 0.4, d))
    c.rgb = mix(c.rgb, hex_rgb("#35302A"), a[..., None] * 0.85)
    c.alpha = np.maximum(c.alpha, a * 0.95)


def debris(
    c: Canvas, spots: Sequence[tuple[float, float, float]], colour: str = "#D9D2C2", density: float = 0.9
) -> None:
    """A scatter of small pale chips (knapping debris, wood chips, shell) round (x, y, radius)."""
    chips = smoothstep(density, density + 0.04, fbm(c.x.shape, beta=0.4, seed=c.seed + 31))
    zone = np.zeros_like(c.x)
    for sx, sy, sr in spots:
        zone = np.maximum(zone, smoothstep(sr, sr * 0.3, np.hypot(c.x - sx, c.y - sy)))
    m = chips * zone
    c.rgb = mix(c.rgb, hex_rgb(colour), m[..., None] * 0.85)
    c.height += m * 1.5


def scorched(width: float, depth: float, seed: int):
    """The painter of a ruin's decal: earth blackened by the fire under the burnt heap, grey ash,
    the scorch fading out irregularly into the terrain."""

    def paint(h: int, w: int) -> tuple[Painted, np.ndarray]:
        c = canvas(h, w, width, depth, seed=seed, half_x=width * 0.4, half_y=depth * 0.4, sharp=2.2, opacity=0.95)
        # A ragged outline: tongues of scorch and unburnt bays, not a rounded rectangle.
        d = (np.abs(c.x) / (width * 0.42)) ** 2 + (np.abs(c.y) / (depth * 0.42)) ** 2
        ragged = d + (c.noise(1.6, 23) - 0.5) * 1.3 + (c.noise(2.6, 24) - 0.5) * 0.5
        c.alpha = smoothstep(1.0, 0.6, ragged) * 0.95
        burn = c.noise(2.2, 21)
        c.rgb = mix(c.rgb, hex_rgb("#2A231C"), (0.45 + 0.45 * burn)[..., None] * (c.alpha[..., None] > 0.05))
        ashy = smoothstep(0.55, 0.8, c.noise(1.4, 22))
        c.rgb = mix(c.rgb, hex_rgb("#8A847A"), ashy[..., None] * 0.55)
        c.height += ashy * 2.0
        return c.done()

    return paint


def stain(c: Canvas, spots: Sequence[tuple[float, float, float]], colour: str, strength: float = 0.6) -> None:
    """A soft coloured stain (dung in a pen, red ochre, wet clay) round (x, y, radius)."""
    zone = np.zeros_like(c.x)
    wob = c.noise(2.4, 6)
    for sx, sy, sr in spots:
        zone = np.maximum(zone, smoothstep(sr, sr * 0.2, np.hypot(c.x - sx, c.y - sy) + (wob - 0.5) * sr * 0.5))
    c.rgb = mix(c.rgb, hex_rgb(colour), zone[..., None] * strength)
    c.alpha = np.maximum(c.alpha, zone * 0.9)


def furrows(
    c: Canvas, rect: tuple[float, float, float, float], spacing: float, colour: str = "#5C4630", along: str = "y"
) -> None:
    """Parallel ridges along Y (or X) inside rect (x0, y0, x1, y1): worked soil."""
    x0, y0, x1, y1 = rect
    inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
    across = (c.x - x0) if along == "y" else (c.y - y0)
    wave = 0.5 + 0.5 * np.sin(across / spacing * 2 * math.pi + c.noise(3.0, 7) * 1.5)
    c.rgb = mix(c.rgb, hex_rgb(colour), (inside * (0.5 + 0.4 * wave))[..., None])
    c.height += inside * wave * 4
    c.alpha = np.maximum(c.alpha, inside * 0.97)
