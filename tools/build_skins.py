#!/usr/bin/env python3
"""Repaint 0 A.D.'s skeletal clothing and face textures for the Linear Pottery people.

    tools/build_skins.py      # writes mod/art/textures/skins/skeletal/neolithic/*.png, props/head/neolithic/*.png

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

Mantles (units/neolithic/lbk/capes/*, vanilla's skinned capes re-skinned):

| skin | cape mesh | look |
|---|---|---|
| lbk_cape_wrap | cape_hd_cav | tanned hide over the shoulders and back, player-coloured edge (ranks) |
| lbk_cape_wolf | cape_hd_medium | grey wolf skin, wide player-coloured lining (Veteran) |
| lbk_cape_fur | cape_hd_medium | brown fur, wide player-coloured lining (Disc-mace bearer) |
| lbk_cape_hero | cape_hd_ragged | hide, its lower half dyed in the owner's colour, ochre chevrons, fur collar |
| lbk_cape_elder(_f) | cape_hd_medium, f_cape_medium | old grey hide, player-coloured edge |

Faces with red ochre (props/head/neolithic/ochre_<face>.png): the vanilla face
with three short strokes of dark iron-oxide red down each cheek. Ochre is attested in LBK graves; on the
living it is a hypothesis (docs/civs/linear-pottery.md, section 14).
"""

import io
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


def dress_map() -> texture_maps.TexelMap:
    """Where the dress layout's texels lie on the woman's body (f_dress)."""
    model = pf.read_pmd(pf.vanilla("art/meshes/skeletal/new/f_dress.dae"))
    return texture_maps.position_map(model, (256, 256))


def body_map() -> texture_maps.TexelMap:
    """Where the male layout's texels lie on the body (m_pants: the bare body, every texel skin or cloth)."""
    model = pf.read_pmd(pf.vanilla("art/meshes/skeletal/new/m_pants.dae"))
    return texture_maps.position_map(model, (256, 256))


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


# --------------------------------------------------------------------------- tunics


def tunic_base(n: int, cloth_colour, contrast: float = 0.5, leather: bool = False) -> np.ndarray:
    """The man's tunic: the vanilla cloth (a grey, player-coloured area) becomes linen or leather."""
    img = load_vanilla(f"skeletal/germ/tunic_legwraps_01_0{n}.png")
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
    rgb = tinted(rgb, strap, tuple(np.array(LEATHER[n - 1]) * 0.8), contrast=0.4, smooth=1)
    # Top strip: hide leggings, bast or hide bindings round the shins, soft hide shoes.
    rgb = hide_grain(rgb, region(cloth.shape, *LEGGINGS), LEATHER[n - 1], seed=10 + n)
    rgb = bindings(rgb, tuple(np.array(LEATHER[n - 1]) * 1.25), seed=20 + n)
    rgb = hide_grain(rgb, region(cloth.shape, *SHOES), tuple(np.array(LEATHER[n - 1]) * 0.7), seed=30 + n)
    rgb = cord_belt(rgb, BELT_ROWS, img[..., 3], tuple(np.array(LEATHER[n - 1]) * 0.85))
    rgba = np.concatenate([rgb, np.ones_like(img[..., :1])], axis=-1)
    hem_band(rgba, TUNIC_HEM)
    if leather:
        # The champions' leather tunic: a broad dyed hem and a sash, colour mass for the battle.
        dyed(rgba, region(cloth.shape, LEATHER_HEM_ROWS), 60 + n)
        dyed(rgba, region(cloth.shape, SASH_ROWS), 64 + n)
    return rgba


def tunics() -> None:
    for n in (1, 2, 3):
        linen = tunic_base(n, LINEN[n - 1])
        save(linen, OUT, f"lbk_tunic_0{n}")
        painted = linen.copy()
        painted[..., :3] = chevrons(painted[..., :3], (96, 128))
        save(painted, OUT, f"lbk_tunic_ochre_0{n}")
        save(tunic_base(n, TUNIC_LEATHER[n - 1], contrast=0.6, leather=True), OUT, f"lbk_leather_0{n}")
        save(pelt_tunic(n), OUT, f"lbk_pelt_0{n}")


# Goat or sheep skins worn with the hair on (a hypothesis, as all clothing): grey-brown, between the pale
# linen of the Adze-men and the brown leather of the champions in value.
PELT = [
    ((0.2, 0.17, 0.14), (0.56, 0.5, 0.42)),
    ((0.17, 0.14, 0.11), (0.5, 0.43, 0.35)),
    ((0.22, 0.2, 0.18), (0.6, 0.56, 0.5)),
]


def pelt_tunic(n: int) -> np.ndarray:
    """The Clubman's tunic: the vanilla tunic's cloth turned into a skin with its hair on (streaks down the
    body, darker patches), the hem band in the owner's colour as on the linen tunics."""
    rgba = tunic_base(n, PELT[n - 1][1], contrast=0.4)
    img = load_vanilla(f"skeletal/germ/tunic_legwraps_01_0{n}.png")
    cloth = img[..., 3] < 0.5
    hair = fur(cloth.shape, 140 + n, *PELT[n - 1])
    hem = region(cloth.shape, *TUNIC_HEM)
    mask = cloth & ~hem
    rgba[mask, :3] = hair[mask] * (0.8 + 0.25 * luminance(rgba[..., :3])[mask])[:, None]
    return rgba


# --------------------------------------------------------------------------- bare-armed bodies (m_pants)


def pants_base(n: int, vest: bool, seed: int) -> np.ndarray:
    """Bare skin above the waist (vanilla's Gaul), hide leggings and loincloth below, a sash in the
    owner's colour where the Gaul wears a cord belt. With `vest`, a sleeveless hide vest on the torso,
    cut like the tunic (its neck opening and armholes)."""
    img = load_vanilla("skeletal/gaul/pants_basic_01.png")
    rgb = img[..., :3].copy()
    shape = rgb.shape[:2]
    leather = LEATHER[n - 1]
    rgb = hide_grain(rgb, region(shape, *PANTS_LEGS), leather, seed=seed)
    rgb = hide_grain(rgb, region(shape, *PANTS_FEET), tuple(np.array(leather) * 0.7), seed=seed + 1)
    rgb = hide_grain(rgb, region(shape, slice(176, 256)), tuple(np.array(leather) * 0.85), seed=seed + 2)
    if vest:
        tunic = load_vanilla("skeletal/germ/tunic_legwraps_01_01.png")
        hue, sat, val = hsv(tunic[..., :3])
        skin = (tunic[..., 3] > 0.5) & (hue > 8) & (hue < 45) & (sat > 0.2) & (val > 0.45)
        strap = (tunic[..., 3] > 0.5) & (val < 0.5)
        cut = ~skin & region(shape, slice(64, 162))
        rgb = hide_grain(rgb, cut, tuple(np.array(leather) * 1.15), seed=seed + 3, depth=0.25)
        rgb[strap & cut] *= 0.62  # the quiver strap across the chest
        # A darker, rolled edge round the neck and armholes.
        edge = texture_maps.grow(~cut, 2) & cut & region(shape, slice(64, 140))
        rgb[edge] *= 0.6
    rgba = np.concatenate([rgb, np.ones_like(img[..., :1])], axis=-1)
    # A broad hip wrap in the owner's colour, from the waist to mid-thigh: a sash alone is too thin to tell
    # the sides apart in a battle.
    dyed(rgba, region(shape, HIP_WRAP_ROWS), seed + 4)
    return rgba


def bare_bodies() -> None:
    texels = body_map()
    pos, bone = texels.position, texels.bone
    arms = np.isin(bone, (4, 5, 6, 19, 20, 21)) & region(bone.shape, *ARMS)
    torso = np.isin(bone, (1, 2, 3)) & region(bone.shape, slice(64, 158)) & (pos[..., 1] > 2.45)
    for n in (1, 2, 3):
        vest = pants_base(n, True, 50 + 10 * n)
        save(vest, OUT, f"lbk_vest_0{n}")
        painted = vest.copy()
        painted[..., :3] = ochre_stripes(painted[..., :3], arms, 9, 70 + n, 0.65)
        save(painted, OUT, f"lbk_vest_ochre_0{n}")
        raider = pants_base(n, False, 80 + 10 * n)
        raider[..., :3] = ochre_stripes(raider[..., :3], torso | arms, 11, 90 + n, 0.75)
        save(raider, OUT, f"lbk_raider_0{n}")
        save(miner(n, texels), OUT, f"lbk_miner_0{n}")


MINER_APRON = [(0.24, 0.17, 0.11), (0.2, 0.14, 0.1), (0.28, 0.2, 0.13)]
CHALK = np.array([0.8, 0.78, 0.73])


def miner(n: int, texels: texture_maps.TexelMap) -> np.ndarray:
    """The Flint miner: bare body and leggings whitened by the chalk and loam of the pits (thickest on the
    legs and forearms), a dark leather apron over the front from the chest to the knees."""
    rgba = pants_base(n, False, 150 + 10 * n)
    x, y, z = texels.position[..., 0], texels.position[..., 1], texels.position[..., 2]
    covered = texels.covered & (rgba[..., 3] > 0.5)
    blotch = noise(covered.shape, 160 + n, cells=(12, 30, 70))
    low = np.clip((1.9 - y) / 1.6, 0, 1)  # the legs, most dust at the feet
    amount = np.clip(0.3 + 0.45 * low, 0, 0.75) * np.clip(blotch * 1.4 - 0.15, 0, 1)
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


# --------------------------------------------------------------------------- dresses


def dress(n: int) -> None:
    """Woman's dress: the vanilla dress is dyed ochre; it becomes undyed linen, the belt and pouch stay hide.
    The vanilla weave is coarse speckle, which reads as noise from afar: it is smoothed."""
    img = load_vanilla("skeletal/germ/dress_female_01_01.png")  # the other two are dyed differently
    hue, sat, val = hsv(img[..., :3])
    # The belt and pouch are dark and brown, the neckline skin is pale pink.
    cloth = ((img[..., 3] > 0.5) & (sat > 0.3) & (val > 0.3) & ~((hue > 8) & (hue < 35) & (val < 0.45))) | (
        img[..., 3] < 0.5
    )
    body, strip = cloth.copy(), cloth.copy()
    body[:64] = False
    strip[64:] = False
    rgb = tinted(img[..., :3], body, LINEN[n - 1], contrast=0.45, smooth=2)
    rgb = tinted(rgb, strip, LINEN[n - 1], contrast=0.35, smooth=2)  # the top strip holds sleeves and the lower skirt
    folds = noise(body.shape, 100 + n, cells=(3, 6), stretch=(1, 4))
    rgb[cloth] *= (0.9 + 0.2 * folds[cloth])[:, None]
    # Painted on the body (f_dress: front at -Z, 3.86 high): the vanilla's hard shadow under the breasts is
    # softened, and a darker apron of hide is tied over the front of the skirt, so that the palest figure of
    # the set gets a second value.
    texels = dress_map()
    y, z, x = texels.position[..., 1], texels.position[..., 2], texels.position[..., 0]
    chest = texels.covered & (y > 2.35) & (y < 2.95) & (z < 0.0) & cloth
    rgb[chest] = 0.45 * rgb[chest] + 0.55 * np.array(LINEN[n - 1]) * (0.85 + 0.15 * folds[chest])[:, None]
    apron = texels.covered & (y > 1.05) & (y < 2.3) & (z < -0.02) & (np.abs(x) < 0.5) & cloth
    hide = hide_grain(np.zeros_like(rgb), np.ones(apron.shape, bool), APRON[n - 1], seed=110 + n, depth=0.22)
    rgb[apron] = hide[apron] * (0.85 + 0.25 * folds[apron])[:, None]
    rgba = np.concatenate([rgb, img[..., 3:]], axis=-1)
    rgba[..., 3] = 1.0
    hem_band(rgba, DRESS_HEM)
    save(rgba, OUT, f"lbk_dress_0{n}")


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


def mantles() -> None:
    def wrap(height, covered):  # noqa: ARG001 (one signature for every painter)
        hide = hide_grain(np.zeros((*height.shape, 3)), np.ones(height.shape, bool), (0.46, 0.33, 0.21), 201, 0.3)
        hide *= (0.75 + 0.25 * np.clip(height * 3, 0, 1))[..., None]  # the hem darker
        return with_edge(hide, height, 0.12, seed=301)  # a dyed edge: the ranks' colour seen from behind

    def wolf(height, covered):  # noqa: ARG001 (one signature for every painter)
        rgb = fur(height.shape, 210, (0.16, 0.15, 0.14), (0.62, 0.58, 0.52))
        return with_edge(rgb, height, 0.24, seed=302)  # a wide lining: the champions' colour mass

    def brown(height, covered):  # noqa: ARG001 (one signature for every painter)
        rgb = fur(height.shape, 220, (0.13, 0.08, 0.05), (0.52, 0.36, 0.22), spots=0.35)
        return with_edge(rgb, height, 0.24, seed=303)

    def hero(height, covered):
        # A hide painted in the owner's colour (alpha 0), with a collar of dark fur and a hide edge.
        # The lower part dyed (with folds, not a flat fill), the upper part the hide's own colour.
        hide = hide_grain(np.zeros((*height.shape, 3)), np.ones(height.shape, bool), (0.52, 0.4, 0.28), 230, 0.25)
        rgba = np.concatenate([hide, np.ones((*height.shape, 1))], axis=-1)
        dyed(rgba, height < 0.5, 304)
        collar = height > 0.86
        pelt = fur(height.shape, 231, (0.08, 0.06, 0.05), (0.36, 0.28, 0.2))
        rgba[collar, :3] = pelt[collar]
        rgba[collar, 3] = 1
        hem = height < 0.04
        rgba[hem, :3] = np.array((0.3, 0.21, 0.14))
        rgba[hem, 3] = 1
        # A band of chevrons painted in ochre and soot above the hem (the pottery's bands, a hypothesis).
        h, w = height.shape
        xx = np.mgrid[0:h, 0:w][1].astype(np.float64)
        for lo, colour in ((0.1, (0.42, 0.12, 0.07)), (0.17, (0.12, 0.09, 0.07))):
            zig = lo + 0.025 * (2 * np.abs((xx / 18) % 1 - 0.5) * 2 - 1)
            band = covered & (np.abs(height - zig) < 0.012)
            rgba[band, :3] = np.array(colour)
            rgba[band, 3] = 1
        return rgba

    def elder(height, covered):  # noqa: ARG001 (one signature for every painter)
        hide = hide_grain(np.zeros((*height.shape, 3)), np.ones(height.shape, bool), (0.42, 0.37, 0.3), 240, 0.3)
        return with_edge(hide, height, 0.08, seed=305)

    cape("lbk_cape_wrap", "cape_hd_cav", wrap)
    cape("lbk_cape_wolf", "cape_hd_medium", wolf)
    cape("lbk_cape_fur", "cape_hd_medium", brown)
    cape("lbk_cape_hero", "cape_hd_ragged", hero)
    cape("lbk_cape_elder", "cape_hd_medium", elder)
    cape("lbk_cape_elder_f", "f_cape_medium", elder)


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
    tunics()
    bare_bodies()
    for n in (1, 2, 3):
        dress(n)
    mantles()
    mask = ochre_mask()
    for face in OCHRE_FACES:
        ochre_face(face, mask)


if __name__ == "__main__":
    main()
