# Hemudu

Design of the Hemudu civilisation, from the research dossier
[../research/hemudu.md](../research/hemudu.md) (window **5000–4500 BC**: early
Hemudu, Hemudu Layer 4, Tianluoshan layers 8–6 and pile-construction stages
1–2). References such as "§5" point to sections of that dossier. Elements with
no direct evidence are marked *hypothesis* and listed in section 13. Stats and
costs are given relative to the named vanilla 0 A.D. 0.28 parent template;
every parent named below exists in
`binaries/data/mods/public/simulation/templates/` or
`simulation/data/technologies/`.

## 1. Identity

Hemudu plays as a **wetland village of foragers, fishers and carpenters** on
the edge of a marsh, not as a farming civilisation. Its food comes from four
sources at once: water-chestnut and foxnut ponds that regrow, acorns gathered
from forest-edge camps, fish taken by dugout canoes, and small rice fields that
start poor and improve with each phase as the rice itself was being
domesticated (8 % → 18 % → 24 % of plant remains at Tianluoshan, §5). Its
buildings are raised timber longhouses on piles, joined with mortise and tenon,
tougher than their size suggests. Its army is light and cheap in flint: wooden
spears, bone-tipped arrows and harpoons, stone adzes, no shields and no armour
worth the name. A Hemudu player feeds a large population early with few
workers, then has to defend scattered food sites (ponds, camps, landings) with
an army that hits hard in numbers but dies fast.

**Strengths:** strong, cheap early food with few workers (ponds, acorn camps,
fruit bonus); excellent on water maps (canoes from phase 1, war canoes, water
trade); tough buildings (pile carpentry); needs little flint, so it can ignore
flint deposits until phase 3.
**Weaknesses:** rice fields reach only about 83 % of a vanilla farmer's final
grain rate, so late-game food scales worse; poor soldier armour and short bow
range; no fortress, no market, no stone tower; its regrowing food sites are
capped in number and spread out, so they are raid targets; weaker on dry land
maps without water.

## 2. Phases

Phases follow the growth of one settlement inside the window, read from the
Tianluoshan pile-construction sequence and the Hemudu Layer 4 village (§3).

| Phase | Name | Content | Basis |
|---|---|---|---|
| 1 | **Stake-house hamlet** | Light houses on rows of thin stakes (about 10 cm, driven straight in, Tianluoshan stage 1, c. 5000 BC). Ponds, acorn camps, small rice plots, dugouts, goose pen, bone-and-wood workshop. | §3 (stage 1), §5 |
| 2 | **Pile village** | The Hemudu Layer 4 village: long multi-room houses about 23 × 7 m on rows of piles, floors 1 m up, mortise-and-tenon frames, a fence and ditch, the ritual building. Great longhouse (soldiers), Ritual hall, stockade, watch platform, exchange canoes, pigs. | §3 (Layer 4), §9 |
| 3 | **Great-pillar village** | Tianluoshan stage 2 (c. 4500 BC): thick square pillars 30–40 cm wide in deep pits, rectangular buildings over 20 m long. The culture at its height: most domestic-type rice (38.8 %), champions, heroes, the wonder. | §3 (stage 2), §5 |

Phase costs, relative to `phase_town_generic` and `phase_city_generic`:

- **Pile village**: same as vanilla (500 food, 500 wood; five Village
  structures).
- **Great-pillar village**: 600 food, 300 wood, 500 stone, 300 flint (vanilla
  750 stone, 750 flint; three Town structures). The swap of flint for food and
  wood follows the bone-and-wood tool kit (§6) and the civ bonus "Bone before
  stone".

Nothing in phase 3 is a later invention: Tianluoshan stage 3–4 features
(wooden plinths, log ladders, round houses), the wooden well, plough tips,
Gujiazhuang burials and late fields with ridges and roads are outside the
window and absent (§3, §9, §11).

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Village longhouse (civic centre) | 1 | |
| Forager | 5 | vanilla starts with 4 women; +1 to stand in for the missing cavalry hunter |
| Spear hunter | 2 | melee citizen-soldier |
| Bone-point archer | 2 | ranged citizen-soldier |
| Village dog | 1 | scout in place of the vanilla starting cavalry |

No starting pond: the first pond is the player's first build decision (60
wood).

## 4. Buildings

"P" is the phase. Costs are given against the parent.

| Building | Role and parent | P | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Village longhouse** | Centre; `template_structure_civic_civil_centre` | 1 | Forager, Spear hunter, Bone-point archer, Village dog; phases; joinery techs | A long pile-built house on a raised floor, not a compact hall. Health +10 % (civ bonus), territory as parent. Cost: stone −50 %, wood +15 %. | §3 |
| **Pile dwelling** | Housing; `template_structure_civic_house_big` (pop +10) | 1 | Forager (after *Clay stoves*); house techs | One long multi-room house, not many small huts. Pop bonus 10 as parent, cost wood +10 %, build time +15 %. Can garrison 5 foragers. | §3 |
| **Storage pits** | Food dropsite; `template_structure_economic_farmstead` | 1 | rice, fruit and basket techs | A cluster of bell-shaped pits with a light thatched cover, low profile. Cost −30 % wood, health −30 %. | §3 (storage pits), §5 |
| **Carpenters' yard** | Wood, stone and flint dropsite; `template_structure_economic_storehouse` | 1 | woodworking and stone techs | A timber-dressing floor with stacked piles; all Hemudu woodworking techs live here. Same cost as parent. | §3, §6 |
| **Forager camp** | Forest-edge food and wood dropsite; `template_structure_economic_storehouse` with `DropsiteFood DropsiteWood`, own territory (as parent), min. 60 m between camps | 1 | Bird-lure whistles, Acorn pits | Must stand within 20 m of at least 5 trees (a placement check in JavaScript, extending `BuildRestrictions`). Garrison 5 foragers: each garrisoned forager gives a food trickle of 0.3 food/s ("acorn gathering"). Territory influence radius 40 m (parent 20 m, not a root): a camp built at the border pushes it outward, so a chain of camps carries the village's reach to the forest edge. Health −60 %, decays when cut off from the village's territory (as parent), limit 4. | §5 (acorns; hunting and fishing zones within 2–4 h walk of the village [26]); camp form and territory push *hypothesis* |
| **Rice field** | Crops; `template_structure_resource_field` | 1 | — | Small wet field with weeds; cost wood −40 %, footprint −20 %, MaxGatherers 4 (parent 5). Grain rate set by the civ bonus "Rice under cultivation". | §3, §5 |
| **Water-chestnut pond** | Unique food source; `template_structure_resource_field`, `ResourceSupply` type `food.fruit` | 1 | — | Finite, regrowing: 300 food, regrows 1 food every 1.5 s while below max (the `Change/Regrowth` element of `template_gaia_fruit`, about 9× a berry bush), MaxGatherers 3, no diminishing returns. Cost 60 wood. Must lie within 40 m of a Storage pits or Village longhouse; limit 6. | §5 (water chestnut selection [9], foxnut [1]) |
| **Goose pen** | Livestock; `template_structure_resource_corral` | 1 | Goose; Pig (after *Penned pigs*) | Low reed-fenced pen at the water's edge; garrisoned animals give the parent's corral trickle. | §5 (geese [7], pigs [6]) |
| **Landing** | Water; `template_structure_military_dock` | 1 | Dugout canoe, War canoe (P2), Exchange canoe (P2), Harpoon thrower | Plank landing on piles with oars racked. Also a food dropsite (parent drops all). Cost wood −20 %. | §8 |
| **Bone and wood workshop** | Craft; `template_structure_military_forge` | 1 | weapon and garment techs | Open shed where scapulae, antler and hardwood are worked. Cost: flint 0, wood +50. | §6 |
| **Great longhouse** | Military training and housing; `template_structure_military_barracks`, extra classes `House` with pop +5 | 2 | Spear hunter, Bone-point archer, Adze carpenter, Harpoon thrower; champions in P3; training techs | A 20 m+ house that trains the village's men and lodges them; there is no separate barracks. Health +20 % over parent. | §3 (long buildings, stage 2) |
| **Ritual hall** | Worship; `template_structure_civic_temple` | 2 | Ritual keeper; heroes (P3); rite techs | Square-pillared building with smooth-faced posts near the village centre. Cost stone −50 %, wood +100. | §3 (ritual building), §9 |
| **Stockade** | Defence; `template_structure_defensive_palisade` (and gate) | 1 | — | Double row of piles; health +20 % over parent. | §3, §7 [18] |
| **Watch platform** | Tower; `template_structure_defensive_tower_sentry`, Town class | 2 | Raised lookouts | A floor on tall piles with a thatched roof; garrison 3, arrows as parent. No upgrade to a stone tower. | *hypothesis* (raised-floor technique §3) |
| **Hall of the Two Birds and the Sun** | Monument; `template_structure_wonder` | 3 | — | See section 9. | §9 + *hypothesis* |

**15 structures** (counting stockade and gate as one). Vanilla structures
absent: market, fortress, stone tower, wall, arsenal, stable, kennel, theatre,
library, embassy (section 10). Town-class structures (for the phase 3
requirement): Great longhouse, Ritual hall, Watch platform.

## 5. Units

All infantry cost no flint, as vanilla citizen-soldiers. "Basis" is for the
weapon and look; the stat changes are balance choices.

| Unit | Role and parent | Weapon | P | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Forager** | Support worker; `template_unit_support_female_citizen` | none (bone knife, digging stick) | 1 | Village longhouse, Pile dwelling | Fruit rate +15 % (civ bonus), grain rate −20 % (civ bonus), otherwise as parent. | §5, §6 |
| **Spear hunter** | Melee citizen-soldier; `template_unit_infantry_melee_spearman` | fire-hardened wooden spear | 1 | Village longhouse, Great longhouse | Attack −10 %, hack and pierce armour −1, speed +5 %, meat gather +25 %. Cost 50 food, 40 wood (parent 50/50). | §6 (wooden spears, fire-hardening), §5 (deer) |
| **Bone-point archer** | Ranged citizen-soldier; `template_unit_infantry_ranged_archer` | wooden self bow, bone arrowheads | 1 | Village longhouse, Great longhouse | Range −15 %, pierce attack −10 %, health as parent, meat gather +15 %. Cost 50 food, 40 wood. | §6 (bone arrowheads), §7; bow *hypothesis* |
| **Adze carpenter** | Melee citizen-soldier and building-breaker; `template_unit_infantry_melee_axeman` | hafted stone adze | 2 | Great longhouse | Hack attack as parent, crush attack +100 % against Structure, wood gather +20 %, build rate +15 %, armour −1. Cost 50 food, 50 wood, 10 stone. Fills the siege role. | §3 (adze marks on stage-2 pillars), §6 |
| **Harpoon thrower** | Ranged citizen-soldier (skirmisher); `template_unit_infantry_ranged_javelineer` | barbed bone harpoons on wooden shafts | 2 | Great longhouse, Landing | Pierce attack +10 % against Ship and against fauna (fish-spear use), range as parent, speed +5 %. Cost 50 food, 50 wood. Garrisoned in a War canoe, adds an arrow. | §6 (bone harpoons [11]); war use *hypothesis* |
| **Feather-crowned spearman** | Champion; `template_unit_champion_infantry_spearman` | heavy wooden spear, wooden dagger | 3 | Great longhouse | Health −10 %, armour −2, attack as parent, speed +10 %. Cost 80 food, 60 wood, 40 flint (parent pays 80 flint). Wears a wooden feathered crown and bone hairpins. | §4 (crown, hairpins [24]), §6 (daggers); elite role *hypothesis* |
| **Picked bowman** | Champion archer; `template_unit_champion_infantry_archer` | self bow, barbed bone arrows | 3 | Great longhouse | Range −10 %, health −10 %, attack as parent. Cost 80 food, 60 wood, 40 flint. | §6, §7; elite role *hypothesis* |
| **Ritual keeper** | Healer; `template_unit_support_healer` | none (bird-bone whistle, wooden emblem) | 2 | Ritual hall | Heal range −10 %, cost: flint replaced by food. | §6 (whistles), §9; healing role *hypothesis* |
| **Village dog** | Scout; `template_unit_dog` | bite | 1 | Village longhouse | Population 0. Health −30 %, attack −50 %, vision +20 %, cost 40 food (parent 100). A camp-and-field dog, not a war dog. | §5 (dogs near rice fields [4]) |
| **Goose** | Livestock; `template_unit_fauna_herd_domestic` with chicken stats (`gaia/fauna_chicken`) | — | 1 | Goose pen | Cheap, fast to raise, little meat: 40 food, yields 50 food. | §5 (early goose domestication [7]) |
| **Pig** | Livestock; `gaia/fauna_pig_trainable` | — | 2 | Goose pen (after *Penned pigs*) | As parent; at most 5 alive (class limit). | §5 (pigs a minority, "possibly kept" [6][7]) |
| **Dugout canoe** | Fishing boat; `template_unit_ship_fishing` | — | 1 | Landing | Health −20 %, speed +10 %, cost 40 wood. Garrison 1. | §8 (oars, canoe model [13]); dugout form *hypothesis* |
| **War canoe** | Transport and raider; `template_unit_ship_warship_scout` | carries archers and harpoon throwers | 2 | Landing | Garrison 10 (as parent), arrows only from garrisoned ranged units (as `template_unit_ship_warship_arrow`), health −30 %, cost wood only (parent includes flint). No ram, no fire ship. | §8; war use *hypothesis* |
| **Exchange canoe** | Trader; `template_unit_ship_merchant` | — | 2 | Landing | Trades only between Landings (there is no market); gain −10 %, cost 80 wood, 40 food. | §5 (northern-style jars, Yangshao-like motifs), §8; trade *hypothesis* |
| **Heroes** (3) | see section 8 | | 3 | Ritual hall | | §9, §10 |

**14 trainable entities**, plus 3 heroes: 17. No cavalry, no siege engine,
no elephant, no mercenary.

## 6. Technologies

Costs are relative to the vanilla tech named as parent where there is one; the
basis is the dossier section. The three rice techs compound to ×1.8 on a grain
rate that starts at ×0.8, so ×1.44 at the end, against vanilla's ×1.73 (plows,
training, fertilizer, each ×1.2): about 83 % of a vanilla farmer.

### Village longhouse

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 1 | **Pile village** (phase 2) | 1 | Phase 2; as `phase_town_generic` | 500 food, 500 wood | §3 |
| 2 | **Great-pillar village** (phase 3) | 2 | Phase 3; as `phase_city_generic` | 600 food, 300 wood, 500 stone, 300 flint | §3 |
| 3 | **Mortise-and-tenon joinery** | 2 | Village longhouse, Pile dwellings, Great longhouse +20 % capture points and +10 % health | 300 wood, 100 food | §3 (pegged mortise-and-tenon [10][11]) |
| 4 | **Square pillars in deep pits** | 3 | Village longhouse, Great longhouse, Ritual hall, Hall of the Two Birds +25 % health | 400 wood, 200 stone | §3 (stage 2 pillars 30–40 cm, adze-dressed) |

### Pile dwelling

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 5 | **Clay stoves** | 1 | Pile dwellings can train Foragers (parent `unlock_females_house`, flint replaced by food) | 250 food, 100 wood | §3 (basket-shaped clay stove), §13 |
| 6 | **Reed mats** | 1 | Pile dwellings −20 % build time | 100 wood | §6 (plain-woven reed mat, 4825–4695 BC [8]) |
| 7 | **Multi-room rows** | 2 | Pile dwellings +20 % population bonus (parent `pop_house_01`) | 300 wood, 100 stone | §3 (row-house of 9+ rooms) |
| 8 | **Spindles and the loom** | 2 | Foragers +50 % health (parent `health_females_01`, halved) | 150 food | §6 (whorls, loom parts [12]) |

### Storage pits

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 9 | **Rattan baskets** | 1 | Workers +5 capacity for all resources (parent `gather_capacity_basket`) | 150 food, 150 wood | §6 (rattan binding [2][11]); baskets *hypothesis* |
| 10 | **Foraging rounds** | 1 | Workers +25 % fruit gather rate (parent `gather_wicker_baskets`, ×1.5 cut to ×1.25) | 100 wood | §5 (acorns, *Trapa*, *Euryale* [1]) |
| 11 | **Harvest before ripeness** | 1 | Workers +20 % grain gather rate (replaces `gather_farming_plows`) | 150 wood, 50 food | §5 (immature grains harvested to avoid shattering [1]) |
| 12 | **Bone spades** | 2 | Workers +25 % grain gather rate | 250 wood, 150 food | §6 (scapula *si*, soft-soil use [2]) |
| 13 | **Selected water chestnuts** | 2 | Water-chestnut ponds +25 % max food and +25 % regrowth | 200 food, 150 wood | §5 (*Trapa* grew in size, layer 7 → 6 [9]) |
| 14 | **Non-shattering rice** | 3 | Workers +20 % grain gather rate | 400 wood, 200 food | §5 (domestic-type spikelets 27.4 % → 38.8 % [1]) |
| 15 | **Wet-field clearing** | 3 | Rice fields −25 % wood cost and build time, MaxGatherers +1 (to 5) | 300 wood | §3 (fields totalling 900,000 m² around Tianluoshan [3]) |

### Forager camp

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 16 | **Bird-lure whistles** | 1 | Workers and soldiers +20 % meat gather rate | 150 food | §6 (164 bird-bone whistles, read as lures [11]); §5 (birds dominate the fauna) |
| 17 | **Acorn pits** | 2 | Forager camp trickle +25 % per garrisoned forager | 200 wood, 100 food | §3, §5 (acorn storage pits [1][6]) |

### Carpenters' yard

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 18 | **Stone adzes** | 1 | Workers +25 % wood gather rate (parent `gather_lumbering_ironaxes`, flint replaced by stone) | 200 wood, 100 stone | §3, §6 |
| 19 | **Split and dressed timber** | 2 | Workers +25 % wood gather rate (parent `gather_lumbering_strongeraxes`) | 400 wood, 150 stone, 50 flint | §6 (cutting, splitting, dressing [11]) |
| 20 | **Pecked hill stone** | 1 | Workers +15 % stone and flint gather rate | 200 wood | §5, §6 (local stone, pecked tools [11]) |
| 21 | **Rattan-hafted picks** | 2 | Workers +15 % stone and flint gather rate | 300 wood, 100 food | §6 (rattan lashing on hafts [2]) |
| 22 | **Tongue-and-groove planking** | 3 | All structures −15 % build time | 400 wood, 100 stone | §3 (tongue-and-groove floor boards [11][12]) |

No third wood tech: vanilla's ×1.95 drops to ×1.56. Hemudu's wood comes from
the Adze carpenter's own gather bonus instead.

### Bone and wood workshop

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 23 | **Fire-hardened points** | 1 | Melee infantry +10 % attack (parent `soldier_attack_melee_01`, flint replaced by food) | 200 food, 100 wood | §6 (fire-hardening of wood [11]) |
| 24 | **Bone arrowheads** | 1 | Ranged infantry +10 % attack (parent `soldier_attack_ranged_01`) | 200 food, 100 wood | §6, §7 |
| 25 | **Plant-fibre garments** | 2 | Infantry +1 hack and +1 pierce armour (parent `soldier_resistance_hack_01`) | 300 food, 100 wood | §6 (spinning, weaving); garment type *hypothesis* (§4) |
| 26 | **Barbed bone harpoons** | 2 | Harpoon throwers and War canoes +15 % attack | 250 food, 150 wood | §6 (harpoons [11]) |
| 27 | **Stone adze blades** | 2 | Adze carpenters and melee infantry +10 % hack attack | 200 wood, 150 stone | §6 (axes, adzes, chisels) |
| 28 | **Wooden daggers and clubs** | 3 | Melee infantry and champions +10 % attack (parent `soldier_attack_melee_02`) | 400 food, 200 wood, 100 flint | §6 (wooden knives, daggers, hammers [11][12]) |
| 29 | **Seasoned bow staves** | 3 | Ranged infantry +10 % attack and +4 m range | 400 food, 200 wood, 100 flint | bow *hypothesis* (§7, Kuahuqiao bows [3]) |

No armour tier above 25: no shield, helmet or hide armour is attested, and the
civ is meant to stay light (section 13).

### Great longhouse

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 30 | **Longhouse kin** | 2 | Great longhouse batch training time −20 % (parent `barracks_batch_training`, moved to phase 2 and halved) | 300 food | *hypothesis* (men lodged in one long house, §3) |
| 31 | **Hunting lore** | 3 | Soldiers trained at the Great longhouse start at advanced rank (parent `unit_advanced`) | 600 food, 200 wood, 200 flint | §5 (deer hunting); transfer of skill *hypothesis* |
| 32 | **Wooden feathered crowns** | 3 | Champions +15 % health | 300 food, 150 wood | §4 (wooden feathered crown, Tianluoshan [24]) |

### Ritual hall

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 33 | **Wooden drums and whistles** | 2 | Ritual keepers +5 heal range (parent `heal_range`) | 200 food, 100 wood | §6 (rattan-wrapped wooden tubes read as percussion, whistles, ocarina [11]) |
| 34 | **Pig feasts** | 2 | All infantry +10 % health; requires *Penned pigs*; the feast consumes 3 living pigs (a JavaScript component: a technology whose cost includes units) | 250 food, 3 pigs | §5 (pigs for "periodic feasts" [6]), §9 (pig imagery) |
| 35 | **Garrison under the eaves** | 2 | Structures +1 garrison heal (parent `garrison_heal`, flint replaced by wood) | 300 food, 200 wood | *hypothesis* |
| 36 | **Two birds facing the sun** | 3 | Heroes +25 % aura range; all structures +10 % capture points | 300 food, 200 wood, 150 flint | §9 (sun-and-bird emblems [16][18]) |
| 37 | **Ivory carving** | 3 | Ritual keepers +20 % heal rate; Ritual hall trains heroes 20 % faster | 300 food, 100 flint | §6 (ivory pieces [11]) |

### Goose pen

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 38 | **Rice-fed geese** | 1 | Geese −25 % training time (parent `gather_animals_stockbreeding`) and +20 % food | 100 food | §5 (geese fed on paddy rice [7]) |
| 39 | **Penned pigs** | 2 | Unlocks Pig at the Goose pen | 200 food, 100 wood | §5 [6][7] |

### Landing

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 40 | **Bone fish harpoons** | 1 | Dugout canoes +25 % fish gather rate (parent `fishing_boat_gather_rate`) | 200 wood | §6 (bone harpoons [11]); §5 (carp, snakehead [4]) |
| 41 | **Willow-leaf oars** | 1 | All canoes +10 % speed | 150 wood | §6, §8 (one-piece oars with willow-leaf blades [11][12]) |
| 42 | **Fish pits** | 2 | Dugout canoes +10 capacity (parent `fishing_boat_gather_capacity`) | 200 wood, 100 food | §5 (fish dumped in pits [13], press source) |
| 43 | **Hollowed hulls** | 2 | All canoes +25 % health | 250 wood | §8; dugout *hypothesis* (Kuahuqiao dugout [3]) |
| 44 | **Island crossings** | 2 | War and Exchange canoes +3 garrison, +20 % vision | 300 wood, 100 food | §1 (sites east to the Zhoushan islands [3][11]) |
| 45 | **Lacquerware** | 3 | Exchange canoes +20 % trade gain | 300 wood, 200 food, 100 flint | §6 (vermilion lacquered bowl [17], window edge); trade good *hypothesis* |

### Stockade and Watch platform

| # | Technology | P | Effect | Cost | Basis |
|---|---|---|---|---|---|
| 46 | **Double-row piles** (at Carpenters' yard) | 2 | Stockade +30 % health | 200 wood | §3, §7 (double-row-pile stockade [18]) |
| 47 | **Fence and ditch** (at Village longhouse) | 2 | Stockade +20 % capture points; units garrisoned on stockade gates +1 arrow | 200 wood, 100 stone | §3 (fence and ditches [13]) |
| 48 | **Raised lookouts** | 2 | Watch platforms +20 % vision and +1 default arrow | 200 wood | *hypothesis* |

**48 technologies** (2 phases + 46). Vanilla shared techs not taken: all
cavalry, siege, warship ram/fire, market and trade-route techs except
Lacquerware, stone tower upgrades, metal mining shafts, and the third farming
and third wood tiers.

## 7. Civilisation bonuses

| Bonus | Effect | Damping | Basis |
|---|---|---|---|
| **Wetland larder** | Workers +15 % fruit gather rate; Dugout canoes +10 % fish gather rate; the civ builds Water-chestnut ponds and Forager camps (sections 4, 6). | Ponds regrow at a fixed rate whatever the number of workers (adding workers to a pond only empties it faster), are capped at 6 and tied to dropsites; camps are capped at 4 with 5 foragers each, stand in own territory and need trees nearby. The total is bounded (about 4–5 food/s from ponds, 6–7.5 food/s from camps) and does not grow with the economy, so it front-loads the economy without snowballing. Late food must come from rice fields, which scale worse than vanilla. | §5, §13 |
| **Pile builders** | All structures +10 % health and +10 % capture points. | Flat; offset by the absence of stone towers, walls and fortress. | §3, §13 |
| **Bone before stone** | Phase 3, champions and most technologies cost about half the vanilla flint, the difference paid in food and wood. Stone gather rate −10 %. | Food and wood are the contested resources, so the saving is a shift, not a gain; armour is capped at one tier (section 6). | §6 (3,000+ bone tools vs 874 stone pieces [11]; no flint source reported) |
| **Rice under cultivation** | Rice fields −40 % wood cost; Workers −20 % grain gather rate, recovered by three rice techs to about 83 % of vanilla's final rate. | Itself a malus that grows with the game; the point of the bonus is the cheap early field, not the yield. | §2, §5 (rice 8 → 24 % of remains, domestication incipient [1][2][6]) |

## 8. Heroes

No named individuals exist (§10): all three are archetypes, named descriptively.
One alive at a time, trained at the Ritual hall in phase 3, as vanilla heroes.

| Hero | Parent | Look | Effect | Basis |
|---|---|---|---|---|
| **Keeper of the Sun-and-Bird emblem** | `template_unit_hero_healer` | Wooden feathered crown, bone hairpins, an ivory sun-and-two-birds plaque tied to a staff, jade *jue* ear ornaments | Aura 30 m: units +2 health regeneration, structures +2 capture-point regeneration. While alive, Ritual keepers −20 % cost. | §4, §6, §9 (emblem function disputed: museum "uncertain" vs sun worship) |
| **Master pile-builder** | `template_unit_hero_infantry_axeman` | Heavy hafted stone adze, rattan-bound; carries a peg-mallet | Aura 40 m: builders +30 % build rate and repair rate; Adze carpenters +15 % attack vs structures. | §3 (adze-dressed square pillars, mortise-and-tenon) |
| **Canoe leader** | `template_unit_hero_infantry_javelineer` | Carved willow-leaf oar with incised lines across the back, bone harpoons | Aura 50 m: canoes +15 % speed and +20 % health; garrisoned in a War canoe, the canoe +3 arrows. On land, Harpoon throwers +10 % attack. | §6, §8 (oars, canoe model) |

The idea of a "clan chief" reserving ivory (§4) is not used: the dossier finds
no evidence for chiefly rank.

## 9. Wonder

**Hall of the Two Birds and the Sun.** Parent `template_structure_wonder`,
phase 3; cost: wood +50 %, stone −40 %, flint −50 % against the parent (a
timber monument, not a stone one). A very large pile-built hall on a platform
of thick square pillars with flat, smooth faces (the Tianluoshan ritual
building, §3), its gable ends carrying enlarged carved sun-and-two-birds
emblems (§9), lacquered posts in vermilion at the entrance (§6, window edge),
reed-mat screens (§6). Effect: as the parent (population cap bonus, wonder
victory).

Basis and hypothesis: a large ritual building with pillars over 50 cm wide is
attested; nothing monumental is (§9). The wonder is a scaled-up version of
that building, the only scale the culture offers. Its date within the
Tianluoshan sequence is not stated in the dossier (section 13).

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| **Cavalry** (scouting, raiding, hunting) | absent | Village dog scouts (pop 0, cheap, fast); Harpoon throwers and War canoes raid along water; Spear hunters and archers hunt with meat bonuses. |
| **Separate barracks** | merged | The Great longhouse trains soldiers and houses 5 pop. |
| **Market and land traders, barter** | absent (exchange unattested, §5) | Exchange canoes trade between Landings; on land maps there is no trade. No barter: the civ's four food sources make it less dependent on one resource, and "Bone before stone" spares flint. |
| **Fortress** | absent (no fortification beyond fence and ditch, §3, §7) | Champions from the Great longhouse; heroes from the Ritual hall; tougher pile buildings (civ bonus, techs 3, 4, 47). |
| **Stone tower, stone walls** | absent | Watch platform (wood, weaker) and the double-row stockade. |
| **Siege engines** | absent (as every civ) | Adze carpenters (crush bonus vs structures), Master pile-builder aura. |
| **Kennel** | absent | Dogs trained at the Village longhouse. |
| **Herding of large animals** | absent (cattle, sheep, goat absent as domestic; buffalo wild, §5, §11) | Geese, a few pigs, and hunting of deer (and wild buffalo on maps that place it). |
| **Warships with rams or fire** | absent | War canoe carries archers; no ram (no evidence of naval fighting). |

## 11. Common core

The **China core** (Hemudu, Yangshao) is set in
[cores.md](cores.md#china); the table gives the evidence from both dossiers
behind it.

**China core items** (both dossiers attest them):

| Item | Hemudu evidence | Yangshao evidence | Core form proposed |
|---|---|---|---|
| Domestic dog | sure domestic, dogs around rice fields (§5 [4]) | certain (§5 [6][14][15][33]) | Village dog scout, pop 0 |
| Bow with bone points | bone arrowheads (§6 [11]); bow not found (§11) | bone, stone and antler arrowheads, over ten forms (§6, §11 [6]) | Bone-point archer as the basic ranged citizen-soldier; both civs keep the bow itself as hypothesis |
| Deer hunting | sika, sambar, muntjac (§5 [4]) | spotted deer, sambar the main target (§5 [6][15]) | meat bonus on citizen-soldiers |
| Gathered nuts | acorns, water chestnut, foxnut stored in pits (§5 [1][6]) | hazelnut, chestnut, pine nut (§5 [6]) | a fruit-gathering tech ("Foraging rounds" form) |
| Storage pits as food dropsite | bell-shaped acorn pits (§3 [6]) | 200+ pits, bag-shaped (§3.3 [4][5][7]) | Storage pits replacing the farmstead |
| Spinning and plant-fibre cloth | whorls, loom parts (§6 [12]) | whorls, plain-weave impressions (§4 [5][21]) | "Spindles and the loom" forager health tech; garments as hypothesis in both |
| Hand-built pottery, no wheel | coil-built black ware (§6, §11) | coil-built red painted ware, slow turntable only (§6, §11) | no wheel anywhere; art only differs |
| Stone axes and adzes | small, pecked (§6 [11]) | thick polished axes (§6 [6]) | first wood tech with stone, not flint |
| Fishing | carp, snakehead, harpoons (§5, §6) | hooks, net weights, fish spears (§5 [5][6]) | a fishing tech, form per civ (harpoon vs net) |
| Ditch with fence | fence and ditches at Tianluoshan (§3 [13], press source) | ditches at Banpo, Jiangzhai, Xiyincun (§3.4) | a ditch/fence tech; size differs strongly |
| Pigs | **only possibly kept** (§5 [6][7]) | certain, millet-fed (§5 [14]) | **not core**: Hemudu has them late and capped, Yangshao fully |
| Jade ornaments | 20 jade objects (§4 [11], partly outside window) | jade axes and rings at Xipo, middle phase (§4, §9) | art props only, no mechanic |

**Unique to Hemudu** (not in Yangshao's dossier): pile-built raised-floor
longhouses and mortise-and-tenon joinery; rice under cultivation; water-chestnut
and foxnut ponds; geese; oars, canoes and water trade; bone scapula spades;
bone harpoons as weapons; reed mats; the sun-and-bird emblem; lacquer (window
edge); ivory carving.
**Yangshao items Hemudu lacks:** millet, painted red pottery and kilns,
semi-subterranean round houses around a plaza, large moats, collective
secondary burial, silk hints, throwing stones. Neither has a sling.

**Patterns reserved to other civilisations** ([cores.md](cores.md#patterns-across-origins)):
no Hemudu house is a food dropsite (food goes to the Storage pits, the Village
longhouse and the Landing), and the Forager camp is built in own territory.

## 12. Anachronism check

Every row of the dossier's §11 table, against this design:

| Technology (§11) | Dossier status | In the design |
|---|---|---|
| Metal (copper, bronze, iron) | absent | **Absent.** No copper unit or tech; flint is only the engine's `metal` resource, and Hemudu uses little of it. |
| Wheel (vehicles) | absent | **Absent.** No cart, no wheelbarrow tech (`gather_capacity_wheelbarrow`, `gather_capacity_carts` not taken). |
| Potter's wheel | absent for forming | **Absent.** No pottery tech implies a wheel; pots appear only in art, coil-built. |
| Pottery | present | Present in art (cauldrons on clay stoves, tech 5). |
| Weaving / textile fibre | present | Reed mats (6), spindles and loom (8), plant-fibre garments (25, form hypothesis). |
| Plough / draught animals | absent | **Absent.** Rice techs are harvest timing, bone spades and selection; no plough (`gather_farming_plows` replaced). |
| Domestic horse / riding | absent | **Absent.** No cavalry, no horse. |
| Cattle, sheep, goat | absent as domestic | **Absent.** The Goose pen trains geese and pigs only. Wild buffalo may be hunted as map fauna. |
| Bow | not found, implied | Present as **hypothesis** (Bone-point archer, Picked bowman, tech 29), flagged in section 13. |
| Sling | not reported | **Absent.** No slinger. |
| Boats | present (oars, models) | Dugout, War and Exchange canoes; dugout form hypothesis. |
| Sail | not reported | **Absent.** All canoes paddled; speed techs are oars and hulls. |
| Writing | absent | **Absent.** |
| Domestic chicken | not reported | **Absent.** The goose uses chicken stats only as a stand-in; its look must be a goose. |
| State, cities, walls | absent | **Absent.** No palace, no stone wall, no fortress; the wonder is a ritual hall. |
| Jade carving | small amounts | Ornaments on heroes only (art). |
| Lacquer | present (bowl) | Lacquerware (45) and wonder posts, both **at the window edge** (Layer 3); see section 13. |

Further items checked against the dossier's other sections: the wooden well
(Layer 2, after 4000 BC) is **absent**; wooden plinths and log ladders
(Tianluoshan stages 3–4) are **absent**; fields with ridges and roads (late
Hemudu) are **absent** (tech 15 is clearing, not ridging); the "Feathered
People" vine-and-feather cloth myth (§4) is **not used**; the "matriarchal
clan" reading (§2) is **not used**.

## 13. Hypotheses

Every element of the design not directly attested, with its reasoning.

1. **Bows.** Only bone arrowheads are found; bows are known at Kuahuqiao, the
   earlier culture (§7, §11). A head needs a shooter, so archers stay; range is
   reduced (−15 %) to reflect a plain self bow, and the dossier's doubt is
   kept here, not shown to the player.
2. **Harpoons and wooden spears as war weapons.** Both are listed as hunting
   and fishing tools (§6, §7). No violence is documented, but the skeletal
   sample is tiny (§7). A citizen-soldier army armed with its hunting gear is
   the 0 A.D. premise.
3. **Adze carpenters as fighters.** Adzes are attested as woodworking tools
   (§3, §6); their combat use is a gameplay need (no siege engines).
4. **Champions.** No sign of rank or warrior elite (§2, §4). Champions are
   picked hunters, the crown and hairpins being attested ornaments (§4); this
   keeps the 0 A.D. champion role without inventing a warrior class.
5. **Ritual keeper as healer and the Ritual hall as temple.** The ritual
   building's function is inferred, not demonstrated (§3, §9).
6. **Ritual building within the window.** The dossier gives no date for it
   inside the Tianluoshan sequence; its square pillars over 50 cm resemble
   stage 2 (c. 4500 BC, window edge). Placed in phase 2 as the vanilla temple;
   to move to phase 3 if dating places it at stage 2 or later.
7. **Dugout canoes.** No hull found; oars, a canoe model and the Kuahuqiao
   dugout make a dugout the likeliest form (§8).
8. **War canoes and water trade.** Neither attested; exchange is suggested by
   northern-style jars and Yangshao-like motifs (§5) and a river–sea setting
   (§8).
9. **Lacquerware as a trade good.** Lacquer is attested on one bowl at
   Hemudu Layer 3, near or just after the window's end (§6). Kept in phase 3
   only, as the culture at its height; its trade use is invented.
10. **Forager camps, acorn trickle and territory push.** Acorns were gathered
    and stored (§5); hunting and fishing zones lay within 2–4 h walk of the
    village [26], a catchment worked from home. The camp as a building, the
    garrison trickle, the tree requirement and the territory push that
    carries the catchment outward are gameplay forms for "gathering from the
    forest edge".
11. **Water-chestnut ponds as built structures.** *Trapa* was selected and
    cultivated (§5 [9]); a pond the player builds stands for managed water
    stands. Foxnut management is not shown, only its gathering.
12. **Watch platform.** No tower is attested; a raised floor on piles is the
    culture's building technique (§3), and the role needs a building.
13. **Plant-fibre garments as armour tech.** No cloth survives (§4, §6).
14. **Clay stoves enabling house training.** Stoves are attested (§3); the
    link to forager training stands for household growth.
15. **Pig feasts.** Pigs read as kept for "periodic feasts" by one study
    (§5 [6]); the feast consuming the pigs follows that reading, the health
    effect is a gameplay translation.
16. **Village dog as scout.** Dogs lived around rice fields, not as hunting
    dogs (§5 [4]); the scouting role is a gameplay need, its bite is weakened
    for that reason.
17. **Goose stats from the chicken.** Geese in early domestication (§5 [7]);
    numbers are a balance choice.
18. **Rice grain rates.** The −20 % start and the three steps track the
    Tianluoshan rise (§5 [1]); the exact values are balance, not measures.
19. **Division of labour.** The Forager uses the female citizen template by
    0 A.D. convention; no source documents who gathered or fished (§4). Art
    should show women and men among foragers.
20. **Under-floor spaces** for animals and refuse are not used mechanically
    (asserted without evidence, §3).
21. **Wonder** as a scaled-up ritual hall: nothing monumental is attested
    (§9).
22. **Longhouse kin and Garrison under the eaves** (techs 30, 35): no
    evidence for how soldiers trained or where the wounded were sheltered;
    both are vanilla mechanics given a neutral name.

## 14. Art notes

General look (§3, §4, §6): a wet, warm landscape of marsh, river and low
wooded hills; buildings of dark wet timber (Lauraceae piles, §3), thatch and
reed matting; people in plain plant-fibre cloth (hypothesis), with bone
hairpins, jade *jue* split rings at the ears, beads of fluorite, tusk and fish
vertebrae (§4). No tattoos or body paint (unknown, §4: do not invent).
Pottery props are **black**, thick, porous, cord-marked and incised (pigs,
fish with water plants, rice ears), cauldrons on square pot supports or
basket-shaped clay stoves (§3, §6). Painted ware is rare (brown on white
slip). No red painted Yangshao-style pots.

| Entity | Look | Reuse |
|---|---|---|
| Village longhouse | Long pile house about 23 × 7 m, floor 1 m up on rows of piles, veranda 1–1.3 m along one side, central ridge post about 3 m, rear eave 2.6 m, lower front eave; gable door facing south; thatch over matting; incised double circles on some timbers (§3). | Woikos LBK longhouse: roof frame and thatch only, lifted on a new pile platform; walls must be matting/plank, not wattle-and-daub. |
| Pile dwelling | Same type, shorter (12–15 m), fan-arranged on a slope (§3). | as above |
| Great longhouse | Stage-2 building over 20 m long, ~10 m wide, square adze-faced pillars (§3). | new model, shares parts with the longhouse |
| Storage pits | Bell-shaped pits, some open with acorns, light thatched cover on four posts (§3, §5). | new, simple |
| Carpenters' yard | Dressing floor, piles stacked, half-cut tenons, adzes (§3, §6). | Woikos work camp as base |
| Forager camp | Lean-to with baskets of acorns, drying rack. | Woikos work camp |
| Rice field | Small irregular wet plots, water showing, weeds, half-ripe rice (§5); no ridges or roads (later). | new field texture; vanilla rice actor (Han) as stand-in, darker and patchier |
| Water-chestnut pond | Open water with floating *Trapa* rosettes and large round foxnut leaves (§5). | new |
| Goose pen | Low reed fence at the water's edge with geese. | Woikos pen, refenced with reed |
| Landing | Plank platform on piles, oars racked, a dugout tied up (§8). | new |
| Bone and wood workshop | Shed with scapulae, antler, hardwood blanks, bone spades with rattan bindings (§6). | new |
| Ritual hall | Square-plan building with very thick square pillars with smooth faces (§3, §9). | new |
| Stockade | Double row of piles, a ditch outside (§3). | Woikos palisade, doubled |
| Watch platform | Small raised floor on tall piles, thatched roof, log ladder (*hypothesis*: a notched log, attested only later, §3; use a lashed ladder). | new |
| Wonder | Section 9. | new |
| Forager | Plant-fibre wrap, bone hairpin, basket or digging stick, bone knife. | LBK body and skeleton only; new clothes and props (the LBK dress is another culture's) |
| Spear hunter | Long wooden spear, fire-blackened point, no shield. | vanilla spearman animations; new props |
| Bone-point archer | Plain self bow, quiver of bone-tipped arrows. | vanilla archer animations |
| Adze carpenter | Hafted stone adze bound with rattan. | vanilla axeman animations |
| Harpoon thrower | Two or three barbed bone harpoons on shafts. | vanilla javelineer animations |
| Feather-crowned spearman | Wooden crown with feathers, bone hairpins, wooden dagger at belt (§4, §6). | new crown prop |
| Picked bowman | As archer, with jade beads. | |
| Ritual keeper | Bird-bone whistle on a cord, wooden emblem plaque. | vanilla healer animations |
| Heroes | Section 8. | new props: ivory plaque, oar, peg-mallet |
| Village dog | Medium-sized domestic dog, below wolf size (§5 [4]). | vanilla dog (`gaia/fauna_dog_*` or `units/brit/war_dog` actor), reskinned plain |
| Goose | Domestic-looking goose. | **no goose model**; vanilla chicken as stand-in only |
| Pig | Dark, lean pig. | vanilla `fauna_pig` |
| Canoes | Dugouts paddled with willow-leaf oars; war canoe longer with 8–10 paddlers; exchange canoe loaded with pots and baskets. | new (vanilla has no canoe) |
| Map fauna (biome) | Sika deer, sambar, muntjac, wild boar, water buffalo (wild), ducks, geese, rails, carp and snakehead (§5). | vanilla deer and boar; **no water buffalo** (open question), no muntjac |

## 15. Open questions

1. **Hemudu and the production economy (the criteria question).** The design
   follows the brief: a mixed wetland economy where rice fields exist but
   gathering and fishing carry the early game. If the project decides Hemudu
   fails the "production economy" criterion (the reading of [2] and [6]):
   - *Dropped:* the China core shrinks to Yangshao alone, and the items in
     section 11 become Yangshao-only until another southern culture joins.
     The wetland-forager identity (regrowing ponds, acorn camps, water trade)
     would be lost to the mod; nothing else in the selection plays that way.
   - *Recast* as a "complex foragers" civ outside the criteria (a thought
     experiment of the later kind DESIGN.md allows): remove the Rice field and
     the three rice techs, give the Water-chestnut pond the `Field` class and
     a higher limit, keep geese and dogs. Changes needed: section 2 phase 3
     loses its rice content (it would rest on stage-2 building alone);
     balance must be redone, since the late-game food curve depends on the
     fields.
   - *Replaced* by a later, more agricultural Lower Yangtze culture: Majiabang
     is contemporary and no more agricultural (§1, §12 [6]); Songze has plough
     tips but needs a dossier; Liangzhu is excluded as a debated early state.
2. **Ritual building dating** (hypothesis 6): phase 2 or 3.
3. **Lacquer at the window edge**: keep Lacquerware and the vermilion wonder
   posts, or remove them as Layer 3?
4. **Water buffalo**: should Hemudu maps place wild water buffalo as big game
   (bone spades are 40/50 buffalo scapulae, §6)? It needs a new model; cattle
   would be a wrong stand-in.
5. **Pond and camp numbers** (6 ponds, 4 camps with a 40 m territory
   radius, 0.67 food/s regrowth, 0.3 food/s per garrisoned forager) need
   self-play measurement: the risk is a rush on early food, the mirror risk
   a late-game food wall. Proposed test: Petra self-play win rate of Hemudu
   vs Yangshao at 10, 20 and 30 minutes.
6. **Land maps**: without water, Hemudu loses canoes, harpoon use and all
   trade. Should the Landing be buildable on rivers and lakes of most maps
   (map design), or should the civ get a land compensation?
7. **Bridges**: a single-log bridge is attested (§3, §8); 0 A.D. has no
   buildable bridge, and walking over water would need a change to the C++
   engine (terrain passability), which the mod leaves as released: left out.
   No other mechanic of this design needs a C++ change.
8. **Who gathered**: the Forager uses the female citizen template; whether to
   show mixed sexes in art (hypothesis 19).

### AI adaptations

Changes needed in the mod's copy of Petra; the game is not shaped to suit it.

- **Water-chestnut ponds**: build them within 40 m of Storage pits or the
  Village longhouse, up to the limit, and treat them as regrowing fruit with
  at most 3 gatherers, not as fields to saturate.
- **Forager camps**: place them at the territory border next to at least 5
  trees, prefer sites that push the border toward forest, and garrison
  foragers in them for the trickle.
- **Housing**: count the Great longhouse's +5 population when planning Pile
  dwellings.
- **Siege**: treat Adze carpenters as the siege arm when planning attacks on
  structures.
- **Trade**: run Exchange canoes between own or allied Landings, with no
  market and no barter.
- **Pig feasts**: keep 3 pigs alive before researching the feast.
