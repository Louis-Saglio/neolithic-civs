"""Where each texel of a skinned mesh's texture lies on the body.

    position_map(model, size) -> TexelMap

A vanilla mesh's UV layout is only known through its triangles: rasterising
each triangle into texture space, with its corners' bind-pose positions and
bones interpolated, gives for every texel the point of the body it paints and
the bone that moves it. Textures can then be painted by body part and by
position (a dark fore-quarter, a pale muzzle, a band at the hem) instead of by
hand-measured pixel rectangles.

Texture rows run down from V = 1 (row = (1 - v) * height), as the engine reads
PNGs; tools/build_fauna.py and tools/build_skins.py use this module.
"""

from dataclasses import dataclass

import numpy as np
import pyrogenesis_files as pf


@dataclass
class TexelMap:
    covered: np.ndarray  # (h, w) bool: a triangle paints this texel
    position: np.ndarray  # (h, w, 3) bind-pose position, model space (x, y up, z)
    bone: np.ndarray  # (h, w) int: the bone with the largest weight (-1 where not covered)


def position_map(model: pf.Model, size: tuple[int, int], uv_set: int = 0) -> TexelMap:
    h, w = size
    covered = np.zeros((h, w), dtype=bool)
    position = np.zeros((h, w, 3))
    bone = np.full((h, w), -1, dtype=np.int32)
    main_bone = model.bones_of_vertex[np.arange(len(model.positions)), np.argmax(model.weights, axis=1)].astype(
        np.int32
    )
    for face in model.faces:
        uv = model.uvs[face, uv_set]
        px, py = uv[:, 0] * w - 0.5, (1 - uv[:, 1]) * h - 0.5
        x0, x1 = int(np.floor(px.min())), int(np.ceil(px.max()))
        y0, y1 = int(np.floor(py.min())), int(np.ceil(py.max()))
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w - 1), min(y1, h - 1)
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
        det = (py[1] - py[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (py[0] - py[2])
        if abs(det) < 1e-9:
            continue
        a = ((py[1] - py[2]) * (xx - px[2]) + (px[2] - px[1]) * (yy - py[2])) / det
        b = ((py[2] - py[0]) * (xx - px[2]) + (px[0] - px[2]) * (yy - py[2])) / det
        c = 1 - a - b
        eps = -0.6 / max(abs(det) ** 0.5, 1.0)  # a little over the edge, so seams get painted
        inside = (a >= eps) & (b >= eps) & (c >= eps)
        if not inside.any():
            continue
        p = model.positions[face]
        pos = a[..., None] * p[0] + b[..., None] * p[1] + c[..., None] * p[2]
        corner = np.argmax(np.stack([a, b, c]), axis=0)
        ys, xs = yy[inside], xx[inside]
        covered[ys, xs] = True
        position[ys, xs] = pos[inside]
        bone[ys, xs] = main_bone[face][corner[inside]]
    return TexelMap(covered, position, bone)


def grow(mask: np.ndarray, steps: int = 1) -> np.ndarray:
    """Dilate a boolean mask by `steps` texels (4-neighbourhood)."""
    out = mask.copy()
    for _ in range(steps):
        out[1:] |= out[:-1].copy()
        out[:-1] |= out[1:].copy()
        out[:, 1:] |= out[:, :-1].copy()
        out[:, :-1] |= out[:, 1:].copy()
    return out


def fill_gaps(values: np.ndarray, covered: np.ndarray, steps: int = 4) -> np.ndarray:
    """Spread covered texels' values into the uncovered ones around them (texture filtering at seams)."""
    out = values.copy()
    done = covered.copy()
    for _ in range(steps):
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            src = np.roll(np.roll(done, dy, axis=0), dx, axis=1)
            take = src & ~done
            out[take] = np.roll(np.roll(out, dy, axis=0), dx, axis=1)[take]
            done = done | take
    return out
