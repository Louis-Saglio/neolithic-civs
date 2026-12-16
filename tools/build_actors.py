#!/usr/bin/env python3
"""Write the actor and variant XML of the people of the playable civilisations.

    tools/build_actors.py

A person is a vanilla skeletal citizen (mesh and animations of 0 A.D., so
walking, gathering, building, fighting and dying all keep working), dressed by
the textures of tools/build_skins.py and holding the props of
tools/blender/lbk_tools.py. Most of every actor is the same list of animation
variants, so the files are generated from the tables below; the output is
committed (the game needs it) and a rebuild leaves `git status` clean.

How the vanilla animation machinery is used:

- A variant group per concern: body (mesh, head, worn and held props), skin
  textures, options (what some people wear and others do not), movement
  (idle/walk/run, carrying, approaching a resource), actions (gather, build,
  attack, heal, death).
- The engine picks one variant of every group at random for each new entity,
  weighted by `frequency` (CObjectBase::CalculateRandomRemainingSelections),
  and keeps it: a row of one unit shows several garments, hair styles, hair
  colours, faces and ornaments. The head is a prop actor with groups of its own
  (hair mesh, face, hair colour), drawn for each person in the same way.
- The engine asks the actor for variants and animations by name: UnitAI and
  the components select `gather_<subtype>`, `approach_<subtype>`,
  `carry_<type>` (`carry_meat` for meat), `attack_<type>`, `build`, `heal`,
  `promotion`, `collecting_treasure`, `death`, plus idle/walk/run. A
  variant's `<props>` replace what the unit holds at those attach points, so
  every tool variant empties the other hand points.
- What each unit does is checked against its template by tools/check_assets.py.

The looks (docs/civs/*.md, section 14). Classes differ by garment, colour mass
and gear seen from the game's camera; inside a class, each person draws a
garment of the class (3 to 6, differing in value, hue and pattern), a hair
style of the class, a hair colour, a face and the class's options. Ranks are
the same in every civilisation: the advanced rank adds a hide over the
shoulders, the elite a long fur mantle lined with the owner's colour and a fur
cap rimmed with pale fleece. Clothing and hair are hypotheses in every
civilisation.

| actor (units/neolithic/) | who | body | head (hair styles) | worn, held; options |
|---|---|---|---|---|
| lbk/woman | Woman | 6 linen, bast and nettle dresses, aprons, bands | 4 female | flat adze...; necklace, pouch |
| lbk/adze_{b,a,e} | Adze-man | 6 pale linen and bast tunics | farmer (6) | adze (elite: heavy); pouch, brow band |
| lbk/bow_{b,a,e} | Bowman | 6 hide vests, bare arms (spots, fur rim) | tied (5) | quiver, bow; brow band, pouch |
| lbk/club_{b,a,e} | Clubman | 5 goat and sheep skins, hair on | wild (5) | club; tooth necklace |
| lbk/champion_adze | Veteran adze-bearer | leather, dyed hem, wolf skin | grey, bearded | heavy adze, necklace |
| lbk/champion_mace | Disc-mace bearer | linen, ochre chevrons and skirt, brown fur | knot, ochre | disc mace |
| lbk/champion_bow | Raider bowman | bare chest, ochre | tuft, ochre | quiver, bow; brow band |
| lbk/hero_carpenter | Master carpenter | leather, mantle in the owner's colour | one beard | maul, wedges, adze |
| lbk/hero_armring | Arm-ring bearer | long linen tunic, same mantle | long hair | two arm rings, pectoral, flat adze |
| lbk/hero_raid_leader | Raid leader | bare chest, ochre, same mantle | one beard, ochre | tusk and feather headband |
| lbk/elder_{male,female} | Elder | long tunic or dress, hide shawl | grey | necklace, staff |
| lbk/carrier | Exchange carrier | linen tunic | farmer | pack frame, staff; necklace |
| lbk/miner | Flint miner (all) | bare, chalk dust, apron | bearded (4) | nodule bag, antler pick; band, pouch |
| tryp/worker_{male,female} | Household Worker | 5 flax tunics, 5 dresses, red bands | tryp (6), female | beads, pouch |
| tryp/axe_hammer_{b,a,e} | Axe-hammer Warrior | 4 red-brown tunics (elite: spirals) | bearded | stone axe; copper |
| tryp/bow_{b,a,e} | Bowman | 4 flax vests, red body lines | tied | quiver, bow; pouch |
| tryp/dart_{b,a,e} | Dart Thrower | bare, red body lines | tuft | dart bag, dart |
| tryp/spear_{b,a,e} | Spearman | 4 long flax tunics | tryp | spear; copper beads |
| tryp/copper_axe | Copper-axe Bearer | 3 long dark tunics, copper plates | bearded | copper axe, rings; hair ring |
| tryp/stone_mace | Stone-mace Bearer | spiral-painted tunic, brown fur | knot | stone mace |
| tryp/hero_speaker | Speaker | long spiral-painted tunic, mantle | grey | stone mace, copper |
| tryp/hero_axe_bearer | Axe Bearer | copper-plated long tunic, mantle | one beard | copper axe, hair ring |
| tryp/hero_keeper | Keeper of the House Fire | painted dress, mantle | grey, female | torch, figurine, copper beads |
| tryp/elder_{male,female} | Healer | long tunic or dress, shawl | grey | staff, painted pot at the hip |
| yamn/herder_{male,female} | Herder | 5 hide tunics, 5 dresses, fleece hems | steppe (6) | staff; teeth, hair ring |
| yamn/archer_{b,a,e} | Archer | 4 dark hide tunics with sleeves, fur at the hem | steppe | quiver, bow; hair ring |
| yamn/axe_hammer_{b,a,e} | Axe-hammer warrior | 4 sheep and goat skins, hair on | steppe | stone axe; tooth necklace |
| yamn/dart_{b,a,e} | Dart thrower | bare, ochre arms, hide leggings | steppe | dart bag, dart; tooth necklace |
| yamn/staff_{b,a,e} | Staff herder | 4 long hide coats, fur hems | steppe | crook; tooth necklace |
| yamn/mace | Mace bearer | long coat, wolf skin | bearded | copper club or porphyrite mace; hair ring |
| yamn/copper_axe | Copper-axe bearer | hide tunic, ochre hide | steppe | copper axe, arm rings, hair ring |
| yamn/dagger | Dagger bearer | bare chest, ochre | tuft, ochre | dagger held ready (vanilla swordsman idle) |
| yamn/hero_kutuluk | Kutuluk | ochre-red hide coat, fur hem, mantle | one beard | copper club, arm rings |
| yamn/hero_utyevka | Utyevka | pale fleece coat, ochre band, long mantle | steppe | copper axe, gold hair rings |
| yamn/hero_pershin | Pershin | bare sooty arms, leather apron, short mantle | grey, bearded | stone hammer, mould |
| yamn/hero_peschany | Elder woman of Peschany | hide dress, mantle | grey, female | bone hair ring, staff |
| yamn/elder_{male,female} | Healer | long coat or dress, ochre hide | ochre, grey | staff |
| card/woman | Household woman | 5 bast, flax and hide dresses, aprons, beads | 4 female | flat adze...; shells, pouch |
| card/bow_{b,a,e} | Yew bowman | 4 leather vests, bare arms (one goat-fur rim) | card (6) | quiver, bow; shells, band |
| card/spear_{b,a,e} | Spear bearer | 4 long grey bast and flax tunics, shell string | card | spear; shell necklace |
| card/javelin_{b,a,e} | Javelin thrower | bare, leather leggings | tuft | javelin bag, javelin; shells |
| card/axe_{b,a,e} | Axe bearer | 3 goat skins, hair on | wild | stone axe; shells |
| card/champion_bow | Elder bowman | leather, dyed hem, shell string, long mantle | grey | quiver, bow, shells |
| card/champion_spear | Aurochs hunter | leather, dyed hem, aurochs hide | bearded, ochre | spear, shells |
| card/hero_voyage_leader | Voyage leader | leather, mantle | one beard | javelin, paddle on the back |
| card/hero_draga_archer | Archer of La Draga | bare, ochre arms, mantle | one tuft, ochre | bow, headband, shells |
| card/hero_elder_sarsa | Elder of Sarsa | grey dress, ochre band, mantle | grey, female | staff, shell necklace |
| card/elder_{male,female} | Ritual healer | long tunic or dress, hide shawl | grey | staff, shells |
| card/carrier | Basket carrier | long tunic | card | pack frame, staff; shells |

The Yamnaya Mounted herder is written by tools/make_yamnaya_art.py, the axes
of Cucuteni-Trypillia by tools/make_trypillia_art.py.

A mantle is a skinned mesh cut from the body (tools/build_mantles.py: the
body's bones, so it follows every animation, but no prop point of its own)
at the `root` point. A prop plays the
animation of the same name as its parent, from its own variants: each mantle
actor (`units/neolithic/<civ>/capes/<actor>.xml`) repeats its wearer's movement
and action variants without their props (`neolithic/biped/cape/*.xml`), so
that it moves with the body and holds no second tool.

The generic actors of the first import (lbk/unarmed_, adze_, bow_ + male or
female) stay, rebuilt with the same tools, for templates that want a plain
farmer.
"""

import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from xml.sax.saxutils import quoteattr


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
ACTORS = ART / "actors"
UNITS = ACTORS / "units/neolithic"  # one directory per civilisation, each with its capes/
VARIANTS = ART / "variants/neolithic/biped"
CAPE_VARIANTS = VARIANTS / "cape"
CIVS = ("lbk", "tryp", "yamn", "card")

HOLD_POINTS = ("weapon_R", "weapon_L", "weapon_bow", "shield", "shield_arm", "ammo")
TOOL = "props/units/neolithic/{}.xml"
HEAD = "props/units/heads/neolithic/{}.xml"
VARIANT = "neolithic/biped/{}.xml"

# Meshes of tools/blender/lbk_tools.py, each one prop actor.
PROPS = [
    "adze",
    "adze_heavy",
    "adze_flat",
    "adze_fell",
    "adze_heavy_fell",
    "adze_flat_fell",
    "hoe",
    "sickle",
    "knife",
    "pick",
    "pick_mine",
    "hammerstone",
    "maul",
    "disc_mace",
    "club",
    "spear",
    "crook",
    "dagger",
    "stone_mace",
    "flint_bag",
    "staff",
    "paddle",
    "paddle_row",
    "leister",
    "quiver_back",
    "pack",
    "shuttle_flint",
    "shuttle_stone",
    "tools_belt",
    "maul_back",
    "quiver_adze",
    "necklace_m",
    "necklace_f",
    "pectoral",
    "armring",
    "armring_R",
    "headband",
    "buckle",
    "cord_band",
    "fur_cap",
    "pouch",
    "tooth_necklace",
    "tooth_necklace_f",
    "copper_necklace",
    "copper_necklace_f",
    "copper_armring",
    "copper_armring_R",
    "hair_ring",
    "hair_ring_bone",
    "copper_club",
    "smith_hammer",
    "mould_belt",
    "gold_rings",
    "copper_club_hero",
    "porphyrite_mace",
    "figurine",
    "painted_vessel",
]
# Prop actors that are more than one mesh: a choice drawn for each person (variants of one group), or a mesh
# with props of its own at its prop points.
PROP_CHOICES = {"yamn_mace": ("copper_club", "porphyrite_mace")}
PROP_CARRYING = {"torch": [("particle/flame_jav.xml", "flame"), ("particle/smoke_jav.xml", "flame")]}

# Mantles: a mantle worn on the body (tools/build_mantles.py) and a texture of tools/build_skins.py. A person
# given several mantles wears one of them, picked at random.
BODY_MANTLE = "props/neolithic/mantle_{}.dae"  # worn on the body (tools/build_mantles.py)
# The ranks' mantles, short (advanced) and long (elite), by culture: the shapes of tools/build_mantles.py.
RANK_SHAPES = {
    "lbk": ("wrap", "long"),
    "tryp": ("sash", "shawl"),
    "yamn": ("wrap", "steppe"),
    "card": ("shoulder", "laced"),
}
MANTLES = {
    # The ranks: worn on the body (a wrap, a sash, a hide over one shoulder; a long wrap, a shawl).
    **{
        f"{'' if civ == 'lbk' else civ + '_'}{rank}_{n}": (
            BODY_MANTLE.format(shapes[k]),
            f"{civ}_mantle_{('wrap', 'long')[k] if civ != 'tryp' else shapes[k]}_0{n}",
        )
        for civ, shapes in RANK_SHAPES.items()
        for k, (rank, count) in enumerate((("wrap", 3), ("long", 2)))
        for n in range(1, count + 1)
    },
    # Champions, heroes, elders.
    "wolf": (BODY_MANTLE.format("long"), "lbk_mantle_wolf"),
    "fur": (BODY_MANTLE.format("long"), "lbk_mantle_fur"),
    "fur_2": (BODY_MANTLE.format("long"), "lbk_mantle_fur_02"),
    "yamn_wolf": (BODY_MANTLE.format("steppe"), "yamn_mantle_wolf"),
    "hero": (BODY_MANTLE.format("long"), "lbk_mantle_hero"),
    "tryp_hero": (BODY_MANTLE.format("shawl"), "tryp_mantle_hero"),
    "tryp_champion": (BODY_MANTLE.format("shawl"), "tryp_mantle_champion"),
    "yamn_hero": (BODY_MANTLE.format("steppe"), "yamn_mantle_hero"),
    "yamn_hero_long": (BODY_MANTLE.format("steppe"), "yamn_mantle_hero_long"),
    "yamn_hero_short": (BODY_MANTLE.format("wrap"), "yamn_mantle_hero_short"),
    "elder": (BODY_MANTLE.format("wrap"), "lbk_mantle_elder"),
    "elder_2": (BODY_MANTLE.format("wrap"), "lbk_mantle_elder_02"),
    "elder_f": (BODY_MANTLE.format("f_wrap"), "lbk_mantle_elder_f"),
    "elder_f_2": (BODY_MANTLE.format("f_wrap"), "lbk_mantle_elder_f_02"),
    "tryp_elder": (BODY_MANTLE.format("sash"), "tryp_mantle_elder"),
    "tryp_elder_f": (BODY_MANTLE.format("f_shawl"), "tryp_mantle_elder_f"),
    "yamn_elder": (BODY_MANTLE.format("wrap"), "yamn_mantle_elder"),
    "yamn_elder_f": (BODY_MANTLE.format("f_wrap"), "yamn_mantle_elder_f"),
    "tryp_hero_f": (BODY_MANTLE.format("f_shawl"), "tryp_mantle_hero_f"),
    "yamn_hero_f": (BODY_MANTLE.format("f_wrap"), "yamn_mantle_hero_f"),
    "card_aurochs": (BODY_MANTLE.format("long"), "card_mantle_aurochs"),
    "card_elder": (BODY_MANTLE.format("shoulder"), "card_mantle_elder"),
    "card_elder_f": (BODY_MANTLE.format("f_wrap"), "card_mantle_elder_f"),
    "card_hero": (BODY_MANTLE.format("laced"), "card_mantle_hero"),
    "card_hero_f": (BODY_MANTLE.format("f_wrap"), "card_mantle_hero_f"),
}
WRAPS = {civ: tuple(f"{'' if civ == 'lbk' else civ + '_'}wrap_{n}" for n in (1, 2, 3)) for civ in CIVS}
LONGS = {civ: tuple(f"{'' if civ == 'lbk' else civ + '_'}long_{n}" for n in (1, 2)) for civ in CIVS}

# Women reap bent low with the sickle: a new animation (tools/build_animations.py).
REAP = "neolithic/biped/reap.dae"

# Resource subtypes gathered by the people (simulation/data/resources), by the tool and motion used.
MINED_FLINT = ("ore",)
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
    frequency: int | None = None,
) -> str:
    attrs = f"file={quoteattr(file)} name={quoteattr(name)} speed={quoteattr(str(speed))}"
    # Several animations of one name: the engine draws one each time it is selected, by frequency.
    attrs += f" frequency={quoteattr(str(frequency))}" if frequency is not None else ""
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
    frequency: int | None = None,
) -> str:
    """A variant file. `held` sets what the hands hold; with `keep_others` only the points it names change,
    otherwise every other hand point is emptied. A base variant needs a `frequency`: the engine picks it when
    no state names a variant of its group (with none, it picks any variant of the group, a carried load)."""
    head = (
        f"<variant name={quoteattr(name)}"
        + (f' frequency="{frequency}"' if frequency is not None else "")
        + (f" file={quoteattr(parent)}" if parent else "")
        + ">"
    )
    out = head
    if animations:
        out += "\n  <animations>\n    " + "\n    ".join(animations) + "\n  </animations>"
    if held is not None and keep_others:
        out += "\n  <props>\n    " + "\n    ".join(prop(p, a) for p, a in held.items()) + "\n  </props>"
    elif held is not None:
        out += "\n  " + props(held)
    return out + "\n</variant>\n"


# --------------------------------------------------------------------------- prop actors


def tool_actor(meshes: tuple[str, ...], carried: list[tuple[str, str]] | None = None) -> str:
    """A prop actor of lbk_tools meshes: one variant per mesh (drawn at random), and what the mesh carries."""
    variants = ""
    for mesh in meshes:
        variant = f'"{mesh}" frequency="1"' if len(meshes) > 1 else '"Base"'
        props = "".join(f'        <prop actor="{a}" attachpoint="{p}"/>\n' for a, p in carried or [])
        variants += (
            f"    <variant name={variant}>\n"
            f"      <mesh>props/neolithic/{mesh}.dae</mesh>\n"
            + (f"      <props>\n{props}      </props>\n" if props else "")
            + "      <textures>\n"
            '        <texture file="props/neolithic/lbk_tools.png" name="baseTex"/>\n'
            '        <texture file="props/neolithic/lbk_tools_norm.png" name="normTex"/>\n'
            '        <texture file="null_black.dds" name="specTex"/>\n'
            "      </textures>\n"
            "    </variant>\n"
        )
    return (
        '<actor version="1">\n'
        "  <castshadow/>\n"
        "  <group>\n"
        f"{variants}"
        "  </group>\n"
        "  <material>no_trans_norm_spec.xml</material>\n"
        "</actor>\n"
    )


# The self-bow is skinned (tools/build_bow.py): like 0 A.D.'s bows, it plays its own shot with the archer's, so
# that the string is drawn and the limbs bend.
BOW_ACTOR = """<actor version="1">
  <castshadow/>
  <group>
    <variant name="Base">
      <mesh>props/neolithic/bow.dae</mesh>
      <textures>
        <texture file="props/neolithic/lbk_tools.png" name="baseTex"/>
        <texture file="props/neolithic/lbk_tools_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <group>
    <variant name="Idle"/>
    <variant name="Attack_Ranged">
      <animations>
        <animation event="0.45" file="neolithic/bow/bow_shoot.dae" load="0.72" name="attack_ranged" speed="200"/>
      </animations>
    </variant>
  </group>
  <material>no_trans_norm_spec.xml</material>
</actor>
"""


def write_props() -> None:
    xml_file(ACTORS / TOOL.format("bow"), BOW_ACTOR)
    for name in PROPS:
        xml_file(
            ACTORS / TOOL.format(name), tool_actor((name,)).replace(f'<variant name="{name}"', '<variant name="Base"')
        )
    for name, meshes in PROP_CHOICES.items():
        xml_file(ACTORS / TOOL.format(name), tool_actor(meshes))
    for name, carried in PROP_CARRYING.items():
        xml_file(
            ACTORS / TOOL.format(name),
            tool_actor((name,), carried).replace(f'<variant name="{name}"', '<variant name="Base"'),
        )


# --------------------------------------------------------------------------- variants


def bare_variant(text: str) -> str:
    """The same variant without props or parent file: what a worn mantle plays alongside its wearer."""
    text = re.sub(r"\n  <props>.*?</props>", "", text, flags=re.S)
    return re.sub(r'(<variant name="[^"]*") file="[^"]*"', r"\1", text)


SEX_LETTER = {"male": "m", "female": "f"}


def walk(file: str, speed: int = 20) -> list[str]:
    return [animation(file, "Walk", speed), animation(file, "Run", speed)]


def write_variants() -> list[str]:
    """Every tool-holding, carrying and action variant; returns their stems."""
    stems = []

    def put(stem: str, text: str) -> None:
        xml_file(VARIANTS / f"{stem}.xml", text)
        xml_file(CAPE_VARIANTS / f"{stem}.xml", bare_variant(text))
        stems.append(stem)

    knife, pick, hammer, sickle, maul = (
        TOOL.format(n) for n in ("knife", "pick_mine", "hammerstone", "sickle", "maul")
    )
    for sex, s in SEX_LETTER.items():
        # Felling: the adze held in both hands, vanilla's felling swing; one variant per adze. The swing in
        # the left hand leads with the prop's +X, the blade of the `_fell` meshes; carried to the tree, the
        # adze hangs as at rest (tools/blender/lbk_tools.py, `leading`).
        for adze in ("adze", "adze_heavy", "adze_flat"):
            tool = TOOL.format(f"{adze}_fell")
            if sex == "male":
                put(
                    f"approach_tree_{adze}",
                    variant(
                        "approach_tree",
                        [animation("biped/gatherer/idle_axe_01.dae", "Idle", 20), *walk("biped/gatherer/walk_axe.dae")],
                        {"weapon_L": TOOL.format(adze)},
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
        # Two motions, drawn again after each step a field worker takes (UnitAI_Fields.js): reaping, and
        # now and then plucking ears and weeds by hand. The ids keep a mantle (a prop) in the body's motion.
        put(
            f"gather_grain_sickle_{sex}",
            variant(
                "gather_grain",
                [
                    animation(REAP, "gather_grain", 100, id="reap", sound=0.3, frequency=3),
                    animation(
                        f"biped/gatherer/gather_fruit_{SEX_LETTER[sex]}.dae",
                        "gather_grain",
                        100,
                        id="pluck",
                        sound=0.0,
                        frequency=1,
                    ),
                ],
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
        # Shellfish (Cardial cockle beds): picked by hand into a basket on the back, bent as for fruit.
        put(
            f"gather_shellfish_{sex}",
            variant(
                "gather_shellfish",
                [animation(f"biped/gatherer/gather_fruit_{SEX_LETTER[sex]}.dae", "gather_shellfish", 100, sound=0.0)],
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
                "approach_shellfish",
                variant(
                    "approach_shellfish",
                    [
                        animation("biped/gatherer/idle_carry_grain_m.dae", "Idle", 20),
                        *walk("biped/citizen/walk_relax_m.dae"),
                    ],
                    {"back": "props/units/shuttle_basket_back.xml"},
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
        # Setting fire (the attack Fire, simulation/components/Attack_Fire.js): crouched at the foot of the
        # building as a builder works, a flame in the hand.
        put(
            f"attack_fire_{sex}",
            variant(
                "attack_fire",
                [animation("biped/citizen/build.dae", "attack_fire", 100 if sex == "male" else 70, event=0.5)],
                {"weapon_R": "particle/flame_jav.xml"},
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
    # The disc mace: one-handed side blows (vanilla's swordsman without a shield), not the adze's chop.
    side_blows = [
        animation(f"biped/infantry/swordsman/attack_melee_shieldarm_0{k}.dae", "attack_melee", 105, 0.5, f"attack{k}")
        for k in (1, 2, 3)
    ]
    # The spear: thrusts held low in both hands (vanilla's spearman without a shield, and its pikemen).
    thrusts = [
        animation("biped/infantry/spearman/attack_melee_01.dae", "attack_melee", 100, 0.5, "attack1"),
        animation("biped/infantry/pikeman/attack_melee_01.dae", "attack_melee", 110, 0.5, "attack2"),
        animation("biped/infantry/pikeman/attack_melee_02.dae", "attack_melee", 110, 0.5, "attack3"),
    ]
    # The copper dagger: the knife's stabs, quicker.
    quick_stabs = [
        animation(f"biped/infantry/knife/attack_melee_knife_{c}.dae", "attack_melee", 150, 0.5, f"attack{i + 1}")
        for i, c in enumerate("abc")
    ]
    for weapon, anims in (
        ("adze", swings),
        ("adze_flat", swings),
        ("adze_heavy", heavy),
        ("disc_mace", side_blows),
        ("club", heavy),
        ("spear", thrusts),
        ("dagger", quick_stabs),
    ):
        put(f"attack_melee_{weapon}", variant("attack_melee", anims, {"weapon_R": TOOL.format(weapon)}))
    put("attack_melee_knife", variant("attack_melee", stabs, {"weapon_R": knife}))
    # The thrusts and the side blows with whatever the body holds (derived actors, as attack_melee_held).
    put("attack_melee_thrust_held", variant("attack_melee", thrusts, None))
    put("attack_melee_side_held", variant("attack_melee", side_blows, None))
    # A spear carried at rest, point up (vanilla's spearman relaxed, without its shield).
    put(
        "spear_relax",
        variant(
            "Base",
            [
                animation("biped/infantry/spearman/idle_relax.dae", "Idle", 80),
                animation("biped/infantry/spearman/walk_relax.dae", "Walk", 30),
                animation("biped/infantry/spearman/run_relax.dae", "Run", 8),
                animation("biped/infantry/promotion.dae", "promotion", 80),
            ],
            None,
            frequency=1,
        ),
    )
    # A woman healing with a staff and nothing in her left hand: 0 A.D.'s female healer idles and walks with
    # the left hand raised before the chest, made to hold something; here the hands hang (its heal is kept).
    put(
        "healer_female_free",
        variant(
            "Base",
            [
                animation("biped/citizen/healing_f.dae", "Heal", 100),
                *(animation("biped/citizen/idle_relax_f.dae", "Idle", speed) for speed in (60, 62, 64)),
                *(animation("biped/citizen/walk_relax_f.dae", "Walk", speed) for speed in (25, 23)),
            ],
            None,
            parent="biped/base_healer.xml",
            frequency=1,
        ),
    )
    # The Dagger bearer stands ready, the dagger held forward (vanilla's swordsman without a shield): a
    # dagger hanging at the thigh does not show from the game's camera.
    put(
        "dagger_ready",
        variant(
            "Base",
            [
                *(animation(f"biped/infantry/swordsman/idle_ready_shieldarm_0{k}.dae", "Idle", 80) for k in (1, 2, 3)),
                animation("biped/citizen/walk_relax_m_aggresive.dae", "Walk", 30),
                animation("biped/citizen/run.dae", "Run", 5),
                animation("biped/infantry/promotion.dae", "promotion", 80),
            ],
            None,
            frequency=1,
        ),
    )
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
    # The throw of vanilla's biped/attack_ranged_javelinist.xml (JAVELIN), which the throwers play as is, for
    # their mantles only: without its javelins, which the mantle's mesh has no hand to hold.
    xml_file(
        CAPE_VARIANTS / f"{MANTLE_THROW}.xml",
        variant(
            "attack_ranged",
            [animation("biped/infantry/javelinist/attack_ranged.dae", "attack_ranged", 100, 0.5, load=0.75)],
            None,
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
    ("hair-medium brown", 2, "138 110 61"),
    ("hair-light brown", 1, "160 128 80"),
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


# Hair meshes of 0 A.D. that fit the Celtic faces' layout. Hair is not documented for any of the three
# cultures except the Yamnaya stelae (hair down the back, braids at the neck): every style is a hypothesis.
LONG = ("hair-long", "props/new/head_longhair.dae")
BEARD = ("beard", "props/new/head_beard_longhair.dae")  # long hair and a full beard
BEARD_SHORT = ("beard-short", "props/new/head_beard.dae")
BEARD_SMALL = ("beard-small", "props/new/head_beard_small.dae")
BEARD_WIDE = ("beard-wide", "props/new/head_beard_wide.dae")
BEARD_LARGE = ("beard-large", "props/new/head_beard_large.dae")
CROPPED = ("hair-cropped", "props/new/dude_head.dae")
GOATEE = ("goatee", "props/new/head_goatee.dae")
MOUSTACHE = ("hair-moustache", "props/new/head_vercingetorix.dae")  # long hair, a long moustache
TIED = ("hair-tied", "props/new/head_m_ponytail.dae")  # tied back at the nape
BRAID = ("hair-braid", "props/heads/m_beard_ponytail_01.dae")  # a beard, hair braided at the neck
BRAID_LONG = ("hair-braid-long", "props/heads/m_beard_ponytail_02.dae")
SIDE_KNOT = ("hair-side-knot", "props/heads/m_beard_suebian_01.dae")  # a beard, hair knotted at the side
SIDE_KNOT_2 = ("hair-side-knot-2", "props/heads/m_beard_suebian_02.dae")
KNOT = ("hair-knot", "props/new/head_mauryan_tall_hair.dae")  # a knot on the crown
TUFT = ("hair-tuft", "props/new/head_hero_chanakya.dae")  # a high tuft, the rest cropped
SPIKED = ("hair-spiked", "props/new/head_lime.dae")  # stiffened with clay or fat, standing
FEMALE_HAIR = [
    ("Hair-Bun", "props/new/dudette_head_a.dae"),
    ("Hair-Bun-Low", "props/new/dudette_head_b.dae"),
    ("Hair-Long", "props/new/head_boudicca.dae"),
    ("Hair-Short", "props/new/head_female_d.dae"),
]
STEPPE_FEMALE_HAIR = [("Hair-Long", "props/new/head_boudicca.dae"), ("Hair-Bun-Low", "props/new/dudette_head_b.dae")]

# The hair styles of each kind of person (the actor props/units/heads/neolithic/<name>.xml).
HAIR_SETS = {
    "farmer": [LONG, BEARD, BEARD_SHORT, BEARD_SMALL, CROPPED, TIED],  # adze-men, workers, carriers
    "tied": [TIED, BRAID, BRAID_LONG, KNOT, TUFT],  # bowmen: hair kept out of the bowstring
    "wild": [BEARD_LARGE, BEARD_WIDE, BEARD, SIDE_KNOT, MOUSTACHE],  # clubmen, axe-hammer warriors
    "knot": [KNOT, SIDE_KNOT, SIDE_KNOT_2],  # Disc-mace and Stone-mace bearers
    "tuft": [TUFT, SPIKED, KNOT],  # raiders, dart throwers, the Dagger bearer
    "bearded": [BEARD, BEARD_WIDE, BEARD_LARGE, BRAID],  # miners, champions, heroes
    "tryp": [CROPPED, BEARD_SMALL, GOATEE, LONG, TIED, BEARD_SHORT],  # Cucuteni-Trypillia men
    "steppe": [LONG, BEARD, BRAID, BRAID_LONG, MOUSTACHE, TIED],  # Yamnaya men: hair down the back
    "card": [TIED, CROPPED, BEARD_SHORT, LONG, BRAID, GOATEE],  # Cardial men: dark hair, short or tied
}


def write_heads() -> None:
    heads = {}
    for name, meshes in HAIR_SETS.items():
        heads[f"{name}_male"] = head_actor(meshes, MALE_FACES, HAIR)
        heads[f"ochre_{name}_male"] = head_actor(meshes, MALE_FACES, HAIR, ochre=True)
        heads[f"grey_{name}_male"] = head_actor(meshes, MALE_FACES, GREY_HAIR)
    heads |= {
        # One hair style each: the champions and heroes of Linear Pottery, the paddlers, the rider.
        "farmer_long_male": head_actor([LONG], MALE_FACES, HAIR),
        "tied_one_male": head_actor([TIED], MALE_FACES, HAIR),
        "ochre_knot_one_male": head_actor([KNOT], MALE_FACES, HAIR, ochre=True),
        "ochre_tuft_one_male": head_actor([TUFT], MALE_FACES, HAIR, ochre=True),
        "bearded_one_male": head_actor([BEARD], MALE_FACES, HAIR),
        "ochre_bearded_one_male": head_actor([BEARD], MALE_FACES, HAIR, ochre=True),
        "elder_male": head_actor([BEARD], MALE_FACES, GREY_HAIR),
        "female": head_actor(FEMALE_HAIR, FEMALE_FACES, HAIR),
        "ochre_female": head_actor(FEMALE_HAIR, OCHRE_FEMALE_FACES, HAIR, ochre=True),
        "steppe_female": head_actor(STEPPE_FEMALE_HAIR, FEMALE_FACES, HAIR),
        "elder_female": head_actor(FEMALE_HAIR, OCHRE_FEMALE_FACES, GREY_HAIR, ochre=True),
        "steppe_elder_female": head_actor(STEPPE_FEMALE_HAIR, OCHRE_FEMALE_FACES, GREY_HAIR, ochre=True),
    }
    for stale in (ACTORS / HEAD.format("x")).parent.glob("*.xml"):
        stale.unlink()
    for name, text in heads.items():
        xml_file(ACTORS / HEAD.format(name), text)


# --------------------------------------------------------------------------- people


@dataclass
class Person:
    """One actor: who, what is worn, what is held, what it does, and what changes from one person to the next."""

    sex: str
    head: str  # a head actor of write_heads (several hair styles, faces and hair colours)
    movement: str  # vanilla base variant (idle, walk, run, and for some promotion or heal)
    body: str = ""  # vanilla mesh under skeletal/new (default: the sex's tunic or dress)
    skins: tuple[str, ...] = ()  # textures of tools/build_skins.py, one picked per person (default: the sex's)
    mantle: tuple[str, ...] = ()  # keys of MANTLES, one worn, picked per person
    worn: dict[str, str] = field(default_factory=dict)  # attach point -> prop name (body variant)
    held: dict[str, str] = field(default_factory=dict)  # weapon_R / weapon_bow ... -> prop name
    # Groups of things some people wear and others do not: each a tuple of (frequency, {point: prop}), {} for
    # nothing; one choice per group and per person.
    options: tuple = ()
    adze: str = "adze"  # the felling tool, for gatherers
    melee: str | None = "adze"  # attack_melee variant stem, None if no melee
    ranged: bool = False
    attack: str = ""  # a vanilla attack variant file, for a thrown weapon
    gatherer: bool = False
    shellfish: bool = False  # also gathers shellfish (the Cardial cockle beds)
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
    "healer_female_free": "neolithic/biped/healer_female_free.xml",
    "trader": "biped/base_trader.xml",
    "spear": "neolithic/biped/spear_relax.xml",
    "ready": "neolithic/biped/dagger_ready.xml",
}

QUIVER = {"back": "quiver_back"}
NECK = {"male": "necklace_m", "female": "necklace_f"}
NOTHING: dict[str, str] = {}
POUCH = {"sheath_R": "pouch"}
BAND = {"helmet": "cord_band"}
HAIR_RING = {"helmet": "hair_ring"}
TEETH = {"bevor": "tooth_necklace"}
COPPER_BEADS = {"bevor": "copper_necklace"}
COPPER_RINGS = {"armpad_L": "copper_armring", "armpad_R": "copper_armring_R"}
VESSEL = {"sheath_L": "painted_vessel"}  # the Trypillia Healer's remedies
DARTS = {"back": "props/units/jav_bag.xml"}
DART = {"weapon_R": "props/units/weapons/jav.xml"}
JAVELIN = "biped/attack_ranged_javelinist.xml"
MANTLE_THROW = "attack_ranged_javelin"  # JAVELIN without its props, for the mantles (write_variants)
STONE_AXE = "props/units/neolithic/tryp/axe_hammer.xml"
COPPER_AXE = "props/units/neolithic/tryp/copper_axe.xml"
MACE = "yamn_mace"  # a copper club or a porphyrite mace head, drawn for each Mace-bearer


def sometimes(*choices) -> tuple:
    """An option group: a person wears nothing (weight `choices[0]`) or one of the (weight, props) after it."""
    none, *rest = choices
    return ((none, NOTHING), *rest)


def person(sex: str, head: str, movement: str, **kwargs) -> Person:
    if movement == "healer_female" and "weapon_L" not in kwargs.get("held", {}):
        movement = "healer_female_free"  # nothing to hold up in the left hand
    return Person(sex, head, MOVEMENT[movement], **kwargs)


def worker(sex: str, head: str, movement: str, **kwargs) -> Person:
    return person(sex, head, movement, gatherer=True, builder=True, **kwargs)


def bow(**kwargs) -> dict:
    return {"held": {"weapon_bow": "bow", "weapon_R": "props/units/weapons/arrow_back.xml"}, "ranged": True, **kwargs}


def series(prefix: str, count: int, first: int = 1) -> tuple[str, ...]:
    return tuple(f"{prefix}_{n:02d}" for n in range(first, first + count))


def ranked(civ: str, b: Person, a: dict, e: dict) -> dict[str, Person]:
    """A citizen soldier in three ranks, readable from the game's camera: the advanced rank wears a short
    mantle on the body, the elite a long one and a fur cap rimmed with pale fleece (RANK_SHAPES: by culture),
    and what `a` and `e` add (an ornament, ochre, a heavier weapon); the looks of the base rank vary in
    each."""

    def with_(extra: dict, mantle: tuple[str, ...], cap: bool = False) -> Person:
        changes = {k: v for k, v in extra.items() if k not in ("worn", "held", "options")}
        options = extra.get("options", b.options)
        worn = {**b.worn, **extra.get("worn", {})}
        if cap:  # nothing else on the head
            worn["helmet"] = "fur_cap"
            options = tuple(group for group in options if not any("helmet" in props for _w, props in group))
        return replace(
            b, mantle=mantle, worn=worn, held={**b.held, **extra.get("held", {})}, options=options, **changes
        )

    return {"b": b, "a": with_(a, WRAPS[civ]), "e": with_(e, LONGS[civ], cap=True)}


def soldiers(civ: str, stem: str, b: Person, a: dict, e: dict) -> dict[str, Person]:
    return {f"{civ}/{stem}_{rank}": p for rank, p in ranked(civ, b, a, e).items()}


# ---------------------------------------------------------------------------- Linear Pottery

LBK_TUNICS = series("lbk_tunic", 6)
LBK_DRESSES = series("lbk_dress", 6)
LBK_VESTS = series("lbk_vest", 6)
LBK_PELTS = series("lbk_pelt", 5)
TUNIC = {"body": "m_tunic_short", "skins": LBK_TUNICS}
LONG_TUNIC = {"body": "m_tunic_long", "skins": ("lbk_tunic_01", "lbk_tunic_02", "lbk_tunic_05", "lbk_tunic_06")}
LEATHER = {"body": "m_tunic_short", "skins": series("lbk_leather", 3)}
VEST = {"body": "m_pants", "skins": LBK_VESTS}
PAINTED = {"body": "m_pants", "skins": series("lbk_raider", 3)}
PELT = {"body": "m_tunic_short", "skins": LBK_PELTS}
MINER = {"body": "m_pants", "skins": series("lbk_miner", 3)}
SPONDYLUS = {"bevor": "necklace_m"}
BUCKLE = {"fauld": "buckle"}

PEOPLE: dict[str, Person] = {
    # Women: six dresses, four hair styles, a necklace on one in three, a pouch on one in four.
    "lbk/woman": worker(
        "female",
        "female",
        "female",
        skins=LBK_DRESSES,
        adze="adze_flat",
        melee="knife",
        options=(sometimes(2, (1, {"bevor": "necklace_f"})), sometimes(3, (1, POUCH))),
    ),
    # Adze-men: pale linen and bast tunics; Bowmen: hide vests on bare arms, hair tied back; Clubmen: skins
    # with the hair on, beards. Each rank: see `ranked`.
    **soldiers(
        "lbk",
        "adze",
        worker(
            "male",
            "farmer_male",
            "soldier",
            held={"weapon_R": "adze"},
            options=(sometimes(3, (1, POUCH)), sometimes(4, (1, BAND))),
            **TUNIC,
        ),
        {"worn": SPONDYLUS},
        {
            "worn": {**SPONDYLUS, **BUCKLE},
            "head": "ochre_farmer_male",
            "held": {"weapon_R": "adze_heavy"},
            "adze": "adze_heavy",
            "melee": "adze_heavy",
        },
    ),
    **soldiers(
        "lbk",
        "bow",
        worker(
            "male",
            "tied_male",
            "archer",
            worn=dict(QUIVER),
            melee="knife",
            options=(sometimes(2, (1, BAND)), sometimes(3, (1, POUCH))),
            **VEST,
            **bow(),
        ),
        {"worn": SPONDYLUS},
        {"worn": {**SPONDYLUS, **BUCKLE}, "head": "ochre_tied_male", "skins": series("lbk_vest_ochre", 3)},
    ),
    **soldiers(
        "lbk",
        "club",
        worker(
            "male",
            "wild_male",
            "soldier",
            held={"weapon_R": "club"},
            melee="club",
            options=(sometimes(2, (1, {"bevor": "tooth_necklace"})),),
            **PELT,
        ),
        {"worn": SPONDYLUS, "options": ()},
        {"worn": {**SPONDYLUS, **BUCKLE}, "head": "ochre_wild_male", "options": ()},
    ),
    # Champions: older men in leather under a wolf skin; painted linen and a fur for the Disc-mace bearers;
    # the raiders light and painted.
    "lbk/champion_adze": person(
        "male",
        "grey_bearded_male",
        "soldier",
        held={"weapon_R": "adze_heavy"},
        worn={**SPONDYLUS, **BUCKLE},
        melee="adze_heavy",
        mantle=("wolf",),
        **LEATHER,
    ),
    "lbk/champion_mace": person(
        "male",
        "ochre_knot_male",
        "soldier",
        held={"weapon_R": "disc_mace"},
        worn={**SPONDYLUS, **BUCKLE},
        melee="disc_mace",
        mantle=("fur", "fur_2"),
        body="m_tunic_short",
        skins=series("lbk_tunic_ochre", 3),
    ),
    "lbk/champion_bow": person(
        "male",
        "ochre_tuft_male",
        "archer",
        worn={**QUIVER, **SPONDYLUS},
        melee="knife",
        options=(sometimes(1, (1, {"helmet": "cord_band"})),),
        **PAINTED,
        **bow(),
    ),
    # Heroes: a mantle in the owner's colour and one large sign each.
    "lbk/hero_carpenter": person(
        "male",
        "bearded_one_male",
        "soldier",
        held={"weapon_R": "adze"},
        worn={**SPONDYLUS, "sheath_L": "tools_belt", "back": "maul_back"},
        mantle=("hero",),
        **LEATHER,
    ),
    "lbk/hero_armring": person(
        "male",
        "farmer_long_male",
        "soldier",
        held={"weapon_R": "adze_flat"},
        worn={"bevor": "pectoral", "armpad_L": "armring", "armpad_R": "armring_R", **BUCKLE},
        melee="adze_flat",
        mantle=("hero",),
        **LONG_TUNIC,
    ),
    "lbk/hero_raid_leader": person(
        "male",
        "ochre_bearded_one_male",
        "archer",
        worn={"back": "quiver_adze", **SPONDYLUS, "helmet": "headband"},
        melee=None,
        mantle=("hero",),
        **PAINTED,
        **bow(),
    ),
    # Support.
    "lbk/elder_male": person(
        "male",
        "grey_farmer_male",
        "healer_male",
        held={"weapon_R": "staff"},
        worn=dict(SPONDYLUS),
        melee=None,
        capture=False,
        mantle=("elder", "elder_2"),
        **LONG_TUNIC,
    ),
    "lbk/elder_female": person(
        "female",
        "elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn={"bevor": "necklace_f"},
        melee=None,
        capture=False,
        skins=LBK_DRESSES,
        mantle=("elder_f", "elder_f_2"),
    ),
    "lbk/carrier": person(
        "male",
        "farmer_male",
        "trader",
        held={"weapon_R": "staff"},
        worn={"back": "pack"},
        melee=None,
        capture=False,
        options=(sometimes(2, (1, SPONDYLUS)),),
        **TUNIC,
    ),
    # The Flint miner (all civilisations): chalk-dusted, his bag of nodules on the back, the antler pick
    # always in hand.
    "lbk/miner": worker(
        "male",
        "bearded_male",
        "male",
        held={"weapon_R": "pick"},
        worn={"back": "flint_bag"},
        melee=None,
        capture=False,
        options=(sometimes(2, (1, BAND)), sometimes(2, (1, POUCH))),
        **MINER,
    ),
    # Generic farmers (first import), for any template that wants a plain one.
    "lbk/unarmed_male": worker("male", "farmer_male", "male", melee="knife", **TUNIC),
    "lbk/unarmed_female": worker("female", "female", "female", adze="adze_flat", melee="knife", skins=LBK_DRESSES),
    "lbk/adze_male": worker("male", "farmer_male", "male", held={"weapon_R": "adze"}, **TUNIC),
    "lbk/adze_female": worker(
        "female",
        "female",
        "female",
        held={"weapon_R": "adze_flat"},
        adze="adze_flat",
        melee="adze_flat",
        skins=LBK_DRESSES,
    ),
    "lbk/bow_male": worker("male", "tied_male", "archer", worn=dict(QUIVER), melee="knife", **VEST, **bow()),
    "lbk/bow_female": worker(
        "female", "female", "archer_female", worn=dict(QUIVER), melee="knife", skins=LBK_DRESSES, **bow()
    ),
}

# ---------------------------------------------------------------------------- Cucuteni-Trypillia
# Pale flax for the households, red-brown cloth for the Axe-hammer Warriors, red lines painted on the bare
# arms and legs of Bowmen and Dart Throwers (the figurines' body lines), long tunics for the Spearmen,
# copper plates and beads for the Copper-axe Bearers, pottery spirals for the elite and the heroes.

TRYP_LONG = {"body": "m_tunic_long", "skins": series("tryp_long", 4)}
COPPER_LONG = {"body": "m_tunic_long", "skins": series("tryp_copper", 3)}

PEOPLE |= {
    "tryp/worker_male": worker(
        "male",
        "tryp_male",
        "male",
        melee="knife",
        body="m_tunic_short",
        skins=series("tryp_tunic", 5),
        options=(sometimes(3, (1, COPPER_BEADS)), sometimes(3, (1, POUCH))),
    ),
    "tryp/worker_female": worker(
        "female",
        "female",
        "female",
        adze="adze_flat",
        melee="knife",
        skins=series("tryp_dress", 5),
        options=(sometimes(2, (1, {"bevor": "copper_necklace_f"})),),
    ),
    **soldiers(
        "tryp",
        "axe_hammer",
        worker(
            "male",
            "bearded_male",
            "soldier",
            held={"weapon_R": STONE_AXE},
            melee="held",
            body="m_tunic_short",
            skins=series("tryp_warrior", 4),
            options=(sometimes(3, (1, POUCH)),),
        ),
        {"worn": COPPER_BEADS},
        {"worn": {**COPPER_BEADS, **COPPER_RINGS}, "skins": series("tryp_painted", 3)},
    ),
    **soldiers(
        "tryp",
        "bow",
        worker(
            "male",
            "tied_male",
            "archer",
            worn=dict(QUIVER),
            melee="knife",
            body="m_pants",
            skins=series("tryp_vest", 4),
            options=(sometimes(3, (1, POUCH)),),
            **bow(),
        ),
        {"worn": COPPER_BEADS},
        {"worn": {**COPPER_BEADS, **COPPER_RINGS}},
    ),
    **soldiers(
        "tryp",
        "dart",
        worker(
            "male",
            "tuft_male",
            "male",
            held=dict(DART),
            worn=dict(DARTS),
            melee=None,
            attack=JAVELIN,
            body="m_pants",
            skins=series("tryp_runner", 3),
        ),
        {"worn": COPPER_BEADS},
        {"worn": {**COPPER_BEADS, **COPPER_RINGS}},
    ),
    **soldiers(
        "tryp",
        "spear",
        worker(
            "male",
            "tryp_male",
            "spear",
            held={"weapon_R": "spear"},
            melee="spear",
            options=(sometimes(3, (1, COPPER_BEADS)),),
            **TRYP_LONG,
        ),
        {"options": ()},
        {"worn": COPPER_RINGS, "options": (), "skins": series("tryp_painted", 3), "body": "m_tunic_short"},
    ),
    "tryp/elder_male": person(
        "male",
        "grey_tryp_male",
        "healer_male",
        held={"weapon_R": "staff"},
        worn={**COPPER_BEADS, **VESSEL},
        melee=None,
        capture=False,
        mantle=("tryp_elder",),
        **TRYP_LONG,
    ),
    "tryp/elder_female": person(
        "female",
        "elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn={"bevor": "copper_necklace_f", **VESSEL},
        melee=None,
        capture=False,
        skins=series("tryp_dress", 5),
        mantle=("tryp_elder_f",),
    ),
    "tryp/copper_axe": person(
        "male",
        "bearded_male",
        "soldier",
        held={"weapon_R": COPPER_AXE},
        worn={**COPPER_BEADS, **COPPER_RINGS},
        melee="held",
        options=(sometimes(2, (1, HAIR_RING)),),
        **COPPER_LONG,
    ),
    "tryp/stone_mace": person(
        "male",
        "knot_male",
        "soldier",
        held={"weapon_R": "stone_mace"},
        worn=dict(COPPER_BEADS),
        melee="side_held",
        mantle=("tryp_champion",),
        body="m_tunic_short",
        skins=series("tryp_painted", 3),
    ),
    "tryp/hero_speaker": person(
        "male",
        "grey_tryp_male",
        "soldier",
        held={"weapon_R": "stone_mace"},
        worn={**COPPER_BEADS, **COPPER_RINGS},
        melee="side_held",
        mantle=("tryp_hero",),
        body="m_tunic_long",
        skins=("tryp_speaker",),
    ),
    "tryp/hero_axe_bearer": person(
        "male",
        "bearded_one_male",
        "soldier",
        held={"weapon_R": COPPER_AXE},
        worn={**COPPER_BEADS, **COPPER_RINGS, **HAIR_RING},
        melee="held",
        mantle=("tryp_hero",),
        **COPPER_LONG,
    ),
    "tryp/hero_keeper": person(
        "female",
        "elder_female",
        "healer_female",
        held={"weapon_R": "torch", "weapon_L": "figurine"},
        worn={"bevor": "copper_necklace_f"},
        melee=None,
        capture=False,
        skins=("tryp_dress_keeper",),
        mantle=("tryp_hero_f",),
    ),
}

# ---------------------------------------------------------------------------- Yamnaya
# Hide and fur, no woven cloth: light hides for the Herders, dark fur-rimmed vests on bare arms for the
# Archers, hair-on skins for the Axe-hammer warriors, long coats rimmed with fleece for the Staff herders,
# bare chests smeared with ochre for the Dart throwers and the Dagger bearers; hair long, braided at the
# neck; tooth pendants and spiral hair rings (the graves' ornaments).

YAMN_COAT = {"body": "m_tunic_long", "skins": series("yamn_coat", 4)}
TOOTH = {"bevor": "tooth_necklace"}

PEOPLE |= {
    "yamn/herder_male": worker(
        "male",
        "steppe_male",
        "male",
        held={"weapon_R": "staff"},
        melee="knife",
        body="m_tunic_short",
        skins=series("yamn_tunic", 5),
        options=(sometimes(2, (1, TOOTH)), sometimes(3, (1, HAIR_RING))),
    ),
    "yamn/herder_female": worker(
        "female",
        "steppe_female",
        "female",
        held={"weapon_R": "staff"},
        adze="adze_flat",
        melee="knife",
        skins=series("yamn_dress", 5),
        options=(sometimes(2, (1, {"bevor": "tooth_necklace_f"})),),
    ),
    **soldiers(
        "yamn",
        "archer",
        worker(
            "male",
            "steppe_male",
            "archer",
            worn=dict(QUIVER),
            melee="knife",
            body="m_tunic_short",
            skins=series("yamn_archer", 4),
            options=(sometimes(3, (1, HAIR_RING)),),
            **bow(),
        ),
        {"worn": TOOTH},
        {"worn": {**TOOTH, **HAIR_RING}, "head": "ochre_steppe_male", "options": ()},
    ),
    **soldiers(
        "yamn",
        "axe_hammer",
        worker(
            "male",
            "steppe_male",
            "soldier",
            held={"weapon_R": STONE_AXE},
            melee="held",
            body="m_tunic_short",
            skins=series("yamn_fur", 4),
            options=(sometimes(2, (1, TOOTH)),),
        ),
        {"options": (), "worn": TOOTH},
        {"options": (), "worn": {**TOOTH, **HAIR_RING}, "head": "ochre_steppe_male"},
    ),
    **soldiers(
        "yamn",
        "dart",
        worker(
            "male",
            "steppe_male",
            "male",
            held=dict(DART),
            worn=dict(DARTS),
            melee=None,
            attack=JAVELIN,
            body="m_pants",
            skins=series("yamn_runner", 3),
            options=(sometimes(2, (1, TOOTH)),),
        ),
        {"options": (), "worn": TOOTH},
        {"options": (), "worn": {**TOOTH, **HAIR_RING}, "head": "ochre_steppe_male"},
    ),
    **soldiers(
        "yamn",
        "staff",
        worker(
            "male",
            "steppe_male",
            "spear",
            held={"weapon_R": "crook"},
            melee="thrust_held",
            options=(sometimes(2, (1, TOOTH)),),
            **YAMN_COAT,
        ),
        {"options": (), "worn": TOOTH},
        {"options": (), "worn": {**TOOTH, **HAIR_RING}, "head": "ochre_steppe_male"},
    ),
    "yamn/elder_male": person(
        "male",
        "ochre_steppe_male",
        "healer_male",
        held={"weapon_R": "staff"},
        worn=dict(TOOTH),
        melee=None,
        capture=False,
        mantle=("yamn_elder",),
        **YAMN_COAT,
    ),
    "yamn/elder_female": person(
        "female",
        "steppe_elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn={"bevor": "tooth_necklace_f"},
        melee=None,
        capture=False,
        skins=series("yamn_dress", 5),
        mantle=("yamn_elder_f",),
    ),
    "yamn/mace": person(
        "male",
        "bearded_male",
        "soldier",
        held={"weapon_R": MACE},
        worn=dict(TOOTH),
        melee="held",
        mantle=("yamn_wolf",),
        options=(sometimes(1, (1, HAIR_RING)),),
        **YAMN_COAT,
    ),
    "yamn/copper_axe": person(
        "male",
        "steppe_male",
        "soldier",
        held={"weapon_R": COPPER_AXE},
        worn={**TOOTH, **COPPER_RINGS, **HAIR_RING},
        melee="held",
        mantle=("yamn_wrap_3",),
        body="m_tunic_short",
        skins=("yamn_tunic_03", "yamn_tunic_05", "yamn_tunic_02"),
    ),
    "yamn/dagger": person(
        "male",
        "ochre_tuft_male",
        "ready",
        held={"weapon_R": "dagger"},
        worn=dict(TOOTH),
        melee="dagger",
        body="m_pants",
        skins=series("yamn_raider", 3),
    ),
    "yamn/hero_kutuluk": person(
        "male",
        "bearded_one_male",
        "soldier",
        held={"weapon_R": "copper_club_hero"},
        worn={**TOOTH, **COPPER_RINGS},
        melee="held",
        mantle=("yamn_hero",),
        body="m_tunic_long",
        skins=("yamn_kutuluk",),
    ),
    "yamn/hero_utyevka": person(
        "male",
        "steppe_male",
        "soldier",
        held={"weapon_R": COPPER_AXE},
        worn={"bevor": "copper_necklace", **COPPER_RINGS, "helmet": "gold_rings"},
        melee="held",
        mantle=("yamn_hero_long",),
        body="m_tunic_long",
        skins=("yamn_utyevka",),
    ),
    "yamn/hero_pershin": person(
        "male",
        "grey_bearded_male",
        "soldier",
        held={"weapon_R": "smith_hammer"},
        worn={**TOOTH, "sheath_L": "mould_belt"},
        melee="held",
        mantle=("yamn_hero_short",),
        body="m_pants",
        skins=("yamn_pershin",),
    ),
    "yamn/hero_peschany": person(
        "female",
        "steppe_elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn={"bevor": "tooth_necklace_f", "helmet": "hair_ring_bone"},
        melee=None,
        capture=False,
        skins=("yamn_dress_02",),
        mantle=("yamn_hero_f",),
    ),
}

# ---------------------------------------------------------------------------- Cardial
# Grey bast and flax, brown leather, goat skins with the hair on; strings of shell beads (perforated Columbella,
# Cardium discs) on many; dark hair (docs/civs/cardial.md, section 14). No metal, no shield.

CARD_LONG = {"body": "m_tunic_long", "skins": series("card_long", 4)}
SHELLS = {"bevor": "necklace_m"}
SHELLS_F = {"bevor": "necklace_f"}
PADDLE = {"back": "paddle"}

PEOPLE |= {
    "card/woman": worker(
        "female",
        "female",
        "female",
        shellfish=True,
        skins=series("card_dress", 5),
        adze="adze_flat",
        melee="knife",
        options=(sometimes(1, (1, SHELLS_F)), sometimes(3, (1, POUCH))),
    ),
    **soldiers(
        "card",
        "bow",
        worker(
            "male",
            "card_male",
            "archer",
            worn=dict(QUIVER),
            melee="knife",
            body="m_pants",
            skins=series("card_vest", 4),
            options=(sometimes(1, (1, SHELLS)), sometimes(3, (1, BAND))),
            **bow(),
        ),
        {"worn": SHELLS, "options": (sometimes(3, (1, BAND)),)},
        {"worn": {**SHELLS, **BUCKLE}, "head": "ochre_card_male", "options": ()},
    ),
    **soldiers(
        "card",
        "spear",
        worker(
            "male",
            "card_male",
            "spear",
            held={"weapon_R": "spear"},
            melee="spear",
            options=(sometimes(1, (1, SHELLS)),),
            **CARD_LONG,
        ),
        {"worn": SHELLS, "options": ()},
        {"worn": {**SHELLS, **BUCKLE}, "head": "ochre_card_male", "options": ()},
    ),
    **soldiers(
        "card",
        "javelin",
        worker(
            "male",
            "tuft_male",
            "male",
            held=dict(DART),
            worn=dict(DARTS),
            melee=None,
            attack=JAVELIN,
            body="m_pants",
            skins=series("card_runner", 3),
            options=(sometimes(2, (1, SHELLS)),),
        ),
        {"worn": SHELLS, "options": ()},
        {"worn": {**SHELLS, **BUCKLE}, "head": "ochre_tuft_male", "options": ()},
    ),
    **soldiers(
        "card",
        "axe",
        worker(
            "male",
            "wild_male",
            "soldier",
            held={"weapon_R": STONE_AXE},
            melee="held",
            body="m_tunic_short",
            skins=series("card_goat", 3),
            options=(sometimes(2, (1, SHELLS)),),
        ),
        {"worn": SHELLS, "options": ()},
        {"worn": {**SHELLS, **BUCKLE}, "head": "ochre_wild_male", "options": ()},
    ),
    "card/champion_bow": person(
        "male",
        "grey_card_male",
        "archer",
        worn={**QUIVER, **SHELLS, **BUCKLE},
        melee="knife",
        mantle=("card_long_1", "card_long_2"),
        body="m_tunic_short",
        skins=series("card_leather", 2),
        **bow(),
    ),
    "card/champion_spear": person(
        "male",
        "ochre_bearded_male",
        "spear",
        held={"weapon_R": "spear"},
        worn={**SHELLS, **BUCKLE},
        melee="spear",
        gatherer=True,
        mantle=("card_aurochs",),
        body="m_tunic_short",
        skins=series("card_leather", 2),
    ),
    "card/hero_voyage_leader": person(
        "male",
        "bearded_one_male",
        "male",
        held=dict(DART),
        worn={**PADDLE, **SHELLS, **BUCKLE},
        melee=None,
        attack=JAVELIN,
        mantle=("card_hero",),
        body="m_tunic_short",
        skins=("card_leather_01",),
    ),
    "card/hero_draga_archer": person(
        "male",
        "ochre_tuft_one_male",
        "archer",
        worn={**QUIVER, **SHELLS, "helmet": "headband"},
        melee=None,
        mantle=("card_hero",),
        body="m_pants",
        skins=("card_archer_hero",),
        **bow(),
    ),
    "card/hero_elder_sarsa": person(
        "female",
        "elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn=dict(SHELLS_F),
        melee=None,
        capture=False,
        skins=("card_dress_elder",),
        mantle=("card_hero_f",),
    ),
    "card/elder_male": person(
        "male",
        "grey_card_male",
        "healer_male",
        held={"weapon_R": "staff"},
        worn=dict(SHELLS),
        melee=None,
        capture=False,
        mantle=("card_elder",),
        **CARD_LONG,
    ),
    "card/elder_female": person(
        "female",
        "elder_female",
        "healer_female",
        held={"weapon_R": "staff"},
        worn=dict(SHELLS_F),
        melee=None,
        capture=False,
        skins=series("card_dress", 5),
        mantle=("card_elder_f",),
    ),
    "card/carrier": person(
        "male",
        "card_male",
        "trader",
        held={"weapon_R": "staff"},
        worn={"back": "pack"},
        melee=None,
        capture=False,
        options=(sometimes(2, (1, SHELLS)),),
        **CARD_LONG,
    ),
}

LOOKS = {
    "male": ("skeletal/new/m_tunic_short.dae", LBK_TUNICS),
    "female": ("skeletal/new/f_dress.dae", LBK_DRESSES),
}


def resolve(name: str) -> str:
    """A prop name of lbk_tools, or a vanilla actor path as is."""
    return name if name.endswith(".xml") else TOOL.format(name)


def cape_actor(key: str) -> str:
    civ, name = key.split("/")
    return f"units/neolithic/{civ}/capes/{name}.xml"


def body_group(p: Person, key: str) -> str:
    mesh = f"skeletal/new/{p.body}.dae" if p.body else LOOKS[p.sex][0]
    lines = [prop("head", HEAD.format(p.head))]
    lines += [prop(point, resolve(actor)) for point, actor in {**p.worn, **p.held}.items()]
    if p.mantle:
        lines.append(prop("root", cape_actor(key)))
    body = "\n        ".join(lines)
    return (
        f"  <group>\n    <variant>\n      <mesh>{mesh}</mesh>\n      <props>\n        {body}\n      </props>\n"
        f"{NORMAL_SPEC}    </variant>\n  </group>\n"
    )


def skin_group(p: Person) -> str:
    stems = p.skins or LOOKS[p.sex][1]
    rows = "".join(texture_variant(stem, f"skeletal/neolithic/{stem}.png") for stem in stems)
    return f"  <group>\n{rows}  </group>\n"


def option_groups(key: str, p: Person) -> str:
    """One group per option: a variant per choice, named after the actor, with its weight."""
    out = ""
    stem = key.replace("/", "-")
    for g, choices in enumerate(p.options):
        rows = ""
        for k, (weight, worn) in enumerate(choices):
            name = f"{stem}-option{g}-{k}"
            if not worn:
                rows += f'    <variant frequency="{weight}" name="{name}"/>\n'
                continue
            lines = "\n        ".join(prop(point, resolve(actor)) for point, actor in worn.items())
            rows += (
                f'    <variant frequency="{weight}" name="{name}">\n      <props>\n        {lines}\n'
                "      </props>\n    </variant>\n"
            )
        out += f"  <group>\n{rows}  </group>\n"
    return out


def unit_actor(key: str, p: Person) -> str:
    movement, actions = behaviour(p, VARIANT)
    return (
        '<actor version="1">\n  <castshadow/>\n'
        + body_group(p, key)
        + skin_group(p)
        + option_groups(key, p)
        + "  <group>\n"
        + "\n".join(movement)
        + "\n  </group>\n  <group>\n"
        + "\n".join(actions)
        + "\n  </group>\n  <material>player_trans_norm_spec.xml</material>\n</actor>\n"
    )


def mantle_actor(p: Person) -> str:
    """The mantle a person wears: its mesh and hide (one of several, at random), and the person's variants
    without their props, so that the engine (which plays on a prop the animation of the parent's state, from
    the prop's own variants chosen by the parent's selections) moves it with the body."""
    movement, actions = behaviour(p, "neolithic/biped/cape/{}.xml")
    rows = "".join(
        f'    <variant frequency="1" name="Mantle-{m}">\n      <mesh>{MANTLES[m][0]}</mesh>\n      <textures>\n'
        f'        <texture file="props/neolithic/{MANTLES[m][1]}.png" name="baseTex"/>\n'
        '        <texture file="default_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n    </variant>\n"
        for m in p.mantle
    )
    return (
        '<actor version="1">\n  <castshadow/>\n'
        f"  <group>\n{rows}  </group>\n"
        + "  <group>\n"
        + "\n".join(movement)
        + "\n  </group>\n  <group>\n"
        + "\n".join(actions)
        + "\n  </group>\n  <material>player_trans_norm_spec.xml</material>\n</actor>\n"
    )


def behaviour(p: Person, pattern: str) -> tuple[list[str], list[str]]:
    """The movement and action variant lines of a person (`pattern` places the mod's variant files)."""
    v = lambda stem: f'    <variant file="{pattern.format(stem)}"/>'  # noqa: E731
    movement = [f'    <variant file="{p.movement}"/>']
    actions = ['    <variant frequency="1" name="Idle"/>']
    if p.capture:
        actions.append('    <variant file="biped/attack_capture.xml"/>')
        actions.append(v(f"attack_fire_{p.sex}"))
    if p.melee:
        actions.append(v(f"attack_melee_{p.melee}"))
    if p.ranged:
        actions.append(v("attack_ranged_bow"))
    if p.attack:
        # A mantle throws with its wearer, but holds no javelin (its mesh has no weapon_R point).
        actions.append(f'    <variant file="{p.attack}"/>' if pattern == VARIANT else v(MANTLE_THROW))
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
        if p.shellfish:
            movement += [v("approach_shellfish")]
            actions += [v(f"gather_shellfish_{sex}")]
    if p.builder:
        actions.append(v(f"build_{p.sex}"))
    actions += [v("collecting_treasure"), v("death")]
    return movement, actions


def write_units() -> None:
    for key, p in PEOPLE.items():
        civ, name = key.split("/")
        xml_file(UNITS / civ / f"{name}.xml", unit_actor(key, p))
        if p.mantle:
            xml_file(ACTORS / cape_actor(key), mantle_actor(p))


def write_boat_crew() -> None:
    """The dugouts' crews (actors structures/neolithic/dugout.xml and card_dugout_*.xml): people kneeling in the
    hollow (two, four in the Cardial Long dugout), in 0 A.D.'s
    Han fisherman's poses, who paddle on alternate sides as two people in a canoe do: the bow paddler on the
    left (the paddle in the left hand, vanilla's animations), the stern paddler on the right (their mirror,
    tools/build_paddling.py). When the boat gathers fish, the bow paddler casts a net (vanilla's fisherman's
    cast and net: fishing gear is not reported, a net is a hypothesis; cords are found)."""
    paddle = TOOL.format("paddle_row")
    for side, hand, other, suffix in (
        ("left", "weapon_L", "weapon_R", ""),
        ("right", "weapon_R", "weapon_L", "_right"),
    ):
        folder = "biped/fisher" if side == "left" else "neolithic/paddler"
        xml_file(
            VARIANTS / f"paddler_{side}.xml",
            variant(
                "Base",
                [
                    *(animation(f"{folder}/han_idle_0{k}{suffix}.dae", "Idle", 35, id=f"idle{k}") for k in (1, 2, 3)),
                    animation(f"{folder}/han_move{suffix}.dae", "Walk", 8, id="walk1"),
                    animation(f"{folder}/han_move{suffix}.dae", "Run", 8, id="run1"),
                ],
                {hand: paddle, other: ""},
            ),
        )
    xml_file(
        VARIANTS / "paddler_fishing.xml",
        variant(
            "gather_fish",
            [animation("biped/fisher/hele_gather_fish.dae", "gather_fish", 120)],
            {"weapon_R": "props/units/tools/fishing_net_hele.xml", "weapon_L": ""},
        ),
    )
    # The crews: Linear Pottery farmers (the LBK dugout), Cardial men (the La Marmotta canoes).
    crews = {"lbk": (LOOKS["male"][0], "farmer_male", PEOPLE["lbk/unarmed_male"])}
    runner = PEOPLE["card/javelin_b"]
    crews["card"] = (f"skeletal/new/{runner.body}.dae", "card_male", runner)
    for civ, (mesh, head, person) in crews.items():
        for side in ("left", "right"):
            fishing = f'    <variant file="{VARIANT.format("paddler_fishing")}"/>\n' if side == "left" else ""
            xml_file(
                UNITS / f"{civ}/paddler_{side}.xml",
                '<actor version="1">\n  <castshadow/>\n'
                f"  <group>\n    <variant>\n      <mesh>{mesh}</mesh>\n      <props>\n"
                f"        {prop('head', HEAD.format(head))}\n      </props>\n"
                f"{NORMAL_SPEC}    </variant>\n  </group>\n"
                + skin_group(person)
                + f'  <group>\n    <variant file="{VARIANT.format(f"paddler_{side}")}"/>\n  </group>\n'
                + '  <group>\n    <variant frequency="1" name="Idle"/>\n'
                + fishing
                + "  </group>\n"
                + "  <material>player_trans_norm_spec.xml</material>\n</actor>\n",
            )
    # The boats (meshes: tools/blender/dugout.py, tools/blender/card_dugouts.py); the bow paddler on the left, then
    # the sides alternate.
    pair = ("paddler_front", "paddler_back")
    boats = {
        "dugout": ("lbk", pair),
        "card_dugout_fishing": ("card", pair),
        "card_dugout_trade": ("card", pair),
        "card_dugout_long": ("card", ("paddler_1", "paddler_2", "paddler_3", "paddler_4")),
    }
    fish = f"        {prop('catch', 'props/fauna/fish_captured.xml')}\n"
    for name, (civ, points) in boats.items():
        sides = ("left", "right")
        crew = "".join(
            f"        {prop(point, f'units/neolithic/{civ}/paddler_{sides[k % 2]}.xml')}\n"
            for k, point in enumerate(points)
        )
        xml_file(
            ACTORS / f"structures/neolithic/{name}.xml",
            '<actor version="1">\n  <castshadow/>\n  <float/>\n'
            '  <group>\n    <variant frequency="1" name="Dugout">\n'
            f"      <mesh>structural/neolithic/{name}.dae</mesh>\n"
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
    capes = [path for civ in CIVS for path in (UNITS / civ / "capes").glob("*.xml")]
    for stale in [*VARIANTS.glob("*.xml"), *CAPE_VARIANTS.glob("*.xml"), *capes]:  # all generated here
        stale.unlink()
    write_props()
    write_variants()
    write_heads()
    write_units()
    write_boat_crew()


if __name__ == "__main__":
    main()
