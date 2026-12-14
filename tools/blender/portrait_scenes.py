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


REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATES = REPO / "mod/simulation/templates"

# Templates without a portrait of their own: the ditch lengths show the medium one, the wall set and the
# removed flint camp none. Any other template whose actor is its parent's keeps the parent's icon.
SHARED = {
    "structures/lbk/ditch_short",
    "structures/lbk/ditch_long",
    "structures/lbk/wallset_ditch",
    "structures/lbk/flint_camp",
}

# Templates of other civilisations given a portrait here: vehicles whose models are made in this repository.
EXTRA = (
    "units/yamn/support_wagon",
    "units/yamn/support_wagon_tilt",
    "units/yamn/support_trader",
    "units/tryp/support_trader",
)
VEHICLE_VIEW = {"azimuth": -125, "elevation": 24, "lens": 70, "margin": 0.03}

UNIT_VIEW = {"azimuth": -25, "elevation": 6, "lens": 90, "crop_bottom": 0.3, "margin": 0.04}
ANIMAL_VIEW = {"azimuth": -60, "elevation": 14, "lens": 80, "margin": 0.05}
STRUCTURE_VIEW = {"azimuth": -38, "elevation": 30, "lens": 50, "margin": 0.04}

ANIMALS = ("cow", "goat", "pig", "sheep", "herd_dog")
HERO_VIEW = {**UNIT_VIEW, "crop_bottom": 0.42}
# Light linen clothes burn out under the technology icons' key light.
LIGHTS = {"units": {"key": 0.7, "fill": 0.8}}

# The moment each soldier is shown in: (template name pattern, animation, fraction of the animation).
# Melee soldiers raise their weapon; bowmen stand idle with the bow, everyone else is idle.
POSES = [
    (r"bow|raid_leader", "idle", 0.0),
    (r"adze|mace|carpenter|armring", "attack_melee", 0.2),
]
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
            if kind == "structures":
                view = STRUCTURE_VIEW
            elif f.stem in ANIMALS or f.stem.startswith("ship"):
                view = ANIMAL_VIEW
            else:
                view = HERO_VIEW if f.stem.startswith("hero") else UNIT_VIEW
            pose = next(((a, t) for p, a, t in POSES if kind == "units" and re.search(p, f.stem)), ("idle", 0.0))
            out.append((f"{kind}/lbk/{stem}.png", actor, view, kind, pose))
    for name in EXTRA:
        actor = template_actor(assets, name)
        if actor:
            out.append((f"{name}.png", actor, VEHICLE_VIEW, "units", ("idle", 0.0)))
    return out


def build(assets, actor, kind, pose=("idle", 0.0)):
    objects = _load(assets, actor, kind, pose)
    for obj in objects:
        if obj.get("decal"):
            obj["nofit"] = True
    return objects


def _load(assets, actor, kind, pose):
    if kind == "units":
        return actor_lib.load_actor(
            assets, actor, prefer=("idle", "alive", "base", *ANIMAL_LOOKS), animation=pose[0], frame=pose[1]
        )
    return actor_lib.load_actor(assets, actor, prefer=("alive", "base", "idle"), animation="idle", frame=0.0)
