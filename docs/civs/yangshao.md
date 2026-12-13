# Yangshao

Design of the Yangshao civilisation, from the research dossier
[../research/yangshao.md](../research/yangshao.md) (cited below as §n). Window:
**c. 4800–3500 BC**, from the Banpo phase to the end of the Miaodigou phase, in
the middle Yellow River basin. The late phase (walls of rammed earth, the
Dadiwan F901 hall, silk fabric, the "ancient state" sites) is outside the
window and outside the design.

Numbers are given relative to the vanilla 0 A.D. 0.28 parent template, except
costs, which are absolute. Every parent named here exists in
`binaries/data/mods/public/simulation/templates/` or
`simulation/data/technologies/` of 0 A.D. 0.28. They are first values for a
playable version, to be tuned in self-play.

## 1. Identity

The Yangshao are millet farmers and pig keepers who live in ditched villages of
round pit-houses set around a plaza, with their kilns and their dead outside the
ditch. They play a **wide, food-heavy economy** and an **earthwork defence**.
Their fields are cheap, their pigs come early and are fed on millet, and their
soldiers are deer hunters who bring meat home between fights. Most units are
paid in food and wood rather than flint, so the civilisation fields many
citizen-soldiers early. In place of towers and walls it digs ditches: obstacles
that do not shoot but break a rush and channel an attack onto causeways. The
village grows by clans: up to five Clan Halls, each a cluster around its large
house, train the soldiers. At its height (the Miaodigou phase) it adds jade-axe
champions, a pottery workshop whose painted ware travels far, and a precinct of
shell mosaics as its wonder.

- **Strengths**: food economy (grain, pigs, deer) from the first minutes; cheap,
  flint-light citizen-soldiers; ditches that stop melee rushes at low resource
  cost; good healers; fast building from collective labour.
- **Weaknesses**: low armour on every soldier (no shields, no metal); no tower,
  no palisade, no stone wall, so no static arrow defence beyond the Great House,
  Clan Halls and Great Hall; no boats and no dock; short-range stone throwers
  instead of slingers; only two champion types; the market comes late (phase 3).
- **Play pattern**: boom on food with pigs and fields behind a partial ditch,
  mass cheap spear hunters and bowmen from several Clan Halls, overwhelm by
  numbers in phase 2, then add jade-axe champions and heroes in phase 3. A civ
  that is punished by early ranged harassment (no towers, short-range
  skirmishers) and by losing map control of hunt.

## 2. Phases

Phases are the growth of one settlement within the window, from a hamlet of the
early Banpo phase to a ring-moated centre of the Miaodigou phase.

| # | Name | Model in the dossier | Content | Parent |
|---|---|---|---|---|
| 1 | **Pit-house Hamlet** | early Banpo phase, c. 4800 BC: round single-room pit-houses, storage pits, pens (§3.2, §3.3) | Great House, Round pit-house, Storage pits, Work shelter, Millet field, Pig pen, Ditch, Lookout; Villager, Village dog, pig, Spear hunter, Bowman, Stone thrower | `phase_village` |
| 2 | **Ditched Village** | Banpo and Jiangzhai, c. 4700–4000 BC: five clan clusters around a plaza, ditch, kilns and cemeteries outside it; Shijia collective burials (§3.1, §9) | Clan Hall, Square house, Kiln yard, Ancestors' cemetery, Ditch causeway; Axeman, Ritual specialist | `phase_town_generic`: cost as parent (500 food, 500 wood); requirement as parent (5 Village-class structures) |
| 3 | **Ring-Moat Settlement** | Miaodigou phase, c. 4000–3500 BC: Yangguanzhai, Xiyincun double ring moat, Xipo large buildings and jade-axe graves, petal-design pottery (§3.1, §6, §10) | Great Hall, Pottery workshop, Shell Dragon-and-Tiger Precinct; Jade-axe bearer, Deer-hunt marksman, Pot carrier, heroes | `phase_city_generic`: cost 300 food, 600 stone, 400 flint (instead of 750 stone, 750 flint: a flint-light civilisation); requirement as parent (3 Town-class structures) |

Phase 3 stops before the late-phase features (rammed-earth walls, palatial
halls, marked rank), which belong to a period the project excludes (§2).

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Great House | 1 | civic centre |
| Villager | 5 | vanilla gives 4 civilians; +1 because the civ has no early cavalry-like gatherer |
| Spear hunter | 2 | |
| Bowman | 2 | |
| Village dog | 1 | replaces the starting scout cavalry of vanilla civs |
| Pig | 2 | placed by the Great House; the pens are older than the ditch (§3.3) |

Starting resources as vanilla.

## 4. Buildings

The vanilla parent gives the building its role and classes. Phase is the phase
that unlocks it.

| Building | Role, vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Great House** | Centre; `template_structure_civic_civil_centre` | 1 | Villager, Spear hunter, Bowman, Stone thrower; phase techs, Central plaza, Spinning and plain weave, Kin ties, Daughter villages | A large rectangular house (c. 160 m²) on the side of an open plaza. Cost 400 wood, 200 stone, 100 flint (vanilla 300 wood, 300 stone, 250 flint); HP −10 % (timber, mud and thatch); garrison and arrows as parent | §3.1, §3.2 (Banpo central house; Jiangzhai plaza) |
| **Round pit-house** | Housing; `template_structure_civic_house` | 1 | Fired walls | Half-sunk round house, 5 population. Cost −25 % wood (less timber above ground); HP +20 % (earth-sheltered); build time +20 % (digging) | §3.2 |
| **Square house** | Housing; `template_structure_civic_house_big` | 2 | Partitioned rooms, Grass-tempered mud | Ground-level square house with partitioned rooms, 10 population. Cost as parent | §3.2 (round houses earlier, square multi-room later; Xishuipo, Xiejiahe) |
| **Storage pits** | Food dropsite; `template_structure_economic_farmstead` | 1 | Harvest knives, Gathering baskets, Slash-and-burn clearing, Bag-shaped pits, Polished stone spades, Millet jars, Perforated polished knives, Manured fields, Nets and barbed hooks | A cluster of lidded storage pits and jars, not a building; with the Great House, the civ's only food dropsite. Cost 50 wood (−50 %); footprint −40 %; HP −30 %; cannot be garrisoned | §3.3 (over 200 pits at Banpo), §5 |
| **Work shelter** | Wood, stone and flint dropsite; `template_structure_economic_storehouse` | 1 | Heavy felling axes, Polished adzes and chisels, Ground-stone working, Nodule collecting, Basketry, Encirclement hunts | As parent | *hypothesis* (no dropsite structure is reported; a work place for the stone, bone and wood tool kit of §6) |
| **Millet field** | Crops; `template_structure_resource_field` | 1 | — | Foxtail and broomcorn millet, hoe-tilled. Cost 75 wood (−25 %, civ bonus) | §5 |
| **Pig pen** | Livestock; `template_structure_resource_corral` | 1 | Pig, Village dog; Millet-fed pigs, Intensive pig husbandry | Trains pigs from phase 1 (vanilla pigs need phase 2). Batch time modifier 1.0 instead of 0.7 (no batch discount) and build limit 6, to damp the pig loop (section 7). No goats, sheep or cattle | §3.3 (two pens at Banpo), §5 |
| **Ditch** | Defence (wall set); `template_structure_defensive_palisade` | 1 | Ring moats | A dug ditch with its upcast bank. Cost per segment: palisade wood cost replaced by the same amount in food (labour) plus 20 % of it in wood; build time +50 %. Blocks movement; does not block sight or arrows; not garrisonable; HP +50 %; pierce resistance very high, hack resistance low (soldiers with axes and spades fill it in), crush as parent | §3.1, §3.4, §7 |
| **Ditch causeway** | Gate; gate of the ditch wall set, on `template_structure_defensive_wall_gate` | 2 | — | An undug gap of the ditch: passable by the owner and allies, closed to enemies like a gate. Cost as a ditch segment ×2 | §3.1 (Xishuipo ditch with a gap) |
| **Lookout** | Defence, vision; `template_structure_defensive_outpost` | 1 | `outpost_vision` | As parent; no arrows | *hypothesis* (no tower or platform is reported, §3.4) |
| **Clan Hall** | Military training; `template_structure_military_barracks` | 2 | Spear hunter, Bowman, Stone thrower, Axeman; Clan levies, Throwing-stone caches, Raiding parties | The large house of one clan cluster (over 100 m², long doorway, partitioned rooms). Cost 250 wood, 50 food (no stone); +5 population; build limit **5** (Jiangzhai Phase I had five clusters); garrison 10 with arrows like a small civic centre (default arrows 0, +1 per garrisoned soldier) | §3.1 (Jiangzhai clusters); military role is *hypothesis* |
| **Kiln yard** | Craft; `template_structure_military_forge` | 2 | Weapon, armour and pottery techs (section 6) | Pottery kilns and a work floor. Must be at least 40 m from any Great House (kilns lay outside the ditch). Cost 150 wood, 50 stone | §3.3, §6 (six kilns east of Banpo, over 100 known) |
| **Ancestors' cemetery** | Worship; `template_structure_civic_temple` | 2 | Ritual specialist; Offering pits, Face-and-fish rites, Child urns, Collective secondary burial | A field of graves and offering pits, with no roofed building. Must be at least 40 m from any Great House (the adult cemetery lay outside the ditch). Cost 150 stone, 100 wood (vanilla 300 stone); HP −30 %; cannot be garrisoned; heals nearby units like a temple only through its Ritual specialists | §9 |
| **Pottery workshop** | Exchange; `template_structure_economic_market` | 3 | Pot carrier; barter; Petal-design ware, Pigment palettes, Slow turntable, Wild-cocoon thread | Workshop with pigment palettes and grinders. Cost as parent | §3.1, §5, §6 (Xiyincun workshop, spread of the Miaodigou style); trading on foot is *hypothesis* |
| **Great Hall** | Elite; `template_structure_military_fortress` | 3 | Jade-axe bearer, Deer-hunt marksman, heroes; Jade working, Veteran hunters | Large building with floors of greenish-grey and grass-tempered mud. Cost 400 wood, 300 stone (vanilla 300 wood, 600 stone); HP −20 % (timber and mud); garrison and arrows as parent | §3.2, §10 (Xipo large buildings; Yangguanzhai) |
| **Shell Dragon-and-Tiger Precinct** | Monument; `template_structure_wonder` | 3 | — | See section 9 | §9 |

**16 buildable types** (counting the ditch and its causeway as two). Layout
rules that come from the dossier and are enforced: Kiln yard and Ancestors'
cemetery away from the Great House; Clan Halls capped at five.

## 5. Units

| Unit | Role, vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Villager** | Support worker; `template_unit_support_civilian` (both sexes, as vanilla 0.28) | stone knife | 1 | Great House | Grain gather rate +10 % (civ bonus); gains a fish gather rate of 0.4 (fishing from the bank, see section 10) | §5, §6 |
| **Village dog** | Scout; `template_unit_dog` | bite | 1 | Pig pen | Cost 40 food (−60 %); HP −30 %; attack −40 %; vision +25 %; speed as parent; build limit 10. Aura: soldiers within 15 m +15 % meat gather rate | §5 (dogs kept); scouting and hunting role is *hypothesis* |
| **Pig** | Domestic animal; `gaia/fauna_pig_trainable` | — | 1 | Pig pen | No phase-2 requirement; 75 food, 150 food yielded (as parent) before techs | §3.3, §5 |
| **Spear hunter** | Melee citizen-soldier; `template_unit_infantry_melee_spearman` | wooden spear with stone or antler head, no shield | 1 | Great House, Clan Hall | Cost 50 food, 40 wood (−10 wood); hack resistance −1, pierce resistance −2 (no shield); meat gather rate +25 % (civ bonus) | §6 (stone and antler spearheads), §7 |
| **Bowman** | Ranged citizen-soldier; `template_unit_infantry_ranged_archer` | bow, arrows with bone, antler or stone heads | 1 | Great House, Clan Hall | Cost 50 food, 40 wood; pierce damage −10 % (bone and antler heads) until Kiln yard techs; hack and pierce resistance −1; meat gather rate +25 % (civ bonus) | §6, §11 (arrowheads present; bow inferred) |
| **Stone thrower** | Ranged skirmisher; `template_unit_infantry_ranged_slinger` | hand-thrown stones | 1 | Great House, Clan Hall | Degraded slinger: range −40 %, damage −15 %; cost 50 food, 10 stone (vanilla 50 food, 20 wood, 30 stone); speed +10 %. Cheap and quick anti-rush and anti-support unit | §6 (stone throwing balls), §11 (sling not attested) |
| **Axeman** | Melee citizen-soldier, building breaker; `template_unit_infantry_melee_axeman` | heavy polished stone axe | 2 | Clan Hall | Cost as parent (40 wood, 10 flint, 50 food); hack resistance −1; wood gather rate +15 %; hack damage vs Structure +25 % (the civ's answer to having no siege) | §6 (thick, heavy felling axes), §7 (axe in M45 and on the stork-fish-axe jar) |
| **Ritual specialist** | Healer; `template_unit_support_healer` | — | 2 | Ancestors' cemetery | Cost 100 food, 20 stone (no flint); heal rate +10 %; painted face | §9 (human-face basin read as ritual make-up, M45 read as a ritual specialist); healing role is *hypothesis* |
| **Pot carrier** | Trader; `template_unit_support_trader` | — | 3 | Pottery workshop | Cost 100 food, 40 wood (no flint); speed −10 % (carrying jars on foot) | §5 (spread of Miaodigou painted ware); trade by carriers is *hypothesis* |
| **Jade-axe bearer** | Melee champion; `template_unit_champion_infantry_axeman` | polished axe, jade-hafted for rank | 3 | Great Hall (needs Jade working) | Cost 80 food, 60 wood, 40 flint, 40 stone (vanilla 80 food, 60 wood, 80 flint; jade counts as stone); hack and pierce resistance −1; hack damage vs Structure +25 % | §2, §3, §9, §10 (jade axes in Xipo large graves; the axe as a sign of power) |
| **Deer-hunt marksman** | Ranged champion; `template_unit_champion_infantry_archer` | bow | 3 | Great Hall | Cost 80 food, 60 wood, 50 flint (−30 flint); range +10 %; vision +20 %; can gather meat at 1.5 (vanilla champions cannot gather) | §5 (deer the main game, communal hunts); elite status is *hypothesis* |
| **Dragon-and-Tiger Elder** | Hero; `template_unit_hero_healer` | — | 3 | Great Hall | See section 8 | §9, §10 (M45) |
| **Head of the Great House** | Hero; `template_unit_hero_infantry_spearman` | spear | 3 | Great Hall | See section 8 | §3.1, §3.2; archetype, *hypothesis* |
| **Jade-axe chief** | Hero; `template_unit_hero_infantry_axeman` | jade axe | 3 | Great Hall | See section 8 | §2, §3, §10 (Xipo large graves) |

**14 trainable entities**: 10 units, the pig and 3 heroes. No cavalry, no
siege engine, no ship.

Rank variants (basic, advanced, elite) follow vanilla for every citizen-soldier.

## 6. Technologies

Effects are written as modifications of vanilla values; "pattern" names the
vanilla technology whose structure is reused. Phase is the phase that unlocks
it. Costs follow the pattern's cost unless given, with flint shifted to food or
stone where the tech uses no flint.

### Great House

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 1 | **Ditched Village** | 1 → 2 | Phase 2 (see section 2) | `phase_town_generic` | §3.1 |
| 2 | **Ring-Moat Settlement** | 2 → 3 | Phase 3 (see section 2) | `phase_city_generic` | §3.1, §10 |
| 3 | **Central plaza** | 1 | Great House and Clan Halls +20 % territory radius, +5 garrison | — | §3.1 (houses face a central square) |
| 4 | **Spinning and plain weave** | 2 | Villagers +50 % HP | `health_females_01` | §4, §6 (whorls, plain-weave impressions) |
| 5 | **Kin ties** | 2 | Shared vision with allies | `unlock_shared_los` | §4 (genetically close population), §5 (exchange of styles); alliance meaning is *hypothesis* |
| 6 | **Daughter villages** | 3 | Great House −20 % cost and build time | — | §8, §4 (demic expansion of the Miaodigou phase) |

### Houses

| # | Technology | Building | Phase | Effect | Basis |
|---|---|---|---|---|---|
| 7 | **Fired walls** | Round pit-house | 1 | Houses +25 % HP, +20 % capture points | §3.2 (walls wrapped in grass and burnt; fired floors at Xishuipo) |
| 8 | **Partitioned rooms** | Square house | 2 | Square houses +2 population | §3.2 (Jiangzhai large houses, Xiejiahe combined houses) |
| 9 | **Grass-tempered mud** | Square house | 3 | Houses, Great House, Clan Halls, Great Hall +15 % HP, −10 % build time | §3.2 (Xipo greenish-grey mud and clarifying pools) |

### Storage pits (food)

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 10 | **Harvest knives** | 1 | Grain gather rate +15 % | `gather_farming_training` | §6 (rectangular stone knives, notched pottery knives) |
| 11 | **Gathering baskets** | 1 | Fruit (nuts, berries) gather rate +50 % | `gather_wicker_baskets` | §5 (hazelnut, chestnut, pine nut, hackberry), §6 (basketry) |
| 12 | **Slash-and-burn clearing** | 1 | Millet fields −40 % build time | — | §5 (hoe farming with slash-and-burn and fallow) |
| 13 | **Nets and barbed hooks** | 1 | Fish gather rate +50 % | — | §5, §6 (net weights, barbed bone hooks, fish spears) |
| 14 | **Bag-shaped pits** | 2 | Storage pits +100 % HP; workers +5 food carry capacity | `gather_capacity_basket` (food only) | §3.3 (bag-shaped pits at Xishuipo) |
| 15 | **Polished stone spades** | 2 | Grain gather rate +15 %; cost includes 100 stone | `gather_farming_plows` (structure only; no plough) | §5, §6 (tongue- and heart-shaped polished stone shovels) |
| 16 | **Millet jars** | 2 | Storage pits −50 % cost (25 wood) and −50 % build time, so a pit cluster can be dug beside every group of fields | — | §2, §3.3 (millet and millet husk stored in jars and a pit at Banpo; over 200 pits at Banpo), §5, §6 (bag-shaped pits and jars as the store; cord-marked ware for storage) |
| 17 | **Perforated polished knives** | 3 | Grain gather rate +15 % | `gather_farming_fertilizer` | §6 (Miaodigou polished rectangular knives, some perforated) |
| 18 | **Manured fields** | 3 | Grain gather rate +10 %; Millet fields +25 % HP; requires Intensive pig husbandry | — | §5 (isotopes show dung-manured millet at seven Yangshao sites) |

### Work shelter

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 19 | **Basketry** | 1 | Workers +5 carry capacity for wood, stone, flint | `gather_capacity_basket` | §6 |
| 20 | **Heavy felling axes** | 1 | Wood gather rate +15 % | `gather_lumbering_ironaxes` | §6 (thick, heavy, oval-section axes for felling) |
| 21 | **Encirclement hunts** | 1 | Citizen-soldiers +15 % meat gather rate, +5 food carry capacity | — | §5 (communal encirclement, deer the main target) |
| 22 | **Polished adzes and chisels** | 2 | Wood gather rate +15 %; cost includes 100 stone | `gather_lumbering_strongeraxes` | §6 |
| 23 | **Ground-stone working** | 2 | Stone gather rate +20 % | `gather_mining_wedgemallet` | §6 (ground stone tools); quarrying itself is *hypothesis* (sources of stone not stated, §5) |
| 24 | **Nodule collecting** | 2 | Flint gather rate +20 % | `gather_mining_servants` | *hypothesis* (knapped stone and microliths present in small numbers, §6; sources not stated, §5) |

### Pig pen

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 25 | **Millet-fed pigs** | 2 | Pigs +20 % food (150 → 180) | — | §5 (pigs fed millet-dominated diets) |
| 26 | **Intensive pig husbandry** | 3 | Pigs −25 % training time | `gather_animals_stockbreeding` | §5 (Xipo isotopes: close management intensifying) |

### Clan Hall

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 27 | **Clan levies** | 2 | Clan Hall batch training time reduced as the pattern | `barracks_batch_training` | §3.1 (each clan of 20–30 people around its hall); levy is *hypothesis* |
| 28 | **Throwing-stone caches** | 2 | Stone throwers +20 % range (recovering half of their gap to a slinger) | — | §6 (stone balls for throwing) |
| 29 | **Raiding parties** | 3 | Citizen-soldiers +10 % walk speed | — | §7 (*hypothesis* of raids between villages) |

### Kiln yard (craft)

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 30 | **Winged arrowheads** | 2 | Ranged pierce damage +15 % | `soldier_attack_ranged_01` | §6 (over ten arrowhead forms, winged among them) |
| 31 | **Ground-stone arrowheads** | 3 | Ranged pierce damage +15 % | `soldier_attack_ranged_02` | §6 |
| 32 | **Antler and stone spearheads** | 2 | Melee damage +15 % | `soldier_attack_melee_01` | §6 |
| 33 | **Polished axe blades** | 3 | Melee damage +15 %; Axemen and Jade-axe bearers +15 % hack vs Structure | `soldier_attack_melee_02` | §6, §7 |
| 34 | **Hide coats** | 2 | Infantry +1 hack, +1 pierce resistance | `soldier_resistance_hack_01` | §6 (leather making) |
| 35 | **Layered bast cloth** | 3 | Infantry +1 hack, +1 pierce resistance | `soldier_resistance_pierce_01` | §4 (plain-weave cloth); use as armour is *hypothesis* |
| 36 | **Cord-marked cooking jars** | 2 | Idle organic units +0.3 HP/s | `health_regen_units` | §6 (cord-marked cooking ware, stoves, steamers) |
| 37 | **Pointed-bottom amphorae** | 2 | Great House and Clan Halls −10 % unit training time (millet brew at work feasts) | — | §5, §6 (residues of fermented millet drink; brine and water readings disputed); feasting is *hypothesis* |
| 38 | **Nested firing** | 3 | Kiln yard and Pottery workshop techs −20 % research time | — | §6 ("inner black, outer red" firing, 900–1000 °C) |

### Ancestors' cemetery (worship)

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 39 | **Offering pits** | 2 | Healer heal rate +25 % | `heal_rate` | §9 (Longgangsi ash pits with offerings around the graves) |
| 40 | **Face-and-fish rites** | 2 | Healer range +25 % | `heal_range` | §9 (human-face basin with fish) |
| 41 | **Child urns** | 2 | Houses +1 capture regeneration, +10 % capture points | — | §9 (children buried in jars by the houses, lidded by painted basins) |
| 42 | **Collective secondary burial** | 2 | Workers +10 % build rate | — | §9 (Shijia: 727 people in 40 collective graves); link to communal labour is *hypothesis* |

### Pottery workshop (exchange)

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 43 | **Petal-design ware** | 3 | Trade gain +15 % | `trade_gain_01` | §5, §6 (Miaodigou petal designs spread to neighbouring cultures) |
| 44 | **Slow turntable** | 3 | Trade gain +10 % | `trade_gain_02` | §6 (slow-wheel finishing of rims in the middle phase; *not* a fast potter's wheel, §11) |
| 45 | **Pigment palettes** | 3 | Pot carriers −25 % cost | — | §5, §3.1 (Xiyincun palettes and grinders; jacobsite, pyrolusite blacks) |
| 46 | **Wild-cocoon thread** | 3 | Pot carriers +50 % HP | `trader_health` | §4 (cut cocoon and stone silkworm pupae at Xiyincun); use as trade good is *hypothesis* |

### Great Hall (elite)

| # | Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|
| 47 | **Jade working** | 3 | Unlocks the Jade-axe bearer; heroes +10 % HP | — | §2, §6 (jade axes and rings at Xipo) |
| 48 | **Veteran hunters** | 3 | Spear hunters and Bowmen are trained at advanced rank | `unit_advanced` | §5 (hunting as a lifelong skill); *hypothesis* |

### Ditch and Lookout

| # | Technology | Building | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|---|---|
| 49 | **Ring moats** | Ditch | 3 | Ditches and causeways +50 % HP; ditch segments −25 % build time | — | §3.1 (Xiyincun outer moat 2.1 km round, 7.3 m deep, and inner moat) |
| 50 | **Lookout vision** | Lookout | 1 | As pattern | `outpost_vision` | *hypothesis* |

**50 technologies.** No technology unlocks metal, wheels, draught animals,
boats, walls of earth or stone, or writing.

## 7. Civilisation bonuses

1. **Millet farmers.** Villagers +10 % grain gather rate; Millet fields cost
   75 wood (−25 %). *Basis*: millet as the staple and its growing dominance
   (§5, [24]). *Damping*: fields keep vanilla's five gatherers; the bonus is a
   flat rate, not a growth, and the civ's flint income has no bonus at all.
2. **Pigs in the village.** Pig pens and pigs are available in phase 1. *Basis*:
   pens at Banpo, millet-fed pigs (§3.3, §5). *Damping*: the pig loop pays food
   for food and could snowball. Numbers: vanilla pigs return 150 food for 75 in
   50 s, a net 1.5 food/s per pen. With Millet-fed pigs (180 food) a pen nets
   2.1 food/s, with Intensive pig husbandry 2.8 food/s, plus 1 s of slaughter
   and carry labour per food. Three limits hold it: one pig at a time per pen (no
   batch discount), at most six pens, and the second tech in phase 3 only. To
   measure in self-play: food income at 10 and 15 minutes against a civ with a
   vanilla corral.
3. **Deer hunters.** Citizen-soldiers +25 % meat gather rate. *Basis*: sika
   deer and pig dominate the bones; deer was the main game (§5). *Damping*: wild
   game is finite and does not regrow; the bonus fades as the map empties.
4. **Ditched villages.** Ditches from phase 1, paid in food and a little wood,
   no stone. *Basis*: ditches at Banpo, Jiangzhai, Xishuipo, Xiyincun (§3.1,
   §3.4). *Damping*: ditches do not shoot, cannot be garrisoned, take long to
   dig and are filled by axes; they slow an attack, they do not stop one.

## 8. Heroes

No named individual is known; heroes are archetypes drawn from graves and
houses. Their names are descriptive and never presented as real names. One
hero at a time, trained at the Great Hall in phase 3, cost as their parents with
flint replaced by stone and food.

| Hero | Who | Parent | Effect | Basis |
|---|---|---|---|---|
| **Dragon-and-Tiger Elder** | The tall elderly man of grave M45 at Xishuipo, laid between a shell dragon and a shell tiger with a stone axe and three young companions (c. 4510 BC); read as a ritual specialist or chief | `template_unit_hero_healer` | Heals as a hero healer. Aura (30 m): own units +1 HP/s regeneration and +15 % capture attack. Global: Ritual specialists −20 % cost | §9, §10 |
| **Head of the Great House** | The head of the household that held the large central house of a village (Banpo central house, c. 160 m²; the large house of each Jiangzhai cluster). Its role (chief's house, meeting hall, store) is debated | `template_unit_hero_infantry_spearman` | Aura (40 m): workers +15 % gather rate and +15 % build rate. Global: Clan Halls −15 % cost | §3.1, §3.2; archetype *hypothesis* |
| **Jade-axe chief** | An occupant of one of the large graves with jade axes in the Xipo cemetery, at the end of the window, when graves first differ in size and goods | `template_unit_hero_infantry_axeman` | Aura (30 m): soldiers +15 % melee damage, +1 hack resistance. Global: Jade-axe bearers −10 % training time | §2, §3, §10 |

## 9. Wonder

**Shell Dragon-and-Tiger Precinct**, parent `template_structure_wonder`.

The Xishuipo find (§9): grave M45 with a clam-shell dragon (1.78 m) and tiger
(1.39 m) set on either side of the dead man; 20 m south, a pit with a shell
dragon, tiger, deer, spider and a fine stone axe; 25 m further south, an ash
ditch with a person riding a dragon, a tiger, a bird and a shell circle. The
precinct shows the three groups on one north-south axis of about 50 m, with a low
bank and offering pits around them.

- Cost: 1000 food, 600 wood, 1200 stone, 300 flint (vanilla 1000 wood, 1500
  stone, 1000 flint): the labour of a community rather than quarried stone and
  flint.
- Effect: vanilla wonder (`wonder_population_cap`), plus an aura over the
  player's territory: healers +20 % heal rate, and structures +1 capture
  regeneration.
- It is the one deliberate exaggeration of the design: the real find is a set
  of shell figures on the ground, not a building, and the dossier has no
  monument in the window (§9). It is the most remarkable ritual work of the
  window, and its layout reads well from above.

## 10. Missing roles

| Role | What is missing | How it is made up |
|---|---|---|
| Defence towers | No tower, platform or palisade is reported (§3.4) | Ditches and causeways from phase 1; Clan Halls shoot arrows when garrisoned; Lookout for vision; stone throwers as cheap defenders |
| Stone walls | Rammed-earth walls are late, outside the window (§3.4, §11) | Ditch and Ring moats |
| Water (dock, boats) | No boat, paddle or canoe is reported (§8) | No dock and no ship. Villagers can fish from the bank (fish gather rate 0.4) where fish lie near the shore; the dossier itself warns fishing is overstated (5.5 % of Banpo tools, §5), so losing sea fish matters less than for a fishing culture. On water maps this is a real weakness, accepted |
| Cavalry (raid, scout, hunt) | No riding | Village dogs scout; Raiding parties speed up infantry; stone throwers are fast; Deer-hunt marksmen hunt |
| Siege | No siege engine in the mod | Axemen and Jade-axe bearers have +25 % hack vs Structure; capture by infantry |
| Slinger | Sling not attested (§11) | Degraded mode: the hand stone thrower |
| Herding of goats, sheep, cattle | Domestication unresolved (§5, §11) | Pigs early and fed on millet; deer hunting |
| Market in phase 2 | Exchange is attested only through the spread of the Miaodigou style (§5) | Pottery workshop in phase 3 only |

## 11. Common core (China)

The China core has two members, Yangshao and Hemudu. A core item must be held
by both, by their dossiers; anything one lacks is unique to the other.

### Proposed for the core

| Item | In the design | Yangshao evidence | Hemudu evidence |
|---|---|---|---|
| Dog as the shared domestic animal | Village dog | dogs kept [6][33] (§1, §5) | dog the only assured domestic animal, Tianluoshan coprolites (hemudu §5) |
| Deer hunting | Deer hunters bonus (form may differ) | sika deer and pig dominate bones; deer the main target (§5) | sika deer, sambar, muntjac hunted; deer dominate mammal bones (hemudu §5) |
| Bow with bone and antler points | Bowman | bone, stone and antler arrowheads; bow not preserved (§6, §11) | bone arrowheads; bow inferred, bows earlier at Kuahuqiao (hemudu §7, §11) |
| Hook-and-net fishing | Nets and barbed hooks | net weights, barbed bone hooks, fish spears (§5) | fishing central; bone harpoons (hemudu §5, §6) |
| Nut gathering | Gathering baskets | hazelnut, chestnut, pine nut (§5) | acorns, water chestnut, foxnut stored in pits (hemudu §5) |
| Storage pits as the food store | Storage pits (as a building type) | over 200 pits at Banpo (§3.3) | acorn pits, fish pits (hemudu §5) |
| Coil-built pottery, no fast wheel | Kiln-related techs; anachronism rule | coil building, slow wheel only for rims (§6) | coil and hand modelling, slow wheel later (hemudu §6) |
| Spinning | Spinning and plain weave | spindle whorls, plain weave (§4) | spindle whorls, loom parts (hemudu §6) |
| Polished stone axes and adzes | Heavy felling axes, Polished adzes and chisels (different emphasis) | thick heavy axes, adzes, chisels (§6) | small axes, adzes, chisels, secondary to bone and wood (hemudu §6) |
| Small amounts of jade | Jade working (phase 3 for Yangshao) | jade axes and rings at Xipo (§2, §6) | 20 jade items (hemudu §11) |
| Absences | No metal, wheel, draught animal, riding, sail, writing, sling | §11 | hemudu §11 |

The core is thin, as expected for two cultures in very different settings (loess
uplands and a coastal wetland). Both civilisations should reuse the dog unit,
the bowman base, the fishing and gathering techs and the storage pits, each
with its own look.

### Unique to Yangshao

- **Millet** fields (Hemudu's crop is rice under cultivation).
- **Pigs** as certain, millet-fed livestock, available in phase 1. Hemudu's pigs
  are disputed ("possibly kept"), so pigs are *not* core; the Hemudu design may
  give pigs in a weaker form, but the core does not.
- Round **pit-houses** and square houses; the **Great House** and **Clan Halls**
  around a plaza (Hemudu has pile-built longhouses).
- **Ditch** with causeway, ring moats (Hemudu has a fence and ditch, a different
  build).
- Kilns and cemetery **outside** the village; collective secondary burial; child
  urns under painted basins.
- **Painted red pottery** and the Pottery workshop; Pot carriers.
- Hand-thrown **stone thrower**.
- The Xishuipo shell **dragon and tiger**.
- Hemudu's dugouts, oars, lacquer, geese, bone spades and sun-and-bird emblems
  do not appear here.

## 12. Anachronism check

Every row of the dossier's §11, with its place in the design.

| Technology (dossier §11) | Status in window | In the design |
|---|---|---|
| Metal tools or weapons | absent (two disputed brass pieces) | **Absent.** All weapons stone, bone, antler, wood. The Jiangzhai brass is not used |
| Bronze | absent | **Absent** |
| Iron | absent | **Absent** |
| Writing | absent (Banpo marks not writing) | **Absent.** No tech or unit uses the marks |
| Potter's wheel (fast) | absent; slow turntable for rims in the middle phase | **Absent.** Only "Slow turntable" (phase 3, rims), described as such |
| Wheeled vehicles | absent | **Absent.** Pot carriers walk |
| Draught animals, animal-drawn plough | absent | **Absent.** "Polished stone spades" reuses the plough tech's structure only; no plough, no traction |
| Domestic horse, riding | absent | **Absent.** No mounted unit; no horse |
| Boats, sail | none attested | **Absent.** No dock, no ship; bank fishing only |
| Bow and arrow | present (arrowheads) | Bowman, Deer-hunt marksman |
| Sling | not attested | **Absent.** Stone thrower throws by hand |
| Pottery | present | Kiln yard, Pottery workshop |
| Weaving, textile fibre | present | Spinning and plain weave, Layered bast cloth; no loom shown |
| Loom | not attested | **Absent** as an element; only cloth |
| Cattle, sheep, goat domestication | unresolved | **Absent.** Pig pen trains pigs only |
| Glass, glaze, porcelain | absent | **Absent.** Ware is red slipped and painted |
| Rammed-earth walls | absent in window, present late | **Absent.** Ditches only; "Grass-tempered mud" is mud floors and walls of houses (Xipo), not rammed earth |
| Large stone monuments | absent | **Absent.** The wonder is a shell-mosaic precinct with a bank, explicitly a game exaggeration (section 9) |

Late features also excluded: the Dadiwan F901 hall and its lime-concrete floor,
the Xishan wall, the Shuanghuaishu enclosures and trepanation, the Wanggou silk
fabric, the Majiayao bronze knives (§2, §10).

## 13. Hypotheses

Every element not directly attested, with its reasoning.

- **Clan Hall as the barracks.** The large house of each cluster is attested
  (§3.1); its use for training warriors is not. The design needs a military
  building, and the clan was the unit of village life, so the clan house trains
  the clan's men.
- **Limit of five Clan Halls.** From Jiangzhai Phase I's five clusters (§3.1);
  other villages may have had more or fewer.
- **Work shelter.** No dropsite structure is reported; the engine needs one.
- **Lookout.** No tower is reported; a lookout of poles is the least a ditched
  village would need for vision.
- **Kiln yard as the craft building** for weapon and armour techs. Kilns are
  attested (§3.3); grouping weapon work there is a game merge of the craft role.
- **Ritual specialist as a healer.** The face-painted figure of the basin and
  M45 are read as ritual specialists by some scholars (§9); healing is the game
  mapping of ritual care.
- **Pot carriers and trade.** The Miaodigou style spread widely (§5); whether
  pots, people or ideas travelled is not known. Carriers on foot are the
  simplest reading.
- **Wild-cocoon thread.** The cut cocoon (wild, per Good) and stone pupae are
  attested (§4); thread made from them and its trade value are not.
- **Millet jars.** Millet stored in jars and pits, and the large number of
  pits, are attested (§2, §3.3); cheaper, quicker pit clusters are the game
  form of that storage spread among the houses and fields.
- **Village dog as scout and hunting companion.** Dogs are attested; their
  tasks are not (the ritual-dog survey is pan-Chinese, §9).
- **Stone thrower.** Throwing stones are attested; the sling is not (§11). A
  hand thrower is the degraded mode.
- **Deer-hunt marksman as an elite.** Deer was the main game; an elite of
  hunters is a game reading.
- **Hide coats and layered bast cloth as armour.** Leather and plain-weave cloth
  are attested (§4, §6); their use as protection is not.
- **Pointed-bottom amphorae as feast vessels.** Residue study reads fermented
  millet drink; others read brine or water (§5). The design takes the first
  reading for one tech.
- **Collective secondary burial and communal labour.** The burials are attested
  (§9); the link to building speed is a game mapping of collective work.
- **Raiding parties.** War between villages is a hypothesis of the dossier
  (§7); scholars disagree on its level.
- **Daughter villages.** The demic expansion is attested by genetics and
  migration studies (§4, §8); a cheaper new Great House is its game form.
- **Bank fishing.** No boat is reported; fishing from the bank or by wading
  with nets fits the tool kit (§5).
- **Phases tied to Banpo, Jiangzhai and Miaodigou sites** compress regional
  variants into one settlement's growth.
- **Looks of clothing** follow the dossier's own hypothesis (§4): bast tunic and
  wrap, skins in winter, bone pins.
- **Wonder as a built precinct** (section 9).
- **Cost and stat numbers** are first values for play, not historical data.

## 14. Art notes

**General look.** Loess terraces above a river; buildings of timber, mud and
millet or reed thatch, walls reddened by firing; red pottery everywhere; a ditch
with its earth bank around the houses. People in plain bast tunics and wraps,
skins in winter, bone hairpins and rings, a few green jade ornaments in phase 3.
Hair in buns (the basin face shows spikes or a bun on top of the head; §4).
Physical type from Baligang: men about 168 cm, women 158–160 cm (§4).

| Entity | Look (from the dossier) | Reuse |
|---|---|---|
| Great House | Large rectangular house, c. 160 m², steep thatch on posts, long entrance passage, facing an open plaza of beaten earth (§3.1, §3.2) | Woikos longhouse frame as a base, shortened and widened; new thatch and reddened mud walls |
| Round pit-house | Floor sunk c. 1 m, 4–5 m across, conical thatched roof on a ring of posts, door passage to the south, smoke from a central hearth (§3.2; roof form *hypothesis*) | New model (simple procedural Blender) |
| Square house | Ground-level square house with mud walls on a timber frame, outside burnt red, steep roof (§3.2) | New model |
| Storage pits | Group of round pit mouths with lids of mats or wood, a few large cord-marked jars (§3.3) | New props |
| Work shelter | Lean-to with stone axes, adzes, grinding slabs, bone and antler blanks | Woikos work camp |
| Millet field | Small fields of foxtail and broomcorn millet with drooping heads, hoed rows | New crop texture on vanilla field mesh |
| Pig pen | Oblong pen without hearth, posts and wattle (§3.3) | Woikos pen; vanilla pig and dog fauna |
| Ditch | Wide ditch (5–8 m in phase 1–2), steep sides, earth bank on the inside; phase 3 "Ring moats" look wider and deeper (§3.1) | New wall-set pieces (terrain-like) |
| Ditch causeway | Undug strip of earth across the ditch | New |
| Lookout | Pole frame with a small platform *(hypothesis)* | Vanilla outpost retextured |
| Clan Hall | Large house over 100 m², partitioned rooms, long doorway, facing the plaza (§3.1) | Same model family as the Great House, smaller |
| Kiln yard | Horizontal kilns (fire pit and chamber dug into loess), stacks of red pots, clay heaps (§3.3, §6) | New |
| Ancestors' cemetery | Rows of single graves in pits, collective-burial pits, ash offering pits, no building (§9) | New, low props |
| Pottery workshop | Work floor with pigment palettes, grinders, drying racks of painted basins (§3.1, §6) | New |
| Great Hall | Large building with greenish-grey mud floor and walls, posts, steep thatch (§3.2) | New |
| Wonder | Three shell figures (dragon, tiger, rider on a dragon) in white clam shell on dark earth along a 50 m axis, bank and offering pits (§9) | New |
| Villager | Bast tunic and wrap, bone pins; women and men; carrying baskets, stone knives, digging sticks, millet sheaves | LBK-style Woikos unit actors, new textures and props |
| Spear hunter | Tunic, skin cape, spear with stone or antler head, no shield | LBK-style actors, new spear prop |
| Bowman | Tunic, quiver, self bow, bone-tipped arrows | LBK-style actors |
| Stone thrower | Bare-armed, bag of stone balls | LBK-style actors |
| Axeman | Heavy oval-section polished axe | LBK-style actors |
| Ritual specialist | Face half painted black, fish ornaments at the ears (from the basin; §4, §9) | New face texture |
| Pot carrier | Pointed-bottom amphora on the back in a net, jars | New props |
| Jade-axe bearer | Better cloth, jade ring, polished axe with a jade or stone blade | New props |
| Deer-hunt marksman | Deer-skin cape, antler ornaments | New props |
| Heroes | Elder: tall, old, stone axe, shell ornaments; Head of the Great House: plain dress, spear; Jade-axe chief: jade axe and rings | New props |
| Fauna | Pig, dog, deer (sika and sambar as `fauna_deer`), boar, bear; no leopard or rhinoceros model | Vanilla fauna |

Visual references: §14 of the dossier (human-face basin, Miaodigou basin,
Yangshao village diorama, Banpo site hall).

## 15. Open questions

- **Bank fishing in the engine.** Vanilla fish are in water and gathered by
  ships; land units reach only fish within about 2 m of the shore. Villagers
  fish from the bank: either maps place river fish within reach, or a "fishing
  spot" resource stands on the bank (a new gaia entity, with a JavaScript
  component if gathering it from land needs one). No C++ change is expected.
- **Ditch numbers.** Food as the cost of digging is new in 0 A.D.; whether it
  makes ditches too cheap or too dear needs play.
- **Pig loop.** The damping in section 7 must be measured in self-play.
- **Chickens.** Bones are numerous and "may" be domestic (§5); the design leaves
  them out. Add a fowl run if a later source settles it.
- **Second champion.** The Deer-hunt marksman rests on a reading of hunting,
  not on finds. A civ with one champion and stronger heroes is an alternative.
- **Wonder.** The Xishuipo precinct versus a great ring moat (Xiyincun) or a
  great plaza (Yangguanzhai with its shared pool). The precinct was chosen for
  its look; the moat is the larger work.
- **Matrilineal or patrilineal clans.** Not used by the design; the dossier
  leaves it open (§9).
- **Phase 3 cost.** 600 stone and 400 flint assume flint is scarce in this civ's
  economy; check that phase 3 timing matches the other civs.
- **Core with Hemudu.** Whether the Hemudu design takes storage pits and the
  deer-hunting bonus as core items, and whether pigs stay unique to Yangshao.

### AI adaptations

Needed in the mod's copy of Petra; none of them changes the civilisation.

- **Ditches.** Petra builds wall sets poorly. The mod's Petra digs ditch
  segments and causeways around its Great House and across the approaches it
  defends, and, when attacking a ditched village, routes its army through
  causeways or sends axemen to fill a segment.
- **Bank fishing.** Petra fishes with ships only, and this civ has none. The
  mod's Petra sends villagers to fish within reach of the bank.
- **Placement rules.** The Kiln yard and the Ancestors' cemetery must stand at
  least 40 m from any Great House; the mod's Petra looks for sites outside that
  radius and inside its territory.
