#!/usr/bin/env python3
"""Write the actor and variant XML of the Linear Pottery people.

    tools/build_actors.py

A person is a vanilla skeletal citizen (mesh and animations of 0 A.D., so
walking, gathering, building, fighting and dying all keep working), dressed by
the textures of tools/build_skins.py and holding the props of
tools/blender/lbk_tools.py. Most of every actor is the same list of animation
variants, so the files are generated from the tables below; the output is
committed (the game needs it) and a rebuild leaves `git status` clean.

How the vanilla animation machinery is used:

- A variant group per concern: body (mesh, head, worn and held props), skin
  textures, movement (idle/walk/run, carrying, approaching a resource),
  actions (gather, build, attack, heal, death).
- The engine asks the actor for variants and animations by name: UnitAI and
  the components select `gather_<subtype>`, `approach_<subtype>`,
  `carry_<type>` (`carry_meat` for meat), `attack_<type>`, `build`, `heal`,
  `promotion`, `collecting_treasure`, `death`, plus idle/walk/run. A
  variant's `<props>` replace what the unit holds at those attach points, so
  every tool variant empties the other hand points.
- What each unit does is checked against its template by tools/check_assets.py.

The look of each unit (docs/civs/linear-pottery.md, section 14):

| actor (units/neolithic/lbk/) | who | worn | held |
|---|---|---|---|
| woman | Woman | *Spondylus* necklace on one in two | flat adze, sickle, antler pick... |
| adze_b, adze_a, adze_e | Adze-man by rank | -, necklace, necklace + buckle + ochre | adze, adze, heavy adze |
| bow_b, bow_a, bow_e | Bowman by rank | quiver; then necklace; then buckle + ochre | bow |
| champion_adze | Veteran adze-bearer | grey beard, necklace, buckle | heavy adze |
| champion_mace | Disc-mace bearer | beard, necklace, buckle, ochre | disc mace |
| champion_bow | Raider bowman | ochre, necklace | bow |
| hero_carpenter | Master carpenter | beard, maul and wedges at the hip, necklace | adze |
| hero_armring | Arm-ring bearer of Vedrovice | arm ring, necklace, buckle | flat adze |
| hero_raid_leader | Raid leader | beard, ochre, necklace, buckle, adze at the hip | bow |
| elder_male, elder_female | Elder | grey hair, necklace, ochre | staff |
| carrier | Exchange carrier | pack of flint blades and shells | staff |

The generic actors of the first import (unarmed_, adze_, bow_ + male or female)
stay, rebuilt with the same tools, for templates that want a plain farmer.
"""

from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import quoteattr


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
ACTORS = ART / "actors"
UNITS = ACTORS / "units/neolithic/lbk"
VARIANTS = ART / "variants/neolithic/biped"

HOLD_POINTS = ("weapon_R", "weapon_L", "weapon_bow", "shield", "shield_arm", "ammo")
TOOL = "props/units/neolithic/{}.xml"
HEAD = "props/units/heads/neolithic/{}.xml"
VARIANT = "neolithic/biped/{}.xml"

# Meshes of tools/blender/lbk_tools.py, each one prop actor.
PROPS = [
    "adze",
    "adze_heavy",
    "adze_flat",
    "hoe",
    "sickle",
    "knife",
    "pick",
    "hammerstone",
    "maul",
    "disc_mace",
    "staff",
    "paddle",
    "leister",
    "bow",
    "quiver_back",
    "pack",
    "shuttle_flint",
    "shuttle_stone",
    "tools_belt",
    "necklace_m",
    "necklace_f",
    "armring",
    "buckle",
]

# Women reap bent low with the sickle: a new animation (tools/build_animations.py).
REAP = "neolithic/biped/reap.dae"

# Resource subtypes gathered by the people (simulation/data/resources), by the tool and motion used.
MINED_FLINT = ("ore", "chert", "obsidian", "radiolarite")
BROKEN_STONE = ("rock", "ruins")

# --------------------------------------------------------------------------- helpers


def xml_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + text)


def prop(point: str, actor: str = "") -> str:
    return f"<prop attachpoint={quoteattr(point)}" + (f" actor={quoteattr(actor)}" if actor else "") + "/>"


def props(held: dict[str, str]) -> str:
    """A <props> block: the given attach points hold the given actors; every other hand point is emptied."""
    lines = [prop(point, held.get(point, "")) for point in HOLD_POINTS]
    lines += [prop(point, actor) for point, actor in held.items() if point not in HOLD_POINTS]
    return "<props>\n    " + "\n    ".join(lines) + "\n  </props>"


def animation(
    file: str,
    name: str,
    speed: int = 100,
    event: float | None = None,
    id: str | None = None,
    sound: float | None = None,
    load: float | None = None,
) -> str:
    attrs = f"file={quoteattr(file)} name={quoteattr(name)} speed={quoteattr(str(speed))}"
    attrs += f" event={quoteattr(str(event))}" if event is not None else ""
    attrs += f" load={quoteattr(str(load))}" if load is not None else ""
    attrs += f" id={quoteattr(id)}" if id else ""
    attrs += f" sound={quoteattr(str(sound))}" if sound is not None else ""
    return f"<animation {attrs}/>"


def variant(
    name: str,
    animations: list[str],
    held: dict[str, str] | None,
    parent: str | None = None,
    keep_others: bool = False,
) -> str:
    """A variant file. `held` sets what the hands hold; with `keep_others` only the points it names change,
    otherwise every other hand point is emptied."""
    head = f"<variant name={quoteattr(name)}" + (f" file={quoteattr(parent)}" if parent else "") + ">"
    out = head
    if animations:
        out += "\n  <animations>\n    " + "\n    ".join(animations) + "\n  </animations>"
    if held is not None and keep_others:
        out += "\n  <props>\n    " + "\n    ".join(prop(p, a) for p, a in held.items()) + "\n  </props>"
    elif held is not None:
        out += "\n  " + props(held)
    return out + "\n</variant>\n"


# --------------------------------------------------------------------------- prop actors


def write_props() -> None:
    for name in PROPS:
        xml_file(
            ACTORS / TOOL.format(name),
            '<actor version="1">\n'
            "  <castshadow/>\n"
            "  <group>\n"
            '    <variant name="Base">\n'
            f"      <mesh>props/neolithic/{name}.dae</mesh>\n"
            "      <textures>\n"
            '        <texture file="props/neolithic/lbk_tools.png" name="baseTex"/>\n'
            '        <texture file="props/neolithic/lbk_tools_norm.png" name="normTex"/>\n'
            '        <texture file="null_black.dds" name="specTex"/>\n'
            "      </textures>\n"
            "    </variant>\n"
            "  </group>\n"
            "  <material>no_trans_norm_spec.xml</material>\n"
            "</actor>\n",
        )


# --------------------------------------------------------------------------- variants

SEX_LETTER = {"male": "m", "female": "f"}


def walk(file: str, speed: int = 20) -> list[str]:
    return [animation(file, "Walk", speed), animation(file, "Run", speed)]


def write_variants() -> list[str]:
    """Every tool-holding, carrying and action variant; returns their stems."""
    stems = []

    def put(stem: str, text: str) -> None:
        xml_file(VARIANTS / f"{stem}.xml", text)
        stems.append(stem)

    knife, pick, hammer, sickle, maul = (TOOL.format(n) for n in ("knife", "pick", "hammerstone", "sickle", "maul"))
    for sex, s in SEX_LETTER.items():
        # Felling: the adze held in both hands, vanilla's felling swing; one variant per adze.
        for adze in ("adze", "adze_heavy", "adze_flat"):
            tool = TOOL.format(adze)
            if sex == "male":
                put(
                    f"approach_tree_{adze}",
                    variant(
                        "approach_tree",
                        [animation("biped/gatherer/idle_axe_01.dae", "Idle", 20), *walk("biped/gatherer/walk_axe.dae")],
                        {"weapon_L": tool},
                    ),
                )
            put(
                f"gather_tree_{adze}_{sex}",
                variant(
                    "gather_tree",
                    [
                        animation(
                            "biped/gatherer/gather_wood.dae", "gather_tree", 120 if sex == "male" else 110, event=0.25
                        )
                    ],
                    {"weapon_L": tool},
                ),
            )
        # Grain: reaped with the flint sickle, bent low (the gleaning of the harvest, not the tilling).
        if sex == "male":
            put(
                "approach_grain_sickle",
                variant(
                    "approach_grain",
                    [animation("biped/citizen/idle_relax_f.dae", "Idle", 100), *walk("biped/citizen/walk_relax_f.dae")],
                    {"weapon_R": sickle},
                ),
            )
        put(
            f"gather_grain_sickle_{sex}",
            variant(
                "gather_grain",
                [animation(REAP, "gather_grain", 100, sound=0.3)],
                {"weapon_R": sickle},
            ),
        )
        # Fruit: picking into a basket (vanilla's motions, a basket at the feet or on the back).
        if sex == "male":
            put(
                "gather_fruit_male",
                variant(
                    "gather_fruit",
                    [animation("biped/gatherer/gather_fruit_m.dae", "gather_fruit", 100, sound=0.0)],
                    {"root": "props/units/tools/basket_berries.xml"},
                ),
            )
        else:
            put(
                "gather_fruit_female",
                variant(
                    "gather_fruit",
                    [animation("biped/gatherer/gather_fruit_f.dae", "gather_fruit", 100, sound=0.0)],
                    {"back": "props/units/shuttle_basket_back.xml"},
                ),
            )
        # Stone: broken with a hammerstone; flint: dug out with the antler pick. Same swing.
        for subtypes, tool in ((BROKEN_STONE, hammer), (MINED_FLINT, pick)):
            for sub in subtypes:
                if sex == "male":
                    put(
                        f"approach_{sub}",
                        variant(
                            f"approach_{sub}",
                            [
                                animation("biped/gatherer/idle_axe_01.dae", "Idle", 20),
                                *walk("biped/gatherer/walk_pickaxe.dae"),
                            ],
                            {"weapon_R": tool},
                        ),
                    )
                put(
                    f"gather_{sub}_{sex}",
                    variant(
                        f"gather_{sub}",
                        [
                            animation(
                                "biped/gatherer/gather_mine.dae", f"gather_{sub}", 120 if sex == "male" else 110, 0.4
                            )
                        ],
                        {"weapon_R": tool},
                    ),
                )
        if sex == "male":
            put(
                "approach_meat",
                variant(
                    "approach_meat",
                    [
                        animation("biped/citizen/idle_relax_m_a.dae", "Idle", 20),
                        *walk("biped/citizen/walk_relax_m.dae"),
                    ],
                    {"weapon_R": knife},
                ),
            )
            put(
                "approach_fruit",
                variant(
                    "approach_fruit",
                    [
                        animation("biped/gatherer/idle_carry_grain_m.dae", "Idle", 20),
                        *walk("biped/citizen/walk_relax_m.dae"),
                    ],
                    {},
                ),
            )
            put(
                "gather_meat",
                variant(
                    "gather_meat",
                    [animation("biped/gatherer/gather_meat.dae", "gather_meat", 100, sound=0.0)],
                    {"weapon_R": knife},
                ),
            )
            put(
                "attack_slaughter",
                variant(
                    "attack_slaughter",
                    [animation("biped/gatherer/slaughter.dae", "attack_slaughter", 100, event=0.5)],
                    {"weapon_R": knife},
                ),
            )
            put(
                "collecting_treasure",
                variant(
                    "collecting_treasure",
                    [animation("biped/gatherer/gather_fruit_m.dae", "collecting_treasure", 100)],
                    {},
                ),
            )
        # Building: the wooden beetle.
        put(
            f"build_{sex}",
            variant(
                "Build",
                [
                    animation(
                        "biped/citizen/build.dae",
                        "Build",
                        100 if sex == "male" else 70,
                        event=0.5 if sex == "male" else 0.75,
                    )
                ],
                {"weapon_R": maul},
            ),
        )
        # Carrying: vanilla's carrying motions; Neolithic loads.
        loads = {
            "food": ("grain", "props/units/shuttle_basket_back.xml", "back"),
            "wood": ("wood", "props/units/shuttle_wood.xml", "weapon_R"),
            "stone": ("ore", TOOL.format("shuttle_stone"), "weapon_R"),
            "metal": ("ore", TOOL.format("shuttle_flint"), "weapon_R"),
        }
        speed = 20 if sex == "male" else 25
        for name, (stem, shuttle, point) in loads.items():
            put(
                f"carry_{name}_{sex}",
                variant(
                    f"carry_{name}",
                    [
                        animation(f"biped/gatherer/idle_carry_{stem}_{s}.dae", "Idle", speed),
                        animation(f"biped/gatherer/carry_{stem}_{s}.dae", "Walk", speed),
                        animation(f"biped/gatherer/carry_{stem}_{s}.dae", "Run", speed),
                    ],
                    {point: shuttle},
                ),
            )
        meat = (
            {"weapon_R": "props/units/shuttle_meat_male_R.xml", "weapon_L": "props/units/shuttle_meat_male_L.xml"}
            if sex == "male"
            else {"weapon_R": "props/units/shuttle_meat_female.xml"}
        )
        put(
            f"carry_meat_{sex}",
            variant(
                "carry_meat",
                [
                    animation(f"biped/gatherer/idle_carry_meat_{s}.dae", "Idle", speed),
                    animation(f"biped/gatherer/carry_meat_{s}.dae", "Walk", speed),
                    animation(f"biped/gatherer/carry_meat_{s}.dae", "Run", speed),
                ],
                meat,
            ),
        )

    # Fighting: the adzes and the mace use vanilla's one-handed axe swings, the knife its stabs.
    swings = [
        animation("biped/infantry/axe/attack_melee_shield_01.dae", "attack_melee", 180, 0.5, "attack1"),
        animation("biped/infantry/axe/attack_melee_shieldarm_01.dae", "attack_melee", 160, 0.5, "attack2"),
        animation("biped/infantry/axe/attack_melee_shield_01.dae", "attack_melee", 170, 0.5, "attack3"),
        animation("biped/infantry/axe/attack_melee_shieldarm_01.dae", "attack_melee", 150, 0.5, "attack4"),
    ]
    heavy = [  # slower, heavier blows
        animation("biped/infantry/axe/attack_melee_shield_01.dae", "attack_melee", 150, 0.5, "attack1"),
        animation("biped/infantry/axe/attack_melee_shieldarm_01.dae", "attack_melee", 135, 0.5, "attack2"),
    ]
    stabs = [
        animation(f"biped/infantry/knife/attack_melee_knife_{c}.dae", "attack_melee", 100, 0.5, f"attack{i + 1}")
        for i, c in enumerate("abc")
    ]
    for weapon, anims in (("adze", swings), ("adze_flat", swings), ("adze_heavy", heavy), ("disc_mace", heavy)):
        put(f"attack_melee_{weapon}", variant("attack_melee", anims, {"weapon_R": TOOL.format(weapon)}))
    put("attack_melee_knife", variant("attack_melee", stabs, {"weapon_R": knife}))
    # The same swings with whatever the body holds in the right hand: for the actors other civilisations
    # derive from these ones with a weapon of their own (tools/actor_derivation.py).
    put("attack_melee_held", variant("attack_melee", swings, None))
    # The bow: vanilla's draw and loose; the arrow in hand and in flight are vanilla's. As in vanilla's
    # biped/attack_ranged_archer.xml, only the right hand is emptied: the bow stays in the left hand
    # (weapon_bow) and the quiver on the back.
    put(
        "attack_ranged_bow",
        variant(
            "attack_ranged",
            [
                animation(
                    "biped/infantry/archer/attack_ranged.dae", "attack_ranged", 200, 0.45, f"Attack{k}", load=0.72
                )
                for k in (1, 2)
            ],
            {
                "weapon_R": "",
                "projectile": "props/units/weapons/arrow_front.xml",
                "loaded-projectile": "props/units/weapons/arrow_back.xml",
            },
            keep_others=True,
        ),
    )
    # Deaths: vanilla's two falls; the blood pool of vanilla's base death variant.
    put(
        "death",
        variant(
            "Death",
            [animation(f"biped/infantry/death_{c}.dae", "Death", 60, id=f"death{i + 1}") for i, c in enumerate("ab")],
            None,
            parent="biped/base_death_infantry.xml",
        ),
    )
    return stems


# --------------------------------------------------------------------------- heads

HAIR = [
    ("hair-black", 2, "52 42 30"),
    ("hair-dark brown", 4, "75 61 38"),
    ("hair-brown", 3, "99 82 53"),
    ("hair-medium brown", 1, "138 110 61"),
]
GREY_HAIR = [("hair-grey", 3, "205 200 192"), ("hair-white", 2, "236 233 226"), ("hair-pepper", 2, "160 152 140")]
MALE_FACES = ["celt_a", "celt_b", "celt_c", "celt_d", "celt_g", "celt_j"]
FEMALE_FACES = ["celt_fem_b", "celt_fem_boudicca_1", "celt_fem_c"]
OCHRE_FEMALE_FACES = ["celt_fem_b", "celt_fem_c"]

NORMAL_SPEC = (
    "      <textures>\n"
    '        <texture file="default_norm.png" name="normTex"/>\n'
    '        <texture file="null_black.dds" name="specTex"/>\n'
    "      </textures>\n"
)


def texture_variant(name: str, texture: str, frequency: int = 1) -> str:
    """A variant that only sets the base texture."""
    return (
        f'    <variant frequency="{frequency}" name="{name}">\n'
        "      <textures>\n"
        f'        <texture file="{texture}" name="baseTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
    )


def head_actor(meshes: list[tuple[str, str]], faces: list[str], hair: list, ochre: bool = False) -> str:
    """A head: hair mesh variants x face textures x hair colours. Vanilla's heads and faces."""
    mesh_rows = "".join(
        f'    <variant frequency="1" name="{n}">\n      <mesh>{m}</mesh>\n    </variant>\n' for n, m in meshes
    )
    face_rows = "".join(
        texture_variant(f"face-{f}", f"props/head/neolithic/ochre_{f}.png" if ochre else f"props/head/{f}.dds")
        for f in faces
    )
    hair_rows = "".join(
        f'    <variant frequency="{freq}" name="{name}">\n      <color>{rgb}</color>\n    </variant>\n'
        for name, freq, rgb in hair
    )
    return (
        '<actor version="1">\n  <castshadow/>\n'
        f"  <group>\n{mesh_rows}  </group>\n  <group>\n{face_rows}  </group>\n  <group>\n{hair_rows}  </group>\n"
        f"  <group>\n    <variant>\n{NORMAL_SPEC}    </variant>\n  </group>\n"
        "  <material>objectcolor_norm_spec.xml</material>\n</actor>\n"
    )


LONG = ("hair-long", "props/new/head_longhair.dae")
BEARD = ("beard", "props/new/head_beard_longhair.dae")
FEMALE_HAIR = [
    ("Hair-Bun", "props/new/dudette_head_a.dae"),
    ("Hair-Long", "props/new/head_boudicca.dae"),
    ("Hair-Short", "props/new/head_female_d.dae"),
]


def write_heads() -> None:
    heads = {
        "farmer_male": head_actor([LONG], MALE_FACES, HAIR),
        "bearded_male": head_actor([BEARD], MALE_FACES, HAIR),
        "ochre_male": head_actor([LONG], MALE_FACES, HAIR, ochre=True),
        "ochre_bearded_male": head_actor([BEARD], MALE_FACES, HAIR, ochre=True),
        "elder_male": head_actor([BEARD], MALE_FACES, GREY_HAIR),
        "female": head_actor(FEMALE_HAIR, FEMALE_FACES, HAIR),
        "elder_female": head_actor(FEMALE_HAIR, OCHRE_FEMALE_FACES, GREY_HAIR, ochre=True),
    }
    for name, text in heads.items():
        xml_file(ACTORS / HEAD.format(name), text)


# --------------------------------------------------------------------------- people


@dataclass
class Person:
    """One actor: who, what is worn, what is held, what it does."""

    sex: str
    head: str
    movement: str  # vanilla base variant (idle, walk, run, and for some promotion or heal)
    worn: dict[str, str] = field(default_factory=dict)  # attach point -> prop name (body variant)
    held: dict[str, str] = field(default_factory=dict)  # weapon_R / weapon_bow ... -> prop name
    adze: str = "adze"  # the felling tool, for gatherers
    melee: str | None = "adze"  # attack_melee variant stem, None if no melee
    ranged: bool = False
    gatherer: bool = False
    builder: bool = False
    capture: bool = True


MOVEMENT = {
    "male": "biped/base_peasant_male.xml",
    "female": "biped/female_base_walk.xml",
    "soldier": "biped/base_citizen_soldier.xml",
    "archer": "biped/base_archer_relax.xml",
    "archer_female": "biped/base_archer_relax_fem.xml",
    "healer_male": "biped/base_healer_male.xml",
    "healer_female": "biped/base_healer_female.xml",
    "trader": "biped/base_trader.xml",
}

QUIVER = {"back": "quiver_back"}
NECK = {"male": "necklace_m", "female": "necklace_f"}


def person(sex: str, head: str, movement: str, **kwargs) -> Person:
    return Person(sex, head, MOVEMENT[movement], **kwargs)


def worker(sex: str, head: str, movement: str, **kwargs) -> Person:
    return person(sex, head, movement, gatherer=True, builder=True, **kwargs)


def bow(**kwargs) -> dict:
    return {"held": {"weapon_bow": "bow", "weapon_R": "props/units/weapons/arrow_back.xml"}, "ranged": True, **kwargs}


PEOPLE: dict[str, Person] = {
    # Citizens by rank: ornaments come with rank, and the elite's adze is the heavy one.
    "woman": worker("female", "female", "female", adze="adze_flat", melee="knife", capture=True),
    "adze_b": worker("male", "farmer_male", "soldier", held={"weapon_R": "adze"}),
    "adze_a": worker("male", "farmer_male", "soldier", held={"weapon_R": "adze"}, worn={"bevor": "necklace_m"}),
    "adze_e": worker(
        "male",
        "ochre_male",
        "soldier",
        held={"weapon_R": "adze_heavy"},
        worn={"bevor": "necklace_m", "fauld": "buckle"},
        adze="adze_heavy",
        melee="adze_heavy",
    ),
    "bow_b": worker("male", "farmer_male", "archer", worn=dict(QUIVER), melee="knife", **bow()),
    "bow_a": worker("male", "farmer_male", "archer", worn={**QUIVER, "bevor": "necklace_m"}, melee="knife", **bow()),
    "bow_e": worker(
        "male",
        "ochre_male",
        "archer",
        worn={**QUIVER, "bevor": "necklace_m", "fauld": "buckle"},
        melee="knife",
        **bow(),
    ),
    # Champions: older, richer graves; the raiders light and painted.
    "champion_adze": person(
        "male",
        "elder_male",
        "soldier",
        held={"weapon_R": "adze_heavy"},
        worn={"bevor": "necklace_m", "fauld": "buckle"},
        melee="adze_heavy",
    ),
    "champion_mace": person(
        "male",
        "ochre_bearded_male",
        "soldier",
        held={"weapon_R": "disc_mace"},
        worn={"bevor": "necklace_m", "fauld": "buckle"},
        melee="disc_mace",
    ),
    "champion_bow": person("male", "ochre_male", "archer", worn={**QUIVER, "bevor": "necklace_m"}, melee=None, **bow()),
    # Heroes.
    "hero_carpenter": person(
        "male",
        "bearded_male",
        "soldier",
        held={"weapon_R": "adze"},
        worn={"bevor": "necklace_m", "sheath_L": "tools_belt"},
    ),
    "hero_armring": person(
        "male",
        "farmer_male",
        "soldier",
        held={"weapon_R": "adze_flat"},
        worn={"bevor": "necklace_m", "armpad_L": "armring", "fauld": "buckle"},
        melee="adze_flat",
    ),
    "hero_raid_leader": person(
        "male",
        "ochre_bearded_male",
        "archer",
        worn={**QUIVER, "bevor": "necklace_m", "fauld": "buckle"},
        melee=None,
        **bow(),
    ),
    # Support.
    "elder_male": person(
        "male",
        "elder_male",
        "healer_male",
        held={"weapon_R": "staff"},
        worn={"bevor": "necklace_m"},
        melee=None,
        capture=False,
    ),
    "elder_female": person(
        "female",
        "elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn={"bevor": "necklace_f"},
        melee=None,
        capture=False,
    ),
    "carrier": person(
        "male", "farmer_male", "trader", held={"weapon_R": "staff"}, worn={"back": "pack"}, melee=None, capture=False
    ),
    # Generic farmers (first import), for any template that wants a plain one.
    "unarmed_male": worker("male", "farmer_male", "male", melee="knife"),
    "unarmed_female": worker("female", "female", "female", adze="adze_flat", melee="knife"),
    "adze_male": worker("male", "farmer_male", "male", held={"weapon_R": "adze"}),
    "adze_female": worker(
        "female", "female", "female", held={"weapon_R": "adze_flat"}, adze="adze_flat", melee="adze_flat"
    ),
    "bow_male": worker("male", "farmer_male", "archer", worn=dict(QUIVER), melee="knife", **bow()),
    "bow_female": worker("female", "female", "archer_female", worn=dict(QUIVER), melee="knife", **bow()),
}

LOOKS = {
    "male": ("skeletal/new/m_tunic_short.dae", "lbk_tunic"),
    "female": ("skeletal/new/f_dress.dae", "lbk_dress"),
}


def resolve(name: str) -> str:
    """A prop name of lbk_tools, or a vanilla actor path as is."""
    return name if name.endswith(".xml") else TOOL.format(name)


def body_group(p: Person) -> str:
    mesh, _ = LOOKS[p.sex]
    lines = [prop("head", HEAD.format(p.head))]
    lines += [prop(point, resolve(actor)) for point, actor in {**p.worn, **p.held}.items()]
    body = "\n        ".join(lines)
    return (
        f"  <group>\n    <variant>\n      <mesh>{mesh}</mesh>\n      <props>\n        {body}\n      </props>\n"
        f"{NORMAL_SPEC}    </variant>\n  </group>\n"
    )


def skin_group(p: Person) -> str:
    _, stem = LOOKS[p.sex]
    rows = "".join(texture_variant(f"{stem}_0{n}", f"skeletal/neolithic/{stem}_0{n}.png") for n in (1, 2, 3))
    return f"  <group>\n{rows}  </group>\n"


def ornament_group(name: str, p: Person) -> str:
    """Women: one in two wears a Spondylus necklace (the graves of Vedrovice hold them for both sexes)."""
    if name not in ("woman", "unarmed_female"):
        return ""
    return (
        "  <group>\n"
        '    <variant frequency="1" name="plain"/>\n'
        '    <variant frequency="1" name="necklace">\n'
        f"      <props>\n        {prop('bevor', TOOL.format(NECK[p.sex]))}\n      </props>\n"
        "    </variant>\n"
        "  </group>\n"
    )


def unit_actor(name: str, p: Person) -> str:
    v = lambda stem: f'    <variant file="{VARIANT.format(stem)}"/>'  # noqa: E731
    movement = [f'    <variant file="{p.movement}"/>']
    actions = ['    <variant frequency="1" name="Idle"/>']
    if p.capture:
        actions.append('    <variant file="biped/attack_capture.xml"/>')
    if p.melee:
        actions.append(v(f"attack_melee_{p.melee}"))
    if p.ranged:
        actions.append(v("attack_ranged_bow"))
    if p.gatherer:
        sex = p.sex
        movement += [v(f"carry_{c}_{sex}") for c in ("food", "wood", "stone", "metal", "meat")]
        movement += [v(f"approach_tree_{p.adze}")]
        movement += [v("approach_grain_sickle")]
        movement += [v(f"approach_{sub}") for sub in (*BROKEN_STONE, *MINED_FLINT)]
        movement += [v("approach_meat"), v("approach_fruit")]
        actions += [v("attack_slaughter"), v(f"gather_tree_{p.adze}_{sex}")]
        actions += [v(f"gather_grain_sickle_{sex}")]
        actions += [v(f"gather_{sub}_{sex}") for sub in (*BROKEN_STONE, *MINED_FLINT)]
        actions += [v("gather_meat"), v(f"gather_fruit_{sex}")]
    if p.builder:
        actions.append(v(f"build_{p.sex}"))
    actions += [v("collecting_treasure"), v("death")]
    return (
        '<actor version="1">\n  <castshadow/>\n'
        + body_group(p)
        + skin_group(p)
        + ornament_group(name, p)
        + "  <group>\n"
        + "\n".join(movement)
        + "\n  </group>\n  <group>\n"
        + "\n".join(actions)
        + "\n  </group>\n  <material>player_trans_norm_spec.xml</material>\n</actor>\n"
    )


def write_units() -> None:
    for name, p in PEOPLE.items():
        xml_file(UNITS / f"{name}.xml", unit_actor(name, p))


def write_boat_crew() -> None:
    """The dugout's crew (actor structures/neolithic/dugout.xml): a farmer with a paddle, in vanilla's
    fisherman poses (the Gaulish fishing boat's), who fishes with a leister when the boat gathers fish."""
    paddle, leister = TOOL.format("paddle"), TOOL.format("leister")
    xml_file(
        VARIANTS / "paddler.xml",
        variant(
            "Base",
            [
                animation("biped/fisher/gaul_idle_a.dae", "Idle", 35, id="idle1"),
                animation("biped/fisher/gaul_idle_b.dae", "Idle", 35, id="idle2"),
                animation("biped/fisher/gaul_move.dae", "Walk", 8, id="walk1"),
                animation("biped/fisher/gaul_move.dae", "Run", 8, id="run1"),
                animation("biped/fisher/gaul_gather_fish.dae", "gather_fish", 120),
            ],
            {"weapon_R": paddle},
        ),
    )
    xml_file(
        VARIANTS / "paddler_fishing.xml",
        variant(
            "gather_fish",
            [animation("biped/fisher/gaul_gather_fish.dae", "gather_fish", 120)],
            {"weapon_R": leister},
        ),
    )
    mesh, _ = LOOKS["male"]
    xml_file(
        UNITS / "paddler.xml",
        '<actor version="1">\n  <castshadow/>\n'
        f"  <group>\n    <variant>\n      <mesh>{mesh}</mesh>\n      <props>\n"
        f"        {prop('head', HEAD.format('farmer_male'))}\n      </props>\n{NORMAL_SPEC}    </variant>\n  </group>\n"
        + skin_group(PEOPLE["unarmed_male"])
        + f'  <group>\n    <variant file="{VARIANT.format("paddler")}"/>\n  </group>\n'
        + '  <group>\n    <variant frequency="1" name="Idle"/>\n'
        + f'    <variant file="{VARIANT.format("paddler_fishing")}"/>\n  </group>\n'
        + "  <material>player_trans_norm_spec.xml</material>\n</actor>\n",
    )
    crew = "".join(
        f"        {prop(point, 'units/neolithic/lbk/paddler.xml')}\n" for point in ("paddler_front", "paddler_back")
    )
    fish = f"        {prop('catch', 'props/fauna/fish_captured.xml')}\n"
    xml_file(
        ACTORS / "structures/neolithic/dugout.xml",
        '<actor version="1">\n  <castshadow/>\n  <float/>\n'
        '  <group>\n    <variant frequency="1" name="Dugout">\n      <mesh>structural/neolithic/dugout.dae</mesh>\n'
        f"      <props>\n{crew}      </props>\n"
        "      <textures>\n"
        '        <texture file="structural/neolithic/dugout.png" name="baseTex"/>\n'
        '        <texture file="structural/neolithic/dugout_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n    </variant>\n  </group>\n"
        "  <group>\n"
        '    <variant frequency="1" name="Idle"/>\n'
        '    <variant frequency="1" name="walk"/>\n'
        '    <variant frequency="1" name="run"/>\n'
        f'    <variant frequency="1" name="gather_fish">\n      <props>\n{fish}      </props>\n    </variant>\n'
        f'    <variant frequency="1" name="carry_fish">\n      <props>\n{fish}      </props>\n    </variant>\n'
        "  </group>\n"
        "  <material>player_trans_norm_spec.xml</material>\n</actor>\n",
    )


def main() -> None:
    for stale in VARIANTS.glob("*.xml"):  # variants are all generated here
        stale.unlink()
    write_props()
    write_variants()
    write_heads()
    write_units()
    write_boat_crew()


if __name__ == "__main__":
    main()
