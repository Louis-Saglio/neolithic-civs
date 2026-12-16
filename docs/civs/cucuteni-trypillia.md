# Cucuteni–Trypillia

Design of the civilisation drawn from the
[Cucuteni–Trypillia dossier](../research/cucuteni-trypillia.md) (cited as §n).
Window: c. 4000–3600 BC, Trypillia BII–C1, the mega-site phase of the Southern
Bug–Dnieper interfluve (§1). Format: [README](README.md#format-of-a-design).
Civilisation code: `tryp`.

Numbers are relative to the vanilla 0 A.D. 0.28 parent template named in each
row, except costs, which are given absolute. Every parent named here exists in
`binaries/data/mods/public/simulation/templates/` of 0.28. Engine mechanisms
used (structure upgrades, entity-count requirements, auras, entity limits and
their `LimitChangers`, markets, health regeneration) exist in vanilla 0.28.
Two mechanics run on JavaScript of the mod (see
[DESIGN](../DESIGN.md#code)): the livestock rule shared with Linear Pottery
(growing cattle and the herd limit, section 5), and aura ranges that
technologies and heroes can widen (*Ritual Vessels*, the Keeper of the
House Fire). No mechanic needs a change to the C++ engine.

## 1. Identity

**The house-builders of the forest-steppe.** Trypillia plays as a civilisation
of houses: the house stores the grain, holds the family, raises pigs, defends
the street from its upper floor, and at the end of its life is burnt on
purpose and becomes a landmark that binds the neighbourhood together. The
settlement grows from a village into concentric rings of houses served by a
hierarchy of assembly halls (one per neighbourhood, one per plaza, and the
Great Assembly House as wonder), and phase 3 is the mega-site itself. The
economy is cattle and grain: small cattle stand among the fields, where their
manure feeds the crops, and oxen haul sledges. Flint is worked at the Work
Camps beside the outcrops. Copper is present but scarce: a few casting technologies and a
capped elite of copper-axe bearers.

- **Strengths**: a strong late economy and population (houses as food
  dropsites, house population raised by burnt-house mounds, manured fields);
  structures very hard to capture (houses, halls and mounds reinforce each
  other); a good melee line (stone, then copper axe-hammers) that also damages
  buildings; exchange open from the start (the Settlement Hall is the market);
  flexible mid-game choices (two-storey houses, house burning, the
  autonomy/centralisation pair).
- **Weaknesses**: slow to build (clay-platform houses take long); wood-hungry
  (houses, halls, the burning rite, the wonder); weak ranged army (bows at
  −10 %, two ranged upgrades only, no slingers); no tower and no stone
  fortification; a single, capped champion type; a weak early army, since
  violence is real but rare in the record (§7); poor barter in phase 1.
- **How it wins**: survive the early game behind its ditch, out-grow the
  opponent from phase 2, and break them in phase 3 with copper-axe bearers and
  massed axe-hammer infantry, backed by houses that shoot and do not fall to
  capture.

## 2. Phases

Phases are the growth of one settlement within the window, not the passage of
time (§1, §3.1).

| Phase | Name | Requirement | Cost | Content | Basis |
|---|---|---|---|---|---|
| 1 | **Village** | — | — | Settlement Hall, Houses, Fields, Cattle Pen, Work Camp, Potters' Kiln, Neighbourhood Hall, Enclosure Ditch; Household Workers, Axe-hammer Warriors, Bowmen, Cattle, Pigs | typical sites ≤ 30–100 ha (§3.1) |
| 2 | **Ringed Settlement** | 6 Houses and 1 Neighbourhood Hall (entity counts, as `phase_town_generic` counts 5 `Village` structures) | 500 food, 500 wood | River Landing; Dart Throwers, Healers, Ox Sledges; two-storey houses; house burning; barter at full price | concentric house circuits, radial streets (§3.1) |
| 3 | **Mega-site** | 3 Neighbourhood Halls and 16 Houses (two-storey houses count, mounds do not) | 750 wood, 400 food, 400 flint | Plaza Hall, Great Assembly House; Copper-axe Bearers, heroes; copper technologies; the autonomy/centralisation pair | mega-sites of 100–340 ha, central mega-structures growing from c. 3800 BC (§3.1, §3.3) |

Phase 3 costs no stone (vanilla `phase_city_generic`: 750 stone, 750 metal):
the culture "did not make use of stone monuments" (§9.5), so its height is paid
in timber, food and flint. The total (1,550) stays close to vanilla's 1,500.

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Settlement Hall | 1 | the civic centre |
| Household Worker | 4 | as vanilla's 4 support units |
| Axe-hammer Warrior | 2 | |
| Bowman | 2 | |
| Dart Thrower | 1 | scout; trainable only from phase 2 |
| Cattle | 2 | in place of the starting chickens: kept for milk and manure, or slaughtered early |

The start matches Linear Pottery's (eight people and two cattle, where Linear
Pottery has a dog as its ninth), so that the two close civilisations start
level.

## 4. Buildings

Eleven buildable structures plus two forms a House can take by upgrade.

| Building | Role (vanilla parent) | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Settlement Hall** | Centre + Exchange (`template_structure_civic_civil_centre`, adds classes `Market`, `Barter`, `Trade` and a land `Market` component) | 1 | Household Worker, Axe-hammer Warrior, Bowman, Spearman, Flint Miner; Ox Sledge and Work Sledge (P2, *Ox Traction*). Phases, *Ox Traction*, *Salt Routes*, *Shell and Copper Exchange*, *Radial Streets*, *Palisaded Bank*, the rank technologies | Cost 500 wood, 100 stone, 250 flint (vanilla 300/300/250); health −10 % (timber and daub, not stone); the market of the civilisation: barter from the start, at a sell price of 0.7 until phase 2, and trade routes to other Settlement Halls and to allied markets; no separate Market building. Footprint about 32 × 28 m: a hall of one and a half house lengths in a yard that shows its roles (storage jars and grinding troughs, a timber stack and a flint heap, a small pen, racks of painted pots) | integrative building with surplus storage, food preparation and decision-making (§3.3, Maidanetske mega-structure 3) |
| **House** | Housing + Food dropsite (`template_structure_civic_house`, adds `ResourceDropsite` food and class `DropsiteFood`) | 1 | Household Worker (P2, *Household Workers*), Pig (*Household Pigs*). House and farming techs | Population 8 (parent 5); cost 120 wood (parent 75); build time 40 s; health 1000; capture points +25 %; garrison 3; footprint 19 × 8 m (the 12.7 × 4.8 m house at ×1.5, beside 3.8 m tall people). No Farmstead exists | rectangular clay-platform house, 61 m² standard; grain kept in vessels on ledges and in bins; no granaries known (§3.2, §5.2) |
| ↳ **Two-storey House** | upgrade of the House (`Upgrade` component, as `structures/cart/house` → `apartment`) | 2, *Upper Floors* | as the House | Upgrade 80 wood, 40 s; population 12; health 1300; garrison 8, infantry as well as support units; shoots arrows: 0 by default, +1 per garrisoned ranged infantry, at most 4, at the sentry tower's range and rate (60 m, every 3.5 s), so that Bowmen inside are not outranged by Bowmen outside; same footprint; still a food dropsite | painted clay models of two-storey houses; full storeys disputed (§3.2, §12) — *hypothesis* for the arrows |
| ↳ **Burnt House Mound** | upgrade result of either House form (`template_structure`) | 2 | — | "Burn the House": 100 wood and 20 s (Two-storey: 150 wood, 30 s); the house's population, garrison and dropsite are lost. Health 1500, capturable, subject to territory decay like any structure; class `BurntHouse`. Aura *Remembered House* (40 m, not stacking): own Houses +1 population; own Houses, Halls and Pens +20 % capture points and +50 % capture-point regeneration; Workers +15 % build rate. Three mounds are the wonder's requirement | deliberate burning at the end of a house's life over ~70 generations; burning took up to ten times the timber of building; ~9 % of burnings left a mound that became a landmark; rituals at the ruin (§3.1, §9.1) |
| **Field** | Crops (`template_structure_resource_field`) | 1 | — | Crops shown: emmer, einkorn, barley, pea. Manured by the Cattle (*Manuring*). One worker (parent five) on the parent's 28 × 28 m and 22 × 22 m obstruction: about 480 m² of ground per worker (parent about 100); cost 40 wood (parent 100), build time 20 s (parent 50) | §5.1 |
| **Ploughed field** | Crops (`template_structure_resource_field`) | 2 (*Ox-drawn Ard*) | — | Long strips of emmer, barley and peas turned by an ard, 56 × 28 m (obstruction 50 × 22 m) for two workers: about 550 m² of ground each; two together gather 15 % faster each (`DiminishingReturns` 1.3), one alone as on a Field; cost 80 wood, build time 40 s, health 400. More food per worker for more ground: small Fields pack near the dropsites, Ploughed fields go farther out | §5.1 (plough disputed: *hypothesis*), §8 (ox traction) |
| **Cattle Pen** | Livestock (`template_structure_resource_corral`) | 1 | Cattle, Pig. Animal techs | 100 wood; takes up to 8 animals in as shelter from a raid and gives nothing for it (no garrison trickle) | intensive household cattle keeping in restricted pastures inside the settlement (§5.2) |
| **Work Camp** | Wood, stone and flint dropsite (`template_structure_economic_storehouse`) | 1 | Flint Miner; wood, stone, flint and capacity techs; stone axe and flint point techs | 100 wood; receives wood, stone and flint, like every storehouse; trains Flint Miners at the outcrop; a knapping floor beside the timber stack | no storehouse building is known; work was done in houses and pits — *hypothesis* (a dropsite is needed by the mechanics); flint extraction at Bodaky and the Bila Hora mines (§5.3) |
| **Potters' Kiln** | Craft (`template_structure_military_forge`) | 1 | Pottery, clothing and copper techs | Cost 180 wood (parent 200 wood) | a communal multi-channel kiln at Maidanetske; dozens to 100+ kilns per mega-site, scattered through neighbourhoods; ceramic crucibles and a casting mould (§3.1, §6, §5.3) |
| **Neighbourhood Hall** | Military training + Worship (`template_structure_military_barracks`, adds class `Temple` and the temple's garrison healing) | 1 (Healer and Dart Thrower P2) | Axe-hammer Warrior, Bowman, Spearman, Dart Thrower, Healer. Social, healing and ritual techs | Cost 300 wood, 100 stone; footprint about 26 × 12 m. Aura *Neighbourhood* (50 m, not stacking): own Houses +25 % capture points. Keeps the barracks' experience trickle for garrisoned infantry. No separate Temple or Barracks exists | assembly houses, 0–3 per quarter, 120–475 m², integrative buildings for joint decisions, ritual and non-ritual activities; "temple" is a Ukrainian-school label for them (§3.3, §11) |
| **Enclosure Ditch** | Defence (`template_structure_defensive_wall_*`, wall set as `structures/wallset_palisade`) | 1 | — | A ditch and bank. Long piece 24 food, 6 wood, health 1050 (medium and short pieces in proportion); a **Causeway** piece, 12 food, no garrison, no arrows, an opening that cannot be closed (no gate in any source, §3.4); plain ditch ends where other walls have towers. Not capturable; damage as any wall, halved from the ditch side. *Palisaded Bank* (phase 2) doubles the health of every piece (long piece 2100) | perimeter ditch at Nebelivka, causewayed enclosure of segmented pits at Maidanetske; palisades per Videiko (contested) (§3.4) |
| **River Landing** | Water (`template_structure_military_dock`) | 2 | Dugout Canoe | Cost 100 wood (parent 200); trains fishing canoes only: no warship | rivers fished (§5.2, §8); boats not attested — *hypothesis* |
| **Plaza Hall** | Elite (`template_structure_military_fortress`) | 3 | Copper-axe Bearer, Stone-mace Bearer, heroes. *Copper Ornament Hoards*, the autonomy/centralisation pair | Cost 600 wood, 150 stone, 150 flint (parent 300 wood, 600 stone); health −30 %; no default arrows (garrison arrows only); each Plaza Hall raises the Copper-axe Bearer limit by 6; footprint about 34 × 16 m | central main-plaza mega-structures, average c. 500 m² in region A, growing from c. 3800 BC as decision-making centralised (§3.3) |
| **Great Assembly House** | Monument (`template_structure_wonder`) | 3 | *Gathering of the Many* | See section 9 | the Nebelivka mega-structure, 60 × 22 m (§3.3) |

**Roles merged.** Market into the Settlement Hall; Barracks and Temple into
the Neighbourhood Hall; Farmstead (food dropsite) into the House; flint working
into the Work Camp. A separate flint camp would cost more and take fewer
resources than the Work Camp, the territory of every building already reaches
out, and trade with a camp inside the territory pays almost nothing (the gain
grows with the square of the distance: 2 resources per trip at 160 m).
Merging keeps
the role count of a 0 A.D. civilisation while making the hall and the house
the two institutions of the culture (§3.3, §9.5).

**Materials** (values and fire: [cores.md](cores.md#materials-and-fire)).
The Houses and the Halls are clay: thick daub over split timber on clay
floors, which burns much less than thatch (a house did not burn hot enough
by accident, §9.1), so that five torches take about two and a half times as
long on a House as on a Linear Pottery longhouse. The Work Camp, the Cattle Pen and
the River Landing are timber; the Enclosure Ditch, the Potters' Kiln and
the Burnt House Mound are earth.

**Burning in numbers.** A House costs 120 wood and holds 8 people; burning it
costs 100 wood more and its 8 places. A mound gives +1 population to every
House within 40 m: eight Houses around a mound give back the lost places, and
the rite's 100 wood is repaid in places (a new House gives 8 for 120 wood)
from about fifteen Houses in range, about what a 40 m disc holds; *Deposition
Rites* (+2 a House) halves that, and *Ritual Vessels* (60 m) brings more
Houses in range. The rest of its value is the capture resistance and
building speed nearby, and the wonder's requirement.

## 5. Units

| Unit | Role (vanilla parent) | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Household Worker** (female and male) | Support worker (`template_unit_support_female_citizen`) | knife | 1 | Settlement Hall; Houses (P2, *Household Workers*) | As parent | houses built and plastered by household labour (five people, four weeks in the Talianky experiment) (§3.2) |
| **Axe-hammer Warrior** | Melee soldier (the axe-man of the cores, `template_core_infantry_axe`) | stone shaft-hole axe-hammer | 1 | Settlement Hall, Neighbourhood Hall | Cost 40 food, 24 wood, 20 stone, 8 s (core 50, 30, 25 and 10 s: numbers rather than quality); fells trees and builds the Enclosure Ditch, no other work. | sandstone shaft-hole axes, axe-hammers, mace heads; lethal blows to the head with stone or copper tools at Verteba (§6, §7) |
| **Bowman** | Citizen ranged (the bowman of the cores, `template_core_infantry_bowman`, from `template_unit_infantry_ranged_archer`) | bow, flint arrowheads | 1 | Settlement Hall, Neighbourhood Hall | Cost 40 food, 32 wood, 8 flint, 8 s; meat 1.03 (core 0.9: hunting gave more than half the meat early on); no melee. | few arrowheads at Nebelivka and Kamianets-Podilskyi; bow inferred from them (§6, §7, §11) |
| **Dart Thrower** | Citizen ranged skirmisher (the dart thrower of the cores, `template_core_infantry_dart`, from `template_unit_infantry_ranged_javelineer`) | flint-tipped darts | 2 | Neighbourhood Hall | Cost 40 food, 32 wood, 12 flint, 8 s; vision +20 %; no melee, hunts. | dart tips per Videiko (§7) — role and runner speed are *hypothesis* |
| **Spearman** | Spearman (the spearman of the cores, `template_core_infantry_spear`) | flint-tipped thrusting spear | 1 | Settlement Hall, Neighbourhood Hall | Cost 40 food, 32 wood, 8 flint, 8 s; the best basic melee fighter (reach 4.5 m); hunts. | flint spear points in Videiko's list (§7, §11), *interpretive*: the basis of the Dart Thrower |
| **Copper-axe Bearer** | Champion melee (the champion axe-man of the cores, `template_core_champion_axe`) | cast copper hammer-axe or axe-adze | 3, *Crucible Casting* | Plaza Hall | Cost 100 food, 50 wood, 60 flint; health and attack −10 % (weaker champions); capped: 6 per Plaza Hall, +4 while the Axe-bearer lives (category `CopperAxe`). | 85+ copper hammer-axes, flat axes and axe-adzes, near-pure copper; axes as "symbols of power"; copper present but scarce (§2, §6, §7) |
| **Stone-mace Bearer** | Second champion melee (the champion mace-bearer of the cores, `template_core_champion_mace`) | pear-shaped stone mace head on a stout haft | 3 | Plaza Hall | Cost 80 food, 40 wood, 100 stone: stone, not copper, so it is not capped; health and attack −10 %; capture +50 %. | mace heads and battle axes, several hundred after Videiko (§6); axe-hammers as symbols of power (§7); their reading as weapons *interpretive* |
| **Healer** | Healer (the healer of the cores, `template_core_support_healer`, from `template_unit_support_healer`) | — | 2 | Neighbourhood Hall | Cost 100 food, 20 stone (parent 100 food, 30 metal); heal rate −10 % | no healing practice attested; inflammatory lesions at Kosenivka (§4) — *hypothesis* |
| **Ox Sledge** | Trader (the draught trader of the cores, `template_core_trader_draught`, from `template_unit_support_trader`) | — | 2, *Ox Traction* | Settlement Hall | Pulled by two oxen; cost 100 food, 80 wood (vanilla 100 food, 80 metal); walk speed −20 %, trade gain +25 % (the income of a vanilla trader), health 150 (+50 %). Trade pays between two Settlement Halls at least 200 m apart or with an ally's market (the gain grows with the square of the distance) | traction pathologies on cattle bones, sledge models with ox heads; cattle-drawn sledges proposed for salt (§8); wheel absent as practice (§11) |
| **Flint Miner** | Specialist worker (the flint miner of the cores, `template_core_support_flint_miner`, from `template_unit_support_civilian`) | antler pick, bag of nodules | 1 | Settlement Hall, Work Camp | Cost 60 food, 20 wood; flint 0.85 a second (soldiers 0.5), stone 0.55, poor at food and wood; does not fight; builds the Work Camp only, which trains him at the outcrop | Bodaky, a site given over to flint extraction, and the mines of Bila Hora (§5.3) |
| **Work Sledge** | Mobile dropsite (`template_unit_support_wagon`) | — | 2, *Ox Traction* | Settlement Hall | Wood, stone and flint (not food: every House takes food); cost 80 food, 60 wood, 1 population; walk speed 4.0 (Yamnaya Ox wagon 4.5); the Ox Sledge loaded with split logs and stone blocks | draught cattle and sledge models with ox heads (§8); hauling timber and stone by sledge *hypothesis* |
| **Dugout Canoe** | Fishing boat (`template_unit_ship_fishing`) | — | 2 | River Landing | Health −30 %; carries 5 people; Linear Pottery's canoe and model (a log boat, no sail) | river fishing (§5.2); boat type not attested — *hypothesis* |
| **Cattle** | Kept animal (`template_core_cow`) | — | 1 | Cattle Pen | Small-bodied: cost 120 food; born carrying 120 food, grows by 2 food every 8 s to 240 (8 minutes); alive, gives 2 food per 5 s wherever it stands (milk); its carcass rots while nobody butchers it (after a minute, 5 food a second); with *Manuring*, carries the manure aura; the herd is limited to one head per 5 population, at least 2 | cattle the most abundant species, small, for milk, meat, traction; manure "much more important than meat" (§5.2) |
| **Pig** | Slaughter animal (`template_core_pig`) | — | 1 | Cattle Pen; Houses (*Household Pigs*) | Cost 60 food, 30 s; carries 150 meat at once; does not grow | pigs fed on household waste (§5.2) |
| **Herd dog** | Scout and guard dog (the herd dog of the cores, `template_core_herd_dog`) | bite | 1 | Cattle Pen | As the core: 40 food, health 80, a bite that holds; goes for dogs first | not reported in the sources read; every farming neighbour kept dogs: *hypothesis* |
| **Speaker of the Assembly** | Hero (`template_unit_hero_infantry_maceman`) | stone mace | 3 | Plaza Hall | see section 8 | archetype |
| **Axe-bearer** | Hero (`template_unit_hero_infantry_axeman`) | copper hammer-axe | 3 | Plaza Hall | see section 8 | archetype |
| **Keeper of the House Fire** | Hero healer (`template_unit_hero_healer`) | — | 3 | Plaza Hall | see section 8 | archetype |

Seventeen trainable entities (twelve human or vehicle types, two animals,
three heroes). The Spearman rests on the reading of flint spear tips (§7,
§11, *interpretive*) that the Dart Thrower rests on; with no cavalry in the
mod its bonus is against dogs and runners. No slinger (not attested, §11), no cavalry (DESIGN rule), no
siege engine (README rule), no dog (not covered by the dossier, §5.2), no
warship. Sheep and goats are kept (§5.2) but not trainable: beside the Pig
they have no role of their own until a textile resource exists
([DESIGN](../DESIGN.md), proposals under discussion).

**Livestock.** Trypillia shares the livestock rule of Linear Pottery: a kept
animal grows while it lives and gives milk without a building, a slaughter
animal gives its food at once, and the herd is limited by the population that
tends it. Trypillia's kept animal is smaller (cost and supply ×0.8) and its
living cow is worth more by its manure than by its milk (section 6, Cattle
Pen).

## 6. Technologies

Sixty-three technologies. Each starts from what it changes in a game
([DESIGN](../DESIGN.md#technologies)); its name and icon come from the
dossier. "Basis" gives the dossier section, or *hypothesis*.

**Gathering lines.** One line per resource, a tier per phase, each tier
+20 % (multiplied: ×1.2, ×1.44, ×1.73), each requiring the one before and
taking its button (`supersedes`). A tier is priced to pay back its cost in
about 3 minutes on grain, 3.5 on wood and 4 to 5 on flint and stone with the
gatherers a village has on that resource in that phase, so that the main
resource's line comes first and the rest follows the player's own economy.
Payback = cost ÷ (gatherers × rate × 0.2 × earlier tiers), with the rate
after walking (grain 0.95 of the template's, beside the House dropsites;
others 0.8):

| Resource | Gatherers (phase 1 / 2 / 3) | Rate |
|---|---|---|
| Grain | 10 / 20 / 25 workers | 0.5 |
| Wood | 9 / 15 / 22 workers and Axe-hammer Warriors | 0.68 (0.7 and 0.63) |
| Flint | 2 / 4 / 5 Flint Miners and 1 / 3 / 6 workers | 0.85 and 0.35 |
| Stone | 3 / 4 / 10 workers | 0.35 |

The counts are those of the AI's games (`tools/run.py` reports, minutes 5 to
40) rounded up where it farms less than a player would.

**Weapon lines.** One technology per soldier type, +20 % attack (about +10 %
fighting value, by the √(health × damage) rule); priced to be worth it from
20 to 26 soldiers of the type. Stone and flint weapons are made at the Work
Camp, copper ones at the Potters' Kiln. The axe-hammer, the culture's
weapon of note, has the only two-tier line (sandstone, then copper); the
ranged lines stay short (weak ranged army, section 1).

### Settlement Hall

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Ringed Settlement | 1→2 | 500 food, 500 wood | phase 2 (requirement in section 2); barter sell price back to 1.0 | §3.1 |
| Mega-site | 2→3 | 750 wood, 400 food, 400 flint | phase 3 | §3.1, §3.3 |
| Ox Traction | 2 | 200 food, 100 wood | unlocks the Ox Sledge and the Work Sledge; Houses −10 % build time (timber hauled by sledge) | draught cattle, sledge models (§8) |
| Salt Routes | 2 | 150 food, 100 wood | trade gain +15 % | salt from the Carpathian piedmont or the Black Sea limans (§5.3) |
| Shell and Copper Exchange | 3, after Salt Routes | 300 food, 200 flint | trade gain +15 %; barter buy price −10 % | Spondylus in hoards; the copper hoard and smelting pit of Kamianets-Podilskyi (§5.3, §10) |
| Radial Streets | 2 | 200 wood | Settlement and Neighbourhood Halls gain an aura (60 m, not stacking): own units +10 % walk speed, so that defenders gather faster in the village | ~50 radial streets at Nebelivka, a ring corridor ~100 m wide at Maidanetske (§3.1, §8) |
| Palisaded Bank | 2 | 200 wood | Enclosure Ditch pieces +100 % health | palisades at Maidanetske and Nebelivka per Videiko, contested (§3.4) |
| Men of the Quarter | 2 | 600 food, 400 stone | Axe-hammer Warriors trained at the Advanced rank | neighbourhoods of 3–25 houses and their assembly houses (§3.1, §3.3) |
| Symbols of Power (replaces the above) | 3 | 1000 food, 600 stone | Axe-hammer Warriors trained at the Elite rank | several hundred battle axes, axe-hammers as symbols of power, after Videiko, *interpretive* (§6, §7) |
| Game Hunters | 2 | 600 food, 400 flint | Bowmen trained at the Advanced rank | more than half of the meat from hunting early on, game at some sites later (§5.2) |
| Fights between Villages (replaces the above) | 3 | 1000 food, 600 flint | Bowmen trained at the Elite rank | Videiko's "fought among themselves", unbacked by excavation, **debated**; lethal blows on the Verteba skulls (§7) |
| Herd Guards | 2 | 600 food, 400 flint | Spearmen trained at the Advanced rank | cattle kept inside the settlement, flocks pastured outside (§5.2) |
| Ring Defenders (replaces the above) | 3 | 1000 food, 600 flint | Spearmen trained at the Elite rank | most models explain the mega-sites by defence (§3.4) |
| Runners of the Streets | 2 | 600 food, 400 flint | Dart Throwers trained at the Advanced rank | ~50 radial streets at Nebelivka (§3.1, §8) |
| Gathering the Villages (replaces the above) | 3 | 1000 food, 600 flint | Dart Throwers trained at the Elite rank | the mega-sites as seasonal assembly places, Nebbia et al.'s proposal (§3.3) |

The last eight are the rank technologies of every civilisation of the mod
(prices, rank effects and mechanism: [cores.md](cores.md#rank-technologies)),
one chain per citizen soldier. They stand in the Settlement Hall, which
trains three of the four soldiers.

### House

Farming was a household matter (grain kept in the house, §5.2), so the
farming technologies are researched in any House and the Settlement Hall's
queue stays free for workers.

| Technology | Phase | Cost | Effect | Payback, basis |
|---|---|---|---|---|
| Flint Sickle Inserts | 1 | 125 food, 50 flint | workers +20 % grain gather | 3.1 min; sickles with several small flint inserts, sickle gloss (§6) |
| Long Serrated Sickle Blades | 2, after Flint Sickle Inserts | 250 food, 150 flint | workers +20 % grain gather | 2.9 min; later sickles with a single serrated blade up to 20 cm (§6) |
| Stubble Burning | 3, after Long Serrated Sickle Blades | 400 food, 200 wood | workers +20 % grain gather | 2.9 min; burnt straw and chaff after harvest imply stubble-burning (§5.1); the ash as a fertiliser is the game's reading |
| Fruit and Nut Gathering | 1 | 100 wood | workers +30 % fruit gather | 3.5 min with 2 gatherers; wild apple, pear, cherry, sloe, hazel, acorn, wild grape (§5.1) |
| Ox-drawn Ard (pair with *Manuring*) | 2, after Ox Traction | 300 wood, 200 food | unlocks the Ploughed field (section 4); excludes *Manuring* | plough disputed: possible, undocumented (§5.1, §11) — *hypothesis*; oxen hauled sledges (§8) |
| Household Pigs | 2 | 200 food, 100 wood | Houses train Pigs. Phase 2 and this price because a House that trains pigs and receives their meat gives a worker 0.6 food/s without walking, more than a Phase 1 field (0.5) and without a Cattle Pen | pigs fed on household waste (§5.2) |
| Household Workers | 2 | 200 food, 150 wood | Houses train Household Workers | the house as the culture's institution, "intensification of the house" (§9.5, §3.2) |
| Clay Platforms | 1 | 100 wood | Houses +4 fire resistance (clay 7 → 11: five torches take about 245 s on an empty House instead of 160), +1 garrison | the *ploshchadka*: clay floor up to 25 cm thick on logs (§3.2); the halls stand at ground level (§3.3), so Houses only |
| Repainted Floors | 2, after Clay Platforms | 100 food, 150 wood | Houses and Halls +4 fire resistance (an empty House: about 370 s) | red floor plaster repainted from time to time; ovens with three to five coats of plaster (§3.2) |
| Horned Façades | 2 | 100 food, 150 wood | herd limit one Cattle per 4 population instead of 5 (at 100 population, 25 head instead of 20: about 2 food/s more milk) | house models with wooden cattle-horn façades (§3.2); cattle the most abundant animal (§5.2) |
| Upper Floors | 2 | 200 wood, 100 stone | unlocks the Two-storey House upgrade | two-storey house models; storeys disputed (§3.2, §12) |

Grain chain: 1.2 × 1.2 × 1.2 = 1.73, × 1.15 for either *Manuring* or two
workers together on a Ploughed field (1.99). Trypillia's edge in farming is
that every House, from the first, is a food dropsite beside the fields
(Linear Pottery's full longhouse is one too, from its third stage), not the
rate.

**The farming pair.** *Manuring* and *Ox-drawn Ard* exclude each other
(`pair_tryp_farming`): the dossier's disagreement on the intensity of
farming (§5.1) made a choice. Manured plots keep the village compact, the
fields small and near the Houses, with the herd standing among them (open to
a raid); ploughed fields give the same +15 % without the cattle, on more
ground, farther out. Each button tells that it excludes the other.

### Neighbourhood Hall

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Joint Decision-making | 2 | 100 food, 100 wood | Settlement, Neighbourhood and Plaza Halls −20 % research time | assembly houses as places of joint decision-making (§3.3) |
| Neighbourhood Muster | 2 | 200 food, 100 wood | Neighbourhood Halls −20 % training time: the numbers of a civilisation of cheap soldiers come faster | neighbourhoods of 3–25 houses (§3.1) — mustering *hypothesis* |
| Hearth Care | 2 | 150 food, 50 wood | each person inside a House or a Hall adds 8 to its fire resistance instead of 5 (one worker inside an empty House: 21 % of the fire comes through instead of 28 %) | up to 90 % of dwellings had an oven or hearth (§3.2); putting out fires *hypothesis* |
| Figurine Sets | 2 | 150 food | units garrisoned in Houses and Halls heal +1 health/s | complete figurine sets in "shrines", some showing age or a medical condition (§9.2) — healing *hypothesis* |
| Herbal Remedies | 2 | 200 food, 50 flint | Healers −20 % heal time | *hypothesis* |
| Deposition Rites | 2 | 200 food, 100 wood | the *Remembered House* aura gives Houses in range +1 more population (+2 in all; a second aura of the mound, `tryp_deposition_rites`) | objects deposited in the house before burning (§9.1) |
| Rites at the Ruin | 3 | 300 food | the *Remembered House* aura also gives own units +0.5 health/s | later rituals at the burnt ruin with animal bones (§9.1) |

### Potters' Kiln

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Multi-channel Kiln | 1 | 100 wood | Kiln −20 % research time | the communal three-channel kiln of Maidanetske (§3.1) |
| Storage Jars | 1 | 50 food, 75 wood | workers +5 food capacity (grain +5 %, fruit +15 % with the walks of phase 1: 4.3 min) | grain stored in large clay vessels (§5.2) |
| Polychrome Painted Ware | 2 | 150 food, 100 wood | Ox Sledges +10 % trade gain; barter sell price +10 % | painted pottery moved west to east, some as "ritual gifts" (§5.3, §6) |
| Ritual Vessels | 3 | 200 food, 100 flint | *Remembered House* auras radius +50 % | binocular vessels, pear-shaped vessels with horned lids, miniature vessels in the mega-structure (§6, §9.2) |
| Hide Garments | 2 | 100 food, 50 wood | infantry +1 hack, +1 pierce resistance (about +5 % fighting value: worth it from 34 soldiers) | tanning in the Kamianets-Podilskyi ditch, hide scrapers (§4) — protective use *hypothesis* |
| Layered Woven Cloth | 3, after Hide Garments | 200 food, 100 wood | infantry +1 pierce resistance | loom weights, spindle whorls, tabby and rep weaves (§4) — protective use *hypothesis* |
| Crucible Casting | 3 | 300 wood, 200 flint | unlocks Copper-axe Bearers and *Cast Copper Axe-heads* | smelting/casting pit with 40 crucible fragments at Kamianets-Podilskyi; casting mould at Tashlyk (§5.3) |
| Cast Copper Axe-heads | 3, after Sandstone Shaft-hole Axes and Crucible Casting | 200 food, 200 flint | Axe-hammer Warriors, Copper-axe Bearers and the Axe-bearer +20 % attack (worth it from 50 warriors, or 20 bearers) | copper hammer-axes and flat axes (§6) |
| Forged and Annealed Copper | 3, after Crucible Casting | 150 food, 150 flint | Copper-axe Bearers and the Axe-bearer +20 % hack, +1 hack resistance | axe heated to 900–1000 °C and forged with 80–90 % compression (§5.3) |

### Work Camp

| Technology | Phase | Cost | Effect | Payback, basis |
|---|---|---|---|---|
| Polished Stone Axes | 1 | 150 food, 50 stone | workers and Axe-hammer Warriors +20 % wood gather | 3.4 min; polished stone axes and adzes (§5.3, §6) |
| Wedge-split Timber | 2, after Polished Stone Axes | 300 food, 100 stone | the same, +20 % | 3.4 min; daub with imprints of split ash and oak timbers (§3.2) |
| Copper Axes and Adzes | 3, after Wedge-split Timber | 450 food, 250 flint | the same, +20 % | 3.4 min; copper flat axes and axe-adzes (§6) |
| Volhynian Flint | 1 | 50 food, 50 wood | workers and Flint Miners +20 % flint gather | 5.1 min; Cretaceous Volhynian flint, carried to the Dnieper (§5.3) |
| Prepared Long-blade Cores | 2, after Volhynian Flint | 125 food, 75 wood | the same, +20 % | 3.9 min; core sizes grew from 5–8 to 20 cm; long blades from Bodaky (§5.3, §6) |
| Flint Mines | 3, after Prepared Long-blade Cores | 200 food, 150 wood | the same, +20 % | 4.0 min; flint mines of Bila Hora (§5.3) |
| Hammerstones | 1 | 50 wood | workers and Flint Miners +20 % stone gather | 5.0 min; querns, hammerstones and polished axes (§6) |
| Ground-stone Working | 2, after Hammerstones | 50 food, 30 wood | the same, +20 % | 5.0 min; querns, hammerstones, polished and shaft-hole axes; ground-stone sources unknown (§5.3, §6) |
| Ore Crushers | 3, after Ground-stone Working | 150 food, 100 wood | the same, +20 % | 5.2 min; "ore crushers, raw metal pieces and copper-processing tools" (§5.3) |
| Leather Carrying Bags | 2 | 300 food, 200 wood | workers +5 capacity for every resource (wood about +15 % at 40 m from a dropsite, grain about +5 %: 3.8 min) | tanning attested (§4) — bags *hypothesis* |
| Sandstone Shaft-hole Axes | 1 | 100 food, 60 stone | Axe-hammer Warriors +20 % attack (worth it from 20 warriors): the early army of a civilisation that must win early | sandstone shaft-hole axes (§5.3, §6) |
| Flint Spear Points | 2 | 100 food, 100 flint | Spearmen +20 % attack (from 26 spearmen) | flint spear tips in Videiko's list (§7), *interpretive* |
| Flint Arrowheads | 2 | 100 food, 100 flint | Bowmen +20 % attack (from 26 bowmen) | flint arrowheads and dart tips (§6, §7) |
| Retouched Projectile Points | 2 | 100 food, 100 flint | Dart Throwers +20 % attack (from 25 dart throwers) | retouched blades and points (§6) |

The stone axe and flint point technologies stand here and not at the
Potters' Kiln, the forge: stone axes and flint points were not made in
kilns (section 13), where the Work Camp has the knapping floor and the
ground-stone working area. The stone line is the cheapest: stone pays for
the axe-hammers, the halls and the Stone-mace Bearers, while phase 3 and the
wonder cost no stone.

### Cattle Pen

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Intensive Cattle Keeping | 1 | 100 food | Cattle and Pigs −25 % train time | intensive household cattle keeping at Maidanetske (§5.2) |
| Manuring (pair with *Ox-drawn Ard*) | 2 | 250 food, 100 wood | each Cattle carries an aura (25 m, not stacking): Workers +15 % grain gather; excludes *Ox-drawn Ard* | manuring "on a scale tied to livestock"; manure "much more important than meat" (§5.1, §5.2) |
| Milking | 2 | 200 food, 100 wood | Cattle milk +0.5 (2.5 food per 5 s) | cattle for milk (§5.2) |

With *Manuring* the herd stands among the fields, visible and raidable, and the
same animal is worth something different in each of the two close
civilisations: milk for Linear Pottery, manure for Trypillia.

### Plaza Hall

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Neighbourhood Autonomy (pair, excludes the next) | 3 | 400 food, 300 wood | Neighbourhood Halls −25 % train and research time; the *Neighbourhood* aura also gives Houses +25 % capture-point regeneration | heterarchical reading: neighbourhood-level autonomy, bottom-up plan (§2, §3.3, Chapman) |
| Central Assembly (pair) | 3 | 400 food, 300 flint | Plaza Halls −25 % train time; all gather rates +5 %; **Houses −15 % capture points** | centralisation of decision-making in the late mega-structures, linked with growing inequality and the break-up of the large sites (§2, §3.3, §12, Hofmann) |
| Copper Ornament Hoards | 3 | 75 food, 75 flint | Copper-axe Bearers +1 hack and +1 pierce resistance, −20 % training time | the Kamianets-Podilskyi copper hoard of 2,050 objects; copper plates sewn on clothes (§4, §10) |

The pair puts the dossier's main disagreement into the player's hands as a
choice of play, without labelling either reading as true: autonomy is the
defensive, broad option; centralisation is the stronger economy with a built-in
weakness, as Hofmann et al. tie centralisation to the end of the mega-sites.

### Great Assembly House

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Gathering of the Many (`wonder_population_cap`) | 3 | as vanilla | population cap +20 % (vanilla effect) | the largest population agglomerations of 4th-millennium Europe (§3.1) |

**Count**: Settlement Hall 15, House 11, Neighbourhood Hall 7, Potters' Kiln 9,
Work Camp 14, Cattle Pen 3, Plaza Hall 3, Great Assembly House 1: **63**. A
building's panel shows ten buttons, a technology that replaces another
sharing its button (`tools/check_assets.py` checks it): the Work Camp shows
eight, the House eight.

## 7. Civilisation bonuses

1. **House-held stores.** Houses are food dropsites; there is no Farmstead.
   Fields go around the house rings and food walks a short way. *Damped* by the
   House's 40 s build time and 120 wood cost, and because a raid that burns
   houses takes dropsites with it. (§5.2: grain in vessels and bins, no
   granaries; §3.2.)
2. **Burning the house.** Houses can be burnt into Burnt House Mounds (section
   4). The rite trades a house for neighbourhood population, cohesion
   (capture resistance) and building speed nearby; the wonder needs three
   mounds. *Damped*: the aura does not stack, the house's population and
   dropsite are lost, and the mound can be captured or decay with its
   territory. (§9.1, §3.1.)
3. **Cattle at the door.** Small cattle (120 food, grown to 240) give milk
   and, with *Manuring*, manure the fields they stand among. *Damped*: the
   herd limit (one head per 5 population), the manure aura does not stack,
   and the herd stands in the open. (§5.1, §5.2.)
4. **Team bonus: Painted gifts.** Allied traders +10 % trade gain. (§5.3:
   painted pottery moved as "ritual gifts" across the culture.)

## 8. Heroes

No individual is known by name or rank (§10). The three heroes are archetypes,
each from an attested practice; only one may be alive at a time.

| Hero | Archetype from | Parent | Effect |
|---|---|---|---|
| **Speaker of the Assembly** | joint decision-making in assembly houses (§3.3) | `template_unit_hero_infantry_maceman`, attack −25 % | Global aura *Consensus*: technologies −15 % research time. Range aura (50 m): own structures +50 % capture-point regeneration. |
| **Axe-bearer** | copper and stone axe-hammers as "symbols of power" (§7, Videiko's reading) | `template_unit_hero_infantry_axeman` | Range aura (40 m): melee infantry +15 % attack, champions +1 hack resistance. While alive: Copper-axe Bearer limit +4. |
| **Keeper of the House Fire** | the deliberate burning of houses and the rituals around it (§9.1) | `template_unit_hero_healer` | Heals like the parent. Global: burning a house −50 % wood and time (the upper-floor upgrade too: every upgrade of a House is paid through one engine value); *Remembered House* aura radius +25 %. |

## 9. Wonder

**Great Assembly House**, the Nebelivka mega-structure: 60 × 22 m (1,320 m²),
standing at one of the main entrances, internal features like a house (podium,
platforms, bin), finds of miniature vessels, clay tokens and a gold hair
ornament (§3.3).

- Parent `template_structure_wonder`. Cost 1,800 wood, 800 food, 200 stone,
  700 flint (vanilla 1,000 wood, 1,500 stone, 1,000 metal; same 3,500 total,
  moved away from stone, §9.5).
- Requirement: phase 3 and **three Burnt House Mounds**
  (`Identity/Requirements/Entities`).
- Keeps the vanilla wonder's trickle and the *Gathering of the Many* tech.
- Aura (global): Houses +2 population (still bound by the population cap) and
  all structures +20 % capture points.

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| Defence tower | **Absent**: no towers, bastions or gates in any source (§3.4) | Two-storey Houses shoot arrows when bowmen garrison them (dispersed defence through the rings); Settlement Hall keeps its arrows; houses, halls and mounds resist capture; the cheap Enclosure Ditch |
| Stone walls, stone fortress | **Absent** (no stone architecture, §9.5, §11) | the Enclosure Ditch, plain from phase 1, doubled by *Palisaded Bank*; the Plaza Hall trains the elite but is not a fort (no default arrows, health −30 %) |
| Separate Barracks, Temple | **Merged** into the Neighbourhood Hall (§3.3, §11: temples not attested) | built from phase 1, so a 0 A.D. player finds military training at once |
| Market | **Merged** into the Settlement Hall (§3.3) | barter from phase 1 (at a reduced sell price), trade routes between Settlement Halls and with allied markets |
| Farmstead | **Merged** into the House (§5.2) | civilisation bonus 1 |
| Cavalry (raid, hunt, scout) | **Absent** (DESIGN rule; riding not attested, §11) | Dart Thrower (fast, far-seeing), Bowman (+15 % meat gather), a starting Dart Thrower as scout; the Spearman answers the raiders of the other civilisations |
| Siege | **Absent** (README rule) | every soldier's torch, and axes on palisades ([cores.md](cores.md#materials-and-fire)); capture |
| Slinger | **Absent** (sling not attested, §11) | Bowmen and Dart Throwers |
| Warships | **Absent** (boats not attested, §8) | Dugout Canoe for fishing and short crossings; on water maps the civilisation is weak by design |
| Dogs | **Absent** (dogs not covered by the sources read, §5.2) | — |
| Second champion | filled by the **Stone-mace Bearer** (stone, not capped) | — |

## 11. Common core

Core: Fertile Crescent → Europe (Çatal Höyük, Linear Pottery, Cardial,
Cucuteni–Trypillia, Neolithic Orkney); content in [cores.md](cores.md).

**Taken from the core**: Field (with barley), Cattle, pottery (the Potters'
Kiln), Polished Stone Axes, Layered Woven Cloth (plant-fibre cloth), Bowman,
Household Worker. The quern is folded into *Flint Sickle Inserts*. Sheep are
kept (§5.2) but wait for their own role (section 5).

**Shared with Linear Pottery as values, not only as items**: the livestock
rule (kept animal, slaughter animal, herd limit by population; section 5),
the Bowman's cost (50 food, 40 wood, 10 flint), the Healer's cost (100 food,
20 stone), the first dairy technology (+0.5 milk), the +5 capacity technology, the Dugout Canoe (carries 5), the
ditch-and-bank values with a palisaded form, and the shared absences (no
tower, no cavalry, no sling, no sail, no siege engine, no stone wall).

**Unique to Trypillia** (absent or not attested in every sibling dossier):
copper (casting, champions, copper axes); draught cattle and the Ox Sledge;
the house-burning rite and its mounds; the hierarchy of assembly halls;
two-storey houses; houses as food dropsites from phase 1; manure as the
product of the living cow; the mega-site phase; the autonomy/centralisation
pair.

**Lacks from the wider core**: no boat beyond a canoe (Cardial and Orkney had
seagoing craft), no megaliths (Orkney), no flat-grave cemeteries (Linear
Pottery).

## 12. Anachronism check

Every row of the dossier's §11, checked against this design.

| Dossier §11 item | Status | In the design |
|---|---|---|
| Pottery | present | Potters' Kiln and its techs ✔ |
| Weaving, spinning | present (wool uncertain) | Layered Woven Cloth; no wool mentioned ✔ |
| Copper | present, scarce | techs, a capped champion, one hero; no copper resource ✔ |
| Bronze | not attested | none ✔ |
| Iron | absent | none ✔ |
| Silver, gold | silver not attested; one gold ornament | no silver; gold only as an art detail of the wonder ✔ |
| Wheel (functional) | absent as practice | none: Ox *Sledge*, no cart, no wheelbarrow tech ✔ |
| Wheeled vehicles, chariots | absent | none ✔ |
| Sledge | present as model, use inferred | Ox Sledge, Work Sledge ✔ (inference flagged, section 13) |
| Plough/ard | disputed | Ox-drawn Ard, a phase 2 *hypothesis* tech that unlocks the Ploughed field ✔ |
| Draught animals | present (cattle) | Ox Traction, Ox Sledge ✔ |
| Domestic horse, riding, cavalry | not demonstrated | no horse, no cavalry ✔ |
| Bow and arrow | arrowheads (few); bow inferred | Bowman, weakened, two ranged upgrades ✔ |
| Sling | not attested | none ✔ |
| Spear/dart | interpretive | Dart Thrower and Spearman, flagged ✔ |
| Shield, armour, helmet, siege engines | not attested | no shield, no armour object: protection only from hide and cloth garments, flagged; no siege ✔ |
| Boats, sail | not attested | Dugout Canoe, flagged *hypothesis*; no sail ✔ |
| Writing, numerals, seals | absent | none; clay tokens and signs not used as a mechanic ✔ |
| Stone monuments, megaliths | absent | wonder is a timber-and-daub hall; phase 3 and wonder costs moved off stone ✔ |
| Palaces, temples | not attested | no palace; worship merged into the Neighbourhood Hall ✔ |
| Cities in the full sense | not attested | no administrative building; halls are integrative, not governmental ✔ |
| Coins, money | absent | barter only ✔ |
| Domestic fowl, camel, donkey | not attested | none trainable ✔ |
| Stirrups, glass, iron tools | absent | none ✔ |

Within the window: the kiln is the Maidanetske communal multi-channel kiln
(the two-chamber updraft kiln of Stolniceni is Late CT, after the window, §6),
and the copper technologies cite Kamianets-Podilskyi (CI), not the Karbuna
hoard (Trypillia A, before the window, §10).

## 13. Hypotheses

Elements of the design not directly attested, with the reasoning.

- **Two-storey houses shooting arrows.** Upper storeys are disputed (§3.2,
  §12); arrows from a house are not attested at all. Reason: the civilisation
  lacks any tower (§3.4), and a dispersed defence from the rings fits a
  settlement of houses better than an invented tower.
- **Burnt House Mound effects** (population, capture resistance, building
  speed nearby, healing with *Rites at the Ruin*). The rite, its fuel cost,
  the mounds and later rituals are attested (§3.1, §9.1); its meaning is not
  (§12). Readings in the dossier (potlatch analogy, social levelling,
  "materialized consensus") all concern community cohesion, which 0 A.D.
  expresses as capture points and here as a denser neighbourhood.
- **Houses as food dropsites.** Storage in vessels and bins inside houses is
  attested (§5.2), the absence of granaries is a negative finding.
- **Work Camp.** No storehouse is known; the mechanics need a wood and stone
  dropsite.
- **Weapon techs at the Potters' Kiln.** Kilns are the attested neighbourhood
  craft installation (§6); stone axes and flint points were not made in kilns.
  The Kiln holds the Forge role so that a 0 A.D. player finds the copper axe,
  garment and cloth upgrades where expected; crucible casting genuinely belongs
  to pyrotechnology. The stone axe and flint point technologies are at the
  Work Camp, where stone and flint come in.
- **Healer, Herbal Remedies and Figurine Sets.** No healing practice is attested.
- **Hearth Care as firefighting.** Hearths and ovens in nine dwellings in ten
  are attested (§3.2); that the household fought fires better for it is the
  game's reading.
- **Stubble Burning as a gathering rate.** Stubble-burning is inferred from
  the burnt straw and chaff (§5.1); its ash as a fertiliser is the game's
  reading.
- **The farming pair.** Manuring and the ard are two readings of the same
  record (§5.1): Kirleis et al. find manuring tied to livestock, Chapman an
  extensive agriculture with dubious plough models, Videiko a hoe and an
  ox-drawn plough. Making them exclusive is a game choice; real farmers may
  have done both.
- **Hide Garments and Layered Woven Cloth as protection.** Tanning, weaving
  and the tools are attested (§4); their use as protection is not. They replace
  armour, which is not attested (§11).
- **Dart Thrower as a fast runner.** Dart tips are Videiko's interpretive
  reading (§7); the speed bonus is a gameplay substitute for cavalry.
- **Ox-drawn Ard and the Ploughed field.** Disputed (§5.1); included as the
  field type of the civilisation's height, and the first to remove if the
  dispute is settled against it.
- **Ox Sledge as trader.** Sledge models and traction pathologies are attested;
  sledges carrying trade goods are Chapman's suggestion for salt (§8).
- **Spearman.** Flint spear points are Videiko's interpretive reading (§7);
  the guard against dogs and runners is a game role.
- **Stone-mace Bearer as a champion.** Mace heads and battle axes are
  attested in numbers (§6); their use as weapons, and an elite who carried
  them, are interpretive (§7).
- **Work Sledge.** Sledges and draught oxen are attested (§8); hauling timber
  and stone by sledge is not.
- **Flint Miner as a trained specialist.** Flint extraction sites are attested
  (§5.3); who worked them is not.
- **Dugout Canoe and River Landing.** Rivers were fished (§5.2); no boat is
  attested (§8).
- **Leather Carrying Bags.** Tanning is attested, bags are not.
- **Neighbourhood Muster.** Neighbourhoods are attested (§3.1); mustering by
  neighbourhood is a game abstraction.
- **Rank technologies.** The weapons, the hunt, the herds and the
  neighbourhoods are attested (§3.1, §5.2, §6, §7); the training of men for
  war is not, and violence itself is rare and poorly sampled (§7).
- **Manure from the living cow as a field aura.** Manuring tied to livestock
  is attested by crop isotopes (§5.1); cattle grazing among the fields is the
  game's way of showing it.
- **Pigs as the slaughter animal, cattle as the kept animal.** Pigs fed on
  household waste and cattle for milk, manure and traction are attested
  (§5.2); the split between "kept" and "slaughtered" is a game rule shared
  with Linear Pottery. The herd ratio (one head per 5 population) and the
  growth time are game values.
- **Hero archetypes.** The Speaker rests on the integrative reading of the
  halls (§3.3), the Axe-bearer on Videiko's "symbols of power" (§7), the
  Keeper on the burning rite (§9.1); none is a known person.
- **Dog absence.** Dogs are not covered by the sources read (§5.2), so no dog
  unit is designed; if a later source confirms them, a hunting dog fits.
- **Copper-axe Bearer as an elite.** Weapon identification of axes is
  interpretive (§7); copper's scarcity is attested (§2).

## 14. Art notes

**General look** (§3.2, §4, §6, §9): whitewashed or red-plastered daub walls
with painted lines and triangles marking beams, doors and the round window;
red-painted floors; reed-thatched pitched roofs (roof *hypothesis*, from the
experiments); clay cornices; wooden cattle-horn finials on some façades;
painted polychrome pottery (white, red, brown, black on red or orange slip)
as props everywhere: pear-shaped vessels with horned lids, binocular vessels,
large storage jars on ledges.

**Sizes.** Heights follow the units (0 A.D. people are about 3.8 m tall in
mesh units), footprints follow the vanilla equivalents, house lengths are kept
at ×1.5.

| Entity | Look | Size |
|---|---|---|
| House | 12.7 × 4.8 m rectangle on a thick clay platform, white/red painted walls, round window opposite the door, reed roof, storage jars; two variants (with and without horn finials) | 19 × 8 m; walls 16.6 × 6.8 m, 5 m high, ridge 8.8 m |
| Two-storey House | the same with a timber-framed lower cabin and a daub upper floor (Talianky reconstruction) | 19 × 8 m; ridge 11.6 m |
| Burnt House Mound | low mound of reddened, vitrified daub fragments with pottery sherds and animal bones; a smouldering variant | 19 × 8 m |
| Settlement Hall | a one-storey hall at ground level over a third of its length (Maidanetske mega-structure 3): 3.5 m walls of clay over split timber, raised oval fireplace; through a wide opening a walled, unroofed court with grinding troughs, storage jars and a loom; beside it a yard with jars, a timber stack and flint heap, a small pen, racks of painted pots | hall 11 × 13 m, court 15 × 12 m; yard, court and hall 32 × 28 m |
| Neighbourhood Hall | a walled open court with a small roofed bay at one end, three fire platforms on the axis (one cross-shaped), clay benches, doors at the ends of the long walls (§3.3) | 26 × 12 m; bay ridge 10 m |
| Plaza Hall | a long, narrow hall at ground level, fully roofed, the smoke of its fires in a line along the ridge; an open porch | 34 × 16 m; ridge 12.5 m |
| Great Assembly House | a roofed range over two thirds of its length and a walled court before it, entered through a raised entrance with a red clay door frame; fire platforms (two cross-shaped) and a long podium of small vessels in the court (§3.3) | 60 × 22 m; hall 36 m, ridge 17.9 m |
| Field | emmer, einkorn, barley and pea plots, a strip of flax, dung heaped at the edge | as vanilla (28 × 28 m) |
| Ploughed field | long strips of emmer, barley and peas furrowed along the field, bare headlands where the oxen turn, the ard and its yoke left on one | 56 × 28 m |
| Cattle Pen | wattle fence near houses, a byre roof against a painted wall | 13 × 13 m |
| Work Camp | timber stack, split logs, ground-stone working area, a knapping floor with heaps of grey and black Volhynian flint, under a lean-to | 9 × 9 m |
| Potters' Kiln | the Maidanetske communal kiln: a clay dome over three channels, a firing pit, stacked painted pots, a drying shelter | 20 × 20 m; dome 4.6 m high |
| Enclosure Ditch | ditch with an earth bank, segmented pits at the causeways | pieces of 36, 24 and 12 m; bank 2.4 m high |
| River Landing | a few posts on a bank with dugouts pulled up, mooring posts in the water | 22 × 22 m |
| Household Worker | plant-fibre tabby tunics or dresses in undyed flax tones, some with a red band, leather footwear, copper beads and small copper plates sewn on clothes on some (all clothing is an extrapolation, §4, §12) | `tryp/worker_male`, `worker_female` |
| Axe-hammer Warrior | red-brown tunics or flax under broad red bands (the red of the painted pottery, *hypothesis*), bearded; a sandstone shaft-hole axe-hammer; the elite in a tunic painted with running spirals | `tryp/axe_hammer_b`, `_a`, `_e` |
| Dart Thrower | bare, red body-line painting on the arms and legs (the figurines, §4), a bag of flint-tipped darts | `tryp/dart_b`, `_a`, `_e` |
| Bowman | a sleeveless flax vest on bare arms with red body lines, hair tied back; simple self bow, flint-tipped arrows | `tryp/bow_b`, `_a`, `_e` |
| Spearman | a long flax tunic, a hazel spear with a broad leaf-shaped flint point | `tryp/spear_b`, `_a`, `_e` |
| Stone-mace Bearer | a tunic painted with running spirals, brown fur, hair in a knot, a pear-shaped pale stone mace | `tryp/stone_mace` |
| Flint Miner | Linear Pottery's Flint miner (chalk dust, leather apron, bag of nodules, antler pick): the shared miner | `lbk/miner` |
| Work Sledge | the Ox Sledge's runners and oxen, loaded with split logs and blocks of brown sandstone | `tryp/work_sledge` |
| Copper-axe Bearer | a long dark-red tunic with rows of copper plates, green-brown copper hammer-axe, copper bracelets and beads, a copper hair ring on some | `tryp/copper_axe` |
| Healer | older figure, grey hair, long flax tunic or dress, hide shawl, copper beads, staff, a small painted pot on a cord at the hip (its remedies: *hypothesis*) | `tryp/elder_male`, `elder_female` |
| Ox Sledge | wooden runner sledge with a load of pots, flint and salt, drawn by two small oxen | |
| Dugout Canoe | small log boat | |
| Cattle, Pig | small-bodied cattle (scale about 0.85) | |
| Heroes | Speaker with a stone mace and a long tunic painted with spirals; Axe-bearer with copper hammer-axe and copper ornaments; Keeper in a painted dress with a burning torch and a painted clay figurine held up; each a mantle in the owner's colour | `tryp/hero_speaker`, `hero_axe_bearer`, `hero_keeper` |

**Modelling choices** (the models: [DEVELOPER_GUIDE](../DEVELOPER_GUIDE.md#buildings)).
The halls are buildings of their own kind (§3.3): at ground level, with
walled open courts and fires on their axis, where the House stands on its
clay platform. The following are *hypotheses* of the models, beyond the
dossier:

- the reed roof (§3.2: the experiments') and its ridge sealed with red clay
  (clay cornices are attested, a clay ridge is not);
- the painting of the gables with chevrons and of a frieze of red and black
  triangles under the eaves, from the walls' lines and triangles (§3.2) and
  the pottery's bands (§6);
- one House in two with horn finials (the house models show them on some
  façades, §3.2); horned posts at the Causeway;
- the porches of the Plaza Hall and the Great Assembly House, the poles with
  painted hides before the halls (the owner's colour seen from afar), the
  podiums of miniature vessels before the Great Assembly House (21 such
  vessels were found inside, §3.3);
- the Kiln's long dome over three flues (§3.1 names a three-channel kiln, not
  its shape) and its drying shelter; the Work Camp's lean-to; mooring posts
  and dugouts at the River Landing (boats are not attested, §8);
- a ladder to the upper storey (its access is unknown);
- *Palisaded Bank* changes the ditch's health only: no fence is drawn, since
  an actor cannot follow a technology.

Each person draws one of several garments of the class, a hair style and colour,
and the class's options (copper beads, a pouch); ranks add a woven strip
thrown over one shoulder, fringed in the owner's colour (advanced), and a
broad fringed shawl over both shoulders with a band of spirals, with a fur cap
rimmed with fleece (elite): the figurines show a strip over one shoulder for
men and a scarf over both shoulders, and no cloak (research §4)
(`tools/build_actors.py`).

Map fauna for hunting (§5.2): red deer and boar (vanilla). Aurochs (sampled at
Kosenivka) has no vanilla actor.

## 15. Open questions

1. **Burnt House Mound strength.** Its value (population, capture resistance,
   building speed, wonder requirement) is untested; a self-play batch should
   measure how often players burn houses and whether the rite is a trap or a
   must.
2. **Houses as food dropsites** may be too strong early. Fallback: Houses
   receive food only from phase 2, with a small Farmstead-like "Threshing
   floor" in phase 1.
3. **Pigs from every House** (*Household Pigs*, phase 2, 200 food and 100
   wood): a pig gives 150 food for 60, and every House can train them. The
   share of food from pigs in self-play decides whether the phase and price
   hold it back enough.
4. **Barter in phase 1** at a sell price of 0.7: whether it is still too
   strong a start, or too weak to matter.
5. **Two-storey houses**: kept as an upgrade although Hofmann et al. doubt full
   storeys (§3.2, §12). The alternative is a raised platform with a low storage
   space under it, which would remove the arrows.
6. **Copper-axe Bearer cap** (6 per Plaza Hall, +4 with the hero): a guess at
   "present but scarce"; whether one capped champion is enough for phase 3
   against civilisations with two champion types.
7. **Weak ranged line**: whether two ranged upgrades and −10 % attack leave the
   civilisation playable against archer-heavy civilisations (Cardial bows).
8. **The autonomy/centralisation pair** shows a scholarly disagreement as a
   choice; whether the owner wants research disputes reflected that way.
9. **Sheep and goats**: kept (§5.2) but not trainable until a textile resource
   gives them a role; then the dossier's dual husbandry (seasonal pasture
   camps at the border) fits.
10. **Dogs**: a later source may add them (hunting dog, herding aura).

### AI adaptations

Needed in the mod's copy of Petra; the game is not shaped around them.

- **Roles.** Petra's house is the House and its farmstead is also the House,
  so that it places a food dropsite by fields and berries; its storehouse is
  the Work Camp, its corral the Cattle Pen, its barracks and temple the
  Neighbourhood Hall, its forge the Potters' Kiln, its fortress the Plaza Hall,
  its dock the River Landing. It has no market template: the Settlement Hall
  carries the class.
- **Phase requirements.** Petra must build toward the named entity counts (6
  Houses and a Neighbourhood Hall; 3 Neighbourhood Halls and 16 Houses), which
  ask for specific buildings rather than vanilla's any five village
  structures.
- **House upgrades.** Petra must research *Upper Floors* and upgrade Houses,
  and burn at least three Houses before the wonder.
- **Livestock.** Petra trains Cattle up to the herd limit and keeps them
  alive (no garrisoning), and slaughters Pigs for food.
- **Choices and caps.** The autonomy/centralisation pair, the Copper-axe
  Bearer cap tied to Plaza Halls and the ditch with its Causeway need explicit
  handling.
- **River Landing.** On water maps its canoes fish and carry 5 people; there
  is no warship, so Petra must not wait for a naval army. On a map that
  needs no fleet Petra builds no dock; the mod's Petra builds a landing by
  each sea with fish in Phase 2, for the fishing canoes.
- **Flint Miners.** Petra never chooses them as workers; the mod's Petra
  keeps two from population 25, four in Phase 2 and five in Phase 3, each
  at the nearest flint a dropsite serves (`ai/petra/neolithicUnits.js`).
- **Technologies.** Petra's own research choice takes the gathering
  technologies (and only grain, wood, fruit and capacity in Phase 1) and the
  rest at random in Phase 3. The mod's Petra adds the flint, house fire, axe,
  clothing, arrowhead, spear and muster technologies as their phase and
  population come, and draws one side of the farming pair for the game.
- **Work Sledges.** Petra researches *Ox Traction* in Phase 2 and parks
  Work Sledges at the richest wood, stone or flint cluster that no dropsite
  serves, as the Yamnaya park their Ox wagons (one per ten such gatherers,
  at most three).
- **Spearmen.** Petra chooses soldiers by strength for their cost, without
  counters, and would train mostly guards: the mod's Petra trains a guard
  only while the guards are fewer than three, plus one per enemy dog or
  runner, plus a tenth of its citizen soldiers (every rank counted).
