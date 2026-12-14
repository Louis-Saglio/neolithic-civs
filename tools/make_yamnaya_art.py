#!/usr/bin/env python3
"""Make the Yamnaya unit actors from the Linear Pottery ones.

    tools/make_yamnaya_art.py

The Yamnaya people are the Linear Pottery bodies and animations in hide
clothing (the textures of tools/make_hide_skins.py) without Linear Pottery
ornaments (docs/civs/yamnaya.md, section 14). Deriving them from the actors of
tools/build_actors.py gives them every animation those have: gathering each
resource subtype with its tool, carrying each load, building, healing,
collecting treasure, fighting and dying. Rerun after the Linear Pottery unit
actors change; the output is committed.

| actor (units/neolithic/yamn/) | from (lbk/) | who | held |
|---|---|---|---|
| herder_male, herder_female | unarmed_* | Herder | staff (flint knife to fight and butcher) |
| elder_male, elder_female | elder_* | Ritual elder, the Elder woman of Peschany IV | staff; heal animation |
| archer_male | bow_male | Archer, Chief's bowman | self bow, quiver |
| axe_hammer_male | adze_male | Axe-hammer warrior | stone axe-hammer, kept in hand to fight |
| copper_axe_male | adze_male | Copper-axe warrior, Chief of Utyevka | copper axe |
| mace_male | adze_male | Mace-bearer, Kutuluk, Pershin | 0 A.D.'s mace |
| dart_male | unarmed_male | Dart thrower | 0 A.D.'s javelin and javelin throw |
"""

from pathlib import Path

import actor_derivation


OUT = Path(__file__).resolve().parent.parent / "mod/art/actors/units/neolithic/yamn"
STONE_AXE = "props/units/neolithic/tryp/axe_hammer.xml"
COPPER_AXE = "props/units/neolithic/tryp/copper_axe.xml"
STAFF = "props/units/neolithic/staff.xml"
HELD = actor_derivation.HELD_SWING


def hide(stem: str) -> str:
    """`lbk_tunic_01` -> `yamn_hide_tunic_01` (tools/make_hide_skins.py)."""
    return stem.replace("lbk_", "yamn_hide_", 1)


def derive(source: str, target: str, comment: str, **kwargs) -> None:
    actor_derivation.derive(source, OUT / target, comment, hide, drop=("bevor", "fauld"), plain=True, **kwargs)


def main() -> None:
    derive("unarmed_male.xml", "herder_male.xml", "Yamnaya Herder, man", weapon=STAFF)
    derive("unarmed_female.xml", "herder_female.xml", "Yamnaya Herder, woman", weapon=STAFF)
    derive("elder_male.xml", "elder_male.xml", "Yamnaya Ritual elder, man")
    derive("elder_female.xml", "elder_female.xml", "Yamnaya Ritual elder, woman; the Elder woman of Peschany IV")
    derive("bow_male.xml", "archer_male.xml", "Yamnaya Archer and Chief's bowman")
    derive("adze_male.xml", "axe_hammer_male.xml", "Yamnaya Axe-hammer warrior", weapon=STONE_AXE, attack=HELD)
    derive(
        "adze_male.xml",
        "copper_axe_male.xml",
        "Yamnaya Copper-axe warrior, the Chief of Utyevka",
        weapon=COPPER_AXE,
        attack=HELD,
    )
    derive(
        "adze_male.xml",
        "mace_male.xml",
        "Yamnaya Mace-bearer, Kutuluk, Pershin",
        weapon="props/units/weapons/kush_nubian_mace.xml",
        attack=HELD,
    )
    derive(
        "unarmed_male.xml",
        "dart_male.xml",
        "Yamnaya Dart thrower",
        weapon="props/units/weapons/jav.xml",
        attack="biped/attack_ranged_javelinist.xml",
    )
    print(f"Yamnaya unit actors written under {OUT}")


if __name__ == "__main__":
    main()
