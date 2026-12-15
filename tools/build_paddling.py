#!/usr/bin/env python3
"""Paddling on the right side: 0 A.D.'s Han fisherman's paddling, mirrored.

    tools/build_paddling.py

Writes into mod/art (the output is committed; a rebuild leaves `git status` clean):

| file | what |
|---|---|
| animation/neolithic/paddler/han_*_right.psa | the Han fisherman's rest (idle_01 to 03) and stroke (move), mirrored |

0 A.D.'s Han fishermen kneel in their boat and paddle on their left, the
paddle (props/units/row.xml) in the left hand (art/variants/biped/fisher/
base_han.xml). The dugouts' crews paddle on alternate sides, as two people
in a canoe do: the bow paddler on the left with these animations as they
are, the stern paddler on the right with their mirror image. The biped
skeleton's binds are symmetric (a left bone's bind is the mirror of its
right twin's: x negated, quaternion (x, -y, -z, w)), so each key of a bone
becomes the mirrored key of its twin. The paddle is symmetric about its own
thin axis, so the same mesh in the right hand is the mirror of the left one.
The actors come from tools/build_actors.py (`write_boat_crew`).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import pyrogenesis_files as pf  # noqa: E402


OUT = REPO / "mod/art/animation/neolithic/paddler"
# The standard biped skeleton (art/skeletons/biped.xml), bones in file order.
BONES = (
    "hip",
    "spine",
    "spine1",
    "chest",
    "shoulder_L",
    "arm_L",
    "forearm_L",
    "hand_L",
    "finger_L",
    "fingertip_L",
    "shield",
    "weapon_bow",
    "ammo",
    "weapon_L",
    "shield_arm",
    "neck",
    "head",
    "helmet",
    "neck_guard",
    "shoulder_R",
    "arm_R",
    "forearm_R",
    "hand_R",
    "finger_R",
    "fingertip_R",
    "weapon_R",
    "projectile",
    "cape1",
    "cape2",
    "cape3",
    "thigh_L",
    "leg_L",
    "foot_L",
    "thigh_R",
    "leg_R",
    "foot_R",
    "sheath_01_R",
    "sheath_01_L",
    "sheath_02_R",
    "sheath_02_L",
    "quiver_R",
    "quiver_L",
    "knee_L",
    "knee_R",
    "elbow_L",
    "elbow_R",
)
ANIMATIONS = ("han_idle_01", "han_idle_02", "han_idle_03", "han_move")


def twin(name: str) -> str:
    if name.endswith("_L"):
        return name[:-2] + "_R"
    if name.endswith("_R"):
        return name[:-2] + "_L"
    return name


def mirrored(anim: pf.Animation) -> pf.Animation:
    order = [BONES.index(twin(name)) for name in BONES]
    translations = anim.translations[:, order] * np.array([-1.0, 1.0, 1.0])
    rotations = anim.rotations[:, order] * np.array([1.0, -1.0, -1.0, 1.0])
    return pf.Animation(anim.name, anim.frame_time, translations, rotations)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ANIMATIONS:
        anim = pf.read_psa(pf.vanilla(f"art/animation/biped/fisher/{name}.dae"))
        if anim.translations.shape[1] != len(BONES):
            raise SystemExit(f"{name}: {anim.translations.shape[1]} bones, the biped has {len(BONES)}")
        (OUT / f"{name}_right.psa").write_bytes(pf.write_psa(mirrored(anim)))
    print(f"{len(ANIMATIONS)} animations written under {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
