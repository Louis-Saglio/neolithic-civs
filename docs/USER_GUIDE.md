# User guide

How to install the mod, start a game and play each civilisation. Back to the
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

### Sandbox maps

Each civilisation has a sandbox map to try it out: in the game setup, Map
type "Scenario", filter "Demo Maps", then "Sandbox - Linear Pottery",
"Sandbox - Cucuteni-Trypillia", "Sandbox - Yamnaya" or "Sandbox - Cardial".
The player has one of every building and one of every unit of the
civilisation (every soldier at each of its three ranks), 100,000 of each
resource and no opponent; the game has no victory condition. The buildings
stand in rows around the civic centre, the people in front of them, the
landings and boats on the lake to the north; a forest lies to the west,
stone and flint to the east. Phases, technologies and building limits apply
as in a match: the stores pay for the phases.

## Flint

Flint takes the place of metal: the fourth resource, shown with a flint
icon, gathered from the mines of every map. Bowmen, centres, phase 3 and
many technologies need it. The best supply is often far away: plant a
Daughter hamlet beside it.

## Fields and hunting

A field holds one worker (a Cucuteni–Trypillia Ploughed field two), on a
plot several times the ground a 0 A.D. farmer needs: grain is endless, but
a growing village farms ever farther from its centre. Build a Farmstead or
Storage pits among the outer fields, and guard them: they lie where raiders
come first.

Wild game breeds back up to what its land holds, once a minute, as long as
two animals of a herd are left together; deer, horses and gazelles move
across the map in herds every few minutes. Deer flee fast and far when hit:
a man hunting alone runs after every arrow, a dog catches them. Boars fight
back: send two spearmen, not a dog alone. Over a game, a field feeds a
worker better than the hunt.

## Trained soldiers

Soldiers are trained at the basic rank and rise by fighting. Each
civilisation can also have them trained at a higher rank, one soldier type
at a time: a Phase 2 technology trains that type at the Advanced rank
(two silver chevrons on its icon), a Phase 3 one at the Elite rank (three
gold chevrons). Each costs about as much as a phase, in food and the
material of the soldier's weapon, and the soldier keeps its price, but
trains longer and gathers less, as every promoted unit: pick the type your
army is made of. Linear Pottery
researches them in the Founders' longhouse and the Daughter hamlets (Adze-men,
Bowmen, Clubmen; the Longhouses then train the higher rank too), Cucuteni–Trypillia in the
Settlement Hall (Axe-hammer Warriors, Bowmen, Spearmen, Dart Throwers), the
Yamnaya in the Feasting ground (Archers, Axe-hammer warriors, Staff
herders, Dart throwers), the Cardial in the Bowyer's shelter (Yew bowmen,
Spear bearers, Javelin throwers, Axe bearers).

## Fire and buildings

Every soldier carries a torch. Ordered to attack a building, he uses what
hurts it most: he sets fire to thatch and clay, and cuts timber with an
adze or an axe; earthworks and stone do not burn and are slow to break.
The tooltip of a building names its material. Fire takes hold only while
nobody hurts the one setting it, so an empty house burns in about a
minute under five torches while a house whose defenders come running does
not; flames show on a burning building. People inside a building fight the
fire, workers as well as soldiers: send your workers into a house set
alight and it holds. Linear Pottery longhouses, Yamnaya tents and Cardial
huts burn fast; Trypillia clay houses and Yamnaya pit-houses much more
slowly. Capture works as in 0 A.D.

## Playing Linear Pottery

The longhouse farmers: a village of timber longhouses, cattle from the first
minute, the stone adze as tool and weapon, an army of Adze-men and Bowmen
with Clubmen and Pack dogs beside them, and in the last phase ditches and
palisades.

**Start.** A Founders' longhouse (civic centre), 4 Women, 2 Adze-men,
2 Bowmen, a Herd dog and, on random maps, 2 Cows instead of chickens.

**Longhouses grow.** Build a Longhouse (5 population), then upgrade it from
its selection panel:

| Stage | Adds | Population |
|---|---|---|
| 1, living section | housing | 5 |
| 2, byre section (Phase 2) | raises Cows | 8 |
| 3, grain loft (Phase 3) | food dropsite | 10 |

After *Extended households*, every Longhouse trains Women. Upgrading is
cheaper housing than a new Longhouse.

There is no Barracks: the Founders' longhouse and the Daughter hamlets train
soldiers, and every Longhouse trains them too, eight times slower: a village of
many houses is a barracks. Many small queues replace batches.

**Cattle.** Cows are raised at the Founders' longhouse from Phase 1, and in
the byres of the Longhouses from Phase 2. A
Cow gives milk (2 food every 5 seconds) while alive, wherever it stands, and
grows from 150 to 300 food in 10 minutes: keep it, slaughtering it early
wastes it. The herd is limited to one Cow per 5 population (the training
button shows the count and the limit). Workers who finish butchering a
carcass do not walk on to the live Cows. A carcass stays whole for a minute, then rots away while nobody butchers it.
**Pigs**, from the Stock pen, are for slaughter: cheap, fast to raise, 150
meat each.

**Two yards.** The Carpentry yard takes wood and holds the wood
technologies; the **Stone yard** takes stone and flint and holds the flint
and stone technologies. Build each by its resource.

**Spread.** Daughter hamlets (Phase 2) are cheap secondary centres with a
small territory. Workers near one gather flint and stone faster; the hamlet is
also their dropsite. **Flint miners** (60 food, 20 wood) mine flint much
faster than anyone else and stone a little faster, but are poor at the rest
and do not fight; they build only the Stone yard. A Stone yard by a flint
source in your territory is the cheap dropsite; a hamlet by a distant flint
source, full of miners, is worth defending and worth raiding.

**Army.** Adze-men hold the line and Bowmen shoot. **Clubmen** (35 food,
25 wood) are cheap fighters that lose to Adze-men. The Herd dog
scouts; from Phase 2 **Pack dogs** (50 food, at most 12) raid workers, herds
and lone archers, hunt game and kill enemy dogs; spearmen and staff herders
beat them.

**Defend.** No towers and no Phase 1 wall. Ditch and palisade walls
(Phase 2), with Screened gates that shoot one arrow and hold no garrison;
Bowmen (not Adze-men or Women) stand on the bank of the gates (6) and of the
long and medium pieces, in sight, and shoot from there. The Great longhouse
and the centres shoot as usual. *Bowmen at the door* (Phase 3) lets full
Longhouses take Bowmen in and shoot up to 3 arrows. Against torches,
*Wattle and daub* (Phase 1, at a Longhouse) thickens the daub of every
thatched building: an empty Longhouse then burns about twice as long.

**Win.** The Great longhouse (Phase 3) trains the champions (Veteran
adze-bearer, Disc-mace bearer, Raider bowman) and heroes; two of the heroes,
the Master carpenter and the Arm-ring bearer, also come from the Founders'
longhouse in Phase 2. The Ritual
enclosure is the wonder: in your territory, Elders heal faster and idle
soldiers regenerate health.

The full list of buildings, units, technologies and bonuses, with the
archaeology behind them, is in [civs/linear-pottery.md](civs/linear-pottery.md).

## Playing Cucuteni–Trypillia

The house-builders of the forest-steppe: a settlement of painted clay houses
that grows into rings around assembly halls, small cattle that manure the
fields, houses burnt on purpose into mounds, and a little copper.

**Start.** A Settlement Hall (civic centre and market), 4 Household Workers,
2 Axe-hammer Warriors, 2 Bowmen, a Dart Thrower and, on random maps, 2 Cattle
instead of chickens.

**Houses.** A House holds 8 people, takes long to build, and is a food
dropsite: there is no Farmstead. The farming technologies are researched in
any House. After *Upper Floors* (Phase 2) a House can be upgraded to a
Two-storey House: 12 population, and it shoots one arrow per Bowman or Dart
Thrower inside, up to 4.

**Burning the house.** From Phase 2 a House can be burnt (an upgrade, paid in
wood). It loses its people and becomes a Burnt House Mound: Houses within
40 m hold 1 more person, Houses, halls and pens nearby resist capture, and
Workers build faster near it. The wonder needs three mounds.

**Halls.** The Neighbourhood Hall is barracks and temple in one: it trains
the soldiers and Healers, and heals those inside. Phase 2 needs 6 Houses and
a Neighbourhood Hall, Phase 3 16 Houses and 3 Neighbourhood Halls. The Plaza
Hall (Phase 3) trains the Copper-axe Bearers, 6 per Plaza Hall, the
Stone-mace Bearers (paid in stone, not capped: the champion that breaks
buildings and captures) and the heroes.

**Army.** Axe-hammer Warriors and Bowmen make the army; Dart Throwers run.
**Spearmen** (Settlement and Neighbourhood Halls) are slow and sturdy and
deal triple damage to dogs and runners (dart throwers, dagger bearers,
mounted herders): keep a few by the fields and the herds. Axe-hammer
Warriors and Bowmen beat them.

**Flint.** **Flint Miners** (Settlement Hall, and Work Camps at the
outcrop) mine flint much faster than anyone else and stone a little faster,
but do not fight. After *Ox Traction*, **Work Sledges** (80 food, 60 wood)
are mobile dropsites for wood, stone and flint: park them by a far wood or
quarry.

**Cattle and trade.** Cattle cost 120 food and grow to 240 while alive,
giving milk; after *Manuring*, Workers near a Cow gather grain faster, so let
the herd graze by the fields. One head per 5 population. The Settlement Hall
barters from the start (at a poorer price until Phase 2), and Ox Sledges
trade between Settlement Halls far apart or with an ally's market. The Work
Camp takes wood, stone and flint and holds their technologies.

**Defend.** No towers and no stone walls: the Enclosure Ditch (food and wood)
with Causeways, *Palisaded Bank* to double its strength, Two-storey Houses
full of Bowmen, and houses and halls that are hard to capture.

The full design is in [civs/cucuteni-trypillia.md](civs/cucuteni-trypillia.md).

## Playing the Yamnaya

The steppe herders: no field, no tower, no woodcutter's camp. Food comes from
the herds, resources go into ox wagons, and burial mounds hold the land.

**Start.** A Valley camp (civic centre), 4 Herders (men and women), 2 Archers,
2 Axe-hammer warriors, an Ox wagon, a Herd dog and, on random maps, 3 Sheep
instead of chickens.

**Food.** Build Stock pens: they are the food dropsites and raise the animals.
**Sheep** (50 food) are for slaughter: 150 meat each, butchered at once.
**Cattle** (from Phase 1) and **Horses** (after *Horse keeping*, Phase 2) are
kept: a Cow grows from 150 to 300 food in 10 minutes and gives milk wherever
it stands; Horses walk twice as fast and give milk after *Mare's milk*. Cattle
are limited to one head per 2.5 population, Horses to 6 plus 6 per Wagon camp.
A Stock pen raises a Sheep every 20 s, enough for six Herders. Herders leave
live Cattle and Horses alone unless ordered to slaughter one. Berries and game
complete the food. *Milking* and *Soured milk and cheese* raise the milk.

**Wagons.** The Ox wagon is a dropsite for every resource that follows the
gatherers: park it by the trees, the stone or the flint. The **Shelter
wagon** (Phase 2, 100 food, 100 wood) is no dropsite: it takes 5 infantry
in and shoots one arrow per Archer inside, a moving tower for the herds and
the camps; axes and maces break it. *Painted mat tilts*
turns every Ox wagon into a Tilt wagon that houses 5; after *Wagon
households*, Tilt wagons train Herders.

**Spread.** The Wagon camp (Phase 2) is a secondary centre built inside your
own territory, at least 120 m from any centre; Cattle and Horses near it
fatten 50 % faster. Kurgans keep their territory when cut off, heal the units
inside, and are limited to 2, plus 1 per Valley camp and per Wagon camp.
Phase 3 needs a Wagon camp and two Kurgans.

**Defend.** No towers and no stone walls: the Ditch and bank with its Causeway
(after *Fortification ditches*), the arrows of the camps and of Shelter
wagons, Archers, and units healing in the Kurgans. **Staff herders** (40
food, 30 wood) are cheap, quick guards with triple damage against dogs and
runners: they keep raiders off the herds. From Phase 2 the Stock pen trains
**Pack dogs** (at most 8) that raid and hunt, and in Phase 3, after *Horse
keeping*, up to 3 **Mounted herders**: unarmed riders that scout and make
the animals near them walk faster.

**Win.** The Walled central place (Phase 3, one only) trains the champions
(Mace-bearer, Copper-axe warrior, and the Dagger bearer: fast, lightly
protected, double damage against archers) and the four heroes. The
Great kurgan is the wonder. Axe-hammer warriors and Mace-bearers break
buildings; there are no siege engines.

The full list of buildings, units, technologies and bonuses, with the
archaeology behind them, is in [civs/yamnaya.md](civs/yamnaya.md).

## Playing the Cardial

Farmers who travel by sea: cheap, scattered hamlets that spread fast along
the coast and inland, a light army of bowmen, few strong buildings.

**Start.** A Hamlet (civic centre), 4 Household women, 2 Yew bowmen, 2 Spear
bearers, a Herding dog, on random maps 4 Goats instead of chickens, and,
when the Hamlet stands near the sea or a lake, a Fishing canoe afloat and up
to four Cockle beds in the shallows.

**Spread.** The **Pioneer camp** (150 wood, 100 food) is a small secondary
centre from Phase 1, in own or neutral territory, 80 m from other centres:
one may stand in Phase 1, two in Phase 2, three in Phase 3. It trains
Household women and Yew bowmen, takes every resource and counts toward Phase
2's five Village structures; from Phase 2 it upgrades into a Hamlet (150
stone, 100 flint). Hamlets and camps build 20 % faster, but they are weaker
than other civilisations' centres and the camps shoot no arrows: every new
site is a target. The **Rock shelter** (100 wood, 50 stone) is a herding
base that may stand in neutral land, where it decays unless a unit is
inside (until *Transhumant herding*); it takes food, houses 3 and raises
Sheep and Goats.

**Food.** Hoed plots (the smallest fields), Storage pits that cost only 50
wood, fish from the Canoe landing (from Phase 1), Cockle beds that only Household
women gather (they grow back as berry bushes do), and the flocks of the Hurdle
fold: **Goats** (75 food) are kept for milk and grow from 75 to 150 food,
one head per 2.5 population; **Sheep** (54 food) are slaughtered for 150
meat; **Cattle** (Phase 2, 165 food) are kept as the other civilisations'
Cows, two head plus two per Hurdle fold.

**Boats.** The Canoe landing trains the Fishing canoe, the **Long dugout**
(carries 8 people or domestic animals, shoots with the bows of those on
board) and, from Phase 2, the Trade canoe. Basket carriers trade on land at a
loss until *Languedoc–Valencia networks*.

**Fight.** Yew bowmen are cheap and quick but shoot shorter than other
bowmen; Spear bearers (no shield) are the guards, with triple damage against
dogs and runners; Javelin throwers are the fast raiders; Axe bearers (Phase
2) cut palisades. No towers (the Lookout post only watches), no fortress,
and in Phase 3 only a Hurdle palisade. *Bows of standing* (Phase 3) opens
the two champions, the Elder bowman and the Aurochs hunter; the Hamlet trains
the three heroes. The Gathering Ditches are the wonder.

Most Cardial buildings still show the models of other civilisations, as
stand-ins until their own are made (listed in the design).

The full list of buildings, units, technologies and bonuses, with the
archaeology behind them, is in [civs/cardial.md](civs/cardial.md).

## Common problems

- **A civilisation of the mod is missing from the game setup.** The mod is not enabled:
  start with `tools/play.sh`, or enable `neolithic` in Settings > Mod
  selection.
- **"Incompatible mod" in the mod selection.** The mod is for 0 A.D. 0.28.0
  exactly.
- **Red error text at the top left of the screen.** A file of the mod failed
  to load; please report it with the text shown.
