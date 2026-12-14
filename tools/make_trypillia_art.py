#!/usr/bin/env python3
"""Make the Cucuteni-Trypillia stand-in art from the art already in the mod.

    tools/make_trypillia_art.py

Trypillia has no models of its own yet (docs/civs/cucuteni-trypillia.md,
section 14). Its people are the Linear Pottery unit actors with other clothes
and weapons, so that every animation of those actors (gathering each resource
subtype, building, fighting) carries over:

  - clothes: the Linear Pottery tunic and dress textures recoloured as undyed
    flax with red-brown shading (skeletal/neolithic/tryp_*.png);
  - Axe-hammer Warrior: the adze actor with a stone axe (the Woikos axe,
    meshes/props/neolithic/tryp/axe_hammer.dae, textures/skins/props/neolithic/tryp/tools.png),
    which it keeps in hand when it fights; the axe is held as `axe_hammer_held.dae`, the same mesh
    turned a quarter about its haft so that the blade hangs down at rest and leads in the swing
    (tools/blender/lbk_tools.py, `leading`);
  - Copper-axe Bearer: the same axe with a copper-tinted texture;
  - Dart Thrower: the unarmed actor with 0 A.D.'s javelin and javelin throw;
  - Spearman: the guard source actor (a flint-tipped spear, a hide over the
    shoulders) in the flax tunic;
  - Stone-mace Bearer: the Disc-mace bearer's body (painted tunic, brown fur)
    with a pear-shaped stone mace, swung with the disc mace's side blows;
  - Flint Miner: the Linear Pottery Flint miner as he is (chalk-dusted, bag of
    nodules, antler pick): the shared miner of the cores;
  - Healer and Keeper of the House Fire: the elders (staff, heal animation);
  - workers and bowmen: the Linear Pottery actors with the new clothes.

It also draws the emblem, writes the minimap frame of the civilisation code
and the rally point flag. The output is committed; rerun after the Linear
Pottery unit actors change, so that Trypillia keeps their animations.
"""

import io
import re
import zipfile
from pathlib import Path

import actor_derivation
from PIL import Image, ImageDraw


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
OUT_ACTORS = ART / "actors/units/neolithic/tryp"
SKINS = ART / "textures/skins/skeletal/neolithic"
PROPS = ART / "textures/skins/props/neolithic/tryp"
ZIP = "/usr/share/0ad/data/mods/public/public.zip"

# Undyed flax, shaded towards red-brown (the red body lines of the figurines are a hypothesis).
FLAX_DARK = (96, 46, 34)
FLAX_LIGHT = (232, 222, 196)
COPPER_DARK = (70, 34, 18)
COPPER_LIGHT = (214, 138, 84)

AXE_PROP = """<?xml version="1.0" encoding="utf-8"?>
<!-- {what} (tools/make_trypillia_art.py; mesh: the Woikos axe). -->
<actor version="1">
  <castshadow/>
  <group>
    <variant name="Base">
      <mesh>props/neolithic/tryp/axe_hammer_held.dae</mesh>
      <textures>
        <texture file="props/neolithic/tryp/{texture}.png" name="baseTex"/>
        <texture file="props/neolithic/tryp/tools_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <material>no_trans_norm_spec.xml</material>
</actor>
"""

FLAG = """<?xml version="1.0" encoding="utf-8"?>
<!--
  Rally point flag of Cucuteni-Trypillia (special/rallypoint asks for {civ}_waypoint_flag).
  Stand-in: the Iberian banner on 0 A.D.'s waypoint pole (tools/make_trypillia_art.py).
-->
<actor version="1">
  <castshadow/>
  <float/>
  <group>
    <variant file="others/waypoints/base.xml" frequency="1" name="Cucuteni-Trypillia Waypoint Flag">
      <textures>
        <texture file="props/banner_iberians.png" name="baseTex"/>
        <texture file="default_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <material>basic_trans_norm_spec.xml</material>
</actor>
"""


def held_axe():
    """`axe_hammer_held.dae`: the Woikos axe (blade at +X of the prop frame, as 0 A.D.'s tool axe) turned a
    quarter about its haft, blade to the prop frame's -Y, as `leading` turns the Linear Pottery tools.
    In the COLLADA file's Y-up axes a Blender point (x, y, z) is (x, z, -y): the turn maps (X, Y, Z) to
    (-Z, Y, X), for positions and normals alike."""
    meshes = ART / "meshes/props/neolithic/tryp"
    text = (meshes / "axe_hammer.dae").read_text()

    def turned(match):
        values = [float(v) for v in match.group(2).split()]
        out = []
        for i in range(0, len(values), 3):
            x, y, z = values[i : i + 3]
            out += [-z, y, x]
        return match.group(1) + " ".join(f"{v:.6g}" for v in out) + match.group(3)

    text, count = re.subn(r'(<float_array id="[^"]*-(?:pos|nrm)-array"[^>]*>)([^<]*)(<)', turned, text)
    assert count == 2, "axe_hammer.dae: positions and normals not found"
    (meshes / "axe_hammer_held.dae").write_text(text)


def gradient(image, dark, light):
    """Recolour an RGBA texture: its luminance mapped from dark to light, alpha kept."""
    image = image.convert("RGBA")
    grey = image.convert("L")
    channels = [
        grey.point(lambda v, lo=lo, hi=hi: lo + (hi - lo) * v // 255) for lo, hi in zip(dark, light, strict=True)
    ]
    out = Image.merge("RGB", channels)
    out.putalpha(image.getchannel("A"))
    return out


def textures():
    # The plain tunic and dress only: the Linear Pottery ranks' vests, leather and painted skins are theirs.
    sources = [*SKINS.glob("lbk_tunic_0*.png"), *SKINS.glob("lbk_tunic_ochre_0*.png"), *SKINS.glob("lbk_dress_0*.png")]
    for source in sorted(sources):
        gradient(Image.open(source), FLAX_DARK, FLAX_LIGHT).save(SKINS / source.name.replace("lbk_", "tryp_"))
    gradient(Image.open(PROPS / "tools.png"), COPPER_DARK, COPPER_LIGHT).save(PROPS / "tools_copper.png")


def tryp_skin(stem):
    return stem.replace("lbk_", "tryp_", 1)


def derive(source, target, comment, **kwargs):
    """A Trypillia actor from a Linear Pottery one: flax clothes, optionally another weapon and attack."""
    actor_derivation.derive(source, OUT_ACTORS / target, comment, tryp_skin, **kwargs)


def actors():
    OUT_ACTORS.mkdir(parents=True, exist_ok=True)
    props = ART / "actors/props/units/neolithic/tryp"
    props.mkdir(parents=True, exist_ok=True)
    held_axe()
    (props / "axe_hammer.xml").write_text(AXE_PROP.format(what="Stone axe-hammer", texture="tools"))
    (props / "copper_axe.xml").write_text(AXE_PROP.format(what="Copper hammer-axe", texture="tools_copper"))
    derive("unarmed_female.xml", "worker_female.xml", "Household Worker, female")
    derive("unarmed_male.xml", "worker_male.xml", "Household Worker, male; Speaker of the Assembly")
    derive("bow_male.xml", "bow_male.xml", "Bowman")
    derive(
        "adze_male.xml",
        "axe_hammer_male.xml",
        "Axe-hammer Warrior",
        weapon="props/units/neolithic/tryp/axe_hammer.xml",
        attack=actor_derivation.HELD_SWING,
    )
    derive(
        "adze_male.xml",
        "copper_axe_male.xml",
        "Copper-axe Bearer, Axe-bearer",
        weapon="props/units/neolithic/tryp/copper_axe.xml",
        attack=actor_derivation.HELD_SWING,
    )
    derive("elder_male.xml", "elder_male.xml", "Healer")
    derive("elder_female.xml", "elder_female.xml", "Keeper of the House Fire")
    derive(
        "unarmed_male.xml",
        "dart_male.xml",
        "Dart Thrower",
        weapon="props/units/weapons/jav.xml",
        attack="biped/attack_ranged_javelinist.xml",
    )
    derive("guard_male.xml", "spear_male.xml", "Spearman")
    derive(
        "champion_mace.xml",
        "stone_mace_male.xml",
        "Stone-mace Bearer",
        weapon="props/units/neolithic/stone_mace.xml",
        attack="neolithic/biped/attack_melee_side_held.xml",
        drop=("bevor", "fauld"),
    )
    actor_derivation.derive("miner.xml", OUT_ACTORS / "miner_male.xml", "Flint Miner", lambda stem: stem)
    (ART / "actors/props/special/common/tryp_waypoint_flag.xml").write_text(FLAG)


def emblem():
    """A 128 x 128 emblem: a painted pear-shaped pot with a horned lid, spirals in red and black on white."""
    scale = 4
    image = Image.new("RGBA", (128 * scale, 128 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    def s(*values):
        return [v * scale for v in values]

    draw.ellipse(s(4, 4, 124, 124), fill=(110, 38, 28, 255))
    draw.ellipse(s(10, 10, 118, 118), fill=(226, 196, 150, 255))
    # The pot: a wide shoulder over a narrow base.
    draw.ellipse(s(30, 40, 98, 96), fill=(236, 226, 206, 255), outline=(40, 28, 22, 255), width=2 * scale)
    draw.polygon(s(46, 92, 82, 92, 74, 108, 54, 108), fill=(236, 226, 206, 255), outline=(40, 28, 22, 255))
    # The lid with two horns.
    draw.rectangle(s(50, 34, 78, 42), fill=(180, 60, 40, 255), outline=(40, 28, 22, 255), width=scale)
    for horn in ((52, 34, 46, 26, 40, 22, 36, 14), (76, 34, 82, 26, 88, 22, 92, 14)):
        draw.line(s(*horn), fill=(110, 38, 28, 255), width=4 * scale, joint="curve")
    # Running spirals on the shoulder.
    for cx in (48, 64, 80):
        draw.arc(s(cx - 8, 54, cx + 8, 70), start=0, end=300, fill=(180, 60, 40, 255), width=2 * scale)
        draw.arc(s(cx - 4, 58, cx + 4, 66), start=180, end=480, fill=(40, 28, 22, 255), width=scale)
    draw.line(s(34, 76, 94, 76), fill=(40, 28, 22, 255), width=2 * scale)
    out = ART / "textures/ui/session/portraits/emblems/emblem_tryp.png"
    image.resize((128, 128), Image.Resampling.LANCZOS).save(out)
    with zipfile.ZipFile(ZIP) as archive:
        data = archive.read("art/textures/ui/session/icons/bkg/background_circle_iber.png.cached.dds")
    Image.open(io.BytesIO(data)).save(ART / "textures/ui/session/icons/bkg/background_circle_tryp.png")


def main():
    textures()
    actors()
    emblem()
    print(f"Trypillia art written under {ART}")


if __name__ == "__main__":
    main()
