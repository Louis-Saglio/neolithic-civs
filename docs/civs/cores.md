# Common cores

What the cultures of one farming origin share, and the patterns that cross
origins. An item is in a core when every member's dossier attests it; an item
attested in all members but one is listed as *near-core*, and the member
without it does not get it (or gets it only as a marked hypothesis). The
designs keep their own names, numbers and looks for shared items: a core says
what exists, not how strong it is.

## Fertile Crescent → Europe

Members: [Çatal Höyük](catalhoyuk.md), [Linear Pottery](linear-pottery.md),
[Cardial](cardial.md), [Cucuteni–Trypillia](cucuteni-trypillia.md),
[Neolithic Orkney](orkney.md).

| Item | Notes |
|---|---|
| Barley field | the one cereal all five grew; Orkney grew barley only, the others wheats as well |
| Cattle | domestic at Çatal Höyük only from about 6500 BC, so it comes late there |
| Sheep | |
| Pottery | each culture its own style |
| Polished stone edge tool | an axe in four cultures, the shoe-last adze in Linear Pottery |
| Plant-fibre cloth | tree bast at Çatal Höyük, flax elsewhere; no spindle whorls or loom weights at Çatal Höyük or Orkney, so the shared technology does not name them |

Near-core:

| Item | Member without it |
|---|---|
| Bow | Çatal Höyük: arrow-shaped points but no bow (hypothesis there) |
| Saddle quern | Cardial: attested only at La Marmotta, an Italian Impressa site |
| Dog | Cucuteni–Trypillia and Orkney: not reported in the sources read |

Not shared: wheat (Orkney), goats (Orkney), pigs (Çatal Höyük), boats
(attested for Cardial and Orkney only), maces, obsidian, copper (Cucuteni–Trypillia
only, and native-copper ornaments at Çatal Höyük).

Shared absences: wheel, riding, sail, writing, sling (as attested equipment).

## China

Members: [Yangshao](yangshao.md), [Hemudu](hemudu.md).

| Item | Notes |
|---|---|
| Dog | Hemudu's only securely domestic animal |
| Deer hunting | the main game in both |
| Bone and antler arrowheads | the bow itself survives in neither |
| Hook and net fishing | |
| Nut gathering | hazelnut and chestnut; acorns and water chestnut |
| Storage pits | |
| Hand-built pottery | no fast wheel |
| Spindle whorls and plant-fibre cloth | |
| Polished stone axes and adzes | |

Not shared: pigs (only "possibly kept" at Hemudu, which gets few and late),
millet (Yangshao) and rice (Hemudu), pile dwellings (Hemudu), ditches and
pit-houses (Yangshao).

Shared absences: metal, wheel, draught animals, riding, sail, writing, sling.

## Americas

Members: [Mississippian](mississippian.md),
[Ancestral Puebloans](ancestral-puebloan.md).

| Item | Notes |
|---|---|
| Maize and squash fields | beans are not attested at Cahokia |
| Grinding maize on a stone slab with a hand stone | |
| Dog | the only domestic animal they share |
| Bow | the main weapon of both |
| Deer hunting | |
| Porters on foot | no pack animal, no wheel |
| Marine shell as a long-distance prestige good | |

Not shared: beans, turkeys, irrigation, roads (Puebloan); copper working,
canoes and fishing, earthen mounds, chunkey (Mississippian).

Shared absences: wheel, pack and draught animals, sling, smelted metal,
writing.

## Shared items

Items that several civilisations share are the same parent templates with the
same numbers (`template_core_*` at the root of `mod/simulation/templates/`), so
that every difference in play between two civilisations comes from a listed
specific. Each civilisation's template derives from the shared parent and
changes only names, looks and what its design lists.

| Item | Values | Used by |
|---|---|---|
| Bowman (`template_core_infantry_bowman`) | 50 food, 40 wood, 10 flint; health 50; arrows 10 pierce every 1.5 s, range 10 to 60 m; no melee attack; hunts (meat 0.9), no other work | Linear Pottery (Bowman: health and attack +10 %), Cucuteni–Trypillia (Bowman: 40 food, 32 wood, 8 flint, 8 s; meat 1.03), Yamnaya (Archer), Cardial (Yew bowman: range −10 %, walk speed +5 %) |
| Axe-man (`template_core_infantry_axe`) | 50 food, 30 wood, 25 stone; health 100; 7 hack every second at 2.5 m; fells trees (wood 0.63) and builds his civilisation's defences, no other work | Linear Pottery (Adze-man: health and attack +10 %, wood 0.72), Cucuteni–Trypillia (Axe-hammer Warrior: 40 food, 24 wood, 20 stone, 8 s), Yamnaya (Axe-hammer warrior), Cardial (Axe bearer) |
| Dart thrower (`template_core_infantry_dart`) | 50 food, 40 wood, 15 flint; health 45, walk speed +10 % over vanilla's javelineer; darts 14 pierce every 1.5 s, range 6 to 30 m; no melee attack; hunts (meat 0.9), no other work | Cucuteni–Trypillia (Dart Thrower: 40 food, 32 wood, 12 flint, 8 s; vision +20 %), Yamnaya, Cardial (Javelin thrower) |
| Healer | 100 food, 20 stone; heal rate −10 %; one rank | Linear Pottery (Elder, with an aura), Cucuteni–Trypillia, Yamnaya (Ritual elder), Cardial (Ritual healer) |
| Herd dog (`template_core_herd_dog`) | 40 food, 1 population, no limit; health 80, 1 resistance of each type, walk speed 10.8, vision 36; bite 4 hack that holds (below); goes for dogs first | Linear Pottery, Cucuteni–Trypillia (a hypothesis: the sources read do not report the dog), Yamnaya, Cardial (Herding dog) |
| Pack dog (`template_core_pack_dog`) | 50 food, 1 population, Phase 2, at most 12 at a time (category `PackDog`); health 40, no resistance, walk speed 13.5, vision 40; bite 1 hack that holds (below); goes for support units, archers and game first | Linear Pottery, Yamnaya, Cardial |
| Spearman (`template_core_infantry_spear`) | 50 food, 40 wood, 10 flint; health 110, walk speed 9; 7 pierce and 1 hack every second at 4.5 m; hunts (meat 0.9), no other work | Cucuteni–Trypillia (Spearman: 40 food, 32 wood, 8 flint, 8 s), Cardial (Spear bearer: walk speed +5 %) |
| Club soldier (`template_core_infantry_club`) | 35 food, 25 wood, 6 s; health 80; 5 crush every second at 2.5 m; every work at about 40 % of a worker (fruit and meat 0.4, wood 0.28, grain 0.15, stone and flint 0.14), builds everything at half a worker's rate | Linear Pottery (Clubman: health and attack +10 %), Yamnaya (Staff herder) |
| Champions (`template_core_champion_*`) | 3 resistance of each type, no work; axe-man 80 food, 60 wood, 40 stone, 40 flint, health 200, 16 hack a second; mace-bearer 80 food, 60 wood, 80 stone, health 200, 16 crush; spearman 80 food, 70 wood, 70 flint, health 220, 16 pierce and 2 hack at 4.5 m; dagger-man 80 food, 40 wood, 100 flint, health 160, 1 resistance, walk speed 12.5, 10 hack every 0.75 s; archer 80 food, 60 wood, 80 flint, health 110, arrows 20 pierce every 1.5 s at 10 to 60 m and a dagger (6 hack) | Linear Pottery and Cucuteni–Trypillia (health and attack −10 %), Yamnaya (health and attack +10 %), Cardial (no change of strength); each design lists its own costs and speeds |
| Flint miner (`template_core_support_flint_miner`) | 60 food, 20 wood, health 40; flint 0.85 a second (soldiers 0.5, women 0.35), stone 0.55, carries 15 of either; food 0.2 to 0.4, wood 0.35; no attack, no capture | Linear Pottery, Cucuteni–Trypillia |
| Draught trader | 100 food, 80 wood; walk speed −20 %, trade gain +25 %, health 150 | Cucuteni–Trypillia (Ox Sledge), Yamnaya (Trade wagon) |
| Kept animal (`template_core_cow`) | 150 food; born carrying 150 food, grows to 300 in 10 minutes, milk 2 food per 5 s (0.4 food/s: below a worker on a field, but without taking anyone's work); the carcass rots while nobody butchers it (after a minute, 5 food a second); herd limited by population (developer guide, "Livestock") | Linear Pottery (Cow), Cucuteni–Trypillia (Cattle: cost and food ×0.8), Yamnaya (Cattle with milk 2.5 food per 5 s, the better milkers of a people without fields; Horse, a second kept animal), Cardial (Goat at half size: 75 food, grows from 75 to 150, milk 1 food per 5 s, one head per 2.5 population; Cattle, a second kept animal, cost +10 %) |
| Slaughter animal (`template_core_pig`) | 60 food, 30 s, 150 meat at once | Linear Pottery, Cucuteni–Trypillia (Pig), Cardial (Sheep: 54 food) |
| First dairy technology | milk +0.5 (2 → 2.5 food per 5 s; Yamnaya 2.5 → 3), 200 food, 100 wood; the phase is the design's | Linear Pottery (*Dairying*, Phase 2), Cucuteni–Trypillia (*Milking*, Phase 2), Yamnaya (*Milking*, Phase 1; *Soured milk and cheese* adds 20 % in Phase 2), Cardial (*Goat milk*, Phase 2: +25 %, Goats 1 → 1.25) |
| Plain ditch | long piece 24 food, 6 wood, health 1050, not capturable, no garrison, no arrows; medium and short pieces in proportion; **Causeway** (its opening, which cannot be closed: no gate is known) 12 food, no garrison, no arrows; plain ends, no tower | Cucuteni–Trypillia (Enclosure Ditch), Yamnaya (Ditch and bank) |

The first dairy technology has one value so that milk per head differs
between civilisations only by what their designs list.

The ditch is earth ([Materials and fire](#materials-and-fire)); damage to it
is halved for attackers on the ditch side (the ditch lies before the bank:
`DitchFront`, developer guide); Linear Pottery's Ditch and palisade has the same rule.

### Soldiers

A soldier works only at the trade of his weapon; workers gather and build
everything. Axe- and adze-men fell trees and build the defences, and fight
less well than the spearmen; spearmen, bowmen and dart throwers hunt (meat:
spearmen for big game that fights back, archers and dogs for game that
flees); club soldiers do every work badly and are the unit to rebuild with
after a lost army; mining is for workers and the flint miners. A soldier's
rate is about 0.9 of a worker's at the same work (the time given to war).

No attack has a bonus against a class: the counters come from the numbers.
The spearman's reach and health beat the axe-men at an equal cost; archers
shoot hard but have no melee and keep their distance; the fast pack dogs
reach the archers and the workers, and lose to the line; herd dogs beat pack
dogs. Basic soldiers have 1 resistance of each type, champions 3, workers
and pack dogs none. Linear Pottery's soldiers are better (quality),
Cucuteni–Trypillia's cheaper and quicker to train (numbers); both have weaker
champions; the Yamnaya have the strongest champions.

A dog's bite holds: the bitten unit gets the status `Held` for 1.2 s (it
cannot move or shoot, and can still strike in melee); each bite fails to
hold 2 times in 5. One dog lets go in time; a pack holds for good, while the
spearmen with it do the killing. Game is held the same way. The pack dog and
the flint miner give two civilisations the same answer to the same role: a
raider that hunts, and a reason to hold an outpost by a distant flint
source.

The interface shows no Citizen: workers show Worker, soldiers, champions and
heroes Warrior (classes `Citizen`, `Soldier` and `Worker` stay for the
engine, the technologies and Petra).

### Rank technologies

Every civilisation of the mod has one chain of two technologies per
citizen-soldier type (not champions, heroes, support units or dogs): the
rank-2 technology (Phase 2) makes every building that trains the soldier
train it at the Advanced rank and lets each basic soldier of the type
already alive be promoted to Advanced for a price; the rank-3 one (Phase 3,
requires the rank-2 one and takes its place in the panel) does the same at
the Elite rank, for Advanced soldiers. Promotion is per soldier, so that a
player keeps the soldiers who work at the basic rank (ranks gather slower)
and promotes those who fight. Experience exists in every culture; a
technology that trains it in from the start stands for a community rich
enough to spare men for training and to give them better weapons. Each
design names its technologies from its own dossier; that the training was
organised is a *hypothesis* everywhere.

| | Rank 2 | Rank 3 |
|---|---|---|
| Phase | 2 | 3, after rank 2 |
| Cost | 600 food and 400 of the soldier's weapon material | 1000 food and 600 |
| Cost for the cheap soldiers (Clubman, Staff herder) | 400 food, 300 wood | 700 food, 400 wood |
| Research time | 60 s | 90 s |
| Promotion of one soldier alive | 40 food, 20 of the weapon material, 10 s | 60 food, 30, 15 s |

The food pays for the men fed while they train, the material for their
weapons: stone for adzes and axe-hammers, flint for bows, spears and darts,
wood for clubs and staffs. Rank 2 costs about what ten soldiers of the type
cost and what the Phase 2 technology costs; rank 3 about what the Phase 3
technology costs: a chain pays only for a type the army trains in numbers,
and one for every type costs a fortune.

The soldier keeps the price of the basic rank. The game's own rank rules
apply to it: Advanced units have +25 % health, +10 % melee attack, −20 %
spread, +20 % training time and −30 % gather rate; Elite units the same
again. The slower training and the lost work in the fields and woods are
the cost of men given to training.

Mechanism: the technology swaps the soldier's template for its promoted one
in the training lists (`Trainer/Entities/_string`, tokens `x_b>x_a`), so
that it reaches every trainer, including batches already queued; the
Linear Pottery Longhouses train house versions of the higher ranks, as slow
as their basic one. The promotion is 0 A.D.'s `Upgrade` on the basic
template (to the Advanced one, requiring the rank-2 technology) and on the
Advanced one (to the Elite one, requiring the rank-3 technology); house
versions inherit it. Promotion by experience is unchanged. Petra's own research choice ignores these technologies;
the mod's Petra researches them (developer guide, "The AI").

### Materials and fire

Every structure of the playable civilisations is built of one material,
which sets its resistances and shows in its tooltip (a layer of its
template, `mixins/material_<name>.xml`). 0 A.D. multiplies damage by 0.9 to
the power of the resistance: 3 lets 73 % through, 10 lets 35 %, 18 lets
15 %, 30 lets 4 %, 50 and more nearly nothing.

| Material | Hack | Pierce | Crush | Fire | What is built of it |
|---|---|---|---|---|---|
| Timber | 3 | 50 | 12 | 10 | palisades, posts and gates, yards, pens and folds, wells, landings, the Lookout post, the Cemetery's shelter |
| Thatch | 18 | 50 | 15 | 0 | wattle and daub under thatch or reed, and mats and hides: the Linear Pottery longhouses and centres, the Yamnaya Valley and Wagon camps, Mat tents, Feasting and Exchange grounds, the Cardial huts, Pioneer camps, Platform huts and reed-shaded workshops |
| Clay | 18 | 50 | 15 | 7 | thick daub over timber on clay floors (the Cucuteni–Trypillia Houses and Halls, whose houses did not burn by accident, research §9.1) and the Yamnaya Pit-house under sods |
| Earth | 30 | 100 | 25 | 100 | ditches and causeways, kurgans, the Burnt House Mound, the Ritual enclosure and the Gathering Ditches, storage pits, clay pits, the Potters' Kiln and the Smith's hearth |
| Stone | 40 | 100 | 30 | 100 | the Yamnaya Walled central place and stela, the Cardial Cave sanctuary and Rock shelter |

A blade cuts timber: an adze or an axe breaks a palisade three to four times
as fast as a club. Fields keep 0 A.D.'s resistances.

**Fire.** Every soldier (citizen soldiers, champions, heroes) carries a
torch: an attack *Torch* against structures other than fields, 6 fire
damage every 2.5 s within 4 m, which sets the status Burning on the
building (1 fire damage a second for 10 s, one at a time; earth and stone
do not take it). Ordered to attack a structure, a soldier uses whichever of
his attacks other than capture hurts it most, so that torches burn thatch
and clay while blades cut timber. He sets no fire in the 3 s after he was
hurt, and turns on whoever hurts him. A burning building shows flames.

**Fighting the fire.** Each person inside a timber, thatch or clay building
(workers and soldiers, not animals) adds 5 to its fire resistance: one
person inside lets 59 % of the fire through, three 21 %, five 7 %.

**Measured** (`tools/run.py --scenario fire --ai none --size 512`, median of
three games; Gaia buildings, so without the Linear Pottery *Timber builders*
−10 % health):

| Attackers | Building (health, material) | Seconds to destroy it |
|---|---|---|
| 5 Spearmen | Yamnaya Mat tent (400, thatch), empty | 32 (fire) |
| 5 Spearmen | Cardial Oval house (720, thatch), empty | 57 (fire) |
| 5 Spearmen, 5 Adze-men or 5 Clubmen | Linear Pottery Longhouse stage 1 (800, thatch), empty | 62 (each burns it) |
| 5 Spearmen ordered to capture | the same | 66 to capture it |
| 5 Spearmen | Longhouse stage 3 (1200, thatch), empty | 95 (fire) |
| 5 Spearmen | the same, 1 / 3 / 5 Women inside | 152 / 417 / not destroyed in 10 min (it lost 552) |
| 5 Spearmen | Cucuteni–Trypillia House (1000, clay), empty | 162 (fire) |
| 5 Spearmen | Yamnaya Pit-house (1320, clay), empty | 215 (fire) |
| 5 Spearmen, 5 Spearmen coming at them after 10 s | Longhouse stage 1 (800), empty | not destroyed: it lost 208, and the burners died fighting |
| 10 Adze-men / 10 Clubmen, bank side | Ditch and palisade long (4730, timber) | 86 / 306 (weapons) |
| 10 Adze-men / 10 Clubmen | Hurdle palisade long (1080, timber) | 21 / 71 (weapons) |
| 10 Adze-men / 10 Clubmen, bank side | Enclosure Ditch long (1050, earth) | 323 / 267 (weapons) |

Burning an empty thatched house takes about as long as capturing it;
capture stays as in 0 A.D. and is held off by soldiers inside, fire by
anyone inside.

## Single-member cores

[Yamnaya](yamnaya.md) (steppe), [Māori](maori.md) (Pacific) and the
[Saharan pastoralists](saharan-pastoralists.md) (Africa) are alone in their
origin. Their cores take shape when a second culture of the same origin joins;
the designs list candidates in their section 11 (for the Pacific: taro and
yam gardens, gourds, the dog alone, the stone adze, canoes, earth ovens; for
Africa: cattle with sheep and goats, dairying, managed wild grasses, a cattle
ritual monument).

## Patterns across origins

Some mechanics recur across origins without being a core:

- **Herds with dairying** (animals that give food without being
  slaughtered): Yamnaya, Linear Pottery, Orkney, Saharan pastoralists. The
  mod has one rule for them (developer guide, "Livestock"): a kept animal
  that grows while alive and gives milk wherever it stands, a herd limited to
  a share of the population, and a slaughter animal beside it; each
  civilisation changes only the values its design gives.
- **Houses that are also food dropsites** are reserved to the cultures where
  the house is the identity: Çatal Höyük (the house is the only institution),
  Cucuteni–Trypillia (the house as granary, later burnt) and Linear Pottery
  (the longhouse with its grain loft). The others have a granary or storage
  pits of their own. The Yamnaya ox wagon, a unit that houses people and takes
  food, is the mobile camp of a people without villages, not a house.
- **Building camps and dropsites in neutral territory** is reserved to the
  Saharan pastoralists (mobility), Cardial (seaborne pioneers) and Çatal Höyük
  (obsidian expeditions). The others build their camps inside their own
  territory, and some camps push the border outwards. Civic centres, docks and
  palisades keep vanilla 0 A.D.'s placement rules for everyone.
- **Civilisations without a barracks** (Linear Pottery, Orkney, Ancestral
  Puebloans) train their army in houses or centres.
- **Ditches and earthworks** take the place of towers and stone walls in most
  designs, each in its culture's form.

## Engine questions

Points the designs rely on that need new code or checking before building.
Gameplay code is JavaScript (see [../DESIGN.md](../DESIGN.md#code)); AI
problems are solved in the AI.

- **The AI's barracks check.** Petra launches early attacks only once it owns a
  building of class `Barracks` (`ai/petra/attackManager.js`). For the
  civilisations without a barracks, the mod's copy of Petra counts whatever
  trains their soldiers.
- **Entity limits** change only with the presence of entities
  (`LimitChangers` in `components/EntityLimits.js`), not with technologies:
  a limit that grows by phase needs a small component, or a phase building.
- **A cow that gives milk and meat**, rites that consume units (feasts,
  sacrifices), technologies that remove a unit from a training list, gardens
  that wear out: new JavaScript components.
- **Shore fishing**: vanilla fish are reached by boats; land gatherers need
  fish placed within reach of the shore, or a new resource.
- **Capturable livestock**: limited to the templates of the civilisations that
  use it.
- **Houses as dropsites, house upgrades, buildings outside territory**: data
  only; how the AI uses them is checked in self-play and fixed in the AI.
