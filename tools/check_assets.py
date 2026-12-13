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
  - every XML file of mod/ and of the harness with a double hyphen inside a comment
A missing cursor crashes the game in SDL minutes in; a missing icon or actor
only logs an error; an XML comment with a double hyphen makes the whole file
fail to load. Exit code 1 when something is missing or broken.
"""

import json
import re
import sys
import zipfile
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
MOD = REPO / "mod"
ZIP = "/usr/share/0ad/data/mods/public/public.zip"


def main() -> int:
    vanilla = {n.removesuffix(".cached.dds") for n in zipfile.ZipFile(ZIP).namelist()}
    mod = {str(p.relative_to(MOD)) for p in MOD.rglob("*")}

    def exists(path: str) -> bool:
        return path in vanilla or path in mod

    missing = []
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
    for f in sorted((MOD / "simulation/data/technologies").rglob("*.json")):
        tech = json.loads(f.read_text())
        icon = tech.get("icon")
        if icon and not exists(f"art/textures/ui/session/portraits/technologies/{icon}"):
            missing.append(f"technology icon {icon} ({f.relative_to(MOD)})")
    for f in sorted((MOD / "simulation/data/auras").rglob("*.json")):
        icon = json.loads(f.read_text()).get("overlayIcon")
        if icon and not exists(icon):
            missing.append(f"aura icon {icon} ({f.relative_to(MOD)})")

    for f in sorted([*MOD.rglob("*.xml"), *(REPO / "tools/harness/mod").rglob("*.xml")]):
        for comment in re.findall(r"<!--(.*?)-->", f.read_text(), re.DOTALL):
            if "--" in comment:
                missing.append(f"double hyphen in an XML comment ({f.relative_to(REPO)})")

    print("\n".join(missing) or "check_assets: all cursors, icons and actors present, XML comments valid")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
