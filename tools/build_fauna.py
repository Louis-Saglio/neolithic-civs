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
| herd_dog | wolf | 0.78 | medium dog (about 50 cm at the withers), three coats, player-coloured cord at the neck |
| cow | cattle_female_a (horned) | 0.92 | red-brown, dark brown or black-brown, no Holstein patches |
| pig | pig | 1.0 | dark, bristly, boar-coloured, not pink |

Sizes and coats are hypotheses (no withers heights or coat colours in the
dossier): domestic animals of the early Neolithic were smaller than their wild
ancestors, and pigs looked closer to wild boar than modern pigs do.

The sources are read from the installed game (public.zip); only the derived
files are written (CC-BY-SA 3.0, like 0 A.D.'s art).
"""

import io
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pyrogenesis_files as pf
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
    collar: bool = False  # a player-coloured band round the neck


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


def collar_mask(model: pf.Model, size: tuple[int, int]) -> np.ndarray:
    """Texels of the faces round the neck: the slab of the body just behind the head
    (the head is the end of the body that carries the highest point, the ears)."""
    pos = model.positions
    head_z = pos[np.argmax(pos[:, 1]), 2]
    tail_z = pos[:, 2].max() if head_z < 0 else pos[:, 2].min()
    neck_z = head_z + (tail_z - head_z) * 0.17
    h, w = size
    mask = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    for face in model.faces:
        centre = pos[face].mean(axis=0)
        if abs(centre[2] - neck_z) > 0.07 or centre[1] < pos[:, 1].max() * 0.45:
            continue
        uv = model.uvs[face, 0]
        px, py = uv[:, 0] * w, (1 - uv[:, 1]) * h  # texture rows run down from V = 1
        (x0, y0), (x1, y1), (x2, y2) = zip(px, py, strict=True)
        det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(det) < 1e-9:
            continue
        a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / det
        b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / det
        mask[(a >= -0.02) & (b >= -0.02) & (a + b <= 1.02)] = 1
    return mask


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
    coat_rows = []
    for coat in species.coats:
        texture = coat.source
        if coat.dark is not None:
            rgba = recolour(read_texture(coat.source), coat)
            if not species.keep_alpha:
                rgba[..., 3] = 1.0
            if species.collar:
                mask = collar_mask(first_mesh, rgba.shape[:2])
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
CATTLE_COATS = [
    Coat("red_brown", "skeletal/animal_cattle_beige.png", (0.16, 0.07, 0.04), (0.74, 0.44, 0.27), 1.1, 3),
    Coat("dark_brown", "skeletal/animal_cattle_beige.png", (0.08, 0.05, 0.035), (0.52, 0.37, 0.25), 1.0, 2),
    Coat("black", "skeletal/animal_cattle_beige.png", (0.035, 0.03, 0.028), (0.4, 0.3, 0.22), 1.3, 1),
]

SPECIES = [
    Species(
        "herd_dog",
        {"Dog": "skeletal/wolf"},
        0.78,
        [
            Anim(Q + "wolf_walk", "Walk", 75, movement=True),
            Anim(Q + "wolf_run", "Run", 10, movement=True),
            Anim(Q + "wolf_attack_01", "attack_melee", 165, "attack1"),
            Anim(Q + "wolf_attack_02", "attack_melee", 165, "attack2"),
            Anim(Q + "wolf_idle_01", "Idle", 100, "idle1"),
            Anim(Q + "wolf_idle_02", "Idle", 100, "idle2"),
            Anim(Q + "wolf_idle_03", "Idle", 100, "idle3"),
        ],
        [
            Coat("ginger", "skeletal/animal_wolf_grey.png", (0.2, 0.1, 0.04), (0.92, 0.74, 0.5), 0.8, 3),
            Coat("black_tan", "skeletal/animal_wolf_grey.png", (0.04, 0.035, 0.03), (0.78, 0.55, 0.32), 1.6, 2),
            Coat("brown", "skeletal/animal_wolf_grey.png", (0.12, 0.08, 0.05), (0.68, 0.55, 0.42), 0.9, 2),
        ],
        material="player_trans_norm_spec.xml",
        death=[Anim(Q + "wolf_death_01", "Death", 100, "death1"), Anim(Q + "wolf_death_02", "Death", 100, "death2")],
        keep_alpha=False,
        collar=True,
    ),
    Species(
        "cow",
        {"Horned": "skeletal/cattle_female_a"},
        0.92,
        BOVIDAE,
        CATTLE_COATS,
        death=BOVIDAE_DEATH,
        feeding=BOVIDAE_FEEDING,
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
    ),
]


def main() -> None:
    for species in SPECIES:
        build(species)


if __name__ == "__main__":
    main()
