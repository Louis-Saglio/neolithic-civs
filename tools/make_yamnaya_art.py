#!/usr/bin/env python3
"""Make the Yamnaya Mounted herder: 0 A.D.'s horse and a rider in the Yamnaya hide clothing.

    tools/make_yamnaya_art.py

The other Yamnaya people are written by tools/build_actors.py with the rest of
the people (docs/civs/yamnaya.md, section 14). The output is committed.
"""

from pathlib import Path


OUT = Path(__file__).resolve().parent.parent / "mod/art/actors/units/neolithic/yamn"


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
        <prop actor="props/units/heads/neolithic/steppe_male.xml" attachpoint="head"/>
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
        f'    <variant frequency="1" name="yamn_tunic_0{n}">\n      <textures>\n'
        f'        <texture file="skeletal/neolithic/yamn_tunic_0{n}.png" name="baseTex"/>\n'
        "      </textures>\n    </variant>\n"
        for n in (1, 2, 3, 4, 5)
    )
    (OUT / "mounted_herder.xml").write_text(HORSE)
    (OUT / "mounted_herder_rider.xml").write_text(RIDER.format(skins=skins))


def main() -> None:
    mounted_herder()
    print(f"Yamnaya Mounted herder written under {OUT}")


if __name__ == "__main__":
    main()
