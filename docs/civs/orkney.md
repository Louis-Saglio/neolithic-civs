# Neolithic Orkney

Design of the Neolithic Orkney civilisation (c. 3300–2500 BC), from the
research dossier [../research/orkney.md](../research/orkney.md). Section
numbers in the "Basis" columns (§3, §5.1...) refer to that dossier;
*hypothesis* marks what it does not attest, explained in section 13. Stats and
costs are given relative to the vanilla parent template (0 A.D. 0.28) unless
an absolute cost is more natural. Flint is the engine resource `metal`.

## 1. Identity

The Orcadians are **stone builders and cattle people on islands**. Everything
they build is drystone flagstone: houses with built-in furniture that last,
a civic centre that is a "big house", and at their height a great house with
a stone-tiled roof, painted walls and a decorated dresser, beside stone
circles and passage graves. Their economy runs on herds rather than fields:
large long-horned cattle and seaweed-fed sheep raised in stone enclosures,
with only small infield plots of barley, and fish, whales and seabirds from
the sea. Flint, flagstone and wood are all at hand, so they need nothing from
outside, and what exchange they have goes by hide boat.

They play **slow and solid, then heavy**. Early on they build few, expensive
but durable buildings, spend stone where others spend wood, and lack towers
and a barracks: their army comes out of the civic centre and, later, out of
the houses themselves. In the middle game their herds give a large, steady
food income that fields cannot match in their hands. At their height,
monuments shape the land around them (auras and territory), mass cattle
feasts at the Great House harden the army, and mace-bearing champions break
lines and buildings.

- **Strengths**: the toughest buildings in the mod (hard to capture or raze
  early), a strong cattle economy from the mid-game, self-sufficiency in flint
  and stone, sea mobility (transport, fishing, sea trade), strong late
  champions and monument auras.
- **Weaknesses**: slow start (stone-hungry houses, slower building), weak
  fields, no towers or outposts, no barracks (army production is spread thin),
  no land trade and no barter, no siege weapon, no slinger or skirmisher; the
  ranged line is one archer.

## 2. Phases

The phases follow the growth of an Orcadian settlement within the window
(§3.1): the stone farmstead, the Grooved Ware village, and the monumental
heartland on the Brodgar isthmus at its peak (c. 2900–2800 BC, §3.5, §9).

| Phase | Name | Vanilla parent | Content | Basis |
|---|---|---|---|---|
| 1 | **The Farmstead** | `phase_village` | Knap of Howar-type linear stone houses, round-based bowls, cattle and sheep, a little barley, hide boats. Big House, Linear house, Midden yard, Knapping floor, Infield plot, Stock enclosure, Boat landing. | §3.1, §3.2, §5, §6 |
| 2 | **The Grooved Ware Village** | `phase_town_generic` | Recessed (cruciform) houses with dressers and box beds, linked by passages and banked in midden; Grooved Ware; maceheads appear (c. 3200 BC); chambered cairns and the first standing stones; boundary walls. Workshop, Chambered cairn, Standing stones, Boundary wall, house upgrade. | §3.1, §3.3, §3.4, §6, §9.1, §9.2 |
| 3 | **The Heartland** | `phase_city_generic` | The Ness complex at its height: Structure Ten-type Great House with roof tiles and painted stones, Maeshowe-type passage graves, the Ring of Brodgar, mass feasting. Great House, Passage grave upgrade, Ring of Brodgar, champions, heroes. | §3.5, §9.1, §9.2, §9.3 |

**Phase 2 research** (Big House): 500 food, 300 wood, 200 stone (vanilla 500
food, 500 wood); requires 5 Village-class structures (as vanilla). It carries
the vanilla phase modifications.

**Phase 3 research** (Big House): 750 stone, 500 flint (vanilla 750 stone, 750
metal); requires a Standing stones, a Chambered cairn and one more Town-class
structure (vanilla: any 3 Town structures). Flint is cheaper because Orkney
was self-sufficient in it (§5.5); the monument requirement makes the phase
the monuments' phase (§9).

## 3. Start

| Start entity | Count | Note |
|---|---|---|
| Big House (civic centre) | 1 | |
| Woman | 4 | vanilla start has 4 female citizens |
| Labourer | 2 | in place of 2 of vanilla's infantry: the Orcadians open on stone |
| Axeman | 2 | |
| Archer | 2 | |
| Cattle | 2 | a pair of the herd that crossed the Firth (§1, §8); in place of vanilla's starting cavalry, which Orkney has no equivalent for |
| Hide boat | 0 | |

Starting resources as vanilla. The two Labourers and two Cattle replace the
vanilla cavalry hunter: the Orcadians start with slow, safe food (cattle)
instead of fast hunting.

## 4. Buildings

Parents are vanilla 0.28 templates (checked by `ls` in
`binaries/data/mods/public/simulation/templates/`). "Stone builders" (civ
bonus 1, section 7) already applies to every structure marked *stone*;
the costs below include it.

| Building | Role, vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Big House** | Centre; `template_structure_civic_civil_centre` | 1 | Woman, Labourer, Clubman, Axeman, Archer, Dog; phase and household techs | *Stone.* Cost 150 wood, 450 stone, 200 flint (vanilla 300/300/250); health +25 %, capture points +20 %, build time +20 %; default arrows -1 (no defensive architecture). Modelled on Barnhouse House Two: one off-centre door, two chambers with big hearths. Receives every resource. | §3.4, §3.7 |
| **Linear house** | Housing; `template_structure_civic_house` (5 pop) | 1 | Woman | *Stone.* Cost 20 wood, 50 stone (vanilla 75 wood); health +50 %, capture points +30 %, build time +30 %. Knap of Howar type: long, divided by upright slabs, turf roof. Upgrades to Cruciform house. | §3.1, §3.2 |
| **Cruciform house** | Housing; upgrade of the Linear house | 2 | Woman; Clubman and Archer after *Household levies* | Upgrade cost 60 stone, 20 s. Population 5 → 8. Skara Brae type: central hearth, two box beds, dresser facing the door, floor tanks, barred slab door. Garrison 3 → 5 (vanilla house: 3). | §3.1, §3.3 |
| **Midden yard** | Food dropsite; `template_structure_economic_farmstead` | 1 | Food techs | *Stone footings.* Cost 50 wood, 50 stone (vanilla 100 wood). Stone-paved yard on a midden where butchery and craft took place; receives food only. | §3.6, §5.3 |
| **Knapping floor** | Wood, stone and flint dropsite; `template_structure_economic_storehouse` | 1 | Gathering techs | Cost 60 wood, 30 stone (vanilla 100 wood). A work floor outside the houses with flint and chert debris, split flagstone and a timber stack. | §3.3, §5.5 |
| **Infield plot** | Crops; `template_structure_resource_field` | 1 | — | Barley only. Max gatherers 5 → 3, cost 100 → 60 wood, footprint -30 %, grain rate as vanilla. Small garden plots near the houses. | §5.2 |
| **Stock enclosure** | Livestock; `template_structure_resource_corral` | 1 | Cattle, Sheep | Cattle from phase 1; no goats, no pigs. Stone-walled; cost 50 wood, 50 stone (vanilla 100 wood); garrison 8 → 10 animals (garrison food trickle, as vanilla's corral aura). | §3.6, §5.1 |
| **Boat landing** | Water; `template_structure_military_dock` | 1 | Hide boat, Large hide boat (2); sea techs | Cost 150 wood (vanilla 200), build time -25 %. A beach with boat racks and a hide-working area; no warships. Endpoint for sea trade (the civ has no market). | §8, §5.6 |
| **Workshop** | Craft; `template_structure_military_forge` | 2 | Weapon and armour techs | Cost 100 wood, 150 stone (vanilla 200 wood). Free-standing, no beds or dresser, a special hearth: Skara Brae's Structure Eight, plus the Ness pigment area. | §3.3, §6 |
| **Chambered cairn** | Worship; `template_structure_civic_temple` | 2 | Cairn keeper; healing techs | Stalled cairn (Isbister type): long mound, stalled chamber, low passage. Cost 50 wood, 300 stone (vanilla 300 stone). Garrison heal as vanilla. Upgrades to Passage grave. | §9.1 |
| **Passage grave** | Worship; upgrade of the Chambered cairn | 3 | as above | Upgrade 300 stone, 100 flint. Maeshowe type: mound in a ditched oval enclosure, 10 m passage, corbelled chamber. Health +50 %; aura (section 6, T50). | §9.1 |
| **Standing stones** | Monument; `template_structure` with the components of vanilla `structures/iber/monument.xml` | 2 | Rock-cut ditch | Cost 300 stone, 50 food (vanilla Iberian monument 100 stone, 100 metal). Stones of Stenness type: a ring of a few tall slabs. Limit 2 per player, min. 150 m between Monuments (vanilla rule). Aura: units within 50 m +15 % gather and build rate; Town class (counts for phase 3); territory root. | §9.2 |
| **Boundary wall** | Defence; wall set from `template_structure_defensive_wall_long/medium/short` and `_wall_gate`, **no wall towers** (segments joined by plain stone ends) | 2 | — | Thick drystone wall like the Ness "Great Wall". Health -20 %, cost -30 % stone; cannot be garrisoned or shot from (vanilla walls can host units on top). | §3.5, §3.7 |
| **Great House** | Elite; `template_structure_military_fortress` | 3 | Macebearer, heroes; feast techs | Cost 100 wood, 800 stone, 100 flint (vanilla 300 wood, 600 stone). Structure Ten: 25 × 20 m, walls 4 m thick, stone-tiled roof, painted stones, red-and-yellow dresser, paved entrance. Arrows -1 (no defensive architecture); garrisons cattle (for feasts, section 6). Limit 1. | §3.5, §9.3 |
| **Ring of Brodgar** | Wonder; `template_structure_wonder` | 3 | Ring ditch | See section 9. | §9.2 |

**Count**: 13 buildable types (12 plus the wonder), with two upgrades (Cruciform
house, Passage grave) and a gate segment. The vanilla roles it lacks
(barracks, tower, outpost, market, range, stable, arsenal) are in section 10.

## 5. Units

| Unit | Role, vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Woman** | Support worker; `template_unit_support_female_citizen` | none (dagger as vanilla) | 1 | Big House, houses | As vanilla (50 food). Gathers grain, fruit, meat from domestic animals, builds. | §4, §5 |
| **Labourer** | Support worker; `template_unit_support_civilian` | none | 1 | Big House | 50 food. Stone gather +25 %, build rate +25 % on Monument-class structures (Standing stones, cairns, the Ring), grain gather -25 %. The stone-quarrying and megalith-moving workforce. | §4 (hard physical work at Isbister), §6, §9.2; role *hypothesis* |
| **Clubman** | Citizen-soldier, melee; `template_unit_infantry_melee_maceman` | wooden club or haft | 1 | Big House; Cruciform houses (with *Household levies*) | Cost 50 food, 30 wood (vanilla 50/50); health -10 %, crush -10 %. The cheap mass soldier; gathers as vanilla infantry. | §7 (linear wounds "consistent with clubs or hafts") |
| **Axeman** | Citizen-soldier, melee; `template_unit_infantry_melee_axeman` | polished stone axe | 1 | Big House | Cost as vanilla (50 food, 40 wood, 10 flint); +25 % hack against Structure. Wood gather +10 %. The building breaker. | §6 (polished camptonite axes), §7 (axe cuts) |
| **Archer** | Citizen-soldier, ranged; `template_unit_infantry_ranged_archer` | bow, leaf-shaped flint arrowheads | 1 | Big House; Cruciform houses (with *Household levies*) | Cost 50 food, 40 wood, 10 flint (vanilla 50/50/0). Stats as vanilla. The only ranged soldier. | §7, §11 (bow probable); bow itself *hypothesis* |
| **Macebearer** | Champion, melee; `template_unit_champion_infantry_maceman` | polished stone macehead (cushion or pestle type) on a haft | 3 | Great House | Cost 80 food, 40 wood, 20 stone, 80 flint (vanilla 80/60/0/80); health +10 %; +50 % crush against Structure. The elite of the great houses. | §6, §7 (maceheads, some damaged by use as weapons); elite status *hypothesis* |
| **Cairn keeper** | Healer; `template_unit_support_healer` | none | 2 | Chambered cairn | Cost 100 food, 50 stone (vanilla 100 food, 30 metal). Heal range +10 %. The people who handled and arranged the dead in the cairns. | §9.1; healer role *hypothesis* |
| **Dog** | Scout; `template_unit_dog` | bite | 1 | Big House | Cost 50 food (vanilla 100), pop 0 as vanilla; attack -50 %, vision +25 %, speed as vanilla. Limit 4. A scout and herding dog, not a war hound. | §5.1 (dog bones at Stenness); role *hypothesis* |
| **Hide boat** | Fishing boat; `template_unit_ship_fishing` | none | 1 | Boat landing | Cost 30 wood, 20 food (hides) (vanilla 50 wood); health -20 %, speed -10 % (paddled, no sail). Can gather from beached and live whales (section 6, T46). | §5.1, §8; hull type *hypothesis* |
| **Large hide boat** | Transport and sea trader; `template_unit_ship_merchant` | none | 2 | Boat landing | Cost 80 wood, 60 food (vanilla 100 metal); garrison 15 → 10 (carries units and livestock); speed -15 %; trade gain as vanilla between Boat landings. | §8, §5.6; hull type *hypothesis* |
| **Cattle** | Livestock; `gaia/fauna_cattle_cow_trainable` | — | 1 | Stock enclosure | 150 food, 60 s (as vanilla). Large, long-horned, brown and white. | §5.1 |
| **Sheep** | Livestock; `gaia/fauna_sheep_trainable` | — | 1 | Stock enclosure | 50 food, 40 s (as vanilla). Small, dark, coarse-coated. | §5.1 |
| **Head of the Big House** | Hero; `template_unit_hero_infantry_axeman` | polished camptonite axe | 3 | Great House | See section 8. | §2, §3.4, §6 |
| **Feast-giver** | Hero; `template_unit_hero_healer` | none | 3 | Great House | See section 8. | §5.1, §9.3 |
| **Clan war leader** | Hero; `template_unit_hero_infantry_maceman` | gneiss macehead | 3 | Great House | See section 8. | §7, §6, §2 |

**Count**: 15 trainable entities (12 units and animals, 3 heroes).

**Balance of the roster.** The citizen army is two melee lines (cheap
Clubman, flint-using Axeman) and one Archer, which is narrower than vanilla
(no spear, no skirmisher, no slinger). The Clubman is the degraded substitute
for missing infantry types: cheap, no flint, weaker. Without cavalry anywhere
in the mod, the missing spearman (vanilla's anti-cavalry line) costs little.
The Axeman and the Macebearer carry building damage, since there are no
siege engines.

## 6. Technologies

55 technologies, including the 2 phases and 2 building upgrades. Costs are absolute
where a vanilla analogue exists (they follow it); research times as the
analogue, or 40 s.

### Big House

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T1 | **The Grooved Ware Village** (phase) | 1 | see section 2 | Phase 2 | §3.1, §6 |
| T2 | **The Heartland** (phase) | 2 | see section 2 | Phase 3 | §3.5, §9 |
| T3 | **Cord and coiled mats** | 1 | 200 food, 150 wood | Workers +5 carry capacity, all resources (vanilla *Baskets*) | §6 (Z-ply cord, coil mats as impressions); use for carrying *hypothesis* |
| T4 | **Hides and bone pins** | 1 | 100 food | Women ×2 health (vanilla *The Loom*, renamed: no loom is attested) | §4 |
| T5 | **Barred slab doors** | 1 | 100 wood, 50 stone | Houses and Big House +30 % capture points | §3.3 |
| T6 | **Midden-banked walls** | 2 | 200 food, 200 stone | Houses and Big House +20 % health, +2 hack and pierce resistance | §3.3 (houses embedded in midden) |
| T7 | **Covered passages** | 2 | 150 wood, 150 stone | Houses gain an aura: other houses within 20 m +1 capture regeneration | §3.3 |
| T8 | **Household levies** | 2 | 200 food, 100 wood | Cruciform houses can train Clubmen and Archers (batch size 1) | §2 ("house societies" reading); *hypothesis* |
| T9 | **Foundation offerings** | 2 | 300 food, 50 flint | All stone structures +15 % capture points, +0.5 capture regeneration | §3.6, §9.3 (cattle skulls in foundations, objects under buttresses) |

### Houses

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T10 | **Upgrade: Cruciform house** | 2 | 60 stone each | Linear → Cruciform house (section 4) | §3.1, §3.3 |
| T11 | **Stone-slate roofs** | 3 | 200 wood, 300 stone | Houses +20 % health and +1 population (vanilla *pop_house_02* slot, smaller effect) | §3.3, §12 (open whether houses had stone roofs); *hypothesis* |

### Midden yard

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T12 | **Saddle querns** | 1 | 100 food, 100 wood | Grain gather +15 % | §3.2, §5.3 |
| T13 | **Skaill knives** | 1 | 100 food, 50 stone | Meat gather +20 % (all gatherers) | §5.5, §6 (split cobbles for butchery) |
| T14 | **Bone mattocks** | 2 | 200 food, 100 wood | Grain gather +15 % | §5.5, §6 (bone mattocks at Links of Noltland) |
| T15 | **Midden manure** | 2 | 200 wood, 100 stone | Infield plot max gatherers 3 → 4 | §3.6 (middens), §5.2 (infield plots); manuring *hypothesis* |
| T16 | **Seabird fowling** | 1 | 100 food | Hunting gather +20 % | §5.1 (wild birds, great auk eggs) |

### Stock enclosure

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T17 | **Herding the isles** | 1 | 100 food | Livestock train time -25 % (vanilla *Stockbreeding*) | §5.1 |
| T18 | **Seaweed foddering** | 1 | 100 food, 50 wood | Sheep cost -20 %; each garrisoned sheep +0.5 food trickle | §5.1 (sheep ate seaweed from their introduction) |
| T19 | **Long-horned cattle** | 2 | 300 food, 100 wood | Cattle +30 % food (300 → 390), +30 % health, train time +15 % | §5.1 (cattle 1.3–1.5 m at the shoulder) |
| T20 | **Milk and calves** | 2 | 250 food, 150 wood | Each garrisoned cattle +1 food trickle | §5.1, §4 (calves killed at 1–8 months, "perhaps for milk"); milking *hypothesis* |
| T21 | **Winter folds** | 2 | 100 wood, 200 stone | Enclosure garrison +5, health +50 % | §3.6 (stone-walled enclosures); winter housing *hypothesis* |

### Knapping floor

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T22 | **Beach-pebble flint** | 1 | 150 food, 100 wood | Flint gather +20 % | §5.5 (Orkney self-sufficient in flint) |
| T23 | **Split flagstone** | 1 | 150 food, 100 wood | Stone gather +20 % | §5.5, §6 (flagstone splits; drystone walling) |
| T24 | **Polished camptonite axes** | 1 | 150 food, 50 stone | Wood gather +20 % | §5.5, §6 |
| T25 | **Quarry gangs** | 2 | 200 food, 200 wood | Stone gather +15 %, Labourer stone capacity +5 | §6, §9.2 (Stenness stones from at least five quarries) |
| T26 | **Turf and salvaged timber** | 2 | 200 food, 200 stone | All structures -20 % wood cost | §5.4 (turf as main fuel, timber reused) |
| T27 | **Hauling cord** | 2 | 150 food, 150 wood | Labourers +25 % walk speed, +20 % build rate on Monument class | §6 (cord), §8 (megaliths moved); method *hypothesis* |
| T28 | **Driftwood gathering** | 2 | 100 food, 100 wood | Driftwood supplies on shores (map objects) +50 % gather rate; Boat landing accepts wood | §5.4 (North American spruce and larch driftwood used) |

### Boat landing

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T29 | **Deep-water lines** | 1 | 100 food, 100 wood | Fish gather +25 % | §5.1 (cod, ling, saithe from deeper water); method *hypothesis* (no tackle found) |
| T30 | **Seal-oiled hides** | 2 | 150 food, 100 wood | Boats +25 % health | §8; *hypothesis* (hide boats) |
| T31 | **Crossing the Firth** | 2 | 200 food, 200 wood | Large hide boat garrison +5, boats speed +10 %; Cattle and Sheep may be carried | §1, §8 (farmers crossed with livestock) |
| T32 | **Whale strandings** | 2 | 150 food, 100 wood | Whale gather +50 % | §5.1 (whales beached or hunted), §5.5 (whalebone) |
| T33 | **Far-reaching contacts** | 3 | 300 food, 200 flint | Sea trade gain +20 % | §5.6, §9.2 |

### Workshop

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T34 | **Ground axe-blades** | 2 | 200 food, 100 flint | Melee hack +15 % | §6 (polished axes) |
| T35 | **Hafted clubs** | 2 | 200 food, 150 wood | Clubman crush +15 %, health +10 % | §7 |
| T36 | **Leaf-shaped arrowheads** | 2 | 200 wood, 100 flint | Ranged pierce +15 % | §5.5, §7 |
| T37 | **Layered hides** | 2 | 200 food, 100 wood | Soldiers +1 hack and +1 pierce resistance | §4 (hides of cattle, sheep, seal, deer); *hypothesis* |
| T38 | **Thick cattle-hide cloaks** | 3 | 400 food, 200 wood | Soldiers +1 hack and +1 pierce resistance | §4, §5.1; *hypothesis* |
| T39 | **Large red-flint arrowheads** | 3 | 300 wood, 200 flint | Archer pierce +10 %, range +8 % | §7 (large leaf-shaped red-flint arrowheads paralleled in Orkney) |
| T40 | **Cushion maceheads** | 3 | 300 food, 200 flint | Macebearer crush +15 % | §6 (7 cushion maceheads at the Ness) |
| T41 | **Gneiss maceheads** | 3 | 200 stone, 300 flint | Macebearer and Clan war leader +1 hack resistance, health +10 % | §5.5, §6 (gneiss from NW Scotland or the Hebrides); stat effect *hypothesis* |
| T42 | **Pumice-sharpened points** | 2 | 150 food, 100 stone | Soldiers' gather rates +10 % (better tools) | §5.5, §4 (pumice sharpened "large fine pins") |

### Chambered cairn and Passage grave

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T43 | **Keepers of the bones** | 2 | 200 food, 100 stone | Healer heal rate +25 % | §9.1 (multi-stage handling of the dead); healing link *hypothesis* |
| T44 | **Gatherings of the living and the dead** | 2 | 200 food, 150 stone | Cairn garrison heal ×1.5; cairn territory influence +25 % | §9.1 ("monuments for events involving the living and the dead") |
| T45 | **Skulls along the walls** | 3 | 300 food, 200 stone | Healer heal range +20 %, Cairn keeper health +25 % | §9.1 (Isbister skulls lined along walls) |
| T46 | **Upgrade: Passage grave** | 3 | 300 stone, 100 flint | Chambered cairn → Passage grave; aura: soldiers within 40 m +10 % health | §9.1 |

### Standing stones

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T47 | **Rock-cut ditch** | 3 | 300 food, 300 stone | Standing stones aura radius +30 %, health +50 % | §9.2 (Stenness ditch 4 m wide, 2.3 m deep) |

### Great House

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T48 | **Sandstone roof tiles** | 3 | 300 wood, 400 stone | Great House +25 % health, +25 % capture points | §3.5 |
| T49 | **Painted walls** | 3 | 200 food, 200 stone, 100 flint | Great House gains an aura: soldiers within 40 m +1 capture attack, +10 % loyalty regeneration of nearby structures | §3.5, §9.3 (haematite and limonite paint) |
| T50 | **Decorated dresser** | 3 | 300 stone, 200 flint | Macebearer train time -20 % | §3.5, §9.3 (red-and-yellow sandstone dresser) |
| T51 | **Cooking on an industrial scale** | 3 | 400 food, 200 wood | Meat carry capacity +10; prerequisite of the feasts | §5.3 (Structure Twelve) |
| T52 | **Feast of the herds** | 3 | 800 food; requires 5 Cattle garrisoned in the Great House, which are consumed | Soldiers +10 % health, +10 % attack | §5.1, §9.3, §13.4; consumption of the garrison *hypothesis* (section 13) |
| T53 | **Decommissioning feast** | 3 | 2000 food; requires 10 Cattle garrisoned, consumed; requires T52 | Soldiers +10 % health and attack again; Macebearer cost -20 %; **the Great House can no longer train heroes** | §3.5, §9.3 (400 cattle c. 2400 BC around Structure Ten) |

### Ring of Brodgar

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| T54 | **Ring ditch** | 3 | 1000 food, 500 stone | Wonder aura radius +25 %; Ring health +50 % | §9.2 (ditch dug 2600–2400 BC) |
| T55 | **Gathering place** | 3 | 2000 food, 1000 wood, 500 stone, 500 flint | Population cap +10 % (vanilla *Glorious Expansion*, smaller) | §9.2 ("a gathering place", suggested) |

**Count**: 55 (2 phases, 2 building upgrades, 51 others). The house upgrade
counts once.

**Feasts and damping.** The two feasts consume live cattle (5, then 10) on top
of their food cost: about 2,900 food for the first and 5,500 for the second,
counting the animals at 300 food each after *Long-horned cattle*. They are
permanent military buffs that a cattle economy can buy late, not an economic
multiplier, so they do not snowball the economy. The Decommissioning feast
trades the Great House's heroes for a stronger, cheaper champion army: a last
push, which is what it was (the Ness ended with it, §3.5, §9.3).

**Feast component.** Consuming the garrisoned cattle when a feast is
researched, and removing the heroes from the Great House's training list
after the Decommissioning feast, need a JavaScript component on the Great
House.

## 7. Civilisation bonuses

1. **Stone builders.** Houses, Big House, Midden yard, Knapping floor,
   Stock enclosure, Workshop and Great House cost mostly stone instead of
   wood (costs in section 4); every stone structure has +25 % health and
   +20 % capture points, but +20 % build time. *Basis: §3, §13.1 (drystone
   houses with built-in furniture).* **Damping**: stone is finite and slow
   to gather, and the early houses compete with the phase 2 and 3 costs for
   it; the slower building delays the opening.
2. **Herds before fields.** Cattle trainable from phase 1; meat gathered from
   domestic animals +20 %; Stock enclosure garrison trickle as vanilla's
   corral aura (+1 food per animal). Infield plots hold 3 gatherers (4 with
   *Midden manure*) instead of 5. *Basis: §5.1, §5.2, §13.4 (85 % cattle at
   the Ness; "more limited cereal cultivation, perhaps in garden or other
   infield plots").* **Damping**: a cow costs 150 food and 60 s for 300
   food (390 with *Long-horned cattle*), and an enclosure trains one at a
   time, so the herd grows only as fast as enclosures are built and food is
   invested; the gain per minute is bounded by enclosure count, not by
   wealth. Fields stay weak, so food scales by enclosures, not by fields
   plus enclosures.
3. **Islanders.** The Boat landing is cheaper and faster to build; Hide boats
   are cheap; the Large hide boat carries livestock (with *Crossing the
   Firth*). Trade only by sea. *Basis: §1, §8, §5.6.* **Damping**: on a land
   map this bonus is worth nothing, and the civ has no land trade to replace
   it (section 10).
4. **Monuments raise the land.** Standing stones, Chambered cairns, Passage
   graves and the Ring of Brodgar root territory (like a civic centre, with
   half its influence radius) and their auras stack with each other but not
   with themselves. *Basis: §9.1, §9.2, §13.3 (monuments as gathering places
   on one isthmus).* **Damping**: the 150 m minimum spacing between Monument
   structures, the limit of 2 Standing stones and their high stone cost.

## 8. Heroes

No individual of Neolithic Orkney is known by name or can be identified
(§10). The heroes are archetypes drawn from the readings of Orcadian society
(§2: chiefdom, clan leaders, house societies) and from the finds; none has an
invented personal name. Only one hero can be alive at a time (vanilla rule).

| Hero | Parent | Archetype and basis | Aura and effect |
|---|---|---|---|
| **Head of the Big House** | `template_unit_hero_infantry_axeman` | The head of a household that built a big house (Barnhouse House Two, Structure Eight), in the "house societies" reading. Carries the polished camptonite axe, like the one deposited in the Ness Structure One. §2, §3.4, §6, §9.3 | Aura 50 m: builders +25 % build rate; structures +1 capture regeneration. Economic and defensive hero. |
| **Feast-giver** | `template_unit_hero_healer` | The host of the mass feasts at the Ness: the one who kills the herd. Archetype from the cattle feasting and the industrial cooking of Structure Twelve. §5.1, §5.3, §9.3 | Heals as vanilla hero healer; aura 40 m: units +2 health regeneration, meat gather +25 %. Feast techs (T52, T53) cost -20 % while he lives. |
| **Clan war leader** | `template_unit_hero_infantry_maceman` | A leader in the "clan leaders" or "competitive elites" reading, armed with a gneiss macehead; the blunt round wounds at Isbister are consistent with mace blows. §2, §6, §7 | Aura 40 m: soldiers +15 % melee attack; Macebearers +10 % speed. Military hero. |

## 9. Wonder

**Ring of Brodgar.** Parent `template_structure_wonder`. A circle of tall
slabs inside a ditch with two causeways; in game about 50 m across (the real
one is 103.6 m), with a ring of 20 to 30 stones of varied heights. Cost 200
wood, 2500 stone, 300 flint, 300 food (vanilla 1000 wood, 1500 stone, 1000
metal): almost all stone, as the monument was. Build time as vanilla, but
Labourers get their +25 % Monument build rate, so a stone-quarrying
workforce builds it. It roots territory, counts as a Monument (spacing rule),
keeps the vanilla wonder population aura, and adds a 60 m aura: soldiers +10 %
attack, workers +10 % gather rate.

*Ring ditch* (T54) recalls that the ditch was dug after the stones (2600–2400
BC, §9.2). *Gathering place* (T55) is the Orcadian form of vanilla's
*Glorious Expansion*.

Why not Maeshowe or the Ness itself: Maeshowe is the Passage grave upgrade,
and the Ness is the Great House; the Ring is the largest single monument of
the window (§9.2, §10).

## 10. Missing roles

| Missing role | Why missing | Compensation |
|---|---|---|
| **Barracks** | No building for training or housing warriors is attested; the Ness and Barnhouse halls are non-domestic but not military (§3.4, §3.5, §7). | Big House trains every citizen-soldier; Cruciform houses train Clubmen and Archers with *Household levies*; the Great House trains champions. Military techs sit at the Workshop. The army is slower to mass early (one queue), faster later (many houses). |
| **Towers, outposts, sentries** | No defence attested (§3.7). | +25 % health and +20 % capture points on every stone structure; *Barred slab doors*, *Midden-banked walls*, *Foundation offerings*; Cruciform houses garrisoning 5; dogs and Standing stones' vision for scouting. |
| **Market, barter** | No market place attested; exchange existed (imported gneiss and flint, styles that spread) but its form is unknown (§5.6). | Sea trade between Boat landings by Large hide boat. No barter: the civ is self-sufficient in flint and stone (gathering techs at the Knapping floor), so its weakness is food/wood conversion. On land maps, no trade at all. |
| **Range, stable, cavalry** | Mod rule (no cavalry) and no riding or horse (§11). | Dogs for scouting; the Archer as the only ranged line. |
| **Skirmisher, slinger** | The sling is not attested (§7, §11); no javelin or spear find. | Archers; the cheap Clubman as the mass line. |
| **Spearman** | No spear find; only narrow wounds that could be spear, arrow or antler pick (§7). | Not needed against a field without cavalry; the Axeman and Clubman hold the melee. |
| **Siege engines** | Mod rule. | Axeman +25 % hack and Macebearer +50 % crush against structures; capture. |
| **Warships** | No boat remains; no naval fighting is attested (§8). | Hide boats fish, carry and trade; naval fights are lost, so Orkney fights on land. |
| **Goats, pigs** | Goats absent from the faunal lists; pigs "perhaps a few" (§5.1, §11). | Cattle and sheep with stronger techs. |
| **Wheat, pulses** | Barley is the attested cereal; wheat is a single pollen hint (§5.2). | Barley plots only; food from herds. |

## 11. Common core

The Fertile Crescent → Europe core (members: Çatal Höyük, Linear Pottery,
Cardial, Cucuteni–Trypillia, Neolithic Orkney) holds only what every member
had. The items below are proposed for it, each with the evidence in every
dossier. Orkney takes them from the core and changes them as noted.

| Proposed core item | Orkney | Çatal Höyük | Linear Pottery | Cardial | Cucuteni–Trypillia | Orkney's own form |
|---|---|---|---|---|---|---|
| **Woman (female citizen)** support worker | §4, §5 | yes | yes | yes | yes | as vanilla |
| **Barley field** | barley §5.2 | naked barley ([catalhoyuk §5](../research/catalhoyuk.md)) | small amounts ([linear-pottery §5.1](../research/linear-pottery.md)) | naked six-row barley ([cardial §5](../research/cardial.md)) | barley ([cucuteni-trypillia §5.1](../research/cucuteni-trypillia.md)) | Infield plot, 3 gatherers |
| **Cattle and sheep** in a livestock building | §5.1 | sheep from the start; domestic cattle only after c. 6500 BC (catalhoyuk §5, §13.6) | cattle, sheep (linear-pottery §5.2) | cattle, sheep (cardial §5) | cattle, sheep (cucuteni-trypillia §5.2) | cattle from phase 1, stone enclosure, no goats or pigs |
| **Saddle quern** (grain tech) | §3.2 | grinding stones (catalhoyuk §6) | saddle querns (linear-pottery §5.1) | querns (cardial §6) | querns (cucuteni-trypillia §6) | *Saddle querns* |
| **Polished stone edge tool** (wood tech) | camptonite axes §5.5, §6 | ground-stone axes (catalhoyuk §6) | adzes, no axe blades (linear-pottery §6.1, §11) | polished axes and adzes (cardial §6) | polished stone axes (cucuteni-trypillia §6) | *Polished camptonite axes*; also the Axeman's weapon |
| **Pottery** (storage/food tech or phase marker) | §6, §11 | present (catalhoyuk §11) | present (linear-pottery §11) | present (cardial §11) | present (cucuteni-trypillia §11) | Grooved Ware names phase 2 |
| **Archer with stone points**, bow inferred or attested | probable §7, §11 | probable (catalhoyuk §11) | arrowheads and wounds (linear-pottery §7.1) | yew bows (cardial §7) | few arrowheads (cucuteni-trypillia §7) | Archer, leaf-shaped flint points |
| **Dog** | bones §5.1 | domestic (catalhoyuk §5) | domestic (linear-pottery §5.2) | domestic (cardial §5) | "not covered by sources read", present only as a hypothesis (cucuteni-trypillia §5.2) | scout dog; **conditional** core item until the Trypillia dossier confirms dogs |
| **Cord and fibre** (capacity tech) | impressions §6 | tabby cloth (catalhoyuk §11) | flax, whorls (linear-pottery §11) | cord, spindles (cardial §11) | loom-woven cloth (cucuteni-trypillia §11) | *Cord and coiled mats*; *Hides and bone pins* instead of a loom |
| **Absence** of metal-based techs, wheel, plough, riding, sail | §11 | copper ornaments only | absent | absent | **copper present** | none |

**Not proposed for the core** (a member lacks it): wheat (Orkney: a pollen
hint only), goats (Orkney), pigs (Çatal Höyük did not keep them; Orkney "a
few"), maceheads (none in the Cardial dossier), megaliths (Orkney only),
boats (Orkney and Cardial only; LBK and Trypillia not attested), copper
(Trypillia only), stone masonry (Orkney only).

**Unique to Orkney**: Stone builders bonus and stone-cost buildings; Linear
and Cruciform houses with fitted furniture; houses that train soldiers; Midden
yard; Knapping floor with flint self-sufficiency; Stock enclosure with cattle
from phase 1 and seaweed-fed sheep; Labourer; Clubman; Macebearer; Hide boat
and Large hide boat; Chambered cairn → Passage grave; Standing stones; Great
House with feasts; Ring of Brodgar; Boundary wall without towers.

## 12. Anachronism check

Every item of the dossier's §11, and the later or doubtful items it names
elsewhere, against the design.

| Item | Dossier status | In the design |
|---|---|---|
| Metal (copper, bronze) | Absent; arrives c. 2500 BC, rare and imported | **Absent.** No copper unit, tech or resource; all weapons are stone, flint, wood, bone. |
| Beaker pottery and metalwork | After c. 2500 BC | **Absent.** |
| Barbed-and-tanged arrowheads | Bronze Age (one at the Ness) | **Absent.** Arrowheads are leaf-shaped (T36, T39). |
| Wheel, carts | No evidence | **Absent.** No cart or wagon tech (no vanilla *Carts* or *Wheelbarrow*); hauling by Labourers with cord (T27). |
| Writing | Absent (runes are Norse) | **Absent.** Maeshowe's runes not used in art. |
| Bow and arrow | Probably present, not proven | **Present** as the Archer; marked *hypothesis* (section 13). |
| Sling | Not attested | **Absent.** No slinger; listed in section 10. |
| Pottery | Present | Present (phase 2 named for Grooved Ware; round-based bowls in phase 1 art). |
| Weaving | Small: cloth and cord impressions, no loom weights or whorls | No loom tech; vanilla *The Loom* renamed *Hides and bone pins*; cord as a capacity tech. |
| Horse, riding | Not attested | **Absent.** No horse, no cavalry. |
| Draught animals, plough | Not attested (ard marks are Bronze Age) | **Absent.** No plough tech; cattle are not trainable as draught animals; the Infield plot is dug (bone mattocks). |
| Boats | Present, type unknown | Present as hide boats, marked *hypothesis*. |
| Sail | Not attested | **Absent.** Boats are paddled (speed -10 to -15 %). |
| Tanned leather | Not attested before the Roman period | **Absent.** Techs say "hides", never "leather". |
| Timber monuments (circles, halls) | Absent in Orkney | **Absent.** Every monument is stone; the Great House is stone with a timber roof frame. |
| Pigs | Few | **Absent** from the enclosure (section 10). |
| Goats | Not in the faunal lists | **Absent.** |
| Sea-eagle "totems" of Isbister | Eagles entered the tomb 2450–2050 BC, up to 1,000 years later | **Absent.** The Chambered cairn has no eagle imagery. |
| Decommissioning feast (c. 2400 BC) | Terminal event, just after the adopted window | **Used** as the last tech (T53), as the dossier allows it as the closing event; see section 15. |
| Excarnation platforms | Challenged | **Absent.** |
| Earlier timber houses (c. 3600 BC) | Before the window | **Absent**; phase 1 starts with stone houses. |

## 13. Hypotheses

Every element not attested, with its reasoning.

- **The bow** (Archer). Leaf-shaped flint arrowheads and wounds consistent
  with arrows exist (§7); arrowheads imply a bow (§11).
- **Hide boats** (Hide boat, Large hide boat, T30, T31). Boats existed (the
  farmers crossed the Firth with livestock, §1, §8); hull type unknown; a
  skin boat fits the hides, oil and driftwood available and leaves no trace
  (§8).
- **Clubs** (Clubman). Not found as objects; linear skull wounds are
  "consistent with clubs or hafts" (§7). Wooden clubs are the obvious cheap
  weapon of a society with stone axes and maceheads.
- **Maceheads as champion weapons** (Macebearer). Maceheads exist and some
  were damaged by use as weapons or hammers (§6, §7); that an elite carried
  them is a game reading, supported by their prestige (imported gneiss,
  deliberate breaking, deposits, §9.3).
- **The Labourer.** Isbister shows hard physical work in adults (§4); a
  dedicated stone and megalith workforce is a game role. Megalith moving
  "by labour with sledges and rollers" is the dossier's own hypothesis (§8);
  the design uses cord only (attested as impressions) and no sledge.
- **Houses training soldiers** (*Household levies*). The "house societies"
  reading (§2) and the absence of any military building; households raising
  fighters is an inference.
- **The Feast-giver and the feast mechanics.** Mass feasting is attested
  (§9.3); the person who gave it and the buffs are game readings. That
  feasting bound people to a leader or community is the usual reading of
  competitive monument building (§3, §7: "competition", "political tensions").
- **Head of the Big House, Clan war leader.** Archetypes from the debated
  social readings (§2); not individuals.
- **Healing at the cairn** (Cairn keeper, T43–T45). The cairns were places of
  events "involving the living and the dead" (§9.1); healers are the game's
  temple role, not an attested office.
- **Dogs as scouts and herders.** Dog (or wolf) bones at Stenness (§5.1); the
  herding image is the Ness project's own illustration (§5.1).
- **Milk** (T20). Calves killed at 1–8 months "perhaps for milk" (§5.1, §4);
  no residue analysis in the dossier.
- **Midden manuring** (T15). Middens and infield plots both exist (§3.6,
  §5.2); manuring them is an inference.
- **Stone-slate roofs on houses** (T11). Open in the sources (§3.3, §12).
- **Hide clothing as armour** (T37, T38). Clothing is unknown beyond pins and
  a cloth impression; hides are the dossier's most reasonable reading (§4).
- **Gneiss maceheads' stat effect** (T41) and **Pumice-sharpened points**
  (T42): materials are attested; the stat effects are game choices.
- **Fishing method** (T29). Fish from deeper water are attested, tackle is not
  (§5.1, §12).
- **Winter folds** (T21). Stone-walled enclosures exist (§3.6); their use for
  winter stock is an inference.
- **Standing stones' aura** (gather and build). The monuments were gathering
  places and markers of links (§9.2); the economic aura is a game reading.
- **Feasts consuming garrisoned cattle.** The consumption stands for the
  slaughter itself (§5.1, §9.3); gathering the animals in the Great House
  before the feast is a game reading.
- **Start with two cattle.** The first farmers brought livestock (§1); the
  exact start is balance.

## 14. Art notes

**General look** (§3, §4, §9). Grey-brown flagstone drystone walling, laid
in thin courses, with rounded inner corners; turf or seaweed-thatch roofs
weighted with stone-hung ropes on ordinary houses; sandstone tiles on the
Great House; red and yellow sandstone and haematite paint as the only bright
colours; middens as grassy mounds around the houses. Treeless-looking
grassland with some birch and hazel scrub, lochs and sea.

**People** (§4). Clothing unknown: hides of cattle, sheep and seal with
some plant-fibre cloth, closed by bone pins; bone bead necklaces and pendants;
red ochre on skin as a possibility, used sparingly (one or two variants). No
leather-working look (no tanned, shiny leather), no metal, no wool-knit look.
Short, sturdy, weather-beaten; women and men alike in hide cloaks.

| Entity | Look | Reuse |
|---|---|---|
| Big House | Large oval drystone building, one off-centre door, two chambers with hearths, turf roof on timber, recessed corners | new model; vanilla Celtic roundhouse roofs as a stand-in |
| Linear house | Long low stone house with rounded ends, slab partitions visible at the door, turf roof | new |
| Cruciform house | Squarer, thick wall, half-buried in a midden mound, low lintelled door with a slab, side recesses showing as bumps | new |
| Midden yard | Stone-paved yard on a grassy midden, butchery stones, Grooved Ware pots | Woikos **work camp** props as stand-in |
| Knapping floor | Flint debris, split flagstone stacks, a driftwood pile | Woikos **work camp** |
| Infield plot | Small barley plot with a stone edge | vanilla field, barley texture |
| Stock enclosure | Drystone enclosure wall, a few slab stalls | Woikos **pen** as placeholder (wattle → stone retexture) |
| Boat landing | Shingle beach, hide boats on racks, frames drying | new; vanilla Celtic dock props |
| Workshop | Free-standing stone building, special hearth, pigment pots | new |
| Chambered cairn | Long grassy cairn with a low stone passage entrance | new |
| Passage grave | Round grassy mound in a ditched platform, standing stone at the entrance | new |
| Standing stones | A ring of 4–10 thin, tall slabs with angled tops (Stenness), rock-cut ditch after T47 | new (simple, procedural) |
| Boundary wall | Very thick drystone wall, no towers, plain stone ends | vanilla stone wall retextured |
| Great House | Massive stone hall, 4 m walls, paved entrance with a huge threshold, sandstone-tiled roof, painted stones, dresser visible through the door | new, the civ's showpiece |
| Ring of Brodgar | Circle of thin standing slabs of varied heights in a broad ditch with two causeways | new (procedural placement of slabs) |
| Woman, Labourer | Hide garments, bone pins, bead necklaces; Labourer with a hammerstone or flagstone | Woikos **LBK unit actors** as base bodies, retextured (hides, no LBK cloth patterns) |
| Clubman | Hide cloak, wooden club | LBK actors + new prop |
| Axeman | Hide cloak, hafted polished stone axe (greenish-dark camptonite) | LBK axe/adze prop, recoloured |
| Archer | Bow, leaf-shaped arrows, hide quiver | LBK archer actor if present |
| Macebearer | Heavier hide cloak, bone pins and pendants, polished mace with a cushion-shaped stone head; ochre on the face | new prop |
| Cairn keeper | Hide cloak, ochre hands, bone pendants | LBK actor retextured |
| Heroes | Head of the Big House with a polished axe; Feast-giver with a Skaill knife and a Grooved Ware pot; Clan war leader with a gneiss macehead | new props |
| Hide boat, Large hide boat | Skin-covered frame boats, paddled, no mast | new; vanilla fishing boat as stand-in |
| Cattle | Large, long-horned, brown and white (Ness model) | vanilla **cattle**, scaled up, long horns |
| Sheep | Small, dark, coarse-coated | vanilla **sheep**, darker texture |
| Dog | Medium dog | vanilla **dog** |

Gaia for Orkney maps: vanilla **deer** (red deer, introduced), fin and
humpback **whales**, fish; driftwood logs (new). There is no seal in vanilla
(the walrus is not a substitute); no great auk.

## 15. Open questions

No mechanic of this design needs a change to the C++ engine.

1. **Decommissioning feast inside the window.** It is dated c. 2400 BC, just
   after the adopted end (2500 BC); the dossier keeps it as the terminal
   event. Keep it, or replace it by a feast within the window (the Ness
   cattle bones before 2500 BC, §5.1)?
2. **Should Orkney get pigs** ("perhaps a few" at Knap of Howar)? Left out
   for identity; a phase 1 pig at a higher cost would be the faithful
   compromise.
3. **Red deer.** Introduced and perhaps managed (§5.1); a trainable deer in
   the enclosure would be a strong identity element but rests on a student
   study.
4. **Black chert.** Flint use fell at Skara Brae late and chert replaced it
   (§5.5). A degraded flint supply (chert outcrops gathered at -25 %) would
   show it; it needs a new gaia supply type.
5. **Land maps.** The Islanders bonus and sea trade vanish on land maps, and
   the civ has no other trade. Is that acceptable, or should the Large hide
   boat's trade role move to a land trader (carrying exchanged gneiss and
   flint, §5.6)?
6. **Balance of stone-heavy houses.** 50 stone per 5 population is a heavy
   opening tax; it must be tested against wood-built civs with the AI
   self-play matrix. Lower to 30 stone if the opening is too slow.
7. **Clubman versus Axeman.** Two melee citizen lines with close roles; the
   Clubman may be redundant once costs are tested.
8. **Fishing by women from the shore.** Isbister women ate more marine food
   (§4); 0 A.D. land units cannot fish. A shellfish supply on beaches
   gathered as fruit would show it.

### AI adaptations

Changes needed in the mod's copy of Petra; the civilisation itself is not
shaped to suit the AI.

- **No barracks.** Petra launches early attacks only once it owns a
  `Barracks`-class building; it must count the Big House, the Cruciform
  houses (after *Household levies*) and the Great House as the buildings that
  train Orkney's army.
- **Stone houses.** Petra budgets houses in wood; it must gather stone early
  enough to keep up with Linear houses, and upgrade them to Cruciform houses
  in phase 2.
- **Herds before fields.** With 3-gatherer Infield plots, Petra must build
  Stock enclosures and train cattle as its main food source instead of
  adding fields.
- **Labourers.** Petra must send Labourers to stone and to Monument
  construction, not to fields.
- **Feasts.** Petra must garrison cattle in the Great House before
  researching *Feast of the herds* and *Decommissioning feast*, and weigh the
  loss of hero training against the champion bonus before the second.
