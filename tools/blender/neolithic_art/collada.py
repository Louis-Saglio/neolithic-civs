"""Static-mesh COLLADA 1.4.1 writer for the Pyrogenesis converter.

Blender 5 has no COLLADA exporter and the engine only reads `.dae`. The
engine's converter (FCollada, source/collada/PMDConvert.cpp) is picky:

- exactly one geometry instance in the scene, with one `<triangles>` group
  (therefore one material, hence one texture atlas per model);
- positions, normals and one UV set are required; a second UV set (the `ao` layer of
  `ao.py`) is read as the ambient-occlusion texture's coordinates (`aoTex`);
- vertices are re-indexed by the converter, so we write one flat index stream
  where position, normal and UV share the same index;
- 16-bit indices: at most 65535 vertices;
- with `<up_axis>Y_UP</up_axis>` the converter negates Z to get to the game's
  left-handed Y-up system, which keeps counter-clockwise faces front-facing.

So a Blender point (x, y, z) is written as (x, z, -y) and ends up in the game
at (x, z, y): Blender's Y axis is the game's Z axis.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np


MAX_VERTICES = 65535


def mesh_to_arrays(obj) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]:
    """Triangulate a Blender object into welded game-space arrays.

    Returns (positions[n,3], normals[n,3], uvs[n,2], triangles[m,3], ao_uvs[n,2] or None) where
    corners are welded when position, normal and UVs all match. `uvs` come from the first UV layer,
    `ao_uvs` from the layer named `ao` if there is one.
    """
    import bpy

    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = obj.evaluated_get(depsgraph).to_mesh()
    try:
        mesh.calc_loop_triangles()
        if not mesh.uv_layers:
            raise ValueError(f"{obj.name}: no UV layer")
        uv_layer = mesh.uv_layers[0]
        ao_layer = mesh.uv_layers.get("ao")
        matrix = np.array(obj.matrix_world)
        normal_matrix = np.linalg.inv(matrix[:3, :3]).T
        verts = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", verts)
        verts = verts.reshape(-1, 3)
        verts = verts @ matrix[:3, :3].T + matrix[:3, 3]
        corner_normals = np.array([c.vector for c in mesh.corner_normals]) @ normal_matrix.T
        corner_normals /= np.linalg.norm(corner_normals, axis=1, keepdims=True)
        uvs = np.empty(len(mesh.loops) * 2)
        uv_layer.data.foreach_get("uv", uvs)
        uvs = uvs.reshape(-1, 2)
        ao_uvs = None
        if ao_layer is not None:
            ao_uvs = np.empty(len(mesh.loops) * 2)
            ao_layer.data.foreach_get("uv", ao_uvs)
            ao_uvs = ao_uvs.reshape(-1, 2)

        welded: dict[tuple, int] = {}
        positions, normals, uv_out, ao_out, triangles = [], [], [], [], []
        for tri in mesh.loop_triangles:
            corner_ids = []
            for loop, vertex in zip(tri.loops, tri.vertices, strict=True):
                p, n, t = verts[vertex], corner_normals[loop], uvs[loop]
                a = ao_uvs[loop] if ao_uvs is not None else (0.0, 0.0)
                key = (*np.round(p, 5), *np.round(n, 3), *np.round(t, 5), *np.round(a, 5))
                if key not in welded:
                    welded[key] = len(positions)
                    positions.append(p)
                    normals.append(n)
                    uv_out.append(t)
                    ao_out.append(a)
                corner_ids.append(welded[key])
            triangles.append(corner_ids)
        return (
            np.array(positions),
            np.array(normals),
            np.array(uv_out),
            np.array(triangles, dtype=np.int64),
            np.array(ao_out) if ao_uvs is not None else None,
        )
    finally:
        obj.evaluated_get(depsgraph).to_mesh_clear()


def _float_source(source_id: str, values: np.ndarray, params: str) -> str:
    stride = values.shape[1]
    flat = " ".join(f"{v:.6g}" for v in values.reshape(-1))
    accessor_params = "".join(f'<param name="{p}" type="float"/>' for p in params)
    return (
        f'<source id="{source_id}"><float_array id="{source_id}-array" count="{values.size}">{flat}</float_array>'
        f'<technique_common><accessor source="#{source_id}-array" count="{len(values)}" stride="{stride}">'
        f"{accessor_params}"
        "</accessor></technique_common></source>"
    )


def write_dae(obj, path: Path, material: str = "neolithic", props: dict | None = None) -> dict:
    """Export a Blender mesh object to a COLLADA file the engine can convert.

    `props` maps prop point names to Blender points: each becomes an empty child node
    `prop-<name>` of the mesh node, which the converter turns into a static prop point
    (source/collada/PMDConvert.cpp, AddStaticPropPoints) for actors' `<prop attachpoint>`.
    Returns statistics (vertex and triangle counts) for the build log.
    """
    positions, normals, uvs, triangles, ao_uvs = mesh_to_arrays(obj)
    if len(positions) > MAX_VERTICES:
        raise ValueError(f"{obj.name}: {len(positions)} vertices exceed the engine's 16-bit index limit")

    # Blender (x, y, z) Z-up right-handed  →  COLLADA Y-up right-handed (x, z, -y).
    to_yup = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], axis=1)  # noqa: E731
    name = escape(obj.name)
    gid = f"{name}-mesh"
    ao_input = f'<input semantic="TEXCOORD" source="#{gid}-uv1" offset="0" set="1"/>' if ao_uvs is not None else ""
    ao_source = _float_source(gid + "-uv1", ao_uvs, "ST") + "\n" if ao_uvs is not None else ""
    indices = " ".join(map(str, triangles.reshape(-1)))
    prop_nodes = "".join(
        f'<node id="prop-{p}" name="prop-{p}"><translate>{x:.4f} {z:.4f} {-y:.4f}</translate>'
        # The converter turns every node from Y-up to Z-up, its rotation too: undo that, or a prop stands
        # on its back (a person lies down).
        "<rotate>1 0 0 -90</rotate></node>"
        for p, (x, y, z) in sorted((props or {}).items())
    )
    xml = f"""<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
<asset><contributor><authoring_tool>neolithic-civs Blender pipeline (tools/blender)</authoring_tool></contributor><unit meter="1" name="meter"/><up_axis>Y_UP</up_axis></asset>
<library_effects><effect id="{material}-fx"><profile_COMMON><technique sid="common"><lambert><diffuse><color>1 1 1 1</color></diffuse></lambert></technique></profile_COMMON></effect></library_effects>
<library_materials><material id="{material}" name="{material}"><instance_effect url="#{material}-fx"/></material></library_materials>
<library_geometries><geometry id="{gid}" name="{name}"><mesh>
{_float_source(gid + "-pos", to_yup(positions), "XYZ")}
{_float_source(gid + "-nrm", to_yup(normals), "XYZ")}
{_float_source(gid + "-uv", uvs, "ST")}
{ao_source}<vertices id="{gid}-vtx"><input semantic="POSITION" source="#{gid}-pos"/></vertices>
<triangles material="{material}" count="{len(triangles)}"><input semantic="VERTEX" source="#{gid}-vtx" offset="0"/><input semantic="NORMAL" source="#{gid}-nrm" offset="0"/><input semantic="TEXCOORD" source="#{gid}-uv" offset="0" set="0"/>{ao_input}<p>{indices}</p></triangles>
</mesh></geometry></library_geometries>
<library_visual_scenes><visual_scene id="Scene"><node id="{name}" name="{name}"><instance_geometry url="#{gid}"><bind_material><technique_common><instance_material symbol="{material}" target="#{material}"/></technique_common></bind_material></instance_geometry>{prop_nodes}</node></visual_scene></library_visual_scenes>
<scene><instance_visual_scene url="#Scene"/></scene>
</COLLADA>
"""  # noqa: E501
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(xml, encoding="utf-8")
    return {"vertices": len(positions), "triangles": len(triangles)}
