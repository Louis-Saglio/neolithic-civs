# Cucuteni–Trypillia

Design of the civilisation drawn from the
[Cucuteni–Trypillia dossier](../research/cucuteni-trypillia.md) (cited as §n).
Window: c. 4000–3600 BC, Trypillia BII–C1, the mega-site phase of the Southern
Bug–Dnieper interfluve (§1). Format: [README](README.md#format-of-a-design).

Numbers are relative to the vanilla 0 A.D. 0.28 parent template named in each
row, except costs, which are given absolute. Every parent named here exists in
`binaries/data/mods/public/simulation/templates/` of 0.28. Engine mechanisms
used (structure upgrades, entity-count requirements, auras, entity limits, XP
trickle, health regeneration) exist in vanilla 0.28; their vanilla users are
named where they are reused. Three mechanics need new JavaScript (see
[DESIGN](../DESIGN.md#code)): entity limits raised by technologies (*Copper
Ornament Hoards*, *Central Assembly*) and the territory loss of the Burnt House
Mound; each is marked where it is used. No mechanic needs a change to the C++
engine.

## 1. Identity

**The house-builders of the forest-steppe.** Trypillia plays as a civilisation
of houses: the house stores the grain, holds the family, trains the workers,
defends the street from its upper floor, and at the end of its life is burnt
on purpose and becomes a landmark that binds the neighbourhood together. The
settlement grows from a village into concentric rings of houses served by a
hierarchy of assembly halls (one per neighbourhood, one per plaza, and the
Great Assembly House as wonder), and phase 3 is the mega-site itself. The
economy is cattle and grain: small cattle are kept close, their manure feeds
the fields, oxen haul sledges, and sheep and goats graze from seasonal camps at
the edge of the settlement's land. Flint comes from specialised camps whose
reach pushes the border out toward an outcrop. Copper is present but scarce: a few casting technologies and a capped elite of
copper-axe bearers.

- **Strengths**: the strongest late economy and population of its core
  (houses as food dropsites, manured fields, many trade options); structures
  very hard to capture (houses, halls and burnt-house mounds reinforce each
  other); a good melee line (stone, then copper axe-hammers) that also damages
  buildings; flexible mid-game choices (two-storey houses, house burning, the
  autonomy/centralisation pair).
- **Weaknesses**: slow to build (clay-platform houses take long); wood-hungry
  (houses, halls, the burning rite, the wonder); weak ranged army (few
  arrowheads, two ranged upgrades only, no slingers); no tower and no stone
  fortification; a single, capped champion type; a weak early army, since
  violence is real but rare in the record (§7).
- **How it wins**: survive the early game behind its ditch, out-grow the
  opponent from phase 2, and break them in phase 3 with copper-axe bearers and
  massed axe-hammer infantry backed by houses that shoot and do not fall to
  capture.

## 2. Phases

Phases are the growth of one settlement within the window, not the passage of
time (§1, §3.1).

| Phase | Name | Requirement | Cost | Content | Basis |
|---|---|---|---|---|---|
| 1 | **Village** | — | — | Settlement Hall, Houses, Fields, Cattle Pen, Work Camp, Flint-working Camp, Potters' Kiln, Neighbourhood Hall, Enclosure Ditch; Household Workers, Axe-hammer Warriors, Bowmen | typical sites ≤ 30–100 ha (§3.1) |
| 2 | **Ringed Settlement** | 6 Houses and 1 Neighbourhood Hall (entity-count requirement, as `phase_town_generic` uses 5 `Village` structures) | 500 food, 500 wood | Pasture Camp, River Landing; Spear Bearers, Dart Throwers, Healers, Ox Sledges; two-storey houses; house burning; more Settlement Halls | concentric house circuits, radial streets (§3.1) |
| 3 | **Mega-site** | 3 Neighbourhood Halls and 16 Houses (two-storey houses count) | 750 wood, 400 food, 400 flint | Plaza Hall, Great Assembly House; Copper-axe Bearers, heroes; copper technologies; the autonomy/centralisation pair | mega-sites of 100–340 ha, central mega-structures growing from c. 3800 BC (§3.1, §3.3) |

Phase 3 costs no stone (vanilla `phase_city_generic`: 750 stone, 750 metal):
the culture "did not make use of stone monuments" (§9.5), so its height is paid
in timber, food and flint. The total (1,550) stays close to vanilla's 1,500.

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Settlement Hall | 1 | the civic centre |
| Household Worker | 5 | one more than vanilla's 4 support units, since the start has no cavalry hunter |
| Axe-hammer Warrior | 2 | |
| Bowman | 2 | |
| Dart Thrower | 1 | scout; trainable only from phase 2 |
| Cattle | 2 | stand in for the vanilla starting cavalry's food role: slaughtered early, or kept in a Pen for milk (tech) |

## 4. Buildings

Thirteen buildable structures plus two forms a House can take by upgrade.

| Building | Role (vanilla parent) | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Settlement Hall** | Centre + Exchange (`template_structure_civic_civil_centre`, adds class `Market` and the `Barter` component of `template_structure_economic_market`) | 1 | Household Worker, Axe-hammer Warrior, Bowman; Ox Sledge (P2). Phase techs, farming, trade and defence techs | Cost 500 wood, 100 stone, 250 flint (vanilla 300/300/250); health −10 % (timber and daub, not stone); acts as the market: barter, and trade routes run between Settlement Halls (and allied ones); no separate Market building | integrative building with surplus storage, food preparation and decision-making (§3.3, Maidanetske mega-structure 3) |
| **House** | Housing + Food dropsite (`template_structure_civic_house`, adds `ResourceDropsite` food and class `DropsiteFood`) | 1 | Household Worker (tech), Pig (tech). House techs | Population +8 (parent 5); cost 120 wood (parent 75); build time +50 %; health +25 %; capture points +25 %; footprint long rectangle (about 14 × 7 m). Two upgrades (below). No Farmstead exists | rectangular clay-platform house, 61 m² standard; grain kept in vessels on ledges and in bins; no granaries known (§3.2, §5.2) |
| ↳ **Two-storey House** | upgrade of the House (`Upgrade` component, as `structures/cart/house` → `apartment`) | 2, tech *Upper Floors* | — | Upgrade cost 80 wood, 40 s; population +4 more (12); garrison 8; shoots arrows: 0 default, +1 per garrisoned infantry (max 5); health +30 % over the House; still a food dropsite | painted clay models of two-storey houses; full storeys disputed (§3.2, §12) — *hypothesis* for the arrows |
| ↳ **Burnt House Mound** | upgrade result of either House form; new template from `template_structure` (no Health, no Capturable: cannot be damaged or captured) | 2 | — | "Burn the House": 150 wood and 20 s (Two-storey: 250 wood, 30 s); the house's population and dropsite are lost. Leaves a low mound with an aura *Remembered House* (radius 40 m, non-stacking): own Houses, Halls and Pens +50 % capture-point regeneration and +20 % capture points; Houses built within the radius +30 % build speed. Counts for the wonder's requirement. Loses ownership if its territory is lost, like any structure; since it has no capture points, this needs a small JavaScript component | deliberate burning at the end of a house's life over ~70 generations; burning took up to ten times the timber of building; ~9 % of burnings left a mound that became a landmark; rituals at the ruin (§3.1, §9.1) |
| **Field** | Crops (`template_structure_resource_field`) | 1 | — | Crops shown: emmer, einkorn, barley, pea. Boosted by the Cattle Pen aura (tech *Manuring*) | §5.1 |
| **Cattle Pen** | Livestock (`template_structure_resource_corral`) | 1 | Cattle, Sheep, Goat, Pig. Animal techs | Garrisoned cattle give a food trickle (vanilla corral garrison aura) raised by *Milking*; with *Manuring*, aura on Fields within 40 m (+15 % grain gather, non-stacking) | intensive household cattle keeping in restricted pastures inside the settlement; manure as main product (§5.2, §5.1) |
| **Pasture Camp** | Livestock, outlying (`template_structure_resource_corral`) | 2 | Sheep, Goat | Buildable in own territory only; territory influence radius +50 % (30 m, parent 20 m), so a camp at the border extends the pastures; cost 60 wood (parent 100); health −40 %; food dropsite; vision +20 %. Sheep and goats −15 % cost here | "dual" husbandry: sheep, goats and some cattle pastured extensively outside the settlement in seasonal camps; pasture partitioning at Maidanetske (§5.2) — the border reach is *hypothesis* |
| **Work Camp** | Wood and stone dropsite (`template_structure_economic_storehouse`) | 1 | Wood and stone techs, carrying bags | Receives wood and stone only (flint goes to the Flint-working Camp) | no storehouse building is known; work was done in houses and pits — *hypothesis* (a dropsite is needed by the mechanics) |
| **Flint-working Camp** | Flint dropsite (`template_structure_economic_storehouse`, `ResourceDropsite` metal only) | 1 | Flint-gathering techs | Buildable in own territory only; territory influence radius ×2 (40 m, parent 20 m), so a camp at the border brings a nearby outcrop into the territory; cost 80 wood; health −25 % | Bodaky, a specialised flint-extraction settlement; Volhynian flint carried to the Dnieper; the Bila Hora flint mines (§5.3) — the border reach is *hypothesis* |
| **Potters' Kiln** | Craft (`template_structure_military_forge`) | 1 | Pottery, weapon, clothing and copper techs | Cost 180 wood (parent 200 wood); not limited, many may be built, as kilns stood in every neighbourhood | two-chamber updraft kilns; a communal kiln at Maidanetske; dozens to 100+ kilns per mega-site, scattered through neighbourhoods; ceramic crucibles and a casting mould (§3.1, §6, §5.3) |
| **Neighbourhood Hall** | Military training + Worship (`template_structure_military_barracks`, adds class `Temple` and the temple's garrison healing) | 1 (healer P2) | Axe-hammer Warrior, Bowman; Spear Bearer, Dart Thrower, Healer (P2). Social, healing and ritual techs | Cost 250 wood, 50 stone (parent 200 wood, 100 stone). Aura *Neighbourhood* (radius 50 m, non-stacking): own Houses +25 % capture points and +15 % build speed. No separate Temple or Barracks exists | assembly houses, 0–3 per quarter, 120–475 m², integrative buildings for joint decisions, ritual and non-ritual activities; "temple" is a Ukrainian-school label for them (§3.3, §11) |
| **Enclosure Ditch** | Defence (`template_structure_defensive_palisade`, wall set as `structures/wallset_palisade`) | 1 | — | A ditch and bank: costs only build time (parent: free, like palisades); cannot be captured; health +50 %; only crush damage hurts it. No gate entity: leave a gap (causeway). With *Palisaded Bank* it gains a palisade (health +50 % more) | perimeter ditch at Nebelivka, causewayed enclosure of segmented pits at Maidanetske; palisades per Videiko (contested) (§3.4) |
| **River Landing** | Water (`template_structure_military_dock`) | 2 | Dugout Canoe | Cost 100 wood (parent 200); trains fishing canoes only: no transport, no warship | rivers fished (§5.2, §8); boats not attested — *hypothesis* |
| **Plaza Hall** | Elite (`template_structure_military_fortress`) | 3 | Copper-axe Bearer, heroes. Copper hoard tech, the autonomy/centralisation pair | Cost 600 wood, 150 stone, 150 flint (parent 300 wood, 600 stone); health −30 %; no default arrows (garrison arrows only); each Plaza Hall raises the Copper-axe Bearer limit by 5 | central main-plaza mega-structures, average c. 500 m² in region A, growing from c. 3800 BC as decision-making centralised (§3.3) |
| **Great Assembly House** | Monument (`template_structure_wonder`) | 3 | Wonder population tech | See section 9 | the Nebelivka mega-structure, 60 × 22 m (§3.3) |

**Roles merged.** Market into the Settlement Hall; Barracks and Temple into
the Neighbourhood Hall; Farmstead (food dropsite) into the House. Merging keeps
the role count of a 0 A.D. civilisation while making the hall and the house
the two institutions of the culture (§3.3, §9.5).

## 5. Units

| Unit | Role (vanilla parent) | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Household Worker** (female and male) | Support worker (`template_unit_support_civilian`) | knife | 1 | Settlement Hall; Houses (tech) | Build rate +10 % on Houses and Neighbourhood Halls; otherwise as parent | houses built and plastered by household labour (five people, four weeks in the Talianky experiment) (§3.2) |
| **Axe-hammer Warrior** | Citizen melee (`template_unit_infantry_melee_maceman`) | stone shaft-hole axe-hammer | 1 | Settlement Hall, Neighbourhood Hall | Cost 50 food, 40 wood, 10 stone (parent 50 food, 50 wood); keeps the parent's hack and crush mix (5 hack, 7 crush), whose crush damages structures; health +5 % | sandstone shaft-hole axes, axe-hammers, mace heads; lethal blows to the head with stone or copper tools at Verteba (§6, §7) |
| **Spear Bearer** | Citizen melee (`template_unit_infantry_melee_spearman`) | flint-tipped spear | 2 | Neighbourhood Hall | Cost 50 food, 40 wood, 10 flint; pierce resistance −2 (no shield); the parent's anti-cavalry bonus is irrelevant (no cavalry in the mod) | flint spear tips listed by Videiko, interpretive (§7, §11) |
| **Bowman** | Citizen ranged (`template_unit_infantry_ranged_archer`) | bow, flint arrowheads | 1 | Settlement Hall, Neighbourhood Hall | Attack −10 %; cost 50 food, 40 wood (parent 50/50); meat gather rate +15 %; only two ranged upgrades exist (section 6) | few arrowheads at Nebelivka and Kamianets-Podilskyi; bow inferred from them (§6, §7, §11) |
| **Dart Thrower** | Citizen ranged skirmisher (`template_unit_infantry_ranged_javelineer`) | flint-tipped darts | 2 | Neighbourhood Hall | Walk speed +10 %, vision +20 %, health −10 %; fills cavalry's scouting and raiding roles | dart tips per Videiko (§7) — role and runner speed are *hypothesis* |
| **Copper-axe Bearer** | Champion melee (`template_unit_champion_infantry_axeman`) | cast copper hammer-axe or axe-adze | 3, tech *Crucible Casting* | Plaza Hall | Cost 100 food, 50 wood, 60 flint (parent 80 food, 60 wood, 80 metal); hack +10 %; capped: 5 per Plaza Hall (`EntityLimits` LimitChangers, as vanilla Kennels raise the War Dog limit), +5 while the Axe-bearer hero lives, +3 per Plaza Hall with *Copper Ornament Hoards* (a limit raised by a technology needs a JavaScript component) | 85+ copper hammer-axes, flat axes and axe-adzes, near-pure copper; axes as "symbols of power"; copper present but scarce (§2, §6, §7) |
| **Healer** | Healer (`template_unit_support_healer`) | — | 2 | Neighbourhood Hall | Cost 100 food, 20 flint (parent 100 food, 30 metal); heal rate −10 % before techs | no healing practice attested; inflammatory lesions at Kosenivka (§4) — *hypothesis* |
| **Ox Sledge** | Trader (`template_unit_support_trader`) | — | 2, tech *Ox Traction* | Settlement Hall | Pulled by two oxen; cost 100 food, 80 wood (parent 100 food, 80 metal); walk speed −30 %, health +60 %, trade gain +25 % | traction pathologies on cattle bones, sledge models with ox heads; cattle-drawn sledges proposed for salt (§8); wheel absent as practice (§11) |
| **Dugout Canoe** | Fishing boat (`template_unit_ship_fishing`) | — | 2 | River Landing | Cost 40 wood; cannot garrison or transport | river fishing (§5.2); boat type not attested — *hypothesis* |
| **Cattle** | Domestic animal (`gaia/fauna_cattle_cow_trainable`) | — | 1 | Cattle Pen | Small-bodied: food yield −20 %, cost −20 %, train time −10 % | cattle the most abundant species, small, for milk, meat, traction (§5.2) |
| **Sheep**, **Goat** | Domestic animals (`gaia/fauna_sheep_trainable`, `gaia/fauna_goat_trainable`) | — | 1 | Cattle Pen, Pasture Camp | As parent; −15 % cost at a Pasture Camp | §5.2 |
| **Pig** | Domestic animal (`gaia/fauna_pig_trainable`) | — | 1 | Cattle Pen; Houses (tech) | As parent | pigs fed on household waste (§5.2) |
| **Speaker of the Assembly** | Hero (`template_unit_hero_infantry_maceman`) | stone mace | 3 | Plaza Hall | see section 8 | archetype |
| **Axe-bearer** | Hero (`template_unit_hero_infantry_axeman`) | copper hammer-axe | 3 | Plaza Hall | see section 8 | archetype |
| **Keeper of the House Fire** | Hero healer (`template_unit_hero_healer`) | — | 3 | Plaza Hall | see section 8 | archetype |

Sixteen trainable entities (nine human or vehicle types, four animals, three
heroes). No slinger (not attested, §11), no cavalry (DESIGN rule), no siege
engine (README rule), no war dog (dogs not covered by the dossier, §5.2), no
warship or transport.

## 6. Technologies

Fifty-four technologies. Costs are indicative and sized on the vanilla
technology each one replaces (named in brackets when there is one). "Basis"
gives the dossier section, or *hypothesis*.

### Settlement Hall

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Ringed Settlement | 1→2 | 500 food, 500 wood | phase 2 (requirement in section 2) | §3.1 |
| Mega-site | 2→3 | 750 wood, 400 food, 400 flint | phase 3 | §3.1, §3.3 |
| Fruit and Nut Gathering (`gather_wicker_baskets`) | 1 | 100 wood | fruit gather +30 % | wild apple, pear, cherry, sloe, hazel, acorn, wild grape (§5.1) |
| Household Pigs | 1 | 100 food | Houses train Pigs; Pigs −20 % cost | pigs fed on household waste (§5.2) |
| Flint Sickle Inserts (`gather_farming_training`) | 1 | 100 food, 50 flint | grain gather +15 % | sickles with several small flint inserts, sickle gloss (§6) |
| Long Serrated Sickle Blades | 2 | 200 food, 100 flint | grain gather +15 % | later sickles with a single serrated blade up to 20 cm (§6) |
| Stubble Burning | 2 | 200 wood | Fields −30 % build time | burnt straw and chaff after harvest imply stubble-burning (§5.1) |
| Ox-drawn Ard | 3 | 300 wood, 200 food | grain gather +10 %; requires Ox Traction | plough disputed: possible, undocumented (§5.1, §11) — *hypothesis*, kept weaker than vanilla's +20 % plough |
| Ox Traction | 2 | 200 food, 100 wood | unlocks the Ox Sledge; Houses −10 % build time (timber hauled by sledge) | draught cattle, sledge models (§8) |
| Salt Routes (`trade_gain_01`) | 2 | 200 food, 150 wood | trade gain +15 % | salt from the Carpathian piedmont or the Black Sea limans (§5.3) |
| Shell and Copper Exchange (`trade_gain_02`) | 3 | 300 food, 200 flint | trade gain +15 %; barter fee −10 % | Spondylus in hoards; copper from the Balkan–Carpathian area (§5.3) |
| Radial Streets | 2 | 300 wood | Houses gain an aura (radius 20 m, non-stacking): own units +10 % walk speed | ~50 radial streets at Nebelivka, a ring corridor ~100 m wide at Maidanetske (§3.1, §8) |
| Palisaded Bank | 2 | 200 wood | Enclosure Ditch +50 % health; ditch actor gains a palisade | palisades at Maidanetske and Nebelivka per Videiko, contested (§3.4) |

### House

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Clay Platforms | 1 | 150 wood | Houses +25 % health, +1 garrison | the *ploshchadka*: clay floor up to 25 cm thick on logs (§3.2) |
| Household Workers (`unlock_females_house`) | 2 | 200 food, 150 wood | Houses train Household Workers | the house as the culture's institution, "intensification of the house" (§9.5, §3.2) |
| Repainted Floors | 2 | 150 wood, 100 food | Houses and Halls regenerate +1 health/s | red floor plaster repainted from time to time; ovens with three to five coats of plaster (§3.2) |
| Horned Façades | 2 | 200 wood | Houses +25 % capture points | house models with wooden cattle-horn façades (§3.2) |
| Upper Floors | 2 | 200 wood, 100 stone | unlocks the Two-storey House upgrade | two-storey house models; storeys disputed (§3.2, §12) |

### Neighbourhood Hall

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Joint Decision-making | 2 | 200 food, 200 wood | Settlement, Neighbourhood and Plaza Halls −20 % research time | assembly houses as places of joint decision-making (§3.3) |
| Feasting Pits | 2 | 400 food | infantry garrisoned in a Neighbourhood Hall gain 1 XP/s (`Promotion/TrickleRate`) | pit with many bowls, bone refuse and two cattle skulls at Maidanetske, read as feasting (§9.2) |
| Figurine Sets | 2 | 150 food, 100 wood | *Neighbourhood* aura radius +50 % | complete figurine sets in "shrines" (§9.2) |
| Hearth Care (`garrison_heal`) | 2 | 200 food | units garrisoned in Houses and Halls heal +1 health/s | up to 90 % of dwellings had an oven or hearth (§3.2) — healing effect *hypothesis* |
| Herbal Remedies (`heal_rate`) | 2 | 200 food, 50 flint | Healers −20 % heal time | *hypothesis* |
| Deposition Rites | 2 | 200 food, 100 wood | burning a House −30 % wood | objects deposited in the house before burning (§9.1) |
| Rites at the Ruin | 3 | 300 food | *Remembered House* aura also gives own units +0.5 health/s | later rituals at the burnt ruin with animal bones (§9.1) |
| Neighbourhood Muster (`barracks_batch_training`) | 3 | 400 food | batch training time −10 % (parent formula) in Neighbourhood Halls | neighbourhoods of 3–25 houses (§3.1) — mustering *hypothesis* |

### Potters' Kiln

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Two-chamber Updraft Kiln | 1 | 150 wood | Kiln −20 % research time | Stolniceni two-chamber updraft kiln (§6) |
| Storage Jars | 1 | 100 wood, 50 food | workers +5 food capacity | grain stored in large clay vessels (§5.2) |
| Polychrome Painted Ware | 2 | 200 food, 100 wood | Ox Sledges +10 % trade gain; Settlement Halls +10 % barter rate | painted pottery moved west to east, some as "ritual gifts" (§5.3, §6) |
| Ritual Vessels | 3 | 200 food, 100 flint | *Remembered House* aura radius +50 % | binocular vessels, pear-shaped vessels with horned lids, miniature vessels in the mega-structure (§6, §9.2) |
| Sandstone Shaft-hole Axes (`soldier_attack_melee_01`) | 2 | 200 food, 100 stone | infantry melee attack +15 % | sandstone shaft-hole axes (§5.3, §6) |
| Cast Copper Axe-heads (`soldier_attack_melee_02`) | 3 | 300 food, 200 flint | infantry melee attack +15 %; requires Crucible Casting | copper hammer-axes and flat axes (§6) |
| Flint Arrowheads (`soldier_attack_ranged_01`) | 2 | 200 food, 100 flint | infantry ranged attack +15 % | flint arrowheads and dart tips (§6, §7) |
| Retouched Projectile Points (`soldier_attack_ranged_02`) | 3 | 300 food, 150 flint | infantry ranged attack +10 % (vanilla +15 %; no third tier) | retouched blades and points (§6) |
| Hide Garments (`soldier_resistance_hack_01` + `pierce_01` in one) | 2 | 250 food, 100 wood | infantry +1 hack, +1 pierce resistance | tanning in the Kamianets-Podilskyi ditch, hide scrapers (§4) — protective use *hypothesis* |
| Layered Woven Cloth | 3 | 300 food, 150 wood | infantry +1 pierce resistance | loom weights, spindle whorls, tabby and rep weaves (§4) — protective use *hypothesis* |
| Crucible Casting | 3 | 300 wood, 200 flint | unlocks Copper-axe Bearers and Cast Copper Axe-heads | smelting/casting pit with 40 crucible fragments at Kamianets-Podilskyi; casting mould at Tashlyk (§5.3) |
| Forged and Annealed Copper | 3 | 400 food, 250 flint | Copper-axe Bearers and Axe-bearer hack +20 %, +1 hack resistance | axe heated to 900–1000 °C and forged with 80–90 % compression (§5.3) |

### Flint-working Camp

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Volhynian Flint (`gather_mining_servants`) | 1 | 200 food, 100 wood | flint gather +20 % | Cretaceous Volhynian flint, carried to the Dnieper (§5.3) |
| Prepared Long-blade Cores (`gather_mining_wedgemallet`) | 2 | 250 food, 150 wood | flint gather +20 % | core sizes grew from 5–8 to 20 cm; long blades from Bodaky (§5.3, §6) |
| Flint Mines (`gather_mining_shaftmining`) | 3 | 300 food, 250 wood | flint gather +25 % | flint mines of Bila Hora (§5.3) |

### Work Camp

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Polished Stone Axes (`gather_lumbering_ironaxes`) | 1 | 150 food, 50 stone | wood gather +15 % | polished stone axes and adzes (§5.3, §6) |
| Wedge-split Timber | 2 | 200 food, 100 wood | wood gather +15 % | daub with imprints of split ash and oak timbers (§3.2) |
| Copper Axes and Adzes | 3 | 300 food, 200 flint | wood gather +15 % | copper flat axes and axe-adzes (§6) |
| Ground-stone Working (`gather_mining_slaves` slot) | 2 | 200 food, 100 wood | stone gather +25 % | querns, hammerstones, polished and shaft-hole axes; ground-stone sources unknown (§5.3, §6) |
| Leather Carrying Bags (`gather_capacity_basket`) | 2 | 200 food, 100 wood | workers +3 capacity for every resource | tanning attested (§4) — bags *hypothesis* |

### Cattle Pen and Pasture Camp

| Technology | Building | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| Intensive Cattle Keeping (`gather_animals_stockbreeding`) | Cattle Pen | 1 | 100 food | domestic animals −25 % train time | intensive household cattle keeping at Maidanetske (§5.2) |
| Milking | Cattle Pen | 2 | 200 food, 100 wood | garrisoned Cattle give +50 % food trickle (vanilla corral garrison aura) | cattle for milk (§5.2) |
| Manuring | Cattle Pen | 2 | 250 food, 100 wood | activates the Pen aura: Fields within 40 m +15 % grain gather (non-stacking) | manuring "on a scale tied to livestock"; manure "much more important than meat" (§5.1, §5.2) |
| Seasonal Pasturing | Pasture Camp | 2 | 150 food, 100 wood | Sheep and Goats −15 % train time; Pasture Camps +20 % health | seasonal camps for extensive pasturing (§5.2) |

### Plaza Hall

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Neighbourhood Autonomy (pair, excludes the next) | 3 | 400 food, 300 wood | Neighbourhood Halls −25 % train and research time; *Neighbourhood* aura also gives Houses +25 % capture-point regeneration | heterarchical reading: neighbourhood-level autonomy, bottom-up plan (§2, §3.3, Chapman) |
| Central Assembly (pair) | 3 | 400 food, 300 flint | Plaza Halls −25 % train time; all gather rates +5 %; a second hero may be alive at once (hero limit raised by a technology: JavaScript component); **Houses −15 % capture points** | centralisation of decision-making in the late mega-structures, linked with growing inequality and the break-up of the large sites (§2, §3.3, §12, Hofmann) |
| Copper Ornament Hoards | 3 | 300 food, 300 flint | each Plaza Hall raises the Copper-axe Bearer limit by 3 more (JavaScript component: vanilla limits change only with entities) | hoards of hundreds of copper ornaments (§2, §4) |

The pair puts the dossier's main disagreement into the player's hands as a
choice of play, without labelling either reading as true: autonomy is the
defensive, broad option; centralisation is the stronger economy with a built-in
weakness, as Hofmann et al. tie centralisation to the end of the mega-sites.

### Great Assembly House

| Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|
| Gathering of the Many (`wonder_population_cap`) | 3 | as vanilla | population cap +20 % (vanilla effect) | the largest population agglomerations of 4th-millennium Europe (§3.1) |

**Count**: Settlement Hall 13, House 5, Neighbourhood Hall 8, Potters' Kiln 12,
Flint-working Camp 3, Work Camp 5, Pen and Pasture Camp 4, Plaza Hall 3, Great
Assembly House 1: **54**.

## 7. Civilisation bonuses

1. **House-held stores.** Houses are food dropsites; there is no Farmstead.
   Fields go around the house rings and food walks a short way. *Damped* by the
   House's +50 % build time and 120 wood cost, and because a rush that burns
   houses takes dropsites with it. (§5.2: grain in vessels and bins, no
   granaries; §3.2.)
2. **Burning the house.** Houses can be burnt into Burnt House Mounds (section
   4). The rite is a wood sink that trades population for neighbourhood cohesion
   (capture resistance) and faster rebuilding nearby; the wonder needs three
   mounds. *Damped*: the aura does not stack, the house's population and
   dropsite are lost, and the cost is heavy. (§9.1, §3.1.)
3. **Cattle at the door.** Cattle cost −20 % and train −10 % faster; Cattle
   Pens become manure sources for nearby Fields (*Manuring*) and milk sources
   when cattle are garrisoned (*Milking*). *Damped*: small cattle yield −20 %
   food, and the manure aura does not stack. (§5.1, §5.2.)
4. **Team bonus: Painted gifts.** Allied traders +10 % trade gain when one end
   of their route is a Trypillia Settlement Hall. (§5.3: painted pottery moved
   as "ritual gifts" across the culture.)

## 8. Heroes

No individual is known by name or rank (§10). The three heroes are archetypes,
each from an attested practice; only one may be alive at a time (two with
*Central Assembly*).

| Hero | Archetype from | Parent | Effect |
|---|---|---|---|
| **Speaker of the Assembly** | joint decision-making in assembly houses (§3.3) | `template_unit_hero_infantry_maceman`, attack −25 % | Global aura *Consensus*: technologies −15 % research time. Range aura (50 m): own structures +50 % capture-point regeneration. |
| **Axe-bearer** | copper and stone axe-hammers as "symbols of power" (§7, Videiko's reading) | `template_unit_hero_infantry_axeman` | Range aura (40 m): melee infantry +15 % attack, champions +1 hack resistance. While alive: Copper-axe Bearer limit +5. |
| **Keeper of the House Fire** | the deliberate burning of houses and the rituals around it (§9.1) | `template_unit_hero_healer` | Heals like the parent. Global: burning a house −50 % wood and time; *Remembered House* aura radius +25 %. |

## 9. Wonder

**Great Assembly House**, the Nebelivka mega-structure: 60 × 22 m (1,320 m²),
standing at one of the main entrances, internal features like a house (podium,
platforms, bin), finds of miniature vessels, clay tokens and a gold hair
ornament (§3.3).

- Parent `template_structure_wonder`. Cost 1,800 wood, 800 food, 200 stone,
  700 flint (vanilla 1,000 wood, 1,500 stone, 1,000 metal; same 3,500 total,
  moved away from stone, §9.5).
- Requirement: phase 3 and **three Burnt House Mounds** (entity-count
  requirement on the template).
- Keeps the vanilla wonder's trickle and the *Gathering of the Many* tech.
- Aura (global): Houses +2 population (still bound by the population cap) and
  all structures +20 % capture points.

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| Defence tower | **Absent**: no towers, bastions or gates in any source (§3.4) | Two-storey Houses shoot arrows when garrisoned (dispersed defence through the rings); Settlement Hall keeps its arrows; houses, halls and mounds resist capture; the cheap Enclosure Ditch |
| Stone walls, stone fortress | **Absent** (no stone architecture, §9.5, §11) | the Enclosure Ditch (cannot be captured, only crush damages it); the Plaza Hall trains the elite but is not a fort (no default arrows, health −30 %) |
| Separate Barracks, Temple | **Merged** into the Neighbourhood Hall (§3.3, §11: temples not attested) | built from phase 1, so a 0 A.D. player finds military training at once |
| Market | **Merged** into the Settlement Hall (§3.3) | barter and trade routes between Settlement Halls; more halls can be built from phase 2 |
| Farmstead | **Merged** into the House (§5.2) | civ bonus 1 |
| Cavalry (raid, hunt, scout) | **Absent** (DESIGN rule; riding not attested, §11) | Dart Thrower (fast, far-seeing), Bowman (+15 % meat gather), a starting Dart Thrower as scout |
| Siege | **Absent** (README rule) | Axe-hammer Warriors deal crush damage (the maceman's), which hurts structures; capture |
| Slinger | **Absent** (not attested, §11) | Bowmen and Dart Throwers |
| Warships, transport | **Absent** (boats not attested, §8) | Dugout Canoe for fishing only; on water maps the civ is weak by design |
| War dogs | **Absent** (dogs not covered by the sources read, §5.2) | — |
| Second champion | only one champion type | Copper-axe Bearer is strong but capped; the melee line is otherwise the best upgraded of the core (copper casting) |

## 11. Common core

Core: Fertile Crescent → Europe (Çatal Höyük, Linear Pottery, Cardial,
Cucuteni–Trypillia, Neolithic Orkney). A core item must be held by every
member's dossier (README), so the list is short.

**Proposed for the core (evidence in each dossier):**

| Item | Çatal Höyük | Linear Pottery | Cardial | Orkney | Trypillia |
|---|---|---|---|---|---|
| Cereal Field (crop set per civ) with **barley** | naked barley (§5) | barley minor (§5.1) | naked six-row barley a staple (§5) | barley the attested cereal (§5.2) | barley, incl. naked (§5.1) |
| **Cattle** and **sheep** as domestic animals | sheep from the start, cattle domestic after c. 6500 BC (§5) | cattle main, sheep (§5.2) | sheep, cattle (§5) | cattle, sheep (§5.1) | cattle, sheep/goat (§5.2) |
| **Pottery** (a kiln or pottery technology; style per civ) | present, unpainted (§11) | present (§11) | present, shell-impressed (§11) | Grooved Ware (§11) | painted (§11) |
| **Saddle quern / grinding stone** technology (grain) | grinding stones (§5, §6) | saddle querns ubiquitous (§5.1) | querns, handstones (§6) | saddle querns (§6) | querns, grinding troughs (§3.2, §6) |
| **Polished stone axe or adze** technology (wood) | ground-stone axes (§6) | shoe-last adzes (§6) | polished axes and adzes (§6) | polished stone axes (§6) | polished stone axes and adzes (§6) |
| **Woven cloth** (clothing/armour technology) | bast tabby (§11) | flax, whorls, loom weights (§11) | flax cord, loom weights (§11) | cloth impressions (§11) | tabby on looms (§11) |
| **Bowman** (citizen archer) | probable (§11) | present (§11) | present (§11) | probable (§11) | few arrowheads (§11) |

The support worker of both sexes is shared by all as a mechanic, not as a
finding.

Not core, though shared by most: goats (absent from Orkney's lists), pigs (not
kept at Çatal Höyük), dogs (hypothesis at Orkney and Trypillia), flint sickle
blades (rare at Çatal Höyük, not reported for Orkney), maceheads (none in the
Cardial dossier), boats (Cardial and Orkney only).

**In this design the core items are**: Field, Cattle, Sheep, the Potters' Kiln's
pottery techs (as the core pottery tech, specialised), Polished Stone Axes,
Layered Woven Cloth, Bowman, Household Worker. The quern technology is folded
into *Flint Sickle Inserts* here; if the core adopts a "Saddle Quern" tech,
Trypillia takes it at the Settlement Hall (querns in every house, §3.2) and
*Flint Sickle Inserts* drops to +10 %.

**Unique to Trypillia** (absent or not attested in every sibling dossier):
copper (casting, champions, copper axes); draught cattle and the Ox Sledge;
two-chamber kilns; the house-burning rite and its mounds; the hierarchy of
assembly halls; two-storey houses; houses as food dropsites; the Pasture Camp
for dual husbandry; Flint-working Camps that extend the border to an outcrop;
the mega-site phase; the autonomy/centralisation pair.

**Lacks from the wider core**: no boat beyond a fishing canoe (Cardial and
Orkney had seagoing craft), no megaliths (Orkney), no flat-grave cemeteries
(LBK).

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
| Sledge | present as model, use inferred | Ox Sledge ✔ (inference flagged, section 13) |
| Plough/ard | disputed | Ox-drawn Ard as a weaker, phase 3 *hypothesis* tech ✔ |
| Draught animals | present (cattle) | Ox Traction, Ox Sledge ✔ |
| Domestic horse, riding, cavalry | not demonstrated | no horse, no cavalry ✔ |
| Bow and arrow | arrowheads (few); bow inferred | Bowman, weakened, two ranged upgrades ✔ |
| Sling | not attested | none ✔ |
| Spear/dart | interpretive | Spear Bearer, Dart Thrower, flagged ✔ |
| Shield, armour, helmet, siege engines | not attested | no shield (Spear Bearer pierce −2), no armour object: protection only from hide and cloth garments, flagged; no siege ✔ |
| Boats, sail | not attested | Dugout Canoe for fishing, flagged *hypothesis*; no sail, no transport ✔ |
| Writing, numerals, seals | absent | none; clay tokens and signs not used as a mechanic ✔ |
| Stone monuments, megaliths | absent | wonder is a timber-and-daub hall; phase 3 and wonder costs moved off stone ✔ |
| Palaces, temples | not attested | no palace; worship merged into the Neighbourhood Hall ✔ |
| Cities in the full sense | not attested | no administrative building; halls are integrative, not governmental ✔ |
| Coins, money | absent | barter only ✔ |
| Domestic fowl, camel, donkey | not attested | none trainable ✔ |
| Stirrups, glass, iron tools | absent | none ✔ |

## 13. Hypotheses

Elements of the design not directly attested, with the reasoning.

- **Two-storey houses shooting arrows.** Upper storeys are disputed (§3.2,
  §12); arrows from a house are not attested at all. Reason: the civ lacks any
  tower (§3.4), and a dispersed defence from the rings fits a settlement of
  houses better than an invented tower.
- **Burnt House Mound effects** (capture resistance, faster rebuilding nearby,
  healing with *Rites at the Ruin*). The rite, its fuel cost, the mounds and
  later rituals are attested (§3.1, §9.1); its meaning is not (§12). Readings in
  the dossier (potlatch analogy, social levelling, "materialized consensus")
  all concern community cohesion, which 0 A.D. expresses as capture points.
- **Houses as food dropsites.** Storage in vessels and bins inside houses is
  attested (§5.2), the absence of granaries is a negative finding.
- **Border reach of the Flint-working and Pasture Camps.** A specialised
  flint-extraction settlement (Bodaky, §5.3) and seasonal pasture camps outside
  the settlement (§5.2) are attested; that they extend the territory is a game
  reading of those outlying sites, kept within the culture's own land.
- **Work Camp.** No storehouse is known; the mechanics need a wood and stone
  dropsite.
- **Weapon techs at the Potters' Kiln.** Kilns are the attested neighbourhood
  craft installation (§6); stone axes and flint points were not made in kilns.
  The Kiln holds the Forge role so that a 0 A.D. player finds weapon upgrades
  where expected; crucible casting genuinely belongs to pyrotechnology.
- **Healer and Hearth Care.** No healing practice is attested.
- **Hide Garments and Layered Woven Cloth as protection.** Tanning, weaving
  and the tools are attested (§4); their use as protection is not. They replace
  armour, which is not attested (§11).
- **Dart Thrower as a fast runner.** Dart tips are Videiko's interpretive
  reading (§7); the speed bonus is a gameplay substitute for cavalry.
- **Spear Bearer.** Flint spear tips are interpretive (§7, §11).
- **Ox-drawn Ard.** Disputed (§5.1); included as a weaker late tech, and the
  first to remove if the dispute is settled against it.
- **Ox Sledge as trader.** Sledge models and traction pathologies are attested;
  sledges carrying trade goods are Chapman's suggestion for salt (§8).
- **Dugout Canoe and River Landing.** Rivers were fished (§5.2); no boat is
  attested (§8).
- **Leather Carrying Bags.** Tanning is attested, bags are not.
- **Neighbourhood Muster**, **Feasting Pits as experience**. Feasting is
  attested (§9.2), its effect on fighters is a game abstraction.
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

| Entity | Look | Reuse |
|---|---|---|
| Settlement Hall | a large one-storey hall (~190 m², Maidanetske mega-structure 3): 3.5 m walls of clay over split timber, rammed-earth floor, raised oval fireplace, loom weights and grinding troughs as props | new model; the Woikos LBK longhouse frame (timber posts, long roof) can serve as a placeholder |
| House | 12.7 × 4.8 m rectangle on a thick clay platform, white/red painted walls, round window opposite the door, reed roof, oven seen through the door, storage jars | new Blender procedural model (simple box with platform, suited to `bpy`) |
| Two-storey House | the same with a timber-framed lower cabin and a daub upper floor (Talianky reconstruction, 7 × 4 m, up to 6 m high) | variant of the House model |
| Burnt House Mound | low mound of reddened, vitrified daub fragments with pottery sherds and animal bones; a smouldering variant for the upgrade | new; cheap (terrain decal and rubble props); a burning variant uses vanilla fire particles |
| Field | emmer, einkorn, barley and pea plots | vanilla `generic_field` actors with a pea variant |
| Cattle Pen | wattle fence near houses, a byre roof | **Woikos pen** |
| Pasture Camp | light fence, a small round hut (seasonal round huts exist, §3.2) | Woikos pen, scaled down, plus a small hut |
| Work Camp | timber stack, split logs, ground-stone working area | **Woikos work camp** |
| Flint-working Camp | knapping floor, heaps of grey and black Volhynian flint, long blades, cores | Woikos work camp with flint props |
| Potters' Kiln | two-chamber updraft kiln of clay with a firing pit and stacked painted pots | new model |
| Neighbourhood Hall | a hall of 120–475 m², larger version of the House, horned façade | House model scaled, or Woikos longhouse as placeholder |
| Plaza Hall | hall of ~500 m² at a plaza, internal wall, raised fireplace | Settlement Hall model scaled |
| Great Assembly House | 60 × 22 m daub-and-timber hall at an entrance gap of the ditch, podium, platforms, rows of miniature vessels | new model; the most important new art |
| Enclosure Ditch | ditch with an earth bank, segmented pits for the causewayed form; the tech adds a timber fence | ditch is new; **Woikos palisade** for *Palisaded Bank* |
| River Landing | a few posts on a bank with dugouts pulled up | new, small |
| Household Worker | plant-fibre tabby tunics or wraps, leather footwear, copper beads and small copper plates sewn on clothes on some, red body-line painting as a variant (all clothing is an extrapolation, §4, §12) | **Woikos LBK-style unit actors** with new textures |
| Axe-hammer Warrior | as the worker, with a sandstone shaft-hole axe-hammer | LBK actor, new axe prop |
| Spear Bearer, Dart Thrower | flint-tipped spear; bundle of darts | LBK actor, vanilla spear/javelin props retextured |
| Bowman | simple self bow, flint-tipped arrows | LBK actor |
| Copper-axe Bearer | green-brown copper hammer-axe, copper bracelets and beads, a gold or copper hair ornament on some | LBK actor, new prop |
| Healer | older figure carrying a painted vessel | LBK actor |
| Ox Sledge | wooden runner sledge with a load of pots, flint and salt, drawn by two small oxen | new sledge model; vanilla cattle actor for the oxen |
| Dugout Canoe | small log boat | new |
| Cattle, Sheep, Goat, Pig | small-bodied cattle (scale ~0.85) | **vanilla fauna** (cattle, sheep, goat, pig) |
| Heroes | Speaker with a stone mace and painted cloth; Axe-bearer with copper hammer-axe and copper ornaments; Keeper with a torch and a figurine | LBK actors, new props |

Map fauna for hunting (§5.2): red deer and boar (vanilla). Aurochs (sampled at
Kosenivka) has no vanilla actor.

## 15. Open questions

1. **Burnt House Mound strength.** Its value (capture resistance, rebuild
   speed, wonder requirement) is untested; a self-play batch should measure how
   often players burn houses and whether the rite is a trap or a must.
2. **Houses as food dropsites** may be too strong early. Fallback: Houses
   receive food only from phase 2, with a small Farmstead-like "Threshing
   floor" in phase 1.
3. **Trade between Settlement Halls**: whether one civic-centre type as both
   ends of a route feels right, or a small "Exchange Ground" should be added.
4. **Two-storey houses**: kept as an upgrade although Hofmann et al. doubt full
   storeys (§3.2, §12). The alternative is a raised platform with a low storage
   space under it, which would remove the arrows.
5. **Copper-axe Bearer cap** (5 per Plaza Hall, +5 hero, +3 per hall by tech):
   a guess at "present but scarce"; whether one capped champion is enough for
   phase 3 against civilisations with two champion types.
6. **Weak ranged line**: whether two ranged upgrades and −10 % attack leave the
   civ playable against archer-heavy civilisations (Cardial bows).
7. **The autonomy/centralisation pair** shows a scholarly disagreement as a
   choice; whether the owner wants research disputes reflected that way.
8. **Dogs**: a later source may add them (hunting dog, herding aura).
9. **Quern technology**: depends on whether the core adopts a shared
   "Saddle Quern" tech (section 11).

### AI adaptations

Needed in the mod's copy of Petra; the game is not shaped around them.

- **Flint-working Camp.** Petra must build the flint-only dropsite at an
  outcrop inside or at the edge of its territory (using the camp's larger
  border reach to bring an outcrop in), and send wood and stone to the Work
  Camp only.
- **Houses as food dropsites.** With no Farmstead, Petra must lay out Fields
  around Houses and count Houses as food dropsites.
- **Merged roles.** Training and worship are in the Neighbourhood Hall
  (classes `Barracks` and `Temple`), barter and trade in the Settlement Hall
  (class `Market`); trade routes run between Settlement Halls, so Petra needs
  two of them before training Ox Sledges.
- **Phase requirements.** Petra must build toward the named entity counts (6
  Houses and a Neighbourhood Hall; 3 Neighbourhood Halls and 16 Houses), which
  ask for specific buildings rather than vanilla's any five village
  structures.
- **House upgrades.** Petra must research *Upper Floors* and upgrade Houses,
  garrison Two-storey Houses under attack, and decide when to burn a House,
  at least three times before the wonder.
- **Choices and caps.** The autonomy/centralisation pair, the Copper-axe Bearer
  cap tied to Plaza Halls, and the gateless Enclosure Ditch (a gap left as a
  causeway) need explicit handling.
- **Pasture Camp and River Landing.** Petra must place Pasture Camps at the
  border of its territory, near grazing room; on water maps the River Landing trains fishing canoes only,
  so Petra must not wait for a transport.
