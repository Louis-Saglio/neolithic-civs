# Çatal Höyük

Design of the Çatal Höyük civilisation, from the research dossier
[../research/catalhoyuk.md](../research/catalhoyuk.md). Section references
(§3, §9...) point to that dossier. Window: the East Mound, about
7100–5950 BC (§1). Vanilla parents are templates of 0 A.D. 0.28
(`simulation/templates/`). Numbers are relative to the parent unless a cost is
given; all of them are starting points for playtesting.

## 1. Identity

**The roof town.** Çatal Höyük plays as a dense block of houses with no
streets, no walls and no public buildings: every building that trains,
researches or worships is a house, and the houses themselves are the
fortification. The player grows the town house against house; it is entered
from the roofs, where defenders stand, and grain and obsidian are stored in
the houses. Its economy runs on fields of wheat and barley and on flocks of
sheep and goats, but its pride and its elite are drawn from hunting wild
bulls, boar and deer, and its weapons are of obsidian brought from far away.

- **Strengths.** Very hard to break into once built up (sturdy houses with
  soldiers on the roofs, high capture resistance); a strong, flexible early
  food economy (houses as granaries, sheep and goats from the start, a bonus
  to hunting large game); good flint (obsidian) supply through expedition
  camps in neutral territory; a cheap and numerous population.
- **Weaknesses.** No walls, palisades or towers; small territory, so slow to
  expand and to claim distant resources; no market (no barter, no trade
  income), no boats, no fishing; short-ranged soldiers (darts first, the
  bow and the sling only later and as hypotheses); domestic cattle only in
  phase 3; few units that damage buildings well (macemen only); heroes are
  archetypes with support auras rather than strong fighters, as befits an
  egalitarian society (§2, §9).

## 2. Phases

The three game phases compress the excavators' four periods (§1) into the
growth of one settlement. Phase 3 is the town at its height, the Middle period
and the transition to the Late period (Levels VII–VI, about 6700–6400 BC),
when burials, installations and reliefs are densest (§9, §10). A few
attested Late and Final features (domestic cattle, cooking pots in numbers,
older flocks) are phase 3 technologies: they lie inside the window, and phase
3 is the last stage of the civilisation.

| Phase | Name | Period evoked | Content | Requirement |
|---|---|---|---|---|
| 1 | **First Houses** | Early, c. 7100–6900 BC: a few houses on the wetland edge of the Konya plain (§1, §3.1) | House cluster, House, Midden yard, Field, Pen, Hunters' house, Knapping house; household women, spearmen, dart throwers, hunting dogs; sheep and goats | — |
| 2 | **The Growing Mound** | Early to Middle, c. 6900–6700 BC: the town climbs its own middens, houses are rebuilt on old walls, the first pots appear (§3.1, §3.2, §6) | History house (house upgrade), Edge house, Expedition camp; macemen, archers, slingers (by choice), ritualists, obsidian porters | 5 Village structures (as `phase_town_generic`); cost 500 food, 400 wood, 100 stone |
| 3 | **The Town at its Height** | Middle and transition, c. 6700–6400 BC (§1, §9, §10) | House of the Bull Horns, the Mound (wonder); champions, heroes; domestic cattle | 3 Town structures, of which at least 1 History house; cost 750 stone, 500 flint, 250 food |

Phase 3 costs less flint than vanilla (750) because the civilisation spends
flint on soldiers throughout, and more stone because stone stands for lime
plaster here (see Resources below).

**Resources for this civilisation.** Wood is oak and juniper beams and fuel
(§3.2, §5). Stone stands for lime plaster and ground stone (andesite and
basalt querns and maceheads from Karadağ, about 40 km away) (§3.3, §5): there
is no stone masonry (§11), so stone is the plaster and quern resource, and
mud brick itself is free (clay is local, §5). Flint is obsidian (`metal`; an
`obsidian` supply subtype to add with this civilisation), more than 90 % of the flaked stone (§5).

## 3. Start

| Entity | Count | Note |
|---|---|---|
| House cluster (civic centre) | 1 | |
| Household woman | 4 | |
| Obsidian spearman | 2 | |
| Dart thrower | 2 | |
| Hunting dog | 1 | Takes the place of the starting cavalry scout (§5 dogs domestic from the earliest levels; scouting role *hypothesis*) |
| Sheep | 2 | Next to the House cluster (§5: domestic from the earliest levels) |

## 4. Buildings

All buildings except the Field, the Pen, the Midden yard and the Expedition
camp are houses in their looks and are built of mud brick: the house is the
only building type of the site (§3.2, §11, §13.2). The specialised houses are
houses with a particular furnishing (installations, caches, burials), not
public buildings. Costs are absolute; other values are relative to the parent.

| Building | Role / vanilla parent | Phase | Cost | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **House cluster** | Centre / `template_structure_civic_civil_centre` | 1 | 300 wood, 200 stone | Household woman, Obsidian spearman, Dart thrower, Hunting dog; phase technologies, roof and wall technologies | A cluster of 3–6 touching houses around one larger house. Territory radius −15 % (dense town), health +10 %, default arrows 3 instead of 6 (it is a group of houses, not a fort); garrisoned soldiers add arrows as in vanilla. Four roof turret points (`TurretHolder`) for infantry. Dropsite for all resources. | §3.1 (clusters of 3–6 houses), §3.2 |
| **House** | Housing, food dropsite / `template_structure_civic_house` | 1 | 60 wood, 15 stone | Household woman (batch time ×1.25 compared with the House cluster); farming technologies | Population +5 as parent. Health +50 % (doubled walls, houses packed together). Obstruction equal to the footprint, so houses can be built wall against wall into a continuous block. Food dropsite (storage bins in the side rooms). Two roof turret points for infantry; no ground door in its looks. Garrison 3 support units as parent. | §3.1, §3.2, §13.1 |
| **History house** | Worship and healing / upgrade of a House (`Upgrade` component), `template_structure_civic_temple` as parent of the target | 2 | Upgrade: 100 wood, 150 stone, 60 s | Ritualist; burial and rite technologies | Keeps the House's population +5 and dropsite. Health ×1.5 of a House; garrison 10; heals garrisoned units (as temple). Visible class `Town`. Build limit none, but each costs a House. | §3.1 (shared "history house" for burial), §9, §10 (Building 1) |
| **Edge house** | Defence / `template_structure_civic_house_big` | 2 | 150 wood, 50 stone | — | An outer house with blank walls, terraced down the slope. Population +5 (not +10). Health +50 % over parent; adds the `BuildingAI` and ranged attack of `template_structure_defensive_tower_sentry` (1 default arrow, +1 per garrisoned soldier); four roof turret points; garrison 6 infantry. Must be within 20 m of a House or House cluster (`BuildRestrictions/Distance/MaxDistance`), so it stays part of the block. | §3.1 (edge buildings terraced down the slope), §3.4 (*hypothesis*: outer faces as de facto barrier) |
| **Midden yard** | Wood, stone and flint dropsite / `template_structure_economic_storehouse` | 1 | 60 wood | Gathering technologies | An open working area between house clusters: middens, fires, knapping. Health −40 %, cost −40 % (open ground with a few screens). | §3.1, §3.3 |
| **Field** | Crops / `template_structure_resource_field` | 1 | as parent | — | Emmer, einkorn and bread wheat, naked barley, lentil, pea. No farmstead: the House is the food dropsite. | §5 |
| **Pen** | Livestock / `template_structure_resource_corral` | 1 | 80 wood | Sheep, goat; domestic cattle after *Domestic cattle* (phase 3); herding technologies | Small, close to the houses; cost −20 %. Garrisoned animals give a food trickle (vanilla corral mechanic) only after the phase 3 technologies. | §3.1 (pens near houses), §5 |
| **Hunters' house** | Military training / `template_structure_military_barracks` | 1 | 150 wood, 50 stone | Obsidian spearman, Dart thrower, Maceman (2), Hunter-archer (2), Clay-ball slinger (2, by choice); military technologies, the sodality choice | A house whose walls carry hunted-animal installations (boar jaws, bear claws, horns). Cost −25 % wood, −50 % stone (it is a house); health −25 %; also a House (population +5). | §9 (installations); its use as a training place: *hypothesis* |
| **Knapping house** | Craft / `template_structure_military_forge` | 1 | 150 wood | Weapon and clothing technologies | A house with obsidian caches by the hearth and a knapping place under the roof hole. Flint dropsite. Also a House (population +5). | §5, §6 (knapping by the roof entry, caches, bead workshop of Building 75) |
| **Expedition camp** | Remote flint dropsite / `template_structure_economic_storehouse` | 2 | 80 wood | Obsidian porter; *Quarry workshops* | Dropsite for flint and stone only. Can be built in own **or neutral** territory (`BuildRestrictions/Territory` own neutral). No territory influence; health −50 %; slowly loses health outside own territory (a JavaScript component: vanilla `TerritoryDecay` would hand the camp to Gaia instead). | §5 (expeditions of 10–13 days to the Cappadocian sources), §8; the camp itself is a *hypothesis* |
| **House of the Bull Horns** | Elite / `template_structure_military_fortress` | 3 | 300 wood, 400 stone, 100 flint | Bull baiter, Leopard-skin hunter, the three heroes; champion technologies | An elaborate house with wild-bull horns on pedestals and benches, bucrania in niches, leopard reliefs. Health −25 %, cost −30 % stone (mud brick, not stone); default arrows 2. Build limit 1. Also a House (population +5). | §9, §10 (Buildings 52 and 77), §13.3 |
| **The Mound** | Monument / `template_structure_wonder` | 3 | 1000 food, 1000 wood, 1000 stone, 300 flint | *The Tell Rises* | See section 9. | §1, §11 ("the monument is the mound itself") |

Twelve buildings, fewer than vanilla's 22: the site has one building type
(§3.2, §11), and the design splits the house into roles rather than inventing
public buildings.

## 5. Units

Infantry citizen-soldiers gather and fight as in vanilla. Promotion ranks
(basic, advanced, elite) as in vanilla. Costs are given as changes to the
parent's cost.

| Unit | Role / vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Household woman** | Support worker / `template_unit_support_female_citizen` | none | 1 | House cluster, House | As parent; +10 % grain gather rate (grain is processed daily at home). Wears beads; pigment pouches as a look. | §4, §5, §9 (female-centred kinship signals) |
| **Obsidian porter** | Support worker / `template_unit_support_civilian` | none | 2 | Expedition camp | Gathers flint and stone only (others ×0); capacity ×2; walk speed −10 %; cannot build except Expedition camps. Cost 50 food, 10 wood. | §5 (own expeditions, obsidian carried 190 km), §8 (goods carried in mats and baskets); the unit role is a *hypothesis* |
| **Ritualist** | Healer / `template_unit_support_healer` | none | 2 | History house | As parent; cost 100 food, 30 stone (instead of 30 flint). Heals only; looks of a house elder with a bone spatula and pigment. | §9 (rites in the houses); healing role and figure: *hypothesis* |
| **Hunting dog** | Scout and raider / `template_unit_dog` | bite | 1 | House cluster | Cost 60 food (−40 %); health −20 %; walk speed +10 %; vision +20 %; attack ×2 against animals (`Fauna`). Takes the cavalry roles of scouting, chasing and finishing game. | §5 (dogs domestic from the start); hunting use: *hypothesis* |
| **Obsidian spearman** | Melee citizen-soldier / `template_unit_infantry_melee_spearman` | thrusting spear with a large obsidian blade | 1 | House cluster, Hunters' house | Cost 50 food, 40 wood, 10 flint; hack +10 %; hunt rate +20 %; no shield in its looks, so pierce resistance −1 level. | §6 (14 cm blades as spearhead blanks), §7 ("spearheads") |
| **Dart thrower** | Ranged citizen-soldier / `template_unit_infantry_ranged_javelineer` | hand-thrown darts and light lances with tanged obsidian points | 1 | House cluster, Hunters' house | Cost 50 food, 40 wood, 10 flint; pierce −10 %; hunt rate +25 %. The civilisation's main ranged unit. | §6 (six point forms), §7, §11 (points called "arrow- and lanceheads"; spear and dart use "cannot be excluded"); throwing by hand: *hypothesis* |
| **Maceman** | Melee citizen-soldier, anti-building / `template_unit_infantry_melee_maceman` | andesite or basalt macehead on a haft | 2 | Hunters' house | Cost 50 food, 40 wood, 10 stone; crush +10 %; walk speed −5 %. The civilisation's only unit good against buildings before champions. | §6 (maceheads among ground stone), §7 (healed blows from "hard, round objects") |
| **Hunter-archer** | Ranged citizen-soldier / `template_unit_infantry_ranged_archer` | self bow, obsidian-tipped arrows | 2 | Hunters' house | Range −15 %; cost 50 food, 40 wood, 15 flint; hunt rate +20 %. | §11 (bow "probable", not attested): *hypothesis* |
| **Clay-ball slinger** | Ranged citizen-soldier / `template_unit_infantry_ranged_slinger` | sling with fired clay balls | 2, only after *Clay balls as sling shot* | Hunters' house | Cost 50 food, 30 wood (the parent's stone is replaced by wood: clay is free, firing needs fuel); range −10 %; crush +10 %. | §6 (clay balls), §7 (Mellaart, Larsen et al. comparison); sling not attested: *hypothesis* |
| **Bull baiter** | Melee champion / `template_unit_champion_infantry_spearman` | heavy obsidian-bladed lance | 3 | House of the Bull Horns | Cost flint replaces metal (same amount); attack ×1.5 against animals; health +5 %; dressed in a leopard skin. | §4 (leopard skins worn in paintings), §9 (men "teasing, baiting and dominating" wild bulls) |
| **Leopard-skin hunter** | Ranged champion / `template_unit_champion_infantry_javelineer` | darts and lances with incised obsidian points | 3 | House of the Bull Horns | Cost flint replaces metal; walk speed +5 %; range +10 % over parent; attack ×1.5 against animals. | §4, §6 (incised points), §9 (hunting paintings) |
| **Master of the Obsidian Fan** | Hero / `template_unit_hero_infantry_javelineer` | darts; a 14 cm obsidian blade | 3 | House of the Bull Horns | See section 8. | §7, §10 (Building 42, burial F.1515) |
| **Keeper of the Plastered Skull** | Hero / `template_unit_hero_healer` | none | 3 | House of the Bull Horns | See section 8. | §9 (plastered male skull in the arms of an adult female) |
| **Aurochs Hunter** | Hero / `template_unit_hero_infantry_spearman` | heavy spear | 3 | House of the Bull Horns | See section 8. | §5 (aurochs scapula with an embedded, healed obsidian point), §9 |
| **Sheep** | Livestock / `gaia/fauna_sheep_trainable` | — | 1 | Pen | As vanilla. Sheep are the main meat (§5). | §5 |
| **Goat** | Livestock / `gaia/fauna_goat_trainable` | — | 1 | Pen | As vanilla. | §5 |
| **Domestic cow** | Livestock / `gaia/fauna_cattle_cow_trainable` | — | 3, after *Domestic cattle* | Pen | Cost +25 % (late, rare, prized). No draught use. | §5, §6 (domestic cattle from c. 6500 BC, for feasts and milk), §11 |

Seventeen trainable entities (fourteen people and dogs, three animal kinds).
There is no cavalry, no siege engine, no ship, no trader and no war elephant.

**Wild game on maps where this civilisation starts** (map-side, not
trainable): aurochs, wild asses, red deer, boar, bears, wolves, foxes and
waterfowl were hunted (§5).

## 6. Technologies

Fifty-eight technologies, plus the two phases. Effects are proposals relative
to vanilla equivalents where one exists (named in brackets). "Pair" means a
0 A.D. paired choice (`pair_*.json`, top or bottom): researching one removes
the other.

### House cluster

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| The Growing Mound | 1→2 | Phase 2 (as `phase_town_generic`, but House cluster territory +15 % only, not +25 %) | §1, §3.1 |
| The Town at its Height | 2→3 | Phase 3 (as `phase_city_generic`, territory +15 %) | §1, §9, §10 |
| Ladders and stairs | 1 | Houses and the House cluster +1 roof turret point; turreted infantry +4 vision. A technology that adds turret points needs a JavaScript component (vanilla `TurretHolder` reads its points from the template only) | §3.2 (ladder or stair under the roof hole), §10 (ladder rung) |
| Doubled walls | 2 | Houses, History houses and Edge houses +2 levels of hack and crush resistance | §3.2 (each house had its own four walls) |
| Timber braces | 2 | All buildings +15 % health | §3.2 (horizontal wooden braces, beam slot of Building 80) |
| Hand-sized bricks | 2 | All buildings −15 % build time | §3.2 (bricks shrank from 1.5 m to one-hand size) |
| Itinerant traders | 2 | Each House cluster gives +0.3 flint per second | §5 (obsidian "may have come" by itinerant traders); the trickle is a *hypothesis* |
| Stamp seals | 3 | Houses, History houses and the House cluster +25 % capture points | §4, §6 (48 seals, possibly ownership marks) |

### House (researched once, at any House)

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Glume wheats and naked barley | 1 | Field gather rate +15 % (`gather_wicker_baskets`-like farming tier 1) | §5 |
| Yearly replastering | 1 | Houses and History houses regenerate 1 health per second | §3.2 (re-plastered at least yearly; 450 plasters in Building 5) |
| Querns and mortars | 2 | Field gather rate +15 % | §5 (daily pounding and grinding), §6 (andesite and basalt grinding stones) |
| Hearth caches | 2 | Houses become flint dropsites as well | §6 (obsidian stocked in small pits by the hearth) |
| Fertile households | 2 | Houses: batch training time of Household women −20 % | §4 (high fertility, peaking in the Middle phase) |
| Clay balls (pair) | 2 | **Heating stones**: Household women +10 % food gather rate. **or** **Clay balls as sling shot**: unlocks the Clay-ball slinger | §6, §7 (the disagreement on the clay balls); both readings *hypotheses* |
| Two-row barley | 3 | Field gather rate +10 %; fields −20 % wood cost | §5 (six-row replaced by two-row, a likely drought response) |
| Peas after lentils | 3 | Fields +1 maximum gatherer | §5 (lentil gave way to pea) |
| Cooking pots | 3 | Workers +5 food capacity | §6 (thin, mineral-tempered cooking pots in numbers from Level VII/VI) |

### Midden yard

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Coiled baskets | 1 | Workers +5 capacity for all resources (as `gather_capacity_basket`) | §6 (coiled baskets), §8 |
| Mats and cordage | 2 | Workers +5 capacity for all resources | §6 (mats, cordage) |
| Oak and juniper felling | 1 | Wood gather rate +15 % | §3.2 (roof beams), §5 (fuel), §6 (ground-stone axes) |
| Dung fuel | 2 | Houses and Edge houses −15 % wood cost | §5 (large amounts of burned dung as fuel) |
| Karadağ andesite | 1 | Stone gather rate +15 % | §5 (ground stone quarried about 40 km away) |
| Lime burning | 2 | Stone gather rate +15 % | §3.3 (lime burning off the edge of the site) |
| Obsidian expeditions | 1 | Flint gather rate +15 % | §5 |
| Northern Cappadocian obsidian | 3 | Flint gather rate +15 % | §5 (Acıgöl obsidian after Level VI) |
| Almonds, pistachios and acorns | 1 | Fruit gather rate +20 % | §5 (gathered nuts and fruit) |
| Marsh fowling | 1 | Hunt gather rate +10 %; hunters +5 food capacity | §3.1, §5 (waterbirds and eggs, 80 % of the birds) |

### Pen

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Culling young | 1 | Domestic animals −25 % training time (as `gather_animals_stockbreeding`) | §5 (culling at 2–3 years in the earlier phases) |
| Wider grazing | 2 | Sheep and goats +20 % food; herders (any unit gathering from domestic animals) +10 % gather rate | §4, §5 (herding range widened over the plain) |
| Domestic cattle | 3 | Unlocks the Domestic cow at the Pen | §5, §13.6 (domestic cattle only from c. 6500 BC) |
| Milk and feasts | 3 | Garrisoned cows give +0.5 food per second each (Pen trickle) | §5 (domestic cattle first used for feasting and milk) |
| Older flocks | 3 | Garrisoned sheep and goats give +0.2 food per second each | §5 (older animals kept in the Final phase; secondary products: *hypothesis*) |

### Hunters' house

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Hunting parties | 1 | Hunters' house batch training time −20 % (as `barracks_batch_training`) | §5 (hunting of large herds); *hypothesis* for the group form |
| Leopard or Bear (pair) | 2 | **Leopard house**: ranged citizen-soldiers +10 % walk speed and +10 % vision. **or** **Bear house**: melee citizen-soldiers +15 % health | §9 (paired leopard reliefs, splayed bear figures), §2 and §9 (Hodder's cross-cutting sodalities); the link between sodalities and fighting: *hypothesis* |
| Trophy installations | 2 | Citizen-soldiers need −30 % experience to promote | §9 (boar jaws, bear claws, vulture beaks set in plaster) |
| Fletching feathers | 2 | Dart throwers and Hunter-archers −20 % spread | §4 (bird bones biased to wings: feathers were wanted); use on shafts: *hypothesis* |
| Herders' legs | 3 | Infantry +5 % walk speed | §4 (workload and mobility rising through time) |

### Knapping house

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Pressure-flaked blades | 1 | Melee infantry +15 % attack (as `soldier_attack_melee_01`) | §6 (percussion and pressure flaking) |
| Tanged points | 1 | Ranged infantry +15 % attack (as `soldier_attack_ranged_01`) | §6 (six forms of projectile point) |
| Hide and fur wraps | 1 | Infantry +1 level of hack resistance (as `soldier_resistance_hack_01`) | §4 (hides and furs brought home with heads and feet); protective use: *hypothesis* |
| Large-blade spearheads | 2 | Spearmen and Bull baiters +15 % attack | §6 (14 cm blades as spearhead blanks) |
| Incised points | 2 | Ranged infantry +15 % attack | §6 (incised obsidian points) |
| Andesite maceheads | 2 | Macemen +20 % crush attack | §6 (maceheads of andesite and basalt) |
| Bast-cloth wraps | 2 | Infantry +1 level of pierce resistance (as `soldier_resistance_pierce_01`) | §4 (tabby cloth of tree bast); protective use: *hypothesis* |
| Bingöl blades | 3 | Melee infantry +15 % attack (as `soldier_attack_melee_02`) | §5 (pressure-flaked blades from Bingöl/Nemrut Dağ) |
| Bead workshops | 3 | Heroes and champions −10 % cost | §6 (specialised stone-bead production in Building 75), §4 (43,000 beads) |

### History house

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Platform burials | 2 | History houses +5 population and +100 % garrison heal rate | §9 (adults buried under the raised platforms of the main room) |
| Painted walls | 2 | Ritualists +25 % heal rate (as `heal_rate`) | §9 (red and black geometric paintings, re-plastered); the effect is a game choice |
| Vulture walls | 3 | Ritualists +25 % heal range (as `heal_range`) | §9 (vultures on north and east walls, linked to burial); the effect is a game choice |
| Plastered skulls | 3 | Hero auras +25 % range | §9 (heads removed, plastered and circulated) |
| Routine rites | 3 | Ritualists −30 % training time; History houses +1 capture regeneration per garrisoned unit | §9 (ritual becoming more frequent and routine after about 6500 BC, Hodder) |

### House of the Bull Horns

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Horned benches | 3 | Champions +10 % health | §9 (bench with seven horn cores, bull horns on pedestals) |
| Facing leopards | 3 | Leopard-skin hunters +10 % range | §9 (pairs of facing leopards in relief) |
| Aurochs feasts | 3 | Champions −15 % food cost | §5 (feasting), §9 (wild cattle 54 % of bones in installations and special deposits) |
| Prestige daggers | 3 | Bull baiters +10 % attack | §6, §7 (rare bifacial daggers, prestige goods, a leather sheath inferred) |
| Native-copper ornaments | 3 | Champions −10 % training time and +10 % capture attack | §2, §4, §13.10 (native copper beads, tubes, rings and pendants; ornaments only) |

### Expedition camp

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| Quarry workshops | 2 | Obsidian porters +20 % flint gather rate | §5, §6 (point blanks made at quarry workshops and finished on site) |

### The Mound

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| The Tell Rises | 3 | +10 % population cap (as `wonder_population_cap`) | §1, §3.2 (the mound built by rebuilt houses) |

**Count.** House cluster 6 (plus 2 phases), House 10, Midden yard 10, Pen 5,
Hunters' house 6, Knapping house 9, History house 5, House of the Bull Horns
5, Expedition camp 1, the Mound 1: 58 technologies plus 2 phases, each side
of the two pairs counted as one technology (a player researches at most 56).

**Damping of the economic bonuses.** Farming has three tiers (+15, +15, +10,
plus one extra gatherer per field), close to vanilla's three, and the House
as dropsite does not raise gather rates. The Pen trickles are capped by the
Pen garrison (8 animals). *Itinerant traders* is a flat trickle per House
cluster, and House clusters cost 500 resources each. No bonus scales with the
number of houses beyond population and dropsite access.

## 7. Civilisation bonuses

1. **Roof town** (§3.1, §3.2, §13.1). Houses have +50 % health, two roof
   turret points and can be built wall against wall. A block of houses is the
   town's wall: enemies must break or capture houses to get in, and soldiers
   on the roofs fire with the elevation bonus. Damping: the House cluster has
   only 3 default arrows, there are no walls or towers, and houses give only
   5 population each, so the block costs many houses.
2. **The house is the institution** (§3.2, §9, §13.2). Houses train Household
   women and receive food (and flint, after *Hearth caches*); every
   specialised building is also a House and gives +5 population. Damping:
   houses train 25 % slower than the House cluster and one batch at a time;
   houses cost stone as well as wood.
3. **Hunters of wild bulls** (§5, §9, §13.3). All citizen-soldiers and
   champions gather meat from wild animals +20 %, and champions and heroes
   deal ×1.5 damage to animals. Damping: wild game does not regrow, so the
   bonus helps the early game and fades.
4. **Obsidian from afar** (§5, §13.4). Expedition camps can be built in neutral
   territory, and Obsidian porters carry twice the load. Damping: camps have
   no territory, decay outside own territory and are weak; the porters are
   slow and gather only flint and stone.

## 8. Heroes

No individual from Çatal Höyük is known by name (§10). The three heroes are
archetypes, each drawn from an excavated burial or find; their names are
descriptive and are not presented as names of people. One hero at a time, as
in vanilla.

| Hero | From | Parent | Auras and effect |
|---|---|---|---|
| **Master of the Obsidian Fan** | The adult male of burial F.1515, Building 42, Level III, buried with a 14 cm obsidian blade and a side-scraper set upright in a fan by his pelvis (§7, §10); the groups of points buried with men (§7) | `template_unit_hero_infantry_javelineer` | *Knapper's eye*: soldiers within 30 m +15 % ranged attack. *Caches by the hearth* (global): flint gather rate +10 %. |
| **Keeper of the Plastered Skull** | The adult woman buried holding a plastered male skull (§9); the maternal lineages tied to houses and the greater care given to girls in burial (§9, §13.8) | `template_unit_hero_healer` | *Ancestors of the house*: Houses, History houses and the House cluster within 40 m +100 % capture regeneration. *Kin of the house*: units within 20 m regenerate 2 health per second. Household women +10 % gather rate (global). Weak in combat (as parent). |
| **Aurochs Hunter** | The aurochs scapula carrying an embedded, healed obsidian point (§5); the painted men baiting bulls and stags (§9) | `template_unit_hero_infantry_spearman` | *Leader of the hunt*: melee soldiers within 30 m +10 % attack; all units within 30 m +30 % hunt rate. Health −10 % compared with the parent: egalitarian leaders do not stand out (§2, §9). |

## 9. Wonder

**The Mound.** The tell itself: a hill of houses rebuilt on their old walls in
"columns", 21 m of deposit on 13.5 ha (§1, §3.1, §3.2). No other monument
exists at the site, and the dossier names the mound as the settlement's only
monument (§11). In game it is a terraced stack of house blocks, roof above
roof, with ladders, white-plastered parapets, smoke from the roof holes and
middens at the foot.

- Parent `template_structure_wonder`. Cost 1000 food, 1000 wood, 1000 stone,
  300 flint (vanilla: 1000 wood, 1500 stone, 1000 metal): built from labour,
  beams and plaster rather than precious materials. Build time as parent.
- Effects: *The Tell Rises* (+10 % population cap); Houses within its
  territory +10 % health (an aura bounded by territory rather than range: a
  JavaScript component); four roof turret points.

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| Walls, palisades, towers | **Absent** (§3.4, §11) | Roof town bonus; Edge houses; *Doubled walls*, *Timber braces*, *Stamp seals* |
| Separate temple | **Absent** as a distinct building (§3.3) | The History house, an upgraded House |
| Fortress | **Absent** as a distinct building | The House of the Bull Horns, an elaborate house (Buildings 52, 77) |
| Farmstead | Merged into the House | Houses are food dropsites |
| Market, traders, barter | **Absent**: no public space or trade building (§3.3); trade was by expeditions or itinerant traders (§5) | Expedition camp and Obsidian porter; *Itinerant traders* trickle. No barter: the civilisation's costs lean on food, wood and stone, which it gathers well, and flint is reachable through neutral-territory camps |
| Dock, boats, fishing | **Absent** (§8, §11); fish negligible (§5) | None. Water maps are a weakness of the civilisation |
| Cavalry (scouting, raiding, hunting) | Absent by project rule | Hunting dogs; *Leopard house* speed bonus; fast Leopard-skin hunters |
| Siege | Absent by project rule | Macemen, Bull baiters and capture |

## 11. Common core

What Çatal Höyük takes from the Fertile Crescent → Europe core
([cores.md](cores.md#fertile-crescent--europe)), item by item against the
sibling dossiers, and in what form. Near-core items (bow, querns, dog) are kept
here as cores.md lists them; the bow is a hypothesis at Çatal Höyük.

**Core and near-core items, in Çatal Höyük's form**

| Core item | Evidence in each dossier | Çatal Höyük's form |
|---|---|---|
| Cereal field | Çatal §5; LBK §5.1 (emmer, einkorn, barley); Cardial §5 (naked wheat, emmer, einkorn, naked barley); C–T §5.1 (emmer, einkorn, barley); Orkney §5.2 (barley only, little) | Emmer, einkorn, bread wheat, naked barley and pulses; the core field is "barley, with wheats where attested" |
| Sheep flock | Çatal §5; LBK §5.2; Cardial §5; C–T §5.2; Orkney §5.1 | Sheep and goats from phase 1, the main meat. Goats are not in the Orkney faunal summaries read, so the core item is sheep, goats per civilisation |
| Domestic cattle | Çatal §5 (late, c. 6500 BC); LBK §5.2; Cardial §5; C–T §5.2; Orkney §5.1 | Only in phase 3, for meat, milk and feasts, never for draught |
| Dog | Çatal §5; LBK §5.2; Cardial §5; Orkney §5.1 ("dogs, or perhaps wolves"); C–T: not covered, present as hypothesis | Hunting dog (the core unit if C–T keeps it as a hypothesis) |
| Pottery | §11 of every dossier: present | *Cooking pots*, phase 3 only; plain, never painted on the East Mound (§6) |
| Woven cloth | Çatal §4, §11; LBK §11; Cardial §11; C–T §11; Orkney §11 (impressions only) | *Bast-cloth wraps*; tree bast, not flax; no spindle whorls or loom weights (§4), so a core item must not name them |
| Querns | Çatal §6; LBK §5.1; Cardial §6; C–T §6; Orkney §6 | *Querns and mortars* |
| Ground-stone woodworking tool | Çatal §6 (axes); LBK §6.1 (adzes, no axes); Cardial §6; C–T §6; Orkney §6 | *Oak and juniper felling*; axes, no adzes |
| Bow (archer) | Cardial §7 (bows found); LBK §7.1 (arrowheads, arrow wounds); C–T §11 (arrowheads, bow hypothesis); Orkney §11 (probable); Çatal §11 (probable) | Hunter-archer, phase 2, range −15 %, marked as a hypothesis |
| Baskets as capacity | Çatal §6; LBK §6.1 (bark bags, cords); Orkney §6 (coiled mats); Cardial and C–T: not checked | *Coiled baskets*; core only if the other two confirm |

**Not core, because a member lacks it:** domestic pig (not kept at Çatal
Höyük, §5, §11); sling (attested by no member); boats (absent at Çatal Höyük,
§8); traction, sledges and the plough (only Cucuteni–Trypillia has traction);
maces (no evidence in the Cardial dossier); long-distance obsidian (none in
Orkney); copper (only Cucuteni–Trypillia has tools; Çatal Höyük has
ornaments).

**Unique to Çatal Höyük:** the roof town and its turret points; every
specialised building being a House; the History house as upgrade; Edge
houses; Expedition camps in neutral territory and Obsidian porters; the
clay-ball pair; the Leopard or Bear pair; Bull baiters and Leopard-skin
hunters; the Mound; domestic cattle as a late phase-3 unlock; native copper as
ornament only.

## 12. Anachronism check

Every item of the dossier's §11, against the design.

| Dossier §11 item | Status | In the design |
|---|---|---|
| Wheel, wheeled vehicles | Not attested | None |
| Metal tools and weapons | Absent; native-copper ornaments only | No copper unit, tool or weapon; copper appears only as *Native-copper ornaments* (beads), a champion technology |
| Smelting, casting, alloys | Absent | None |
| Bow | Not attested, probable | Hunter-archer, phase 2, marked as a hypothesis (section 13); the main ranged unit is the Dart thrower |
| Sling | Not attested | Clay-ball slinger only through a paired choice, marked as a hypothesis |
| Pottery | Present from c. 7000 BC, rare and plain; common from c. 6500 BC; unpainted | *Cooking pots* in phase 3 only; no painted pottery in the art |
| Weaving | Present; no spindle whorls or loom weights | *Bast-cloth wraps*; no spindle or loom technology |
| Domestic horse, riding | Absent | No cavalry; wild equids are game |
| Draught or pack animals | Not attested | Cattle give food and milk only; porters carry by hand |
| Boats, sail | Not attested | No dock, no ship, no fishing |
| Writing, tablets | Absent | None; *Stamp seals* stamp houses, not documents |
| Irrigation canals, plough | Not attested | Farming technologies are crops, grinding and the runoff fan; no plough or canal |
| Domestic pig | Not kept | The Pen trains no pigs; boar is game |
| Kiln-fired brick, stone masonry | Not attested | All buildings are mud brick and plaster; stone stands for lime plaster and ground stone |
| Glass, faience, iron | Not attested | None |
| Monumental or megalithic architecture | Absent | The wonder is the Mound, the tell of houses, not a built monument |
| Public buildings, fortifications, cemeteries | Absent | Every training, worship and elite building is a House; Edge houses are houses; no wall, palisade or tower; burials are under house floors |

Further checks against §6: no chipped axes, adzes, picks or hoes (none used;
the wood technology names ground-stone axes); sickle blades are few (no
sickle technology); microliths are rare (none named).

## 13. Hypotheses

Elements of the design that the dossier does not attest, with the reasoning.

1. **Dart thrower: points thrown by hand.** The points are attested (§6), the
   way they were propelled is not (§11). Hand-thrown darts and lances are the
   least demanding reading, so the javelineer is the basic ranged unit.
2. **Hunter-archer.** The bow is "probable" (§11): arrow-sized points are
   abundant and the excavators call them arrowheads, but no bow, shaft or
   image exists. Range −15 % and phase 2 keep it secondary.
3. **Clay-ball slinger and Heating stones.** The clay balls are attested (§6);
   their use is disputed between sling shot and heating stones (§7). The
   paired technology lets the player choose either reading; neither is shown
   as certain.
4. **Hunters' house as the training place.** Houses with hunted-animal
   installations are attested (§9); that soldiers were organised from them is
   not.
5. **Leopard or Bear sodalities.** Hodder proposes cross-cutting sodalities
   (§2, §9); leopard and bear reliefs are attested (§9); that sodalities were
   tied to these animals, or to fighting, is not. What sodalities did is an
   unknown (§12).
6. **Edge house as a defence.** The outer faces without ground entrances
   formed a barrier by inference from the plan (§3.4).
7. **Roof turret points and roof defence.** Roofs were circulation and work
   surfaces (§3.1, §12); fighting from them is inferred, since roofs were the
   only way in.
8. **Expedition camp and Obsidian porter.** Expeditions of 10–13 days are
   attested as one of two possible supply modes (§5, §8); camps on the way and
   specialised porters are inferred.
9. **Itinerant traders as a trickle.** §5 gives traders as a possibility;
   the trickle is a game form of that possibility.
10. **Hunting dog.** Dogs were domestic (§5); their use in hunting and
    scouting is not described.
11. **Ritualist.** Rites took place in houses (§9), but no specialist is
    attested; healing is a game role.
12. **Protective clothing.** Hides, furs and bast cloth are attested (§4);
    their protective use in fighting is not.
13. **Fletching feathers.** Feathers were wanted (§4); their use on shafts is
    not known.
14. **Champions.** The painted men baiting bulls and hunting (§9) and the
    leopard skins (§4) are attested; a class of elite fighters is not, in a
    society described as egalitarian (§2, §9). Champions are kept because the
    game needs them; they are hunters, not a warrior class.
15. **Heroes as archetypes.** Each is drawn from one find (§7, §9, §10); the
    roles their auras give them are not attested. The Keeper of the Plastered
    Skull rests on one burial and on the 2025 genetic reading of female
    lineages, which earlier studies did not find (§9).
16. **Stone as lime plaster.** Plaster needs lime (§3.3) and the game needs a
    stone use; equating them is a design convention.
17. **Phase mapping.** Four excavated periods are compressed into three
    phases, with a few Late and Final items (cattle, cooking pots in numbers,
    older flocks) placed in phase 3 (section 2).
18. **Older flocks.** Older sheep in the Final phase are attested; the
    secondary products they gave (milk, wool) are not (§5).
19. **Trophy installations, Painted walls, Vulture walls, Plastered skulls.**
    The things are attested (§9); the mechanical effects are game choices with
    no claim about meaning.

## 14. Art notes

**Buildings** (§3.2, §14). Unfired mud brick, walls 0.3–0.5 m thick, leaning
slightly, with almost no right angles; flat roofs of oak and juniper beams
under reed and clay, at different heights; a square roof hatch with a wooden
ladder or notched rung standing out of it; no windows and no ground-level
doors; white lime-plaster outer faces in good repair. Smoke rises from the
roof holes. Houses are about 6 × 8 m in plan.
- *House*: one main room and one to three side rooms seen as a slightly
  stepped block. Variants by size.
- *House cluster*: three to six touching houses around a larger one, a
  midden at the edge, a few people on the roofs.
- *History house*: a house with more ladders and a bull skull or horns
  visible through the roof hatch; slightly higher.
- *Edge house*: tall blank outer wall terraced down the slope, beam ends of
  timber braces visible, parapet on the roof.
- *Hunters' house*: horns and boar jaws set on the roof edge or by the
  hatch; hides drying on the roof.
- *Knapping house*: obsidian blocks and debitage glinting on the roof, by
  the hatch (knapping in the light of the roof hole).
- *House of the Bull Horns*: the largest house, with pairs of horn cores on
  pillars and benches visible on an open roof area; red and black geometric
  paint on the plaster around the hatch.
- *Midden yard*: dumps of ash, bone and broken brick between low screens;
  a hearth; dung cakes drying.
- *Pen*: a small enclosure of posts and woven fencing against the houses.
- *Field*: emmer, einkorn and barley plots with pulses, on flat alluvium.
- *Expedition camp*: a few hide or mat shelters, baskets, and piles of
  black obsidian blocks.
- *The Mound*: see section 9. No painted pots anywhere, no stone walls.

**People** (§4). Normal Neolithic stature. Clothing: plain tabby cloth of
pale bast (white-to-beige) as wraps and loincloths with twined borders and
fringes; hide and fur garments; leopard skins for the Bull baiter and the
Leopard-skin hunter (from the paintings). Hide footwear and wraps are a
*hypothesis* (no evidence). Ornaments: many beads (stone, shell, bone, clay,
a few of green-blue copper on champions), bone rings and pendants; worn clay
stamp seals on cords. Women: bead necklaces, a small pouch of green pigment
with a bone spatula; green paint near the brows on some (one skull, §4).
Weapons: tanged obsidian points (black, glassy), large obsidian blades,
andesite and basalt maceheads (grey, round), a rare bifacial dagger with a
leather sheath for the Bull baiter. No shields, no helmets, no metal blades.
- *Master of the Obsidian Fan*: an older man carrying a fan of long obsidian
  blades on his belt.
- *Keeper of the Plastered Skull*: an adult woman holding a skull covered in
  white plaster.
- *Aurochs Hunter*: a heavy spear, a bull-horn ornament or skin.

**Reuse.**
- Woikos *pen* actor: usable for the Pen, re-textured.
- Woikos *work camp*: usable for the Expedition camp.
- Woikos *longhouse*, *granary*, *palisade*: **not** usable (wattle-and-daub
  longhouses, granaries and palisades do not belong here).
- Woikos LBK-style unit actors: usable as bodies and rigs, with new
  clothing textures (bast cloth, leopard skin) and new props (obsidian,
  maceheads); LBK adzes must not be carried over.
- Vanilla fauna: sheep, goat, dog, domestic cattle (phase 3), deer, boar,
  wolf, bear, fox (all attested at the site, §5). Stand-ins: aurochs from
  `gaia/fauna_cattle_bull` with longer horns and wild colouring (no aurochs
  model exists); wild ass from `gaia/fauna_donkey`. No chicken, pig,
  camel or horse.
- Vanilla mud-brick building textures (Egyptian/Kushite sets) may serve as a
  starting point for walls, repainted in white plaster.

## 15. Open questions

1. **Houses as dropsites and trainers.** Strong for an early economy; the
   damping (slower training, stone cost) needs playtesting. If it is too
   strong, the dropsite can be moved behind a phase 1 technology.
2. **Wall-to-wall placement and pathing.** A block of touching houses can trap
   the player's own units; the Edge house distance rule and the placement
   snapping need testing in the engine.
3. **Roof turrets.** Whether `TurretHolder` on many small houses performs
   well, and whether the elevation bonus makes the town too strong.
4. **Ranged hypotheses.** The design keeps the bow and the sling; the project
   owner may prefer a pure dart-and-lance army.
5. **Phase 3 window.** The design puts the height at Levels VII–VI and lets
   Late items into phase 3. An alternative splits Late and Final features out
   (alleys, street-level doors, larger multi-room houses), which the design
   leaves out.
6. **Population.** The dossier gives 600–800 to 10,000 people (§12). The
   design does not depend on the number; the house count in the game depends
   on population per house.
7. **No barter.** Whether a civilisation without a market is viable in
   competitive play; a barter function at the House cluster could be added
   if it is not.
8. **Champions in an egalitarian society.** Whether champions should be
   weaker or fewer than other civilisations' champions, with stronger
   citizen-soldiers instead.
9. **The volcano painting** (§9): not used; it may suit a map or a cosmetic
   element of the House of the Bull Horns.

**New code.** Three mechanics need JavaScript components: turret points added
by *Ladders and stairs*, the Expedition camp's health loss outside own
territory, and the Mound's territory-bounded aura. No mechanic of this design
needs a change to the C++ engine.

### AI adaptations

Changes needed in the mod's copy of Petra (`simulation/ai/petra`) so that it
plays this civilisation; the game is not changed for them.

1. **Phase 3 requirement.** Petra meets a `Town` requirement by building a
   market, temple or forge (`headquarters.js`, `checkPhaseRequirements`) and
   never orders an upgrade. The copy builds the civilisation's own Town
   structures and upgrades a House into a History house.
2. **Expedition camps.** The copy places Expedition camps by flint in neutral
   territory, trains Obsidian porters there, and rebuilds camps that decay.
3. **Houses as food dropsites.** No farmstead exists: the copy places Fields
   and Pens by Houses and counts Houses as food dropsites when it plans its
   economy.
4. **The block of houses.** The copy builds Houses wall against wall into a
   block and places Edge houses on its outer face, within their 20 m rule.
5. **Roof defence.** Petra garrisons buildings but has no handling of turret
   points. The copy puts infantry on the roof turret points of Houses and Edge
   houses when the town is attacked, since the civilisation has no walls or
   towers.
6. **Hunting dogs.** Petra hunts with fast units that can gather food; dogs
   cannot gather, so it only scouts with them. The copy also sends them to
   chase and kill game near its hunters.
7. **No market.** The copy does not count on barter or trade income.
