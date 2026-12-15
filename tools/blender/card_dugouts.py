"""The Cardial canoes, after the dugouts of La Marmotta (Italian Impressa, analogy).

    blender -b --factory-startup --python tools/blender/card_dugouts.py -- --out mod/art

No boat of the Cardial proper is known; the five dugouts of La Marmotta, a
lake village of the same horizon, are the analogy (docs/research/cardial.md,
section 8): Canoe 1, oak, 10.43 m long, 1.15 m wide at the stern and 0.85 m
at the bow, 44-65 cm deep, with four transverse reinforcements left in the
trunk (the Long dugout, which carries people and flocks); Canoe 2, alder,
5.4 m by 0.40 m, "probably for fishing" (the Fishing canoe); Canoe 3, alder,
8.35 m by 0.58 m, with three reinforcements (the Trade canoe). The hulls are
the trunk of tools/blender/dugout.py at these proportions and share its
texture. At the game's scale (the person is 3.85 tall, about 2.3 units to
the metre) the lengths are shortened to the ships' footprints: 19, 10 and
15 units; widths and depths keep the canoes' proportions. The crews paddle
on alternate sides (tools/build_actors.py), four in the Long dugout.
"""

import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dugout
from neolithic_art.model import Model, main


HULLS = {
    # Canoe 1: wide and deep, four reinforcements; four paddlers, the flock's room between them.
    "card_dugout_long": dugout.Hull(
        length=19.0,
        radius=1.25,
        bow_ratio=0.74,
        axis_z=-0.2,
        rim_z=0.72,
        wall=0.16,
        floor=0.22,
        solid_end=1.0,
        ribs=(0.3, 0.45, 0.6, 0.75),
        crew=(0.84, 0.66, 0.38, 0.17),
        bundles=(0.52,),
        catch=0.52,
    ),
    # Canoe 2: narrow and light, a paddler at each end.
    "card_dugout_fishing": dugout.Hull(
        length=10.0,
        radius=0.55,
        bow_ratio=0.9,
        axis_z=-0.08,
        rim_z=0.36,
        wall=0.08,
        floor=0.12,
        solid_end=0.55,
        crew=(0.74, 0.22),
        bundles=(),
        catch=0.48,
    ),
    # Canoe 3: long and narrow, three reinforcements, bundles of goods amidships.
    "card_dugout_trade": dugout.Hull(
        length=15.0,
        radius=0.72,
        bow_ratio=0.86,
        axis_z=-0.11,
        rim_z=0.44,
        wall=0.1,
        floor=0.15,
        solid_end=0.7,
        ribs=(0.32, 0.5, 0.68),
        crew=(0.8, 0.18),
        bundles=(0.41, 0.59),
        pole=False,
        catch=0.5,
    ),
}


def model(name: str, hull: dugout.Hull) -> Model:
    return Model(
        name=name,
        atlas_size=512,
        regions=dugout.REGIONS,
        paint=dugout.paint,
        build=lambda atlas: dugout.build_hull(atlas, hull),
        texture="dugout",
    )


if __name__ == "__main__":
    for MODEL in (model(name, hull) for name, hull in HULLS.items()):
        main(MODEL)
