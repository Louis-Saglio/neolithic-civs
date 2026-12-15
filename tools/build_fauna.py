#!/usr/bin/env python3
"""Make the Linear Pottery animals: the herd dog and the small, dark livestock of the first farmers.

    tools/build_fauna.py      # writes mod/art/actors/fauna/neolithic, meshes, animations and textures

0 A.D.'s animals are modern breeds: a black-and-white Holstein cow, a pink
pig, a war mastiff. Every animal here is a vanilla one
*scaled and recoloured*: the engine loads `.pmd` meshes and `.psa`
animations directly when no `.dae` exists, so a smaller animal is the vanilla
mesh with every vertex, bone and prop point multiplied by a factor, and its
animations with every bone translation multiplied by the same factor
(tools/pyrogenesis_files.py). Rotations stay, so every animation still fits.
A walk or run animation covers less ground per cycle on a smaller body: its
`speed` attribute (playback per unit of ground speed) is divided by the factor.
Coats are vanilla textures recoloured by luminance: each texel keeps its light
and dark, mapped onto a dark-to-light ramp of the new coat.

| actor (fauna/neolithic/) | from | scale | look |
|---|---|---|---|
| herd_dog | wolfhound (0 A.D.'s dog) | 0.7 | medium dog (about 50 cm at the withers), ginger, black-and-tan or brown |
| pack_dog | wolfhound | 0.85 | larger hunting dog, wolf-grey, grizzled or sandy, broad collar in the owner's colour |
| cow | cattle_female_a (horned) | 0.92 | fawn, red-brown or near-black, no Holstein patches |
| pig | pig | 1.0 | dark, bristly, boar-coloured, not pink, a dark crest along the back |
| goat | goat, goat_male | 0.82 | 0 A.D.'s coats (grey, brown, black, white), nannies and bearded billies |

The dogs sit and lie down when idle (their own skeleton and animations); the
herd dog has a thin player-coloured cord at the neck, the pack dog a broad
collar, so that the two read apart beside their size and coats. Cows have darker legs and
fore-quarters, a pale muzzle and back line, pale horns with dark tips.

Coat markings are painted by where each texel lies on the body (tools/texture_maps.py:
the bind-pose position of every texel, from the mesh's triangles): legs, fore-quarters,
muzzle, horns, the line of the back.

Sizes and coats are hypotheses (no withers heights or coat colours in the
dossier): domestic animals of the early Neolithic were smaller than their wild
ancestors, and pigs looked closer to wild boar than modern pigs do.

The sources are read from the installed game (public.zip); only the derived
files are written (CC-BY-SA 3.0, like 0 A.D.'s art).
"""

import io
import zipfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pyrogenesis_files as pf
import texture_maps
from PIL import Image


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
GAME_ZIP = pf.GAME_ZIP


@dataclass
class Anim:
    file: str  # under art/animation, without extension
    name: str
    speed: int
    id: str | None = None
    movement: bool = False  # Walk / Run: speed follows the scale


@dataclass
class Coat:
    name: str
    source: str  # under art/textures/skins
    dark: tuple[float, float, float] | None = None  # None: the vanilla texture as is
    light: tuple[float, float, float] | None = None
    gamma: float = 1.0
    frequency: int = 1


@dataclass
class Species:
    name: str
    meshes: dict[str, str]  # variant name -> vanilla mesh under art/meshes (no extension)
    scale: float
    animations: list[Anim]
    coats: list[Coat]
    material: str = "no_trans_norm_spec.xml"
    death: list[Anim] = field(default_factory=list)  # in the death variant (with the blood pool)
    feeding: list[Anim] = field(default_factory=list)
    dead_texture: str | None = None
    keep_alpha: bool = True  # keep the vanilla alpha (player colour where vanilla has it)
    collar: float = 0.0  # half width (mesh units) of a player-coloured band round the neck; 0: none
    markings: Callable[[texture_maps.TexelMap, np.ndarray], np.ndarray] | None = None  # (texels, rgb) -> rgb


def read_texture(path: str) -> np.ndarray:
    with zipfile.ZipFile(GAME_ZIP) as z:
        data = z.read(f"art/textures/skins/{path}.cached.dds")
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"), dtype=np.float64) / 255.0


def recolour(rgba: np.ndarray, coat: Coat) -> np.ndarray:
    """Map every texel's luminance (normalised by the texture's own range) onto the coat's ramp."""
    rgb = rgba[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    lo, hi = np.percentile(lum[rgba[..., 3] > 0.05], [2, 98])
    t = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1) ** coat.gamma
    dark, light = np.array(coat.dark), np.array(coat.light)
    out = rgba.copy()
    out[..., :3] = dark + (light - dark) * t[..., None]
    return out


def save_png(rgba: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(path, optimize=True)


def collar_mask(model: pf.Model, texels: texture_maps.TexelMap, half_width: float) -> np.ndarray:
    """Texels of a thin band round the neck, just behind the head (the head is the end of the body
    that carries the highest point, the ears)."""
    pos = model.positions
    head_z = pos[np.argmax(pos[:, 1]), 2]
    tail_z = pos[:, 2].max() if head_z < 0 else pos[:, 2].min()
    neck_z = head_z + (tail_z - head_z) * 0.17
    y, z = texels.position[..., 1], texels.position[..., 2]
    return texels.covered & (np.abs(z - neck_z) < half_width) & (y > pos[:, 1].max() * 0.55)


def scaled_mesh(model: pf.Model, scale: float) -> pf.Model:
    out = pf.read_pmd(pf.write_pmd(model))
    out.positions *= scale
    out.bone_translations *= scale
    for p in out.props:
        p.position = p.position * scale
    return out


def animation_xml(anims: list[Anim], species: Species, indent: str) -> str:
    rows = []
    for a in anims:
        file = f"{a.file}.dae"
        speed = a.speed
        if species.scale != 1.0:
            file = f"neolithic/{species.name}/{Path(a.file).name}.dae"
            if a.movement:
                speed = round(a.speed / species.scale)
        attrs = f'file="{file}" name="{a.name}" speed="{speed}"' + (f' id="{a.id}"' if a.id else "")
        rows.append(f"{indent}<animation {attrs}/>")
    return "\n".join(rows)


def build(species: Species) -> None:
    every_anim = species.animations + species.death + species.feeding
    mesh_paths = {}
    for variant, mesh in species.meshes.items():
        if species.scale == 1.0:
            mesh_paths[variant] = f"{mesh}.dae"
            continue
        model = scaled_mesh(pf.read_pmd(pf.vanilla(f"art/meshes/{mesh}.dae")), species.scale)
        stem = f"{species.name}_{variant.lower()}" if len(species.meshes) > 1 else species.name
        out = ART / f"meshes/skeletal/neolithic/{stem}.pmd"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(pf.write_pmd(model))
        mesh_paths[variant] = f"skeletal/neolithic/{stem}.dae"
    if species.scale != 1.0:
        for a in every_anim:
            anim = pf.read_psa(pf.vanilla(f"art/animation/{a.file}.dae"))
            anim.translations *= species.scale
            out = ART / f"animation/neolithic/{species.name}/{Path(a.file).name}.psa"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(pf.write_psa(anim))

    first_mesh = pf.read_pmd(pf.vanilla(f"art/meshes/{next(iter(species.meshes.values()))}.dae"))
    texels = None
    coat_rows = []
    for coat in species.coats:
        texture = coat.source
        if coat.dark is not None:
            rgba = recolour(read_texture(coat.source), coat)
            if texels is None or texels.covered.shape != rgba.shape[:2]:
                texels = texture_maps.position_map(first_mesh, rgba.shape[:2])
            if species.markings:
                marked = species.markings(texels, rgba[..., :3])
                rgba[..., :3] = np.where(texels.covered[..., None], marked, rgba[..., :3])
            if not species.keep_alpha:
                rgba[..., 3] = 1.0
            if species.collar:
                mask = collar_mask(first_mesh, texels, species.collar)
                rgba[..., :3] = np.where(mask[..., None] > 0, 0.85, rgba[..., :3])
                rgba[..., 3] = np.where(mask > 0, 0.0, rgba[..., 3])
            texture = f"skeletal/neolithic/{species.name}_{coat.name}.png"
            save_png(rgba, ART / f"textures/skins/{texture}")
        coat_rows.append(
            f'    <variant frequency="{coat.frequency}" name="{coat.name}">\n'
            f'      <textures>\n        <texture file="{texture}" name="baseTex"/>\n      </textures>\n'
            "    </variant>\n"
        )

    mesh_rows = "".join(
        f'    <variant frequency="1" name="{variant}">\n'
        "      <animations>\n" + animation_xml(species.animations, species, "        ") + "\n      </animations>\n"
        f"      <mesh>{path}</mesh>\n    </variant>\n"
        for variant, path in mesh_paths.items()
    )
    state_rows = '    <variant frequency="100" name="Idle"/>\n'
    if species.feeding:
        state_rows += (
            '    <variant frequency="0" name="feeding">\n      <animations>\n'
            + animation_xml(species.feeding, species, "        ")
            + "\n      </animations>\n    </variant>\n"
        )
    dead = (
        f'      <textures>\n        <texture file="{species.dead_texture}" name="baseTex"/>\n      </textures>\n'
        if species.dead_texture
        else ""
    )
    death_anims = (
        "      <animations>\n" + animation_xml(species.death, species, "        ") + "\n      </animations>\n"
        if species.death
        else ""
    )
    state_rows += (
        '    <variant frequency="0" name="death">\n'
        + death_anims
        + '      <props>\n        <prop actor="props/units/blood_01.xml" attachpoint="root"/>\n      </props>\n'
        + dead
        + "    </variant>\n"
    )
    actor = (
        '<?xml version="1.0" encoding="utf-8"?>\n<actor version="1">\n  <castshadow/>\n'
        f"  <group>\n{mesh_rows}  </group>\n"
        f"  <group>\n{''.join(coat_rows)}  </group>\n"
        f"  <group>\n{state_rows}  </group>\n"
        "  <group>\n    <variant>\n      <textures>\n"
        '        <texture file="default_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n    </variant>\n  </group>\n"
        f"  <material>{species.material}</material>\n</actor>\n"
    )
    path = ART / f"actors/fauna/neolithic/{species.name}.xml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(actor)
    print(f"[fauna] {species.name}")


def ramp(v: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """0 below lo, 1 above hi (or the reverse if lo > hi), smooth in between."""
    t = np.clip((v - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def blend(rgb: np.ndarray, colour, amount: np.ndarray) -> np.ndarray:
    return rgb * (1 - amount[..., None]) + np.asarray(colour) * amount[..., None]


def cow_markings(t: texture_maps.TexelMap, rgb: np.ndarray) -> np.ndarray:
    """Darker legs and fore-quarters (the neck and shoulders of wild-type cattle), a paler line along
    the back, a pale ring round the muzzle, pale horns with dark tips. Head towards -Z, horns at
    about z -2.8, x +-0.3, the muzzle beyond z -3.3, the back's top near y 3.3."""
    x, y, z = t.position[..., 0], t.position[..., 1], t.position[..., 2]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    out = rgb * (1 - 0.45 * ramp(y, 1.5, 0.9))[..., None]  # legs
    out = out * (1 - 0.3 * ramp(z, -0.5, -1.8) * ramp(y, 1.0, 1.6))[..., None]  # neck and shoulders
    back = ramp(np.abs(x), 0.16, 0.05) * ramp(y, 2.85, 3.15) * ramp(z, -2.0, -1.6) * ramp(z, 1.7, 1.3)
    out = blend(out, np.clip(rgb * 1.35 + 0.05, 0, 1), 0.35 * back)
    head = z < -2.35
    muzzle = ramp(z, -3.2, -3.42) * (y < 2.6)
    out = blend(out, (0.66, 0.6, 0.52), 0.6 * muzzle)
    horn = head & (np.abs(x) > 0.2) & (y > 2.95)
    tip = ramp(np.abs(x), 0.3, 0.38)
    horn_colour = np.array((0.86, 0.8, 0.66)) * (0.75 + 0.35 * lum[..., None])
    out = np.where(horn[..., None], blend(horn_colour, (0.12, 0.1, 0.08), tip), out)
    return np.clip(out, 0, 1)


def pig_markings(t: texture_maps.TexelMap, rgb: np.ndarray) -> np.ndarray:
    """A dark crest of bristles along the back (pigs of the time were close to wild boar)."""
    x, y = t.position[..., 0], t.position[..., 1]
    crest = ramp(np.abs(x), 0.12, 0.04) * ramp(y, 1.4, 1.55)
    return rgb * (1 - 0.55 * crest)[..., None]


def dog_markings(t: texture_maps.TexelMap, rgb: np.ndarray) -> np.ndarray:
    """A paler muzzle, chest and belly, darker back: the usual pattern of a dog's coat."""
    x, y, z = t.position[..., 0], t.position[..., 1], t.position[..., 2]
    out = rgb * (1 - 0.25 * ramp(np.abs(x), 0.2, 0.05) * ramp(y, 1.8, 2.1) * ramp(z, -1.0, -0.6))[..., None]
    pale = ramp(z, -1.6, -1.78) * ramp(y, 2.45, 2.25) + ramp(y, 1.4, 1.1) * ramp(y, 0.7, 0.95) * ramp(
        np.abs(x), 0.2, 0.08
    )
    return np.clip(blend(out, np.clip(rgb * 1.35 + 0.1, 0, 1), 0.6 * np.clip(pale, 0, 1)), 0, 1)


Q = "quadraped/"
BOVIDAE = [
    Anim(Q + "bovidae_idle_a", "Idle", 80, "idle1"),
    Anim(Q + "bovidae_idle_b", "Idle", 80, "idle2"),
    Anim(Q + "bovidae_idle_c", "Idle", 80, "idle3"),
    Anim(Q + "bovidae_idle_d", "Idle", 80, "idle4"),
    Anim(Q + "bovidae_attack", "attack_melee", 100),
    Anim(Q + "bovidae_walk_relax", "Walk", 60, movement=True),
    Anim(Q + "bovidae_run", "Run", 8, movement=True),
]
BOVIDAE_FEEDING = [Anim(Q + "bovidae_feeding", "Idle", 80)]
BOVIDAE_DEATH = [Anim(Q + "bovidae_death_a", "Death", 90, "death1"), Anim(Q + "bovidae_death_b", "Death", 90, "death2")]
# Coats spread in value, so that a herd reads as several animals from the game's camera.
CATTLE_COATS = [
    Coat("fawn", "skeletal/animal_cattle_beige.png", (0.26, 0.16, 0.09), (0.8, 0.6, 0.4), 0.9, 2),
    Coat("red_brown", "skeletal/animal_cattle_beige.png", (0.14, 0.07, 0.045), (0.66, 0.42, 0.28), 1.1, 3),
    Coat("black", "skeletal/animal_cattle_beige.png", (0.03, 0.025, 0.022), (0.3, 0.22, 0.16), 1.3, 2),
]

DOG = [
    # 0 A.D.'s dog has one gait: its walk serves for running too (as in its own actor).
    Anim(Q + "wolfhound_walk", "Walk", 10, movement=True),
    Anim(Q + "wolfhound_walk", "Run", 10, movement=True),
    Anim(Q + "wolfhound_attack", "attack_melee", 100),
    Anim(Q + "wolfhound_idle1", "Idle", 100, "idle1"),
    Anim(Q + "wolfhound_idle_long", "Idle", 100, "idle2"),
    Anim(Q + "wolfhound_idle_sit", "Idle", 100, "idle3"),
    Anim(Q + "wolfhound_idle_laydown", "Idle", 100, "idle4"),
]

SPECIES = [
    Species(
        "herd_dog",
        {"Dog": "skeletal/wolfhound"},
        0.7,
        DOG,
        [
            Coat("ginger", "skeletal/brit/wolfhound.png", (0.2, 0.1, 0.04), (0.92, 0.72, 0.46), 0.8, 3),
            Coat("black_tan", "skeletal/brit/wolfhound.png", (0.03, 0.025, 0.022), (0.42, 0.28, 0.16), 1.8, 2),
            Coat("brown", "skeletal/brit/wolfhound.png", (0.1, 0.06, 0.035), (0.62, 0.45, 0.3), 1.0, 2),
        ],
        material="player_trans_norm_spec.xml",
        death=[Anim(Q + "wolfhound_death", "Death", 100)],
        keep_alpha=False,
        collar=0.03,
        markings=dog_markings,
    ),
    Species(
        "pack_dog",
        {"Dog": "skeletal/wolfhound"},
        0.85,
        DOG,
        [
            Coat("wolf_grey", "skeletal/brit/wolfhound.png", (0.1, 0.09, 0.08), (0.7, 0.66, 0.6), 1.0, 3),
            Coat("grizzled", "skeletal/brit/wolfhound.png", (0.04, 0.035, 0.03), (0.42, 0.38, 0.33), 1.3, 2),
            Coat("sandy", "skeletal/brit/wolfhound.png", (0.2, 0.15, 0.09), (0.78, 0.68, 0.5), 0.9, 2),
        ],
        material="player_trans_norm_spec.xml",
        death=[Anim(Q + "wolfhound_death", "Death", 100)],
        keep_alpha=False,
        collar=0.07,
        markings=dog_markings,
    ),
    Species(
        "cow",
        {"Horned": "skeletal/cattle_female_a"},
        0.92,
        BOVIDAE,
        CATTLE_COATS,
        death=BOVIDAE_DEATH,
        feeding=BOVIDAE_FEEDING,
        markings=cow_markings,
    ),
    Species(
        "goat",
        {"Female": "skeletal/goat", "Male": "skeletal/goat_male"},
        0.82,
        [
            Anim(Q + "goat_idle_01", "Idle", 100, "idle1"),
            Anim(Q + "goat_idle_02", "Idle", 100, "idle2"),
            Anim(Q + "goat_walk", "Walk", 75, movement=True),
            # 0 A.D.'s goat has one gait: its walk serves for running too.
            Anim(Q + "goat_walk", "Run", 75, movement=True),
        ],
        [
            Coat("grey", "skeletal/animal_goat_grey.png", frequency=3),
            Coat("brown", "skeletal/animal_goat.png", frequency=3),
            Coat("black", "skeletal/animal_goat_black.png", frequency=2),
            Coat("white", "skeletal/animal_goat_white.png", frequency=1),
        ],
        death=[Anim(Q + "goat_death", "Death", 100)],
    ),
    Species(
        "pig",
        {"Pig": "skeletal/pig"},
        1.0,
        [
            Anim(Q + "animal_pig_idle_01", "Idle", 10, "idle1"),
            Anim(Q + "animal_pig_idle_02", "Idle", 10, "idle2"),
            Anim(Q + "animal_pig_idle_03", "Idle", 100, "idle3"),
            Anim(Q + "animal_pig_attack_01", "attack_melee", 120),
            Anim(Q + "animal_pig_walk_01", "Walk", 20, movement=True),
            Anim(Q + "animal_pig_run_01", "Run", 8, movement=True),
        ],
        [
            Coat("dark", "skeletal/animal_pig_01.png", (0.04, 0.035, 0.03), (0.36, 0.3, 0.26), 1.3, 3),
            Coat("russet", "skeletal/animal_pig_02.png", (0.09, 0.05, 0.03), (0.5, 0.32, 0.21), 1.2, 2),
            Coat("grizzled", "skeletal/animal_pig_03.png", (0.08, 0.07, 0.06), (0.52, 0.48, 0.42), 1.1, 2),
        ],
        death=[Anim(Q + "animal_pig_death_01", "Death", 50)],
        feeding=[Anim(Q + "animal_pig_feeding_01", "Idle", 60), Anim(Q + "animal_pig_idle_01", "Idle", 10)],
        dead_texture="skeletal/animal_pig_dead.png",
        markings=pig_markings,
    ),
]


def main() -> None:
    for species in SPECIES:
        build(species)


if __name__ == "__main__":
    main()
