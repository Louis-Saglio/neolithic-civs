"""Unit and structure portraits: each Linear Pottery template's actor, rendered as the game shows it.

The actor is the template's VisualActor/Actor, looked up through the template's
parents (the mod's templates first, then 0 A.D.'s), so a new model gives a new
portrait on the next run. Templates that share their parent's portrait (the
ranks of a unit, the house-trained Woman, the ditch lengths) are left out and
inherit the parent's <Icon>.
"""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import actor_lib
import bpy
from mathutils import Matrix, Vector


REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATES = REPO / "mod/simulation/templates"

# Templates without a portrait of their own: the ditch lengths show the medium one, the wall set and the
# removed flint camp none. Any other template whose actor is its parent's keeps the parent's icon.
SHARED = {
    "structures/lbk/ditch_short",
    "structures/lbk/ditch_long",
    "structures/lbk/wallset_ditch",
    "structures/lbk/flint_camp",
    "structures/tryp/ditch_short",
    "structures/tryp/ditch_long",
    "structures/tryp/wallset_ditch",
    "structures/card/palisade_short",
    "structures/card/palisade_long",
    "structures/card/wallset_palisade",
}
# Civilisations whose structures are all modelled in this repository: each gets its structure portraits from
# its actors, as Linear Pottery's (the units of the others are listed in EXTRA).
STRUCTURE_CIVS = ("tryp", "card")

# Templates of other civilisations given a portrait here (models made in this repository), with how each is
# framed: vehicles from behind, people as busts (BUSTS, keyed by "<civ>/<stem>" or by stem), animals and
# riders whole.
EXTRA = {
    "units/yamn/support_wagon": "vehicle",
    "units/yamn/support_wagon_tilt": "vehicle",
    "units/yamn/support_trader": "vehicle",
    "units/yamn/support_shelter_wagon": "vehicle",
    "units/tryp/support_trader": "vehicle",
    "units/tryp/support_sledge": "vehicle",
    "units/tryp/infantry_spear_b": "bust",
    "units/tryp/champion_stone_mace": "bust",
    "units/tryp/support_flint_miner": "bust",
    "units/yamn/infantry_staff_b": "bust",
    "units/yamn/champion_dagger": "bust",
    "units/yamn/pack_dog": "animal",
    "units/yamn/cavalry_herder": "animal",
    "units/yamn/sheep": "animal",
    "units/card/goat": "animal",
    # The people of Cucuteni-Trypillia and Yamnaya, each class and rank its own actor (tools/build_actors.py).
    **{
        f"units/{civ}/{stem}": "bust"
        for civ, stems in (
            (
                "tryp",
                (
                    "support_worker",
                    "support_healer",
                    "infantry_spear_a",
                    "infantry_spear_e",
                    "champion_copper_axe",
                    "hero_axe_bearer",
                    "hero_keeper",
                    "hero_speaker",
                    *(f"infantry_{t}_{r}" for t in ("axe_hammer", "bow", "dart") for r in "bae"),
                ),
            ),
            (
                "yamn",
                (
                    "support_herder",
                    "support_healer",
                    "infantry_staff_a",
                    "infantry_staff_e",
                    "champion_copper_axe",
                    "champion_mace",
                    "hero_kutuluk",
                    "hero_pershin",
                    "hero_peschany",
                    "hero_utyevka",
                    *(f"infantry_{t}_{r}" for t in ("axe_hammer", "bow", "dart") for r in "bae"),
                ),
            ),
            (
                "card",
                (
                    "support_female_citizen",
                    "support_healer",
                    "support_trader",
                    "champion_bow",
                    "champion_spear",
                    "hero_voyage_leader",
                    "hero_elder_sarsa",
                    "hero_draga_archer",
                    *(f"infantry_{t}_{r}" for t in ("axe", "bow", "javelin", "spear") for r in "bae"),
                ),
            ),
        )
        for stem in stems
    },
}
VEHICLE_VIEW = {"azimuth": -125, "elevation": 24, "lens": 70, "margin": 0.03}

UNIT_VIEW = {"azimuth": -25, "elevation": 6, "lens": 90, "margin": 0.04}
ANIMAL_VIEW = {"azimuth": -60, "elevation": 14, "lens": 80, "margin": 0.05}
# Structures of other civilisations given a portrait of their own actor (models made in this repository), in the
# view of the Linear Pottery structures. The Yamnaya Great kurgan and Exchange ground keep a modelled scene
# (`structure()` in tech_icons.py).
EXTRA_STRUCTURES = tuple(
    f"structures/yamn/{stem}"
    for stem in (
        "civil_centre",
        "wagon_camp",
        "mat_tent",
        "pit_house",
        "feasting_ground",
        "smiths_hearth",
        "central_place",
        "stela",
        "kurgan",
        "stock_pen",
    )
)

STRUCTURE_VIEW = {"azimuth": -38, "elevation": 30, "lens": 50, "margin": 0.04}

ANIMALS = ("cow", "goat", "pig", "sheep", "herd_dog", "pack_dog")
# Light linen clothes burn out under the technology icons' key light.
LIGHTS = {"units": {"key": 0.7, "fill": 0.8}}

# People are shown as busts, as 0 A.D.'s portraits are: the head and shoulders fill the frame, with
# what tells the unit apart beside them (the weapon's head, the mantle, the pack). Each unit has its
# own moment and angle, so that no two portraits are the same picture:
# template stem -> (animation, fraction of it, camera azimuth, elevation, depth of the bust below the
# top of the head in mesh units (a person is 3.85), horizontal reach kept round the head).
BUSTS = {
    "support_female_citizen": ("idle", 0.0, -22, 8, 1.5, 0.9),
    "infantry_adze_b": ("attack_melee", 0.22, -28, 6, 1.55, 1.2),
    "infantry_adze_a": ("idle", 0.0, 28, 8, 1.5, 1.0),
    "infantry_adze_e": ("attack_melee", 0.12, -40, 10, 1.6, 1.3),
    "infantry_bow_b": ("attack_ranged", 0.5, -38, 6, 1.5, 1.3),
    "infantry_bow_a": ("attack_ranged", 0.35, -32, 8, 1.5, 1.3),
    "infantry_bow_e": ("idle", 0.0, 22, 8, 1.6, 1.0),
    "champion_infantry_adze": ("attack_melee", 0.2, -20, 12, 1.6, 1.3),
    "champion_infantry_mace": ("attack_melee", 0.3, 30, 8, 1.6, 1.3),
    "champion_infantry_bow": ("attack_ranged", 0.6, -18, 6, 1.55, 1.3),
    "hero_carpenter": ("idle", 0.0, 62, 14, 1.55, 1.2),
    "hero_armring": ("idle", 0.0, -12, 6, 1.6, 1.1),
    "hero_raid_leader": ("idle", 0.0, 34, 10, 1.5, 1.2),
    "support_healer": ("idle", 0.0, -30, 8, 1.6, 1.2),
    "support_trader": ("walk", 0.3, 55, 10, 1.7, 1.2),
    "support_flint_miner": ("idle", 0.0, -35, 10, 1.7, 1.3),
    "infantry_club_b": ("attack_melee", 0.25, -30, 8, 1.6, 1.3),
    "infantry_club_a": ("idle", 0.0, 32, 8, 1.55, 1.2),
    "infantry_club_e": ("attack_melee", 0.15, -45, 10, 1.6, 1.3),
    "tryp/support_flint_miner": ("gather_ore", 0.3, 40, 12, 1.7, 1.3),
    "tryp/infantry_spear_b": ("idle", 0.0, -24, 8, 1.6, 1.4),
    "tryp/champion_stone_mace": ("attack_melee", 0.3, -30, 8, 1.6, 1.3),
    "yamn/infantry_staff_b": ("idle", 0.0, 28, 8, 1.6, 1.4),
    "yamn/champion_dagger": ("attack_melee", 0.35, -35, 8, 1.55, 1.2),
    "card/infantry_spear_b": ("idle", 0.0, -24, 8, 1.6, 1.4),
    "card/infantry_spear_a": ("idle", 0.0, 26, 8, 1.6, 1.4),
    "card/infantry_spear_e": ("attack_melee", 0.3, -34, 10, 1.6, 1.4),
    "card/infantry_javelin_b": ("idle", 0.0, -30, 8, 1.55, 1.2),
    "card/infantry_javelin_a": ("idle", 0.0, 30, 8, 1.55, 1.2),
    "card/infantry_javelin_e": ("idle", 0.0, -12, 10, 1.6, 1.2),
    "card/infantry_axe_b": ("attack_melee", 0.25, -30, 8, 1.6, 1.3),
    "card/infantry_axe_a": ("idle", 0.0, 32, 8, 1.55, 1.2),
    "card/infantry_axe_e": ("attack_melee", 0.15, -45, 10, 1.6, 1.3),
    "card/champion_bow": ("attack_ranged", 0.6, -18, 6, 1.55, 1.3),
    "card/champion_spear": ("idle", 0.0, -30, 8, 1.6, 1.4),
    "card/hero_voyage_leader": ("idle", 0.0, 40, 10, 1.6, 1.3),
    "card/hero_draga_archer": ("attack_ranged", 0.4, -28, 8, 1.55, 1.3),
    "card/hero_elder_sarsa": ("idle", 0.0, -20, 8, 1.6, 1.1),
}
# Variants of vanilla animals that look like Neolithic stock (no black-and-white dairy breeds).
ANIMAL_LOOKS = ("beige", "cattle_horned")


def _read_template(assets, name):
    data, _ = assets.find(f"simulation/templates/{name}.xml")
    if data is None:
        return None
    text = data.decode("utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return ET.fromstring(text)


def template_parent(assets, name):
    root = _read_template(assets, name)
    parent = root.get("parent") if root is not None else None
    return parent.split("|")[-1] if parent else None


def template_actor(assets, name):
    """The actor a template shows, following its parents (`{phenotype}`: the template's first phenotype)."""
    seen = 0
    phenotype = None
    while name and seen < 20:
        root = _read_template(assets, name)
        if root is None:
            return None
        phenotype = phenotype or (root.findtext("Identity/Phenotype") or "").split()[:1]
        actor = root.findtext("VisualActor/Actor")
        if actor:
            return actor.strip().replace("{phenotype}", (phenotype or ["male"])[0])
        name = root.get("parent")
        if name and "|" in name:
            name = name.split("|")[-1]
        seen += 1
    return None


def template_phenotypes(assets, name):
    """The template's phenotypes, following its parents (the first that lists any)."""
    seen = 0
    while name and seen < 20:
        root = _read_template(assets, name)
        if root is None:
            return []
        phenotypes = (root.findtext("Identity/Phenotype") or "").split()
        if phenotypes:
            return phenotypes
        name = root.get("parent")
        if name and "|" in name:
            name = name.split("|")[-1]
        seen += 1
    return []


def couple(assets, name, actor):
    """A unit both female and male shows a couple, as 0 A.D.'s citizens do: (female actor, male actor)."""
    phenotypes = template_phenotypes(assets, name)
    if "female" in phenotypes and "male" in phenotypes and actor.endswith("_female.xml"):
        return (actor, actor[: -len("_female.xml")] + "_male.xml")
    return actor


def portraits(assets):
    """[(icon path under portraits/, actor, view, kind, (animation, frame))] for every template with a portrait."""
    out = []
    for kind in ("units", "structures"):
        for f in sorted((TEMPLATES / kind / "lbk").glob("*.xml")):
            name = f"{kind}/lbk/{f.stem}"
            if name in SHARED:
                continue
            actor = template_actor(assets, name)
            if not actor:
                continue
            parent = template_parent(assets, name)
            if parent and parent.startswith(f"{kind}/lbk/") and template_actor(assets, parent) == actor:
                continue
            stem = re.sub(r"_b$", "", f.stem)
            pose = ("idle", 0.0)
            if kind == "structures":
                view = STRUCTURE_VIEW
            elif f.stem in ANIMALS or f.stem.startswith("ship"):
                view = ANIMAL_VIEW
            else:
                anim, frame, azimuth, elevation, depth, reach = BUSTS.get(f.stem, ("idle", 0.0, -25, 8, 1.6, 1.1))
                view = {**UNIT_VIEW, "azimuth": azimuth, "elevation": elevation}
                pose = (anim, frame, depth, reach)
            out.append((f"{kind}/lbk/{stem}.png", actor, view, kind, pose))
    for name in EXTRA_STRUCTURES:
        actor = template_actor(assets, name)
        if actor:
            out.append((f"{name}.png", actor, STRUCTURE_VIEW, "structures", ("idle", 0.0)))
    for civ in STRUCTURE_CIVS:
        for f in sorted((TEMPLATES / "structures" / civ).glob("*.xml")):
            name = f"structures/{civ}/{f.stem}"
            actor = template_actor(assets, name)
            if name in SHARED or not actor or not actor.startswith("structures/neolithic/"):
                continue
            parent = template_parent(assets, name)
            if parent and parent.startswith(f"structures/{civ}/") and template_actor(assets, parent) == actor:
                continue
            out.append((f"structures/{civ}/{f.stem}.png", actor, STRUCTURE_VIEW, "structures", ("idle", 0.0)))
    for name, framing in EXTRA.items():
        actor = template_actor(assets, name)
        if not actor:
            continue
        civ, stem = name.split("/")[1:]
        icon = f"units/{civ}/{re.sub(r'_b$', '', stem)}.png"
        if framing == "vehicle":
            out.append((icon, actor, VEHICLE_VIEW, "units", ("idle", 0.0)))
        elif framing == "animal":
            out.append((icon, actor, ANIMAL_VIEW, "units", ("idle", 0.0)))
        else:
            anim, frame, azimuth, elevation, depth, reach = BUSTS.get(
                f"{civ}/{stem}", BUSTS.get(stem, ("idle", 0.0, -25, 8, 1.6, 1.1))
            )
            out.append(
                (
                    icon,
                    couple(assets, name, actor),
                    {**UNIT_VIEW, "azimuth": azimuth, "elevation": elevation},
                    "units",
                    (anim, frame, depth, reach),
                )
            )
    return out


# A couple's two people: the woman on the left and in front, the man half a step behind her shoulder.
COUPLE_PLACES = (Vector((-0.42, -0.12, 0.0)), Vector((0.42, 0.2, 0.0)))


def build(assets, actor, kind, pose=("idle", 0.0)):
    if isinstance(actor, tuple):
        people = []
        for one, place in zip(actor, COUPLE_PLACES, strict=True):
            objects = _load(assets, one, kind, pose[:2])
            for obj in objects:
                obj.matrix_world = Matrix.Translation(place) @ obj.matrix_world
            people.append(objects)
        if len(pose) > 2:
            bust(
                [obj for objects in people for obj in objects],
                *pose[2:],
                heads=[o[1] if len(o) > 1 else o[0] for o in people],
            )
        return [obj for objects in people for obj in objects]
    objects = _load(assets, actor, kind, pose[:2])
    for obj in objects:
        if obj.get("decal"):
            obj["nofit"] = True
    if len(pose) > 2:
        bust(objects, *pose[2:])
    return objects


def bust(objects, depth, reach, heads=None):
    """Frame a person's head and shoulders: the camera fits a vertex-only helper (it renders nothing)
    spanning every surface point from `depth` below the top of the head to just above it, within
    `reach` of the head sideways; the meshes themselves are left out of the fit. `heads`: the heads of
    several people framed together (a couple), each with its own reach."""
    heads = heads or [objects[1] if len(objects) > 1 else objects[0]]  # the body, then its first prop, the head
    centres = []
    tops = []
    for head in heads:
        head_points = [head.matrix_world @ v.co for v in head.data.vertices]
        tops.extend(p.z for p in head_points)
        centres.append(sum(head_points, Vector()) / len(head_points))
    top = max(tops)
    lo, hi = top - depth, top + 0.12
    points = []
    for obj in objects:
        obj["nofit"] = True
        for v in obj.data.vertices:
            p = obj.matrix_world @ v.co
            if lo <= p.z <= hi and any((p.xy - centre.xy).length <= reach for centre in centres):
                points.append(p)
    xs, ys, zs = [p.x for p in points], [p.y for p in points], [p.z for p in points]
    corners = [(x, y, z) for x in (min(xs), max(xs)) for y in (min(ys), max(ys)) for z in (min(zs), max(zs))]
    data = bpy.data.meshes.new("bust_fit")
    data.from_pydata(corners, [], [])
    helper = bpy.data.objects.new("bust_fit", data)
    bpy.context.scene.collection.objects.link(helper)


def _load(assets, actor, kind, pose):
    if kind == "units":
        return actor_lib.load_actor(
            assets, actor, prefer=("idle", "alive", "base", "necklace", *ANIMAL_LOOKS), animation=pose[0], frame=pose[1]
        )
    return actor_lib.load_actor(assets, actor, prefer=("alive", "base", "idle"), animation="idle", frame=0.0)
