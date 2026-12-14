"""Read and write 0 A.D.'s binary model (`.pmd`) and animation (`.psa`) files.

The engine converts every COLLADA mesh and animation to these formats and
caches them; 0 A.D.'s release ships only the cached files (in public.zip), and
the engine loads a `.pmd` or `.psa` directly when no `.dae` source exists
(source/graphics/ModelDef.cpp, SkeletonAnimDef.cpp). The art tools of this
repository derive new meshes and animations from vanilla ones with this
module: scaled animals, new poses of the human skeleton.

Conventions of the formats (0.28):

- PMD (PSMD, version 3 or 4): vertices in the bind pose, in model space (Y up,
  the front of a person towards -Z), each with up to four bone weights; then
  faces, the bind pose of every bone (translation and rotation in model space)
  and the prop points (bone index, position and rotation relative to the bone).
- PSA (PSSA, version 1): for every frame, the transform of every bone in model
  space (not relative to its parent): the engine builds each bone matrix from
  its key alone (CSkeletonAnimDef::BuildBoneMatrices). A pose therefore moves a
  bone and its children only if every child's key is moved with it.

Quaternions are stored (x, y, z, w); `matrix` and `quaternion` convert.
"""

from __future__ import annotations

import struct
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")


def vanilla(path: str) -> bytes:
    """A file of 0 A.D.'s public mod by its source path (e.g. `art/meshes/skeletal/new/m_tunic_short.dae`):
    the engine's cached conversion for COLLADA files, the file itself otherwise."""
    with zipfile.ZipFile(GAME_ZIP) as archive:
        names = set(archive.namelist())
        for candidate in (
            f"{path}.cached.pmd",
            f"{path}.cached.psa",
            f"{path}.cached.dds",
            path,
        ):
            if candidate in names:
                return archive.read(candidate)
    raise FileNotFoundError(path)


# --------------------------------------------------------------------------- maths


def matrix(q) -> np.ndarray:
    """3x3 rotation matrix of a quaternion (x, y, z, w), as CQuaternion::ToMatrix."""
    x, y, z, w = q
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )


def quaternion(m: np.ndarray) -> np.ndarray:
    """Quaternion (x, y, z, w) of a 3x3 rotation matrix."""
    trace = m[0, 0] + m[1, 1] + m[2, 2]
    if trace > 0:
        s = 0.5 / np.sqrt(trace + 1.0)
        q = [(m[2, 1] - m[1, 2]) * s, (m[0, 2] - m[2, 0]) * s, (m[1, 0] - m[0, 1]) * s, 0.25 / s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = 2.0 * np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2])
        q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = 2.0 * np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2])
        q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = 2.0 * np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1])
        q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def axis_angle(axis, angle: float) -> np.ndarray:
    """3x3 rotation of `angle` radians about `axis`."""
    a = np.asarray(axis, dtype=np.float64)
    a = a / np.linalg.norm(a)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * (k @ k)


def transform(translation, rotation) -> np.ndarray:
    """4x4 matrix of a key: rotate, then translate (CSkeletonAnimDef::BuildBoneMatrices)."""
    out = np.eye(4)
    out[:3, :3] = matrix(rotation)
    out[:3, 3] = translation
    return out


# --------------------------------------------------------------------------- PMD


@dataclass
class PropPoint:
    name: str
    bone: int  # 255: the model's root
    position: np.ndarray  # relative to the bone
    rotation: np.ndarray  # quaternion, relative to the bone


@dataclass
class Model:
    version: int
    positions: np.ndarray  # (n, 3) bind pose, model space
    normals: np.ndarray  # (n, 3)
    uvs: np.ndarray  # (n, sets, 2)
    bones_of_vertex: np.ndarray  # (n, 4) uint8, 255 = none
    weights: np.ndarray  # (n, 4)
    faces: np.ndarray  # (m, 3) uint16
    bone_translations: np.ndarray  # (b, 3) bind pose, model space
    bone_rotations: np.ndarray  # (b, 4)
    props: list[PropPoint] = field(default_factory=list)

    def prop(self, name: str) -> PropPoint:
        return next(p for p in self.props if p.name == name)

    def prop_matrix(self, name: str) -> np.ndarray:
        """4x4 model-space frame of a prop point in the bind pose."""
        p = self.prop(name)
        local = transform(p.position, p.rotation)
        if p.bone == 255:
            return local
        return transform(self.bone_translations[p.bone], self.bone_rotations[p.bone]) @ local


def read_pmd(data: bytes) -> Model:
    if data[:4] != b"PSMD":
        raise ValueError("not a PMD file")
    version = struct.unpack_from("<I", data, 4)[0]
    o = 12
    n = struct.unpack_from("<I", data, o)[0]
    o += 4
    sets = 1
    if version >= 4:
        sets = struct.unpack_from("<I", data, o)[0]
        o += 4
    stride = 12 + 12 + 8 * sets + 4 + 16
    raw = np.frombuffer(data, dtype=np.uint8, count=n * stride, offset=o).reshape(n, stride)
    floats = lambda a, b: raw[:, a:b].copy().view("<f4").astype(np.float64)  # noqa: E731
    positions, normals = floats(0, 12), floats(12, 24)
    uvs = floats(24, 24 + 8 * sets).reshape(n, sets, 2)
    bones_of_vertex = raw[:, 24 + 8 * sets : 28 + 8 * sets].copy()
    weights = floats(28 + 8 * sets, stride)
    o += n * stride
    m = struct.unpack_from("<I", data, o)[0]
    o += 4
    faces = np.frombuffer(data, dtype="<u2", count=3 * m, offset=o).reshape(m, 3).copy()
    o += 6 * m
    b = struct.unpack_from("<I", data, o)[0]
    o += 4
    bones = np.frombuffer(data, dtype="<f4", count=7 * b, offset=o).reshape(b, 7).astype(np.float64)
    o += 28 * b
    props = []
    if o < len(data):
        count = struct.unpack_from("<I", data, o)[0]
        o += 4
        for _ in range(count):
            length = struct.unpack_from("<I", data, o)[0]
            o += 4
            name = data[o : o + length].decode()
            o += length
            values = struct.unpack_from("<7f", data, o)
            bone = data[o + 28]
            o += 29
            props.append(PropPoint(name, bone, np.array(values[:3]), np.array(values[3:])))
    translations, rotations = bones[:, :3].copy(), bones[:, 3:].copy()
    return Model(version, positions, normals, uvs, bones_of_vertex, weights, faces, translations, rotations, props)


def write_pmd(model: Model) -> bytes:
    n = len(model.positions)
    sets = model.uvs.shape[1]
    body = bytearray()
    body += struct.pack("<I", n)
    if model.version >= 4:
        body += struct.pack("<I", sets)
    for i in range(n):
        body += struct.pack("<3f", *model.positions[i])
        body += struct.pack("<3f", *model.normals[i])
        for s in range(sets):
            body += struct.pack("<2f", *model.uvs[i, s])
        body += bytes(model.bones_of_vertex[i])
        body += struct.pack("<4f", *model.weights[i])
    body += struct.pack("<I", len(model.faces))
    body += model.faces.astype("<u2").tobytes()
    body += struct.pack("<I", len(model.bone_translations))
    for t, r in zip(model.bone_translations, model.bone_rotations, strict=True):
        body += struct.pack("<7f", *t, *r)
    body += struct.pack("<I", len(model.props))
    for p in model.props:
        name = p.name.encode()
        body += struct.pack("<I", len(name)) + name
        body += struct.pack("<7f", *p.position, *p.rotation) + bytes([p.bone])
    return b"PSMD" + struct.pack("<II", model.version, len(body)) + bytes(body)


# --------------------------------------------------------------------------- PSA


@dataclass
class Animation:
    name: str
    frame_time: float  # milliseconds per frame
    translations: np.ndarray  # (frames, bones, 3), model space
    rotations: np.ndarray  # (frames, bones, 4)

    @property
    def frames(self) -> int:
        return self.translations.shape[0]


def read_psa(data: bytes) -> Animation:
    if data[:4] != b"PSSA":
        raise ValueError("not a PSA file")
    o = 12
    length = struct.unpack_from("<I", data, o)[0]
    o += 4
    name = data[o : o + length].decode(errors="replace")
    o += length
    frame_time = struct.unpack_from("<f", data, o)[0]
    o += 4
    keys, frames = struct.unpack_from("<II", data, o)
    o += 8
    values = np.frombuffer(data, dtype="<f4", count=7 * keys * frames, offset=o).astype(np.float64)
    values = values.reshape(frames, keys, 7)
    return Animation(name, frame_time, values[..., :3].copy(), values[..., 3:].copy())


def write_psa(animation: Animation) -> bytes:
    frames, keys = animation.translations.shape[:2]
    name = animation.name.encode()
    body = struct.pack("<I", len(name)) + name + struct.pack("<f", animation.frame_time)
    body += struct.pack("<II", keys, frames)
    values = np.concatenate([animation.translations, animation.rotations], axis=-1).astype("<f4")
    body += values.tobytes()
    return b"PSSA" + struct.pack("<II", 1, len(body)) + body
