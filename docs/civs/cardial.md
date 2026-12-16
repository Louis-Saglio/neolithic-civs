# Cardial

Design of the Cardial (Impressed-Cardial Ware) civilisation, western
Mediterranean, c. 5600–5000 BC. Civilisation code `card`. Ground: the research
dossier [../research/cardial.md](../research/cardial.md); references such as
"§7" point to its sections. *Hypothesis* marks what the dossier does not attest
(all listed in section 13). Format and roles: [README.md](README.md); shared
parents: [cores.md](cores.md); general rules: [../DESIGN.md](../DESIGN.md).

Numbers are relative to the named vanilla 0 A.D. 0.28 parent template unless an
absolute cost is more natural. Flint is the engine resource `metal`. They are
starting values for a playable version, to be tuned in self-play.

## 1. Identity

The Cardial are **farmers who travel by sea**. They spread a whole farming
package (wheat, barley, pulses, sheep, goats, cattle, pigs, dogs) over 2,500 km
of coast in about 300 years, in leapfrog canoe voyages (§1, §8). In the game,
they are the **expansion civilisation**: cheap, light Hamlets, Pioneer camps
from phase 1, Long dugouts that carry soldiers *and livestock*, a Canoe landing
from the start, cheap Storage pits beside every hamlet, and Rock shelters set
up in neutral land as seasonal herding bases. Their army is archer-first (the
yew bows of La Draga are the earliest of Neolithic Europe, §7) and light:
spear bearers without shields, javelin throwers, axe bearers from the second
phase, and few elite units.

**Strengths:** fast, cheap spread across the map and along the coast; an
efficient dispersed economy (cheap Storage pits wherever the plots are, food
also dropped at camps and rock shelters, shellfish and fish, small flocks
everywhere); naval
mobility for raids and landings; cheap archers; low flint needs.

**Weaknesses:** fragile buildings (no stone architecture, §11); no towers, no
fortress, and walls only as a late hurdle palisade (§3); a weak melee line in
the first phase (no shields or heavy weapons attested, §7); weak land trade
(no pack animals, §8); a short bow; only two champion types. A Cardial player
who turtles loses; one who spreads, raids by sea and fights where the enemy is
not wins. The expansion strength is damped (section 7) so that it does not
snowball.

## 2. Phases

The phases are the growth of a Cardial settlement network inside the window,
not a sequence of cultures.

| Phase | Name | Dates it evokes | Content | Requirement and cost |
|---|---|---|---|---|
| 1 (Village) | **Pioneer landing** | c. 5600–5400 BC: pioneer huts (Peiro Signado's oval house, Mas d'Is houses 1–2), hulled wheat, first flocks (§3, §5, §10) | Hamlet, Pioneer camp (limit 1), Oval house, Storage pits, Hoed plot, Hurdle fold, Rock shelter, Work camp, Clay pits, Canoe landing, Bowyer's shelter, Lookout post; bowmen, spear bearers, javelin throwers, dogs, sheep, goats, Fishing canoes, Long dugouts | start |
| 2 (Town) | **Rooted hamlets** | c. 5500–5250 BC, the Cardial *sensu stricto*: caves as folds, tombs and sanctuaries; obsidian and shell exchange; pressure-flaked blades (§1, §3, §5, §9) | Knapping workshop, Cave sanctuary, Exchange ground; Axe bearer, Ritual healer, Basket carrier, Trade canoe, Cattle; Pioneer camp → Hamlet upgrade; Pioneer camp limit 2 | 500 food, 500 wood; five Village structures, of which Pioneer camps and Rock shelters count (dispersed settlement) |
| 3 (City) | **Lake villages and great ditches** | c. 5300–5000 BC: naked wheat; La Draga's platform huts (5350–4950), Mas d'Is concentric Ditch 4 (c. 5050), Epicardial palisades (§3, §5, §10) | Platform hut, Hurdle palisade, Gathering Ditches (wonder); *Round paved granaries*; champions, heroes; Pioneer camp limit 3 | 500 food, 500 stone, 500 flint (parent: 750 stone, 750 flint): a wood-and-earth culture spends less stone; three Town structures |

Phase 3 is the culture at its height: the largest waterlogged village known
(La Draga, over 10,000 m², §2) and the monumental ditches of village
aggregation at Mas d'Is (§3).

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Hamlet | 1 | the civic centre |
| Household woman | 4 | |
| Yew bowman | 2 | |
| Spear bearer | 2 | |
| Herding dog | 1 | in place of vanilla's starting cavalry scout (dogs at every well-sampled site, §5) |
| Goat | 4 | on random maps, in place of the chickens of 0 A.D.'s maps, as every civilisation of the mod starts with its own animals (chickens are not of the period); sheep and goats are the first flocks (§5). Four Goats give the milk and the food on the hoof of Linear Pottery's two starting Cows |
| Fishing canoe | 1 | on maps with water 2 m deep within 80 m of the Hamlet, afloat at the nearest such water (*hypothesis*: a gameplay gift that marks the identity from minute one, open question 1) |
| Cockle bed | up to 4 | Gaia shellfish beds in the shallows within 100 m of the Hamlet, where the shore is that close (open question 8); only Household women gather them |

## 4. Buildings

18 buildable structures (palisade pieces and gate counted once). Footprints
are those of the Cardial models (section 14): the plots, pits, Clay pits and
Knapping workshop are smaller than the other civilisations' buildings of the
same role.

| # | Name | Role and vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| 1 | **Hamlet** | Centre; `template_structure_civic_civil_centre` | 1 | Household woman, Yew bowman, Spear bearer; heroes (P3); phases, household and clothing techs | Cost 250 wood, 100 stone, 100 flint (parent 300/300/250); build time 400 s (−20 %, bonus 1); health −25 %; territory radius −15 %; default arrows 5 (−1); garrison 15 (parent 20). A cluster of oval huts around pits and a hearth area, no central great house | §3 (small, scattered hamlets 0.5–3 km apart, "family units", no demarcation) |
| 2 | **Pioneer camp** | Centre (colony); `template_structure_civic_civil_centre_military_colony` | 1 | Household woman, Yew bowman; upgrades into a Hamlet from P2 (150 stone, 100 flint, 120 s) | 150 wood, 100 food, no stone or flint (parent 200 wood, 200 stone, 150 flint); build time 240 s (−20 %); health −40 %; no arrows; garrison 5; population +5 (a single hut, parent 20); at least 80 m from a Centre (parent 120); limit 1 / 2 / 3 by phase (`PhaseLimit`, a JavaScript component: vanilla limits change only with owned entities, not with technologies); counts as a Village structure; dropsite for every resource. A single oval hut with daub, clay pits and a beached canoe | §1, §8 (leapfrog pioneer colonisation [2][3]); §3 (Peiro Signado "pioneer hut") |
| 3 | **Oval house** | Housing; `template_structure_civic_house` | 1 | Household woman (after *Family farms*) | +5 population, 75 wood as parent; health −10 % | §3 (oval post-and-daub house at Peiro Signado; "family units with a degree of self-sufficiency", house pits at Mas d'Is) |
| 4 | **Platform hut** | Housing + wood dropsite; `template_structure_civic_house` | 3 | the Oval house's techs | +5 population; 100 wood; placement `land-shore` (also on a lake or sea edge, as vanilla walls); wood dropsite; health +10 % | §3 (La Draga: oak Y-piles, split boards, 22 m² platform, hut of c. 3 m with 3.3 m of open work space) |
| 5 | **Work camp** | Wood, stone and flint dropsite; `template_structure_economic_storehouse` | 1 | wood, stone and flint gathering techs | 80 wood (−20) | form *hypothesis*; materials §5 |
| 6 | **Hoed plot** | Crops; `template_structure_resource_field` | 1 | — | A garden plot for one worker (parent five), 24 × 24 m with a 20 × 20 m obstruction: about 400 m² of ground per worker, the smallest of the mod (Linear Pottery and Trypillia about 480); cost 32 wood and build time 16 s, 20 % below the other civilisations' fields. Emmer and einkorn first, naked wheat and six-row barley later, peas and lentils | §5 (hulled wheats at the Impressa sites, then naked wheat and naked barley; pulses; digging sticks and sickles, no plough) |
| 7 | **Hurdle fold** | Livestock; `template_structure_resource_corral` | 1 | Sheep, Goat, Cattle (P2), Herding dog; herding techs | As parent; no garrison trickle (sheltering is not a farm). Each fold allows 2 more Cattle | §5 (sheep and goats first, then cattle and pigs) |
| 8 | **Rock shelter** | Seasonal herding base; `template_structure_resource_corral` | 1 | Sheep, Goat | Buildable in own **or neutral** territory; does not root territory, so in neutral land it decays to Gaia like a vanilla outpost unless a unit is garrisoned; +3 population; food dropsite; garrison 5 (support, infantry, animals); 100 wood, 50 stone; counts as a Village structure. A rock overhang closed by hurdles, with a hearth | §3 (caves and rock-shelters as dwellings, sheepfolds, seasonal herding or hunting places with villages at the centre of the territory [15][16]) |
| 9 | **Clay pits** | Craft (pottery); `template_structure_economic_storehouse` without its dropsite | 1 | pottery techs | 100 wood; Village class. Open pits, a drying area and an open-firing hearth | §3 (clay-extraction pits reused as dumps, Peiro Signado); §6 (hand-built shell-impressed pottery) |
| 10 | **Canoe landing** | Water; `template_structure_military_dock` | 1 | Fishing canoe, Long dugout; Trade canoe (P2); canoe techs | 150 wood (−50); health −30 %; food and wood dropsite. A beach with mooring posts and canoes being hollowed | §8 (dugouts, burnt-hollowed and adzed; mooring bollard): Italian Impressa finds used as analogy; §3 (canoes tied beside houses at La Marmotta, analogy) |
| 11 | **Bowyer's shelter** | Military training; `template_structure_military_barracks` | 1 | Yew bowman, Spear bearer, Javelin thrower; Axe bearer (P2); Elder bowman and Aurochs hunter (P3, after *Bows of standing*); bow and rank techs | 200 wood, no stone (parent 200 wood, 100 stone); health −30 %. An open shed with yew staves drying | weapons §7; the building itself *hypothesis* |
| 12 | **Knapping workshop** | Craft; `template_structure_military_forge` | 2 | weapon techs | 150 wood (−50). A work floor of blades and cores, antler punches, a polishing slab | §6 (pressure bladelets, antler indirect percussion, polished axes and adzes) |
| 13 | **Storage pits** | Food dropsite + farming techs; `template_structure_economic_farmstead` | 1 | farming techs | 50 wood (parent 100); build time −30 %; health −30 %. A few clay-lined pits with lids, storage jars and coiled baskets under a lean-to | §3 (house pits at pioneer Mas d'Is, c. 5620–5481 BC); §5 (a pit with a very large cereal deposit at Mas Neuf; roasted cereal stores at Cova de l'Or; round paved granaries at La Draga [11], an older museum page partly speculative); cost and frailty *hypothesis* |
| 14 | **Cave sanctuary** | Worship; `template_structure_civic_temple` | 2 | Ritual healer; rite techs | 150 stone, 100 wood (parent 300 stone); health +20 %; capture points +50 %; heals garrisoned units as parent. A cave mouth with painted large human figures, a hearth and pots | §9 (Cova de l'Or and Sarsa as ritual places; Macroschematic art; burials) |
| 15 | **Exchange ground** | Exchange; `template_structure_economic_market` | 2 | Basket carrier, Trade canoe techs; barter; exchange techs | 250 wood (parent 300). An open beach-side ground with mats, baskets of shells and obsidian | §5 (obsidian from Palmarola, Lipari, Sardinia; shells; jasper); form *hypothesis* |
| 16 | **Lookout post** | Defence (vision only); `template_structure_defensive_outpost` | 1 | — | As parent: vision, no arrows, garrison 1, decays outside own territory | *hypothesis*; no tower attested (§3) |
| 17 | **Hurdle palisade** and gate | Defence; 0 A.D.'s palisade pieces (`structures/palisades_*`) | 3 | — | Health 1080 (long), 720 and 360 (medium, short), posts 1260, gate 900 (+40 % with *Lime-bast cordage*): timber, which blades cut, and the defence meant to be attacked; the only wall; its posts have no arrows; no tower, no stone wall | §3 (Epicardial palisades at Mas d'Is) |
| 18 | **Gathering Ditches** | Wonder; `template_structure_wonder` | 3 | *Gathering feasts* | See section 9 | §3, §10 (Mas d'Is concentric ditches) |

**Materials** (values and fire: [cores.md](cores.md#materials-and-fire)).
The huts (Hamlet, Pioneer camp, Oval house, Platform hut) and the reed-shaded
Work camp, Bowyer's shelter, Knapping workshop and Exchange ground are
wattle and daub or reed, which burns fast; the Hurdle fold, the Hurdle
palisade, the Lookout post and the Canoe landing are timber; the Storage
pits, the Clay pits and the Gathering Ditches are earth; the Cave sanctuary
and the Rock shelter are stone.

**Upgrade path.** Pioneer camp → Hamlet (P2) is the Cardial way to get more
Centres: a landing that took root. The camp keeps its place and its garrison;
its limit counts only the camps still standing.

## 5. Units

| # | Name | Role and vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|---|
| 1 | **Household woman** | Support worker; `template_unit_support_female_citizen` | — (digging stick, sickle) | 1 | Hamlet, Pioneer camp, Oval house (after *Family farms*) | Fruit gather +20 %; gathers *Cockle beds* (a shore food supply with its own subtype, `food.shellfish`, so fruit bonuses do not apply to it; her rate is vanilla's fruit rate, 1); otherwise as parent | §5 (wild fruit can outnumber crops at early sites; cockles over 80 % of molluscs at Cabecicos Negros) |
| 2 | **Herding dog** | Scout and guard dog; the herd dog of the cores (`template_core_herd_dog`) | bite | 1 | Hurdle fold | The scout that replaces cavalry; a bite that holds; goes for dogs first. | §5 (dogs at every site; two sizes at La Marmotta, analogy) |
| 2b | **Pack dog** | Hunting and raiding dog; the pack dog of the cores (`template_core_pack_dog`) | bite | 2 | Hurdle fold | As the core: 50 food, health 40, fast, a bite that holds; at most 12 | §5 (dogs of two sizes at La Marmotta); hunting and raiding use, *hypothesis* |
| 3 | **Ritual healer** | Healer; the healer of the cores (`template_core_support_healer`: 100 food, 20 stone, heal rate −10 %) | — | 2 | Cave sanctuary | Men and women; red-ochre marks | §9 (ochre with burials, raptor-bone "flutes", ritual caves); healing role *hypothesis* |
| 4 | **Basket carrier** | Land trader; `template_unit_support_trader` | — | 2 | Exchange ground | Cost −25 % (75 food, 60 flint); gain −20 %; walk −5 %; carries a load on the back | §8 (no pack animal or wheel; people carrying loads, *hypothesis*) |
| 5 | **Yew bowman** | Ranged soldier; the bowman of the cores (`template_core_infantry_bowman`) | short yew self-bow, arrows with geometric flint, bone or boxwood tips | 1 | Hamlet, Pioneer camp, Bowyer's shelter | Range −10 % (a 1.08 m bow, "very small" against other Neolithic bows); walk +5 % | §7 (La Draga bows; trapezoidal arrowheads at Peiro Signado) |
| 6 | **Spear bearer** | Spearman; the spearman of the cores (`template_core_infantry_spear`) | wooden pointed shaft or bone-tipped spear | 1 | Hamlet, Bowyer's shelter | No shield is reported: walk speed +5 %; otherwise as the core (the best basic melee fighter; hunts). | §7 (wooden pointed shafts and bone spears; no shield reported) |
| 7 | **Javelin thrower** | Skirmisher soldier; the dart thrower of the cores (`template_core_infantry_dart`: 50 food, 40 wood, 15 flint, health 45, fast) | wooden javelins | 1 | Bowyer's shelter | The fast raider | §7 (wooden javelins at La Draga [10]) |
| 8 | **Axe bearer** | Melee soldier; the axe-man of the cores (`template_core_infantry_axe`) | polished stone axe | 2 | Bowyer's shelter | As the core: fells trees and builds the Hurdle palisade and the Lookout, no other work. | axes and adzes §6; use as a weapon *hypothesis* |
| 9 | **Elder bowman** | Champion, ranged; the champion archer of the cores (`template_core_champion_archer`) | finely made yew bow | 3 | Bowyer's shelter (after *Bows of standing*) | Range −10 %; pierce +10 %; flint 60 (core 80); the core's dagger for melee. | §7 (excavators read the La Draga bows as carrying "social values"); elite status *hypothesis* |
| 10 | **Aurochs hunter** | Champion, melee; the champion spearman of the cores (`template_core_champion_spear`) | bone-tipped spear | 3 | Bowyer's shelter (after *Bows of standing*) | Walk +10 %; flint 52 (core 70). Does not hunt: champions do not work. | §5 (aurochs, boar, red deer hunted); §7 (bone spears); elite status *hypothesis* |
| 11 | **Voyage leader** | Hero; `template_unit_hero_infantry_javelineer` | javelins | 3 | Hamlet | See section 8 | §1, §8 (archetype) |
| 12 | **Elder of Sarsa** | Hero; `template_unit_hero_healer` | — | 3 | Hamlet | See section 8 | §9, §10 (a known burial) |
| 13 | **Archer of La Draga** | Hero; `template_unit_hero_infantry_archer` | yew bow | 3 | Hamlet | See section 8 | §7 (archetype) |
| 14 | **Fishing canoe** | Fishing boat; `template_unit_ship_fishing` | — | 1 | Canoe landing | 40 wood (−10); health −20 %; gathering as parent | §8 (Canoe 2, alder, 5.4 m, "probably for fishing", Italian analogy); §5 (fish) |
| 15 | **Long dugout** | Transport; `template_unit_ship_warship_scout` | bows of those aboard | 1 | Canoe landing | Garrison 8 (parent 10) and its list takes **domestic animals**; ranged attack −30 %; health −20 %; 40 food, 40 wood (−20 %); walk −10 % (paddled) | §8 (Canoe 1, oak, 10.43 m with transverse reinforcements, Italian analogy); §1 (the farming package moved by sea [2][3]); livestock aboard *hypothesis* |
| 16 | **Trade canoe** | Sea trader; `template_unit_ship_merchant` | — | 2 | Canoe landing | 60 wood, 50 flint (parent 100 flint); trade gain +10 % | §5 (island obsidian; Gargano flint; inference that it came by canoe) |
| 17 | **Goat** | Kept animal; the cow of the cores (`template_core_cow`) at half size | — | 1 | Hurdle fold, Rock shelter | 75 food; born carrying 75 food, grows to 150 in 10 minutes; milk 1 food per 5 s wherever it stands; the herd limit is one head per 2.5 population, at least 4 (twice Linear Pottery's cows per head: the milk per person is the same); the carcass rots while nobody butchers it | §5 (sheep and goats dominant; goat-milk residues in Cova de l'Or pots, via [27]) |
| 18 | **Sheep** | Slaughter animal; the pig of the cores (`template_core_pig`) | — | 1 | Hurdle fold, Rock shelter | 54 food (−10 %), 30 s, 150 meat at once; the carcass rots | §5 (sheep and goats dominant) |
| 19 | **Cattle** | Kept animal; the cow of the cores | — | 2 | Hurdle fold | 165 food (+10 %); the core cow's growth (150 → 300) and milk (2 food per 5 s); a limit of its own beside the goats: 2, +2 per Hurdle fold | §5 (then cattle and pigs, less cattle at Cova de l'Or) |

No slinger (sling: no evidence, §11), no cavalry, no siege engine, no fire or
ram ship, no stone-thrower. **Pigs** are attested (§5) but left out: a second
slaughter animal beside the Sheep would add a button and nothing to play; the
Sheep is the slaughter animal of a people whose flocks are mostly sheep and
goats.

**Counters.** As in every civilisation of the mod ([cores.md](cores.md)):
the Spear bearer (guard) beats Javelin throwers and dogs, the Axe bearer (the
line) beats the Spear bearer, archers beat the line. The Javelin thrower is
the Cardial `Runner`.

## 6. Technologies

Costs are absolute; effects are relative to the unit or building as defined
above. Gathering technologies are chains: a later tier requires the earlier
one and takes its button. Every building shows at most ten research buttons,
the number 0 A.D.'s panel draws (`tools/check_assets.py` checks it). A pair
(⇄) is an exclusive choice: researching one side removes the other.

**Gathering and payback.** Each gathering technology is priced to pay back
in about 3 to 5 minutes with the gatherers a Cardial village typically has
on that resource in that phase (Petra's games: Phase 1 about 10 on wood, 8
on grain, 3 to 4 on fruit and on flint; Phase 2 about 18 on grain, 13 on
wood, 7 on flint, 4 on stone; Phase 3 about 16 on grain, 14 on wood, 12 on
flint, 8 on stone), so that the main resource's comes first. The gain is
that of the gather cycle, not of the rate alone: a Household woman carrying
15 (with *Coiled baskets*) walks 9 m/s to a dropsite 20 m away (25 m from
the plots, 15 m at the mines), so +25 % on the rate gives about +20 % of
wood brought home. Stone has no Phase 1 technology: one or two workers
mine it then, and a technology priced for their gain would cost 25
resources.

### Hamlet

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Rooted hamlets** (phase 2) | 1→2 | 500 food, 500 wood | Town phase; Pioneer camp limit 2; Pioneer camp → Hamlet upgrade | §2 |
| **Lake villages and great ditches** (phase 3) | 2→3 | 500 food, 500 stone, 500 flint | City phase; Pioneer camp limit 3 | §2 |
| **Family farms** | 1 | 150 food, 100 wood | Oval houses train Household women (pattern of vanilla `unlock_females_house`) | §3 (self-sufficient family units) |
| **Wild harvest** | 1 | 100 wood | Household women fruit gather +25 % (cornel, hazelnut, acorn, wild grape); payback 3.6 min with 3 on fruit | §5 |
| **Woven garments** | 2 | 200 food, 100 wood | Warriors (soldiers, champions, heroes) +1 hack and +1 pierce resistance: the plant-fibre cloth of the core | §4, §6 (spindles, loom weights, needles; garments not preserved, *hypothesis*) |
| **Thick hide clothing** | 3 | 300 food, 200 wood | Warriors +1 hack, +1 pierce, +1 crush resistance (requires *Woven garments*) | §4 (leather or fur *hypothesis*; bone awls and needles attested) |

### Oval house and Platform hut

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Burnt-daub walls** | 1 | 100 wood | Hamlets, Pioneer camps, Oval houses and Platform huts +5 fire resistance (an empty hut lets 59 % of the fire through) | §3 (partly burnt daub at Peiro Signado) |
| **House pits** | 2 | 200 wood, 50 stone | Oval houses and Platform huts +20 % population (5 → 6): with 20 houses, 20 population, the worth of four houses that take no ground | §3, §5 (house pits at Mas d'Is; cereal pit at Mas Neuf) |
| **Travertine paving** | 3 | 100 wood, 150 stone | The same huts +5 fire resistance more, and each person inside adds 7 instead of 5 (requires *Burnt-daub walls*) | §3 (La Draga phase II paving of travertine blocks, numerous hearths) |

### Work camp

| Tech | Phase | Cost | Effect | Payback | Basis |
|---|---|---|---|---|---|
| **Stone wedges** | 1 | 150 food, 100 wood | Wood gather +25 % | 3.6 min (10 on wood) | §3, §6 (boards split with stone wedges) |
| **Polished axes and adzes** | 2 | 200 wood, 100 stone | Wood gather +20 % (after *Stone wedges*) | 3.6 min (13) | §6 (polished axes and adzes, use-wear confirmed) |
| **Elbow adze hafts** | 3 | 250 wood, 100 flint | Wood gather +15 % (after *Polished axes and adzes*) | 4.7 min (14) | §6 (10 elbow-shaped adze handles at La Draga) |
| **Beach-pebble flint** | 1 | 50 food, 25 wood | Flint gather +25 % | 5.3 min (3.5 on flint) | §5 (small littoral pebbles at Peiro Signado) |
| **Antler punches** | 2 | 75 food, 50 wood | Flint gather +20 % (after *Beach-pebble flint*) | 4.5 min (7) | §6 (antler indirect-percussion tools at La Draga) |
| **Pressure-flaked bladelets** | 3 | 100 food, 100 wood | Flint gather +15 % (after *Antler punches*) | 4.9 min (12) | §6 (standardised 10 ± 2 mm bladelets, 85 % of the Peiro Signado blanks) |
| **Hammerstones** | 2 | 50 food, 25 wood | Stone gather +20 % | 5.3 min (4 on stone) | §6 (hammerstones and polishers at La Marmotta, analogy) |
| **Hard-rock quarrying** | 3 | 100 food, 50 wood | Stone gather +20 % (after *Hammerstones*) | 4.5 min (8) | §5 (Alpine hard rock for axes at La Marmotta, analogy) |
| **Coiled baskets** | 1 | 100 food, 100 wood | Workers +5 capacity for every resource | 3.2 min (24 gatherers) | §6 (43 coiled-basket fragments at La Marmotta, analogy) |
| **Lime-bast cordage** | 3 | 150 wood, 50 flint | Hurdle palisades, their posts and gates +40 % health (long piece 1080 → 1512) | — | §3, §6 (platform piles tied with ropes or lianas; lime-bast and liana cords at La Draga) |

### Storage pits

| Tech | Phase | Cost | Effect | Payback | Basis |
|---|---|---|---|---|---|
| **Boxwood digging sticks** | 1 | 100 food, 50 wood | Grain gather +20 % | 4.5 min (8 on grain) | §5, §6 (digging sticks the commonest wooden tool at La Draga) |
| **Composite sickles** | 2 | 200 wood, 100 flint | Grain gather +20 % (after *Boxwood digging sticks*) | 3.6 min (18) | §5, §6 (flint blades in elder or boxwood hafts; 34 oblique sickle blades at Peiro Signado) |
| **Naked wheat** ⇄ | 3 | 250 food, 150 wood | Grain gather +20 % (after *Composite sickles*) | 4.8 min (16) | §5 (shift to naked wheat, earliest grain 5304–5066 cal BC) |
| ⇄ **Six-row naked barley** | 3 | 200 food, 100 wood | Grain gather +10 %; Hoed plots −25 % wood cost and build time (after *Composite sickles*) | 7.1 min on the rate alone; 8 wood and 4 s saved on each plot | §5 (naked six-row barley as a staple, 5227–5041 cal BC) |
| **Round paved granaries** | 3 | 200 food, 100 wood | Household women −25 % training time | — | §3, §5 (round paved granaries in La Draga's storage zone [11], an older museum page partly speculative) |

The staple of the last phase is a choice: the higher yield of naked wheat,
or the hardier barley on plots that are cheaper and quicker to lay out again
after a raid.

### Hurdle fold

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Sheep and goat flocks** | 1 | 100 food, 50 wood | Sheep and Goats train −25 % time | §5 |
| **Goat milk** | 2 | 150 food, 100 wood | Kept animals milk +25 % (Goats 1 → 1.25 food per 5 s, Cattle 2 → 2.5): the first dairy technology of the cores, in proportion to the goat; payback 5.6 min with 15 Goats, 4.2 with 20 | §5 (goat-milk residues reported in Cova de l'Or pots, via [27]) |
| **Large and small dogs** | 2 | 150 food | Herding dogs and Pack dogs +20 % health and attack | §5 (two sizes of dog at La Marmotta, analogy) |
| **Transhumant herding** | 3 | 250 food, 150 wood | Herd limit one Goat per 2 population instead of 2.5 (+25 %) | §3, §5 (herding from household scale to transhumance [31]; seasonal herding shelters [15]) |

### Rock shelter

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Collective burial** | 2 | 100 food, 100 stone | Rock shelters heal garrisoned units 2 HP/s more (1 → 3) | §9 (collective inhumation at Cova Bonica); the link to healing *hypothesis* |

### Clay pits

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Storage pots** ⇄ | 1 | 50 food, 50 wood | Household women +5 food carry capacity; payback 4.5 min with 8 on grain and 3 on fruit | §6 (cylindrical jars, globular pots); the storage link *hypothesis* |
| ⇄ **Cockle-edge impressions** | 1 | 150 food, 100 wood | Hamlets and Pioneer camps territory influence +10 % (+21 % of ground) | §6, §13 (shell-impressed style shared across the horizon); cohesion effect *hypothesis* |
| **Necked bottles** | 2 | 150 wood, 50 stone | Units garrisoned in Long dugouts heal 1 HP/s | §6 (globular bottles with necks); use at sea *hypothesis* |

Pottery for stores or pottery as the mark of the horizon: the first carries
more food home, the second holds more ground for the plots.

### Cave sanctuary

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Red ochre** ⇄ | 2 | 150 food, 50 stone | Ritual healers heal rate +25 % | §4, §9 (ochre on pots and in burial layers) |
| ⇄ **Figured pots** | 2 | 150 food, 50 stone | Healers range +25 %; Cave sanctuary garrison heal rate +50 % | §6, §9 (human figures with raised arms on pots of Cova de l'Or and Sarsa) |
| **Raptor-bone flutes** | 2 | 200 food, 100 wood | Hamlets garrison +5 (15 → 20): more people to shoot from it and to fight a fire | §6, §9 (raptor-ulna tubes read as instruments); the call *hypothesis* |
| **Macroschematic paintings** | 3 | 200 food, 150 stone | Rock shelters no longer decay outside own territory | §9 (Macroschematic art tied to the pioneer farmers' territory [16]) |
| **Exotic ornaments** | 3 | 200 food, 200 flint | Heroes and champions health +10 % | §4, §9 ("extraordinary amount" of non-local ornaments at Or and Sarsa) |

### Bowyer's shelter

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Trapeze arrowheads** ⇄ | 1 | 100 food, 100 wood | Archers (Yew bowmen, Elder bowmen, the Archer of La Draga) +20 % pierce | §7 (transverse trapezes; 37 % with impact traces) |
| ⇄ **Bone and boxwood points** | 1 | 100 food, 100 wood | Yew bowmen −25 % training time | §7 (arrows tipped with boxwood, dogwood, bone) |
| **Yew staves** | 2 | 200 wood, 50 flint | Archers range +8 % (partly recovers the short bow's range) | §5, §7 (yew for bows) |
| **Muster of hamlets** | 2 | 200 food, 100 wood | Basic soldiers −15 % training time | *hypothesis* (segmentary society; men from several hamlets) |
| **Bows of standing** | 3 | 400 food, 200 wood, 200 flint | Unlocks Elder bowman and Aurochs hunter | §7 (bows with "social values") |
| **Upland hunters** | 2 | 600 food, 400 flint | Yew bowmen trained at the Advanced rank | §5 (rabbits, deer, roe deer, boar at Cova de l'Or; 37 % of the Peiro Signado trapezes with impact traces) |
| **Yew bows of La Draga** | 3 | 1000 food, 600 flint | Yew bowmen trained at the Elite rank (requires the above, takes its button) | §7 (the three yew bows, read as social objects) |
| **Boar hunts** | 2 | 600 food, 400 flint | Spear bearers trained at the Advanced rank | §5 (wild boar hunted), §7 (bone spears) |
| **Aurochs hunts** | 3 | 1000 food, 600 flint | Spear bearers trained at the Elite rank (requires the above) | §5 (aurochs hunted at La Draga and Cova de l'Or) |
| **Javelins of La Draga** | 2 | 600 food, 400 flint | Javelin throwers trained at the Advanced rank | §7 (wooden javelins and arrow shafts at La Draga [10]) |
| **Crews of the long dugouts** | 3 | 1000 food, 600 flint | Javelin throwers trained at the Elite rank (requires the above) | §1, §8 (the voyages); raiding from canoes is *hypothesis*: §7 says nothing either way |
| **Alpine axe rock** | 2 | 600 food, 400 stone | Axe bearers trained at the Advanced rank | §5 (Alpine hard rock for polished axes at La Marmotta, analogy) |
| **Canoe builders** | 3 | 1000 food, 600 stone | Axe bearers trained at the Elite rank (requires the above) | §6 (polished axes and adzes made the La Marmotta canoes) |

The arrow tips are a choice: flint trapezes hit harder; bone and boxwood
points, made from what is at hand, put more bowmen in the field. The last
eight are the rank technologies of every civilisation of the mod (prices,
rank effects and mechanism: [cores.md](cores.md#rank-technologies)), one
chain per citizen soldier, at the building where the soldiers are made;
that the training was organised is a *hypothesis*. Bows, spears and
javelins cost flint, axes stone. The panel shows eight buttons.

### Knapping workshop

One line per weapon: a player who trains one kind of soldier keeps
improving it.

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Bone-tipped spears** | 2 | 150 food, 100 wood | Spear bearers and Aurochs hunters attack +15 % | §7 (bone spears) |
| **Obsidian edges** | 3 | 200 food, 250 flint | Spear bearers and Aurochs hunters attack +15 % (after *Bone-tipped spears*) | §5 (Tyrrhenian obsidian at Peiro Signado, island obsidian in the French Impressa) |
| **Wooden javelins** | 2 | 150 food, 100 wood | Javelin throwers range +10 % (30 → 33 m) | §7 |
| **Polished axe heads** | 2 | 150 wood, 150 stone | Axe bearers hack +20 % | §6 |
| **Jasper and crystal points** | 3 | 300 food, 250 flint | Archers pierce +15 % | §5, §6 (jasper and rock-crystal bladelets at Cova Bonica) |

### Canoe landing

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Hollowing by fire** | 1 | 100 wood | Canoes train −20 % time | §8 (hulls hollowed by burning, then adzed) |
| **Cockle beds** | 1 | 100 food | Household women shellfish gather +25 % | §5 (cockles and *Glycymeris*) |
| **Paddles and steering oars** ⇄ | 2 | 100 food, 100 wood | Canoes walk +15 % | §8 (oak paddles at La Draga; possible oars or rudders at La Marmotta) |
| ⇄ **Lashed twin hulls** | 2 | 200 wood, 50 flint | Long dugouts and Trade canoes health +30 %, walk −10 %; Long dugouts garrison +4 | §8 (T-shaped fittings read by the authors as a stabiliser or double hull; *their hypothesis*, no sail) |
| **Transverse reinforcements** | 2 | 200 wood | Canoes health +25 % | §8 (ribs left in the trunk in Canoes 1, 3, 5) |
| **Leapfrog voyaging** | 2 | 200 food, 200 wood | Pioneer camps build −30 % time; Long dugouts garrison +2 | §8 (300 km per generation in coastal hops [3]) |
| **Fishing from canoes** | 2 | 200 food, 150 wood | Fishing canoes gather +20 % | §5 (fish; gear not reported, *hypothesis* on how) |

Light paddled hulls or lashed twin hulls: speed, or a sturdier, larger and
slower craft.

### Exchange ground

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Shell-bead exchange** | 2 | 200 food, 100 wood | Barter: buy prices −5 %, sell prices +5 % | §4 (*Columbella*, *Cardium* discs, *Spondylus*) |
| **Island obsidian** ⇄ | 2 | 200 food, 200 wood | Trade canoes gain +20 % | §5 (Palmarola, Lipari, Sardinia) |
| ⇄ **Languedoc–Valencia networks** | 2 | 200 food, 200 wood | Basket carriers gain +25 % (removes the land penalty) | §4 (genomic networks between Languedoc and Valencia [14]) |

### Gathering Ditches (wonder)

| Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| **Gathering feasts** | 3 | 500 food, 300 wood | Population cap +10 % | §3 (ditches as "an element of social aggregation") |

**Total: 66 technologies** (6 at the Hamlet with the two phases, 3, 10, 5,
4, 1, 3, 5, 13, 5, 7, 3, 1), twelve of them in six pairs, and one civilisation
bonus researched at the start (*Little flint, carried far*, section 7).
Panels: Bowyer's shelter 8 buttons, Canoe landing 6, Work camp 5, the others
fewer.

## 7. Civilisation bonuses

1. **Leapfrog colonists.** Pioneer camps from phase 1 (vanilla colonies come
   later and for two civilisations only); Hamlets and Pioneer camps build
   −20 % time. Basis: §1, §8 (maritime pioneer colonisation, 5 km a year
   against 1 km by land [2][3]). *Damping:* camp limit 1/2/3; no arrows;
   health −40 %; a small territory; a camp must be upgraded with stone and
   flint (P2) to become a Hamlet, and the Hamlet itself is weaker and holds
   less land than a vanilla Centre. Expansion therefore buys territory, not
   strength, and every new site is a target. To be measured in self-play (how
   often the civilisation with the most Centres at minute 15 wins).
2. **People of the shore.** Canoes are cheaper than their parents (about
   −20 %, set in section 5), and the Canoe landing is available from phase 1
   at −50 wood; Long dugouts carry domestic animals; Household women gather
   Cockle beds. Basis: §5, §8. *Damping:*
   canoes are frail and lightly armed (−20 % to −30 % health or attack), and
   the bonus is worth nothing on dry maps (open question 1).
3. **A pit by every hamlet.** Storage pits, the food dropsite and farming
   building, cost half the parent's wood and build −30 % time, so a dispersed
   economy always has a store next to its plots and flocks; Pioneer camps and
   Rock shelters also take food. Basis: §3 (house pits of pioneer Mas d'Is,
   "family units with a degree of self-sufficiency"), §5 (Mas Neuf cereal pit,
   Cova de l'Or cereal stores); the cost is a game choice *(hypothesis)*.
   *Damping:* Storage pits are frail (health −30 %).
4. **Little flint, carried far.** Champions −25 % flint; but every unit gathers flint −10 %
   (no close sources; the technology `card_little_flint`, researched at the
   start). Basis: §5 ("absence of quite close sources" at Peiro Signado [22]),
   §6.

**Team bonus — Shell and obsidian exchange:** allied traders and trade ships
+5 % gain. Basis: §4, §5.

## 8. Heroes

One at a time, trained at the Hamlet in phase 3. No name is invented: two are
archetypes, one is a known burial.

| Hero | Who | Parent | Effect | Basis |
|---|---|---|---|---|
| **Voyage leader** | Archetype: the head of a pioneer voyage that took people, seed and flocks down the coast. No individual is known | `template_unit_hero_infantry_javelineer` | Aura 60 m: own ships +15 % speed. When garrisoned in a Long dugout, that dugout +25 % speed and +25 % health | §1, §8 [2][3] |
| **Elder of Sarsa** | The old adult woman whose bones are the earliest dated human remains at Cova de la Sarsa (5558–5390 cal BC), a long-used funerary cave; presented as an elder of the people, not under a name | `template_unit_hero_healer` | Aura 40 m: units heal +1 HP/s. Global while alive: Cave sanctuaries and Rock shelters capture regeneration +50 %; Ritual healers −20 % cost | §9, §10 [23] |
| **Archer of La Draga** | Archetype: the owner of one of the three yew bows of La Draga (5300–5000 BC), which the excavators tie to social standing more than to hunting | `template_unit_hero_infantry_archer` | Aura 50 m: archers range +10 %, attack repeat time −15 % | §7 [6] |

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
  1500 stone, 1000 flint). Food pays the work parties; stone stands for
  the digging tools and the stones of hearths. Build time as parent.
- **Effects:** as a vanilla wonder (victory condition); aura on the whole
  map while it stands: Hamlets and Pioneer camps +25 % capture points
  (aggregation of the dispersed hamlets); researches *Gathering feasts*.
- **Footprint:** a circle of 20 m radius round the two rings of ditch and
  bank (section 14); the obstruction is a square of 34 m, so the gathering
  ground inside cannot be walked (open question 9).

Why not a cave or the Marmotta canoe fleet (the dossier's other candidates,
§10): caves cannot be built, and the canoes are Italian Impressa, an analogy
only. The ditches are Cardial, monumental and collective.

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| Fortress / elite building | **Missing**: no elite building, rank burial or central power (§2) | Champions at the Bowyer's shelter, heroes at the Hamlet; many cheap Centres hold garrisons and arrows instead of one strongpoint |
| Defence towers | **Missing**: no tower attested (§3) | Lookout post for vision; Hamlets keep arrows; Long dugouts as mobile archer platforms along the coast; strong bowmen |
| Stone walls | **Missing**; hurdle palisade only in phase 3 (§3) | Dispersion: losing one hamlet does not lose the game; Rock shelters and camps as fallback sites |
| Cavalry (scout, raid, hunt) | **Missing** (DESIGN) | Herding dog (scout), Javelin thrower (runner), Long dugout (strategic mobility by sea) |
| Siege | **Missing** (DESIGN) | every soldier's torch, Axe bearers on palisades ([cores.md](cores.md#materials-and-fire)), capture by infantry |
| Pack-animal land trade | **Weak** (no pack animal, §8) | Trade canoes (+10 % gain, cheap in flint); *Languedoc–Valencia networks* in P3 |
| Granary (farmstead) | **Reshaped** as Storage pits: cheap and frail (§3, §5) | Pioneer camps and Rock shelters also take food |
| Craft (pottery) | **Split** from the forge: Clay pits | — |

## 11. Common core (Fertile Crescent → Europe)

The core is set in [cores.md](cores.md); these are what the Cardial take from
it and how they differ.

| Core item | Cardial |
|---|---|
| Barley field | the Hoed plot: the smallest field, cheaper; naked wheat and six-row barley techs (§5) |
| Sheep | the Sheep, the slaughter animal (the pig of the cores, −10 % cost) |
| Cattle | the Cattle, a second kept animal from phase 2 with a limit of its own |
| Pottery | a building of its own, the Clay pits (§6) |
| Polished stone edge tool | the wood chain (*Polished axes and adzes*, *Elbow adze hafts*) and the Axe bearer (the axe-hammer warrior of the cores) |
| Plant-fibre cloth | *Woven garments* (§4, §6) |
| Bow (near-core) | the Yew bowman: the bowman of the cores with a short bow (§7) |
| Dog (near-core) | the Herding dog of the cores (§5) |

Shared parents used: `template_core_infantry_bowman`, `_infantry_guard`,
`_infantry_dart`, `_infantry_axe_hammer`, `_support_healer`, `_herd_dog`,
`_cow` (Goat, Cattle), `_pig` (Sheep). The rank technologies, the rotting
carcasses (from the cow and pig cores) and the guard and `Runner` counters
are those of every civilisation of the mod.

Saddle querns are near-core but attested for the Cardial only at La Marmotta
(Italian), so no quern technology here. **Unique to the Cardial in this
selection:** Canoe landing in phase 1 with three canoes, the Long dugout
carrying livestock, Pioneer camps from phase 1 and their upgrade to Hamlet,
the Rock shelter in neutral territory, the Cave sanctuary, Cockle beds, the
Platform hut on the shore, the Gathering Ditches, island-obsidian exchange. **Lacks, compared
with siblings:** draught cattle and copper (Cucuteni only); megaliths and
stone houses (Orkney); towers and fortress-like enclosures.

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
| **Wheel** | absent | **absent**: no cart, no wheeled trader; no model carries a wheel (section 14) |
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
   the building stands for a shelter closed with hurdles.
10. **Cave sanctuary as a building** — same reasoning.
11. **Storage pits and Round paved granaries** — storage pits and cereal
    stores are attested (§3, §5); their low cost and frailty are game
    choices, and the round paved granaries rest only on an older, partly
    speculative museum page (§3 [11]).
12. **Hoed plot, the smallest field** — fits small garden-like
    cultivation and the "significant but variable" role of farming (§5); the
    size is a game choice.
13. **Effects tied to pottery** (storage, cohesion, bottles at sea) — the
    pots are attested (§6), the mechanical links are game abstractions.
14. **Garments** (plant fibre and hide) — tools attested, garments not (§4).
15. **Lookout post** — no tower attested; a vision-only post is the lightest
    possible defence.
16. **Muster of hamlets** — segmentary organisation is a specialists' reading
    (§2); the training-time effect is invented.
17. **Elder of Sarsa as a living leader** — the burial is real; giving her a
    role is an archetype built on it.
18. **Platform hut on any shore or on land** — La Draga is a lakeshore;
    allowing sea shores and dry land is a map convenience.
19. **Starting Fishing canoe** — a gameplay gift, no basis.
20. **Rank technologies** — hunting, bows, javelins and polished axes are
    attested (§5, §6, §7); the training of warriors is not, and conflict is
    neither shown nor ruled out (§7).
21. **Goat as the kept animal** — goat milk is reported (§5, via [27]); how
    many were kept for milk rather than meat is not.
22. **Spear bearer as the guard** — spears are attested (§7); a slow,
    sturdy anti-raider role is a game form.
23. **Cockle beds** as a map resource — shellfish attested (§5); a gatherable
    bed placed by the shore near the first Hamlet is a game form, with its
    own `food.shellfish` subtype.

## 14. Art notes

**People (all units).** No garment is preserved (§4): plain plant-fibre
(flax, lime bast) tunics and leather or fur wraps, in undyed browns and
greys *(hypothesis)*. Ornaments are the attested part and should carry the
look: perforated *Columbella* shells, discoid *Cardium* beads, bone and shell
bracelets, ringed pendants with incised lines, a *Spondylus* ring for heroes
(§4). Dark hair; light to olive skin (one genome, CB13, light-skin alleles,
dark hair predicted, §4). Red ochre streaks on healers and heroes
*(hypothesis, by analogy with ochre on pots and in burials)*. The people are
the mod's re-dressed citizens (`tools/build_actors.py`), in Cardial clothes of
their own (`tools/build_skins.py`, `card_*`): grey and brown bast and flax,
hide vests, shell-bead necklaces. Ranks add a hair-on goat or sheep hide over
the left shoulder (advanced), and a goat-skin mantle to the thigh laced down
the front, with a fur cap rimmed with fleece (elite): no cloak is attested, a
perforated hair-on goat skin is known from a neighbouring cave (research §4)
*(hypothesis)*.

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

**Buildings.** The models are the scripts `tools/blender/card_*.py`
(docs/DEVELOPER_GUIDE.md, section Art, Buildings: the table of models and
their sizes). What they show and what is a reconstruction:

- **Palette** *(hypothesis)*: walls of red Mediterranean earth (terra rossa)
  daubed over wattle; roofs of reed and plant stems (La Marmotta, §3, by
  analogy) bleached silver-grey by the sun; trodden red earth round the
  buildings; pale limestone. Chosen to be told from Linear Pottery's pale
  daub and grey-brown thatch, Trypillia's white painted walls and red ridges
  and the Yamnaya golden mats, and kept apart in value so that the buildings
  read on every ground.
- **Oval huts** (Hamlet, Pioneer camp, Oval house): Peiro Signado's oval
  post-and-daub plan with partly burnt daub, house pits beside the houses
  (Mas d'Is), clay pits reused as dumps (§3); a low footing of fieldstones set
  in mud under every hut, after the stone-and-mud huts of Cabecicos Negros
  (§3) *(hypothesis for the others)*; a roof rounded at both ends round a
  short ridge, crossed poles at its ends, a hide curtain at the door
  *(hypothesis)*. The owner's colour is a painted band of the wall edged by
  rows of white shell-edge impressions, the motif of the pots (§6) carried
  onto the walls *(hypothesis: no wall face survives)*. The Hamlet has four
  huts round a hearth area, storage pits and a tall pole with a painted hide
  and shell strings *(the pole a hypothesis, a sign of the hamlet as the
  other civilisations' poles)*; no palisade (§3). The Pioneer camp has one hut
  and the dugout that brought its people.
- **Platform hut:** La Draga: Y-forked oak piles 30 cm off the ground (0.75 m
  at the game's scale), split triangular boards, a small gable-roofed hut on
  the back half and the open work space in front (§3, [8] 3D reconstruction);
  daub walls and the reed roof *(hypothesis)*.
- **Hoed plot:** five small beds of emmer, naked wheat, barley (shown with
  Linear Pottery's einkorn cards), peas and lentils, flax (§5), each hoed its
  own way, stones cleared to the edges, boxwood digging sticks (§5); no
  plough, no fence.
- **Work camp, Clay pits, Bowyer's shelter, Knapping workshop, Storage pits,
  Exchange ground:** the materials of §5 to §7 (oak split with wedges, beach
  flint, grey clay, pots of the four Cardial shapes with bands of shell-edge
  impressions, cockle shells as potters' tools, yew staves and arrow shafts,
  island obsidian and jasper, antler punches, polishing slab and elbow hafts,
  coiled baskets, cereal pits sealed with clay); the clay pits fire in the open,
  with no kiln. The sheds and reed shades that shelter them are
  *hypotheses*.
- **Hurdle fold, Hurdle palisade, Palisade post and gate, Rock shelter:**
  woven hurdles of pale withies between stakes *(hypothesis: no hurdle is
  preserved; Epicardial palisades at Mas d'Is, §3)*. The Rock shelter is an
  overhang of bedded limestone closed by hurdles, a hearth and a dung floor
  (§3: shelters used as folds); its building a hypothesis (section 13, item 9).
- **Cave sanctuary:** a limestone hill with a cave mouth, the face either
  side painted with large red figures with raised arms in a double Y,
  zigzags and a sun, after the Macroschematic art near Cova de l'Or (§9);
  pots, red ochre and a hearth before it (§9); painting at a cave mouth
  rather than in a shelter and the two standing stones are *hypotheses*.
- **Canoe landing:** mooring posts in the water, two mushroom-shaped bollards
  (La Marmotta, §8, analogy), Canoe 1 and Canoe 2 afloat with their
  transverse ribs, a trunk being hollowed by fire on the beach, paddles (oak
  paddles at La Draga, §8), a fish rack and a net *(hypothesis)*.
- **Lookout post:** a platform on four poles over a mound of earth and stones
  *(hypothesis: section 13, item 15)*.
- **Gathering Ditches:** two concentric ditches with their banks of red earth
  inside them, cut by three causeways, round a gathering ground of hearths,
  mats of pots and shells (Mas d'Is ditch plan, §3, §14 [29]); the banks, the
  causeways and the feast are *hypotheses*.
- **Ruins** are burnt: charred stumps and roofs, daub fired red (Peiro
  Signado's partly burnt daub, §3), stone footings left standing.

**Canoes.** From La Marmotta (analogy): Long dugout = Canoe 1 (oak, 10.4 m,
four transverse ribs, T-shaped wall fittings); Fishing canoe = Canoe 2
(alder, 5.4 m, narrow); Trade canoe = Canoe 3 (8.35 m), loaded with baskets.
Fire-blackened interiors. With *Lashed twin hulls*, two hulls joined by poles.
No sail anywhere.

**Fauna.** The mod's sheep (mixed sheep and goat looks), cow and dog; the
Goat is 0 A.D.'s goat, nannies and bearded billies, made smaller (0.82) and
kept in 0 A.D.'s grey, brown, black and white coats (`tools/build_fauna.py`);
deer, boar, rabbit for hunting; fish.

**Cockle bed.** A low bank of sand in the shallows strewn with cockle valves
drawn larger than life so that they read at the game's zoom, a heap of
shells, stones and wrack (§5).

**Pottery props everywhere:** round-based globular jars and bowls, cylindrical
jars, bottles with necks, bands of cockle-edge impressions; a fired
brown-buff-grey colour *(hypothesis)*; red-ochre traces on some.

### Stand-ins

What still shows a model of another civilisation, chosen for a look close to
the Cardial one and with no anachronism (no wheel, no metal):

| Cardial entity | Stand-in model (actor) | Why this one |
|---|---|---|
| Fishing canoe, Long dugout, Trade canoe | the Linear Pottery dugout with its paddlers (`structures/neolithic/dugout.xml`) | a dugout |
| Portraits of technologies | the icon of the nearest Linear Pottery, Cucuteni–Trypillia or Yamnaya technology | |

## 15. Open questions

1. **Dry maps.** The canoes and Platform huts need water to matter. On a
   landlocked map the civilisation keeps its Pioneer camps, Rock shelters and
   cheap Storage pits; is that enough? Measure land-map win rates in
   self-play.
2. **Caves as map features.** Instead of buildable Rock shelters and Cave
   sanctuaries, Cardial maps could place Gaia caves that any player captures
   and garrisons. More faithful, but civ content would then depend on map
   content.
3. **How much of La Marmotta to use.** The canoes, textiles and baskets are
   Italian Impressa. The design uses them as analogy; a stricter line would
   drop the twin-hull and basket techs.
4. **Second champion.** The Aurochs hunter rests on little. Keep one champion
   (Elder bowman) and give the melee elite role to the Axe bearer's elite
   rank?
5. **Ditch 4 date.** It falls c. 5050 BC, at the very end of the window and
   possibly in an Epicardial context; the wonder could instead be the earlier
   Ditch 5 under the same name.
6. **Snowball of expansion** (section 7): confirm in self-play that more
   Centres at minute 15 does not decide the game.
7. **Phase 2 requirement** counting Pioneer camps and Rock shelters as
   Village structures could make the Town phase too fast; check timing.
8. **Cockle beds on the maps.** 0 A.D.'s maps place no shellfish, so the
   Cardial player gets up to four Cockle beds on the shore within 100 m of the
   first Hamlet at the start (shallow water 0.2 to 1.2 m deep), and none
   elsewhere. Placing them along every shore of a map would need the map
   scripts.
9. **A walkable gathering ground.** The Gathering Ditches block a square of
   34 m, their gathering ground included. A cluster obstruction (one box per
   arc of bank, as 0 A.D.'s gates have) would let units walk in by the
   causeways; it changes how the AI places the wonder, so it waits for the
   AI work.

### AI adaptations

Changes in the mod's copy of Petra; the civilisation itself is not shaped to
suit the AI.

- **Roles.** The Hamlet is the civic centre, the Pioneer camp the colony,
  the Oval house the house, the Storage pits the farmstead, the Work camp the
  storehouse, the Hurdle fold the corral, the Bowyer's shelter the barracks,
  the Knapping workshop the forge, the Cave sanctuary the temple, the
  Exchange ground the market, the Canoe landing the dock, the Gathering
  Ditches the wonder; no fortress.
- **Pioneer camps from phase 1.** Petra founds colonies late, by
  population. The mod's Petra plants a Pioneer camp from a population of 35
  (plus 15 for each camp standing), by wood and then by flint, up to the
  phase's limit, and upgrades camps to Hamlets in phase 2 when stone and
  flint allow. In phase 1 the camp waits for Petra's decision to research
  phase 2: a centre waiting in Petra's queue holds that decision back, and
  the camp planned first (both come at a population of 35) delayed the
  Town phase by about three minutes in every game. Likewise in phase 2,
  once Petra has the workers for phase 3, no camp is planned (and one
  waiting is dropped) until it has decided to research it.
- **No early rush.** Petra's rushes (one to three small attacks before
  phase 2, by personality) go for the enemy's centre and its arrows; with
  short bows, spears without shields and no line, they lost more than they
  killed (against the Yamnaya, about twice) and kept the Cardial in phase 1
  until minute 20 (minute 16 without them, like the others). The
  mod's Petra makes no rush with this civilisation; its first attack comes
  with Petra's ordinary attack plans.
- **Women from the Oval houses.** After *Family farms*, part of each batch
  of Household women goes to idle Oval houses (one each), the rest to the
  Hamlet as one batch; Petra alone trained them at the Hamlet only, since
  it picks one template per batch.
- **Technologies.** Petra's own research choice takes the gathering lines
  (wood, grain, fruit and carry capacity at once; stone and flint from
  phase 2) and the range technologies, and armour and attack technologies
  only at random once in phase 3. The mod's Petra adds, each once its phase,
  its population and a building that researches it are there: *Family
  farms* (population 15), *Woven garments*, *Trapeze arrowheads* (its army
  is mostly bowmen, so the harder arrows rather than the quicker bowmen)
  and *Burnt-daub walls* (phase 2), *Muster of
  hamlets* (phase 2, population 80), *Thick hide clothing*, *Bows of
  standing*, *Jasper and crystal points* and *Bone-tipped spears* (phase 3),
  *Travertine paving* (phase 3, population 100); *Sheep and goat flocks*,
  *Goat milk* and *Transhumant herding* by the size of the herd (the last
  once the herd is near its limit).
- **Flocks.** Goats are the kept herd (planned up to the herd limit like the
  other civilisations' cows), Sheep the slaughter animal of Petra's own
  corral logic, Cattle in phase 2 up to their own limit.
- **Cockle beds.** Petra's gatherers look for food near the dropsites and
  fields first, and the beds lie farther out on the shore: the mod's Petra
  sends up to three food-gathering Household women to each bed in own
  territory.
- **Boats.** The Long dugout is a warship by class, so Petra's naval
  manager uses it as its transport; Fishing canoes fish as vanilla ones.
- **Palisade.** The Phase 3 enclosure line of the other civilisations
  (a straight line with a gate toward the nearest enemy) is built with the
  Hurdle palisade.
- **Folds.** The Goats are trained in Hurdle folds, as the Trypillia
  Cattle in pens: a second and third fold while the folds are busy and the
  herd is far under its limit (one fold before: 18 Goats of a limit of 69
  at minute 25, milk 4.6 food per second, a quarter of the others').
- **Not yet used by the AI:** Rock shelters, livestock carried by sea,
  Platform huts, Clay pits (Petra knows no pottery building: their
  technologies wait for a human player).

### Balance

Values changed after the first self-play matrices, each because it also
weakens a human player; the design's numbers above are the changed ones.

| Change | Before | Reason |
|---|---|---|
| *Stone wedges* wood +25 %, *Polished axes and adzes* +20 % | +15 %, +15 % | Every other civilisation's wood chain gives +25 % at each of its first two tiers (+72 % to +95 % in all); the Cardial chain gave +52 %, the least per worker by a wide margin. It now gives +73 %, level with the Yamnaya's (+72 %) |
| *Boxwood digging sticks* and *Composite sickles* grain +20 % | +15 %, +15 % | The grain techs of Linear Pottery and Cucuteni–Trypillia give +20 % per tier; Cardial women also start lower than Linear Pottery's (0.5 against 0.55) |
| *Coiled baskets* (+5 capacity) in phase 1 | phase 2 | The other three carry +5 from phase 1 (all resources or food); the coiled baskets of La Marmotta (5700–5150 BC, §3, analogy) are as old as the pioneer landings |
| Yew bowman range −10 % | −15 % | Outranged by 9 m by every other bowman of phase 1, the Cardial archers lost each exchange before they could answer; −10 % keeps it the shortest bow of the mod |

Matrix (points of the Cardial against each civilisation, both seats, 30
minutes, Petra hard, mainland, alpine_lakes and lorraine_plain, per 8
games):

| Against | Before, seeds 1–4 (72 games) | After, seeds 1–4 (72) | After, seeds 5–8 (72) | After, 144 games |
|---|---|---|---|---|
| Linear Pottery | 0.83 | 3.17 | 3.17 | 3.17 |
| Cucuteni–Trypillia | 1.00 | 2.83 | 3.17 | 3.00 |
| Yamnaya | 0.33 | 2.67 | 2.33 | 2.50 |

Most of the gain comes from the AI (section above): the Town phase at
minute 16 (22 before), the City phase at 22 (26). Tried on the way and
left out, no gain beyond the noise (about 3 points in 72 games) with the
AI of the time: a Hamlet territory radius of 133 m (119), a Hamlet
garrison of 20 with 6 arrows, Yew bowmen cheaper by 10 %, the Axe bearer
from phase 1, more Hoed plots planned at a time. Against the Yamnaya the Cardial hold until minute 22 (population
164 against 196) and then fall behind a herd economy that gathers twice
their food.
