"""Derive the unit actors of another civilisation from the Linear Pottery ones.

Used by tools/make_trypillia_art.py and tools/make_yamnaya_art.py. A derived
actor keeps the Linear Pottery body, its variant files (so every gather, carry,
build, heal, fight and death animation of tools/build_actors.py carries over)
and changes what the civilisation's design asks for: the clothes' textures,
the weapon held, worn ornaments, the attack variant.
"""

import re
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
LBK_ACTORS = ART / "actors/units/neolithic/lbk"

# Swings of the melee weapon held in the body group (tools/build_actors.py): the weapon stays in hand.
HELD_SWING = "neolithic/biped/attack_melee_held.xml"


def derive(
    source: str,
    target: Path,
    comment: str,
    skin,
    weapon: str | None = None,
    attack: str | None = None,
    drop: tuple[str, ...] = (),
    plain: bool = False,
) -> None:
    """Write `target` from the Linear Pottery actor `source` (a file name under lbk/).

    - `skin(stem)` gives the texture stem for a Linear Pottery one (`lbk_tunic_01` -> ...);
    - `weapon`: the prop actor held in the right hand (the body group's `weapon_R`);
    - `attack`: the variant file that replaces the melee or ranged attack variant;
    - `drop`: attach points whose props the body group loses (worn ornaments);
    - `plain`: drop the Linear Pottery ornament group (one woman in two with a necklace).
    """
    text = (LBK_ACTORS / source).read_text()
    text = re.sub(r"skeletal/neolithic/(lbk_\w+)\.png", lambda m: f"skeletal/neolithic/{skin(m.group(1))}.png", text)
    text = re.sub(r'name="(lbk_\w+)"', lambda m: f'name="{skin(m.group(1))}"', text)
    for point in drop:
        text = re.sub(rf'\n\s*<prop attachpoint="{point}" actor="[^"]+"/>', "", text)
    if plain:
        text = re.sub(r'  <group>\n    <variant frequency="1" name="plain"/>.*?</group>\n', "", text, flags=re.S)
    if weapon is not None:
        held = f'<prop attachpoint="weapon_R" actor="{weapon}"/>'
        text, count = re.subn(r'<prop attachpoint="weapon_R" actor="[^"]+"/>', held, text, count=1)
        if not count:
            text = text.replace(
                '<prop attachpoint="head"',
                f'<prop attachpoint="weapon_R" actor="{weapon}"/>\n        <prop attachpoint="head"',
                1,
            )
    if attack is not None:
        text, count = re.subn(r'<variant file="[^"]*attack_(melee|ranged)[^"]*"/>', f'<variant file="{attack}"/>', text)
        assert count, f"{source}: no attack variant to replace"
    text = text.replace(
        '<actor version="1">',
        f'<!-- {comment} (derived from lbk/{source}, see tools/actor_derivation.py). -->\n<actor version="1">',
        1,
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
