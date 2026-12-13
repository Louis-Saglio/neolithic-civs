# User guide

How to install the mod, start a game and play Linear Pottery. Back to the
[README](../README.md).

## Install

The mod needs 0 A.D. 0.28.0 (`pyrogenesis` on the path).

```sh
git clone https://github.com/Louis-Saglio/neolithic-civs.git
cd neolithic-civs
tools/install.sh
```

`tools/install.sh` links the `mod/` folder into 0 A.D.'s user mod folder
(`~/.local/share/0ad/mods/neolithic`), so an update of the clone applies at
the next game start. To remove the mod, delete that link.

## Start a game

```sh
tools/play.sh                     # 0 A.D. with the mod enabled
tools/play.sh --quick             # Linear Pottery against Linear Pottery (AI), mainland
tools/play.sh --quick --map alpine_lakes --seed 7 --size 320
```

From the main menu: Single player > Matches. The game setup offers Linear
Pottery only; 0 A.D.'s own civilisations are hidden, and "Random" picks among
the mod's civilisations. Random maps are the intended maps; skirmish maps
give Linear Pottery its own buildings in place of the map's, and scenario
maps built for 0 A.D.'s civilisations still load with those civilisations.

The mod can also be enabled from 0 A.D.'s Settings > Mod selection
(`neolithic`); `tools/play.sh` does it without changing the saved mod
selection.

## Flint

Flint takes the place of metal: the fourth resource, shown with a flint
icon, gathered from the mines of every map. Bowmen, centres, phase 3 and
many technologies need it. The best supply is often far away: plant a
Daughter hamlet beside it.

## Playing Linear Pottery

The longhouse farmers: a village of timber longhouses, cattle from the first
minute, the stone adze as tool and weapon, an army of Adze-men and Bowmen
only, and in the last phase ditches and palisades.

**Start.** A Founders' longhouse (civic centre), 4 Women, 2 Adze-men,
2 Bowmen, a Herd dog and, on random maps, 2 Cows instead of chickens.

**Longhouses grow.** Build a Longhouse (5 population), then upgrade it from
its selection panel:

| Stage | Adds | Population |
|---|---|---|
| 1, living section | housing | 5 |
| 2, byre section (Phase 1) | holds 2 animals, which give food over time | 7 |
| 3, grain loft (Phase 2) | food dropsite; trains Adze-men and Bowmen (Women after *Extended households*), one at a time | 10 |

There is no Barracks: every full Longhouse, the Founders' longhouse and the
Daughter hamlets train soldiers. Many small queues replace batches.

**Cattle.** Cows are trained at the Cattle pen from Phase 1. Put them in the
pen or in byre Longhouses (select the cows, right-click the building): each
cow there brings food over time, more after *Dairying* and *Mature herds*.
Cows outside can be slaughtered for meat.

**Spread.** Daughter hamlets (Phase 2) are cheap secondary centres with a
small territory. Workers near one gather flint and stone faster; build a
Flint-mining camp next to the source.

**Defend.** No towers. Ditch and palisade walls (Phase 2), with Screened
gates that shoot one arrow plus one per Bowman inside; the Great longhouse
and the centres shoot as usual. *Bowmen at the door* lets full Longhouses
shoot.

**Win.** The Great longhouse (Phase 3) trains the champions (Veteran
adze-bearer, Disc-mace bearer, Raider bowman) and heroes. The Ritual
enclosure is the wonder: in your territory, Elders heal faster and idle
soldiers regenerate health.

The full list of buildings, units, technologies and bonuses, with the
archaeology behind them, is in [civs/linear-pottery.md](civs/linear-pottery.md).

## Common problems

- **Linear Pottery is missing from the game setup.** The mod is not enabled:
  start with `tools/play.sh`, or enable `neolithic` in Settings > Mod
  selection.
- **"Incompatible mod" in the mod selection.** The mod is for 0 A.D. 0.28.0
  exactly.
- **Red error text at the top left of the screen.** A file of the mod failed
  to load; please report it with the text shown.
