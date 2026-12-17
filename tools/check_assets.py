#!/usr/bin/env python3
"""Static check of the files the engine only loads lazily (and may crash on).

    tools/check_assets.py

Reports, against the installed public.zip plus mod/:
  - every resource code without art/textures/cursors/action-return-<code>.png
  - every resource subtype without action-gather-<subtype>.png and its GUI icon
  - every template <Icon> without art/textures/ui/session/portraits/<icon>
  - every technology icon without art/textures/ui/session/portraits/technologies/<icon>
  - every aura overlay icon that does not exist
  - every actor named by a template (VisualActor/Actor, FoundationActor) that does not exist
  - every playable civilisation without its rally point template and flag actor
    (special/rallypoint asks for props/special/common/<civ>_waypoint_flag.xml)
  - every variant file, prop actor, mesh, texture and animation file that an
    actor or variant of mod/ names and that does not exist
  - every action a unit template of mod/ can do without its animation in the
    unit's actor (see `required_animations`): the engine then plays the idle
    animation, so a unit that gathers, builds, heals or fights stands still
  - every prop point that a mod actor attaches to on one of the mod's static
    meshes and that the mesh lacks (an engine error once the variant shows),
    and likewise on the mod's own binary models (the mantles), through the
    variant files the actor names
  - every piece of a mod wall set, its fort included, without a WallPiece
    (an error of the in-game wall placer)
  - every map entity holding flint (0 A.D.'s metal; ruins aside) whose actor is not the mod's flint mine
  - every building of a playable civilisation with more research buttons than the research panel
    holds (ten; a technology that supersedes another of the list shares its button)
  - every voice a unit of the three civilisations plays that is missing from its civilisation's language
    (audio/voice/neolithic_<civ>/, tools/build_voices.py), and every clip such a voice lists
  - every loading-screen tip (mod/gui/reference/tips/tipfiles.json) that names a text or an image
    that is not the mod's own (a tip of 0 A.D. shows content the mod does not have), whose image is
    not 512 x 512 with the picture in its top 512 x 384 pixels, or whose title is not in capitals;
    every tip text of the mod that no tip lists; the loading screen's quotes (gui/text/quotes.txt) that are
    not the mod's own or lack an attribution
  - every XML file of mod/ and of the harness with a double hyphen inside a comment
A missing cursor crashes the game in SDL minutes in; a missing icon or actor
only logs an error; an XML comment with a double hyphen makes the whole file
fail to load. Exit code 1 when something is missing or broken.
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
MOD = REPO / "mod"
ZIP = "/usr/share/0ad/data/mods/public/public.zip"


class Files:
    """The mod's files over 0 A.D.'s public mod (by path under the mod root)."""

    def __init__(self) -> None:
        self.archive = zipfile.ZipFile(ZIP)
        self.vanilla = {n.removesuffix(".cached.dds") for n in self.archive.namelist()}
        self.cached = set(self.archive.namelist())
        self.mod = {str(p.relative_to(MOD)) for p in MOD.rglob("*")}

    def exists(self, path: str) -> bool:
        return path in self.vanilla or path in self.mod

    def read(self, path: str) -> str:
        return (MOD / path).read_text() if path in self.mod else self.archive.read(path).decode()

    def model_exists(self, path: str) -> bool:
        """A mesh or animation: its COLLADA source, or the binary the engine loads when there is none."""
        stem = path.rsplit(".", 1)[0]
        return any(
            p in self.mod or p in self.cached
            for p in (path, f"{stem}.pmd", f"{stem}.psa", f"{path}.cached.pmd", f"{path}.cached.psa")
        )


# --------------------------------------------------------------------------- templates


def merge(base: ET.Element, layer: ET.Element) -> None:
    """Apply a template layer as CParamNode::ApplyLayer does, for the parts this check reads."""
    for child in layer:
        if "disable" in child.attrib:
            for old in base.findall(child.tag):
                base.remove(old)
            continue
        existing = base.find(child.tag)
        if existing is None or "replace" in child.attrib:
            if existing is not None:
                base.remove(existing)
            base.append(ET.fromstring(ET.tostring(child)))
            continue
        if child.text and child.text.strip():
            op = child.get("op")
            tokens = "tokens" in (child.get("datatype"), existing.get("datatype"))
            if op in ("add", "mul", "mul_round") and existing.text and existing.text.strip():
                old, value = float(existing.text), float(child.text)
                new = old + value if op == "add" else old * value
                existing.text = str(round(new) if op == "mul_round" else round(new, 4))
            elif tokens:
                # Token lists: a token adds itself, "-token" removes one (CParamNode::ApplyLayer).
                words = (existing.text or "").split()
                for word in child.text.split():
                    if word.startswith("-"):
                        words = [w for w in words if w != word[1:]]
                    elif word not in words:
                        words.append(word)
                existing.text = " ".join(words)
            else:
                existing.text = child.text
        # Attributes of a layer override the parent's (an Obstruction's Static width and depth).
        existing.attrib.update(
            {k: v for k, v in child.attrib.items() if k not in ("replace", "filtered", "merge", "op")}
        )
        merge(existing, child)


def template(files: Files, name: str, depth: int = 0) -> ET.Element:
    """The merged template `name` (parents, and `a|b` layers: b, then a over it)."""
    if depth > 30:
        raise RecursionError(name)
    if "|" in name:
        layer, rest = name.split("|", 1)
        root = template(files, rest, depth + 1)
        merge(root, template(files, layer, depth + 1))
        return root
    # Looked for in special/filter/, then mixins/, then the root (CTemplateLoader::LoadTemplateFile).
    candidates = [f"simulation/templates/{d}{name}.xml" for d in ("special/filter/", "mixins/", "")]
    own = ET.fromstring(files.read(next(c for c in candidates if files.exists(c))))
    parent = own.get("parent")
    root = template(files, parent, depth + 1) if parent else ET.Element("Entity")
    merge(root, own)
    return root


def required_animations(entity: ET.Element) -> dict[str, str]:
    """Animation names a unit is asked to play, each with the reason (UnitAI, Attack, ResourceGatherer...)."""
    need = {}
    if entity.find("UnitAI") is None:
        return need
    for name in ("idle", "walk", "run"):
        need[name] = "UnitAI"
    if entity.find("Health") is not None:
        need["death"] = "Health"
    for attack in entity.findall("Attack/*"):
        need[f"attack_{attack.tag.lower()}"] = f"Attack/{attack.tag}"
    for component, name in (
        ("Builder", "build"),
        ("Heal", "heal"),
        ("Promotion", "promotion"),
        ("TreasureCollector", "collecting_treasure"),
    ):
        if entity.find(component) is not None:
            need[name] = component
    for rate in entity.findall("ResourceGatherer/Rates/*"):
        generic, _, specific = rate.tag.partition(".")
        need[f"gather_{specific}"] = f"ResourceGatherer {rate.tag}"
        if specific != "fish":
            need[f"approach_{specific}"] = f"ResourceGatherer {rate.tag}"
            carry = "carry_meat" if specific == "meat" else f"carry_{generic}"
            need[carry] = f"ResourceGatherer {rate.tag}"
    return need


# --------------------------------------------------------------------------- actors


def actor_contents(files: Files, actor: str, missing: list[str]) -> tuple[set[str], set[str], bool]:
    """(animation names, variant names, has any animation) of an actor, following variant files;
    reports every file it names that does not exist."""
    animations: set[str] = set()
    variants: set[str] = set()
    seen: set[str] = set()

    def visit(path: str, origin: str) -> None:
        if path in seen:
            return
        seen.add(path)
        if not files.exists(path):
            missing.append(f"{path} ({origin})")
            return
        text = files.read(path)
        animations.update(n.lower() for n in re.findall(r'<animation[^>]*\bname="([^"]+)"', text))
        variants.update(n.lower() for n in re.findall(r'<variant[^>]*\bname="([^"]+)"', text))
        for file in re.findall(r'<variant[^>]*\bfile="([^"]+)"', text):
            visit(f"art/variants/{file}", path)
        if path in files.mod:  # only the mod's own files are checked for what they name
            for prop in re.findall(r'<prop[^>]*\bactor="([^"]+)"', text):
                if prop and not files.exists(f"art/actors/{prop}"):
                    missing.append(f"prop actor {prop} ({path})")
            for mesh in re.findall(r"<mesh>([^<]+)</mesh>", text):
                if not files.model_exists(f"art/meshes/{mesh}"):
                    missing.append(f"mesh {mesh} ({path})")
            for texture in re.findall(r'<texture[^>]*\bfile="([^"]+)"', text):
                if not files.exists(f"art/textures/skins/{texture}"):
                    missing.append(f"texture {texture} ({path})")
            for anim in re.findall(r'<animation[^>]*\bfile="([^"]+)"', text):
                if not files.model_exists(f"art/animation/{anim}"):
                    missing.append(f"animation {anim} ({path})")

    visit(f"art/actors/{actor}", "template")
    return animations, variants, bool(animations)


# Civilisations whose units must have an animation for every action (the others use stand-in actors).
ANIMATED_CIVS = ("lbk", "tryp", "yamn", "card")


def check_units(files: Files, missing: list[str]) -> None:
    for path in sorted((MOD / "simulation/templates").rglob("*.xml")):
        name = str(path.relative_to(MOD / "simulation/templates").with_suffix(""))
        if not name.startswith(tuple(f"units/{civ}/" for civ in ANIMATED_CIVS)):
            continue
        entity = template(files, name)
        actor = entity.findtext("VisualActor/Actor")
        need = required_animations(entity)
        if not actor or not need:
            continue
        phenotypes = (entity.findtext("Identity/Phenotype") or "default").split()
        for phenotype in phenotypes:
            resolved = actor.replace("{phenotype}", phenotype)
            if "{" in resolved or not files.exists(f"art/actors/{resolved}"):
                continue
            animations, variants, animated = actor_contents(files, resolved, missing)
            if not animated:
                continue  # a static model (a boat): nothing to animate
            for anim, reason in sorted(need.items()):
                if anim.startswith(("approach_", "carry_")):
                    found = anim in variants
                else:
                    found = anim in animations or (anim.startswith("gather_") and anim in variants)
                if not found:
                    missing.append(f"animation {anim} for {reason} ({name}: {resolved})")


def check_mod_actors(files: Files, missing: list[str]) -> None:
    """Every file named by the mod's own actors and variants, used by a template or not."""
    for path in sorted((MOD / "art/actors").rglob("*.xml")):
        actor_contents(files, str(path.relative_to(MOD / "art/actors")), missing)
    for path in sorted((MOD / "art/variants").rglob("*.xml")):
        text = path.read_text()
        for anim in re.findall(r'<animation[^>]*\bfile="([^"]+)"', text):
            if not files.model_exists(f"art/animation/{anim}"):
                missing.append(f"animation {anim} ({path.relative_to(MOD)})")
        for prop in re.findall(r'<prop[^>]*\bactor="([^"]+)"', text):
            if prop and not files.exists(f"art/actors/{prop}"):
                missing.append(f"prop actor {prop} ({path.relative_to(MOD)})")


def check_prop_points(missing: list[str]) -> None:
    """Every prop point a mod actor attaches to on one of the mod's static COLLADA meshes exists in it.

    Skinned meshes (people, animals, wagons) take their points from the skeleton and are not checked;
    a missing point on a building only shows as an engine error once the variant is used (a garrison,
    a ruin)."""
    for path in sorted((MOD / "art/actors").rglob("*.xml")):
        text = path.read_text()
        for variant in re.findall(r"<variant\b.*?</variant>", text, re.DOTALL):
            meshes = re.findall(r"<mesh>([^<]+)</mesh>", variant)
            points = set(re.findall(r'<prop[^>]*\battachpoint="([^"]+)"', variant)) - {"root"}
            if not points:
                continue
            for mesh in meshes or re.findall(r"<mesh>([^<]+)</mesh>", text)[:1]:
                dae = MOD / "art/meshes" / mesh
                if dae.suffix != ".dae" or not dae.exists():
                    continue
                collada = dae.read_text()
                if "<library_controllers" in collada:
                    continue
                for point in sorted(points):
                    if f'name="prop-{point}"' not in collada and f'name="prop_{point}"' not in collada:
                        missing.append(f"prop point {point} in {mesh} ({path.relative_to(MOD)})")


def check_model_prop_points(files: Files, missing: list[str]) -> None:
    """Every prop point attached to by a mod actor whose meshes are all the mod's own binary models (`.pmd`,
    such as the mantles) exists in each of them, the variant files it names included.

    The engine looks a variant's props up on the actor's own mesh (ObjectEntry.cpp), and a `.pmd` holds the
    prop points it was written with: a mantle cut from a body keeps its bones but not their points. Props
    with no actor only empty a point; `projectile` is no point, and `loaded-<point>` uses <point>."""
    import pyrogenesis_files as pf

    points_of: dict[str, set[str]] = {}
    for path in sorted((MOD / "art/actors").rglob("*.xml")):
        text = path.read_text()
        # An actor names a COLLADA file; the engine loads the binary model of that name when there is none.
        named = set(re.findall(r"<mesh>([^<]+)</mesh>", text))
        meshes = {str(Path(m).with_suffix(".pmd")) for m in named if not (MOD / "art/meshes" / m).exists()}
        if not named or len(meshes) < len(named) or not all((MOD / "art/meshes" / m).exists() for m in meshes):
            continue
        used: set[str] = set()
        seen: set[str] = set()
        pending = [text]
        while pending:
            body = pending.pop()
            for tag in re.findall(r"<prop\b[^>]*>", body):
                point = re.search(r'\battachpoint="([^"]+)"', tag)
                if re.search(r'\bactor="[^"]+"', tag) and point and point[1] not in ("projectile", "root"):
                    used.add(point[1].removeprefix("loaded-"))
            for file in re.findall(r'<variant[^>]*\bfile="([^"]+)"', body):
                if file not in seen and files.exists(f"art/variants/{file}"):
                    seen.add(file)
                    pending.append(files.read(f"art/variants/{file}"))
        for mesh in sorted(meshes):
            if mesh not in points_of:
                model = pf.read_pmd((MOD / "art/meshes" / mesh).read_bytes())
                points_of[mesh] = {p.name for p in model.props}
            for point in sorted(used - points_of[mesh]):
                missing.append(f"prop point {point} in {mesh} ({path.relative_to(MOD)})")


def check_wall_sets(files: Files, missing: list[str]) -> None:
    """Every piece of a mod wall set, its fort included, has a WallPiece.

    The in-game wall placer reads every template of the set (the fort defaults to
    structures/<civ>/fortress, globalscripts/Templates.js) and logs an error for one without it; random
    maps that wall the players in fail to load if the fort does not exist."""
    for path in sorted((MOD / "simulation/templates").rglob("wallset_*.xml")):
        name = str(path.relative_to(MOD / "simulation/templates").with_suffix(""))
        entity = template(files, name)
        pieces = {piece.tag: (piece.text or "").strip() for piece in entity.findall("WallSet/Templates/*")}
        pieces.setdefault("Fort", f"structures/{entity.findtext('Identity/Civ')}/fortress")
        for role, piece in sorted(pieces.items()):
            if role == "curves" or not piece:
                continue
            if not files.exists(f"simulation/templates/{piece}.xml"):
                missing.append(f"wall set piece {role} {piece} ({name})")
            elif template(files, piece).find("WallPiece") is None:
                missing.append(f"WallPiece in {piece}, the {role} of {name}")
        unplaceable = wall_gaps(files, entity, pieces)
        if unplaceable:
            missing.append(f"wall lengths {unplaceable} m that no combination of pieces fits ({name})")


def wall_gaps(files: Files, entity: ET.Element, pieces: dict[str, str]) -> str:
    """The lengths that 0 A.D.'s wall placer cannot fill with the set's pieces, as "a-b" ranges.

    helpers/Walls.js (GetWallSegmentsRec) logs a red error for each drag of such a length: segments may
    overlap the towers between them by MinTowerOverlap to MaxTowerOverlap of a tower's length."""

    def length(piece: str) -> float:
        return float(template(files, piece).findtext("WallPiece/Length") or 0)

    try:
        segments = [length(pieces[k]) for k in ("WallLong", "WallMedium", "WallShort")]
        tower = length(pieces["Tower"])
    except (KeyError, ValueError):
        return ""
    low = float(entity.findtext("WallSet/MinTowerOverlap") or 0.05)
    high = float(entity.findtext("WallSet/MaxTowerOverlap") or 0.95)

    def fits(d: float, total: float, count: int) -> bool:
        for s in segments:
            r = d - total - s
            if r < (1 - 2 * high) * (count + 1) * tower:
                continue
            if r <= (1 - 2 * low) * (count + 1) * tower or fits(d, total + s, count + 1):
                return True
        return False

    bad = [d / 10 for d in range(int(tower * 10) + 1, 2500) if not fits(d / 10, 0, 0)]
    ranges: list[list[float]] = []
    for d in bad:
        if ranges and d - ranges[-1][1] < 0.15:
            ranges[-1][1] = d
        else:
            ranges.append([d, d])
    return ", ".join(f"{a:g}-{b:g}" for a, b in ranges)


def check_flint_mines(files: Files, missing: list[str]) -> None:
    """Every map entity that holds flint (the engine's `metal`, ruins aside) shows one of the mod's actors.

    0 A.D.'s metal mines (gaia/ore/*) keep their templates; the mod redraws their actors by path as flint
    mines (tools/blender/flint_mines.py). A metal template added by a 0 A.D. release would otherwise show
    metal ore on the mod's maps."""
    names = {
        n.removeprefix("simulation/templates/").removesuffix(".xml")
        for n in files.vanilla | files.mod
        if re.fullmatch(r"simulation/templates/gaia/.+\.xml", n)
    }
    for name in sorted(names):
        entity = template(files, name)
        kind = entity.findtext("ResourceSupply/Type") or ""
        actor = (entity.findtext("VisualActor/Actor") or "").strip()
        if kind.startswith("metal.") and kind != "metal.ruins" and f"art/actors/{actor}" not in files.mod:
            missing.append(f"flint mine actor {actor} for {name} (tools/blender/flint_mines.py)")


# Buttons of 0 A.D.'s research panel (gui/session/selection_panels.js, Research.getMaxNumberOfItems):
# one row of ten; the bottom row only holds the second technology of a pair.
RESEARCH_PANEL_BUTTONS = 10


def civ_allows(requirements: dict | None, civ: str) -> bool:
    """Whether a technology's requirements let `civ` research it at all
    (globalscripts/Technologies.js InterpretTechRequirements, civ and notciv only)."""
    if not requirements:
        return True
    (op, value), *_ = requirements.items()
    if op == "civ":
        return value == civ
    if op == "notciv":
        return value != civ
    if op == "all":
        return all(civ_allows(r, civ) for r in value)
    if op == "any":
        return any(civ_allows(r, civ) for r in value)
    return True


def research_buttons(files: Files, technologies: str, civ: str) -> list[str]:
    """The technologies of a Researcher list that take a button of their own, as
    Researcher.GetTechnologiesList orders them: {civ} resolved, other civilisations' technologies dropped,
    and a technology that supersedes another of the list shown in its place."""
    listed = []
    for name in technologies.split():
        resolved = name.replace("{civ}", civ)
        if not files.exists(f"simulation/data/technologies/{resolved}.json"):
            resolved = name.replace("{civ}", "generic")
        path = f"simulation/data/technologies/{resolved}.json"
        tech = json.loads(files.read(path)) if files.exists(path) else {}
        if civ_allows(tech.get("requirements"), civ):
            listed.append((resolved, tech.get("supersedes")))
    names = {name for name, _ in listed}
    return [name for name, supersedes in listed if supersedes not in names]


def check_research_panels(files: Files, missing: list[str]) -> None:
    """Every building of the playable civilisations shows all its technologies in the research panel.

    The panel draws the first RESEARCH_PANEL_BUTTONS entries of the list and drops the rest silently:
    a human player could never research them."""
    for path in sorted((MOD / "simulation/templates/structures").rglob("*.xml")):
        name = str(path.relative_to(MOD / "simulation/templates").with_suffix(""))
        civ = name.split("/")[1]
        if civ not in ANIMATED_CIVS:
            continue
        technologies = template(files, name).findtext("Researcher/Technologies")
        buttons = research_buttons(files, technologies or "", civ)
        if len(buttons) > RESEARCH_PANEL_BUTTONS:
            missing.append(
                f"{name} has {len(buttons)} research buttons, the panel shows {RESEARCH_PANEL_BUTTONS}: "
                f"{' '.join(buttons[RESEARCH_PANEL_BUTTONS:])} cannot be clicked"
            )


def check_modification_affects(missing: list[str]) -> None:
    """Technologies and auras name the entities they change by classes joined with spaces.

    0 A.D. splits an `affects` entry on spaces only (globalscripts/ModificationTemplates.js,
    DeriveModificationsFromTech): "Archer+CitizenSoldier" is read as one class that no entity has,
    and the modification changes nothing, silently. A space means "and"; the entries of the list
    at the top of a technology mean "or"."""
    for path in sorted((MOD / "simulation/data").glob("*/**/*.json")):
        if path.parts[-2] != "technologies" and "auras" not in path.parts:
            continue
        data = json.loads(path.read_text())
        affects = data.get("affects") or []
        entries = [affects] if isinstance(affects, str) else list(affects)
        entries += [m["affects"] for m in data.get("modifications") or [] if "affects" in m]
        for entry in entries:
            if "+" in entry:
                missing.append(f'affects "{entry}" joins classes with + ({path.relative_to(MOD)}): use spaces')


def check_voices(files: Files, missing: list[str]) -> None:
    """Every voice a unit of the three civilisations plays exists in its civilisation's language
    (audio/voice/neolithic_<civ>/, simulation/components/Identity_Lang.js), with every clip it lists."""
    for path in sorted((MOD / "simulation/templates/units").rglob("*.xml")):
        name = str(path.relative_to(MOD / "simulation/templates").with_suffix(""))
        civ = name.split("/")[1]
        if civ not in ANIMATED_CIVS:
            continue
        entity = template(files, name)
        lang = entity.findtext("Identity/Lang") or f"neolithic_{civ}"
        for phenotype in (entity.findtext("Identity/Phenotype") or "default").split():
            for group in entity.findall("Sound/SoundGroups/*"):
                sound = (group.text or "").strip().replace("{lang}", lang).replace("{phenotype}", phenotype)
                if "{lang}" not in (group.text or "") or not sound:
                    continue
                if not exists_voice(files, f"audio/{sound}", missing):
                    missing.append(f"voice audio/{sound} ({name})")


def exists_voice(files: Files, path: str, missing: list[str]) -> bool:
    if not files.exists(path):
        return False
    text = files.read(path)
    found = re.search(r"<Path>([^<]+)</Path>", text)
    folder = found.group(1).strip() if found else path.rsplit("/", 1)[0]
    for clip in re.findall(r"<Sound>([^<]+)</Sound>", text):
        if not files.exists(f"{folder}/{clip.strip()}"):
            missing.append(f"sound {folder}/{clip.strip()} ({path})")
    return True


def check_tips(missing: list[str]) -> None:
    """The loading-screen tips: only the mod's own texts and images, in the size 0 A.D.'s tip frame draws."""
    from PIL import Image

    tips_json = MOD / "gui/reference/tips/tipfiles.json"
    texts = MOD / "gui/reference/tips/texts"
    listed: set[str] = set()
    for category in json.loads(tips_json.read_text()):
        for key in ("name", "loadingScreenOccurrence_SP", "loadingScreenOccurrence_MP", "files"):
            if key not in category:
                missing.append(f"tip category without {key} ({tips_json.relative_to(REPO)})")
        for tip in category.get("files", []):
            text = tip["textFile"]
            listed.add(text)
            if not (texts / text).exists():
                missing.append(f"tip text {text} is not the mod's own ({tips_json.relative_to(REPO)})")
            else:
                lines = (texts / text).read_text().splitlines()
                if len(lines) < 2 or lines[0] != lines[0].upper():
                    missing.append(f"tip {text}: a title in capitals, then one or more lines")
            for image in tip["imageFiles"]:
                path = MOD / "art/textures/ui/tips" / image
                if not path.exists():
                    missing.append(f"tip image {image} is not the mod's own ({text})")
                    continue
                picture = Image.open(path).convert("RGBA")
                if picture.size != (512, 512):
                    missing.append(f"tip image {image} is {picture.size}, not 512 x 512")
                elif picture.getchannel("A").crop((0, 0, 512, 384)).getextrema()[0] < 255:
                    missing.append(f"tip image {image}: the top 512 x 384 pixels must be opaque")
    for path in sorted(texts.glob("*.txt")):
        if path.name not in listed:
            missing.append(f"tip text {path.name} is not listed in tipfiles.json")
    # The quotes over the loading screen's progress bar (gui/loading/QuoteDisplay.js reads this file).
    quotes = MOD / "gui/text/quotes.txt"
    if not quotes.exists():
        missing.append("gui/text/quotes.txt: 0 A.D.'s historical quotes would show on the loading screen")
    else:
        for number, line in enumerate(quotes.read_text().splitlines(), 1):
            if line and not re.fullmatch(r"“[^\n]+” \\n— [^\n]+", line):
                missing.append(f"gui/text/quotes.txt line {number}: “quote” \\n— attribution")


def main() -> int:
    files = Files()
    exists, read = files.exists, files.read

    resources = {}
    for name in sorted(n for n in files.vanilla if re.fullmatch(r"simulation/data/resources/\w+\.json", n)):
        resources[name] = json.loads(read(name))
    for f in (MOD / "simulation/data/resources").glob("*.json"):
        resources[str(f.relative_to(MOD))] = json.loads(f.read_text())

    missing: list[str] = []
    for f in sorted((MOD / "simulation/data/civs").glob("*.json")):
        civ = json.loads(f.read_text())
        if civ.get("SelectableInGameSetup") is False:
            continue
        code = civ["Code"]
        if not exists(f"simulation/templates/special/rallypoints/{code}.xml"):
            missing.append(f"rally point template special/rallypoints/{code}.xml ({f.name})")
        if not exists(f"art/actors/props/special/common/{code}_waypoint_flag.xml"):
            missing.append(f"rally point flag actor props/special/common/{code}_waypoint_flag.xml ({f.name})")
        for track in civ.get("Music", []):
            if not exists(f"audio/music/{track['File']}"):
                missing.append(f"music audio/music/{track['File']} ({f.name})")

    for f in sorted((MOD / "simulation/data/resources").glob("*.json")):
        res = json.loads(f.read_text())
        if not exists(f"art/textures/cursors/action-return-{res['code']}.png"):
            missing.append(f"cursor action-return-{res['code']} ({f.name})")
        for sub in res.get("subtypes", {}):
            if not exists(f"art/textures/cursors/action-gather-{sub}.png"):
                missing.append(f"cursor action-gather-{sub} ({f.name})")
            if not exists(f"gui/common/resources/{res['code']}_{sub}.xml"):
                missing.append(f"GUI icon icon_{res['code']}_{sub} ({f.name})")
    for f in sorted((MOD / "simulation/templates").rglob("*.xml")):
        text = f.read_text()
        for icon in re.findall(r"<Icon>([^<]+)</Icon>", text):
            if not exists(f"art/textures/ui/session/portraits/{icon}"):
                missing.append(f"icon {icon} ({f.relative_to(MOD)})")
        for actor in re.findall(r"<(?:Actor|FoundationActor)>([^<]+)</", text):
            # {phenotype} and {civ} are resolved by the engine; check the male variant.
            actor = actor.replace("{phenotype}", "male")
            if "{" not in actor and not exists(f"art/actors/{actor}"):
                missing.append(f"actor {actor} ({f.relative_to(MOD)})")
        # 0 A.D.'s tooltips put simple requirements (one technology) into words and warn in
        # yellow on every refresh for any other one that has no Tooltip of its own.
        for requirements in re.findall(r"<Requirements>(.*?)</Requirements>", text, re.S):
            techs = re.search(r"<Techs[^>]*>([^<]*)</Techs>", requirements)
            simple = techs and len(techs.group(1).split()) == 1 and not techs.group(1).strip().startswith("!")
            simple = simple and not re.search(r"<(All|Any|Entities|Classes)\b", requirements)
            if not simple and "<Tooltip>" not in requirements:
                missing.append(f"requirements tooltip ({f.relative_to(MOD)})")
    for f in sorted((MOD / "simulation/data/technologies").rglob("*.json")):
        tech = json.loads(f.read_text())
        icon = tech.get("icon")
        if icon and not exists(f"art/textures/ui/session/portraits/technologies/{icon}"):
            missing.append(f"technology icon {icon} ({f.relative_to(MOD)})")
    for f in sorted((MOD / "simulation/data/auras").rglob("*.json")):
        aura = json.loads(f.read_text())
        icon = aura.get("overlayIcon")
        if icon and not exists(icon):
            missing.append(f"aura icon {icon} ({f.relative_to(MOD)})")
        # The GUI shows an aura whether its technology is researched or not: the description says it.
        if aura.get("requiredTechnology") and not aura.get("auraDescription", "").startswith("Once "):
            missing.append(f"'Once <technology> is researched:' in the description ({f.relative_to(MOD)})")

    check_mod_actors(files, missing)
    check_units(files, missing)
    check_prop_points(missing)
    check_model_prop_points(files, missing)
    check_wall_sets(files, missing)
    check_flint_mines(files, missing)
    check_research_panels(files, missing)
    check_modification_affects(missing)
    check_voices(files, missing)
    check_tips(missing)

    for f in sorted([*MOD.rglob("*.xml"), *(REPO / "tools/harness/mod").rglob("*.xml")]):
        for comment in re.findall(r"<!--(.*?)-->", f.read_text(), re.DOTALL):
            if "--" in comment:
                missing.append(f"double hyphen in an XML comment ({f.relative_to(REPO)})")

    missing = list(dict.fromkeys(missing))
    print(
        "\n".join(missing)
        or "check_assets: all cursors, icons, actors, art files and unit animations present, XML comments valid"
    )
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
