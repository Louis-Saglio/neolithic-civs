#!/usr/bin/env python3
"""Hide 0 A.D.'s own civilisations from the game setup and from random civ choice.

    tools/hide_vanilla_civs.py [--zip /usr/share/0ad/data/mods/public/public.zip]

Writes one file per vanilla civilisation to mod/simulation/data/civs/, a copy
of the vanilla file with "SelectableInGameSetup" set to false. The game setup
lists only selectable civilisations, and "random" picks among them only
(gamesettings/attributes/PlayerCiv.js), so only the mod's civilisations are
offered. The rest of each file is kept: scenario maps that name a vanilla
civilisation still load. The output is committed; rerun after a 0 A.D. update.
"""

import argparse
import json
import zipfile
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/simulation/data/civs"
CIVS_IN_ZIP = "simulation/data/civs/"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", default="/usr/share/0ad/data/mods/public/public.zip", type=Path)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.zip) as archive:
        for name in sorted(archive.namelist()):
            if not (name.startswith(CIVS_IN_ZIP) and name.endswith(".json")):
                continue
            civ = json.loads(archive.read(name))
            civ["SelectableInGameSetup"] = False
            target = OUT / Path(name).name
            target.write_text(json.dumps(civ, indent="\t", ensure_ascii=False) + "\n")
            print(f"hidden {civ['Code']}")


if __name__ == "__main__":
    main()
