"""A MeshBuilder's faces as the arrays of the engine's binary model (`.pmd`), for skinned models.

The Blender pipeline exports static COLLADA meshes only; models with bones (the Yamnaya wagons, the hurdles
of the Screened gate) are written straight to `.pmd` and `.psa` with `tools/pyrogenesis_files.py`. This
module needs numpy only (no Blender).
"""

from __future__ import annotations

import numpy as np

from .geometry import MeshBuilder


# Authoring frame (x, y, z up) to the engine's model frame (x, z, y): a mirror (see collada.py).
AXES = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])


def bake(b: MeshBuilder, shift=(0.0, 0.0, 0.0)) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Faces of a builder as welded engine-frame arrays (positions, normals, uvs, triangles).

    Normals as MeshBuilder.to_blender makes them (area-weighted per smoothing key). The swap of y and z
    is a mirror, which turns the builder's counter-clockwise faces into the clockwise ones of the
    engine's files (as in every converted PMD). `shift` is added to the positions (engine frame)."""
    faces = b._faces  # the builder's own data, read-only here

    def pkey(p):
        return (round(p[0] * 1e4), round(p[1] * 1e4), round(p[2] * 1e4))

    accum: dict = {}
    for f in faces:
        if f.smooth is not None:
            for p in f.points:
                key = (pkey(p), f.smooth)
                accum[key] = accum.get(key, np.zeros(3)) + f.normal * f.area
    welded: dict = {}
    pos, nrm, uvs, tris = [], [], [], []
    for f in faces:
        ids = []
        for p, uv in zip(f.points, f.uvs, strict=True):
            n = f.normal if f.smooth is None else accum[(pkey(p), f.smooth)]
            n = n / (np.linalg.norm(n) or 1.0)
            key = (*np.round(p, 5), *np.round(n, 3), *np.round(uv, 5))
            if key not in welded:
                welded[key] = len(pos)
                pos.append(p)
                nrm.append(n)
                uvs.append(uv)
            ids.append(welded[key])
        for i in range(1, len(ids) - 1):
            tris.append((ids[0], ids[i], ids[i + 1]))
    pos, nrm = np.array(pos), np.array(nrm)
    sx, sy, sz = shift
    pos = np.stack([pos[:, 0] + sx, pos[:, 2] + sy, pos[:, 1] + sz], axis=1) if any(shift) else pos[:, [0, 2, 1]]
    nrm = nrm[:, [0, 2, 1]]
    return pos, nrm, np.array(uvs), np.array(tris, dtype=np.int64)


def to_engine(p, shift=(0.0, 0.0, 0.0)) -> np.ndarray:
    """A point of the authoring frame in the engine's model frame."""
    return AXES @ np.asarray(p, dtype=np.float64) + np.asarray(shift)


def rotation_to_engine(r: np.ndarray) -> np.ndarray:
    """A rotation of the authoring frame as the engine frame's (the mirror turns its sense)."""
    return AXES @ r @ AXES.T
