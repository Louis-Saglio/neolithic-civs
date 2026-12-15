"""The texture atlas shared by every Cardial building (`textures/skins/structural/neolithic/card_structures.png`).

Laid out with the region names of `lbk_atlas`, so that the parts of `lbk_parts` (pits, woodstacks, fences,
shelters, hearths, ruins) work on it unchanged, plus the materials of a Mediterranean coast:

- `daub`: walls of red Mediterranean earth (terra rossa) daubed over wattle, splashed at the foot, with a
  band in the owner's colour edged by rows of shell-edge impressions, the motif of the pots
  (docs/research/cardial.md, sections 3 and 6; the painted band is a hypothesis: no wall face survives);
- `footing`: the low base of fieldstones set in mud under the daub (stone-and-mud huts at Cabecicos Negros,
  section 3; marginal stone architecture, section 11);
- `thatch`: a roof of reed and plant stems bleached silver-grey by the sun (plant-stem roofs at La Marmotta,
  section 3, by analogy; the colour a hypothesis);
- `limestone`, `cave_art`: the pale karst of the caves and rock shelters (section 3), the second with the large
  red Macroschematic figures, double-Y people with raised arms (section 9);
- `shell`: cockles and dog cockles (section 5); `pot`: brown-buff-grey ware with bands of shell-edge and apex
  impressions (section 6; the colour a hypothesis);
- `sand`, `seaweed`, `obsidian`, `yew`, `mat` (coiled esparto and plaited reed: baskets of coiled bundles at La
  Marmotta, section 6), `ochre`, `travertine` (La Draga's paving, section 3).

Palette, kept apart in value from the other civilisations and from the ground: pale silver roofs over
dark red walls on a pale stone footing (Linear Pottery has pale daub under mid grey-brown thatch,
Cucuteni-Trypillia white walls and red ridges, the Yamnaya golden mats and dark hides), on trodden red earth
darker than the roofs (`card_parts.canvas`). Player colour (alpha 0): the band of `daub`, the paint of `hide`.
"""

from __future__ import annotations

import math

import numpy as np

from . import lbk_atlas, materials
from .texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


SIZE = 2048
NAME = "card_structures"

# name: (x, y, w, h) in pixels, y from the top; at least 12 px between regions.
REGIONS = {
    "thatch": (8, 8, 1024, 512),
    "daub": (1044, 8, 996, 400),
    "daub_plain": (1044, 420, 996, 100),
    "gable": (8, 532, 1024, 192),
    "ridge": (1044, 532, 640, 192),
    "hide": (1696, 532, 344, 300),
    "butts": (8, 736, 1024, 96),
    "underside": (8, 844, 1024, 128),
    "limestone": (1044, 736, 640, 300),
    "log_ends": (1696, 844, 124, 124),
    "dark": (1832, 844, 124, 124),
    "shell": (8, 984, 124, 124),
    "sack": (144, 984, 124, 124),
    "bone": (280, 984, 124, 124),
    "amphibolite": (416, 984, 124, 124),
    "cord": (552, 984, 152, 124),
    "obsidian": (716, 984, 124, 124),
    "ochre": (852, 984, 124, 124),
    "yew": (1696, 980, 344, 124),
    "cave_art": (1044, 1048, 640, 320),
    "planks": (8, 1120, 512, 384),
    "post": (532, 1120, 192, 512),
    "bark": (736, 1120, 296, 296),
    "mat": (1696, 1116, 344, 344),
    "wattle": (1044, 1380, 640, 320),
    "stones": (736, 1428, 296, 204),
    "hide_plain": (1696, 1472, 344, 256),
    "pot": (8, 1516, 512, 256),
    "flint": (532, 1644, 240, 192),
    "earth": (784, 1644, 248, 192),
    "sand": (1044, 1712, 320, 320),
    "footing": (1376, 1712, 308, 160),
    "travertine": (1376, 1884, 308, 148),
    "charred": (1696, 1740, 344, 300),
    "grain": (8, 1784, 192, 256),
    "hay": (212, 1784, 308, 256),
    "split": (532, 1848, 368, 192),
    "seaweed": (912, 1848, 120, 192),
}

TERRA_ROSSA = hex_rgb("#8E4B31")  # the wall daub
TERRA_DARK = hex_rgb("#5A3022")
LIME = hex_rgb("#E7DDC6")  # the white of shell-edge impressions filled with lime (a hypothesis)


def new_atlas() -> Atlas:
    return Atlas(SIZE, REGIONS)


def paint(atlas: Atlas) -> None:
    """Fill every region. Regions the models repeat along a surface wrap horizontally."""
    for name, painter, wrap_x in [
        ("thatch", bleached_thatch, True),
        ("daub", lambda h, w: red_daub(h, w, band=True), True),
        ("daub_plain", lambda h, w: red_daub(h, w, seed=45, band=False), True),
        ("gable", lambda h, w: red_daub(h, w, seed=47, band=False), False),
        ("ridge", ridge, True),
        ("hide", painted_hide, False),
        ("butts", lambda h, w: lbk_atlas._graded(materials.reed_butts(h, w, seed=921), 0.86, 0.55), True),
        ("underside", lambda h, w: lbk_atlas._graded(materials.thatch_underside(h, w, seed=931), 0.85, 0.4), True),
        ("limestone", limestone, True),
        ("log_ends", materials.log_ends, False),
        ("dark", materials.dark, False),
        ("shell", cockles, True),
        ("sack", materials.sack, True),
        ("bone", materials.bone, True),
        ("amphibolite", lambda h, w: materials.polished_stone(h, w, seed=941), True),
        ("cord", materials.cord, True),
        ("obsidian", obsidian, True),
        ("ochre", ochre, True),
        ("yew", yew, True),
        ("cave_art", cave_art, False),
        ("planks", lambda h, w: lbk_atlas._graded(materials.planks(h, w, seed=951, boards=6), 0.95, 0.35), True),
        ("post", lambda h, w: lbk_atlas._graded(materials.bark_post(h, w, seed=961), 0.9, 0.45), True),
        ("bark", materials.bark_sheet, True),
        ("mat", coiled_mat, True),
        ("wattle", withies, True),
        ("stones", fieldstones, True),
        ("hide_plain", materials.tanned_hide, False),
        ("pot", cardial_pot, True),
        ("flint", beach_flint, True),
        ("earth", red_earth, True),
        ("sand", sand, True),
        ("footing", footing, True),
        ("travertine", travertine, True),
        ("charred", materials.charred, True),
        ("grain", materials.emmer, True),
        ("hay", materials.hay, True),
        ("split", lambda h, w: lbk_atlas._graded(materials.split_oak(h, w, seed=981, stakes=4), 0.92, 0.3), True),
        ("seaweed", seaweed, True),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap_x)


# ------------------------------------------------------------------ roofs and walls


def bleached_thatch(h: int, w: int, seed: int = 901, rows: int = 6) -> Painted:
    """Reed and plant stems laid in courses, bleached silver-grey by the southern sun: lighter and greyer than
    Linear Pottery's straw, cooler than Trypillia's golden reed; darker, browner courses near the eaves.
    v = 1 at the top of the roof, 0 at the eaves."""
    stems = fbm((h, w), beta=1.4, seed=seed, stretch=(16.0, 1.0))
    fine = fbm((h, w), beta=1.2, seed=seed + 1, stretch=(5.0, 1.0))
    blotch = fbm((h, w), beta=3.0, seed=seed + 2)
    yy = np.arange(h)[:, None] * np.ones((1, w))
    wander = (fbm((h, w), beta=3.2, seed=seed + 3, stretch=(1.0, 3.0)) - 0.5) * (h / rows) * 0.5
    phase = ((yy + wander) % (h / rows)) / (h / rows)
    lip = smoothstep(0.8, 1.0, phase + (fine - 0.5) * 0.5)
    t = np.clip((stems - 0.5) * 2.2 + 0.5 + (fine - 0.5) * 0.6, 0, 1)
    rgb = mix(hex_rgb("#7E7666"), hex_rgb("#BDB4A0"), np.clip(t * 1.5, 0, 1))
    rgb = mix(rgb, hex_rgb("#E2DAC6"), np.clip(t * 1.5 - 0.8, 0, 1))
    rgb = mix(rgb, hex_rgb("#9A9384"), smoothstep(0.5, 0.8, blotch) * 0.45)  # grey weathering
    eaves = np.linspace(0, 1, h)[:, None] * np.ones((1, w))  # 1 at the eaves
    rgb = mix(rgb, hex_rgb("#6E5E46"), (smoothstep(0.55, 1.0, eaves) * 0.4)[..., None])
    rgb *= (1.0 - 0.36 * lip)[..., None]
    rgb *= (0.84 + 0.22 * phase)[..., None]
    return Painted(np.clip(rgb, 0, 1), -lip * 5.0 + stems * 1.6 + phase * 2.0)


def ridge(h: int, w: int) -> Painted:
    """The top of a roof: bundles of darker, older reed bound with cords."""
    base = bleached_thatch(h, w, seed=911, rows=2)
    xs = np.arange(w)[None, :] + (fbm((h, w), beta=2.5, seed=912) - 0.5) * w / 10
    cords = smoothstep(0.88, 1.0, np.abs(np.sin(xs / w * np.pi * 10)))
    rgb = base.rgb * np.array([0.84, 0.8, 0.74]) * (1 - 0.4 * cords[..., None])
    return Painted(np.clip(rgb, 0, 1), base.height - cords * 3.0)


def red_daub(h: int, w: int, seed: int = 41, band: bool = True) -> Painted:
    """Red earth daubed over wattle (v = 0 at the foot, 1 under the eaves): a warm red-brown, darker and redder
    than the pale loess daub of Linear Pottery, smoothed by hand, cracked in patches, darker at the foot and
    under the eaves. With `band`, a band in the owner's colour from 60 to 76 % of the height, edged above and
    below with rows of shell-edge impressions filled white."""
    base = materials.daub(h, w, seed=seed, band=False)
    lum = base.rgb.mean(axis=2)
    t = np.clip((lum - lum.min()) / max(np.ptp(lum), 1e-3), 0, 1)
    rgb = mix(TERRA_DARK, hex_rgb("#9C6448"), np.clip(t * 0.9 + 0.1, 0, 1))
    rgb = rgb * 0.8 + rgb.mean(axis=2, keepdims=True) * 0.2
    rgb = mix(rgb, hex_rgb("#7A5C48"), smoothstep(0.6, 0.85, fbm((h, w), beta=2.6, seed=seed + 3)) * 0.4)
    v = np.linspace(1, 0, h)[:, None] * np.ones((1, w))  # 1 at the top row
    splash = smoothstep(0.18, 0.0, v + (fbm((h, w), beta=2.2, seed=seed + 9) - 0.5) * 0.1)
    rgb = mix(rgb, hex_rgb("#3E2A1E"), splash[..., None] * 0.6)
    rgb *= (1 - 0.4 * smoothstep(0.86, 1.0, v))[..., None]
    height = base.height.copy()
    player = np.zeros((h, w))
    if band:
        x = np.arange(w)[None, :] * np.ones((h, 1))
        lo, hi = 0.6, 0.76
        inside = smoothstep(lo - 0.006, lo + 0.006, v) * smoothstep(hi + 0.006, hi - 0.006, v)
        rgb = mix(rgb, materials.PALE_PAINT * 0.95, inside[..., None])
        player = inside * 0.92
        # Rows of shell-edge impressions: short slanted ticks, white, just outside the band.
        for row, slant in ((lo - 0.03, 1), (hi + 0.03, -1)):
            tick = np.abs(((x + slant * (v - row) * h * 0.6) % (w / 48)) / (w / 48) - 0.5)
            mark = smoothstep(0.22, 0.12, tick) * smoothstep(0.018, 0.008, np.abs(v - row))
            rgb = mix(rgb, LIME, mark[..., None] * 0.9)
            height -= mark * 2.0
    return Painted(np.clip(rgb, 0, 1), height, player)


def withies(h: int, w: int) -> Painted:
    """Hurdles of fresh-cut withies (willow, hazel, tamarisk) woven round sails: paler, yellower and more open
    than Linear Pottery's grey wattle, so that a hurdle fence reads as woven at the game's zoom."""
    base = materials.wattle(h, w, seed=971, stakes=5, rods=7)
    lum = base.rgb.mean(axis=2, keepdims=True)
    t = np.clip((lum - lum.min()) / max(float(np.ptp(lum)), 1e-3), 0, 1)
    rgb = mix(hex_rgb("#3A2E22"), hex_rgb("#B89A68"), t**0.8)
    rgb = mix(rgb, hex_rgb("#D2BC8C"), smoothstep(0.75, 1.0, t))
    return Painted(np.clip(rgb, 0, 1), base.height)


def footing(h: int, w: int, seed: int = 991) -> Painted:
    """Fieldstones set in red mud, two or three rough courses (v = 0 at the ground): pale limestone cobbles,
    their tops lit, mud between them, darker at the foot."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    xx = xx + (fbm((h, w), beta=2.2, seed=seed) - 0.5) * 14.0
    yy = yy + (fbm((h, w), beta=2.2, seed=seed + 1) - 0.5) * 10.0
    rng = np.random.RandomState(seed)
    n = 70
    sx, sy = rng.uniform(0, w, n), rng.uniform(0, h, n)
    sx = np.concatenate([sx, sx - w, sx + w])
    sy = np.concatenate([sy, sy, sy])
    d0 = np.full((h, w), 1e9)
    d1 = np.full((h, w), 1e9)
    dy0 = np.zeros((h, w))
    for px, py in zip(sx, sy, strict=True):
        d = np.hypot((xx - px) * 0.7, yy - py)
        closer = d < d0
        d1 = np.where(closer, d0, np.minimum(d1, d))
        dy0 = np.where(closer, yy - py, dy0)
        d0 = np.where(closer, d, d0)
    gap = d1 - d0
    stone = smoothstep(1.0, 6.0, gap)
    tone = fbm((h, w), beta=2.4, seed=seed + 2)
    cobble = mix(hex_rgb("#8F887A"), hex_rgb("#D6CDB6"), np.clip(tone * 1.2, 0, 1))
    cobble *= (0.8 + 0.25 * np.clip(-dy0 / 12.0, -1, 1) * 0.5 + 0.15 * stone)[..., None]
    mud = mix(hex_rgb("#4A2C1F"), hex_rgb("#7A4630"), fbm((h, w), beta=2.0, seed=seed + 3))
    rgb = mix(mud, cobble, stone[..., None])
    foot = np.linspace(0, 1, h)[:, None] * np.ones((1, w))  # 1 at the bottom row
    rgb *= (1 - 0.3 * smoothstep(0.6, 1.0, foot))[..., None]
    return Painted(np.clip(rgb, 0, 1), stone * 4.0 + tone)


def painted_hide(h: int, w: int) -> Painted:
    """A hide painted with two broad bands in the owner's colour and red-ochre ticks between them (door curtains,
    the hamlet's pole)."""
    tan = materials.tanned_hide(h, w, seed=1001)
    rgb = tan.rgb * 0.85
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h)
    ragged = edge + (fbm((h, w), beta=2.0, seed=1002) - 0.5) * 0.05
    rgb = mix(rgb, hex_rgb("#3A281B"), smoothstep(0.07, 0.0, ragged)[..., None] * 0.8)
    v = yy / h
    bands = np.zeros((h, w))
    for c in (0.28, 0.72):
        bands = np.maximum(bands, smoothstep(0.12, 0.1, np.abs(v - c)))
    bands *= smoothstep(0.05, 0.09, ragged)
    tick = np.abs((xx / w * 10) % 1.0 - 0.5)
    ticks = smoothstep(0.12, 0.06, tick) * smoothstep(0.1, 0.07, np.abs(v - 0.5)) * smoothstep(0.05, 0.09, ragged)
    rgb = mix(rgb, hex_rgb("#9A3A22"), ticks[..., None] * 0.9)
    folds = 0.88 + 0.24 * fbm((h, w), beta=1.8, seed=1003, stretch=(1.0, 6.0))
    rgb = mix(rgb, materials.PALE_PAINT, bands[..., None]) * folds[..., None]
    return Painted(np.clip(rgb, 0, 1), tan.height + folds * 2.0, bands * 0.92)


# ------------------------------------------------------------------ rock


def limestone(h: int, w: int, seed: int = 1011) -> Painted:
    """Pale karst limestone of the caves and shelters: grey-white and buff, bedded (horizontal joints), pitted,
    streaked dark where water runs, red-brown earth in the hollows, a little lichen and scrub. v = 1 at the
    top of the region."""
    yy = np.mgrid[0:h, 0:w][0].astype(float)
    n = fbm((h, w), beta=2.4, seed=seed)
    fine = fbm((h, w), beta=1.1, seed=seed + 1)
    warp = (fbm((h, w), beta=2.6, seed=seed + 2) - 0.5) * h * 0.08
    beds = np.abs(np.sin((yy + warp) / h * math.pi * 5))
    joint = smoothstep(0.12, 0.0, beds)
    rgb = mix(hex_rgb("#6A645A"), hex_rgb("#CFC7B1"), np.clip(n * 1.25 - 0.05, 0, 1))
    rgb = mix(rgb, hex_rgb("#B79A73"), smoothstep(0.55, 0.8, fbm((h, w), beta=2.8, seed=seed + 3)) * 0.45)
    streak = smoothstep(0.62, 0.8, fbm((h, w), beta=1.6, seed=seed + 4, stretch=(1.0, 10.0)))
    rgb = mix(rgb, hex_rgb("#4E4A42"), streak[..., None] * 0.45)
    rgb = mix(rgb, hex_rgb("#2E2620"), joint[..., None] * 0.85)
    holes = smoothstep(0.72, 0.85, fbm((h, w), beta=1.8, seed=seed + 7))
    rgb = mix(rgb, hex_rgb("#4A433A"), holes[..., None] * 0.5)
    pits = smoothstep(0.8, 0.9, fine)
    rgb *= (1 - 0.3 * pits)[..., None]
    soil = smoothstep(0.7, 0.85, fbm((h, w), beta=2.2, seed=seed + 5)) * joint
    rgb = mix(rgb, hex_rgb("#6E3A26"), soil[..., None] * 0.6)
    scrub = smoothstep(0.82, 0.9, fbm((h, w), beta=1.8, seed=seed + 6))
    rgb = mix(rgb, hex_rgb("#4E5530"), scrub[..., None] * 0.6)
    return Painted(np.clip(rgb, 0, 1), n * 4.0 - joint * 3.0 - pits + scrub * 2.0)


def cave_art(h: int, w: int) -> Painted:
    """A rock face (v = 1 at the top) painted in red with the large Macroschematic figures of the caves near Cova
    de l'Or (docs/research/cardial.md, section 9): human figures with arms raised in a double Y, zigzags and
    sun signs, faded and flaking."""
    base = limestone(h, w, seed=1021)
    rgb = base.rgb.copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = xx / w, 1 - yy / h
    lines = np.zeros((h, w))

    def seg(a, b, width=0.012):
        (ax, ay), (bx, by) = a, b
        px, py = u - ax, (v - ay) * h / w
        dx, dy = bx - ax, (by - ay) * h / w
        t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(px - t * dx, py - t * dy)
        return smoothstep(width, width * 0.5, d)

    for cx, s in ((0.2, 1.0), (0.48, 1.15), (0.78, 0.9)):
        top, mid, foot = 0.88, 0.5, 0.14
        body = seg((cx, foot + 0.12 * s), (cx, top - 0.08), 0.018)
        arms = np.maximum(seg((cx, top - 0.22), (cx - 0.07 * s, top)), seg((cx, top - 0.22), (cx + 0.07 * s, top)))
        arms = np.maximum(
            arms, np.maximum(seg((cx, mid), (cx - 0.08 * s, mid + 0.2)), seg((cx, mid), (cx + 0.08 * s, mid + 0.2)))
        )
        legs = np.maximum(
            seg((cx, foot + 0.12 * s), (cx - 0.05 * s, foot)), seg((cx, foot + 0.12 * s), (cx + 0.05 * s, foot))
        )
        head = smoothstep(0.024, 0.012, np.hypot(u - cx, (v - top + 0.04) * h / w))
        lines = np.maximum(lines, np.maximum(np.maximum(body, arms), np.maximum(legs, head)))
    for k in range(5):  # a zigzag band between the first two figures
        x0 = 0.3 + k * 0.025
        lines = np.maximum(lines, seg((x0, 0.62 if k % 2 else 0.7), (x0 + 0.025, 0.7 if k % 2 else 0.62), 0.008))
    sun = smoothstep(0.012, 0.006, np.abs(np.hypot(u - 0.64, (v - 0.78) * h / w) - 0.035))
    lines = np.maximum(lines, sun)
    flake = smoothstep(0.35, 0.6, fbm((h, w), beta=1.4, seed=1022))
    red = mix(hex_rgb("#7E2A18"), hex_rgb("#A8442A"), fbm((h, w), beta=2.0, seed=1023))
    rgb = mix(rgb, red, (lines * (0.55 + 0.4 * flake))[..., None])
    return Painted(np.clip(rgb, 0, 1), base.height)


# ------------------------------------------------------------------ small materials


def cockles(h: int, w: int, seed: int = 1031) -> Painted:
    """Cockle and dog-cockle shells heaped: cream to pink-brown, each shell ribbed in rays, dark gaps."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rng = np.random.RandomState(seed)
    n = 55
    sx, sy = rng.uniform(0, w, n), rng.uniform(0, h, n)
    sx = np.concatenate([sx, sx - w, sx + w])
    sy = np.concatenate([sy, sy, sy])
    tone_k = np.concatenate([rng.uniform(0, 1, n)] * 3)
    d0 = np.full((h, w), 1e9)
    d1 = np.full((h, w), 1e9)
    ang = np.zeros((h, w))
    tone = np.zeros((h, w))
    for px, py, tk in zip(sx, sy, tone_k, strict=True):
        d = np.hypot(xx - px, yy - py)
        closer = d < d0
        d1 = np.where(closer, d0, np.minimum(d1, d))
        ang = np.where(closer, np.arctan2(yy - py, xx - px), ang)
        tone = np.where(closer, tk, tone)
        d0 = np.where(closer, d, d0)
    shell = smoothstep(0.5, 3.0, d1 - d0)
    ribs = 0.5 + 0.5 * np.cos(ang * 22)
    rgb = mix(hex_rgb("#E8DCC4"), hex_rgb("#B98A66"), tone[..., None] * 0.7)
    rgb *= (0.78 + 0.22 * ribs)[..., None]
    rgb = mix(hex_rgb("#3B3128"), rgb, shell[..., None])
    return Painted(np.clip(rgb, 0, 1), shell * 3 + ribs * shell)


def cardial_pot(h: int, w: int, seed: int = 1041) -> Painted:
    """Cardial ware, u round the pot, v = 0 at the base: a smoothed brown-buff-grey clay, fire-clouded, with
    horizontal bands of shell-edge impressions (rows of short slanted ticks) and a band of vertical apex
    impressions under the rim, picked out white; a little red ochre on some (sections 6 and 9)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    v = 1 - yy / h
    clay = fbm((h, w), beta=2.2, seed=seed)
    rgb = mix(hex_rgb("#5E4E40"), hex_rgb("#A88B68"), np.clip(clay * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#3A322C"), smoothstep(0.6, 0.85, fbm((h, w), beta=2.8, seed=seed + 1)) * 0.55)
    marks = np.zeros((h, w))
    for row in (0.56, 0.64, 0.72):
        tick = np.abs(((xx + (v - row) * h * 0.8) % (w / 40)) / (w / 40) - 0.5)
        marks = np.maximum(marks, smoothstep(0.2, 0.1, tick) * smoothstep(0.025, 0.012, np.abs(v - row)))
    apex = np.abs((xx % (w / 64)) / (w / 64) - 0.5)
    marks = np.maximum(marks, smoothstep(0.2, 0.1, apex) * smoothstep(0.04, 0.025, np.abs(v - 0.84)))
    rgb = mix(rgb, LIME, marks[..., None] * 0.85)
    ochre_t = smoothstep(0.72, 0.85, fbm((h, w), beta=2.5, seed=seed + 2)) * smoothstep(0.45, 0.6, v)
    rgb = mix(rgb, hex_rgb("#8A3820"), ochre_t[..., None] * 0.5)
    return Painted(np.clip(rgb, 0, 1), clay - marks * 2.0)


def coiled_mat(h: int, w: int, seed: int = 1051) -> Painted:
    """Coiled bundles of esparto and reed sewn together (baskets, mats): parallel ropes of golden-grey grass
    along u, each crossed by stitches."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    coils = 18
    phase = (yy / h * coils) % 1.0
    rope = np.sin(phase * math.pi)
    twist = 0.5 + 0.5 * np.sin(xx / w * math.pi * 80 + yy / h * coils * 2 * math.pi * 0.5)
    stitch = smoothstep(0.85, 0.95, np.abs(np.sin(xx / w * math.pi * 24 + (yy // (h / coils)) * 1.3)))
    tone = fbm((h, w), beta=2.4, seed=seed)
    rgb = mix(hex_rgb("#7A6A48"), hex_rgb("#C8B482"), np.clip(tone * 0.8 + 0.25 * twist, 0, 1))
    rgb *= (0.55 + 0.45 * rope)[..., None]
    rgb = mix(rgb, hex_rgb("#5E4A30"), (stitch * rope)[..., None] * 0.6)
    return Painted(np.clip(rgb, 0, 1), rope * 3 + twist * 0.5)


def obsidian(h: int, w: int, seed: int = 1061) -> Painted:
    """Obsidian cores and blades from the islands (section 5): glossy black with grey conchoidal ripples."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    ripples = 0.5 + 0.5 * np.sin(np.hypot(xx - w * 0.3, yy - h * 0.7) / w * 60 + fbm((h, w), 2.0, seed) * 4)
    rgb = mix(hex_rgb("#0E0D10"), hex_rgb("#4A4852"), ripples[..., None] * 0.45)
    shine = smoothstep(0.8, 0.95, fbm((h, w), beta=1.6, seed=seed + 1))
    rgb = mix(rgb, hex_rgb("#9A98A4"), shine[..., None] * 0.5)
    return Painted(np.clip(rgb, 0, 1), ripples)


def ochre(h: int, w: int, seed: int = 1071) -> Painted:
    n = fbm((h, w), beta=1.6, seed=seed)
    rgb = mix(hex_rgb("#6E2416"), hex_rgb("#B4472A"), np.clip(n * 1.3 - 0.1, 0, 1))
    return Painted(np.clip(rgb, 0, 1), n * 1.5)


def yew(h: int, w: int, seed: int = 1081) -> Painted:
    """Yew staves with the bark off (section 7): orange-red heartwood, a pale sapwood stripe, fine grain along v."""
    xx = np.mgrid[0:h, 0:w][1].astype(float)
    grain = fbm((h, w), beta=1.2, seed=seed, stretch=(1.0, 14.0))
    u = xx / w
    sap = smoothstep(0.1, 0.0, np.abs(u - 0.15)) + smoothstep(0.08, 0.0, np.abs(u - 0.65))
    rgb = mix(hex_rgb("#8A3E1E"), hex_rgb("#C0683A"), np.clip(grain * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#E0C49A"), np.clip(sap, 0, 1)[..., None] * 0.7)
    return Painted(np.clip(rgb, 0, 1), grain)


def fieldstones(h: int, w: int, seed: int = 1091) -> Painted:
    """Pale limestone cobbles and beach pebbles (hearths, footings, heaps): grey-white, buff, a few red-brown."""
    n = fbm((h, w), beta=2.2, seed=seed)
    fine = fbm((h, w), beta=0.9, seed=seed + 1)
    rgb = mix(hex_rgb("#8A8476"), hex_rgb("#D8D0BC"), np.clip(n * 1.3 - 0.1, 0, 1))
    rgb = mix(rgb, hex_rgb("#9C6A4E"), smoothstep(0.65, 0.85, fbm((h, w), beta=2.8, seed=seed + 2)) * 0.45)
    rgb *= (0.86 + 0.22 * fine)[..., None]
    return Painted(np.clip(rgb, 0, 1), n * 2 + fine)


def beach_flint(h: int, w: int, seed: int = 1101) -> Painted:
    """Small beach pebbles of brown and blond flint (section 5, Peiro Signado), knapped faces honey-brown."""
    p = materials.flint_nodules(h, w, seed=seed)
    rgb = p.rgb * np.array([1.08, 0.96, 0.78])
    lum = rgb.mean(axis=2, keepdims=True)
    rgb = np.where(lum < 0.35, mix(hex_rgb("#5A3A1E"), hex_rgb("#A8743A"), np.clip(lum * 2.5, 0, 1)), rgb)
    return Painted(np.clip(rgb, 0, 1), p.height)


def red_earth(h: int, w: int) -> Painted:
    """Dug terra rossa: red-brown clods with pale limestone grit (spoil heaps, pit rims, banks)."""
    loess = materials.loess(h, w, seed=1111)
    grey = loess.rgb.mean(axis=2, keepdims=True)
    rgb = (loess.rgb * 0.4 + grey * 0.6) * np.array([0.92, 0.66, 0.52])
    grit = smoothstep(0.86, 0.93, fbm((h, w), beta=0.6, seed=1112))
    rgb = mix(rgb, hex_rgb("#D0C8B4"), grit[..., None] * 0.6)
    return Painted(np.clip(rgb, 0, 1), loess.height)


def sand(h: int, w: int, seed: int = 1121) -> Painted:
    """Wet and dry beach sand, rippled, with broken shell and grit."""
    xx = np.mgrid[0:h, 0:w][1].astype(float)
    n = fbm((h, w), beta=2.4, seed=seed)
    ripples = 0.5 + 0.5 * np.sin((xx + (fbm((h, w), 2.6, seed + 1) - 0.5) * w * 0.2) / w * math.pi * 18)
    rgb = mix(hex_rgb("#9C8C6E"), hex_rgb("#D6C8A6"), np.clip(n * 1.1 + ripples * 0.15, 0, 1))
    wet = smoothstep(0.55, 0.75, fbm((h, w), beta=3.0, seed=seed + 2))
    rgb = mix(rgb, hex_rgb("#6E6450"), wet[..., None] * 0.5)
    grit = smoothstep(0.9, 0.95, fbm((h, w), beta=0.4, seed=seed + 3))
    rgb = mix(rgb, hex_rgb("#F0E8D8"), grit[..., None] * 0.7)
    return Painted(np.clip(rgb, 0, 1), n + ripples * 0.8)


def travertine(h: int, w: int, seed: int = 1131) -> Painted:
    """Travertine blocks of a paving (La Draga, phase II): porous cream-buff stone in rough slabs, dark joints."""
    p = footing(h, w, seed=seed)
    rgb = p.rgb * np.array([1.08, 1.04, 0.92])
    holes = smoothstep(0.8, 0.9, fbm((h, w), beta=0.7, seed=seed + 1))
    rgb *= (1 - 0.25 * holes)[..., None]
    return Painted(np.clip(rgb, 0, 1), p.height - holes)


def seaweed(h: int, w: int, seed: int = 1141) -> Painted:
    """Wrack and eelgrass washed up: dark olive and brown ribbons along v."""
    strands = fbm((h, w), beta=1.2, seed=seed, stretch=(1.0, 12.0))
    rgb = mix(hex_rgb("#1E2414"), hex_rgb("#5E6A2E"), np.clip(strands * 1.4 - 0.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#4A3A1E"), smoothstep(0.6, 0.8, fbm((h, w), beta=2.6, seed=seed + 1)) * 0.5)
    return Painted(np.clip(rgb, 0, 1), strands * 2)
