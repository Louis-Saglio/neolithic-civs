# Ancestral Puebloans (Chaco Canyon), AD 850–1150

Design of the civilisation built from the research dossier
[../research/ancestral-puebloan.md](../research/ancestral-puebloan.md). Section
references such as §3.4 point to that dossier. Parent templates are those of
0 A.D. 0.28 (`simulation/templates/`); numbers are relative to the parent unless
a cost is given outright. Engine resource `metal` is shown as Flint.

## 1. Identity

A desert builder civilisation that plays in stone. The settlement grows around
one great house, a planned masonry block of rooms that visibly gains storeys and
wings with each phase, and spreads across the map through smaller outlier great
houses and straight roads. Its economy is maize, beans and squash on scarce
water, turkeys in pens, deer from the hunt, and timber that must be fetched from
far away and hauled home in big loads: wood is the bottleneck, stone is
plentiful. Its army is light: bowmen
with long fir bows, club warriors with grooved cobble heads, and rock throwers
on the roofs; there is no spear, no barracks and no tower. At its height it
runs on long-distance prestige goods (turquoise, Pacific shell, macaws, cacao,
copper bells) carried by porters on foot.

- **Strengths**: the toughest buildings of any civilisation (core-and-veneer
  masonry), defence from garrisoned roofs, strong bow line, a late trade economy,
  flexible expansion through outliers, ten-person houses.
- **Weaknesses**: wood-starved (few axes, local woodland gone), slow to build
  early (stone houses), no dedicated military building so production
  concentrates on great houses, weak melee line (no spear, little armour), no
  boats and no fishing, champions few and expensive.

## 2. Phases

The three phases follow the building history of Pueblo Bonito and the canyon
(§3.1, §3.3): a crescent house among small houses, then the walled great house
with great kivas and canals, then the D-shaped great house with wings, roads and
imported prestige goods. Requirements follow the vanilla pattern (five Village
structures for phase 2, Town structures for phase 3).

| Phase | Name | Window | Content | Cost (vs vanilla) | Basis |
|---|---|---|---|---|---|
| 1 | **Small houses** | Early Bonito, 850–1040 | Great house in crescent form (about a hundred rooms, a few kivas in front); unit pueblos; maize fields; turkey pens; bowmen, club warriors, rock throwers; signal stations | — | §3.1, §3.3, §5 |
| 2 | **Great houses** | Classic Bonito, 1040–1075 | Great house gains its back wall of rooms; great kivas; canals and headgates; knapping and lapidary workshops; outlier great houses; mountain timber camps; masons; plaza room rows | food 500, wood 200, stone 300 (wood −300, stone +300) | §3.3, §3.5, §3.6, §5.3 |
| 3 | **The canyon at its height** | 1075–1115 | Great house becomes D-shaped with east and west wings and 4–5 storeys; platform mounds; champions; heroes; roads to the outliers; macaws, cacao, copper bells; Pueblo Bonito as wonder | wood 200, stone 1000, flint 400 (stone +250, flint −350, wood +200) | §3.3, §3.4, §5.4, §8 |

Phase 3 is the peak of great-house building (1040s–1115, §3.1). The late
abandonment (after 1130, §12) is outside play.

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Great house (crescent form) | 1 | civic centre |
| Farmer | 4 | support |
| Bowman | 2 | ranged citizen-soldier |
| Cobble-club warrior | 1 | melee citizen-soldier |
| Hunting dog | 1 | scout, in place of the vanilla starting cavalryman |
| Turkey | 4 | in place of the map's starting chickens, when the map spawns them per player |

Starting resources stay at the vanilla values; the civilisation's wood shortage
comes from its costs and gather rates, not from a smaller stockpile.

## 4. Buildings

Costs replace the parent's; "HP" is health. Every masonry building also
receives the civilisation bonus *Core-and-veneer masonry* (§7).

| Building | Role (vanilla parent) | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Great house** | Centre (`template_structure_civic_civil_centre`) | start | Farmer, Bowman, Cobble-club warrior, Rock thrower; heroes (P3); phase and settlement techs | Cost wood 200, stone 450, flint 100 (wood −100, stone +150, flint −150). Model grows by phase: crescent, walled block, D-shape with wings. Trains all citizen-soldiers (there is no barracks). Garrisoned soldiers shoot from the roof as in vanilla. | §3.2, §3.3, §3.4 |
| **Outlier great house** | Secondary centre (`template_structure_civic_civil_centre_military_colony`) | 2 | Farmer, Bowman, Cobble-club warrior | Cost wood 150, stone 250, flint 50 (wood −50, stone +50, flint −100). Territory radius −20 %. Placement as the parent, a centre like any vanilla civic centre, 120 m from other centres. The way to bring distant woodland inside the border. A small block of rooms with its own great kiva site. | §3.1 ("about two hundred smaller great houses, one-twentieth the size") |
| **Unit pueblo** | House (`template_structure_civic_house_big`) | 1 | Farmer (after *Household rooms*) | Population 10. Cost wood 50, stone 100 (wood −100, stone +100); build time +20 %; HP +25 %. Garrison 6 as parent. Carries a `BuildingAI` with no default arrows, enabled by *Roof ladders*. Not a dropsite: food goes to Storage rooms. | §3.1 (Prudden unit: kiva, room block, midden), §3.4, §5.2 |
| **Storage rooms** | Food dropsite (`template_structure_economic_farmstead`) | 1 | farming, gathering and hunting techs | Cost wood 50, stone 60 (wood −50, stone +60). The civilisation's only food dropsite besides the centres; −30 % cost and build time with *Mealing rooms*. A low block of windowless rooms with sealed doorways. | §3.4 ("large inner rooms … probably storage"), §5.2 |
| **Masons' yard** | Wood, stone, flint dropsite (`template_structure_economic_storehouse`) | 1 | Mason (P2); stone, flint, wood and masonry techs | Cost wood 60, stone 40. Open yard with hammerstones, abraders and stacked beams. | §6.1, §3.4 |
| **Mountain timber camp** | Wood dropsite (`template_structure_economic_storehouse`) | 2 | timber techs | Cost wood 50, stone 25. Wood only. Own territory only, as the parent; 60 m from other timber camps. Garrison 5. HP −50 %. No territory. Stands at the forest edge inside the border; long hauls are paid back by large loads (*Peeled and dried beams*) and faster carriers (*Chuska Mountain logging*). | §5.3, §13.2 (timbers from mountains 75–100 km away, peeled and dried to cut weight, carried by hand) |
| **Maize field** | Crops (`template_structure_resource_field`) | 1 | — | Maize, beans and squash in one field. Base grain rate −10 % (arid, alkaline soil). Cost wood 100 as parent, −30 % with *Floodwater fields*. | §5.1 |
| **Canal headgate** | Unique: irrigation (`template_structure_economic`) | 2 | — | Cost stone 120, wood 20. Aura *Diversion canal*: workers within 40 m +15 % grain gather rate (non-stacking, as all vanilla auras). 60 m from other headgates. A masonry gate with a short canal and check dams. | §3.6, §5.1 [21] |
| **Turkey pen** | Livestock (`template_structure_resource_corral`) | 1 | Turkey, Hunting dog; turkey techs | Cost wood 40, stone 40. Trains turkeys only. Garrisoned turkeys give the vanilla corral food trickle. Each pen raises the hunting-dog limit by 3. | §5.2 [13] |
| **Knapping workshop** | Craft (`template_structure_military_forge`) | 2 | weapon and armour techs | Cost wood 80, stone 120 (wood −120, stone +120). Chert from the Chuska area, a little obsidian. | §5.3, §6.1, §7 |
| **Lapidary workshop** | Exchange (`template_structure_economic_market`) | 2 | Porter; trade and prestige techs | Cost wood 100, stone 200 (wood −200, stone +200). Barter and trade as vanilla. Beads drilled and ground on abraders; shell and turquoise. | §4.2, §5.4, §6.4 |
| **Great kiva** | Worship (`template_structure_civic_temple`) | 2 | Kiva elder; rite techs | Cost stone 250, wood 100 (stone −50, wood +100: the roof beams). +10 population (gathering place for visiting households). Limit: one per great house or outlier (`EntityLimits` with a `LimitChangers` entry on the `CivCentre` class). Half-sunk round building, low silhouette, HP −15 %. | §3.5 ("found in nearly every Chacoan community"), §12 (seasonal use) |
| **Signal station** | Outpost (`template_structure_defensive_outpost`) | 1 | — | Cost stone 40, wood 20. Vision +10 %. A masonry firebox on a high point. | §3.6 [14] |
| **Plaza room row** | Wall (`template_structure_defensive_wall_long`, `_medium`, `_short`, `_tower`) | 2 | — | A single-storey row of rooms that encloses a plaza. HP −30 % compared with a vanilla stone wall; cost stone only. The wall tower piece is a two-storey corner room with no arrows. Own territory only. | §3.2 (rear arc stepping down to a single-storey row enclosing the plaza), §3.7 |
| **Plaza entrance** | Gate (`template_structure_defensive_wall_gate`) | 2 | — | A narrow passage through the room row. | §3.3 (single original entrance, narrowed then blocked) |
| **Platform mound** | Elite (`template_structure_military_fortress`) | 3 | Long-bow archer, Antler-club warrior; elite techs | Cost stone 450, wood 100 (stone −150, wood −200). No default arrows (not a fort); HP −30 %; garrison 10. A rectangular earthen mound about 3 m high, walled in masonry, with a plastered top and stairs. | §3.4 (earthen mounds south of the great houses); elite use *hypothesis* |
| **Pueblo Bonito** | Wonder (`template_structure_wonder`) | 3 | *Rooms for the gatherings* | See §9. | §3.2–§3.4, §9 |

**16 buildable structures** (counting the wall pieces as one and the gate
separately).

## 5. Units

| Unit | Role (vanilla parent) | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Farmer** | Support worker (`template_unit_support_civilian`, both sexes) | digging stick (dagger attack as parent) | 1 | Great house, outlier, unit pueblo | As parent. No fishing. | §5.1, §6.1 |
| **Mason** | Specialist worker (`template_unit_support_civilian`) | none (dagger attack −50 %) | 2 | Masons' yard | Cost food 50, stone 25. Build rate +50 %, repair rate +50 %, stone gather +30 %; cannot gather food; wood gather −50 %. HP +20 %. | §3.4, §6.4; specialist status *hypothesis* |
| **Bowman** | Ranged citizen-soldier (`template_unit_infantry_ranged_archer`) | Douglas-fir self bow, reed arrows with hardwood foreshafts | 1 | Great house, outlier | Cost food 50, wood 35, flint 10 (wood −15, flint +10). Meat gather rate +25 % (deer hunters). | §7, §5.2 |
| **Cobble-club warrior** | Melee citizen-soldier (`template_unit_infantry_melee_maceman`) | grooved cobble hafted with doubled willow | 1 | Great house, outlier | Cost food 50, wood 20, stone 25 (wood −30, stone +25). HP −10 %; crush +15 %. Stone gather +15 % (hammerstone users). | §7 (club heads 8–16 oz), §6.1 |
| **Rock thrower** | Light ranged citizen-soldier (`template_unit_infantry_ranged_slinger`) | hand-thrown stones | 1 | Great house | Degraded slinger: range −40 %, pierce −30 %, crush +50 %. Cost food 40, stone 20 (wood −20, stone −10, food −10). Training time −25 %. The cheap early defender, best from roofs. | §7 ("thrown stones were the standard defence" in later accounts, analogy); §11 (sling not in sources, so no sling) |
| **Long-bow archer** | Champion (`template_unit_champion_infantry_archer`) | long Douglas-fir bow, quiver of sorted points | 3 | Platform mound | Range +10 %, HP −10 %. Cost food 80, wood 70, flint 60 (wood +10, flint −20). | §7 (bow of 160 cm or more, "very unusual" in Pueblo country; burial quiver of 16 points); champion status *hypothesis* |
| **Antler-club warrior** | Champion (`template_unit_champion_infantry_maceman`) | elk-antler club, basketry shield disk | 3 | Platform mound | Pierce armour +2 (shield), hack −10 %. Cost food 80, wood 50, flint 60, stone 20. | §7 (antler club 19 in with thong hole), §6.3 (shield disks, analogy); champion status *hypothesis* |
| **Kiva elder** | Healer (`template_unit_support_healer`) | none | 2 | Great kiva | Cost food 100, flint 25 (flint −5). Carries a carved staff. | §9 (staffs, flutes); healing role *hypothesis* |
| **Porter** | Trader (`template_unit_support_trader`) | none | 2 | Lapidary workshop | Cost food 100, wood 20, flint 40 (flint −40). Trade gain multiplier 0.6 instead of 0.75 (loads on the back, no pack animal); raised by roads and prestige-goods techs. | §5.4, §8 |
| **Hunting dog** | Scout (`template_unit_dog`) | bite | 1 | Turkey pen | Cost food 60 (−40). HP −35 %, attack −40 %; vision +33 %. Limit 3 per turkey pen (`WarDog` category). Cannot attack structures, as parent. | §5.2 (medium dog, slender muzzle); hunting and scouting use *hypothesis* |
| **Turkey** | Domestic animal (`gaia/fauna_chicken`, a `template_unit_fauna_herd_domestic`) | — | 1 | Turkey pen | Food 40 per bird; cost food 30; breed time short. Maize-fed. | §5.2 [13] |
| **Man of the turquoise crypt** | Hero (`template_unit_hero_infantry_maceman`) | cobble club | 3 | Great house | See §8. | §9 (Burial 14) |
| **Matriline elder** | Hero (`template_unit_hero_healer`) | none (heals) | 3 | Great house | See §8. | §2, §9 (Room 33 matriline) |
| **Bowman of Room 330** | Hero (`template_unit_hero_infantry_archer`) | bow and quiver | 3 | Great house | See §8. | §7 (Judd's man with a quiver) |

**14 trainable entities**: 11 units and animals (Farmer, Mason, Bowman,
Cobble-club warrior, Rock thrower, Long-bow archer, Antler-club warrior, Kiva
elder, Porter, Hunting dog, Turkey) and 3 heroes.

Unique to this civilisation: Mason, Cobble-club warrior, Rock thrower,
Long-bow archer, Antler-club warrior, Turkey, all three heroes. Shared roles
with culture-specific differences: Farmer, Bowman, Kiva elder, Porter, Hunting
dog.

## 6. Technologies

51 technologies. "P" is the phase in which a technology becomes available. Cost
patterns follow the vanilla technology named in brackets where one exists.

### Great house (9)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 1 | **Great houses** (phase 2) | 1 | Phase 2. Great house model gains its back wall. Vanilla phase-town effects. | §3.3 |
| 2 | **The canyon at its height** (phase 3) | 2 | Phase 3. Great house model becomes D-shaped. Vanilla phase-city effects. | §3.3 |
| 3 | **Household rooms** | 1 | Farmers can be trained at unit pueblos (pattern `unlock_civilians_house_generic`). | §3.1 |
| 4 | **Roof ladders** | 1 | Unit pueblos: each garrisoned Bowman or Rock thrower adds one projectile (house `GarrisonArrowMultiplier` 0 → 1). | §3.4 (ladders to the roofs, no ground-floor doors), §7; defensive use *hypothesis* |
| 5 | **Signal fireboxes** | 2 | Signal stations +33 % vision; shared vision with allies (patterns `outpost_vision`, `unlock_shared_los`). | §3.6 [14] |
| 6 | **Doorless outer walls** | 2 | Great houses and outliers +25 % capture points; +1 capture regeneration per garrisoned unit. | §3.3, §3.4, §3.7 |
| 7 | **Formal roads** | 2 | Porters and Farmers +10 % walk speed; soldiers +5 % (pattern `roman_roads`). | §8 (roads 4.6 m wide, rock-cut stairs) |
| 8 | **Great North Road** | 3 | Porters +15 % trade gain; outlier great houses +15 % territory radius. | §8 [7][19] |
| 9 | **East and west wings** | 3 | Great house −15 % batch training time; +10 population. | §3.3 (wings of 1075–1115) |

### Storage rooms (7)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 10 | **Oak planting sticks** | 1 | Grain gather +15 % (pattern `gather_farming_plows`, smaller). | §6.1 (oak dibble with chisel blade) |
| 11 | **Floodwater fields** | 1 | Maize fields −30 % wood cost, −20 % build time. | §5.1 (floodwater farming, check dams) |
| 12 | **Gathering baskets** | 1 | Fruit gather +50 % (pinyon nuts, walnuts, prickly pear, grape) (pattern `gather_wicker_baskets`). | §5.1, §6.3 |
| 13 | **Mule-deer hunting** | 1 | Soldiers +25 % meat gather rate. | §5.2 (mule deer dominate the bone) |
| 14 | **Beans and squash** | 2 | Grain gather +15 %. | §5.1 (beans, *C. pepo*, *C. moschata*); intercropping *hypothesis* |
| 15 | **Mealing rooms** | 2 | Storage rooms −30 % cost and build time, so one can stand by every group of fields; grain gather +5 %. | §3.4 (mealing bins; inner rooms used for storage), §5.2 (pits and bins in dwelling rooms), §6.1 (metate and mano) |
| 16 | **Maize from the outliers** | 3 | Each outlier great house +0.4 food per second trickle. | §5.1 [9] (strontium shows some maize came from 80 km away; disputed) |

### Masons' yard (11)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 17 | **Hammerstones** | 1 | Stone gather +25 %. | §6.1 (hammerstones the commonest artefact) |
| 18 | **Bone chipping tools** | 1 | Flint gather +25 % (pattern `gather_mining_wedgemallet`). | §6.1 |
| 19 | **Grooved stone axes** | 1 | Wood gather +15 % (vanilla axe techs give +25 %). | §6.1 (few, rude axes from igneous cobbles) |
| 20 | **Carrying baskets** | 1 | Workers +5 capacity for every resource (pattern `gather_capacity_basket`). | §6.3, §8 (loads carried on foot) |
| 21 | **Peeled and dried beams** | 2 | Workers +10 wood capacity. | §5.3 (logs peeled and dried to cut weight) |
| 22 | **Rubble-filled foundation trenches** | 2 | Structures +10 % HP. | §3.4 |
| 23 | **Walls tapering by storey** | 2 | Great house, outlier and wonder −15 % build time. | §3.4 (upper storeys planned before the first was built) |
| 24 | **Dense upper-cliff sandstone** | 3 | Structures +15 % HP. Exclusive with 25. | §3.4 (dark-brown sandstone breaking at right angles) |
| 25 | **Blocky lower-cliff masonry** | 3 | Structures −20 % build time, −10 % stone cost. Exclusive with 24. | §3.4 (McElmo style, Kin Kletso) |
| 26 | **Zuni Mountain logging** | 2 | Mountain timber camps −25 % cost, +25 % vision. | §5.3 [22] (Zuni Mountains main source before 1020) |
| 27 | **Chuska Mountain logging** | 3 | Workers carrying wood +20 % walk speed; mountain timber camps +50 % HP. The speed applies only while a load of wood is carried: a JavaScript component. | §5.3 [22] (Chuska by 1060, the largest procurement), §8 (roads read by some as built for hauling timber [7]); faster hauling *hypothesis* |

### Knapping workshop (9)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 28 | **Chuska chert points** | 2 | Ranged soldiers +15 % pierce. | §5.3, §7 |
| 29 | **Sinew-bound fletching** | 2 | Archers −20 % spread (pattern `archer_attack_spread`). | §7 (three quills bound with sinew) |
| 30 | **Long Douglas-fir bows** | 2 | Archers +6 range. | §7 |
| 31 | **Grooved cobble club heads** | 2 | Melee soldiers +20 % crush. | §7 |
| 32 | **Buckskin** | 2 | Soldiers +1 hack armour. | §4.1 (buckskin in Judd's reconstruction, analogy) |
| 33 | **Obsidian from Mount Taylor and the Jemez** | 3 | Ranged soldiers +15 % pierce; costly in flint. | §5.3 (obsidian under 10 % of chipped stone), §6.1 |
| 34 | **Elk-antler clubs** | 3 | Melee soldiers +15 % hack. | §7 |
| 35 | **Sandstone club heads** | 3 | Melee soldiers +25 % damage against structures. | §7 (large sandstone club heads) |
| 36 | **Basketry shield disks** | 3 | Melee soldiers +2 pierce armour. | §6.3, §7 (analogy from Aztec Ruin and cliff dwellings) |

### Lapidary workshop (6)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 37 | **Turquoise beads** | 2 | Porters +15 % trade gain (pattern `trade_gain_01`). | §4.2, §6.4 |
| 38 | **Gulf and Pacific shell** | 3 | Porters +15 % trade gain. | §4.2, §5.3 |
| 39 | **Copper bells from the south** | 3 | Porters +10 % trade gain. Imported ornaments only: no copper unit, tool or working. | §2, §5.3 [11][17] |
| 40 | **Turquoise mosaic** | 3 | Hero aura range +20 %. | §4.2 (tesserae on shell backing) |
| 41 | **Scarlet macaws** | 3 | Great kivas +5 population; Kiva elders +10 % heal rate. | §5.2 [12] |
| 42 | **Cacao in cylinder jars** | 3 | Platform mound −20 % champion training time. | §5.4, §6.2, §9 [6][40] |

### Great kiva (5)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 43 | **Painted flutes** | 2 | Kiva elders +25 % heal rate (pattern `heal_rate`). | §6.1, §9 (flutes in Room 33; turkey-bone flutes) |
| 44 | **Carved staffs** | 2 | Kiva elders +4 heal range (pattern `heal_range`). | §6.4, §9 (hundreds of staffs) |
| 45 | **Offerings in the pilasters** | 2 | Great kivas +2 garrison heal (pattern `garrison_heal`). | §9 (bead deposits in pilasters and kiva roofs) |
| 46 | **Solstice doorway** | 2 | Grain gather +10 %. | §3.6, §9 (corner doorway marking winter-solstice sunrise); link to farming *hypothesis*, after [21] |
| 47 | **Casa Rinconada** | 3 | +1 great kiva allowed beyond the per-centre limit (a limit raised by a technology: a JavaScript component); great kivas +15 % HP. | §3.5 [8] (isolated great kiva "central to communities") |

### Turkey pen (2)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 48 | **Maize-fed turkeys** | 1 | Turkeys −25 % breed time (pattern `gather_animals_stockbreeding`). | §5.2 [13] (isotopes show maize feeding) |
| 49 | **Feather-cord blankets** | 2 | Support units +15 % HP; unit pueblos +1 garrison heal. | §4.1 (turkey-feather robes on yucca cord) |

### Platform mound (2)

| # | Name | P | Effect | Basis |
|---|---|---|---|---|
| 50 | **Black-on-white for the elite** | 3 | Champions −10 % cost. | §6.2 [23] (Chaco Black-on-white possibly made by specialists for the elite) |
| 51 | **Conch-shell trumpets** | 3 | Champions +10 % walk speed. | §9 (conch trumpets at Pueblo Bonito); signal use *hypothesis* |

The wonder also researches *Rooms for the gatherings* (§9), the vanilla
`wonder_population_cap` under another name; it is not counted above.

## 7. Civilisation bonuses

1. **Core-and-veneer masonry.** Structures +15 % HP and +10 % capture points.
   Most structures cost stone where vanilla asks for wood (see §4). Basis: §3.4,
   §13.1. Balance: the shift to stone slows the first minutes, when stone
   gathering is slow.
2. **Timber from the mountains.** Workers +5 wood capacity, −10 % wood gather
   rate; mountain timber camps (phase 2) are cheap wood-only dropsites at the
   forest edge inside own territory. Basis: §5.3 (local woodland gone by about
   1000; beams peeled, dried and carried 75–100 km by hand), §6.1 (few axes).
   Balance: a malus while trees are close, a smaller one when they are far,
   since large loads (*Peeled and dried beams*) and faster carriers (*Chuska
   Mountain logging*) count most on long hauls. Woodland beyond the border is
   reached by founding an outlier great house near it.
3. **Turkeys, not herds.** The turkey pen trains turkeys only: cheap, fast to
   breed, little food each; garrisoned turkeys trickle food as vanilla corral
   animals do. No sheep, goats, cattle or pigs. Basis: §5.2, §11.
4. **Rooftop defence.** Rock throwers and Bowmen garrisoned in a great house,
   outlier or (after *Roof ladders*) unit pueblo add projectiles. Basis: §3.4
   (ladders, no ground-floor doors), §7 (thrown stones). Compensates for the
   absence of towers and palisades.

**Damping of the economic bonuses.** Auras do not stack in 0 A.D., so several
canal headgates over one field add nothing. The outlier food trickle (tech 16)
is paid for by outliers that cost 450 resources each and decay if their
territory is cut. Great kiva population is capped by the per-centre limit.
Trade techs stack to about the vanilla total, starting from a lower porter
gain (0.6 instead of 0.75).

## 8. Heroes

Archetypes drawn from burials at Pueblo Bonito; no personal names are known and
none are given. One hero at a time, as vanilla.

| Hero | Who | Parent | Effect | Basis |
|---|---|---|---|---|
| **Man of the turquoise crypt** | The man of Burial 14 in Room 33: in his forties, buried on sand and wood ash with over 11,000 turquoise and 3,300 shell beads, abalone shells and a conch-shell trumpet; killed by a blow to the head. The richest burial known in the North American Southwest. | `template_unit_hero_infantry_maceman`; HP −10 % | Aura *Conch-shell trumpet* (40 m): soldiers +10 % attack and +10 % walk speed. Global aura *Turquoise and shell*: Porters +20 % trade gain; lapidary techs −20 % cost. | §4.2, §9, §10 [5]; weapon *hypothesis* (none was buried with him) |
| **Matriline elder** | The lineage of Room 33: nine people sharing one mitochondrial genome, with mother–daughter and grandmother–grandson links, whose crypt was used from the 800s to about 1130. | `template_unit_hero_healer` | Heals as parent. Global aura *Mother to daughter*: Great houses and outliers −15 % training time and +2 capture regeneration. | §2, §9 [5]; that the line's head was a woman is *hypothesis* (the line is traced through women, its leaders are not known) |
| **Bowman of Room 330** | The middle-aged man buried with his quiver in Room 330, read by Judd as killed "somewhere about the village". | `template_unit_hero_infantry_archer` | Aura *Quiver of sixteen points* (40 m): archers +15 % attack rate and +1 pierce armour. | §7, §14 (pl. 98) [11]; Judd's reading of his death is his own |

## 9. Wonder

**Pueblo Bonito**: the D-shaped great house at its height, four to five storeys
at the back stepping down to a single-storey row around a plaza divided by a
north–south wall, with great kivas sunk in the plaza, the walled earthen mounds
to the south and the masonry terrace bracing Threatening Rock behind (§3.2–§3.4,
§9).

- Parent `template_structure_wonder`. Cost wood 1500, stone 2000, flint 300
  (wood +500, stone +500, flint −700): about 200,000 beams and the masonry of
  600–800 rooms (§3.2, §5.3).
- Researches *Rooms for the gatherings*: +20 % maximum population (vanilla
  `wonder_population_cap`). Basis: §3.4 (platforms possibly for visitors),
  §12 (seasonal use).
- Aura (80 m): great kivas and the great house +25 % HP (a game effect with
  no specific basis).

The civic centre is also a great house: the wonder is its fullest form, built
as a separate monument, so the player sees the ordinary great house and the
exceptional one side by side.

## 10. Missing roles

| Missing | Why | Compensation |
|---|---|---|
| Cavalry | No riding or pack animal (§8, §11) | Hunting dog scouts; signal stations and *Signal fireboxes* give vision; *Formal roads* speed foot units. |
| Barracks and archery range | No specialised army (§2, §7) | Great houses and outliers train every citizen-soldier; *East and west wings* and the *Matriline elder* shorten training; outliers multiply training points. |
| Defence tower, palisade | None described at the great houses (§3.7); towers and palisades are Pueblo III and regional (§3.1, §3.7) | Rooftop defence (bonus 4, *Roof ladders*), plaza room rows as a weaker wall, *Doorless outer walls*. |
| Dock, boats, fishing | No boats in the sources, ephemeral streams (§8); no fish bones (§5.2) | Turkeys, hunting bonuses, irrigated fields. |
| Siege engines | None in the Neolithic | Cobble-club warriors and *Sandstone club heads*; capture by infantry. |
| Herds of large animals | Turkey and dog only (§5.2) | Turkeys breed fast; fields and canals carry the food economy. |
| Spearmen (anti-melee line) | No thrusting spear found (§7) | Clubs with crush, basketry shields, the bow line, strong buildings to fall back on. |
| Kennel | — | Hunting dog trained at the turkey pen. |

## 11. Common core

Core: **Americas**, with the Mississippian civilisation
([../research/mississippian.md](../research/mississippian.md)). The content of
the core is set in [cores.md](cores.md); the items below are proposed for it,
each present in both dossiers.

| Proposed core item | Evidence (this dossier) | Evidence (Mississippian dossier) |
|---|---|---|
| Maize field (with squash) | §5.1 | §5 (maize, eastern and cushaw squash) |
| Metate-and-mano grinding (mealing tech family) | §6.1 | §5 (maize ground on metates and manos) |
| Bow and arrow as the principal weapon; Bowman as the basic ranged soldier | §7 | §7 (bow the principal weapon) |
| No sling | §11 | §11 |
| Dog as the only shared domestic animal; hunting dog | §5.2 | §5 (dogs at Cahokia) |
| Deer as the main hunted meat; hunting tech | §5.2 | §5 (deer rose to dominate) |
| Porter: trade on foot, no pack animal, no wheel | §8, §11 | §8, §11 |
| Marine shell as long-distance prestige good (shell exchange tech) | §4.2, §5.3 | §5 (Gulf of Mexico and Atlantic shell) |
| Household pottery | §6.2 | §6 |
| Solar alignment rite (solstice tech family) | §3.6, §9 | §9 (woodhenges, solstice alignments) |
| Elite-burial hero archetype on a bed of beads | §9 (Room 33) | §9 (beaded burial, Mound 72) |
| Earthen platform mound as a building role, with culture-specific forms | §3.4 (low walled mounds) | §3, §13 (Monks Mound) |

**Not in the core** (one member lacks it): beans (absent from the Mound 51
assemblage, Mississippian §11); turkeys (kept at Chaco, unknown at Cahokia,
Mississippian §12); copper working (Cahokia cold-worked copper; Chaco only
imported bells); fishing and canoes (Cahokia only); irrigation (Chaco only);
clubs (attested at Chaco, a hypothesis for Cahokia, Mississippian §12).

**Unique to the Ancestral Puebloans**: masonry great house that grows by
phase, outlier great houses, unit pueblo, mountain timber camp, canal headgate,
turkey pen and turkey, great kiva with its per-centre limit, plaza room row,
lapidary workshop, Mason, Cobble-club warrior, Rock thrower, both champions,
all heroes, Pueblo Bonito, and the techs on turquoise, macaws, cacao, roads and
Chuska and Zuni timber.

## 12. Anachronism check

Each line of the dossier's table of absent technologies (§11), checked against
this design.

| Technology (§11) | Status in the dossier | In the design |
|---|---|---|
| Wheel | absent | None: no cart, wagon or wheel; Porters walk. |
| Copper working | absent locally; imported bells present | No copper resource, unit, tool or weapon. Only *Copper bells from the south*, a trade tech for imported ornaments. |
| Iron, bronze, other metal | absent | None. Flint (`metal`) stands for chert and obsidian. |
| Bow and arrow | present | Bowman, Long-bow archer, Bowman of Room 330. |
| Atlatl and dart | not in sources | None. |
| Thrusting spear | not found | No spearman or pikeman. |
| Sling | not in sources | No sling. The Rock thrower throws by hand (degraded slinger, marked as analogy). |
| Pottery | present | Cylinder jars, black-on-white (techs 42, 50). |
| Weaving, textile fibre | present | Buckskin, feather-cord blankets; cotton dress in art notes as analogy. |
| Domestic horse, riding | absent | No cavalry. |
| Draught or pack animals | absent | None; Porters carry. |
| Cattle, sheep, goats, pigs | absent | Turkey pen trains turkeys only. |
| Domestic animals present: dog, turkey | present | Hunting dog, Turkey. |
| Boats, sail | not in sources | No dock, no boat. |
| Writing | absent | None. |
| Fired brick, lime mortar | not in sources | Masonry in mud mortar, plastered; no brick or lime. |
| Wheat | absent | Fields grow maize, beans, squash. |
| Fish | no remains | No fishing. |

Other checks: no element from Mesa Verde cliff dwellings or Pueblo III towers
(§3.1, §3.7); the Pueblo III twill sandal with toe notch is kept out of unit
looks (§4.1); the regional cannibalism and massacre evidence (§7) is not used.

## 13. Hypotheses

| Element | Reasoning |
|---|---|
| Phases mapped to Pueblo Bonito's building phases | The dossier gives the canyon's phases and Pueblo Bonito's construction stages (§3.1, §3.3); using them as phase boundaries is a design choice. |
| Champions (Long-bow archer, Antler-club warrior) and the Platform mound as their building | No specialised army is attested (§2). The weapons are attested (§7); an elite of better-equipped warriors is assumed from the ranked society and the elite crypt (§2, §9). The mounds' function is unknown (§3.4). |
| Rock thrower | Thrown stones are "the standard defence" only in historic Pueblo accounts (§7); a degraded ranged unit fits a society without a sling. |
| Basketry shield disks, buckskin, cotton dress | Analogies from Aztec Ruin, cliff dwellings and Spanish accounts (§4.1, §6.3); the techniques and fibres are attested in the window. |
| Mason as a specialist | Planned multi-storey building (§3.4) suggests organised builders; no source names specialists. |
| Kiva elder as healer | Ritual objects (staffs, flutes) are attested (§9); healing and the role's name are not. |
| Hunting dog | Dogs are attested (§5.2); hunting and scouting use is not. |
| Great kiva adds population | Reflects the reading of great houses and kivas as places of seasonal gathering (§12, NPS); disputed. |
| *Solstice doorway* raises grain yield | The solar marker is attested (§9); the link to the farming calendar is an assumption after [21]'s title on ritual predictability and water. |
| *Chuska Mountain logging* speeds wood carriers | Hand-carried timber is attested (§5.3); organised, faster hauling is inferred from the scale of the Chuska procurement and the practical reading of the roads, which is disputed (§8). |
| *Maize from the outliers* | Strontium on seven cobs only (§5.1 [9]); import as the rule is unproven. |
| Outlier great houses as secondary centres | Outliers are attested (§3.1); their political tie to the canyon is debated (§12). |
| *Roof ladders* and rooftop defence | Ladders and doorless ground floors are attested (§3.4); Judd's defensive reading is contested by the NPS (§3.7). |
| Plaza room row as a wall | The enclosing row of rooms is attested (§3.2); its defensive function is not (§3.7). |
| Heroes' effects | The individuals are attested (§9); their roles in life (war leader, lineage head, bowman) are inferred from grave goods and context. |
| Unit pueblo population 10 | Household size is not given in the dossier; chosen to compensate the higher stone cost. |
| Turkey food yield | Turkeys were kept mainly for feathers, eggs and bone (§5.2); counting them as a food animal follows the vanilla corral mechanic. |

## 14. Art notes

**Overall.** Light plastered walls in local clay colours (a hypothesis: the
original exterior "looked very different from what we see today", §3.4, §12);
masonry veneer shows where plaster has fallen (damaged and ruined states).
Flat roofs of vigas, latillas, juniper shakes and earth; protruding beam ends;
roof hatches with ladders; small high-sill doors, T-shaped doors near plazas,
corner doorways (§3.4). Sandstone in two tones: dark brown (early) and light tan
(late, McElmo) (§3.4).

| Entity | Look | Reuse |
|---|---|---|
| Great house | P1: a crescent of rooms up to three storeys with kivas in front. P2: a back wall of rooms with no inner doors. P3: D-shape, four or five storeys at the back, wings, plaza split by a north–south wall, great kivas in the plaza (§3.3). | New. |
| Outlier great house | A compact one- or two-storey room block with a housed kiva (§3.1). | Pieces of the great house. |
| Unit pueblo | Small surface room block, a round kiva or pithouse in front, a midden heap (§3.1). | New. |
| Storage rooms | Windowless rooms, sealed doorways, pots and baskets at the door (§3.4). | Pieces of the unit pueblo. |
| Masons' yard | Stacks of shaped sandstone, hammerstones, abraders, peeled beams drying on racks (§3.4, §6.1). | New. |
| Mountain timber camp | Felled conifers, peeled logs, a brush shelter (§5.3). | Woikos work camp, retextured, LBK features removed. |
| Maize field | Maize with beans and squash, check dams and small ditches; gridded garden plots (§3.6, §5.1). | Vanilla field with new crop props. |
| Canal headgate | Masonry diversion gate, earthen canal (§3.6). | New. |
| Turkey pen | Pen of upright poles; no form is described in the dossier (hypothesis). | Woikos pen. |
| Knapping workshop | Roofed work area, chert cores and flakes, bone tools (§6.1). | New. |
| Lapidary workshop | Room with sandstone abraders, bead strings, shell and turquoise (§4.2). | New. |
| Great kiva | Round, sunk, low masonry wall above ground; four roof posts or pillars, bench, niches, antechamber at plaza level (§3.5). | New. |
| Signal station | Small masonry firebox on a high point (§3.6). | New. |
| Plaza room row and entrance | Single-storey room row, two-storey corner rooms, narrow passage (§3.2, §3.3). | New. |
| Platform mound | Rectangular earthen mound about 3 m high, masonry retaining walls, plastered top, stairs (§3.4). | New. |
| Pueblo Bonito | As §9; with the terrace and the overhanging slab of Threatening Rock where the map allows. | New. |
| Farmer | Men: cotton breechcloth, poncho-like shirt belted with a sash; women: cotton skirt or blanket tied over one shoulder; buckskin in cold maps (analogy, §4.1). Yucca or dogbane sandals (twined, not toe-notched). Hair twisted at the sides for women; men's hair to the shoulders (analogy, §4.1). Turquoise ear pendants on some. | LBK unit meshes and rigs from Woikos with new clothing and textures. |
| Mason | As Farmer, carrying a hammerstone and a sandstone block. | Same. |
| Bowman | Breechcloth, bow of fir, reed arrows in a quiver with green or red shafts (§7). | Same. |
| Cobble-club warrior | Grooved cobble club with a willow haft (§7, §14 pl. 24). | Same. |
| Rock thrower | Bare-chested, stones in a fold of cloth. | Same. |
| Long-bow archer | Taller bow (about 1.6 m), turquoise ornaments, feather-cord robe on the shoulders. | Same. |
| Antler-club warrior | Elk-antler club with a thong, basketry shield disk about 75 cm. | Same. |
| Kiva elder | Feather-cord robe, carved staff. | Same. |
| Porter | Burden basket on the back (the carrying method is not described in the dossier), bead strings and shell. | Same. |
| Heroes | Man of the turquoise crypt: necklaces, anklets and bracelets of turquoise and shell beads, conch trumpet (§4.2, §9). Matriline elder: turquoise pendant at the throat, blanket dress. Bowman of Room 330: quiver of points. | Same. |
| Turkey | Wild-type turkey. | No vanilla model: chicken actor as placeholder, a new turkey mesh needed. |
| Hunting dog | Medium dog, slender muzzle, high forehead (§5.2). | Vanilla dog, retextured. |
| Hunted fauna | Mule deer, pronghorn, elk, jackrabbit, mountain sheep (§5.2). | Vanilla deer, rabbit, sheep; no pronghorn or elk model. |
| Macaws, eagles | Props in cages near the great house (P3) (§5.2). | New props. |

The Woikos Linear Pottery longhouse, granary and palisade are timber and thatch
buildings of another culture and are not used.

## 15. Open questions

- **Chaco and the state.** The dossier admits Chaco as a ranked society short
  of a state (§2), with Lekson's "palaces without the state" as the strongest
  reading. Whether this fits the selection rule on debated early states.
- **Champions without an army.** Whether a civilisation with no attested
  military specialists should have champions at all, or replace them by
  better-equipped citizen-soldiers through technology.
- **Rock thrower.** Its basis is historic Pueblo accounts, centuries later
  (§7). An alternative is to give hand-thrown stones to Farmers on roofs only.
- **Wood scarcity.** Local woodland disappears by about 1000 (§5.3). A stronger
  version would lower the tree gather rate near great houses and outliers from
  phase 2 (a JavaScript component); whether the timber camp and the hauling
  techs alone carry the theme.
- **Great kiva population.** Seasonal gatherings are one reading of Chaco
  among several (§12); the population bonus may give it too much weight.
- **Roads as structures.** Roads exist only as technologies here; 0 A.D. has no
  road entity. A placeable road segment with a speed aura is possible but
  untested.
- **Wonder and centre.** Pueblo Bonito is both the model for the great house
  and the wonder; an alternative wonder is Casa Rinconada or the Chetro Ketl
  great kivas.
- **Turkey model and pronghorn, elk models** are needed for the look.
- **Cotton dress.** Whether cotton was local or imported is unresolved (§4.1);
  it changes only the looks.
- **Fish.** No fish bones and an ethnographic taboo (§5.2); the design has no
  fishing at all, which matters only on water maps.

### AI adaptations

Changes needed in the mod's copy of Petra; the game is not shaped to suit it.

- **No barracks.** Petra launches early attacks only once it owns a `Barracks`;
  it must count great houses and outliers, which train every citizen-soldier.
- **Timber camps.** Petra must place mountain timber camps at forests inside
  its territory, found outliers toward woodland once nearby trees run out, and
  research *Peeled and dried beams* and *Chuska Mountain logging* early given
  the wood shortage.
- **Food storage.** Unit pueblos are not dropsites; Petra must keep Storage
  rooms near each group of maize fields.
- **Rooftop defence.** Petra must garrison Bowmen and Rock throwers in great
  houses and (after *Roof ladders*) unit pueblos under attack, since the
  civilisation has no towers.
- **Masons.** Petra must use Masons for stone and construction and never
  assign them to food, which they cannot gather.
- **Great kiva limit.** Petra must respect the one-per-centre limit when
  planning temples.
