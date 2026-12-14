"""Entry point of the Linear Pottery building scripts: meshes, decals and actors in one run.

A building script (tools/blender/lbk_<name>.py) declares a `Structure` and calls `main`:

    blender -b --factory-startup --python tools/blender/lbk_pits.py -- --out mod/art

A `Structure` lists every mesh the building needs (the finished building, its
foundation, its ruin) as builders using one atlas (by default the Linear Pottery
`lbk_atlas`; another civilisation names its own, `yamn_atlas`), the ground decals
painted for it, and the actors that put them together. `main` paints the atlas
(the shared Linear Pottery one unless `--skip-atlas`), builds each mesh, turns it by
half a turn (the engine draws models at rotation + pi, docs/DEVELOPER_GUIDE.md,
section Art), writes the COLLADA files, the decal textures and the actor XML.
Everything written is generated: edit the script, not the output.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType

import numpy as np

from . import ao, lbk_atlas
from .collada import write_dae
from .geometry import MeshBuilder
from .lbk_ground import scorched
from .texture import Atlas, Painted, save_decal


MESH_DIR = "meshes/structural/neolithic"
TEXTURE_DIR = "textures/skins/structural/neolithic"
ACTOR_DIR = "actors/structures/neolithic"
DECAL_ACTOR_DIR = "actors/props/structures/neolithic"

GARRISON_FLAG = "props/special/common/garrison_flag_generic.xml"


@dataclass
class Ground:
    """A ground decal: `paint(h_px, w_px)` returns (Painted, opacity); `width` (model X) and `depth`
    (model Y, the long axis) in metres. Written as `<name>.png` and the actor `props/.../<name>.xml`."""

    name: str
    width: float
    depth: float
    paint: Callable[[int, int], tuple[Painted, np.ndarray]]
    pixels_per_metre: float = 24.0
    normal_strength: float = 2.5

    @property
    def pixels(self) -> tuple[int, int]:
        def px(m: float) -> int:
            return int(min(1024, max(64, 2 ** round(math.log2(m * self.pixels_per_metre)))))

        return px(self.width), px(self.depth)

    @property
    def actor(self) -> str:
        return f"props/structures/neolithic/{self.name}.xml"


@dataclass
class Actor:
    """One actor XML under art/actors/structures/neolithic/ (`name` may hold a folder: `yamn/mat_tent`).

    kind: "building" (alive/death groups, garrison flag), "foundation" (Idle/scaffold groups with dust),
    "rubble" (smoke and embers of the burnt ruin), "plain" (a mesh and its props, nothing else)."""

    name: str
    mesh: str
    kind: str = "building"
    ground: Ground | None = None
    comment: str = ""
    props: list[tuple[str, str]] = field(default_factory=list)  # (actor, attach point)
    destruction: str = "large"  # structures/destruction_<size>.xml
    garrison: bool = True
    ao: bool = False  # set by `main` for buildings: an ambient-occlusion texture <mesh>_ao.png (ao.py)
    groups: list[list[tuple[str, int, list[tuple[str, str]]]]] = field(default_factory=list)  # (name, frequency, props)
    bake: bool = False  # bake ambient occlusion for a mesh that is not a building (a prop of one)
    look: str = "base"  # name of the first variant (the actor's own mesh)
    # Looks drawn at random for each entity (the engine picks one variant of the first group per actor seed):
    # each replaces `mesh`, `ground` and `props`; the actor's own are the first look.
    alternatives: list[Alternative] = field(default_factory=list)

    def looks(self) -> list[Alternative]:
        """Every look of the actor, its own first."""
        return [Alternative(self.look, self.mesh, self.ground, self.props), *self.alternatives]


@dataclass
class Alternative:
    """One look of an actor's first group: a variant `name` with its own mesh, decal and props."""

    name: str
    mesh: str
    ground: Ground | None = None
    props: list[tuple[str, str]] = field(default_factory=list)
    frequency: int = 1


@dataclass
class Structure:
    name: str
    meshes: dict[str, Callable[[Atlas], MeshBuilder]]
    actors: list[Actor]
    grounds: list[Ground] = field(default_factory=list)
    ambient_occlusion: bool = False  # bake an occlusion texture for each finished building (ao.py)
    # The atlas module (NAME, new_atlas(), paint(atlas)): the Linear Pottery one unless a civilisation has its own.
    atlas: ModuleType = lbk_atlas


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build a Linear Pottery building into a mod's art/ tree.")
    parser.add_argument("--out", type=Path, required=True, help="the mod's art/ directory (e.g. mod/art)")
    parser.add_argument("--blend", type=Path, help="also save the Blender scene here (for inspection, not committed)")
    parser.add_argument("--skip-atlas", action="store_true", help="do not repaint the shared atlas")
    parser.add_argument("--only", help="comma-separated mesh names to build (default: all)")
    return parser.parse_args(argv)


def _props_xml(props: list[tuple[str, str]], indent: str) -> str:
    return "".join(f'{indent}<prop actor="{a}" attachpoint="{p}"/>\n' for a, p in props)


def _look_xml(actor: Actor, look: Alternative, atlas_name: str, frequency: int) -> str:
    textures = (
        f'        <texture file="structural/neolithic/{atlas_name}.png" name="baseTex"/>\n'
        f'        <texture file="structural/neolithic/{atlas_name}_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
    )
    if actor.ao:
        textures += f'        <texture file="structural/neolithic/{look.mesh}_ao.png" name="aoTex"/>\n'
    props = list(look.props)
    if look.ground:
        props.insert(0, (look.ground.actor, "root"))
    if actor.kind == "rubble":
        props += [
            ("particle/smoke_light.xml", "smoke"),
            ("particle/flame_jav.xml", "embers"),
            ("particle/smoke_jav.xml", "embers"),
        ]
    props_block = f"      <props>\n{_props_xml(props, '        ')}      </props>\n" if props else ""
    return (
        f'    <variant frequency="{frequency}" name="{look.name}">\n'
        f"      <mesh>structural/neolithic/{look.mesh}.dae</mesh>\n"
        f"{props_block}"
        f"      <textures>\n{textures}      </textures>\n"
        "    </variant>\n"
    )


def actor_xml(actor: Actor, atlas_name: str = lbk_atlas.NAME) -> str:
    material = "player_trans_ao_norm_spec.xml" if actor.ao else "player_trans_norm_spec.xml"
    looks = "".join(
        _look_xml(actor, look, atlas_name, 1 if k == 0 and not actor.alternatives else look.frequency)
        for k, look in enumerate(actor.looks())
    )
    groups = ""
    if actor.kind == "building":
        if actor.garrison:
            groups += (
                "  <group>\n"
                '    <variant name="ungarrisoned" frequency="1"/>\n'
                '    <variant name="garrisoned">\n'
                "      <props>\n"
                f'        <prop actor="{GARRISON_FLAG}" attachpoint="garrisoned" selectable="false"/>\n'
                "      </props>\n"
                "    </variant>\n"
                "  </group>\n"
            )
        for group in actor.groups:
            groups += "  <group>\n"
            for name, frequency, extra in group:
                freq = f' frequency="{frequency}"' if frequency else ""
                groups += f'    <variant name="{name}"{freq}>\n'
                if extra:
                    groups += f"      <props>\n{_props_xml(extra, '        ')}      </props>\n"
                groups += "    </variant>\n"
            groups += "  </group>\n"
        groups += (
            "  <group>\n"
            '    <variant name="alive" frequency="1"/>\n'
            f'    <variant file="structures/destruction_{actor.destruction}.xml"/>\n'
            "  </group>\n"
        )
    elif actor.kind == "foundation":
        groups += (
            "  <group>\n"
            '    <variant frequency="1" name="Idle"/>\n'
            '    <variant name="scaffold">\n'
            "      <props>\n"
            '        <prop actor="particle/construction_dust.xml" attachpoint="root"/>\n'
            "      </props>\n"
            "    </variant>\n"
            "  </group>\n"
        )
    comment = f"<!--\n  {actor.comment}\n  Generated by tools/blender: edit the script, not this file.\n-->\n"
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f"{comment}"
        '<actor version="1">\n'
        "  <castshadow/>\n"
        "  <group>\n"
        f"{looks}"
        "  </group>\n"
        f"{groups}"
        f"  <material>{material}</material>\n"
        "</actor>\n"
    )


def ground_xml(ground: Ground) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f"<!-- Ground decal {ground.name}, {ground.width} x {ground.depth} m. Generated by tools/blender. -->\n"
        '<actor version="1">\n'
        "  <group>\n"
        '    <variant frequency="1" name="Base">\n'
        f'      <decal angle="0" depth="{ground.depth}" offsetx="0" offsetz="0" width="{ground.width}"/>\n'
        "      <textures>\n"
        f'        <texture file="structural/neolithic/{ground.name}.png" name="baseTex"/>\n'
        f'        <texture file="structural/neolithic/{ground.name}_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
        "  </group>\n"
        "  <material>terrain_norm_spec.xml</material>\n"
        "</actor>\n"
    )


def add_actor_prop_points(builder, actor: Actor | None) -> None:
    """Give a mesh the prop points its generated actor attaches to and the script did not place.

    A building's actor shows the garrison flag at `garrisoned`, a ruin's smoke and embers at `smoke` and
    `embers`; the engine logs an error for each point the mesh lacks. Scripts place them where they fit
    (beside a door, on the heap); a mesh without them gets one at a corner of its front (garrison) or at
    the centre of its extent (ruin)."""
    if actor is None:
        return
    lo, hi = builder.bounds()
    if actor.kind == "building" and actor.garrison and "garrisoned" not in builder.prop_points:
        builder.prop_point("garrisoned", (hi[0] - 1.0, hi[1] - 1.0, 0.0))
    if actor.kind == "rubble":
        centre = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
        if "smoke" not in builder.prop_points:
            builder.prop_point("smoke", (centre[0], centre[1], hi[2]))
        if "embers" not in builder.prop_points:
            builder.prop_point("embers", (centre[0] + (hi[0] - lo[0]) * 0.2, centre[1], hi[2] * 0.6))


def main(structure: Structure) -> None:
    import bpy

    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit = structure.atlas
    atlas = kit.new_atlas()
    # `--skip-atlas` spares repainting the atlas every Linear Pottery script shares; an atlas of its own is painted
    # by each script that uses it (painting is seeded: the files come out the same).
    if not args.skip_atlas or kit is not lbk_atlas:
        kit.paint(atlas)
        written = atlas.save(args.out / TEXTURE_DIR, kit.NAME, normal_strength=1.6)
        print(f"[art] atlas: {', '.join(str(p) for p in written)}")
    only = set(args.only.split(",")) if args.only else None
    rubble = {a.mesh: a for a in structure.actors if a.kind == "rubble" and a.ground is None}
    # Finished buildings get their baked ambient occlusion (foundations and ruins are short-lived).
    baked = (
        {look.mesh for a in structure.actors if a.kind == "building" or a.bake for look in a.looks()}
        if structure.ambient_occlusion
        else set()
    )
    for a in structure.actors:
        a.ao = a.mesh in baked
    grounds = list(structure.grounds)
    by_mesh = {look.mesh: a for a in structure.actors for look in a.looks()}
    for stem, build in structure.meshes.items():
        if only and stem not in only:
            continue
        builder = build(atlas)
        add_actor_prop_points(builder, by_mesh.get(stem))
        if stem in rubble:
            # A ruin's decal: scorched earth over the heap's extent, centred on the entity like every decal.
            lo, hi = builder.bounds()
            half_x, half_y = max(abs(lo[0]), abs(hi[0])), max(abs(lo[1]), abs(hi[1]))
            seed = sum(map(ord, stem))
            ground = Ground(
                f"{stem}_ground", 2 * half_x + 3.0, 2 * half_y + 3.0, scorched(2 * half_x + 3.0, 2 * half_y + 3.0, seed)
            )
            ground.pixels_per_metre = 12.0
            rubble[stem].ground = ground
            grounds.append(ground)
        builder.rotate_z(math.pi)  # the engine adds pi to every entity's rotation
        obj = builder.to_blender(stem)
        if stem in baked:
            lo, hi = builder.bounds()
            size = 1024 if max(hi[0] - lo[0], hi[1] - lo[1]) > 20 else 512
            if ao.bake(obj, args.out / TEXTURE_DIR / f"{stem}_ao.png", size):
                print(f"[art] {stem}: ambient occlusion baked ({size} px)")
        stats = write_dae(obj, args.out / MESH_DIR / f"{stem}.dae", props=builder.prop_points)
        print(f"[art] {stem}: {stats['vertices']} vertices, {stats['triangles']} triangles")
    for ground in grounds:
        w, h = ground.pixels
        painted, alpha = ground.paint(h, w)
        save_decal(args.out / TEXTURE_DIR, ground.name, painted, alpha, ground.normal_strength)
        path = args.out / DECAL_ACTOR_DIR / f"{ground.name}.xml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(ground_xml(ground))
        print(f"[art] decal {ground.name}: {w}x{h} px")
    for actor in structure.actors:
        path = args.out / ACTOR_DIR / f"{actor.name}.xml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(actor_xml(actor, kit.NAME))
        print(f"[art] actor {path.relative_to(args.out)}")
    if args.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend))
