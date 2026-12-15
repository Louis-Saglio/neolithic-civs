#!/usr/bin/env python3
"""Repaint 0 A.D.'s skeletal clothing and face textures for the Linear Pottery people.

    tools/build_skins.py              # writes mod/art/textures/skins/skeletal/neolithic/*.png, props/...
    tools/build_skins.py lbk_tunic_01  # only these textures

The people's bodies are vanilla skeletal meshes (the animations only fit those),
so a person's clothing is nothing but a 256x256 texture laid out on the vanilla
UV map. The male bodies (m_tunic_short, m_tunic_long, m_pants) share one
layout: lower legs and feet in the top strip (rows 0-63) with the arms on its
right, the torso in the middle, the belt at rows 160-190, hips and skirt below.
Each skin is *derived* from a vanilla texture of the same layout: the layout is
kept, the cloth is recoloured, plaid, dyes and metal fittings are painted out.

Sources are read from the installed game (public.zip, where the engine's cache
holds them as DXT5 `.dds`); nothing from 0 A.D. is committed unchanged. 0 A.D.'s
art is CC-BY-SA 3.0, and so are these derivatives.

Texture conventions (shaders/glsl/model_common.fs): alpha 0 = tinted with the
owner's colour. Vanilla paints a whole tunic that way. Here the clothes are
undyed linen and tanned hide, and only a woven hem band, a sash, a hip wrap or a
mantle's dyed part is player-coloured, with folds painted in greys under the colour.

Skins (clothing is not preserved from the LBK: linen or bast and hide are the
dossier's hypothesis, docs/research/linear-pottery.md section 4.2):

| skin | vanilla source | body | look |
|---|---|---|---|
| lbk_tunic_NN | germ/tunic_legwraps_01_0N | m_tunic_short | grey-beige linen tunic |
| lbk_tunic_ochre_NN | the same | m_tunic_short | the tunic with ochre chevrons on the chest |
| lbk_leather_NN | the same | m_tunic_short | a tunic of brown leather, a broad dyed hem and a sash |
| lbk_vest_NN | gaul/pants_basic_01 | m_pants | bare arms, a sleeveless hide vest, a dyed hip wrap |
| lbk_vest_ochre_NN | the same | m_pants | the vest, ochre stripes on the arms |
| lbk_raider_NN | the same | m_pants | bare torso painted with ochre stripes, a dyed hip wrap |
| lbk_pelt_NN | germ/tunic_legwraps_01_0N | m_tunic_short | goat or sheep skin, hair on, grey-brown (Clubman) |
| lbk_miner_NN | gaul/pants_basic_01 | m_pants | bare, pale with chalk dust, dark leather apron (Flint miner) |
| lbk_dress_NN | germ/dress_female_01_01 | f_dress | linen dress, hide apron, belt and pouch |

Every man wears hide leggings, bast or hide bindings, a plain twisted hide belt
(vanilla's studded buckle read as metal) and a player-coloured hem, sash or hip wrap.

The ranks' mantles are worn on the body (tools/build_mantles.py, painted here by `body_mantles`).
The other mantles (units/neolithic/lbk/capes/*) are vanilla's skinned capes re-skinned:

| skin | cape mesh | look |
|---|---|---|
| lbk_cape_wolf | cape_hd_medium | grey wolf skin, wide player-coloured lining (Veteran) |
| lbk_cape_fur | cape_hd_medium | brown fur, wide player-coloured lining (Disc-mace bearer) |
| lbk_cape_hero | cape_hd_ragged | hide, its lower half dyed in the owner's colour, ochre chevrons, fur collar |
| lbk_cape_elder(_f) | cape_hd_medium, f_cape_medium | old grey hide, player-coloured edge |

Faces with red ochre (props/head/neolithic/ochre_<face>.png): the vanilla face
with three short strokes of dark iron-oxide red down each cheek. Ochre is attested in LBK graves; on the
living it is a hypothesis (docs/civs/linear-pottery.md, section 14).
"""

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pyrogenesis_files as pf
import texture_maps
from PIL import Image


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art/textures/skins/skeletal/neolithic"
CAPES_OUT = REPO / "mod/art/textures/skins/props/neolithic"
FACES_OUT = REPO / "mod/art/textures/skins/props/head/neolithic"
GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")

# Where the player-coloured hem bands go, found from the vanilla meshes' UV maps (the V axis runs
# up the image's rows): the short tunic's skirt ends at row 224 of the body block; the dress's lower
# skirt lives in the top-left block (rows 0-63, left half), where vanilla itself paints a trim.
TUNIC_HEM = (slice(210, 224), slice(0, 256))
LEATHER_HEM_ROWS = slice(194, 224)
DRESS_HEM = (slice(36, 50), slice(0, 124))
# The male layout: belt rows, the leggings, bindings and shoes of the top strip, the arms.
BELT_ROWS = slice(166, 192)
SASH_ROWS = slice(160, 177)
HIP_WRAP_ROWS = slice(160, 214)  # waist (2.65) to upper thigh (1.95) on the 3.8 m body
LEGGINGS = (slice(0, 64), slice(0, 40))
BINDINGS = (slice(0, 64), slice(40, 82))
SHOES = (slice(0, 64), slice(82, 128))
PANTS_LEGS = (slice(0, 64), slice(0, 86))
PANTS_FEET = (slice(0, 64), slice(86, 128))
ARMS = (slice(0, 64), slice(128, 256))

# Faces that get an ochre version (the heads of tools/build_actors.py).
OCHRE_FACES = ["celt_a", "celt_b", "celt_c", "celt_d", "celt_g", "celt_j", "celt_fem_b", "celt_fem_c"]
# Red ochre as a body paint: a dark iron-oxide red, not the orange of the first version.
OCHRE = np.array([0.50, 0.16, 0.09])


def load_vanilla(path: str) -> np.ndarray:
    """A vanilla texture (path under art/textures/skins, with its extension) as float RGBA in [0, 1]."""
    with zipfile.ZipFile(GAME_ZIP) as z:
        data = z.read(f"art/textures/skins/{path}.cached.dds")
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"), dtype=np.float64) / 255.0


def hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    delta = mx - mn
    sat = np.where(mx > 0, delta / np.maximum(mx, 1e-9), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.zeros_like(mx)
    d = np.maximum(delta, 1e-9)
    hue = np.where(mx == r, ((g - b) / d) % 6, hue)
    hue = np.where(mx == g, (b - r) / d + 2, hue)
    hue = np.where(mx == b, (r - g) / d + 4, hue)
    return hue * 60.0, sat, mx


def luminance(rgb: np.ndarray) -> np.ndarray:
    return rgb @ np.array([0.299, 0.587, 0.114])


def blur(a: np.ndarray, passes: int = 2) -> np.ndarray:
    """A 3x3 box blur, repeated, on a 2-D array (edges wrap, as the UV islands mostly do)."""
    for _ in range(passes):
        a = sum(np.roll(np.roll(a, dy, axis=0), dx, axis=1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return a


def noise(shape: tuple[int, int], seed: int, cells=(4, 9, 23), stretch=(1, 1)) -> np.ndarray:
    """Smooth random blotches in [0, 1] (sums of upscaled random grids)."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape)
    for c in cells:
        small = rng.random((max(2, c // stretch[0]), max(2, c // stretch[1])))
        img = Image.fromarray((small * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.Resampling.BICUBIC)
        out += np.asarray(img, dtype=np.float64) / 255 / c**0.3
    out -= out.min()
    return out / max(out.max(), 1e-6)


def tinted(rgb: np.ndarray, mask: np.ndarray, base, contrast: float = 1.0, smooth: int = 0) -> np.ndarray:
    """Replace the colour of the masked texels by `base`, keeping their light and dark (the weave).

    The masked texels are normalised by their own median, so a region painted brighter than another
    ends up at the same average colour: call it once per region (blocks of the atlas painted at
    different brightnesses would otherwise come out too bright or too dark). `smooth` blurs the
    light and dark first (a coarse weave reads as noise at the game's distance)."""
    lum = luminance(rgb)
    if smooth:
        lum = blur(lum, smooth)
    ref = np.median(lum[mask]) if mask.any() else 0.5
    shade = np.clip(1.0 + (lum / max(ref, 1e-3) - 1.0) * contrast, 0.0, 1.25)
    out = rgb.copy()
    out[mask] = np.clip(np.array(base)[None, :] * shade[mask][:, None], 0, 1)
    return out


def region(shape: tuple[int, int], rows: slice, cols: slice = slice(None)) -> np.ndarray:
    mask = np.zeros(shape, dtype=bool)
    mask[rows, cols] = True
    return mask


def hem_band(rgba: np.ndarray, band: tuple[slice, slice]) -> None:
    """Make a band player-coloured (alpha 0) and pale so that the owner's colour reads."""
    rows, cols = band
    rgba[rows, cols, :3] = np.clip(luminance(rgba[rows, cols, :3])[..., None] * 0.35 + 0.65, 0, 1)
    rgba[rows, cols, 3] = 0.0


def dyed(rgba: np.ndarray, mask: np.ndarray, seed: int, low: float = 0.6) -> None:
    """Make `mask` player-coloured cloth (alpha 0) with folds and weave in greys from `low` to 1: the engine
    multiplies the owner's colour by these greys, and an even white renders as flat plastic."""
    folds = noise(mask.shape, seed, cells=(8, 20), stretch=(6, 1))  # vertical folds: few cells down the rows
    weave = noise(mask.shape, seed + 1, cells=(60, 110))
    grey = low + (1 - low) * np.clip(0.75 * folds + 0.25 * weave, 0, 1)
    rgba[mask, :3] = grey[mask][:, None]
    rgba[mask, 3] = 0.0


def save(rgba: np.ndarray, directory: Path, name: str) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    image = Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    image.save(directory / f"{name}.png", optimize=True)
    print(f"[skins] {name}")


# Undyed linen in three shades, grey-beige (flax and bast are not white), the third older and greyer.
LINEN = [(0.70, 0.64, 0.52), (0.64, 0.59, 0.48), (0.58, 0.55, 0.47)]
# Tanned leather for leggings, shoes, straps and leather tunics.
LEATHER = [(0.44, 0.31, 0.20), (0.36, 0.27, 0.19), (0.50, 0.38, 0.26)]
APRON = [(0.36, 0.25, 0.16), (0.3, 0.22, 0.15), (0.4, 0.29, 0.19)]  # the women's hide aprons
TUNIC_LEATHER = [(0.42, 0.29, 0.18), (0.34, 0.24, 0.16), (0.46, 0.34, 0.22)]


def hide_grain(rgb: np.ndarray, mask: np.ndarray, base, seed: int, depth: float = 0.22) -> np.ndarray:
    """Paint a tanned hide over the masked texels: the base colour mottled by soft blotches."""
    grain = noise(mask.shape, seed)
    fine = noise(mask.shape, seed + 7, cells=(40, 90))
    shade = 1 - depth + depth * 2 * (0.7 * grain + 0.3 * fine)
    out = rgb.copy()
    out[mask] = np.clip(np.array(base)[None, :] * shade[mask][:, None], 0, 1)
    return out


def cord_belt(rgb: np.ndarray, rows: slice, alpha: np.ndarray, colour) -> np.ndarray:
    """A plain twisted hide cord over the vanilla belt (whose studded buckle read as metal)."""
    belt = region(alpha.shape, rows) & (alpha > 0.5)
    yy, xx = np.mgrid[0 : alpha.shape[0], 0 : alpha.shape[1]]
    twist = 0.82 + 0.18 * np.sin((xx + yy * 1.4) * 2 * np.pi / 7)
    # Darker at the belt's upper and lower edges, where it meets the cloth.
    edge = np.zeros(alpha.shape)
    for col in range(alpha.shape[1]):
        rows_here = np.nonzero(belt[:, col])[0]
        if rows_here.size:
            lo, hi = rows_here.min(), rows_here.max()
            t = (yy[rows_here, col] - lo) / max(hi - lo, 1)
            edge[rows_here, col] = 1 - 0.45 * (np.abs(t - 0.5) * 2) ** 3
    out = rgb.copy()
    out[belt] = np.clip(np.array(colour)[None, :] * (twist * edge)[belt][:, None], 0, 1)
    return out


def bindings(rgb: np.ndarray, colour, seed: int) -> np.ndarray:
    """Leg bindings of bast or hide: plain strips wound round the shin, soft diagonal edges."""
    rows, cols = BINDINGS
    yy, xx = np.mgrid[rows, cols]
    wind = 0.88 + 0.12 * np.sin((yy + xx * 0.5) * 2 * np.pi / 10)
    g = noise((64, cols.stop - cols.start), seed)
    out = rgb.copy()
    out[rows, cols] = np.clip(np.array(colour)[None, None, :] * (wind * (0.9 + 0.2 * g))[..., None], 0, 1)
    return out


def chevrons(rgb: np.ndarray, rows: tuple[int, int], colour=OCHRE, period: int = 22, width: float = 2.2) -> np.ndarray:
    """Two zigzag bands of ochre paint round the body (the curved bands of the pottery, drawn on cloth)."""
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    out = rgb.copy()
    lo, hi = rows
    amp = (hi - lo) / 4
    for centre in (lo + amp, hi - amp):
        zig = centre + amp * (2 * np.abs((xx / period) % 1 - 0.5) * 2 - 1)
        paint = np.clip(width - np.abs(yy - zig), 0, 1)
        out = out * (1 - 0.8 * paint[..., None]) + np.array(colour) * 0.8 * paint[..., None]
    return out


def ochre_stripes(rgb: np.ndarray, mask: np.ndarray, period: float, seed: int, strength: float = 0.7) -> np.ndarray:
    """Bands of ochre painted across the body by hand: wavy, broken, of uneven strength."""
    h, w = mask.shape
    yy, _xx = np.mgrid[0:h, 0:w].astype(np.float64)
    wobble = (noise((h, w), seed, cells=(3, 7)) - 0.5) * period * 0.8
    band = np.clip(1.6 - np.abs(((yy + wobble) / period) % 1 - 0.5) * 2 * 3.2, 0, 1)
    broken = np.clip(noise((h, w), seed + 1, cells=(6, 14)) * 1.8 - 0.3, 0, 1)
    paint = band * broken * mask * strength
    paint = blur(paint, 1)
    return rgb * (1 - paint[..., None]) + (OCHRE * (0.85 + 0.3 * luminance(rgb)[..., None])) * paint[..., None]


# --------------------------------------------------------------------------- where texels lie on the body

_MAPS: dict[str, texture_maps.TexelMap] = {}
ARM_BONES = (4, 5, 6, 19, 20, 21)
TORSO_BONES = (0, 1, 3)


def body_texels(mesh: str) -> texture_maps.TexelMap:
    """The position map of a vanilla body (cached): every texel's bind-pose point and bone."""
    if mesh not in _MAPS:
        _MAPS[mesh] = texture_maps.position_map(
            pf.read_pmd(pf.vanilla(f"art/meshes/skeletal/new/{mesh}.dae")), (256, 256)
        )
    return _MAPS[mesh]


def dress_map() -> texture_maps.TexelMap:
    """Where the dress layout's texels lie on the woman's body (f_dress)."""
    return body_texels("f_dress")


def body_map() -> texture_maps.TexelMap:
    """Where the male layout's texels lie on the body (m_pants: the bare body, every texel skin or cloth)."""
    return body_texels("m_pants")


def skin_mask(rgba: np.ndarray) -> np.ndarray:
    """Bare skin of a vanilla texture: opaque, orange, saturated and light."""
    hue, sat, val = hsv(rgba[..., :3])
    return (rgba[..., 3] > 0.5) & (hue > 8) & (hue < 45) & (sat > 0.2) & (val > 0.4)


def skin_tone(rgba: np.ndarray, mask: np.ndarray, tone: float) -> None:
    """Lighter (above 1) or darker, more tanned (below 1) skin on the masked texels."""
    if tone == 1.0:
        return
    warm = np.array([1.0, 0.96, 0.9]) if tone < 1 else np.array([1.0, 1.0, 1.0])
    rgba[mask, :3] = np.clip(rgba[mask, :3] * tone * warm, 0, 1)


def bands(rgb: np.ndarray, mask: np.ndarray, texels: texture_maps.TexelMap, spans, contrast: float = 0.4) -> np.ndarray:
    """Woven or painted bands round the body: `spans` of (low, high, colour) in body height (mesh units,
    3.85 tall), on the masked cloth of the torso and the hips only (the arms lie at chest height in the
    bind pose)."""
    y = texels.position[..., 1]
    torso = texels.covered & ~np.isin(texels.bone, ARM_BONES)
    for low, high, colour in spans:
        rgb = tinted(rgb, mask & torso & (y >= low) & (y < high), colour, contrast=contrast, smooth=1)
    return rgb


def around(texels: texture_maps.TexelMap) -> np.ndarray:
    """The angle of each texel round the body's vertical axis, 0 at the front (-Z), in [-pi, pi]."""
    p = texels.position
    return np.arctan2(p[..., 0], -p[..., 2])


def spirals(rgb: np.ndarray, mask: np.ndarray, texels: texture_maps.TexelMap, low: float, high: float) -> np.ndarray:
    """A band of running spirals as on the painted pottery (dark brown-black and red on the cloth): a red
    ground between two dark lines, dark S-curves linking round eyes. Body height `low` to `high`."""
    y = texels.position[..., 1]
    theta = around(texels)
    torso = mask & texels.covered & ~np.isin(texels.bone, ARM_BONES) & (y >= low) & (y < high)
    v = (y - low) / (high - low)  # 0..1 up the band
    u = (theta / (2 * np.pi) + 0.5) * 9  # nine spirals round the body
    du, dv = (u % 1) - 0.5, (v - 0.5) * (high - low) / 0.42
    r = np.hypot(du, dv)
    phase = np.arctan2(dv, du) / (2 * np.pi)
    coil = np.abs(((r * 3.2 - phase) % 1) - 0.5) < 0.17  # an Archimedean spiral
    eye = r < 0.08
    link = np.abs(dv + 0.32 * np.sin((u % 1) * 2 * np.pi)) < 0.06
    dark = np.array([0.13, 0.08, 0.06])
    red = np.array([0.56, 0.17, 0.1])
    out = rgb.copy()
    ground = torso & (r < 0.5)
    out[ground] = out[ground] * 0.35 + red * 0.65
    for m in (coil & (r < 0.45), eye, link, (v < 0.06) | (v > 0.94)):
        sel = torso & m
        out[sel] = dark * (0.9 + 0.2 * luminance(rgb[sel])[:, None])
    return out


def copper_plates(rgb: np.ndarray, mask: np.ndarray, texels: texture_maps.TexelMap, rows_at, seed: int) -> np.ndarray:
    """Small copper plates sewn on in rows (Cucuteni-Trypillia): bright squares on the masked cloth at the
    body heights `rows_at`."""
    y = texels.position[..., 1]
    theta = around(texels)
    torso = mask & texels.covered & ~np.isin(texels.bone, ARM_BONES)
    out = rgb.copy()
    rng = np.random.default_rng(seed)
    for level in rows_at:
        for a in np.linspace(-np.pi, np.pi, 22, endpoint=False) + rng.uniform(0, 0.1):
            plate = torso & (np.abs(y - level) < 0.035) & (np.abs(((theta - a + np.pi) % (2 * np.pi)) - np.pi) < 0.07)
            out[plate] = np.array([0.78, 0.48, 0.26]) * (0.8 + 0.3 * rng.random())
    return out


def body_lines(rgb: np.ndarray, mask: np.ndarray, texels: texture_maps.TexelMap, colour, seed: int) -> np.ndarray:
    """Thick painted lines round the legs and the body, as on the Cucuteni-Trypillia figurines (from above
    the ankles up to the torso), on the masked skin and cloth."""
    y = texels.position[..., 1]
    wobble = (noise(y.shape, seed, cells=(3, 7)) - 0.5) * 0.05
    line = np.abs(((y + wobble) / 0.19) % 1 - 0.5) < 0.12
    paint = mask & texels.covered & line & (y > 0.35) & (y < 3.0)
    out = rgb.copy()
    out[paint] = out[paint] * 0.25 + np.array(colour) * 0.75
    return out


def fur_hem(rgb: np.ndarray, mask: np.ndarray, texels: texture_maps.TexelMap, below: float, dark, light, seed: int):
    """A strip of fur, hair on, along the hem of a hide garment (everything of `mask` below `below`)."""
    y = texels.position[..., 1]
    strip = mask & texels.covered & (y < below)
    out = rgb.copy()
    pelt = fur(mask.shape, seed, dark, light)
    out[strip] = pelt[strip]
    return out


def spotted(rgb: np.ndarray, mask: np.ndarray, seed: int, colour=(0.82, 0.74, 0.6)) -> np.ndarray:
    """Pale spots on a hide (a roe deer's or a calf's coat)."""
    spots = noise(mask.shape, seed, cells=(20, 34)) > 0.72
    spots = blur(spots.astype(np.float64), 1) > 0.5
    out = rgb.copy()
    sel = mask & spots
    out[sel] = out[sel] * 0.35 + np.array(colour) * 0.65
    return out


def piebald(rgb: np.ndarray, mask: np.ndarray, seed: int, colour) -> np.ndarray:
    """Large patches of another colour on a pelt (a white goat with brown patches)."""
    patches = noise(mask.shape, seed, cells=(3, 5, 9)) > 0.55
    out = rgb.copy()
    sel = mask & patches
    out[sel] = out[sel] * 0.3 + np.array(colour) * 0.7 * (0.8 + 0.4 * luminance(rgb[sel]))[:, None]
    return out


# --------------------------------------------------------------------------- tunics (m_tunic_short, m_tunic_long)


def tunic_base(
    n: int, cloth_colour, contrast: float = 0.5, leather: bool = False, legs=None, hem: bool = True
) -> np.ndarray:
    """The man's tunic: the vanilla cloth (a grey, player-coloured area) becomes linen or leather."""
    img = load_vanilla(f"skeletal/germ/tunic_legwraps_01_0{n}.png")
    legs = legs or LEATHER[n - 1]
    cloth = img[..., 3] < 0.5
    body, sleeves = cloth.copy(), cloth.copy()
    body[:64] = False
    sleeves[64:] = False
    rgb = tinted(img[..., :3], body, cloth_colour, contrast=contrast, smooth=1)
    rgb = tinted(rgb, sleeves, cloth_colour, contrast=contrast * 0.7, smooth=1)
    if leather:
        rgb = hide_grain(rgb, cloth, cloth_colour, seed=40 + n, depth=0.18)
    # The diagonal strap: plain hide (its stitching blurred out).
    _, _sat, val = hsv(img[..., :3])
    strap = (~cloth) & region(cloth.shape, slice(64, 166)) & (val < 0.5)
    rgb = tinted(rgb, strap, tuple(np.array(legs) * 0.8), contrast=0.4, smooth=1)
    # Top strip: hide leggings, bast or hide bindings round the shins, soft hide shoes.
    rgb = hide_grain(rgb, region(cloth.shape, *LEGGINGS), legs, seed=10 + n)
    rgb = bindings(rgb, tuple(np.array(legs) * 1.25), seed=20 + n)
    rgb = hide_grain(rgb, region(cloth.shape, *SHOES), tuple(np.array(legs) * 0.7), seed=30 + n)
    rgb = cord_belt(rgb, BELT_ROWS, img[..., 3], tuple(np.array(legs) * 0.85))
    rgba = np.concatenate([rgb, np.ones_like(img[..., :1])], axis=-1)
    if hem:
        hem_band(rgba, TUNIC_HEM)
    return rgba


def tunic(
    cloth_colour,
    n: int = 1,
    contrast: float = 0.5,
    leather: bool = False,
    legs=None,
    skin: float = 1.0,
    spans=(),
    pelt=None,
    patches=None,
    chevron: bool = False,
    spiral: tuple[float, float] | None = None,
    copper=(),
    lines=None,
    hem_fur=None,
    dyed_hem: bool = False,
    seed: int = 0,
) -> np.ndarray:
    """A tunic of any of the three civilisations, on the layout of m_tunic_short (and m_tunic_long):
    the cloth or hide (`leather`), or a skin with its hair on (`pelt` = dark, light colours, with
    `patches` of another colour), woven or painted `spans` round the body, ochre `chevron`s, a band of
    pottery `spiral`s, sewn `copper` plates at body heights, painted body `lines`, a fur strip at the hem
    (`hem_fur` = height, dark, light), the leggings' colour and the skin's tone. The hem band is the owner's
    colour (`dyed_hem`: a broad dyed hem and a sash, the champions' colour mass)."""
    img = load_vanilla(f"skeletal/germ/tunic_legwraps_01_0{n}.png")
    cloth = img[..., 3] < 0.5
    rgba = tunic_base(n, cloth_colour, contrast, leather, legs)
    texels = body_texels("m_tunic_short")
    body = cloth & ~region(cloth.shape, *TUNIC_HEM)
    rgb = rgba[..., :3]
    if pelt is not None:
        hair = fur(cloth.shape, 140 + n + seed, *pelt)
        rgb[body] = hair[body] * (0.8 + 0.25 * luminance(rgb)[body])[:, None]
        if patches is not None:
            rgb = piebald(rgb, body, 150 + seed, patches)
    rgb = bands(rgb, body, texels, spans)
    if chevron:
        rgb = chevrons(rgb, (96, 128))
    if spiral:
        rgb = spirals(rgb, body, texels, *spiral)
    if copper:
        rgb = copper_plates(rgb, body, texels, copper, 160 + seed)
    if hem_fur:
        rgb = fur_hem(rgb, body, texels, *hem_fur, seed=170 + seed)
    rgba[..., :3] = rgb
    if lines is not None:
        rgba[..., :3] = body_lines(rgba[..., :3], skin_mask(img), body_texels("m_tunic_short"), lines, 180 + seed)
    skin_tone(rgba, skin_mask(img), skin)
    if dyed_hem:
        dyed(rgba, region(cloth.shape, LEATHER_HEM_ROWS), 60 + n + seed)
        dyed(rgba, region(cloth.shape, SASH_ROWS), 64 + n + seed)
    return rgba


# --------------------------------------------------------------------------- bare-armed bodies (m_pants)


def pants_base(
    n: int,
    vest: bool,
    seed: int,
    vest_colour=None,
    legs=None,
    wrap: bool = True,
    edge: float = 0.6,
) -> np.ndarray:
    """Bare skin above the waist (vanilla's Gaul), hide leggings and loincloth below, a sash in the
    owner's colour where the Gaul wears a cord belt. With `vest`, a sleeveless hide vest on the torso,
    cut like the tunic (its neck opening and armholes), of `vest_colour` (default: the leather's)."""
    img = load_vanilla("skeletal/gaul/pants_basic_01.png")
    rgb = img[..., :3].copy()
    shape = rgb.shape[:2]
    leather = legs or LEATHER[n - 1]
    rgb = hide_grain(rgb, region(shape, *PANTS_LEGS), leather, seed=seed)
    rgb = hide_grain(rgb, region(shape, *PANTS_FEET), tuple(np.array(leather) * 0.7), seed=seed + 1)
    rgb = hide_grain(rgb, region(shape, slice(176, 256)), tuple(np.array(leather) * 0.85), seed=seed + 2)
    if vest:
        cut, strap = vest_cut(shape)
        rgb = hide_grain(rgb, cut, vest_colour or tuple(np.array(leather) * 1.15), seed=seed + 3, depth=0.25)
        rgb[strap & cut] *= 0.62  # the quiver strap across the chest
        # A darker, rolled edge round the neck and armholes.
        rim = texture_maps.grow(~cut, 2) & cut & region(shape, slice(64, 140))
        rgb[rim] *= edge
    rgba = np.concatenate([rgb, np.ones_like(img[..., :1])], axis=-1)
    if wrap:
        # A broad hip wrap in the owner's colour, from the waist to mid-thigh: a sash alone is too thin to tell
        # the sides apart in a battle.
        dyed(rgba, region(shape, HIP_WRAP_ROWS), seed + 4)
    return rgba


def vest_cut(shape) -> tuple[np.ndarray, np.ndarray]:
    """The vest's cloth (the tunic's torso without its skin) and the strap across the chest."""
    tunic_img = load_vanilla("skeletal/germ/tunic_legwraps_01_01.png")
    hue, sat, val = hsv(tunic_img[..., :3])
    skin = (tunic_img[..., 3] > 0.5) & (hue > 8) & (hue < 45) & (sat > 0.2) & (val > 0.45)
    strap = (tunic_img[..., 3] > 0.5) & (val < 0.5)
    return ~skin & region(shape, slice(64, 162)), strap


def bare(
    n: int = 1,
    vest=None,
    legs=None,
    skin: float = 1.0,
    seed: int = 0,
    spots=None,
    vest_fur=None,
    arms_ochre: bool = False,
    torso_ochre: bool = False,
    ochre_strength: float = 0.75,
    lines=None,
) -> np.ndarray:
    """A bare-armed man on m_pants: a sleeveless hide `vest` of that colour (None: a bare chest), `spots`
    on it (a pale colour), a fur rim (`vest_fur` = dark, light) round its edges, ochre on the arms or the
    torso and arms, painted body `lines`, the leggings' colour, the skin's tone."""
    texels = body_map()
    pos, bone = texels.position, texels.bone
    shape = bone.shape
    rgba = pants_base(n, vest is not None, 50 + 10 * n + seed, vest, legs)
    img = load_vanilla("skeletal/gaul/pants_basic_01.png")
    skin_texels = skin_mask(img) & ~region(shape, HIP_WRAP_ROWS)
    if vest is not None:
        cut, _strap = vest_cut(shape)
        skin_texels &= ~cut
        if spots:
            rgba[..., :3] = spotted(rgba[..., :3], cut, 190 + seed, spots)
        if vest_fur:
            rim = texture_maps.grow(~cut, 4) & cut & region(shape, slice(64, 162))
            pelt = fur(shape, 200 + seed, *vest_fur)
            rgba[rim, :3] = pelt[rim]
    arms = np.isin(bone, ARM_BONES) & region(shape, *ARMS)
    torso = np.isin(bone, (1, 2, 3)) & region(shape, slice(64, 158)) & (pos[..., 1] > 2.45)
    if arms_ochre:
        rgba[..., :3] = ochre_stripes(rgba[..., :3], arms, 9, 70 + n + seed, 0.65)
    if torso_ochre:
        rgba[..., :3] = ochre_stripes(rgba[..., :3], torso | arms, 11, 90 + n + seed, ochre_strength)
    if lines is not None:
        rgba[..., :3] = body_lines(rgba[..., :3], skin_texels | region(shape, *PANTS_LEGS), texels, lines, 210 + seed)
    skin_tone(rgba, skin_texels, skin)
    return rgba


MINER_APRON = [(0.24, 0.17, 0.11), (0.2, 0.14, 0.1), (0.28, 0.2, 0.13)]
CHALK = np.array([0.8, 0.78, 0.73])


def miner(n: int, texels: texture_maps.TexelMap, dust: float = 1.0) -> np.ndarray:
    """The Flint miner: bare body and leggings whitened by the chalk and loam of the pits (thickest on the
    legs and forearms), a dark leather apron over the front from the chest to the knees."""
    rgba = pants_base(n, False, 150 + 10 * n)
    x, y, z = texels.position[..., 0], texels.position[..., 1], texels.position[..., 2]
    covered = texels.covered & (rgba[..., 3] > 0.5)
    blotch = noise(covered.shape, 160 + n, cells=(12, 30, 70))
    low = np.clip((1.9 - y) / 1.6, 0, 1)  # the legs, most dust at the feet
    amount = np.clip((0.3 + 0.45 * low) * dust, 0, 0.85) * np.clip(blotch * 1.4 - 0.15, 0, 1)
    amount[~covered] = 0
    rgba[..., :3] = (
        rgba[..., :3] * (1 - amount[..., None]) + CHALK * (0.85 + 0.2 * blotch[..., None]) * amount[..., None]
    )
    apron = texels.covered & (y > 1.25) & (y < 3.05) & (z < -0.03) & (np.abs(x) < 0.42)
    hide = hide_grain(
        np.zeros_like(rgba[..., :3]), np.ones(apron.shape, bool), MINER_APRON[n - 1], seed=170 + n, depth=0.25
    )
    rgba[apron, :3] = hide[apron]
    rgba[apron, 3] = 1.0
    return rgba


def smith(texels: texture_maps.TexelMap) -> np.ndarray:
    """The Smith of Pershin: bare arms and chest, the forearms and hands blackened with soot and charcoal, a long
    apron of dark, scorched leather from the chest to the knees, dark hide leggings (the apron: a hypothesis)."""
    rgba = bare(2, legs=(0.18, 0.13, 0.09), skin=0.85, seed=70)
    x, y, z = texels.position[..., 0], texels.position[..., 1], texels.position[..., 2]
    covered = texels.covered & (rgba[..., 3] > 0.5)
    arms = np.isin(texels.bone, ARM_BONES) & covered
    blotch = noise(covered.shape, 171, cells=(10, 26, 60))
    soot = arms * np.clip((2.9 - y) / 1.2, 0, 1) * np.clip(blotch * 1.5 - 0.2, 0, 0.8)
    rgba[..., :3] = rgba[..., :3] * (1 - soot[..., None]) + np.array(SOOT) * 0.6 * soot[..., None]
    apron = texels.covered & (y > 1.2) & (y < 3.1) & (z < -0.03) & (np.abs(x) < 0.44)
    hide = hide_grain(np.zeros_like(rgba[..., :3]), np.ones(apron.shape, bool), (0.16, 0.11, 0.07), seed=172, depth=0.3)
    scorch = noise(apron.shape, 173, cells=(6, 14)) > 0.62
    hide[scorch] *= 0.55
    rgba[apron, :3] = hide[apron]
    rgba[apron, 3] = 1.0
    return rgba


# --------------------------------------------------------------------------- dresses (f_dress)


def dress(
    cloth_colour,
    apron=None,
    spans=(),
    skin: float = 1.0,
    leather: bool = False,
    spiral: tuple[float, float] | None = None,
    copper=(),
    hem_fur=None,
    seed: int = 0,
) -> np.ndarray:
    """A woman's dress (the vanilla dress, dyed ochre, as undyed cloth or hide): an `apron` of hide of that
    colour tied over the front of the skirt (None: no apron), `spans` of woven or painted bands, a band of
    `spiral`s, `copper` plates, a fur strip at the hem, the skin's tone. The vanilla weave is coarse speckle,
    which reads as noise from afar: it is smoothed."""
    img = load_vanilla("skeletal/germ/dress_female_01_01.png")  # the other two are dyed differently
    hue, sat, val = hsv(img[..., :3])
    # The belt and pouch are dark and brown, the neckline skin is pale pink.
    cloth = ((img[..., 3] > 0.5) & (sat > 0.3) & (val > 0.3) & ~((hue > 8) & (hue < 35) & (val < 0.45))) | (
        img[..., 3] < 0.5
    )
    body, strip = cloth.copy(), cloth.copy()
    body[:64] = False
    strip[64:] = False
    rgb = tinted(img[..., :3], body, cloth_colour, contrast=0.45, smooth=2)
    rgb = tinted(rgb, strip, cloth_colour, contrast=0.35, smooth=2)  # the top strip holds sleeves and the lower skirt
    folds = noise(body.shape, 100 + seed, cells=(3, 6), stretch=(1, 4))
    rgb[cloth] *= (0.9 + 0.2 * folds[cloth])[:, None]
    if leather:
        rgb = hide_grain(rgb, cloth, cloth_colour, seed=105 + seed, depth=0.2)
    # Painted on the body (f_dress: front at -Z, 3.86 high): the vanilla's hard shadow under the breasts is
    # softened, and an apron of hide may be tied over the front of the skirt, a second value.
    texels = dress_map()
    y, z, x = texels.position[..., 1], texels.position[..., 2], texels.position[..., 0]
    chest = texels.covered & (y > 2.35) & (y < 2.95) & (z < 0.0) & cloth
    rgb[chest] = 0.45 * rgb[chest] + 0.55 * np.array(cloth_colour) * (0.85 + 0.15 * folds[chest])[:, None]
    hem = region(cloth.shape, *DRESS_HEM)
    rgb = bands(rgb, cloth & ~hem, texels, spans)
    if spiral:
        rgb = spirals(rgb, cloth & ~hem, texels, *spiral)
    if copper:
        rgb = copper_plates(rgb, cloth & ~hem, texels, copper, 220 + seed)
    if hem_fur:
        rgb = fur_hem(rgb, cloth & ~hem, texels, *hem_fur, seed=230 + seed)
    if apron is not None:
        front = texels.covered & (y > 1.05) & (y < 2.3) & (z < -0.02) & (np.abs(x) < 0.5) & cloth
        hide = hide_grain(np.zeros_like(rgb), np.ones(front.shape, bool), apron, seed=110 + seed, depth=0.22)
        rgb[front] = hide[front] * (0.85 + 0.25 * folds[front])[:, None]
    rgba = np.concatenate([rgb, img[..., 3:]], axis=-1)
    rgba[..., 3] = 1.0
    hem_band(rgba, DRESS_HEM)
    skin_tone(rgba, skin_mask(img) & ~cloth, skin)
    return rgba


# --------------------------------------------------------------------------- mantles


def fur(shape, seed: int, dark, light, spots: float = 0.0) -> np.ndarray:
    """A pelt: streaks along the hair (down the cape, the texture's rows), darker guard hairs."""
    streaks = noise(shape, seed, cells=(30, 70), stretch=(8, 1))
    patches = noise(shape, seed + 1, cells=(3, 6))
    t = np.clip(0.55 * patches + 0.45 * streaks, 0, 1)
    if spots:
        t = t * (1 - spots * (noise(shape, seed + 2, cells=(12, 20)) > 0.68))
    dark, light = np.array(dark), np.array(light)
    return dark + (light - dark) * t[..., None]


def cape(name: str, mesh: str, paint) -> None:
    model = pf.read_pmd(pf.vanilla(f"art/meshes/props/new/capes/{mesh}.dae"))
    texels = texture_maps.position_map(model, (256, 256))
    y = texels.position[..., 1]
    lo, hi = model.positions[:, 1].min(), model.positions[:, 1].max()
    height = np.where(texels.covered, (y - lo) / (hi - lo), 0.5)  # 0 at the hem, 1 at the collar
    rgba = paint(height, texels.covered)
    rgba[..., :3] = texture_maps.fill_gaps(rgba[..., :3], texels.covered)
    rgba[..., 3] = np.where(texture_maps.fill_gaps(rgba[..., 3], texels.covered) < 0.5, 0.0, 1.0)
    save(rgba, CAPES_OUT, name)


def with_edge(rgb, height, alpha_edge: float, seed: int = 300) -> np.ndarray:
    """RGBA from a pelt or hide, the hem band (below `alpha_edge` of the height) a player-coloured lining
    with folds."""
    rgba = np.concatenate([rgb, np.ones((*rgb.shape[:2], 1))], axis=-1)
    dyed(rgba, height < alpha_edge, seed)
    return rgba


def hide_mantle(colour, edge: float = 0.12, seed: int = 201, depth: float = 0.3):
    """A painter: a tanned hide, darker at the hem, its edge (below `edge` of the height) in the owner's colour."""

    def paint(height, covered):  # noqa: ARG001 (one signature for every painter)
        hide = hide_grain(np.zeros((*height.shape, 3)), np.ones(height.shape, bool), colour, seed, depth)
        hide *= (0.75 + 0.25 * np.clip(height * 3, 0, 1))[..., None]  # the hem darker
        return with_edge(hide, height, edge, seed=seed + 100)

    return paint


def fur_mantle(dark, light, edge: float = 0.24, seed: int = 210, spots: float = 0.0, collar=None):
    """A painter: a pelt with a lining in the owner's colour below `edge` of the height; with `collar` (dark,
    light), a collar of another fur over the shoulders, the part of a mantle seen from the front."""

    def paint(height, covered):  # noqa: ARG001 (one signature for every painter)
        rgba = with_edge(fur(height.shape, seed, dark, light, spots), height, edge, seed=seed + 92)
        if collar:
            top = height > 0.8
            rgba[top, :3] = fur(height.shape, seed + 5, *collar)[top]
            rgba[top, 3] = 1.0
        return rgba

    return paint


def painted_mantle(colour, seed: int = 260):
    """A painter (Cucuteni-Trypillia): a hide painted red-brown, a broad border of running spirals in dark
    paint above an edge in the owner's colour."""

    def paint(height, covered):
        hide = hide_grain(np.zeros((*height.shape, 3)), np.ones(height.shape, bool), colour, seed, 0.25)
        rgba = with_edge(hide, height, 0.1, seed=seed + 1)
        top = height > 0.8
        rgba[top, :3] = fur(height.shape, seed + 5, *PALE_FUR)[top]
        h, w = height.shape
        xx = np.mgrid[0:h, 0:w][1].astype(np.float64)
        for level in (0.17, 0.3):
            wave = level + 0.03 * np.sin(xx / w * 2 * np.pi * 7)
            band = covered & (np.abs(height - wave) < 0.018) & (rgba[..., 3] > 0.5)
            rgba[band, :3] = np.array((0.11, 0.07, 0.05))
        return rgba

    return paint


def hero_mantle(colour=(0.52, 0.4, 0.28), collar=((0.08, 0.06, 0.05), (0.36, 0.28, 0.2)), paint_bands=True, seed=230):
    """A painter: a hide whose lower half is dyed in the owner's colour (with folds, not a flat fill), a
    collar of dark fur and a hide edge; with `paint_bands`, a band of ochre and soot chevrons above the hem
    (the pottery's bands, a hypothesis)."""

    def paint(height, covered):
        hide = hide_grain(np.zeros((*height.shape, 3)), np.ones(height.shape, bool), colour, seed, 0.25)
        rgba = np.concatenate([hide, np.ones((*height.shape, 1))], axis=-1)
        dyed(rgba, height < 0.5, seed + 74)
        top = height > 0.86
        pelt = fur(height.shape, seed + 1, *collar)
        rgba[top, :3] = pelt[top]
        rgba[top, 3] = 1
        hem = height < 0.04
        rgba[hem, :3] = np.array((0.3, 0.21, 0.14))
        rgba[hem, 3] = 1
        if paint_bands:
            h, w = height.shape
            xx = np.mgrid[0:h, 0:w][1].astype(np.float64)
            for lo, c in ((0.1, (0.42, 0.12, 0.07)), (0.17, (0.12, 0.09, 0.07))):
                zig = lo + 0.025 * (2 * np.abs((xx / 18) % 1 - 0.5) * 2 - 1)
                band = covered & (np.abs(height - zig) < 0.012)
                rgba[band, :3] = np.array(c)
                rgba[band, 3] = 1
        return rgba

    return paint


# --------------------------------------------------------------------------- the looks of each civilisation
#
# Each table maps a texture name to the garment that paints it. Values (dark to light) and hues differ inside
# a class so that a row of one unit shows individuals at the game's distance; the class keeps its garment type
# and its range of values (pale linen tunics, mid hide vests on bare arms, hair-on pelts...). Clothing is a
# hypothesis for all three (docs/civs/*.md, section 14).

LINEN_CREAM, LINEN_GREY, BAST = (0.8, 0.75, 0.61), (0.56, 0.55, 0.5), (0.48, 0.37, 0.25)
OATMEAL, NETTLE, LINEN_PALE = (0.68, 0.61, 0.47), (0.39, 0.37, 0.3), (0.84, 0.81, 0.72)
DARK_HIDE, TAN_HIDE, RED_HIDE = (0.21, 0.15, 0.1), (0.55, 0.4, 0.25), (0.52, 0.22, 0.12)
OCHRE_RED = tuple(OCHRE)
SOOT = (0.16, 0.12, 0.09)

LBK = {
    # Adze-men, carriers, elders (long tunic): linen and bast, undyed, in six shades and bands.
    "lbk_tunic_01": lambda: tunic(LINEN_CREAM, 1),
    "lbk_tunic_02": lambda: tunic(LINEN_GREY, 2, skin=0.9),
    "lbk_tunic_03": lambda: tunic(BAST, 3, skin=1.05, legs=DARK_HIDE),
    "lbk_tunic_04": lambda: tunic(OATMEAL, 1, spans=[(2.55, 2.8, DARK_HIDE)], skin=0.85),
    "lbk_tunic_05": lambda: tunic(LINEN_PALE, 2, spans=[(1.68, 1.8, OCHRE_RED), (2.95, 3.12, OCHRE_RED)], skin=1.05),
    "lbk_tunic_06": lambda: tunic(NETTLE, 3, legs=TAN_HIDE),
    # The Disc-mace bearers: chevrons of ochre on the tunic.
    "lbk_tunic_ochre_01": lambda: tunic(LINEN_CREAM, 1, chevron=True, spans=[(1.6, 2.3, OCHRE_RED)]),
    "lbk_tunic_ochre_02": lambda: tunic(OATMEAL, 2, chevron=True, spans=[(1.6, 2.3, OCHRE_RED)], skin=0.9),
    "lbk_tunic_ochre_03": lambda: tunic(LINEN_PALE, 3, chevron=True, spans=[(1.6, 2.3, OCHRE_RED)], legs=DARK_HIDE),
    # The champions' and heroes' leather.
    "lbk_leather_01": lambda: tunic((0.42, 0.29, 0.18), 1, contrast=0.6, leather=True, dyed_hem=True),
    "lbk_leather_02": lambda: tunic((0.34, 0.24, 0.16), 2, contrast=0.6, leather=True, dyed_hem=True),
    "lbk_leather_03": lambda: tunic((0.46, 0.34, 0.22), 3, contrast=0.6, leather=True, dyed_hem=True),
    # Clubmen: goat and sheep skins with the hair on.
    "lbk_pelt_01": lambda: tunic((0.56, 0.5, 0.42), 1, 0.4, pelt=((0.2, 0.19, 0.18), (0.6, 0.58, 0.55))),
    "lbk_pelt_02": lambda: tunic((0.5, 0.43, 0.35), 2, 0.4, pelt=((0.12, 0.09, 0.07), (0.44, 0.33, 0.24))),
    "lbk_pelt_03": lambda: tunic((0.4, 0.4, 0.4), 3, 0.4, pelt=((0.05, 0.05, 0.05), (0.27, 0.25, 0.24)), seed=1),
    "lbk_pelt_04": lambda: tunic(
        (0.7, 0.7, 0.7), 1, 0.4, pelt=((0.42, 0.4, 0.37), (0.86, 0.83, 0.77)), patches=(0.36, 0.24, 0.15), seed=2
    ),
    "lbk_pelt_05": lambda: tunic((0.6, 0.5, 0.4), 2, 0.4, pelt=((0.28, 0.21, 0.14), (0.72, 0.6, 0.44)), seed=3),
    # Bowmen: sleeveless hide vests on bare arms, quiver strap across.
    "lbk_vest_01": lambda: bare(1, TAN_HIDE),
    "lbk_vest_02": lambda: bare(2, DARK_HIDE, skin=1.05),
    "lbk_vest_03": lambda: bare(3, RED_HIDE, skin=0.88, seed=1),
    "lbk_vest_04": lambda: bare(1, (0.6, 0.42, 0.25), spots=(0.9, 0.84, 0.72), seed=2, skin=0.95),
    "lbk_vest_05": lambda: bare(2, (0.42, 0.4, 0.36), vest_fur=((0.06, 0.05, 0.04), (0.3, 0.24, 0.18)), seed=3),
    "lbk_vest_06": lambda: bare(3, (0.76, 0.66, 0.5), legs=DARK_HIDE, skin=0.92, seed=4),
    "lbk_vest_ochre_01": lambda: bare(1, TAN_HIDE, arms_ochre=True),
    "lbk_vest_ochre_02": lambda: bare(2, DARK_HIDE, arms_ochre=True, skin=1.05),
    "lbk_vest_ochre_03": lambda: bare(3, (0.56, 0.4, 0.25), spots=(0.84, 0.76, 0.62), arms_ochre=True, seed=2),
    # Raider bowmen and the Raid leader: bare, painted.
    "lbk_raider_01": lambda: bare(1, torso_ochre=True, seed=30),
    "lbk_raider_02": lambda: bare(2, torso_ochre=True, skin=0.88, seed=40),
    "lbk_raider_03": lambda: bare(3, torso_ochre=True, skin=1.05, seed=50),
    # Women: linen, bast and nettle dresses, with or without a hide apron, some banded.
    "lbk_dress_01": lambda: dress(LINEN_CREAM, apron=(0.36, 0.25, 0.16), seed=1),
    "lbk_dress_02": lambda: dress(LINEN_GREY, apron=(0.3, 0.22, 0.15), seed=2, skin=0.92),
    "lbk_dress_03": lambda: dress(BAST, apron=(0.62, 0.52, 0.38), seed=3),
    "lbk_dress_04": lambda: dress(OATMEAL, spans=[(2.3, 2.5, OCHRE_RED)], seed=4, skin=1.05),
    "lbk_dress_05": lambda: dress(NETTLE, apron=(0.66, 0.6, 0.5), seed=5, skin=0.88),
    "lbk_dress_06": lambda: dress(LINEN_PALE, apron=(0.4, 0.29, 0.19), spans=[(1.15, 1.3, SOOT)], seed=6),
}
# The elite rank's collar of pale fleece, seen from the front and from above.
PALE_FUR = ((0.55, 0.52, 0.47), (0.95, 0.93, 0.88))
LBK_MANTLES = {
    # Advanced rank: a hide over the shoulders; elite: a long mantle of dark fur, a broad lining in the owner's colour.
    "lbk_cape_wolf": ("cape_hd_medium", fur_mantle((0.16, 0.15, 0.14), (0.62, 0.58, 0.52), 0.24, 210)),
    "lbk_cape_fur": ("cape_hd_medium", fur_mantle((0.13, 0.08, 0.05), (0.52, 0.36, 0.22), 0.24, 220, 0.35)),
    "lbk_cape_fur_02": ("cape_hd_medium", fur_mantle((0.14, 0.06, 0.03), (0.62, 0.34, 0.16), 0.24, 225)),
    "lbk_cape_hero": ("cape_hd_ragged", hero_mantle()),
    "lbk_cape_elder": ("cape_hd_medium", hide_mantle((0.42, 0.37, 0.3), 0.08, 240)),
    "lbk_cape_elder_02": ("cape_hd_medium", hide_mantle((0.36, 0.27, 0.19), 0.08, 241)),
    "lbk_cape_elder_f": ("f_cape_medium", hide_mantle((0.42, 0.37, 0.3), 0.08, 240)),
    "lbk_cape_elder_f_02": ("f_cape_medium", hide_mantle((0.5, 0.42, 0.32), 0.08, 242)),
}

# Cucuteni-Trypillia: undyed flax (paler and warmer than the Linear Pottery linen), red-brown dyed or painted
# cloth for the warriors (the red of the painted pottery and of the figurines' body lines, a hypothesis),
# copper plates sewn on, pottery spirals for champions and heroes.
FLAX, FLAX_OAT, FLAX_GREY = (0.82, 0.77, 0.65), (0.72, 0.64, 0.5), (0.66, 0.63, 0.56)
MADDER, MADDER_DARK, RED_BROWN = (0.54, 0.22, 0.13), (0.36, 0.15, 0.1), (0.46, 0.3, 0.2)
TRYP_RED = (0.6, 0.18, 0.1)

TRYP = {
    # Household Workers: flax, one in five with a red band, some with copper plates.
    "tryp_tunic_01": lambda: tunic(FLAX, 1, legs=(0.42, 0.3, 0.2)),
    "tryp_tunic_02": lambda: tunic(FLAX_OAT, 2, skin=0.9),
    "tryp_tunic_03": lambda: tunic(FLAX_GREY, 3, skin=1.05),
    "tryp_tunic_04": lambda: tunic(FLAX, 2, spans=[(1.66, 1.82, TRYP_RED), (2.98, 3.14, TRYP_RED)], skin=0.95),
    "tryp_tunic_05": lambda: tunic(FLAX_OAT, 3, copper=(2.75, 2.95), legs=(0.3, 0.21, 0.14)),
    "tryp_dress_01": lambda: dress(FLAX, apron=(0.5, 0.24, 0.15), seed=11),
    "tryp_dress_02": lambda: dress(FLAX_OAT, seed=12, spans=[(1.1, 1.26, TRYP_RED)], skin=0.92),
    "tryp_dress_03": lambda: dress(FLAX_GREY, apron=(0.34, 0.22, 0.15), seed=13),
    "tryp_dress_04": lambda: dress(FLAX, spans=[(2.3, 2.48, TRYP_RED)], copper=(2.9,), seed=14, skin=1.05),
    "tryp_dress_05": lambda: dress(RED_BROWN, apron=(0.76, 0.7, 0.58), seed=15, skin=0.9),
    # Axe-hammer Warriors: red-brown cloth, or flax under broad red bands.
    "tryp_warrior_01": lambda: tunic(MADDER, 1, contrast=0.55),
    "tryp_warrior_02": lambda: tunic(MADDER_DARK, 2, contrast=0.55, skin=1.05),
    "tryp_warrior_03": lambda: tunic(FLAX, 3, spans=[(2.4, 2.95, TRYP_RED), (1.62, 1.86, TRYP_RED)], skin=0.9),
    "tryp_warrior_04": lambda: tunic(RED_BROWN, 1, spans=[(2.2, 2.4, MADDER_DARK)], legs=(0.3, 0.21, 0.14)),
    # Elite Axe-hammer Warriors and Stone-mace Bearers: running spirals painted across the chest.
    "tryp_painted_01": lambda: tunic(FLAX, 1, spiral=(2.45, 2.9)),
    "tryp_painted_02": lambda: tunic(FLAX_OAT, 2, spiral=(2.45, 2.9), skin=0.9),
    "tryp_painted_03": lambda: tunic(MADDER, 3, spiral=(2.45, 2.9), legs=(0.3, 0.21, 0.14)),
    # Bowmen: bare arms lined with red paint, a sleeveless flax vest.
    "tryp_vest_01": lambda: bare(1, FLAX, lines=TRYP_RED, legs=(0.42, 0.3, 0.2)),
    "tryp_vest_02": lambda: bare(2, FLAX_OAT, lines=TRYP_RED, skin=0.9, seed=1),
    "tryp_vest_03": lambda: bare(3, MADDER, lines=SOOT, seed=2),
    "tryp_vest_04": lambda: bare(1, FLAX_GREY, lines=TRYP_RED, skin=1.05, seed=3),
    # Dart Throwers: bare, red lines from the ankles to the chest (the figurines), a hip wrap.
    "tryp_runner_01": lambda: bare(1, lines=TRYP_RED, seed=10),
    "tryp_runner_02": lambda: bare(2, lines=TRYP_RED, skin=0.88, seed=11),
    "tryp_runner_03": lambda: bare(3, lines=SOOT, skin=1.05, seed=12),
    # Spearmen, healers (long tunic): flax with a red hem, grey, oatmeal.
    "tryp_long_01": lambda: tunic(FLAX, 1, spans=[(1.4, 1.56, TRYP_RED)]),
    "tryp_long_02": lambda: tunic(FLAX_GREY, 2, skin=0.9),
    "tryp_long_03": lambda: tunic(FLAX_OAT, 3, spans=[(1.4, 1.56, MADDER_DARK)], skin=1.05),
    "tryp_long_04": lambda: tunic(RED_BROWN, 1, legs=(0.3, 0.21, 0.14)),
    # Copper-axe Bearers: dark red cloth with rows of copper plates.
    "tryp_copper_01": lambda: tunic(MADDER_DARK, 1, copper=(2.6, 2.8, 3.0, 1.55)),
    "tryp_copper_02": lambda: tunic(MADDER, 2, copper=(2.6, 2.8, 3.0, 1.55), skin=0.9),
    "tryp_copper_03": lambda: tunic(SOOT, 3, copper=(2.6, 2.8, 3.0, 1.55), skin=1.05),
    # Heroes: the Speaker in a long tunic painted with spirals at the chest and the hem, the Keeper of the House
    # Fire in a painted dress.
    "tryp_speaker": lambda: tunic(FLAX, 1, spiral=(2.45, 2.9), spans=[(1.36, 1.62, TRYP_RED)], copper=(3.0,)),
    "tryp_dress_keeper": lambda: dress(FLAX, spiral=(2.5, 2.9), spans=[(1.15, 1.35, TRYP_RED)], seed=16),
}
TRYP_MANTLES = {
    "tryp_cape_hero": ("cape_hd_ragged", hero_mantle((0.6, 0.24, 0.14), seed=270)),
    "tryp_cape_elder": ("cape_hd_medium", hide_mantle((0.6, 0.5, 0.38), 0.08, 275)),
    "tryp_cape_elder_f": ("f_cape_medium", hide_mantle((0.5, 0.24, 0.15), 0.08, 276)),
    "tryp_cape_hero_f": ("f_cape_medium", hero_mantle((0.6, 0.24, 0.14), seed=277)),
}

# Yamnaya: hide and fur only (no woven cloth), tans to near black, fur at the hems, red ochre.
BUFF, YAMN_TAN, YAMN_DARK = (0.64, 0.52, 0.36), (0.5, 0.37, 0.24), (0.3, 0.22, 0.15)
YAMN_GREY, OCHRED = (0.43, 0.38, 0.31), (0.5, 0.3, 0.2)
SHEEP = ((0.3, 0.25, 0.19), (0.8, 0.74, 0.62))
BROWN_FUR = ((0.1, 0.07, 0.05), (0.45, 0.33, 0.22))

YAMN = {
    # Herders: hide tunics and dresses, some with a fleece at the hem.
    "yamn_tunic_01": lambda: tunic(BUFF, 1, leather=True, legs=YAMN_DARK),
    "yamn_tunic_02": lambda: tunic(YAMN_TAN, 2, leather=True, skin=0.9),
    "yamn_tunic_03": lambda: tunic(YAMN_DARK, 3, leather=True, legs=YAMN_TAN, skin=1.05),
    "yamn_tunic_04": lambda: tunic(YAMN_GREY, 1, leather=True, hem_fur=(1.9, *SHEEP)),
    "yamn_tunic_05": lambda: tunic(OCHRED, 2, leather=True, legs=YAMN_DARK, skin=0.88),
    "yamn_dress_01": lambda: dress(BUFF, leather=True, apron=YAMN_DARK, seed=21),
    "yamn_dress_02": lambda: dress(YAMN_TAN, leather=True, seed=22, skin=0.92),
    "yamn_dress_03": lambda: dress(YAMN_DARK, leather=True, apron=BUFF, seed=23),
    "yamn_dress_04": lambda: dress(YAMN_GREY, leather=True, hem_fur=(1.35, *SHEEP), seed=24, skin=1.05),
    "yamn_dress_05": lambda: dress(OCHRED, leather=True, apron=(0.62, 0.5, 0.34), seed=25),
    # Archers: dark hide tunics with sleeves, fur at the hem: a dark, covered body, where the Dart throwers
    # are bare and ochred (both were bare-armed, and looked alike from the game's camera).
    "yamn_archer_01": lambda: tunic(YAMN_DARK, 1, leather=True, legs=YAMN_TAN, hem_fur=(1.9, *BROWN_FUR), seed=20),
    "yamn_archer_02": lambda: tunic((0.22, 0.16, 0.11), 2, leather=True, hem_fur=(1.9, *SHEEP), skin=0.9, seed=21),
    "yamn_archer_03": lambda: tunic((0.36, 0.26, 0.17), 3, leather=True, hem_fur=(1.9, *BROWN_FUR), skin=1.05, seed=22),
    "yamn_archer_04": lambda: tunic((0.36, 0.21, 0.14), 1, leather=True, legs=YAMN_DARK, seed=23),
    # Axe-hammer warriors: sheep and goat skins, hair on.
    "yamn_fur_01": lambda: tunic((0.6, 0.55, 0.45), 1, 0.4, pelt=SHEEP, seed=30),
    "yamn_fur_02": lambda: tunic((0.4, 0.33, 0.25), 2, 0.4, pelt=BROWN_FUR, seed=31),
    "yamn_fur_03": lambda: tunic((0.3, 0.3, 0.3), 3, 0.4, pelt=((0.04, 0.04, 0.04), (0.25, 0.24, 0.23)), seed=32),
    "yamn_fur_04": lambda: tunic(
        (0.6, 0.55, 0.45), 1, 0.4, pelt=SHEEP, patches=(0.12, 0.09, 0.07), seed=33, legs=YAMN_DARK
    ),
    # Staff herders, elders and champions (long coats): hide, fur at the hem.
    "yamn_coat_01": lambda: tunic(YAMN_TAN, 1, leather=True, hem_fur=(1.62, *BROWN_FUR)),
    "yamn_coat_02": lambda: tunic(YAMN_GREY, 2, leather=True, hem_fur=(1.62, *SHEEP), skin=0.9),
    "yamn_coat_03": lambda: tunic(BUFF, 3, leather=True, hem_fur=(1.62, *BROWN_FUR), skin=1.05),
    "yamn_coat_04": lambda: tunic(YAMN_DARK, 1, leather=True, hem_fur=(1.62, *SHEEP), dyed_hem=False, seed=4),
    # Dart throwers and Dagger bearers: bare chests smeared with ochre, hide leggings.
    "yamn_raider_01": lambda: bare(1, legs=YAMN_TAN, torso_ochre=True, seed=60),
    "yamn_raider_02": lambda: bare(2, legs=YAMN_DARK, torso_ochre=True, skin=0.88, seed=61),
    "yamn_raider_03": lambda: bare(3, legs=BUFF, torso_ochre=True, skin=1.05, seed=62),
    "yamn_runner_01": lambda: bare(1, legs=YAMN_TAN, arms_ochre=True, seed=63),
    "yamn_runner_02": lambda: bare(2, legs=YAMN_DARK, skin=0.9, seed=64),
    "yamn_runner_03": lambda: bare(3, legs=BUFF, arms_ochre=True, skin=1.05, seed=65),
    # Heroes, each from his grave (docs/civs/yamnaya.md, section 14): the Mace-bearer of Kutuluk in a hide coat
    # reddened with ochre, a dark fur hem; the Chief of Utyevka, the richest grave, in a pale fleece coat with an
    # ochre band; the Smith of Pershin bare-armed, sooty, in a leather apron.
    "yamn_kutuluk": lambda: tunic(
        (0.52, 0.2, 0.11),
        1,
        leather=True,
        hem_fur=(1.62, (0.05, 0.04, 0.04), (0.3, 0.26, 0.22)),
        legs=YAMN_DARK,
        seed=5,
    ),
    "yamn_utyevka": lambda: tunic(
        (0.82, 0.77, 0.66),
        2,
        0.4,
        pelt=((0.6, 0.55, 0.46), (0.93, 0.9, 0.82)),
        hem_fur=(1.62, (0.08, 0.06, 0.05), (0.36, 0.3, 0.24)),
        spans=[(2.5, 2.62, OCHRED)],
        legs=YAMN_DARK,
        seed=6,
    ),
}
YAMN_MANTLES = {
    "yamn_cape_wolf": ("cape_hd_medium", fur_mantle((0.16, 0.15, 0.14), (0.62, 0.58, 0.52), 0.24, 287)),
    "yamn_cape_hero": (
        "cape_hd_ragged",
        hero_mantle((0.5, 0.3, 0.2), ((0.05, 0.05, 0.05), (0.3, 0.28, 0.26)), False, 290),
    ),
    "yamn_cape_elder": ("cape_hd_medium", hide_mantle(OCHRED, 0.08, 292)),
    "yamn_cape_elder_f": ("f_cape_medium", hide_mantle((0.44, 0.27, 0.18), 0.08, 293)),
    "yamn_cape_hero_long": (
        "cape_hd_long",
        hero_mantle((0.5, 0.3, 0.2), ((0.6, 0.55, 0.46), (0.93, 0.9, 0.82)), False, 295),
    ),
    "yamn_cape_hero_short": (
        "cape_hd_cav",
        hero_mantle((0.3, 0.22, 0.15), ((0.05, 0.05, 0.05), (0.3, 0.28, 0.26)), False, 296),
    ),
    "yamn_cape_hero_f": (
        "f_cape_medium",
        hero_mantle((0.5, 0.3, 0.2), ((0.05, 0.05, 0.05), (0.3, 0.28, 0.26)), False, 294),
    ),
}


# Cardial: undyed plant fibre (lime bast, flax) cooler and greyer than the farmers' of the north, brown
# leather, goat skins with the hair on; strings of white Cardium-shell beads (a pale band at the chest); light to
# olive skin (docs/civs/cardial.md, section 14). The cloth is a hypothesis, the beads are attested.
CARD_BAST, CARD_GREY, CARD_FLAX = (0.6, 0.57, 0.49), (0.5, 0.49, 0.45), (0.68, 0.6, 0.47)
CARD_LEATHER, CARD_DARK, CARD_TAN = (0.42, 0.3, 0.2), (0.25, 0.19, 0.14), (0.56, 0.42, 0.28)
SHELL = (0.9, 0.87, 0.79)
BEADS = [(2.86, 2.93, SHELL)]  # a string of shell discs round the chest
GOAT = ((0.16, 0.12, 0.09), (0.56, 0.46, 0.36))

CARD = {
    # Household women: bast and flax dresses, a leather apron on some, a string of shell beads on others.
    "card_dress_01": lambda: dress(CARD_BAST, apron=CARD_LEATHER, seed=31, skin=0.92),
    "card_dress_02": lambda: dress(CARD_GREY, spans=[(2.42, 2.5, SHELL)], seed=32, skin=0.86),
    "card_dress_03": lambda: dress(CARD_FLAX, apron=CARD_DARK, seed=33, skin=0.95),
    "card_dress_04": lambda: dress(CARD_TAN, leather=True, spans=[(2.42, 2.5, SHELL)], seed=34, skin=0.88),
    "card_dress_05": lambda: dress(CARD_BAST, apron=(0.62, 0.52, 0.38), spans=[(1.12, 1.26, CARD_DARK)], seed=35),
    # Spear bearers, carriers, elders (long tunic): grey bast and flax, a shell string at the chest.
    "card_long_01": lambda: tunic(CARD_GREY, 1, spans=BEADS, legs=CARD_DARK, skin=0.9),
    "card_long_02": lambda: tunic(CARD_BAST, 2, skin=0.86),
    "card_long_03": lambda: tunic(CARD_FLAX, 3, spans=BEADS, skin=0.95, legs=CARD_LEATHER),
    "card_long_04": lambda: tunic((0.4, 0.38, 0.35), 1, spans=[(1.4, 1.52, SHELL)], skin=0.88),
    # Yew bowmen: bare arms, a sleeveless leather vest, leggings: dark and covered at the chest.
    "card_vest_01": lambda: bare(1, CARD_LEATHER, skin=0.9, seed=40),
    "card_vest_02": lambda: bare(2, CARD_DARK, legs=CARD_TAN, skin=0.86, seed=41),
    "card_vest_03": lambda: bare(3, CARD_TAN, legs=CARD_DARK, skin=0.95, seed=42),
    "card_vest_04": lambda: bare(1, (0.33, 0.26, 0.2), vest_fur=GOAT, skin=0.88, seed=43),
    # Javelin throwers: bare to the waist, a hip wrap, leather leggings.
    "card_runner_01": lambda: bare(1, legs=CARD_LEATHER, skin=0.88, seed=44),
    "card_runner_02": lambda: bare(2, legs=CARD_DARK, skin=0.84, seed=45),
    "card_runner_03": lambda: bare(3, legs=CARD_TAN, skin=0.94, seed=46),
    # Axe bearers: goat skins with the hair on, dark and brown.
    "card_goat_01": lambda: tunic((0.4, 0.33, 0.26), 1, 0.4, pelt=GOAT, seed=40, skin=0.9),
    "card_goat_02": lambda: tunic((0.3, 0.3, 0.3), 2, 0.4, pelt=((0.05, 0.05, 0.05), (0.3, 0.28, 0.26)), seed=41),
    "card_goat_03": lambda: tunic(
        (0.6, 0.55, 0.45), 3, 0.4, pelt=((0.42, 0.38, 0.32), (0.85, 0.82, 0.74)), patches=(0.2, 0.14, 0.1), seed=42
    ),
    # Champions and heroes: leather with a broad dyed hem; the Archer of La Draga with ochre on his arms.
    "card_leather_01": lambda: tunic(CARD_LEATHER, 1, contrast=0.6, leather=True, dyed_hem=True, spans=BEADS, skin=0.9),
    "card_leather_02": lambda: tunic(CARD_DARK, 2, contrast=0.6, leather=True, dyed_hem=True, spans=BEADS, skin=0.86),
    "card_archer_hero": lambda: bare(1, CARD_DARK, legs=CARD_LEATHER, arms_ochre=True, skin=0.9, seed=47),
    "card_dress_elder": lambda: dress(
        CARD_GREY, apron=CARD_DARK, spans=[(2.42, 2.5, SHELL), (1.1, 1.25, OCHRED)], seed=36
    ),
}
CARD_MANTLES = {
    # The Aurochs hunter: the black-brown hide of the wild bull, a pale stripe down the back (a hypothesis).
    "card_cape_aurochs": ("cape_hd_medium", fur_mantle((0.05, 0.03, 0.02), (0.24, 0.15, 0.09), 0.24, 307)),
    "card_cape_elder": ("cape_hd_medium", hide_mantle(CARD_GREY, 0.08, 308)),
    "card_cape_elder_f": ("f_cape_medium", hide_mantle((0.46, 0.36, 0.26), 0.08, 309)),
    "card_cape_hero": ("cape_hd_ragged", hero_mantle(CARD_LEATHER, GOAT, False, 310)),
    "card_cape_hero_f": ("f_cape_medium", hero_mantle(CARD_GREY, GOAT, False, 311)),
}


def skins(names: set[str] | None = None) -> None:
    for table in (LBK, TRYP, YAMN, CARD):
        for name, paint in table.items():
            if not names or name in names:
                save(paint(), OUT, name)
    texels = body_map()
    for n in (1, 2, 3):
        if not names or f"lbk_miner_0{n}" in names:
            save(miner(n, texels, (1.0, 0.75, 1.25)[n - 1]), OUT, f"lbk_miner_0{n}")
    if not names or "yamn_pershin" in names:
        save(smith(texels), OUT, "yamn_pershin")


def woven(colour, seed: int, fringe: float = 0.2, pattern=None):
    """A painter for a body mantle (Cucuteni-Trypillia): woven cloth, its edges (below `fringe` of the height)
    a fringe of threads in the owner's colour; `pattern(rgb, height, covered, texels)` paints on it."""

    def paint(height, covered, texels):
        shape = height.shape
        weave = noise(shape, seed, cells=(70, 120))
        folds = noise(shape, seed + 1, cells=(6, 16), stretch=(4, 1))
        rgb = np.array(colour) * (0.78 + 0.22 * np.clip(0.6 * folds + 0.4 * weave, 0, 1))[..., None]
        if pattern:
            rgb = pattern(rgb, height, covered, texels)
        rgba = np.concatenate([rgb, np.ones((*shape, 1))], axis=-1)
        xx = np.mgrid[0 : shape[0], 0 : shape[1]][1]
        threads = (xx % 3 != 0) | (height < fringe * 0.5)
        dyed(rgba, (height < fringe) & threads, seed + 2)
        return rgba

    return paint


def zigzag_bands(rgb, height, covered, texels):
    """Two dark zigzag lines along the edges and a red one between them (the pottery's bands)."""
    theta = around(texels)
    y = texels.position[..., 1]
    out = rgb.copy()
    along = theta * 6 + y * 9
    tooth = 2 * np.abs((along / (2 * np.pi)) % 1 - 0.5)
    for level, colour, width in ((0.32, (0.13, 0.08, 0.06), 0.05), (0.5, (0.56, 0.17, 0.1), 0.07)):
        line = covered & (np.abs(height - (level + 0.1 * tooth)) < width)
        out[line] = np.array(colour)
    return out


def shawl_spirals(rgb, height, covered, texels):
    """A band of running spirals across the shoulders, zigzags along the edges."""
    out = spirals(rgb, covered, texels, 3.28, 3.56)
    return zigzag_bands(out, height, covered, texels)


def laced_front(painter, colour=(0.2, 0.14, 0.09)):
    """A painter's mantle laced down the front (Cardial): a cord through pairs of holes."""

    def paint(height, covered, texels):
        rgba = painter(height, covered)
        theta = around(texels)
        y = texels.position[..., 1]
        cord = covered & (np.abs(theta) < 0.05) & (y < 3.3)
        holes = covered & (np.abs(np.abs(theta) - 0.09) < 0.03) & ((y * 9) % 1 < 0.35) & (y < 3.3)
        rgba[cord | holes, :3] = np.array(colour)
        rgba[cord | holes, 3] = 1.0
        return rgba

    return paint


def on_body(painter):
    """A cape painter (height, covered) used on a body mantle."""
    return lambda height, covered, texels: painter(height, covered)  # noqa: ARG005


# The ranks' mantles, worn on the body (tools/build_mantles.py): name -> (shape, painter). Advanced rank a short
# one, elite a long one, by culture (docs/research/*.md, "Outer garments"): Linear Pottery a hide or fleece
# wrap, and a long fur wrap; Cucuteni-Trypillia a woven strip over one shoulder, and a broad shawl over both
# (what the figurines show); Yamnaya a hair-on hide, and a long open fur wrap; the Cardial a goat hide over one
# shoulder, and a goat-skin mantle laced down the front.
BODY_MANTLES = {
    "lbk_mantle_wrap_01": ("wrap", on_body(hide_mantle((0.5, 0.36, 0.23)))),
    "lbk_mantle_wrap_02": ("wrap", on_body(hide_mantle((0.3, 0.21, 0.14), seed=202))),
    "lbk_mantle_wrap_03": ("wrap", on_body(fur_mantle(*((0.3, 0.27, 0.22), (0.78, 0.74, 0.64)), 0.16, 203))),
    "lbk_mantle_long_01": (
        "long",
        on_body(fur_mantle((0.07, 0.05, 0.04), (0.36, 0.26, 0.18), 0.22, 240, collar=PALE_FUR)),
    ),
    "lbk_mantle_long_02": (
        "long",
        on_body(fur_mantle((0.05, 0.05, 0.05), (0.33, 0.31, 0.29), 0.22, 245, collar=PALE_FUR)),
    ),
    "tryp_mantle_sash_01": ("sash", woven(FLAX, 250, pattern=zigzag_bands)),
    "tryp_mantle_sash_02": ("sash", woven(MADDER, 251, pattern=zigzag_bands)),
    "tryp_mantle_sash_03": ("sash", woven(FLAX_OAT, 252, pattern=zigzag_bands)),
    "tryp_mantle_shawl_01": ("shawl", woven(FLAX, 260, 0.16, shawl_spirals)),
    "tryp_mantle_shawl_02": ("shawl", woven(RED_BROWN, 265, 0.16, shawl_spirals)),
    "yamn_mantle_wrap_01": ("wrap", on_body(fur_mantle(*SHEEP, 0.16, 280))),
    "yamn_mantle_wrap_02": ("wrap", on_body(fur_mantle(*BROWN_FUR, 0.16, 281))),
    "yamn_mantle_wrap_03": ("wrap", on_body(hide_mantle(OCHRED, seed=282))),
    "yamn_mantle_long_01": (
        "steppe",
        on_body(fur_mantle((0.04, 0.04, 0.04), (0.3, 0.28, 0.26), 0.22, 285, collar=PALE_FUR)),
    ),
    "yamn_mantle_long_02": (
        "steppe",
        on_body(fur_mantle((0.1, 0.05, 0.03), (0.5, 0.24, 0.12), 0.22, 286, collar=PALE_FUR)),
    ),
    "card_mantle_wrap_01": ("shoulder", on_body(hide_mantle(CARD_LEATHER, seed=300))),
    "card_mantle_wrap_02": ("shoulder", on_body(fur_mantle(*GOAT, 0.16, 301))),
    "card_mantle_wrap_03": ("shoulder", on_body(hide_mantle(CARD_TAN, seed=302))),
    "card_mantle_long_01": ("laced", laced_front(fur_mantle(*GOAT, 0.2, 305, collar=PALE_FUR))),
    "card_mantle_long_02": ("laced", laced_front(hide_mantle(CARD_LEATHER, 0.14, 306))),
}


def body_mantles(names: set[str], models: dict, shapes: dict, height) -> None:
    """Paint the body mantles' textures on their own meshes (tools/build_mantles.py passes them and the
    height function: 0 at an edge, rising inside; the top fifth is kept for the collar of the neck)."""
    for name, (shape, paint) in BODY_MANTLES.items():
        if names and name not in names and shape not in names:
            continue
        texels = texture_maps.position_map(models[shape], (256, 256))
        p = texels.position
        edge = height(p, shapes[shape])
        neck = np.clip((p[..., 1] - 3.42) / 0.2, 0, 1)
        h = np.where((neck > 0) & (edge > 0.3), 0.8 + 0.2 * neck, 0.79 * edge)
        h = np.where(texels.covered, h, 0.5)
        rgba = paint(h, texels.covered, texels)
        rgba[..., :3] = texture_maps.fill_gaps(rgba[..., :3], texels.covered)
        rgba[..., 3] = np.where(texture_maps.fill_gaps(rgba[..., 3], texels.covered) < 0.5, 0.0, 1.0)
        save(rgba, CAPES_OUT, name)


def mantles(names: set[str] | None = None) -> None:
    for table in (LBK_MANTLES, TRYP_MANTLES, YAMN_MANTLES, CARD_MANTLES):
        for name, (mesh, paint) in table.items():
            if not names or name in names:
                cape(name, mesh, paint)


# --------------------------------------------------------------------------- faces


def ochre_mask() -> np.ndarray:
    """Where the face paint goes: three short strokes of ochre down the cheek, under the eye, on skin
    only (alpha 1 of the vanilla face; alpha 0 is the hair). Bands across the brow and the eyes read
    as a white mask between red stripes."""
    face = load_vanilla("props/head/celt_a.dds")
    h, w = face.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    rows, cols = yy / h, xx / w
    mask = np.zeros((h, w))
    for k, c in enumerate((0.13, 0.22, 0.31)):
        top, bottom = 0.44 + 0.02 * k, 0.6 - 0.02 * abs(k - 1)
        centre = c - 0.05 * (rows - top) / (bottom - top)  # slanting a little towards the mouth
        on = (rows > top) & (rows < bottom) & (np.abs(cols - centre) < 0.022)
        mask = np.maximum(mask, on.astype(np.float64))
    mask *= face[..., 3] > 0.5
    padded = np.pad(mask, 1, mode="edge")  # soften the edges: one 3x3 box blur
    mask = sum(padded[i : i + h, j : j + w] for i in range(3) for j in range(3)) / 9
    return np.clip(mask * 1.5, 0, 1)


def ochre_face(face: str, mask: np.ndarray) -> None:
    img = load_vanilla(f"props/head/{face}.dds")
    if img.shape[:2] != mask.shape:
        resized = Image.fromarray((mask * 255).astype(np.uint8)).resize(img.shape[1::-1], Image.Resampling.BILINEAR)
        mask = np.asarray(resized, dtype=np.float64) / 255
    lum = luminance(img[..., :3])[..., None]
    paint = np.clip(OCHRE[None, None, :] * (0.7 + 0.6 * lum), 0, 1)
    opacity = 0.75 * mask[..., None]
    rgb = img[..., :3] * (1 - opacity) + paint * opacity
    save(np.concatenate([rgb, img[..., 3:]], axis=-1), FACES_OUT, f"ochre_{face}")


def main() -> None:
    names = set(sys.argv[1:])
    skins(names)
    mantles(names)
    if not names:
        mask = ochre_mask()
        for face in OCHRE_FACES:
            ochre_face(face, mask)


if __name__ == "__main__":
    main()
