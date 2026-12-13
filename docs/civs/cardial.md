# Cardial (western Mediterranean, c. 5600–5000 BC)

Civilisation design built from the research dossier
[../research/cardial.md](../research/cardial.md). Section references (§3, §7…)
point to that dossier; *hypothesis* marks what it does not attest (all listed in
section 13). Numbers are relative to the vanilla 0 A.D. 0.28 parent template
unless an absolute cost is more natural. Flint is the engine resource `metal`.

## 1. Identity

The Cardial are **farmers who travel by sea**. They spread a whole farming
package (wheat, barley, pulses, sheep, goats, cattle, pigs, dogs) over 2,500 km
of coast in about 300 years, in leapfrog canoe voyages (§1, §8). In the game,
they are the **expansion civilisation**: cheap, light Hamlets, Pioneer camps
from phase 1, Long dugouts that carry soldiers *and livestock*, a Canoe landing
from the start, cheap Storage pits beside every hamlet, and Rock shelters set
up in neutral land as seasonal herding bases. Their army is archer-first (the
yew bows of La Draga are the earliest of Neolithic Europe, §7) and light:
spear bearers without shields, javelin runners, and few elite units.

**Strengths:** fast, cheap spread across the map and along the coast; an
efficient dispersed economy (cheap Storage pits wherever the plots are, food
also dropped at camps and rock shelters, shellfish and fish, small flocks
everywhere); naval mobility for raids and landings; good archers;
low flint needs.

**Weaknesses:** fragile buildings (no stone architecture, §11); no towers, no
fortress, and walls only as a late hurdle palisade (§3); weak melee line (no
shields or heavy weapons attested, §7); weak land trade (no pack animals, §8);
only two champion types. A Cardial player who turtles loses; one who spreads,
raids by sea and fights where the enemy is not wins. The expansion strength is
damped (section 7) so that it does not snowball.

## 2. Phases

The phases are the growth of a Cardial settlement network inside the window,
not a sequence of cultures.

| Phase | Name | Dates it evokes | Content | Requirement and cost |
|---|---|---|---|---|
| 1 (Village) | **Pioneer landing** | c. 5600–5400 BC: pioneer huts (Peiro Signado's oval house, Mas d'Is houses 1–2), hulled wheat, first flocks (§3, §5, §10) | Hamlet, Pioneer camp (limit 1), Oval house, Storage pits, Hoed plot (emmer look), Hurdle fold, Rock shelter, Work camp, Clay pits, Canoe landing, Bowyer's shelter, Lookout post; bowmen, spear bearers, javelin throwers, dogs, fishing canoes, Long dugouts | start |
| 2 (Town) | **Rooted hamlets** | c. 5500–5250 BC, the Cardial *sensu stricto*: caves as folds, tombs and sanctuaries; naked wheat; obsidian and shell exchange; pressure-flaked blades (§1, §3, §5, §9) | Knapping workshop, Cave sanctuary, Exchange ground; Axe bearer, Ritual healer, Basket carrier, Trade canoe, cattle; Pioneer camp → Hamlet upgrade; Pioneer camp limit 2 | vanilla cost (500 food, 500 wood); 5 Village structures, of which Pioneer camps and Rock shelters count (dispersed settlement) |
| 3 (City) | **Lake villages and great ditches** | c. 5300–5000 BC: La Draga's platform huts (5350–4950), Mas d'Is concentric Ditch 4 (c. 5050), Epicardial palisades (§3, §10) | Platform hut, Hurdle palisade, Gathering Ditches (wonder); *Round paved granaries*; champions, heroes; Pioneer camp limit 3 | 500 food, 500 stone, 500 flint (parent: 750 stone, 750 metal): a wood-and-earth culture spends less stone; 3 Town structures |

Phase 3 is the culture at its height: the largest waterlogged village known
(La Draga, over 10,000 m², §2) and the monumental ditches of village
aggregation at Mas d'Is (§3).

## 3. Start

- 1 **Hamlet**.
- 4 **Household women**, 2 **Yew bowmen**, 2 **Spear bearers**.
- 1 **Herding dog** in place of vanilla's starting cavalry scout (dogs attested
  at every well-sampled site, §5).
- On maps with water: 1 **Fishing canoe** spawned at the nearest shore if a
  Canoe landing site exists *(hypothesis, open question 1: a gameplay gift to
  mark the identity from minute one; drop it if it unbalances naval maps)*.

No starting livestock: the flocks come through the Hurdle fold, so the player
makes the herding choice.

## 4. Buildings

18 buildable structures (palisade and gate counted once).

| # | Name | Role and vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| 1 | **Hamlet** | Centre; `template_structure_civic_civil_centre` | 1 | Household woman, Yew bowman, Spear bearer; heroes (P3); phase and Hamlet techs | Cost 250 wood, 100 stone, 100 flint (parent 300/300/250); build time −20 %; health −25 %; territory radius −15 %; default arrows −1; garrison 15 (parent 20). A cluster of oval huts around pits and a hearth area, no central great house | §3 (small, scattered hamlets 0.5–3 km apart, "family units", no demarcation) |
| 2 | **Pioneer camp** | Centre (colony); `template_structure_civic_civil_centre_military_colony` | 1 | Household woman, Yew bowman; upgrades into a Hamlet from P2 (150 stone, 100 flint, 120 s) | 150 wood, 100 food, no stone or flint (parent 200 wood, 200 stone, 150 metal); health −40 %; no arrows; garrison 5; minimum distance from a Centre 80 m (parent 120); limit 1 / 2 / 3 by phase (a JavaScript component: vanilla limits change only with owned entities, not with technologies); counts as a Village structure; dropsite for all resources. A single oval hut with daub, clay pits and a beached canoe | §1, §8 (leapfrog pioneer colonisation [2][3]); §3 (Peiro Signado "pioneer hut") |
| 3 | **Oval house** | Housing; `template_structure_civic_house` | 1 | Household woman (after *Family farms*) | +5 population and cost as parent; health −10 % | §3 (oval post-and-daub house at Peiro Signado; "family units with a degree of self-sufficiency", house pits at Mas d'Is) |
| 4 | **Platform hut** | Housing + wood dropsite; `template_structure_civic_house` | 3 | — | +5 population; 100 wood; `PlacementType` `land-shore` (lake or sea edge, as vanilla uses for some shore buildings); `DropsiteWood`; health +10 % | §3 (La Draga: oak Y-piles, split boards, 22 m² platform, hut of c. 3 m with 3.3 m of open work space) |
| 5 | **Work camp** | Wood, stone and flint dropsite; `template_structure_economic_storehouse` | 1 | wood, stone and flint gathering techs | 80 wood (−20) | form *hypothesis*; materials §5 |
| 6 | **Hoed plot** | Crops; `template_structure_resource_field` | 1 | — | Wood cost −20 %; footprint −20 %; one gatherer fewer than parent. Looks change with techs: emmer and einkorn (P1), naked wheat and six-row barley (P2–3), peas and lentils (P3) | §5 (hulled wheats at the Impressa sites, then naked wheat and naked barley; pulses; digging sticks and sickles, no plough) |
| 7 | **Hurdle fold** | Livestock; `template_structure_resource_corral` | 1 | Sheep, Goat, Pig; Cattle (P2); Herding dog; herding techs | As parent; sheep and goats −10 % cost | §5 (sheep and goats first, then cattle and pigs) |
| 8 | **Rock shelter** | Seasonal herding and hunting base; `template_structure_resource_corral`, with the build territory and decay of `template_structure_defensive_outpost` | 1 | Sheep, Goat | Buildable in own **or neutral** territory; does not root territory; in neutral territory it decays to Gaia like a vanilla outpost unless one unit is garrisoned; +3 population; `DropsiteFood`; garrison 5 (Support, Domestic animals); 100 wood, 50 stone; counts as a Village structure. Looks like a rock overhang closed by hurdles, with a hearth | §3 (caves and rock-shelters as dwellings, sheepfolds, seasonal herding or hunting places with villages at the centre of the territory [15][16]) |
| 9 | **Clay pits** | Craft (pottery); `template_structure_economic` (no dropsite) | 1 | pottery techs | 100 wood; small footprint; open pits, a drying area and an open-firing hearth | §3 (clay-extraction pits reused as dumps, Peiro Signado); §6 (hand-built shell-impressed pottery); §10 (Cabecicos Negros workshop) |
| 10 | **Canoe landing** | Water; `template_structure_military_dock` | 1 | Fishing canoe, Long dugout; Trade canoe (P2); canoe techs | 150 wood (−50); health −30 %; food (fish) and wood dropsite; a beach with mooring posts and canoes being hollowed | §8 (dugouts, burnt-hollowed and adzed; mooring bollard) — Italian Impressa finds used as analogy; §3 (canoes tied beside houses at La Marmotta, analogy) |
| 11 | **Bowyer's shelter** | Military training; `template_structure_military_barracks` | 1 | Yew bowman, Spear bearer, Javelin thrower; Axe bearer (P2); Elder bowman and Aurochs hunter (P3); weapon techs | 200 wood, no stone (parent 200 wood, 100 stone); health −30 %; an open shed with yew staves drying | weapons §7; the building itself *hypothesis* |
| 12 | **Knapping workshop** | Craft; `template_structure_military_forge` | 2 | stone-tool and weapon techs | 150 wood (−50); a work floor of blades and cores, antler punches, a polishing slab | §6 (pressure bladelets, antler indirect percussion, polished axes and adzes) |
| 13 | **Storage pits** | Food dropsite + farming techs; `template_structure_economic_farmstead` | 1 | farming techs | 50 wood (parent 100); build time −30 %; health −30 %; footprint −40 %. A few clay-lined pits with lids, storage jars and coiled baskets under a lean-to; with *Round paved granaries* (P3), a round stone-paved granary with a light roof, health +50 % | §3 (house pits at pioneer Mas d'Is, c. 5620–5481 BC); §5 (a pit with a very large cereal deposit at Mas Neuf; roasted cereal stores at Cova de l'Or; round paved granaries at La Draga [11], an older museum page partly speculative); cost and frailty *hypothesis* |
| 14 | **Cave sanctuary** | Worship; `template_structure_civic_temple` | 2 | Ritual healer; rite techs | 150 stone, 100 wood (parent 300 stone); health +20 %; capture points +50 %; heals garrisoned units as parent. A cave mouth with painted large human figures, a hearth and pots | §9 (Cova de l'Or and Sarsa as ritual places; Macroschematic art; burials) |
| 15 | **Exchange ground** | Exchange; `template_structure_economic_market` | 2 | Basket carrier; barter; exchange techs | Land trade gain −20 % (no pack animals); 250 wood (parent 300 wood); an open beach-side ground with mats, baskets of shells and obsidian | §5 (obsidian from Palmarola, Lipari, Sardinia; shells; jasper); form *hypothesis* |
| 16 | **Lookout post** | Defence (vision only); `template_structure_defensive_outpost` | 1 | — | As parent: vision, no arrows, garrison 1 | *hypothesis*; no tower attested (§3) |
| 17 | **Hurdle palisade** and gate | Defence; `template_structure_defensive_palisade` | 3 | — | Health −20 %; the only wall; no tower, no stone wall | §3 (Epicardial palisades at Mas d'Is) |
| 18 | **Gathering Ditches** | Wonder; `template_structure_wonder` | 3 | *Gathering feasts* | See section 9 | §3, §10 (Mas d'Is concentric ditches) |

**Upgrade path.** Pioneer camp → Hamlet (P2) is the Cardial way to get more
Centres: a landing that took root. The camp keeps its place and its garrison.

## 5. Units

20 trainable entities (16 units + 4 domestic animals).

| # | Name | Role and vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|---|
| 1 | **Household woman** | Support worker; `template_unit_support_female_citizen` | — (digging stick, sickle) | 1 | Hamlet, Pioneer camp, Oval house (after *Family farms*) | Fruit gather +20 %; gathers *Cockle beds* (section 14: a shore food supply with its own subtype, `food.shellfish`, a data addition to `simulation/data/resources/food.json`, so fruit bonuses do not apply to it); otherwise as parent | §5 (wild fruit can outnumber crops at early sites; cockles over 80 % of molluscs at Cabecicos Negros) |
| 2 | **Herding dog** | Animal; `template_unit_dog` | bite | 1 | Hurdle fold | 60 food (parent 100); health −15 %; attack −15 %; same speed; 0 population as parent; limit 6. The scout and raid-chaser that replaces cavalry | §5 (dogs at every site; two sizes at La Marmotta, analogy) |
| 3 | **Ritual healer** | Healer; `template_unit_support_healer` | — | 2 | Cave sanctuary | 100 food, 20 stone (parent 100 food, 30 metal); red-ochre marks, carries a bone flute | §9 (ochre with burials, raptor-bone "flutes", ritual caves); healing role *hypothesis* |
| 4 | **Basket carrier** | Land trader; `template_unit_support_trader` | — | 2 | Exchange ground | Cost −25 %; gain −20 %; walk −5 %; carries a coiled basket on the back | §8 (no pack animal or wheel; people carrying loads, *hypothesis*) |
| 5 | **Yew bowman** | Citizen soldier, ranged; `template_unit_infantry_ranged_archer` | short yew self-bow, arrows with geometric flint, bone or boxwood tips | 1 | Hamlet, Pioneer camp, Bowyer's shelter | Range −15 % (a 1.08 m bow, "very small" against other Neolithic bows); walk +5 %; 50 food, 40 wood (−10 wood) | §7 (La Draga bows; trapezoidal arrowheads at Peiro Signado) |
| 6 | **Spear bearer** | Citizen soldier, melee; `template_unit_infantry_melee_spearman` | wooden pointed shaft or bone-tipped spear | 1 | Hamlet, Bowyer's shelter | No shield: hack resistance −1, pierce −2; walk +5 %; 50 food, 40 wood | §7 (wooden pointed shafts and bone spears; no shield reported) |
| 7 | **Javelin thrower** | Citizen soldier, skirmisher; `template_unit_infantry_ranged_javelineer` | wooden javelins | 1 | Bowyer's shelter | As parent, health −5 %; the fast raider | §7 (wooden javelins at La Draga [10]) |
| 8 | **Axe bearer** | Citizen soldier, melee, building-breaker; `template_unit_infantry_melee_axeman` | polished stone axe | 2 | Bowyer's shelter | Hack damage −10 % (stone blade); keeps the parent's crush against structures; +20 stone | axes and adzes §6; use as a weapon *hypothesis* |
| 9 | **Elder bowman** | Champion, ranged; `template_unit_champion_infantry_archer` | finely made yew bow | 3 | Bowyer's shelter (after *Bows of standing*) | Range −10 %; pierce +10 %; flint cost −25 %; health −10 % | §7 (excavators read the La Draga bows as carrying "social values"); elite status *hypothesis* |
| 10 | **Aurochs hunter** | Champion, melee; `template_unit_champion_infantry_spearman` | bone-tipped spear | 3 | Bowyer's shelter (after *Bows of standing*) | Walk +10 %; ×1.5 attack against animals; can gather meat at the citizen-soldier rate; flint −25 % | §5 (aurochs, boar, red deer hunted); §7 (bone spears); elite status *hypothesis* |
| 11 | **Voyage leader** | Hero; `template_unit_hero_infantry_javelineer` | javelins | 3 | Hamlet | See section 8 | §1, §8 (archetype) |
| 12 | **Elder of Sarsa** | Hero; `template_unit_hero_healer` | — | 3 | Hamlet | See section 8 | §9, §10 (a known burial) |
| 13 | **Archer of La Draga** | Hero; `template_unit_hero_infantry_archer` | yew bow | 3 | Hamlet | See section 8 | §7 (archetype) |
| 14 | **Fishing canoe** | Fishing boat; `template_unit_ship_fishing` | — | 1 | Canoe landing | 40 wood (−10); health −20 %; gathering as parent | §8 (Canoe 2, alder, 5.4 m, "probably for fishing", Italian analogy); §5 (fish) |
| 15 | **Long dugout** | Transport; `template_unit_ship_warship_scout` | bows of those aboard | 1 | Canoe landing | Garrison 8 (parent 10) and its list accepts **domestic animals** (sheep, goats, pigs, cattle); ranged attack −30 %; health −20 %; 40 food, 40 wood (−20 %); walk −10 % (paddled) | §8 (Canoe 1, oak, 10.43 m with transverse reinforcements, Italian analogy); §1 (the farming package moved by sea [2][3]); livestock aboard *hypothesis* |
| 16 | **Trade canoe** | Sea trader; `template_unit_ship_merchant` | — | 2 | Canoe landing | 50 flint, 60 wood (parent 100 metal); trade gain +10 % | §5 (island obsidian; Gargano flint; inference that it came by canoe) |
| 17–20 | **Sheep, Goat, Pig, Cattle** | Domestic animals; `gaia/fauna_sheep_trainable`, `fauna_goat_trainable`, `fauna_pig_trainable`, `fauna_cattle_cow_trainable` | — | 1 (cattle 2) | Hurdle fold; sheep and goats also at Rock shelter | Sheep and goats −10 % cost; cattle +10 % cost | §5 (sheep and goats dominant, then cattle and pigs) |

No slinger (sling: no evidence, §11), no cavalry, no siege engine, no fire or
ram ship, no stone-thrower.

## 6. Technologies

58 technologies. Costs are absolute; effects are relative to the unit or
building as defined above.

### Hamlet

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Rooted hamlets** (phase 2) | 1→2 | 500 food, 500 wood | Town phase; Pioneer camp limit 2; Pioneer camp → Hamlet upgrade | §2 |
| **Lake villages and great ditches** (phase 3) | 2→3 | 500 food, 500 stone, 500 flint | City phase; Pioneer camp limit 3 | §2 |
| **Family farms** | 1 | 150 food, 100 wood | Oval houses train Household women (pattern of vanilla `unlock_females_house`) | §3 (self-sufficient family units) |
| **Wild harvest** | 1 | 100 wood | Household women fruit gather +25 % (cornel, hazelnut, acorn, wild grape) | §5 |
| **Boxwood digging sticks** | 1 | 100 food, 100 wood | Grain gather +15 % | §5, §6 (digging sticks the commonest wooden tool at La Draga) |
| **Woven and hide garments** | 2 | 200 food, 100 wood | Citizen soldiers hack and pierce resistance +1 | §4, §6 (spindles, loom weights, needles; garments not preserved, *hypothesis*) |

### Oval house and Platform hut

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Burnt-daub walls** | 1 | 100 wood | Oval houses health +25 % | §3 (partly burnt daub at Peiro Signado) |
| **House pits** | 2 | 150 wood, 50 stone | Household women food carry capacity +5 | §3, §5 (house pits at Mas d'Is; cereal pit at Mas Neuf) |
| **Travertine paving** | 3 | 150 stone | Platform huts and Oval houses health +20 %, capture points +20 % | §3 (La Draga phase II paving of travertine blocks) |

### Work camp

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Beach-pebble flint** | 1 | 100 food, 50 wood | Flint gather +20 % | §5 (small littoral pebbles at Peiro Signado) |
| **Stone wedges** | 1 | 100 food, 100 wood | Wood gather +15 % | §3, §6 (boards split with stone wedges) |
| **Polished axes and adzes** | 2 | 200 wood, 100 stone | Wood gather +15 % | §6 (polished axes and adzes, use-wear confirmed) |
| **Coiled baskets** | 2 | 150 wood | All workers +5 capacity for every resource | §6 (43 coiled-basket fragments at La Marmotta, analogy) |
| **Lime-bast cordage** | 2 | 150 wood, 50 flint | Structures build time −10 % | §3, §6 (platform piles tied with ropes or lianas; lime-bast and liana cords at La Draga) |
| **Hard-rock quarrying** | 3 | 200 food, 200 wood | Stone gather +20 % | §5 (Alpine hard rock for axes at La Marmotta, analogy) |
| **Elbow adze hafts** | 3 | 250 wood, 100 flint | Wood gather +15 % | §6 (10 elbow-shaped adze handles at La Draga) |

### Storage pits

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Composite sickles** | 2 | 200 wood, 50 flint | Grain gather +15 % | §5, §6 (flint blades in elder or boxwood hafts; 34 oblique sickle blades at Peiro Signado) |
| **Naked wheat** | 2 | 300 food, 150 wood | Grain gather +15 %; Hoed plots change look | §5 (shift to naked wheat, earliest grain 5304–5066 cal BC) |
| **Six-row naked barley** | 3 | 400 food, 200 wood | Hoed plots wood cost −25 % and build time −25 % | §5 (naked six-row barley as a staple, 5227–5041 cal BC) |
| **Peas and lentils** | 3 | 400 food, 200 wood, 100 stone | Grain gather +10 % | §5 (pea, lentil, grass pea) |
| **Round paved granaries** | 3 | 150 wood, 100 stone | Storage pits health +50 %, capture points +50 %; their look becomes a round, stone-paved granary | §3, §5 (round paved granaries in La Draga's storage zone [11], an older museum page partly speculative) |

### Hurdle fold

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Sheep and goat flocks** | 1 | 100 food, 50 wood | Sheep and goats train −25 % time | §5 |
| **Goat milk** | 2 | 200 food, 100 wood | Sheep and goats +20 % food | §5 (goat-milk residues reported in Cova de l'Or pots, via [27]) |
| **Large and small dogs** | 2 | 150 food | Herding dogs health and attack +20 % | §5 (two sizes of dog at La Marmotta, analogy) |
| **Transhumant herding** | 3 | 250 food, 150 wood | Rock shelters no longer decay in neutral territory; health +50 % | §3, §5 (herding from household scale to transhumance [31]; seasonal herding shelters [15]) |

### Rock shelter

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Collective burial** | 2 | 150 stone, 100 food | Rock shelters capture regeneration +50 %, garrisoned units heal 1 HP/s | §9 (collective inhumation at Cova Bonica); the claim-to-land reading *hypothesis* |

### Clay pits

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Storage pots** | 1 | 100 food, 50 wood | Hurdle folds and Rock shelters train animals −10 % cost | §6 (cylindrical jars, globular pots); the storage link *hypothesis* |
| **Cockle-edge impressions** | 1 | 150 food, 100 wood | Hamlets and Pioneer camps territory influence +10 %, capture regeneration +20 % | §6, §13 (shell-impressed style shared across the horizon); cohesion effect *hypothesis* |
| **Necked bottles** | 2 | 150 wood, 50 stone | Units garrisoned in Long dugouts heal 1 HP/s | §6 (globular bottles with necks); use at sea *hypothesis* |

### Cave sanctuary

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Red ochre** | 2 | 150 food, 50 stone | Ritual healers heal rate +25 % | §4, §9 (ochre on pots and in burial layers) |
| **Figured pots** | 2 | 200 food, 100 stone | Healers range +25 %; Cave sanctuary heal rate +50 % | §6, §9 (human figures with raised arms on pots of Cova de l'Or and Sarsa) |
| **Raptor-bone flutes** | 2 | 200 food, 100 wood | Hamlets and Pioneer camps capture points +20 % | §6, §9 (raptor-ulna tubes read as instruments) |
| **Macroschematic paintings** | 3 | 300 food, 200 stone | Cave sanctuaries and Rock shelters territory influence +30 % (they root no territory; it widens what an adjacent Hamlet holds) and vision +20 % | §9 (Macroschematic art tied to the pioneer farmers' territory [16]) |
| **Exotic ornaments** | 3 | 200 food, 200 flint | Heroes and champions health +10 % | §4, §9 ("extraordinary amount" of non-local ornaments at Or and Sarsa) |

### Bowyer's shelter

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Trapeze arrowheads** | 1 | 100 food, 100 wood | Bowmen pierce +10 % | §7 (transverse trapezes; 37 % with impact traces) |
| **Bone and boxwood points** | 1 | 100 wood | Bowmen −10 % cost and −10 % train time | §7 (arrows tipped with boxwood, dogwood, bone) |
| **Yew staves** | 2 | 200 wood, 50 flint | Bowmen range +8 % (partly recovers the short bow's range) | §5, §7 (yew for bows) |
| **Bone-tipped spears** | 2 | 150 food, 100 wood | Spear bearers hack +10 % | §7 (bone spears) |
| **Wooden javelins** | 2 | 150 food, 100 wood | Javelin throwers range +10 % | §7 |
| **Muster of hamlets** | 2 | 200 food, 100 wood | Batch training time −15 % at Bowyer's shelter (pattern of `barracks_batch_training`) | *hypothesis* (segmentary society; men from several hamlets) |
| **Bows of standing** | 3 | 400 food, 200 wood, 200 flint | Unlocks Elder bowman and Aurochs hunter | §7 (bows with "social values") |

### Knapping workshop

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Pressure-flaked bladelets** | 2 | 200 food, 100 flint | All units and technologies −10 % flint cost | §6 (standardised 10 ± 2 mm bladelets, 85 % of the Peiro Signado blanks) |
| **Antler punches** | 2 | 200 wood, 150 flint | Melee soldiers attack +10 % | §6 (antler indirect-percussion tools) |
| **Polished axe heads** | 2 | 150 wood, 150 stone | Axe bearers crush +20 % | §6 |
| **Jasper and crystal points** | 3 | 300 food, 250 flint | Ranged soldiers attack +10 % | §5, §6 (jasper and rock-crystal bladelets at Cova Bonica) |
| **Obsidian edges** | 3 | 300 wood, 300 flint | Melee soldiers attack +10 % | §5 (Tyrrhenian obsidian at Peiro Signado, island obsidian in the French Impressa) |
| **Thick hide clothing** | 3 | 300 food, 200 wood | Citizen soldiers hack resistance +1 | §4 (leather or fur *hypothesis*; bone awls and needles attested) |

### Canoe landing

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Hollowing by fire** | 1 | 100 wood | Canoes train −20 % time | §8 (hulls hollowed by burning, then adzed) |
| **Paddles and steering oars** | 1 | 100 food, 100 wood | Canoes walk +10 % | §8 (oak paddles at La Draga; possible oars or rudders at La Marmotta) |
| **Cockle beds** | 1 | 100 food | Household women Cockle-bed gather +25 % | §5 (cockles and *Glycymeris*) |
| **Transverse reinforcements** | 2 | 200 wood | Canoes health +25 % | §8 (ribs left in the trunk in Canoes 1, 3, 5) |
| **Leapfrog voyaging** | 2 | 200 food, 200 wood | Long dugouts garrison +2, canoes vision +20 % | §8 (300 km per generation in coastal hops [3]) |
| **Fishing from canoes** | 2 | 200 food, 150 wood | Fishing canoes gather +20 % | §5 (fish; gear not reported, *hypothesis* on how) |
| **Lashed twin hulls** | 3 | 300 wood, 100 flint | Long dugouts and Trade canoes health +30 %, garrison +4, walk −10 % | §8 (T-shaped fittings read by the authors as a stabiliser or double hull; *their hypothesis*, no sail) |

### Exchange ground

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Island obsidian** | 2 | 200 food, 200 wood | Trade canoes gain +15 % | §5 (Palmarola, Lipari, Sardinia) |
| **Shell-bead exchange** | 2 | 200 food, 100 wood | Barter rates better (pattern of vanilla barter technology) | §4 (*Columbella*, *Cardium* discs, *Spondylus*) |
| **Languedoc–Valencia networks** | 3 | 300 food, 200 wood | Basket carriers gain +20 % (removes the land penalty) | §4 (genomic networks between Languedoc and Valencia [14]) |

### Gathering Ditches (wonder)

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Gathering feasts** | 3 | 1000 food, 500 wood | Population cap +10 % (pattern of `wonder_population_cap`) | §3 (ditches as "an element of social aggregation") |

## 7. Civilisation bonuses

1. **Leapfrog colonists.** Pioneer camps from phase 1 (vanilla colonies come
   later and for two civilisations only); Hamlets and Pioneer camps build
   −20 % time. Basis: §1, §8 (maritime pioneer colonisation, 5 km a year
   against 1 km by land [2][3]). *Damping:* camp limit 1/2/3; no arrows; health
   −40 %; small territory; a camp must be upgraded with stone and flint (P2)
   to become a Hamlet, and the Hamlet itself is weaker and holds less land
   than a vanilla Centre. Expansion therefore buys territory, not strength,
   and every new site is a target. To be measured in self-play (how often the
   civilisation with the most Centres at minute 15 wins).
2. **People of the shore.** Canoes are cheaper than their parents (about −20 %, set in section 5), and
   the Canoe landing is available from phase 1 at −50 wood;
   Long dugouts carry domestic animals; Household women gather Cockle beds.
   Basis: §5, §8. *Damping:* canoes are frail and unarmed (−20 % to −30 %
   health or attack), and the bonus is worth nothing on dry maps (open
   question 1).
3. **A pit by every hamlet.** Storage pits, the food dropsite and farming
   building, cost half the parent's wood and build −30 % time, so a dispersed
   economy always has a store next to its plots, flocks and cockle beds;
   Pioneer camps and Rock shelters also take food. Basis: §3 (house pits of
   pioneer Mas d'Is, "family units with a degree of self-sufficiency"), §5
   (Mas Neuf cereal pit, Cova de l'Or cereal stores); the cost is a game
   choice *(hypothesis)*. *Damping:* Storage pits are frail (health −30 %)
   until *Round paved granaries* (P3); Hoed plots take one gatherer fewer.
4. **Little flint, carried far.** Champions −25 % flint; Pressure-flaked
   bladelets cut flint costs further; but every unit gathers flint −10 %
   (no close sources). Basis: §5 ("absence of quite close sources" at Peiro
   Signado [22]), §6.

**Team bonus — Shell and obsidian exchange:** allied traders and trade ships
+5 % gain. Basis: §4, §5.

## 8. Heroes

One at a time, trained at the Hamlet in phase 3. No name is invented: two are
archetypes, one is a known burial.

| Hero | Who | Parent | Effect | Basis |
|---|---|---|---|---|
| **Voyage leader** | Archetype: the head of a pioneer voyage that took people, seed and flocks down the coast. No individual is known | `template_unit_hero_infantry_javelineer` | Aura 60 m: canoes +15 % speed. When garrisoned in a Long dugout, that dugout +25 % speed and +25 % health. Pioneer camps built within 60 m −30 % build time | §1, §8 [2][3] |
| **Elder of Sarsa** | The old adult woman whose bones are the earliest dated human remains at Cova de la Sarsa (5558–5390 cal BC), a long-used funerary cave; presented as an elder of the people, not under a name | `template_unit_hero_healer` | Aura 40 m: units heal +1 HP/s. Global while alive: Cave sanctuaries and Rock shelters capture regeneration +50 %; Ritual healers −20 % cost | §9, §10 [23] |
| **Archer of La Draga** | Archetype: the owner of one of the three yew bows of La Draga (5300–5000 BC), which the excavators tie to social standing more than to hunting | `template_unit_hero_infantry_archer` | Aura 50 m: bowmen and Elder bowmen range +10 %, attack repeat time −15 % | §7 [6] |

A burial-based alternative for the Elder of Sarsa is the Cova Bonica
individual CB13 (the only sequenced Cardial genome); its sex is not given in
the dossier, so it is kept as an open option rather than used.

## 9. Wonder

**Gathering Ditches** (`template_structure_wonder`), from the succession of
monumental ditches at Mas d'Is, the concentric Ditch 4 dug c. 5050 BC, which
specialists read as "an element of social aggregation", not defence (§3,
§10). It is an earthwork: two concentric rings of ditch and bank around an
open gathering ground with hearths and pits, so it is wide and low rather than
tall.

- **Cost:** 1500 food, 500 wood, 1000 stone, no flint (parent 1000 wood,
  1500 stone, 1000 metal). Food pays the work parties; stone stands for
  the digging tools and the stones of hearths. Build time as parent.
- **Effects:** as a vanilla wonder (victory condition, population bonus);
  aura in its territory: Hamlets and Pioneer camps +25 % capture points
  (aggregation of the dispersed hamlets); researches *Gathering feasts*.
- **Footprint:** larger than parent and walkable in the centre (the ring is
  the obstruction), *hypothesis* on implementation.

Why not a cave or the Marmotta canoe fleet (the dossier's other candidates,
§10): caves cannot be built, and the canoes are Italian Impressa, an analogy
only. The ditches are Cardial, monumental and collective.

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| Fortress / elite building | **Missing**: no elite building, rank burial or central power (§2) | Champions at the Bowyer's shelter, heroes at the Hamlet; many cheap Centres hold garrisons and arrows instead of one strongpoint |
| Defence towers | **Missing**: no tower attested (§3) | Lookout post for vision; Hamlets keep arrows; Long dugouts as mobile archer platforms along the coast; strong bowmen |
| Stone walls | **Missing**; hurdle palisade only in phase 3 (§3) | Dispersion: losing one hamlet does not lose the game; Rock shelters and camps as fallback sites |
| Cavalry (scout, raid, hunt) | **Missing** (DESIGN) | Herding dog (scout, chaser), Javelin thrower (runner), Long dugout (strategic mobility by sea) |
| Siege | **Missing** (DESIGN) | Axe bearers (crush), capture by infantry |
| Pack-animal land trade | **Weak** (no pack animal, §8) | Trade canoes (+10 % gain, cheap in flint); *Languedoc–Valencia networks* in P3 |
| Granary (farmstead) | **Reshaped** as Storage pits: cheap, small and frail (§3, §5) | *Round paved granaries* (P3) harden them; Pioneer camps and Rock shelters also take food |
| Craft (pottery) | **Split** from the forge: Clay pits | — |

## 11. Common core (Fertile Crescent → Europe)

The core is set in [cores.md](cores.md); these are the Cardial proposals, held to the rule
that the core contains only what every member had by its dossier.

**Proposed for the core (every sibling dossier has it):**

| Item | Cardial | Çatal Höyük | Linear Pottery | Cucuteni–Trypillia | Orkney |
|---|---|---|---|---|---|
| Barley in fields | naked six-row barley (§5) | naked barley (§5) | barley minor (§5.1) | barley, naked barley (§5.1) | barley the attested cereal (§5.2) |
| Sheep | dominant (§5) | domestic from the earliest levels (§5) | yes (§5.2) | sheep/goat (§5.2) | yes, seaweed-eating (§5.1) |
| Cattle | yes (§5) | domestic only from c. 6500 BC, late in its window (§5) | main species (§5.2) | main species (§5.2) | dominant at the Ness (§5.1) |
| Pottery | shell-impressed (§6) | from c. 7000 BC (§6) | the culture's name (§6.2) | painted (§6) | Grooved Ware (§6) |
| Polished stone axe or adze (wood techs, an axe or adze bearer) | §6 | ground-stone axes (§6) | shoe-last adzes, no axe blades (§6.1) | §5.3, §6 | §6 |
| Plant-fibre textile (a clothing/resistance tech) | tools, La Marmotta cloth (§6) | bast cloth (§6, §11) | flax, tools (§6.3) | loom-woven cloth (§11) | cloth impressions (§6) |
| Bow as the basic ranged arm | bows preserved (§7) | probable, from points (§11) | arrowheads, wounds (§7.1) | few arrowheads (§7, §11) | probable (§11) |
| Blade knapping (flint or obsidian) | §6 | obsidian blades (§6) | long blades (§5.3) | blades (§6) | §6 |

Wheat is **not** core: Orkney has only a hint of wheat pollen (§5.2). Goats are
not core (Orkney's faunal lists do not name them); pigs are not core
(Çatal Höyük did not keep them, §5); dogs are probable everywhere but only
hypothesised for Cucuteni–Trypillia and uncertain for Orkney, so a core *Dog*
unit would be a hypothesis. Querns are attested for the Cardial only through
La Marmotta (Italian), so a core quern tech would hold for the Cardial by
analogy only.

**Taken from the core with Cardial differences:** barley plots (here a
Hoed plot with one gatherer fewer, and naked wheat on top); sheep and cattle
(sheep and goats cheaper, cattle dearer and from P2); pottery (here a
building of its own, Clay pits); polished axes (wood techs and the Axe
bearer, whose weapon use is a hypothesis); textile (one resistance tech);
bow (shortened range, a champion and a hero built on it).

**Unique to the Cardial in this selection:** Canoe landing in phase 1,
Fishing canoe, Long dugout carrying livestock, Trade canoe; Pioneer camp from
phase 1 and its upgrade to Hamlet; Rock shelter in neutral territory; Cave sanctuary; Cockle beds; Platform hut on the shore;
the Gathering Ditches; island-obsidian exchange.

**Lacks, compared with siblings:** draught cattle and copper (Cucuteni only);
megaliths and stone houses (Orkney); towers and fortress-like enclosures.

## 12. Anachronism check

Every row of the dossier's §11, checked against this design.

| Dossier item | Status | In the design |
|---|---|---|
| Pottery | present | Clay pits and pottery techs |
| Bow and arrow | present | Yew bowman, Elder bowman, Archer of La Draga |
| Weaving / textile fibre | present (Impressa Italy; tools at La Draga) | one resistance tech; cordage tech |
| Boats | present (Impressa Italy) | three canoes, labelled analogy |
| **Sail** | not attested | **absent**: canoes are paddled; *Lashed twin hulls* adds no sail |
| **Copper / metal** | absent | **absent**: no copper unit, tech or look |
| **Wheel** | absent | **absent**: no cart, no wheeled trader |
| **Plough** | not attested | **absent**: digging sticks and sickles only |
| **Draught animals** | not demonstrated | **absent**: cattle give food only; no traction tech |
| **Horse / riding** | absent | **absent**: no horse, no cavalry |
| **Sling** | unknown | **absent**: no slinger |
| **Writing, coinage, state** | absent | **absent**: no royal or administrative building |
| **Cheese-making vessels** | disputed / later | **absent**: *Goat milk* only adds food; no cheese |
| **Stone architecture** | marginal | only travertine paving (P3) and paved granary floors (*Round paved granaries*, P3); no masonry building |
| **Megaliths** | absent | **absent**: the wonder is an earthwork |

Also kept out: Levantine rock art (not assigned to the Cardial by the
dossier); the cut-marked bones of Fontbrégoua (debated, not war); wool
(experimental only); fortified villages (none); shields and armour (none
reported).

## 13. Hypotheses

1. **Pioneer camp in phase 1 and its upgrade** — the leapfrog colonisation is
   attested (§1, §8); the step from camp to hamlet is a game form.
2. **Livestock carried in Long dugouts** — the package moved by sea (§1, §8),
   so animals crossed somehow; carrying them in dugouts is the simplest
   reading, unattested.
3. **Long dugout as a fighting craft** — no naval fighting is attested; its
   weak attack stands for bows used by those aboard.
4. **The canoes themselves** — all boats are Italian Impressa (La Marmotta);
   Cardial boats are inferred from the coastal spread (§8).
5. **Bowyer's shelter** — no military building is attested; a shed where bows
   are made gives the barracks role a Cardial form.
6. **Axe bearer** — polished axes are tools (§6); their use as weapons is not
   attested for the Cardial. Needed for the building-breaking role.
7. **Champions** — no rank or elite is attested; the La Draga excavators'
   reading of bows as social objects (§7) is the hook for the Elder bowman;
   the Aurochs hunter rests on hunting being minor but present (§5).
8. **Ritual healer** — ritual caves and ochre are attested (§9); healing is a
   game role.
9. **Rock shelter as a building** — caves and shelters were used, not built;
   the building stands for a shelter closed with hurdles. Alternative in
   open question 2.
10. **Cave sanctuary as a building** — same reasoning.
11. **Storage pits and Round paved granaries** — storage pits and cereal
    stores are attested (§3, §5); their low cost and frailty are game
    choices, and the round paved granaries rest only on an older, partly
    speculative museum page (§3 [11]).
12. **Hoed plot with one gatherer fewer** — fits small garden-like
    cultivation and the "significant but variable" role of farming (§5); the
    number is a game choice.
13. **Effects tied to pottery** (storage, cohesion, bottles at sea) — the
    pots are attested (§6), the mechanical links are game abstractions.
14. **Garments** (plant fibre and hide) — tools attested, garments not (§4).
15. **Lookout post** — no tower attested; a vision-only post is the lightest
    possible defence.
16. **Cockle beds** as a map resource — shellfish attested (§5); a gatherable
    bed is a game form, with its own `food.shellfish` subtype.
17. **Muster of hamlets** — segmentary organisation is a specialists' reading
    (§2); the batch-training effect is invented.
18. **Elder of Sarsa as a living leader** — the burial is real; giving her a
    role is an archetype built on it.
19. **Platform hut on any shore** — La Draga is a lakeshore; allowing sea
    shores too is a map convenience.
20. **Starting Fishing canoe** — a gameplay gift, no basis.

## 14. Art notes

**People (all units).** No garment is preserved (§4): plain plant-fibre
(flax, lime bast) tunics and leather or fur wraps, in undyed browns and
greys *(hypothesis)*. Ornaments are the attested part and should carry the
look: perforated *Columbella* shells, discoid *Cardium* beads, bone and shell
bracelets, ringed pendants with incised lines, a *Spondylus* ring for heroes
(§4). Dark hair; light to olive skin (one genome, CB13, light-skin alleles,
dark hair predicted, §4). Red ochre streaks on healers and heroes
*(hypothesis, by analogy with ochre on pots and in burials)*. Reuse:
Woikos' LBK unit bodies with Cardial props and textures (shell ornaments,
no shoe-last adze).

- **Household woman:** boxwood digging stick, coiled basket, elder-wood
  sickle with flint blades.
- **Yew bowman:** short yew self-bow (1.08 m, pointed nocks), arrows with
  transverse trapeze tips.
- **Spear bearer:** wooden pointed shaft or bone-tipped spear, no shield.
- **Javelin thrower:** bundle of plain wooden javelins.
- **Axe bearer:** polished stone axe on a wooden haft.
- **Elder bowman / Archer of La Draga:** the same bow, better finished, more
  ornaments.
- **Aurochs hunter:** bone-tipped spear; an aurochs-hide cape *(hypothesis)*.
- **Ritual healer:** ochre marks, raptor-bone flute.
- **Basket carrier:** large coiled basket on the back, a pot in a cord net.

**Buildings.**
- **Hamlet:** three or four oval post-and-daub huts with reed or thatch roofs
  *(roof hypothesis)*, clay pits used as dumps, a hearth area; no palisade.
- **Pioneer camp:** one oval hut, a beached canoe, a few pits.
- **Oval house:** Peiro Signado's oval plan, partly burnt daub, a house pit.
- **Platform hut:** La Draga: Y-forked oak piles c. 30 cm above the ground,
  split triangular boards, a small gable-roofed hut on one half and an open
  work platform on the other (§3, [8] 3D reconstruction).
- **Hoed plot:** small irregular plots, hoed soil, stakes; emmer early, then
  naked wheat and barley; pea rows in P3.
- **Hurdle fold:** Woikos **pen** reused, with sheep and goats.
- **Rock shelter:** a rock overhang closed by hurdle fences, hearth, dung
  floor.
- **Work camp:** Woikos **work camp** reused, with oak logs, wedges and
  flint pebbles.
- **Clay pits:** shallow pits, drying pots, an open firing heap; cockle shells
  as tools.
- **Canoe landing:** beach with mooring posts and a mushroom-shaped bollard,
  a trunk being hollowed by fire, paddles.
- **Bowyer's shelter:** open lean-to with yew staves and arrow shafts.
- **Knapping workshop:** work floor with cores, bladelets, antler punches,
  a polishing slab for axes.
- **Storage pits:** a few clay-lined pits with wooden or hide lids, globular
  jars and coiled baskets under a light lean-to. With *Round paved
  granaries*: a round stone-paved floor with a light roof; the Woikos granary
  can serve as a stand-in only if it is re-shaped (it is LBK-style).
- **Cave sanctuary:** cave mouth painted with large Macroschematic figures
  (double-Y humans with raised arms), pots with figured motifs, a hearth.
- **Exchange ground:** mats with baskets of shells, obsidian cores, jasper.
- **Lookout post:** a pole platform on a rise.
- **Hurdle palisade:** Woikos **palisade** reused, lighter (hurdles between
  posts).
- **Gathering Ditches:** two concentric ditches and banks around a gathering
  ground (Mas d'Is ditch plan, §14 [29]).
- **Not reusable:** the Woikos LBK longhouse (no longhouse in the Cardial).

**Canoes.** From La Marmotta (analogy): Long dugout = Canoe 1 (oak, 10.4 m,
four transverse ribs, T-shaped wall fittings); Fishing canoe = Canoe 2
(alder, 5.4 m, narrow); Trade canoe = Canoe 3 (8.35 m), loaded with baskets.
Fire-blackened interiors. With *Lashed twin hulls*, two hulls joined by poles.
No sail anywhere.

**Fauna.** Vanilla sheep, goat, pig, cattle, dog (two sizes: mastiff and
wolfhound actors scaled); deer, boar, rabbit for hunting; fish (generic,
tuna). Missing: **aurochs** (hunted, §5; vanilla bull as stand-in) and wild
goat (domestic goat actor as stand-in). New gaia: **Cockle bed** (shell
scatter in shallow water or on the beach).

**Pottery props everywhere:** round-based globular jars and bowls, cylindrical
jars, bottles with necks, bands of cockle-edge impressions; a fired
brown-buff-grey colour *(hypothesis)*; red-ochre traces on some.

## 15. Open questions

1. **Dry maps.** The canoes, Cockle beds and Platform huts need water. On a
   landlocked map the civilisation keeps its Pioneer camps, Rock shelters and
   cheap Storage pits; is that enough? Option: let Long dugouts use lakes and
   rivers; measure land-map win rates in self-play.
2. **Caves as map features.** Instead of buildable Rock shelters and Cave
   sanctuaries, Cardial maps could place Gaia caves that any player captures
   and garrisons. More faithful, but civ content would then depend on map
   content.
3. **How much of La Marmotta to use.** The canoes, textiles and baskets are
   Italian Impressa. The design uses them as analogy; a stricter line would
   drop the twin-hull and basket techs.
4. **Second champion.** The Aurochs hunter rests on little. Keep one champion
   (Elder bowman) and give the melee elite role to upgraded Axe bearers?
5. **Ditch 4 date.** It falls c. 5050 BC, at the very end of the window and
   possibly in an Epicardial context; the wonder could instead be the earlier
   Ditch 5 under the same name.
6. **Snowball of expansion** (section 7): confirm in self-play that more
   Centres at minute 15 does not decide the game.
7. **Phase 2 requirement** counting Pioneer camps and Rock shelters as
   Village structures could make the Town phase too fast; check timing.
8. **Engine.** No mechanic here needs a change to the C++ engine: the camp
   limit that grows by phase is a JavaScript component, and the
   `food.shellfish` subtype is data.

### AI adaptations

Changes needed in the mod's copy of Petra; the civilisation itself is not
shaped to suit the AI.

- **Pioneer camps from phase 1.** Petra builds colonies late, if at all. The
  mod's Petra founds camps along coasts and near resources from phase 1,
  ferries colonists (with livestock) in Long dugouts across water, and
  upgrades camps to Hamlets in phase 2.
- **Rock shelters in neutral territory.** Petra builds inside its own
  territory. The mod's Petra places Rock shelters near pasture and game in
  neutral land, keeps one unit garrisoned so they do not decay before
  *Transhumant herding*, and trains sheep and goats there.
- **Storage pits.** Build them beside every group of Hoed plots and flocks,
  more of them than vanilla farmsteads, and rebuild them after raids.
- **Cockle beds.** Send Household women to the `food.shellfish` subtype,
  which vanilla Petra's gatherer logic does not know.
- **No cavalry.** Scout and chase raiders with Herding dogs and Javelin
  throwers, where vanilla Petra uses cavalry.
