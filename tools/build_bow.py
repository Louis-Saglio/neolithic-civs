#!/usr/bin/env python3
"""Skin the self-bow to 0 A.D.'s bow skeleton, so that its string is drawn when the archer shoots.

    tools/build_bow.py [--plot frames.png]

Writes into mod/art (the output is committed; a rebuild leaves `git status` clean):

| file | what |
|---|---|
| meshes/props/neolithic/bow.pmd | the elm self-bow of tools/blender/lbk_tools.py (`bow_parts`), skinned |
| animation/neolithic/bow/bow_shoot.psa | 0 A.D.'s bow shot (`mechanical/weap_bow_attack`), moved to this bow |

0 A.D.'s bows (art/actors/props/units/weapons/bow_*.xml) are skinned to four
bones: the middle of the string (0), the grip (1) and the two nocks (2, 3).
Their `Attack_Ranged` variant plays `mechanical/weap_bow_attack` with the
archer's own shot: the string is drawn back to the ear and the limbs bend.
Here the stave is bound to the grip and, toward each end, more and more to
that end's nock; the string to the nocks and, toward its middle, to the
string bone. The bones keep the vanilla rotations and are moved to this
bow's grip, nocks and string, and the animation's keys are moved with them
(as tools/build_vehicles.py does for the wagons). The actor
(art/actors/props/units/neolithic/bow.xml) is written by tools/build_actors.py.

`--plot` draws the bow seen from the side at a few frames of the shot.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools/blender"))
sys.path.insert(0, str(REPO / "tools"))

import lbk_tools  # noqa: E402
import pyrogenesis_files as pf  # noqa: E402
from neolithic_art.engine_mesh import bake  # noqa: E402
from neolithic_art.texture import Atlas  # noqa: E402


ART = REPO / "mod/art"
MESH = ART / "meshes/props/neolithic/bow.pmd"
ANIMATION = ART / "animation/neolithic/bow/bow_shoot.psa"
STRING, GRIP, TOP, BOTTOM = 0, 1, 2, 3


def bow_model() -> tuple[pf.Model, pf.Model]:
    """This bow's PMD and 0 A.D.'s (for its bones)."""
    vanilla = pf.read_pmd(pf.vanilla("art/meshes/props/weapons/bow_greek.dae"))
    atlas = Atlas(lbk_tools.MODEL.atlas_size, lbk_tools.MODEL.regions)
    parts = []
    for part in lbk_tools.bow_parts(atlas):
        part.scale(lbk_tools.MODEL.scale)
        parts.append(bake(part))
    s = lbk_tools.MODEL.scale
    half, nock_z = lbk_tools.BOW_HALF * s, lbk_tools.BOW_DRIFT * s
    binds = np.array([(0.0, 0.0, nock_z - 0.004 * s), (0.0, 0.0, 0.0), (0.0, half, nock_z), (0.0, -half, nock_z)])
    positions, normals, uvs, faces, bones, weights = [], [], [], [], [], []
    offset = 0
    for k, (p, n, uv, tris) in enumerate(parts):
        t = np.clip(np.abs(p[:, 1]) / half, 0.0, 1.0)
        nock = np.where(p[:, 1] > 0, TOP, BOTTOM)
        if k == 0:  # the stave: the grip holds its middle, each nock its end
            w_end = np.clip((t - 0.1) / 0.9, 0.0, 1.0) ** 1.5
            pair = np.stack([np.full(len(p), GRIP), nock], axis=1)
        else:  # the string: the string bone holds its middle, each nock its end
            w_end = t
            pair = np.stack([np.full(len(p), STRING), nock], axis=1)
        b = np.full((len(p), 4), 255, dtype=np.uint8)
        w = np.zeros((len(p), 4))
        b[:, :2] = pair
        w[:, 0], w[:, 1] = 1.0 - w_end, w_end
        positions.append(p)
        normals.append(n)
        uvs.append(uv)
        faces.append(tris + offset)
        bones.append(b)
        weights.append(w)
        offset += len(p)
    model = pf.Model(
        4,
        np.concatenate(positions),
        np.concatenate(normals),
        np.concatenate(uvs)[:, None, :],
        np.concatenate(bones),
        np.concatenate(weights),
        np.concatenate(faces),
        binds,
        vanilla.bone_rotations.copy(),
        [],
    )
    return model, vanilla


def shot(model: pf.Model, vanilla: pf.Model) -> pf.Animation:
    anim = pf.read_psa(pf.vanilla("art/animation/mechanical/weap_bow_attack.dae"))
    shift = model.bone_translations - vanilla.bone_translations
    return pf.Animation(anim.name, anim.frame_time, anim.translations + shift[None], anim.rotations)


def posed(model: pf.Model, anim: pf.Animation, frame: int) -> np.ndarray:
    """Vertex positions at a frame (skinning as the engine does: pose x inverse bind)."""
    matrices = []
    for b in range(len(model.bone_translations)):
        bind = pf.transform(model.bone_translations[b], model.bone_rotations[b])
        pose = pf.transform(anim.translations[frame, b], anim.rotations[frame, b])
        matrices.append(pose @ np.linalg.inv(bind))
    out = np.zeros_like(model.positions)
    homogeneous = np.concatenate([model.positions, np.ones((len(model.positions), 1))], axis=1)
    for k in range(4):
        for b in range(len(matrices)):
            mask = model.bones_of_vertex[:, k] == b
            if mask.any():
                out[mask] += model.weights[mask, k, None] * (homogeneous[mask] @ matrices[b].T)[:, :3]
    return out


def plot(model: pf.Model, anim: pf.Animation, path: Path) -> None:
    from PIL import Image, ImageDraw

    frames = np.linspace(0, anim.translations.shape[0] - 1, 6).astype(int)
    image = Image.new("RGB", (180 * len(frames), 360), (235, 235, 225))
    draw = ImageDraw.Draw(image)
    for i, f in enumerate(frames):
        p = posed(model, anim, f)
        for a, b, c in model.faces:
            pts = [(i * 180 + 60 + p[v, 2] * 60, 180 - p[v, 1] * 60) for v in (a, b, c)]
            draw.polygon(pts, outline=(60, 40, 20))
        draw.text((i * 180 + 4, 4), f"frame {f}", fill=(0, 0, 0))
    image.save(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plot", type=Path, help="draw the bow from the side at a few frames of the shot")
    args = parser.parse_args()
    model, vanilla = bow_model()
    anim = shot(model, vanilla)
    MESH.write_bytes(pf.write_pmd(model))
    ANIMATION.parent.mkdir(parents=True, exist_ok=True)
    ANIMATION.write_bytes(pf.write_psa(anim))
    print(
        f"bow: {len(model.positions)} vertices, {len(model.faces)} triangles; shot: {anim.translations.shape[0]} frames"
    )
    if args.plot:
        plot(model, anim, args.plot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
