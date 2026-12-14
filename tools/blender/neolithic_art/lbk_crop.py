"""The standing crops of the Linear Pottery Emmer field: alpha-tested cards, as 0 A.D.'s own fields have.

A solid mesh of folded ridges reads as corrugated cardboard; crops read when they are
cards of thin stalks and ears with the light passing between them. They have their own
small texture (`lbk_crop.png`, alpha = transparency: the shared atlas has no room and
its alpha is the player-colour mask), their own mesh and actor (`field_crop.xml`,
material `basic_trans_wind_norm_spec.xml`: the cards sway in the wind), attached to the
field at its `crop` prop point.

Texture regions (u, v in [0, 1] of the texture, v = 0 at the bottom):
- emmer: a solid stand of straw on the lower half, free stalks of straw gold with bearded ears above
  (u 0-1, v 0.5-1);
- pulses: low leafy tufts of peas and lentils (u 0-0.5, v 0-0.5);
- flax: thin blue-green stems with sparse blue flowers (u 0.5-1, v 0-0.5).
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from .geometry import MeshBuilder
from .texture import fbm, hex_rgb, mix, smoothstep


SIZE = 512
NAME = "lbk_crop"
EMMER_UV = (0.0, 0.5, 1.0, 1.0)
PULSE_UV = (0.0, 0.0, 0.5, 0.5)
FLAX_UV = (0.5, 0.0, 1.0, 0.5)


def _stalks(
    h: int, w: int, seed: int, count: int, colour, tip, ear: float, ear_colour, flowers: float = 0.0
) -> tuple[np.ndarray, np.ndarray]:
    """Thin stalks rising from the bottom row with a slight sway, `ear` the share of their top that carries an
    ear (a thicker, bearded spike); returns (rgb, alpha) of shape (h, w)."""
    rng = np.random.RandomState(seed)
    rgb = np.zeros((h, w, 3))
    alpha = np.zeros((h, w))
    yy = np.arange(h)[:, None] * np.ones((1, w))
    xx = np.ones((h, 1)) * np.arange(w)[None, :]
    up = 1.0 - yy / h  # 0 at the bottom row, 1 at the top
    for _ in range(count):
        x0 = rng.uniform(0, w)
        top = rng.uniform(0.62, 0.97)
        sway = rng.uniform(-0.12, 0.12) * w * 0.1
        bend = x0 + sway * (up / top) ** 2
        width = rng.uniform(0.6, 1.1)
        d = np.abs(((xx - bend + w / 2) % w) - w / 2)
        on = (up <= top) * smoothstep(width + 0.8, width, d)
        shade = 0.75 + 0.35 * up
        c = mix(np.asarray(colour), np.asarray(tip), np.clip(up / top, 0, 1)[..., None]) * shade[..., None]
        if ear > 0:
            spike = (up > top * (1 - ear)) * (up <= top)
            fat = smoothstep(width * 3.2 + 0.8, width * 2.2, d) * spike
            awns = (up > top * (1 - ear * 0.6)) * (up <= top + 0.06) * smoothstep(0.9, 0.3, d) * (rng.uniform() < 0.7)
            on = np.maximum(on, np.maximum(fat, awns))
            c = np.where((fat + awns)[..., None] > 0, np.asarray(ear_colour) * (0.85 + 0.3 * up)[..., None], c)
        if flowers > 0 and rng.uniform() < flowers:
            fy = (1 - top) * h
            fd = np.hypot(xx - x0 - sway, yy - fy)
            bloom = smoothstep(4.0, 2.5, fd)
            on = np.maximum(on, bloom)
            c = np.where(bloom[..., None] > 0, hex_rgb("#5B78D2"), c)
        rgb = np.where(on[..., None] > alpha[..., None], c, rgb)
        alpha = np.maximum(alpha, on)
    return rgb, alpha


def _tufts(h: int, w: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Low leafy tufts (peas, lentils): rounded clumps of small leaves."""
    rng = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    alpha = np.zeros((h, w))
    rgb = np.zeros((h, w, 3))
    leaf_noise = fbm((h, w), beta=0.9, seed=seed + 1)
    for _ in range(90):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.35, h)
        r = rng.uniform(6, 14)
        d = np.hypot(xx - cx, (yy - cy) * 1.3)
        on = smoothstep(r, r * 0.7, d + (leaf_noise - 0.5) * 10)
        c = mix(hex_rgb("#3F5A24"), hex_rgb("#7E9C48"), np.clip(1 - (yy - cy + r) / (2 * r), 0, 1)[..., None])
        rgb = np.where(on[..., None] > alpha[..., None], c, rgb)
        alpha = np.maximum(alpha, on)
    return rgb, alpha * smoothstep(0.0, 0.05, yy / h)


def paint() -> tuple[np.ndarray, np.ndarray]:
    """The crop texture: (rgb, alpha) of SIZE x SIZE, rows from the top."""
    half = SIZE // 2
    rgb = np.zeros((SIZE, SIZE, 3))
    alpha = np.zeros((SIZE, SIZE))
    straw, straw_tip, ear = hex_rgb("#7E602B"), hex_rgb("#A8833E"), hex_rgb("#B28D47")
    e_rgb, e_a = _stalks(half, SIZE, 1, 260, straw, straw_tip, 0.3, ear)
    # The lower part of the emmer strip is solid (a dense stand of straw): with holes all the way down the
    # mipmaps average the alpha to 0.3-0.9 and the cards go see-through with distance, showing the soil.
    # Only the ears stand free against the sky, above a ragged top edge.
    yy = np.arange(half)[:, None] * np.ones((1, SIZE))
    up = 1.0 - yy / half
    rng = np.random.RandomState(4)
    edge = 0.5 + 0.08 * np.interp(np.arange(SIZE), np.linspace(0, SIZE, 33), rng.uniform(-1, 1, 33))[None, :]
    solid = smoothstep(edge + 0.03, edge - 0.03, up)
    streaks = np.interp(np.arange(SIZE), np.linspace(0, SIZE, 129), rng.uniform(0.0, 1.0, 129))[None, :]
    # Cards lit from straight above take the full sun: the straw is painted darker than it looks.
    base = mix(hex_rgb("#4E391B"), hex_rgb("#86672F"), (0.3 + 0.5 * streaks + 0.2 * up)[..., None])
    e_rgb = np.where(e_a[..., None] > 0.5, e_rgb, base)
    rgb[:half], alpha[:half] = e_rgb, np.maximum(e_a, solid)
    p_rgb, p_a = _tufts(half, half, 2)
    rgb[half:, :half], alpha[half:, :half] = p_rgb, p_a
    f_rgb, f_a = _stalks(half, half, 3, 120, hex_rgb("#506B3E"), hex_rgb("#7C9563"), 0.0, ear, flowers=0.35)
    rgb[half:, half:], alpha[half:, half:] = f_rgb, f_a
    return rgb, alpha


def save(directory: Path) -> None:
    from PIL import Image

    rgb, alpha = paint()
    # Fill transparent texels with the colour of their neighbours, so that mipmaps do not turn the stalks dark.
    from PIL import ImageFilter

    base = Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    blurred = np.asarray(base.filter(ImageFilter.GaussianBlur(6))).astype(float) / 255
    weight = (
        np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(float)[
            ..., None
        ]
        / 255
    )
    fill = np.where(weight > 0.01, blurred / np.maximum(weight, 0.01), hex_rgb("#7E602B"))
    out = np.where(alpha[..., None] > 0.02, rgb, np.clip(fill, 0, 1))
    rgba = np.concatenate([out, alpha[..., None]], axis=-1)
    directory.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(
        directory / f"{NAME}.png", optimize=True
    )


def _uv(rect: tuple[float, float, float, float], u0: float, v0: float, u1: float, v1: float):
    a, b, c, d = rect
    return a + (c - a) * u0, b + (d - b) * v0, a + (c - a) * u1, b + (d - b) * v1


def card(b: MeshBuilder, p0, p1, height: float, uv, lean: float = 0.0) -> None:
    """A vertical card from p0 to p1 on the ground, `height` high, seen from both sides."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / n * lean, dx / n * lean
    quad = [(x0, y0, 0.0), (x1, y1, 0.0), (x1 + nx, y1 + ny, height), (x0 + nx, y0 + ny, height)]
    u0, v0, u1, v1 = uv
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    b.polygon(quad, uvs, up_normals=True)
    b.polygon(quad[::-1], uvs[::-1], up_normals=True)


def crop(
    rects_emmer: list[tuple[float, float, float, float]],
    pulses: tuple[float, float, float, float],
    flax: tuple[float, float, float, float],
    height: float,
    seed: int = 0,
) -> MeshBuilder:
    """Rows of emmer cards along Y (with short cross cards for volume), tufts of pulses, flax in a strip."""
    b = MeshBuilder()
    rng = np.random.RandomState(seed)
    for x0, y0, x1, y1 in rects_emmer:
        rows = max(1, round((x1 - x0) / 0.8))
        for r in range(rows):
            cx = x0 + (r + 0.5) * (x1 - x0) / rows
            y = y0 + rng.uniform(0.1, 0.5)
            while y < y1 - 0.6:
                seg = min(rng.uniform(1.6, 2.4), y1 - y)
                h = height * rng.uniform(0.85, 1.1)
                u = rng.uniform(0, 0.6)
                card(b, (cx + rng.uniform(-0.08, 0.08), y), (cx, y + seg), h, _uv(EMMER_UV, u, 0, u + 0.4, 1))
                # A short card across the row every segment, so that the row has volume from every side.
                my = y + seg / 2
                u = rng.uniform(0, 0.8)
                card(b, (cx - 0.45, my - 0.2), (cx + 0.45, my + 0.2), h * 0.95, _uv(EMMER_UV, u, 0, u + 0.2, 1))
                y += seg
    for (x0, y0, x1, y1), uv, h, step in ((pulses, PULSE_UV, 0.8, 0.9), (flax, FLAX_UV, 1.2, 0.8)):
        y = y0 + 0.4
        while y < y1 - 0.2:
            x = x0 + 0.3
            while x < x1 - 0.3:
                a = rng.uniform(0, math.pi)
                dx, dy = 0.55 * math.cos(a), 0.55 * math.sin(a)
                u = rng.uniform(0, 0.6)
                for turn in (0.0, math.pi / 2):
                    ex, ey = dx * math.cos(turn) - dy * math.sin(turn), dx * math.sin(turn) + dy * math.cos(turn)
                    card(b, (x - ex, y - ey), (x + ex, y + ey), h * rng.uniform(0.8, 1.15), _uv(uv, u, 0, u + 0.4, 1))
                x += step * rng.uniform(0.8, 1.2)
            y += step
    return b


def actor_xml(mesh: str) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!--\n  Standing crops of the Emmer field: alpha-tested cards swaying in the wind.\n"
        "  Generated by tools/blender: edit the script, not this file.\n-->\n"
        '<actor version="1">\n'
        "  <group>\n"
        '    <variant frequency="1" name="base">\n'
        f"      <mesh>structural/neolithic/{mesh}.dae</mesh>\n"
        "      <textures>\n"
        f'        <texture file="structural/neolithic/{NAME}.png" name="baseTex"/>\n'
        '        <texture file="default_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
        "  </group>\n"
        "  <material>basic_trans_wind_norm_spec.xml</material>\n"
        "</actor>\n"
    )
