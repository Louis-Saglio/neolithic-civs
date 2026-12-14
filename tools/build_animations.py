#!/usr/bin/env python3
"""Make new animations of the vanilla human skeleton by editing the keyframes of vanilla ones.

    tools/build_animations.py      # writes mod/art/animation/neolithic/biped/*.psa

0 A.D. ships its animations only as `.psa` files (the engine's cache of the
COLLADA sources, in public.zip), and loads a `.psa` directly when no `.dae`
exists. A `.psa` stores, for every frame, the transform of every bone in model
space (tools/pyrogenesis_files.py). Turning a limb is therefore: rotate the
limb's bone and every bone below it in the skeleton (art/skeletons/biped.xml)
about the limb's joint, frame by frame. Bones are named after the skeleton's
standard bones; their order in the file is the order of that tree.

Animations (actors name them `neolithic/biped/<name>.dae`):

    reap    Women's reaping with the flint sickle (gather_grain). From vanilla's
            butchering crouch (gatherer/gather_meat): the same squat over the
            ground, but the right hand is turned so that the sickle lies forward
            and low, its blade to the left where the left hand gathers the stalks,
            and swept from left to right twice per cycle, as a reaper cuts.
"""

import math
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import pyrogenesis_files as pf


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art/animation/neolithic/biped"


def skeleton() -> tuple[list[str], dict[int, int]]:
    """Names of the biped's bones in file order, and the parent of each (-1 for the root)."""
    with zipfile.ZipFile(pf.GAME_ZIP) as z:
        root = ET.fromstring(z.read("art/skeletons/biped.xml")).find("standard_skeleton")
    names: list[str] = []
    parent: dict[int, int] = {}

    def visit(node: ET.Element, up: int) -> None:
        for bone in node.findall("bone"):
            index = len(names)
            names.append(bone.get("name", ""))
            parent[index] = up
            visit(bone, index)

    visit(root, -1)
    return names, parent


NAMES, PARENT = skeleton()


def subtree(bone: str) -> list[int]:
    """The bone and every bone below it."""
    top = NAMES.index(bone)
    out = [top]
    for i in range(len(NAMES)):
        j = i
        while PARENT.get(j, -1) >= 0:
            j = PARENT[j]
            if j == top:
                out.append(i)
                break
    return out


def rotate_subtree(anim: pf.Animation, frame: int, bone: str, rotation: np.ndarray, pivot: np.ndarray) -> None:
    """Turn a bone and its children by `rotation` (model space) about `pivot`."""
    for i in subtree(bone):
        t = anim.translations[frame, i]
        anim.translations[frame, i] = pivot + rotation @ (t - pivot)
        anim.rotations[frame, i] = pf.quaternion(rotation @ pf.matrix(anim.rotations[frame, i]))


def frame_from(long_axis: np.ndarray, side: np.ndarray) -> np.ndarray:
    """Rotation whose Y axis is `long_axis` and whose X axis is as close as possible to `side`."""
    y = long_axis / np.linalg.norm(long_axis)
    x = side - y * np.dot(side, y)
    x /= np.linalg.norm(x)
    return np.column_stack([x, y, np.cross(x, y)])


def reap() -> pf.Animation:
    anim = pf.read_psa(pf.vanilla("art/animation/biped/gatherer/gather_meat.dae"))
    weapon = NAMES.index("weapon_R")
    left = np.array([1.0, 0.0, 0.0])  # the body's left; its front is -Z
    for f in range(anim.frames):
        phase = 2 * math.pi * 2 * f / anim.frames  # two strokes per cycle
        sweep = math.radians(30) * math.sin(phase)
        forward = np.array([math.sin(sweep) * 0.9 + 0.15, -0.35, -math.cos(sweep)])
        target = frame_from(forward, left)
        current = pf.matrix(anim.rotations[f, weapon])
        rotation = target @ current.T
        rotate_subtree(anim, f, "hand_R", rotation, anim.translations[f, NAMES.index("hand_R")].copy())
    anim.name = "reap"
    return anim


ANIMATIONS = {"reap": reap}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in ANIMATIONS.items():
        (OUT / f"{name}.psa").write_bytes(pf.write_psa(make()))
        print(f"[animations] {name}")


if __name__ == "__main__":
    main()
