#!/usr/bin/env python3
"""Copy the Woikos art the Linear Pottery civilisation uses as stand-ins.

    tools/import_woikos_art.py WOIKOS_REPO

Woikos (https://github.com/Louis-Saglio/woikos, same author, MIT) made the
longhouse, granary, palisade, pen, work camp and the Linear Pottery people for
0 A.D. This script copies those actors and everything they reference (props,
variants, meshes, textures) from WOIKOS_REPO/mod/art into mod/art, renaming
every `woikos` path component to `neolithic` so that both mods can be
installed side by side. The axe prop of the wood-cutting variants becomes the
adze (felling was done with adzes, docs/civs/linear-pottery.md). Variants of resources the mod does not have (Woikos'
timber, clay and clay pits) are dropped from the unit actors. Woikos has one
mining animation, for stone (`rock`); the engine asks for `gather_<subtype>`
and `approach_<subtype>`, so the rock variants are copied for every other
subtype the units mine here (Flint's subtypes and `ruins`), else miners of
those stand still. Rerun after the Woikos art changes; then run
tools/build_meshes.py, which derives the scaled longhouses and the palisade
walls from the copied meshes.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art"

ROOT_ACTORS = [
    "structures/woikos/longhouse.xml",
    "structures/woikos/fndn_longhouse.xml",
    "structures/woikos/granary.xml",
    "structures/woikos/palisade.xml",
    "structures/woikos/pen.xml",
    "structures/woikos/work_camp.xml",
    "units/woikos/lbk/adze_male.xml",
    "units/woikos/lbk/adze_female.xml",
    "units/woikos/lbk/bow_male.xml",
    "units/woikos/lbk/bow_female.xml",
    "units/woikos/lbk/unarmed_male.xml",
    "units/woikos/lbk/unarmed_female.xml",
]

# Variants tied to Woikos-only resources: removed from the copied actors.
DROPPED = re.compile(r"\s*<variant file=\"woikos/biped/(carry_timber|carry_clay|approach_pit|gather_pit)[^\"]*\"/>")

AXE = "props/units/woikos/axe.xml"
ADZE = "props/units/woikos/adze.xml"

# Where each kind of reference lives under art/.
REFERENCES = [
    (re.compile(r'actor="([^"]+)"'), "actors"),
    (re.compile(r'<variant[^>]*\bfile="([^"]+)"'), "variants"),
    (re.compile(r"<mesh>([^<]+)</mesh>"), "meshes"),
    (re.compile(r'<texture file="([^"]+)"'), "textures/skins"),
]


MINED_SUBTYPES = ["ore", "chert", "obsidian", "radiolarite", "ruins"]


def add_mining_variants() -> None:
    """Copy the rock mining variants for the other mined subtypes and list them in the unit actors."""
    variants = OUT / "variants/neolithic/biped"
    for kind in ("approach", "gather"):
        rock = (variants / f"{kind}_rock.xml").read_text()
        for subtype in MINED_SUBTYPES:
            (variants / f"{kind}_{subtype}.xml").write_text(rock.replace(f"{kind}_rock", f"{kind}_{subtype}"))
    for actor in (OUT / "actors/units/neolithic/lbk").glob("*.xml"):
        text = actor.read_text()
        for kind in ("approach", "gather"):
            line = re.search(rf'( *)<variant file="neolithic/biped/{kind}_rock.xml"/>\n', text)
            if line:
                extra = "".join(
                    f'{line.group(1)}<variant file="neolithic/biped/{kind}_{subtype}.xml"/>\n'
                    for subtype in MINED_SUBTYPES
                )
                text = text.replace(line.group(0), line.group(0) + extra)
        actor.write_text(text)


def renamed(path: str) -> str:
    return re.sub(r"\bwoikos\b", "neolithic", path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("woikos", type=Path, help="the Woikos repository")
    args = parser.parse_args()
    source = args.woikos / "mod/art"
    if not source.is_dir():
        print(f"import: {source} not found", file=sys.stderr)
        return 1

    pending = [("actors", actor) for actor in ROOT_ACTORS]
    done = set()
    while pending:
        kind, relative = pending.pop()
        if (kind, relative) in done:
            continue
        done.add((kind, relative))
        path = source / kind / relative
        if not path.exists():
            continue  # a vanilla file
        target = OUT / kind / renamed(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix != ".xml":
            shutil.copyfile(path, target)
            continue
        # Felling is done with the adze in the Linear Pottery culture: no axe prop.
        text = DROPPED.sub("", path.read_text()).replace(AXE, ADZE)
        for pattern, reference_kind in REFERENCES:
            pending += [(reference_kind, ref) for ref in pattern.findall(text)]
        target.write_text(renamed(text))
    add_mining_variants()
    print(f"import: {len(done)} references followed, art written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
