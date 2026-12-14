"""Load a 0 A.D. actor into Blender: meshes, textures, props, posed by an animation frame.

Reads the actor XML and everything it names from the mod first, then from 0 A.D.'s
public.zip (where meshes and animations are cached .pmd/.psa files and textures
cached .dds). Implements what a portrait needs from the engine's behaviour:

  - variants: in each group, the variant named in `prefer`, else the most
    frequent one (first on a tie); `file` variants from art/variants merge first;
  - meshes: .pmd (PSMD v3/v4) and static COLLADA (triangles, Y_UP or Z_UP),
    converted to game coordinates (left-handed, Y up) as the engine's converter
    does, then to Blender's (x, z, y);
  - skinning: vertex = sum(weight * pose * inverse bind) as CModel does, pose
    from one frame of a .psa (bone states in model space);
  - props: attached at prop points, relative to their bone's pose
    (CModel::ValidatePosition), recursively;
  - materials: the texture `baseTex`; its alpha is the player colour
    (player_*), the object colour (objectcolor*) or transparency (*trans*).

Game facts checked in the 0 A.D. 0.28 source: source/graphics/ModelDef.cpp,
Model.cpp, SkeletonAnimDef.cpp, source/collada/PMDConvert.cpp.
"""

import re
import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector


class Assets:
    """Files of the mod (a directory) over 0 A.D.'s public.zip."""

    def __init__(self, mod_dir, zip_path, cache_dir):
        self.mods = [Path(m) for m in (mod_dir if isinstance(mod_dir, (list, tuple)) else [mod_dir])]
        self.zip = zipfile.ZipFile(zip_path)
        self.names = set(self.zip.namelist())
        self.cache = Path(cache_dir)
        self.cache.mkdir(parents=True, exist_ok=True)

    def find(self, path, cached=()):
        """(bytes, actual name) of the first of path / path + each cached suffix that exists."""
        for mod in self.mods:
            if (mod / path).is_file():
                return (mod / path).read_bytes(), path
        for suffix in ("", *tuple(cached)):
            if path + suffix in self.names:
                return self.zip.read(path + suffix), path + suffix
        return None, None

    def file(self, path, cached=()):
        """A local file path for an asset (extracted from the zip into the cache)."""
        for mod in self.mods:
            if (mod / path).is_file():
                return mod / path
        data, name = self.find(path, cached)
        if data is None:
            return None
        out = self.cache / name
        if not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
        return out


# ------------------------------------------------------------------ actors


class Variant:
    def __init__(self):
        self.mesh = None
        self.textures = {}
        self.props = {}
        self.animations = []
        self.color = None
        self.material = None
        self.decal = None


def _merge(target, element):
    mesh = element.find("mesh")
    if mesh is not None and mesh.text:
        target.mesh = mesh.text.strip()
    for tex in element.iter("texture"):
        target.textures[tex.get("name", "baseTex")] = tex.get("file")
    props = element.find("props")
    if props is not None:
        for prop in props.findall("prop"):
            point = prop.get("attachpoint")
            if prop.get("actor"):
                target.props[point] = prop.get("actor")
            else:
                target.props.pop(point, None)
    animations = element.find("animations")
    if animations is not None:
        for anim in animations.findall("animation"):
            target.animations.append((anim.get("name", "").lower(), anim.get("file")))
    decal = element.find("decal")
    if decal is not None:
        target.decal = {k: float(decal.get(k, "0")) for k in ("width", "depth", "angle", "offsetx", "offsetz")}
    color = element.find("color")
    if color is not None and color.text:
        target.color = tuple(int(c) for c in color.text.split())


def _variant_file_name(assets, file):
    """The name of a variant defined in art/variants (the actor's element may not repeat it)."""
    if not file:
        return None
    data, _ = assets.find(f"art/variants/{file}")
    return ET.fromstring(data).get("name") if data is not None else None


def resolve_actor(assets, actor_path, prefer=(), rng=None, chosen=None):
    """The merged variant of an actor (art/actors/<actor_path>).

    With `rng` (a random.Random), a group none of whose variants is preferred picks one at random,
    weighted by frequency, as the engine does for each entity (CObjectBase::CalculateRandomRemainingSelections);
    the names picked are added to `chosen` (a list), which the engine passes on to the props as selections."""
    data, _ = assets.find(f"art/actors/{actor_path}")
    if data is None:
        raise FileNotFoundError(actor_path)
    root = ET.fromstring(data)
    result = Variant()
    prefer = [p.lower() for p in prefer]
    for group in root.findall("group"):
        variants = group.findall("variant")
        if not variants:
            continue

        def name_of(v):
            return (v.get("name") or _variant_file_name(assets, v.get("file")) or "").lower()

        def score(v):
            name = name_of(v)
            if name in prefer:
                return (1, -prefer.index(name))  # the earlier in `prefer`, the better
            return (0, float(v.get("frequency", "0")))

        best = variants[0]
        for v in variants:
            if score(v) > score(best):
                best = v
        if rng is not None and len(variants) > 1 and score(best)[0] == 0:

            def frequency(v):
                if v.get("frequency") is None and v.get("file"):  # the variant file's own frequency
                    vdata, _ = assets.find(f"art/variants/{v.get('file')}")
                    return int(ET.fromstring(vdata).get("frequency", "0")) if vdata is not None else 0
                return int(v.get("frequency", "0"))

            weights = [frequency(v) for v in variants]
            if not any(weights):
                weights = [1] * len(variants)
            best = rng.choices(variants, weights)[0]
            if chosen is not None and name_of(best):
                chosen.append(name_of(best))
        if best.get("file"):
            vdata, _ = assets.find(f"art/variants/{best.get('file')}")
            if vdata is not None:
                _merge(result, ET.fromstring(vdata))
        _merge(result, best)
    material = root.find("material")
    result.material = material.text.strip() if material is not None and material.text else "default.xml"
    return result


# ------------------------------------------------------------------ meshes


class Mesh:
    """Geometry in game coordinates."""

    def __init__(self):
        self.positions = []
        self.normals = []
        self.uvs = []
        self.blends = []  # per vertex: [(bone, weight)]
        self.faces = []
        self.bones = []  # bind pose: Matrix per bone (model space)
        self.props = {}  # name: (Matrix local, bone index or None)


def _quat(x, y, z, w):
    return Quaternion((w, x, y, z))


def _bone_matrix(t, q):
    return Matrix.Translation(Vector(t)) @ _quat(*q).to_matrix().to_4x4()


def read_pmd(data):
    assert data[:4] == b"PSMD"
    version = struct.unpack_from("<I", data, 4)[0]
    o = 12
    mesh = Mesh()
    (nv,) = struct.unpack_from("<I", data, o)
    o += 4
    uv_sets = 1
    if version >= 4:
        (uv_sets,) = struct.unpack_from("<I", data, o)
        o += 4
    for _ in range(nv):
        pos = struct.unpack_from("<3f", data, o)
        nrm = struct.unpack_from("<3f", data, o + 12)
        uv = struct.unpack_from("<2f", data, o + 24)
        o += 24 + 8 * uv_sets
        bones = struct.unpack_from("<4B", data, o)
        weights = struct.unpack_from("<4f", data, o + 4)
        o += 20
        mesh.positions.append(Vector(pos))
        mesh.normals.append(Vector(nrm))
        mesh.uvs.append(uv)
        mesh.blends.append([(b, w) for b, w in zip(bones, weights, strict=False) if b != 0xFF])
    (nf,) = struct.unpack_from("<I", data, o)
    o += 4
    for _ in range(nf):
        mesh.faces.append(struct.unpack_from("<3H", data, o))
        o += 6
    (nb,) = struct.unpack_from("<I", data, o)
    o += 4
    for _ in range(nb):
        t = struct.unpack_from("<3f", data, o)
        q = struct.unpack_from("<4f", data, o + 12)
        o += 28
        mesh.bones.append(_bone_matrix(t, q))
    if version >= 2 and o < len(data):
        (npp,) = struct.unpack_from("<I", data, o)
        o += 4
        for _ in range(npp):
            (n,) = struct.unpack_from("<I", data, o)
            name = data[o + 4 : o + 4 + n].decode()
            o += 4 + n
            t = struct.unpack_from("<3f", data, o)
            q = struct.unpack_from("<4f", data, o + 12)
            (bone,) = struct.unpack_from("<B", data, o + 28)
            o += 29
            mesh.props[name] = (_bone_matrix(t, q), None if bone == 0xFF else bone)
    return mesh


def read_psa(data, frame=0.0):
    """Bone matrices (model space) at a frame (a fraction 0..1 of the animation)."""
    assert data[:4] == b"PSSA"
    o = 12
    (n,) = struct.unpack_from("<I", data, o)
    o += 4 + n + 4
    nb, nf = struct.unpack_from("<II", data, o)
    o += 8
    k = min(int(frame * nf), nf - 1)
    o += k * nb * 28
    matrices = []
    for _ in range(nb):
        t = struct.unpack_from("<3f", data, o)
        q = struct.unpack_from("<4f", data, o + 12)
        o += 28
        matrices.append(_bone_matrix(t, q))
    return matrices


def _floats(text):
    return [float(v) for v in text.split()]


def read_dae(data):
    """A static COLLADA mesh (every triangles/polylist of every instanced geometry), in game coordinates."""
    text = data.decode("utf-8", "replace")
    text = re.sub(r'\sxmlns="[^"]+"', "", text, count=1)
    root = ET.fromstring(text)
    up = (root.findtext("asset/up_axis") or "Y_UP").strip()
    mesh = Mesh()
    geometries = {g.get("id"): g for g in root.iter("geometry")}

    def to_game(v):
        x, y, z = v
        return Vector((x, y, -z)) if up == "Y_UP" else Vector((x, z, y))

    def node_matrix(node):
        m = Matrix.Identity(4)
        for child in node:
            if child.tag == "matrix":
                vals = _floats(child.text)
                m = m @ Matrix([vals[0:4], vals[4:8], vals[8:12], vals[12:16]])
            elif child.tag == "translate":
                m = m @ Matrix.Translation(Vector(_floats(child.text)))
            elif child.tag == "rotate":
                x, y, z, a = _floats(child.text)
                m = m @ Matrix.Rotation(a * 3.14159265 / 180, 4, Vector((x, y, z)))
            elif child.tag == "scale":
                sx, sy, sz = _floats(child.text)
                m = m @ Matrix.Diagonal((sx, sy, sz, 1))
        return m

    def add_geometry(geom, matrix):
        sources = {}
        for src in geom.iter("source"):
            arr = src.find("float_array")
            acc = src.find("technique_common/accessor")
            stride = int(acc.get("stride", "1")) if acc is not None else 3
            vals = _floats(arr.text or "") if arr is not None else []
            sources[src.get("id")] = [vals[i : i + stride] for i in range(0, len(vals), stride)]
        vertices = {}
        for v in geom.iter("vertices"):
            for inp in v.findall("input"):
                if inp.get("semantic") == "POSITION":
                    vertices[v.get("id")] = sources[inp.get("source").lstrip("#")]
        normal_matrix = matrix.to_3x3().inverted_safe().transposed()
        for prim in list(geom.iter("triangles")) + list(geom.iter("polylist")):
            inputs = prim.findall("input")
            stride = max(int(i.get("offset", "0")) for i in inputs) + 1
            idx = [int(v) for v in (prim.findtext("p") or "").split()]
            counts = [int(c) for c in (prim.findtext("vcount") or "").split()] or None
            pos_off = nrm_off = uv_off = None
            pos_src = nrm_src = uv_src = None
            for inp in inputs:
                sem, off = inp.get("semantic"), int(inp.get("offset", "0"))
                src = inp.get("source").lstrip("#")
                if sem == "VERTEX":
                    pos_off, pos_src = off, vertices[src]
                elif sem == "NORMAL":
                    nrm_off, nrm_src = off, sources[src]
                elif sem == "TEXCOORD" and uv_src is None:
                    uv_off, uv_src = off, sources[src]
            corners = [idx[i : i + stride] for i in range(0, len(idx), stride)]
            polys = []
            if counts:
                k = 0
                for c in counts:
                    polys.append(corners[k : k + c])
                    k += c
            else:
                polys = [corners[i : i + 3] for i in range(0, len(corners), 3)]
            for poly in polys:
                face = []
                for corner in poly:
                    p = matrix @ Vector(pos_src[corner[pos_off]][:3])
                    n = (normal_matrix @ Vector(nrm_src[corner[nrm_off]][:3])) if nrm_src else Vector((0, 0, 1))
                    uv = tuple(uv_src[corner[uv_off]][:2]) if uv_src else (0.0, 0.0)
                    face.append(len(mesh.positions))
                    mesh.positions.append(to_game(p))
                    mesh.normals.append(to_game(n))
                    mesh.uvs.append(uv)
                    mesh.blends.append([])
                for i in range(1, len(face) - 1):
                    mesh.faces.append((face[0], face[i], face[i + 1]))

    def walk(node, parent):
        m = parent @ node_matrix(node)
        for inst in node.findall("instance_geometry"):
            geom = geometries.get(inst.get("url").lstrip("#"))
            if geom is not None:
                add_geometry(geom, m)
        name = node.get("name") or node.get("id") or ""
        if name.startswith("prop-") or name.startswith("prop_"):
            loc = to_game(m.to_translation())
            mesh.props[name[5:]] = (Matrix.Translation(loc), None)
        for child in node.findall("node"):
            walk(child, m)

    for scene in root.iter("visual_scene"):
        for node in scene.findall("node"):
            walk(node, Matrix.Identity(4))
    if not mesh.faces:
        for geom in geometries.values():
            add_geometry(geom, Matrix.Identity(4))
    return mesh


def _decal_mesh(decal):
    """A terrain decal as a flat quad slightly above the ground (game coordinates)."""
    mesh = Mesh()
    w, d = decal["width"] / 2, decal["depth"] / 2
    ox, oz = decal["offsetx"], decal["offsetz"]
    for x, z, u, v in ((-w, -d, 0, 1), (w, -d, 1, 1), (w, d, 1, 0), (-w, d, 0, 0)):
        mesh.positions.append(Vector((x + ox, 0.03, z + oz)))
        mesh.normals.append(Vector((0, 1, 0)))
        mesh.uvs.append((u, v))
        mesh.blends.append([])
    mesh.faces = [(0, 2, 1), (0, 3, 2)]
    return mesh


def load_mesh(assets, path):
    data, _ = assets.find(f"art/meshes/{path}", cached=(".cached.pmd",))
    if data is None and path.endswith(".dae"):
        data, _name = assets.find(f"art/meshes/{path[:-4]}.pmd")
    if data is None:
        raise FileNotFoundError(path)
    return read_pmd(data) if data[:4] == b"PSMD" else read_dae(data)


# --------------------------------------------------------------- materials

_IMAGES = {}


def _image(assets, file):
    if file in _IMAGES:
        return _IMAGES[file]
    path = assets.file(f"art/textures/skins/{file}", cached=(".cached.dds",))
    if path is None and file.endswith(".png"):
        path = assets.file(f"art/textures/skins/{file[:-4]}.dds", cached=(".cached.dds",))
    image = bpy.data.images.load(str(path)) if path else None
    if image is not None:
        # The alpha channel is a mask (player colour, object colour), not coverage: with Blender's
        # default (straight alpha, premultiplied on load) a texel of alpha 0 loses its colour and the
        # player-coloured cloth renders black.
        image.alpha_mode = "CHANNEL_PACKED"
    _IMAGES[file] = image
    return image


def make_material(assets, variant, player=(150, 40, 30)):
    """The Blender material for a variant: baseTex with its alpha used as the actor's material says."""
    base = variant.textures.get("baseTex")
    key = f"{base}|{variant.material}|{variant.color}|{player}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.75
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    image = _image(assets, base) if base else None
    if image is None:
        bsdf.inputs["Base Color"].default_value = (0.5, 0.45, 0.4, 1)
        return mat
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Cubic"
    material = (variant.material or "").lower()
    tint = None
    if "player" in material:
        tint = player
    elif "objectcolor" in material and variant.color:
        tint = variant.color
    colour_out = tex.outputs["Color"]
    if tint is not None:

        def lin(v):
            v /= 255
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

        tint_rgb = nodes.new("ShaderNodeRGB")
        tint_rgb.outputs[0].default_value = (lin(tint[0]), lin(tint[1]), lin(tint[2]), 1)
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        links.new(tex.outputs["Alpha"], mix.inputs["Factor"])
        links.new(tint_rgb.outputs[0], mix.inputs["A"])
        mix.inputs["B"].default_value = (1, 1, 1, 1)
        mul = nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        links.new(colour_out, mul.inputs["A"])
        links.new(mix.outputs["Result"], mul.inputs["B"])
        colour_out = mul.outputs["Result"]
    elif "trans" in material or "alpha" in material or "terrain" in material or variant.decal:
        links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    links.new(colour_out, bsdf.inputs["Base Color"])
    return mat


# ------------------------------------------------------------------ scene


def _to_blender(v):
    return (v[0], v[2], v[1])


def _build_object(name, mesh, positions, material):
    verts = [_to_blender(p) for p in positions]
    faces = [(c, b, a) for a, b, c in mesh.faces]
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    uv_layer = data.uv_layers.new()
    for poly in data.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vi = data.loops[li].vertex_index
            u, v = mesh.uvs[vi]
            uv_layer.data[li].uv = (u, v)
    data.materials.append(material)
    data.validate()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _animation(assets, variant, animation, frame):
    files = [f for n, f in variant.animations if n == animation.lower()]
    if not files:
        return None
    data, _ = assets.find(f"art/animation/{files[0]}", cached=(".cached.psa",))
    if data is None and files[0].endswith(".dae"):
        data, _ = assets.find(f"art/animation/{files[0][:-4]}.psa")
    return read_psa(data, frame) if data else None


def load_actor(
    assets,
    actor_path,
    transform=None,
    prefer=("idle",),
    animation="idle",
    frame=0.0,
    player=(150, 40, 30),
    skip_props=("projectile",),
    objects=None,
    name_prefix="",
    rng=None,
):
    """Build an actor's meshes in the scene; returns the list of objects created. With `rng`, each group
    without a preferred variant picks one at random (as for a new entity in the game), and the props
    prefer the names picked."""
    objects = [] if objects is None else objects
    transform = transform or Matrix.Identity(4)
    chosen = []
    variant = resolve_actor(assets, actor_path, (animation, *prefer) if animation else prefer, rng, chosen)
    prefer = (*prefer, *chosen)
    if variant.decal and not variant.mesh:
        mesh = _decal_mesh(variant.decal)
    elif not variant.mesh:
        mesh = Mesh()
    else:
        mesh = load_mesh(assets, variant.mesh)
    pose = None
    if mesh.bones:
        pose = _animation(assets, variant, animation, frame) if animation else None
        if pose is None and animation and animation.lower() != "idle":
            pose = _animation(assets, variant, "idle", 0.0)
        if pose is None or len(pose) < len(mesh.bones):
            pose = list(mesh.bones)
        skin = [pose[i] @ mesh.bones[i].inverted() for i in range(len(mesh.bones))]
        positions = []
        for p, blend in zip(mesh.positions, mesh.blends, strict=False):
            if not blend:
                positions.append(transform @ p)
                continue
            acc = Vector((0, 0, 0))
            for bone, weight in blend:
                acc += (skin[bone] @ p) * weight
            positions.append(transform @ acc)
    else:
        positions = [transform @ p for p in mesh.positions]
    base = (variant.textures.get("baseTex") or "").rsplit("/", 1)[-1]
    if mesh.faces and not base.startswith("null_"):  # null_white: a helper plane the terrain hides in game
        material = make_material(assets, variant, player)
        obj = _build_object(name_prefix + Path(actor_path).stem, mesh, positions, material)
        if variant.decal and not variant.mesh:
            obj["decal"] = True
        objects.append(obj)
    for point, prop_actor in variant.props.items():
        if point in skip_props:
            continue
        local, bone = (
            mesh.props.get(point, (Matrix.Identity(4), None)) if point != "root" else (Matrix.Identity(4), None)
        )
        if point not in mesh.props and point != "root":
            continue
        prop_matrix = transform @ pose[bone] @ local if bone is not None and pose is not None else transform @ local
        load_actor(
            assets, prop_actor, prop_matrix, prefer, animation, frame, player, skip_props, objects, name_prefix, rng
        )
    return objects
