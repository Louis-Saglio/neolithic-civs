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

From the main menu: Single player > Matches. The game setup offers the mod's
civilisations only; 0 A.D.'s own civilisations are hidden, and "Random" picks among
the mod's civilisations. Random maps are the intended maps; skirmish maps
give each civilisation its own buildings in place of the map's, and scenario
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
| 2, byre section (Phase 1) | raises Cows | 8 |
| 3, grain loft (Phase 2) | food dropsite; trains Adze-men and Bowmen, one at a time | 10 |

After *Extended households*, every Longhouse trains Women. Upgrading is
cheaper housing than a new Longhouse.

There is no Barracks: every full Longhouse, the Founders' longhouse and the
Daughter hamlets train soldiers. Many small queues replace batches.

**Cattle.** Cows are raised in the byres of the Longhouses from Phase 1. A
Cow gives milk (food) every few seconds while alive, wherever it stands, and
grows from 150 to 300 food in 10 minutes: keep it, slaughtering it early
wastes it. The herd is limited to one Cow per 5 population (the training
button shows the count and the limit). Workers who finish butchering a
carcass do not walk on to the live Cows. **Pigs**, from the Stock pen, are
for slaughter: cheap, fast to raise, 150 meat each.

**Spread.** Daughter hamlets (Phase 2) are cheap secondary centres with a
small territory. Workers near one gather flint and stone faster; the hamlet is
also their dropsite.

**Defend.** No towers. Ditch and palisade walls (Phase 2), with Screened
gates that shoot one arrow plus one per Bowman inside; the Great longhouse
and the centres shoot as usual. *Bowmen at the door* lets full Longhouses
take Bowmen in and shoot up to 3 arrows.

**Win.** The Great longhouse (Phase 3) trains the champions (Veteran
adze-bearer, Disc-mace bearer, Raider bowman) and heroes; two of the heroes,
the Master carpenter and the Arm-ring bearer, also come from the Founders'
longhouse in Phase 2. The Ritual
enclosure is the wonder: in your territory, Elders heal faster and idle
soldiers regenerate health.

The full list of buildings, units, technologies and bonuses, with the
archaeology behind them, is in [civs/linear-pottery.md](civs/linear-pottery.md).

## Playing the Yamnaya

The steppe herders: no field, no tower, no woodcutter's camp. Food comes from
the herds, resources go into ox wagons, and burial mounds hold the land.

**Start.** A Valley camp (civic centre), 4 Herders (men and women), 2 Archers,
2 Axe-hammer warriors, an Ox wagon, a Herd dog and, on random maps, 3 Sheep
instead of chickens.

**Food.** Build Stock pens: they are the food dropsites and raise the animals.
**Sheep** (50 food) are for slaughter: 100 meat each, butchered at once.
**Cattle** (from Phase 1) and **Horses** (after *Horse keeping*, Phase 2) are
kept: a Cow grows from 150 to 300 food in 10 minutes and gives milk wherever
it stands; Horses walk twice as fast and give milk after *Mare's milk*. Cattle
and Horses together are limited to one head per 2.5 population. Herders leave
live Cattle and Horses alone unless ordered to slaughter one. Berries and game
complete the food. *Milking* and *Soured milk and cheese* raise the milk.

**Wagons.** The Ox wagon is a dropsite for every resource that follows the
gatherers: park it by the trees, the stone or the flint. *Painted mat tilts*
turns every Ox wagon into a Tilt wagon that houses 5; after *Wagon
households*, Tilt wagons train Herders.

**Spread.** The Wagon camp (Phase 2) is a secondary centre built inside your
own territory, at least 120 m from any centre; Cattle and Horses near it
fatten 50 % faster. Kurgans keep their territory when cut off, heal the units
inside, and are limited to 2, plus 1 per Valley camp and per Wagon camp.
Phase 3 needs a Wagon camp and two Kurgans.

**Defend.** No towers and no stone walls: the Ditch and bank with its Causeway
(after *Fortification ditches*), the arrows of the camps, Archers, and units
healing in the Kurgans.

**Win.** The Walled central place (Phase 3, one only) trains the champions
(Mace-bearer, Copper-axe warrior, Chief's bowman) and the four heroes. The
Great kurgan is the wonder. Axe-hammer warriors and Mace-bearers break
buildings; there are no siege engines.

The full list of buildings, units, technologies and bonuses, with the
archaeology behind them, is in [civs/yamnaya.md](civs/yamnaya.md).

## Common problems

- **Linear Pottery is missing from the game setup.** The mod is not enabled:
  start with `tools/play.sh`, or enable `neolithic` in Settings > Mod
  selection.
- **"Incompatible mod" in the mod selection.** The mod is for 0 A.D. 0.28.0
  exactly.
- **Red error text at the top left of the screen.** A file of the mod failed
  to load; please report it with the text shown.
