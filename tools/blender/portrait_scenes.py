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

UNIT_VIEW = {"azimuth": -25, "elevation": 6, "lens": 90, "crop_bottom": 0.3, "margin": 0.04}
ANIMAL_VIEW = {"azimuth": -60, "elevation": 14, "lens": 80, "margin": 0.05}
STRUCTURE_VIEW = {"azimuth": -38, "elevation": 30, "lens": 50, "margin": 0.04}

ANIMALS = ("cow", "goat", "pig", "sheep", "herd_dog")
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
    """The actor a template shows, following its parents."""
    seen = 0
    while name and seen < 20:
        root = _read_template(assets, name)
        if root is None:
            return None
        actor = root.findtext("VisualActor/Actor")
        if actor:
            return actor.strip()
        name = root.get("parent")
        if name and "|" in name:
            name = name.split("|")[-1]
        seen += 1
    return None


def portraits(assets):
    """[(icon path under portraits/, actor, view, kind)] for every template that gets its own portrait."""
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
                view = UNIT_VIEW
            out.append((f"{kind}/lbk/{stem}.png", actor, view, kind))
    return out


def build(assets, actor, kind):
    objects = _load(assets, actor, kind)
    for obj in objects:
        if obj.get("decal"):
            obj["nofit"] = True
    return objects


def _load(assets, actor, kind):
    if kind == "units":
        return actor_lib.load_actor(
            assets, actor, prefer=("idle", "alive", "base", *ANIMAL_LOOKS), animation="idle", frame=0.0
        )
    return actor_lib.load_actor(assets, actor, prefer=("alive", "base", "idle"), animation="idle", frame=0.0)
