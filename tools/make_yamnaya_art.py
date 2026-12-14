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
| archer_male | bow_male | Archer | self bow, quiver |
| axe_hammer_male | adze_male | Axe-hammer warrior | stone axe-hammer, kept in hand to fight |
| copper_axe_male | adze_male | Copper-axe warrior, Chief of Utyevka | copper axe |
| mace_male | adze_male | Mace-bearer, Kutuluk, Pershin | 0 A.D.'s mace |
| dart_male | unarmed_male | Dart thrower | 0 A.D.'s javelin and javelin throw |
| staff_herder_male | guard_male | Staff herder | herder's crook, thrust like a spear; a hide over the shoulders |
| dagger_male | dagger_male | Dagger bearer | tanged copper dagger; bare chest painted with ochre |
| mounted_herder, mounted_herder_rider | (0 A.D.'s horse and rider) | Mounted herder | crook; hide blanket, rope rein |
"""

from pathlib import Path

import actor_derivation


OUT = Path(__file__).resolve().parent.parent / "mod/art/actors/units/neolithic/yamn"
STONE_AXE = "props/units/neolithic/tryp/axe_hammer.xml"
COPPER_AXE = "props/units/neolithic/tryp/copper_axe.xml"
STAFF = "props/units/neolithic/staff.xml"
CROOK = "props/units/neolithic/crook.xml"
HELD = actor_derivation.HELD_SWING


def hide(stem: str) -> str:
    """`lbk_tunic_01` -> `yamn_hide_tunic_01` (tools/make_hide_skins.py)."""
    return stem.replace("lbk_", "yamn_hide_", 1)


def derive(source: str, target: str, comment: str, **kwargs) -> None:
    actor_derivation.derive(source, OUT / target, comment, hide, drop=("bevor", "fauld"), plain=True, **kwargs)


# The Mounted herder: 0 A.D.'s horse (the Celtic cavalry horse, which has the rider's prop point) with a
# hide blanket and a rope rein, and a Yamnaya herder in the rider's animations, crook in hand. Unarmed: the
# horse and the rider play idle, walk, run and death only (the two deaths share their ids, so that horse
# and rider fall together).
HORSE = """<?xml version="1.0" encoding="utf-8"?>
<!-- Yamnaya Mounted herder: the horse (tools/make_yamnaya_art.py). -->
<actor version="1">
  <castshadow/>
  <group>
    <variant>
      <mesh>skeletal/horse_celtic.dae</mesh>
      <props>
        <prop actor="units/neolithic/yamn/mounted_herder_rider.xml" attachpoint="rider"/>
        <prop actor="props/horse/cav_blanket_leather_basic.xml" attachpoint="root"/>
        <prop actor="props/horse/cav_rein_leather.xml" attachpoint="root"/>
      </props>
    </variant>
  </group>
  <group>
    <variant file="quadraped/horse/brown.xml" frequency="2" name="brown"/>
    <variant file="quadraped/horse/tan.xml" frequency="1" name="tan"/>
    <variant file="quadraped/horse/beige.xml" frequency="1" name="beige"/>
  </group>
  <group>
    <variant name="Herding" frequency="1">
      <animations>
        <animation file="quadraped/horse_idle_01.dae" name="Idle" id="idle1" frequency="10" speed="80"/>
        <animation file="quadraped/horse_idle_02.dae" name="Idle" id="idle2" frequency="3" speed="80"/>
        <animation file="quadraped/horse_idle_03.dae" name="Idle" id="idle3" frequency="3" speed="80"/>
        <animation file="quadraped/horse_trot.dae" name="Walk" speed="7"/>
        <animation file="quadraped/horse_gallop.dae" name="Run" speed="3"/>
      </animations>
    </variant>
    <variant file="quadraped/base_horse_death.xml"/>
    <variant file="quadraped/base_horse_run.xml"/>
  </group>
  <material>no_trans_parallax_spec.xml</material>
</actor>
"""

RIDER = """<?xml version="1.0" encoding="utf-8"?>
<!-- Yamnaya Mounted herder: the rider, a herder in hide with a crook (tools/make_yamnaya_art.py). -->
<actor version="1">
  <castshadow/>
  <group>
    <variant>
      <mesh>skeletal/new/m_tunic_short.dae</mesh>
      <props>
        <prop actor="props/units/heads/neolithic/tied_male.xml" attachpoint="head"/>
        <prop actor="props/units/neolithic/crook.xml" attachpoint="weapon_R"/>
      </props>
    </variant>
  </group>
  <group>
{skins}  </group>
  <group>
    <variant name="Herding" frequency="1">
      <animations>
        <animation file="biped/rider/cavalry/generic/idle_relax_01.dae" name="Idle" id="idle1"
          frequency="10" speed="80"/>
        <animation file="biped/rider/cavalry/generic/idle_relax_02.dae" name="Idle" id="idle2"
          frequency="3" speed="80"/>
        <animation file="biped/rider/cavalry/generic/idle_relax_03.dae" name="Idle" id="idle3"
          frequency="3" speed="80"/>
        <animation file="biped/rider/cavalry/generic/trot_relax.dae" name="Walk" speed="7"/>
        <animation file="biped/rider/cavalry/generic/gallop_relax.dae" name="Run" speed="3"/>
      </animations>
    </variant>
    <variant file="biped/rider/death.xml"/>
  </group>
  <group>
    <variant>
      <textures>
        <texture file="default_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <material>player_trans_norm_spec.xml</material>
</actor>
"""


def mounted_herder() -> None:
    skins = "".join(
        f'    <variant frequency="1" name="yamn_hide_tunic_0{n}">\n      <textures>\n'
        f'        <texture file="skeletal/neolithic/yamn_hide_tunic_0{n}.png" name="baseTex"/>\n'
        "      </textures>\n    </variant>\n"
        for n in (1, 2, 3)
    )
    (OUT / "mounted_herder.xml").write_text(HORSE)
    (OUT / "mounted_herder_rider.xml").write_text(RIDER.format(skins=skins))


def main() -> None:
    derive("unarmed_male.xml", "herder_male.xml", "Yamnaya Herder, man", weapon=STAFF)
    derive("unarmed_female.xml", "herder_female.xml", "Yamnaya Herder, woman", weapon=STAFF)
    derive("elder_male.xml", "elder_male.xml", "Yamnaya Ritual elder, man")
    derive("elder_female.xml", "elder_female.xml", "Yamnaya Ritual elder, woman; the Elder woman of Peschany IV")
    derive("bow_male.xml", "archer_male.xml", "Yamnaya Archer")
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
    derive(
        "guard_male.xml",
        "staff_herder_male.xml",
        "Yamnaya Staff herder",
        weapon=CROOK,
        attack="neolithic/biped/attack_melee_thrust_held.xml",
    )
    derive("dagger_male.xml", "dagger_male.xml", "Yamnaya Dagger bearer")
    mounted_herder()
    print(f"Yamnaya unit actors written under {OUT}")


if __name__ == "__main__":
    main()
