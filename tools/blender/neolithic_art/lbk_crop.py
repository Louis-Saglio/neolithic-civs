"""The standing crops of the Linear Pottery fields: alpha-tested cards, as 0 A.D.'s own fields have.

A solid mesh of folded ridges reads as corrugated cardboard; crops read when they are
cards of thin stalks and ears with the light passing between them. They have their own
small texture (`lbk_crop.png`, alpha = transparency: the shared atlas has no room and
its alpha is the player-colour mask), their own meshes and actors (`field_crop*.xml`,
material `basic_trans_wind_norm_spec.xml`: the cards sway in the wind), attached to the
field at its `crop` prop point. Each look of the field (`lbk_field_landing.py`) has its
own plots of crops (`Plot`), built by `crop`.

Texture regions (u, v in [0, 1] of the 512 x 1024 texture, v = 0 at the bottom):
- emmer: a solid stand of straw on the lower half, free stalks of straw gold with bearded ears above
  (u 0-1, v 0.75-1);
- einkorn: paler and yellower straw, short flat ears (u 0-1, v 0.5-0.75);
- pulses: low leafy tufts of peas and lentils (u 0-0.5, v 0.25-0.5);
- flax: thin blue-green stems with sparse blue flowers (u 0.5-1, v 0.25-0.5);
- weeds: the grasses and herbs of a fallow corner, seed heads and white flowers (u 0-0.5, v 0-0.25);
- stubble: the short straw left by the sickle (u 0.5-1, v 0-0.25).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .geometry import MeshBuilder
from .texture import fbm, hex_rgb, mix, smoothstep


SIZE = 512  # width; the texture is two squares high
NAME = "lbk_crop"
EMMER_UV = (0.0, 0.75, 1.0, 1.0)
EINKORN_UV = (0.0, 0.5, 1.0, 0.75)
PULSE_UV = (0.0, 0.25, 0.5, 0.5)
FLAX_UV = (0.5, 0.25, 1.0, 0.5)
WEED_UV = (0.0, 0.0, 0.5, 0.25)
STUBBLE_UV = (0.5, 0.0, 1.0, 0.25)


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


def _solid_stand(h: int, w: int, seed: int, dark: str, light: str, level: float = 0.5) -> tuple[np.ndarray, np.ndarray]:
    """The dense lower part of a stand of straw, with a ragged top edge at `level` of the height, and its colour.

    With holes all the way down the mipmaps average the alpha to 0.3-0.9 and the cards go see-through with
    distance, showing the soil: only the ears stand free against the sky."""
    yy = np.arange(h)[:, None] * np.ones((1, w))
    up = 1.0 - yy / h
    rng = np.random.RandomState(seed)
    edge = level + 0.08 * np.interp(np.arange(w), np.linspace(0, w, 33), rng.uniform(-1, 1, 33))[None, :]
    solid = smoothstep(edge + 0.03, edge - 0.03, up)
    streaks = np.interp(np.arange(w), np.linspace(0, w, 129), rng.uniform(0.0, 1.0, 129))[None, :]
    # Cards lit from straight above take the full sun: the straw is painted darker than it looks.
    base = mix(hex_rgb(dark), hex_rgb(light), (0.3 + 0.5 * streaks + 0.2 * up)[..., None])
    return base, solid


def _weeds(h: int, w: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """A fallow corner: tufts of grass and broad-leaved herbs, grasses in seed, a few white flowers."""
    rng = np.random.RandomState(seed)
    leaves_rgb, leaves_a = _tufts(h, w, seed + 1)
    leaves_rgb = leaves_rgb * np.array([0.92, 0.95, 0.8])  # duller than the pulses
    grass_rgb, grass_a = _stalks(h, w, seed + 2, 140, hex_rgb("#4F5E2C"), hex_rgb("#9AA052"), 0.12, hex_rgb("#8C7A48"))
    rgb = np.where(grass_a[..., None] > leaves_a[..., None], grass_rgb, leaves_rgb)
    alpha = np.maximum(grass_a, leaves_a)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for _ in range(40):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.3, h * 0.75)
        bloom = smoothstep(3.2, 1.8, np.hypot(xx - cx, yy - cy))
        rgb = np.where(bloom[..., None] > 0.3, hex_rgb("#E8E4D0"), rgb)
        alpha = np.maximum(alpha, bloom)
    return rgb, alpha


def paint() -> tuple[np.ndarray, np.ndarray]:
    """The crop texture: (rgb, alpha) of 2 SIZE x SIZE, rows from the top."""
    half = SIZE // 2
    rgb = np.zeros((2 * SIZE, SIZE, 3))
    alpha = np.zeros((2 * SIZE, SIZE))
    straw, straw_tip, ear = hex_rgb("#7E602B"), hex_rgb("#A8833E"), hex_rgb("#B28D47")
    e_rgb, e_a = _stalks(half, SIZE, 1, 260, straw, straw_tip, 0.3, ear)
    base, solid = _solid_stand(half, SIZE, 4, "#4E391B", "#86672F")
    e_rgb = np.where(e_a[..., None] > 0.5, e_rgb, base)
    rgb[:half], alpha[:half] = e_rgb, np.maximum(e_a, solid)
    # Einkorn: shorter, flat two-rowed ears, paler straw than the emmer, so that the two fields read apart.
    k_rgb, k_a = _stalks(half, SIZE, 5, 300, hex_rgb("#9C7E3A"), hex_rgb("#CDAE5E"), 0.2, hex_rgb("#D6B866"))
    base, solid = _solid_stand(half, SIZE, 6, "#6A5426", "#A88B46", level=0.55)
    k_rgb = np.where(k_a[..., None] > 0.5, k_rgb, base)
    rgb[half:SIZE], alpha[half:SIZE] = k_rgb, np.maximum(k_a, solid)
    p_rgb, p_a = _tufts(half, half, 2)
    rgb[SIZE : SIZE + half, :half], alpha[SIZE : SIZE + half, :half] = p_rgb, p_a
    f_rgb, f_a = _stalks(half, half, 3, 120, hex_rgb("#506B3E"), hex_rgb("#7C9563"), 0.0, ear, flowers=0.35)
    rgb[SIZE : SIZE + half, half:], alpha[SIZE : SIZE + half, half:] = f_rgb, f_a
    w_rgb, w_a = _weeds(half, half, 7)
    rgb[SIZE + half :, :half], alpha[SIZE + half :, :half] = w_rgb, w_a
    # Stubble: cut straw, pale, solid low down; no ears.
    s_rgb, s_a = _stalks(half, half, 8, 220, hex_rgb("#8E7A4A"), hex_rgb("#CDB984"), 0.0, ear)
    base, solid = _solid_stand(half, half, 9, "#6E5E3A", "#B4A070", level=0.45)
    s_rgb = np.where(s_a[..., None] > 0.5, s_rgb, base)
    rgb[SIZE + half :, half:], alpha[SIZE + half :, half:] = s_rgb, np.maximum(s_a, solid)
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


@dataclass
class Plot:
    """A plot of one crop over rect (x0, y0, x1, y1) of the field's frame.

    `kind` is a cereal (`emmer`, `einkorn`: cards in rows `along` X or Y, `spacing` apart, with short cross
    cards for volume; `stubble`: low rows without them), a low crop (`pulses`, `flax`, `weeds`: crossed cards
    every `spacing` metres, in rows along Y or X when `along` is given, scattered on a grid otherwise) or
    `stooks` (sheaves stood together to dry at `spots`, cards of the emmer texture leaning into a cone).
    `height` is the cards' height in metres (the units' scale); `avoid` lists (x, y, r) spots left bare
    (stumps)."""

    kind: str
    rect: tuple[float, float, float, float]
    height: float
    spacing: float = 0.8
    along: str | None = "y"
    avoid: tuple[tuple[float, float, float], ...] = ()
    jitter: float = 0.0  # low crops: metres each tuft may stray from its place
    gaps: float = 0.0  # low crops: share of the places left bare
    spots: tuple[tuple[float, float], ...] = ()  # stooks: where they stand


UV_OF = {
    "stooks": EMMER_UV,
    "emmer": EMMER_UV,
    "einkorn": EINKORN_UV,
    "stubble": STUBBLE_UV,
    "pulses": PULSE_UV,
    "flax": FLAX_UV,
    "weeds": WEED_UV,
}
CEREALS = ("emmer", "einkorn", "stubble")


def _frame(along: str | None):
    """Map (across, along) coordinates of a plot to the field's (x, y): rows along Y run at constant x."""
    if along == "x":
        return lambda a, c: (c, a)
    return lambda a, c: (a, c)


def _rows(b: MeshBuilder, plot: Plot, rng: np.random.RandomState) -> None:
    x0, y0, x1, y1 = plot.rect
    to_xy = _frame(plot.along)
    a0, a1, c0, c1 = (y0, y1, x0, x1) if plot.along == "x" else (x0, x1, y0, y1)
    uv = UV_OF[plot.kind]
    rows = max(1, round((a1 - a0) / plot.spacing))
    for r in range(rows):
        ca = a0 + (r + 0.5) * (a1 - a0) / rows
        c = c0 + rng.uniform(0.1, 0.5)
        while c < c1 - 0.6:
            seg = min(rng.uniform(1.6, 2.4), c1 - c)
            h = plot.height * rng.uniform(0.85, 1.1)
            u = rng.uniform(0, 0.6)
            card(b, to_xy(ca + rng.uniform(-0.08, 0.08), c), to_xy(ca, c + seg), h, _uv(uv, u, 0, u + 0.4, 1))
            # A short card across the row every segment, so that the row has volume from every side (not in
            # the stubble: crossed low cards read as a lattice from above).
            mc = c + seg / 2
            u = rng.uniform(0, 0.8)
            if plot.kind != "stubble":
                card(b, to_xy(ca - 0.45, mc - 0.2), to_xy(ca + 0.45, mc + 0.2), h * 0.95, _uv(uv, u, 0, u + 0.2, 1))
            c += seg


def _tufts_on(b: MeshBuilder, plot: Plot, rng: np.random.RandomState) -> None:
    x0, y0, x1, y1 = plot.rect
    uv, h, step = UV_OF[plot.kind], plot.height, plot.spacing
    # The outer loop steps across the rows (or along Y on a scattered grid), the inner one along them.
    if plot.along == "y":
        o0, o1, i0, i1 = x0, x1, y0, y1

        def to_xy(o: float, i: float) -> tuple[float, float]:
            return o, i
    else:
        o0, o1, i0, i1 = y0, y1, x0, x1

        def to_xy(o: float, i: float) -> tuple[float, float]:
            return i, o

    o = o0 + 0.4
    while o < o1 - 0.2:
        i = i0 + 0.3
        while i < i1 - 0.3:
            x, y = to_xy(o, i)
            if plot.jitter:
                x, y = x + rng.uniform(-plot.jitter, plot.jitter), y + rng.uniform(-plot.jitter, plot.jitter)
            bare = plot.gaps > 0 and rng.uniform() < plot.gaps
            angle = rng.uniform(0, math.pi)
            dx, dy = 0.55 * math.cos(angle), 0.55 * math.sin(angle)
            u = rng.uniform(0, 0.6)
            hh = [h * rng.uniform(0.8, 1.15) for _ in range(2)]
            if not bare and not any(math.hypot(x - sx, y - sy) < sr for sx, sy, sr in plot.avoid):
                for turn, ht in zip((0.0, math.pi / 2), hh, strict=True):
                    ex, ey = dx * math.cos(turn) - dy * math.sin(turn), dx * math.sin(turn) + dy * math.cos(turn)
                    card(b, (x - ex, y - ey), (x + ex, y + ey), ht, _uv(uv, u, 0, u + 0.4, 1))
            i += step * (rng.uniform(0.8, 1.2) if plot.along is None else rng.uniform(0.55, 0.8))
        o += step


def crop(plots: list[Plot], seed: int = 0) -> MeshBuilder:
    """The cards of every plot of a field."""
    b = MeshBuilder()
    rng = np.random.RandomState(seed)
    for plot in plots:
        if plot.kind == "stooks":
            _stooks(b, plot, rng)
        elif plot.kind in CEREALS:
            _rows(b, plot, rng)
        else:
            _tufts_on(b, plot, rng)
    return b


def _stooks(b: MeshBuilder, plot: Plot, rng: np.random.RandomState, sheaves: int = 8, foot: float = 0.95) -> None:
    """Sheaves stood ears up and leaning together: a ring of straw cards whose tops meet over the middle."""
    for x, y in plot.spots:
        turn = rng.uniform(0, 2 * math.pi)
        for k in range(sheaves):
            a0 = turn + 2 * math.pi * (k - 0.6) / sheaves
            a1 = turn + 2 * math.pi * (k + 0.6) / sheaves
            r = foot * rng.uniform(0.9, 1.1)
            p0 = (x + r * math.cos(a0), y + r * math.sin(a0))
            p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
            u = rng.uniform(0, 0.7)
            # Counter-clockwise round the stook, the card's lean (to its left) is towards the middle.
            card(b, p0, p1, plot.height * rng.uniform(0.9, 1.08), _uv(UV_OF["stooks"], u, 0, u + 0.3, 1), lean=r * 0.8)


def actor_xml(mesh: str, what: str = "the Emmer field") -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f"<!--\n  Standing crops of {what}: alpha-tested cards swaying in the wind.\n"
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
