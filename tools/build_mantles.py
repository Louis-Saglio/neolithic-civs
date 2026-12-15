#!/usr/bin/env python3
"""Mantles worn on the body: skinned wraps, sashes and shawls cut from 0 A.D.'s own body mesh.

    tools/build_mantles.py              # meshes and textures
    tools/build_mantles.py tryp_shawl   # only these mantles

Writes into mod/art (the output is committed; a rebuild leaves `git status` clean):

| file | what |
|---|---|
| meshes/props/neolithic/mantle_<shape>.pmd | a skinned mantle (SHAPES) |
| textures/skins/props/neolithic/<mantle>.png | its hide, fur or cloth (MANTLES) |

The mantles were 0 A.D.'s skinned capes, pieces hanging free behind
the back that cross the body in some animations and read as a scrap of
cloth. No cloak is attested for any of the four cultures; where a prehistoric
mantle is documented it is a wrap with weight and folds, held by a belt, and
the Cucuteni-Trypillia figurines show a strip of cloth over one shoulder and a
scarf over both (docs/research/<culture>.md, section 4, outer garments). A
mantle here is part of the body
itself: the faces of 0 A.D.'s long-tunic man (m_tunic_long) inside a shape,
pushed out along their normals (a little at the body, more at the collar,
where a fur or a fold stands off the neck, and below the waist, where a long
wrap falls clear of the legs), with the body's own bone weights. It follows
every animation as the body does and cannot cross it. It is a prop at the
`root` point like the capes it replaces (tools/build_actors.py, `MANTLES`):
every mantle of the mod's people is one of these.

Shapes (heights on the 3.85 m body: shoulders 3.6, chest 3.3, waist 2.6, knee 1.3):

| shape | look |
|---|---|
| wrap | a hide or fleece over both shoulders and the back to the waist, closed over the top of the chest |
| long | a wrap to the knee, open down the front, its hem flared clear of the legs, a thick collar |
| steppe | the long wrap to below the knee, wider open, a heavier collar (Yamnaya) |
| laced | a wrap to the upper thigh, closed down the front (laced: painted) (Cardial) |
| shoulder | a hide over the left shoulder, across the chest and back to the right side (Cardial) |
| sash | a strip of cloth from the left shoulder across chest and back to the right hip (Cucuteni-Trypillia) |
| shawl | a broad shawl over both shoulders, a point down the back and one on the chest (Cucuteni-Trypillia) |
| f_wrap, f_shawl | the wrap and the shawl on 0 A.D.'s woman (f_dress) |

Textures are painted by tools/build_skins.py's painters, which take a
`height` (0 at an edge of the mantle, 1 at its collar or its middle) and paint
the edge in the owner's colour.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import pyrogenesis_files as pf  # noqa: E402
import texture_maps  # noqa: E402


MESH_OUT = REPO / "mod/art/meshes/props/neolithic"
# Bones of the biped (art/skeletons/biped.xml order).
TORSO = (0, 1, 2, 3)
SHOULDERS = (4, 19)
UPPER_ARMS = (5, 20)
THIGHS = (30, 33)


@dataclass(frozen=True)
class Shape:
    """Constraints on a point of the body (each a signed distance and the depth at which a painter's
    `height` reaches 1), and how far the mantle stands off the body."""

    constraints: Callable[[np.ndarray], list[tuple[np.ndarray, float]]]
    legs: bool = False  # the part over the thighs (a long wrap)
    arms: float = 3.12  # the part of the upper arms above this height (a cap over the shoulder)
    off: float = 0.045  # off the body
    collar: float = 0.1  # more at the neck
    flare: float = 0.0  # more below the waist, per metre below it
    refine: int = 1  # times the body's triangles are cut in four (narrow shapes need finer outlines)
    body: str = "m_tunic_long"  # the vanilla body it is cut from (f_dress for women)


def around(p: np.ndarray) -> np.ndarray:
    """The angle round the body's vertical axis, 0 at the front (-Z), in [-pi, pi]."""
    return np.arctan2(p[..., 0], -p[..., 2])


def front_to_back(p: np.ndarray, front: float, back: float) -> np.ndarray:
    """A height that runs from `front` (at the front) to `back` (at the back) round the body."""
    return front + (back - front) * (1 - np.cos(around(p))) / 2


def hem(front: float, back: float, scale: float = 0.5):
    return lambda p: [(p[..., 1] - front_to_back(p, front, back), scale)]


def open_front(p: np.ndarray, half: float, below: float) -> tuple[np.ndarray, float]:
    """Open down the front: `half` the angle of the opening, closed above `below`."""
    opening = half * np.clip((below - p[..., 1]) / 0.25, 0, 1)
    return np.abs(around(p)) - opening, 0.5


def wrap(p):
    return hem(3.02, 2.55)(p)


def long_wrap(p):
    return [*hem(1.7, 1.42)(p), open_front(p, 0.42, 3.32)]


def steppe(p):
    return [*hem(1.5, 1.28)(p), open_front(p, 0.55, 3.36)]


def laced(p):
    return hem(2.1, 1.88)(p)


def one_shoulder(p):
    """From the left shoulder (+X) down across the chest and the back to the right side."""
    x, y = p[..., 0], p[..., 1]
    return [((y - 3.42) + 1.3 * x, 0.35), (y - 2.5, 0.3)]


def sash(p):
    """A band 0.3 wide along the line from the left shoulder (0.3, 3.62) to the right hip (-0.36, 2.5)."""
    x, y = p[..., 0], p[..., 1]
    d = np.array([-0.66, -1.12]) / np.hypot(0.66, 1.12)
    n = np.array([-d[1], d[0]])
    across = (x - 0.3) * n[0] + (y - 3.62) * n[1]
    return [(0.15 - np.abs(across), 0.15), (y - 2.42, 0.2)]


def shawl(p):
    """Over both shoulders: a point down the back to 2.75, a point on the chest to 2.95."""
    x, y = p[..., 0], p[..., 1]
    theta = around(p)
    front = 2.95 + 0.85 * np.abs(x)
    back = 2.75 + 0.95 * np.abs(x)
    line = np.where(np.cos(theta) > 0, front, back)
    return [(y - line, 0.35)]


SHAPES = {
    "wrap": Shape(wrap, collar=0.1),
    "long": Shape(long_wrap, legs=True, collar=0.13, flare=0.2),
    "steppe": Shape(steppe, legs=True, collar=0.17, flare=0.24, off=0.055),
    "laced": Shape(laced, legs=True, collar=0.08, flare=0.12),
    "shoulder": Shape(one_shoulder, collar=0.06, refine=2),
    "sash": Shape(sash, arms=9.0, off=0.025, collar=0.0, refine=2),
    "shawl": Shape(shawl, off=0.035, collar=0.05),
    # Women (0 A.D.'s dress body): a wrap and a shawl.
    "f_wrap": Shape(wrap, collar=0.08, body="f_dress"),
    "f_shawl": Shape(shawl, off=0.035, collar=0.05, body="f_dress"),
}


def body(name: str) -> pf.Model:
    return pf.read_pmd(pf.vanilla(f"art/meshes/skeletal/new/{name}.dae"))


def allowed(p: np.ndarray, bone: np.ndarray, shape: Shape) -> np.ndarray:
    """Signed distance of the bone rule: the torso and shoulders, the top of the upper arms, the thighs of
    a long wrap; nothing else (neck, forearms, hands, legs)."""
    y = p[..., 1]
    out = np.full(bone.shape, -1.0)
    out = np.where(np.isin(bone, TORSO + SHOULDERS), 1.0, out)
    out = np.where(np.isin(bone, UPPER_ARMS), y - shape.arms, out)
    if shape.legs:
        out = np.where(np.isin(bone, THIGHS), 1.0, out)
    return out


def inside(p: np.ndarray, bone: np.ndarray, shape: Shape, margin: float = 0.0) -> np.ndarray:
    sd = allowed(p, bone, shape)
    for distance, _scale in shape.constraints(p):
        sd = np.minimum(sd, distance)
    return sd >= -margin


def height(p: np.ndarray, shape: Shape) -> np.ndarray:
    """0 at an edge of the mantle, 1 inside it (its collar or its middle), for the painters."""
    h = np.ones(p.shape[:-1])
    for distance, scale in shape.constraints(p):
        h = np.minimum(h, np.clip(distance / scale, 0, 1))
    return h


@dataclass
class Mesh:
    """Vertices (bind pose) and triangles of a part of the body, refined."""

    positions: np.ndarray
    normals: np.ndarray
    uvs: np.ndarray  # (n, 2)
    weights: list[dict[int, float]]
    faces: list[tuple[int, int, int]]

    def bone(self) -> np.ndarray:
        return np.array([max(w, key=w.get) for w in self.weights])


def subdivided(mesh: Mesh) -> Mesh:
    """Each triangle cut in four at the middles of its sides (weights, normals and UVs interpolated), so
    that the outline of a mantle follows its shape more closely than the body's coarse triangles."""
    positions, normals, uvs, weights = list(mesh.positions), list(mesh.normals), list(mesh.uvs), list(mesh.weights)
    middles: dict[tuple[int, int], int] = {}

    def middle(a: int, b: int) -> int:
        key = (min(a, b), max(a, b))
        if key not in middles:
            middles[key] = len(positions)
            positions.append((positions[a] + positions[b]) / 2)
            n = normals[a] + normals[b]
            normals.append(n / (np.linalg.norm(n) or 1))
            uvs.append((uvs[a] + uvs[b]) / 2)
            merged: dict[int, float] = {}
            for w in (weights[a], weights[b]):
                for bone, value in w.items():
                    merged[bone] = merged.get(bone, 0.0) + value / 2
            top = dict(sorted(merged.items(), key=lambda kv: -kv[1])[:4])
            total = sum(top.values())
            weights.append({bone: value / total for bone, value in top.items()})
        return middles[key]

    faces = []
    for a, b, c in mesh.faces:
        ab, bc, ca = middle(a, b), middle(b, c), middle(c, a)
        faces += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    return Mesh(np.array(positions), np.array(normals), np.array(uvs), weights, faces)


def body_part(src: pf.Model, shape: Shape) -> Mesh:
    """The faces of the body near the shape, refined."""
    p = src.positions
    bone = src.bones_of_vertex[np.arange(len(p)), np.argmax(src.weights, axis=1)]
    near = inside(p, bone, shape, margin=0.35)
    faces = [tuple(int(v) for v in f) for f in src.faces if near[f].any()]
    weights = [
        {int(b): float(w) for b, w in zip(src.bones_of_vertex[i], src.weights[i], strict=True) if b != 255 and w > 0}
        for i in range(len(p))
    ]
    mesh = Mesh(p.copy(), src.normals.copy(), src.uvs[:, 0].copy(), weights, faces)
    for _ in range(shape.refine):
        mesh = subdivided(mesh)
    return mesh


def mantle_mesh(shape: Shape) -> pf.Model:
    src = body(shape.body)
    part = body_part(src, shape)
    p = part.positions
    bone = part.bone()
    keep_vertex = inside(p, bone, shape)
    faces = [f for f in part.faces if keep_vertex[list(f)].all()]
    # Leave out faces turned towards the body's axis (between the legs).
    centre = lambda f: p[list(f)].mean(axis=0)  # noqa: E731
    faces = [
        f
        for f in faces
        if np.dot(np.cross(p[f[1]] - p[f[0]], p[f[2]] - p[f[0]])[[0, 2]], centre(f)[[0, 2]]) > -1e-6
        or not np.isin(bone[list(f)], THIGHS).any()
    ]
    used = np.unique(np.array(faces).ravel())
    index = {old: new for new, old in enumerate(used)}
    y = p[used, 1]
    bones = np.full((len(used), 4), 255, dtype=np.uint8)
    weights = np.zeros((len(used), 4))
    for row, i in enumerate(used):
        for k, (b, w) in enumerate(sorted(part.weights[i].items(), key=lambda kv: -kv[1])):
            bones[row, k], weights[row, k] = b, w
    collar = shape.collar * np.clip((y - 3.4) / 0.23, 0, 1) ** 1.5
    flare = shape.flare * np.clip(2.55 - y, 0, None)
    offset = shape.off + collar + flare
    normals = part.normals[used]
    # Below the waist the hem stands off sideways, not up or down.
    push = np.where((y < 2.55)[:, None], normals * np.array([1.0, 0.25, 1.0]), normals)
    push /= np.linalg.norm(push, axis=1, keepdims=True)
    return pf.Model(
        version=src.version,
        positions=p[used] + push * offset[:, None],
        normals=normals,
        uvs=part.uvs[used][:, None, :],
        bones_of_vertex=bones,
        weights=weights,
        faces=np.array([[index[v] for v in f] for f in faces], dtype=np.uint16),
        bone_translations=src.bone_translations,
        bone_rotations=src.bone_rotations,
    )


def texels(model: pf.Model) -> texture_maps.TexelMap:
    return texture_maps.position_map(model, (256, 256))


def write_meshes(names: set[str]) -> dict[str, pf.Model]:
    MESH_OUT.mkdir(parents=True, exist_ok=True)
    models = {}
    for name, shape in SHAPES.items():
        model = mantle_mesh(shape)
        models[name] = model
        if not names or f"mantle_{name}" in names or name in names:
            (MESH_OUT / f"mantle_{name}.pmd").write_bytes(pf.write_pmd(model))
            print(f"mantle_{name}: {len(model.positions)} vertices, {len(model.faces)} triangles")
    return models


def main() -> int:
    import build_skins

    names = set(sys.argv[1:])
    models = write_meshes(names)
    build_skins.body_mantles(names, models, SHAPES, height)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
