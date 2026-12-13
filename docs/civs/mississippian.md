# Mississippian (Cahokia)

Design of the Mississippian civilisation, from the research dossier
[../research/mississippian.md](../research/mississippian.md). Window AD
1050–1350 (Lohmann to Sand Prairie phases) in the American Bottom; Phase 3
is the Stirling-phase height (AD 1100–1200), as the dossier adopts. Section
references (§3, §7…) point to that dossier; *hypothesis* marks what it does
not attest, with the reasoning in section 13 below.

**Political reading.** The civilisation is designed as a **complex chiefdom**,
the majority reading (§2: Milner, Anderson, UNESCO). It has kin-based noble
lineages, a paramount, feasting and mass labour, and no state machinery: no
bureaucracy, no standing army, no taxation. Champions are a small noble
following under a hard cap, not a professional force; resources come from
households and feasts, not tribute techs.

Numbers are relative to the vanilla 0 A.D. 0.28 parent template unless a cost
is natural in absolute terms. All parent templates named here exist in
`binaries/data/mods/public/simulation/templates/` of v0.28.0.

## 1. Identity

A river civilisation of earth, maize and the bow. The Mississippians build
their power by **moving earth**: their temples, elite houses and their wonder
stand on platform mounds raised in stages by crowds of basket carriers, so
they spend food and build time where other civilisations spend stone. Their
economy is **dispersed and diverse**: single-family farmstead houses stand
among the fields with small pit granaries dug beside them, women farm a mix of native seed crops and maize
with stone and shell hoes, archers hunt deer on the bluffs, and canoes fish
the oxbow lakes. Their army is **archer-heavy**, with club-wielding melee
infantry and a small noble following; their towns close up behind timber
stockades with bastions in Phase 3.

**Strengths.** Strong, cheap farming with no wood tax on fields and cheap pit
granaries close to every field; meat and fish
on top of fields; the best archers and the best timber defences of the mod's
early cores; buildings that become very sturdy once raised on mounds; low
stone needs, so stone can be traded away at the exchange ground.

**Weaknesses.** No livestock (no corral, no sheep or cattle to fall back on);
no armour beyond hide mantles, so melee infantry is fragile; the small pit
granaries scattered among the fields are soft raid targets; mound buildings take long to build
and need many hands; champions are capped and come late; no siege and only
clubs against buildings.

## 2. Phases

| Phase | Name | Window | Content | Basis |
|---|---|---|---|---|
| 1 | **Bottomland farmsteads** | Lohmann founding, c. AD 1050 | The "Big Bang": a plaza and the chief's house on a low mound, wall-trench farmstead houses scattered among fields, hunting, fishing, canoes, a council house for war parties, sweat lodges, a log palisade | §1, §3.1, §3.4 |
| 2 | **Planned centre** | Lohmann–early Stirling, 1050–1150 | Mound-building programme: secondary mound towns, mound-top temple, ridge-top mortuary mound (Mound 72), post circle, chunkey ground, exchange ground; maize, chert hoes, Ramey ware, shell beads | §3.1, §3.2, §5, §6, §9 |
| 3 | **Paramount centre** | Stirling height, 1100–1200 (to c. 1200 for copper) | The paramount's house on the great mound, noble champions and heroes, the bastioned stockade, the copper workshop, the Great Mound wonder | §3.2, §3.3, §6, §13 |

Phase techs keep vanilla requirements (structure counts) and timings. Their
cost moves from stone to food: the phase-ups are feasts that feed the
labour (Mound 51 feasting pit, §3.2).

- **Phase 2** (`phase_town_generic` pattern): vanilla food and wood cost,
  stone cost replaced by the same amount of food.
- **Phase 3** (`phase_city_generic` pattern): vanilla cost, stone cost cut by
  half, the other half paid in food; requires a Mound-top temple (the
  platform-mound programme is what made the centre).

The decline (Moorehead and Sand Prairie, 1200–1350) is not a phase: phases are
growth (DESIGN.md). Moorehead-dated elements inside the window (the copper
workshop, c. 1200) enter at the end of Phase 3.

## 3. Start

| Entity | Count | Note | Basis |
|---|---|---|---|
| Plaza centre | 1 | civic centre | §3.2 |
| Woman farmer | 4 | as vanilla female citizens | §4, §5 |
| Bowman | 2 | ranged citizen-soldiers | §7 |
| Clubman | 2 | melee citizen-soldiers | *hypothesis* (§12) |
| Deer hunter | 1 | replaces vanilla's starting cavalry: scout and hunter | §5 |

Starting resources as vanilla.

## 4. Buildings

20 buildable structures (the stockade counts once as a wall set).

| # | Name | Role / vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| 1 | **Plaza centre** | Centre / `template_structure_civic_civil_centre` | 1 | Woman farmer, Earth carrier, Bowman, Clubman, Deer hunter, Camp dog; centre techs, phases | Chief's house on a low platform mound beside an open plaza. Cost: stone −100 %, replaced by +150 food; build time +10 %. Upgrade **Raise the chief's mound** (Phase 2; 300 food, 100 wood, 60 s): health +20 %, vision +10 m, +1 default arrow | §3.2 |
| 2 | **Mound town** | Secondary centre / `template_structure_civic_civil_centre_military_colony` | 2 | Woman farmer, Earth carrier, Bowman, Clubman, Deer hunter | Smaller mound centre (Mitchell, East St. Louis, Trempealeau). Cost −30 % against the Plaza centre, territory −20 %, population bonus 10 (parent 20); capturable more easily (capture points −20 %) | §3.1 |
| 3 | **Farmstead house** | House / `template_structure_civic_house` | 1 | Woman farmer, Earth carrier (after *Newcomers from the uplands*); house techs | Single-family wall-trench house of mat walls with earth banked against them, scattered among the fields. Population 5 (as parent), health −10 % | §3.1, §3.4 |
| 4 | **Pit granary** | Food dropsite / `template_structure_economic_farmstead` | 1 | farming techs | Bell-shaped, mat-lined storage pits beside a small semi-subterranean granary, with a drying rack for meat and maize; takes all food. Cost wood −50 %, build time −30 %, footprint about half the parent's, health −40 %: cheap enough to dig one beside every few plots, so the farmsteads stay dispersed among their fields | §3.4 (storage pits, semi-subterranean granaries, drying racks), §5 (harvests stored in underground pits) |
| 5 | **Garden plot** | Crops / `template_structure_resource_field` | 1 | — | Mixed plot of maygrass, chenopod, sunflower, squash and later maize. Cost wood −20 % (fire-cleared prairie, not timber fences) | §5 |
| 6 | **Open-sided shelter** | Wood, stone and flint dropsite + tool craft / `template_structure_economic_storehouse` | 1 | gathering and tool techs | Canopied work shelter; merges the storehouse with tool-making (no workshop is excavated; crafts were household and part-time) | §3.4, §6 |
| 7 | **Canoe landing** | Water / `template_structure_military_dock` | 1 | Fishing dugout, Trade dugout; fishing and canoe techs | Food (fish) dropsite on a creek or lake shore; trains no warship. Cost −25 %, health −30 % | §8 (*analogy*) |
| 8 | **Council house** | Military training + weapon techs / `template_structure_military_barracks` | 1 | Bowman, Clubman, Deer hunter; weapon techs | Large square meeting house where kin war parties muster; it is not a garrison barracks. Also holds the weapon techs a forge would hold. Garrison 10 (parent as is) | §3.4 (Grossmann, Range) |
| 9 | **Sweat lodge** | Healing (garrison) / `template_structure_civic_temple` | 1 | — | Small round lodge: garrison 6, heals garrisoned units at the parent temple's rate; trains no healer, no aura. Cost 100 wood, 50 stone | §3.4 (Range nodal hamlets) |
| 10 | **Log palisade** | Defence / `template_structure_defensive_palisade` | 1 | — | Vanilla palisade, oak and hickory logs | §3.3 |
| 11 | **Lookout platform** | Tower / `template_structure_defensive_tower_sentry` | 1 | lookout tech | Raised log platform for archers; does not upgrade to a stone tower (no stone towers). Cost wood only (+20 wood, stone −100 %) | *hypothesis* (§3.3 bastions) |
| 12 | **Mound-top temple** | Worship / `template_structure_civic_temple` | 2 | Curer; temple techs | Thatched temple on a platform mound. Cost: stone −50 %, replaced by food; build time +25 %. Upgrade **Raise the temple mound** (Phase 3; 400 food, 100 wood, 90 s): health +30 %, aura range +50 %, vision +10 m | §3.2, §9 |
| 13 | **Ridge-top mound** | Mortuary monument / `template_structure_special` | 2 | mortuary techs | Low ridge-topped burial mound (Mound 72). Limit 1. Aura: structures within 60 m +2 capture points regeneration per second; heroes within 60 m +10 % attack | §3.2, §9 |
| 14 | **Post circle** | Calendar monument / `template_structure_special` | 2 | calendar techs | Ring of red-cedar posts aligned to solstices and equinoxes (woodhenge). Limit 1. Global aura: Woman farmers +5 % grain gather rate. Cost wood only (300 wood), build time long (120 s) | §3.2, §9 |
| 15 | **Chunkey ground** | Games plaza / `template_structure_special` | 2 | chunkey techs | Levelled plaza for chunkey. Limit 1 per centre. Aura: own soldiers within 50 m gain experience slowly while idle (+1 XP per 2 s); no vanilla aura grants experience, so this needs a JavaScript component | §6, §9 |
| 16 | **Exchange ground** | Exchange / `template_structure_economic_market` | 2 | Porter; exchange techs | Open landing and plaza for down-the-line exchange of hoes, shell, copper, mica. Barter and land trade as the parent | §5 |
| 17 | **Paramount's mound house** | Elite / `template_structure_military_fortress` | 3 | Noble bowman, Noble clubman, heroes; elite techs | Large house (400–800 m² summit building) on a terraced platform mound. Cost: stone −60 %, replaced by food; build time +30 %. Upgrade **Add a terrace** (once; 500 food, 150 wood, 120 s): health +25 %, +3 default arrows, vision +15 m | §3.2 |
| 18 | **Copper workshop** | Prestige craft / `template_structure_military_forge` | 3 | copper techs | Small building on a mound with a ceremonial fire, where native copper is hammered and annealed into sheet. Limit 1. No weapon or armour techs | §2, §6 (Mound 34) |
| 19 | **Bastioned stockade** | Wall set / `template_structure_defensive_wall_long`, `_medium`, `_short`, `_wall_tower`, `_wall_gate` | 3 | stockade techs | Timber stockade with a bastion every wall segment and screened gates. Wood instead of stone (cost: stone → same amount of wood ×1.2); health −15 % against the vanilla stone wall; bastions (`_wall_tower`) shoot arrows when garrisoned | §3.3 |
| 20 | **Great Mound** | Wonder / `template_structure_wonder` | 3 | wonder tech | See section 9 | §3.2 |

**Mound upgrades.** Raising a mound is an upgrade of the standing building,
not a new building: the player builds the house or temple, then pays food and
sends builders to heap earth under it. The upgrade is worked like a
foundation: progress scales with the builders on it (Earth carriers best), and
the building keeps working, with its garrison, production queue and health
ratio, while the mound rises. Vanilla upgrades (the `Upgrade` component, as the
sentry tower's upgrade to a defence tower) are timed and take no builders, so
this needs a JavaScript extension of `Upgrade`; the times given are base build
times, as for a foundation. Upgrades cost mostly **food** (feeding the
carriers) and long time, little wood and no stone, so the civilisation's
monumental investment is time and food, never stone (§3.2: earth carried in
baskets from borrow pits).

## 5. Units

15 trainable entities: 5 support units, 3 citizen-soldiers, 2 champions,
2 boats, 3 heroes.

| # | Name | Role / vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|---|
| 1 | **Woman farmer** | Support worker / `template_unit_support_female_citizen` | stone knife (as parent) | 1 | Plaza centre, Mound town, Farmstead house* | Grain gather rate +10 % (civ bonus). Can fish from the shore after *Seine nets* (food.fish 0.5, the vanilla `support_slave` rate) | §4, §5 |
| 2 | **Earth carrier** | Support worker / `template_unit_support_civilian` | none to speak of (parent's dagger, attack −50 %) | 1 | Plaza centre, Mound town, Farmstead house* | Basket carrier and builder: build rate +25 %, +40 % on mound structures and mound upgrades (class `Mound`); wood, stone and flint gather as parent; carry capacity +5. Cost 50 food (as parent). Cannot gather grain | §3.2, §6 (baskets) |
| 3 | **Curer** | Healer / `template_unit_support_healer` | — | 2 | Mound-top temple | As parent. Ritual curer with Black Drink beaker and gourd rattle | *hypothesis* (§9) |
| 4 | **Porter** | Trader / `template_unit_support_trader` | — | 2 | Exchange ground | On foot with a burden basket (no pack animal): walk speed −10 %, health −20 %, cost −20 % | §5, §8 |
| 5 | **Camp dog** | Scout animal / `template_unit_dog` | bite | 1 | Plaza centre | Village dog used as scout: attack −50 %, health −30 %, cost 30 food (parent 100); vision +10 m; limit 5. Not a war dog | §5 (dogs), §8; scout use *hypothesis* |
| 6 | **Bowman** | Ranged citizen-soldier / `template_unit_infantry_ranged_archer` | self bow, small triangular "Cahokia" points | 1 | Plaza centre, Mound town, Council house | The civilisation's core soldier. As parent; range +4 m (civ bonus); meat gather rate +25 % | §6, §7 |
| 7 | **Deer hunter** | Light ranged citizen-soldier / `template_unit_infantry_ranged_archer` | lighter bow | 1 | Plaza centre, Mound town, Council house | Fills cavalry's scouting and hunting roles. Walk speed +20 %, health −25 %, attack −20 %, range −10 %, vision +15 m, meat gather rate +60 %, meat capacity +10; cost 50 food, 30 wood | §5 (deer from the bluffs) |
| 8 | **Clubman** | Melee citizen-soldier / `template_unit_infantry_melee_maceman` | wooden war club | 1 | Plaza centre, Mound town, Council house | As parent, crush damage against structures +20 % (the civ's only answer to buildings besides capture); hack resistance −1 (no armour); cost −10 food | *hypothesis* (§7, §12) |
| 9 | **Noble bowman** | Champion archer / `template_unit_champion_infantry_archer` | fine bow, exceptionally made points in sorted bundles | 3 | Paramount's mound house | As parent; range +6 m, spread −15 %; shell-bead and copper ornaments. Shares the champion cap (see below) | §3.2, §7 (Mound 72 arrow bundles), §4 |
| 10 | **Noble clubman** | Champion melee / `template_unit_champion_infantry_maceman` | heavy club with ground-stone head | 3 | Paramount's mound house | As parent; walk speed +5 %, hack resistance −1 (no armour). Shares the champion cap | *hypothesis* (§12, SECC iconography §9) |
| 11 | **Fishing dugout** | Fishing boat / `template_unit_ship_fishing` | — | 1 | Canoe landing | Dugout canoe: health −25 %, cost −25 % (civ bonus 4), walk speed −10 % | §8 (*analogy*), §5 |
| 12 | **Trade dugout** | Trade + transport / `template_unit_ship_merchant` | — | 2 | Canoe landing | Large dugout; garrison 10 (parent 15), garrison list adds `Infantry` so it ferries soldiers; health −30 %, cost −25 % | §8 (*analogy*; canoes at Cahokia *hypothesis*) |
| 13 | **The paramount** | Hero / `template_unit_hero_infantry_archer` | bow | 3 | Paramount's mound house | See section 8 | §3.2, §10 |
| 14 | **The noblewoman of the beaded burial** | Hero / `template_unit_hero_infantry_archer` (attack −50 %) | bow | 3 | Paramount's mound house | See section 8 | §4, §9, §10 |
| 15 | **The falcon dancer** | Hero / `template_unit_hero_infantry_swordsman` | long chert knife | 3 | Paramount's mound house | See section 8 | §4, §6, §9 |

\* Farmstead houses train Woman farmers and Earth carriers only after the
Plaza centre tech *Newcomers from the uplands*.

**Champion cap.** Noble bowmen and Noble clubmen together are limited to 15
(raised to 20 by *Noble lineages*), with 0 A.D.'s `EntityLimits` on a
`Champion` class; vanilla limits change only with entities, so the rise by a
technology needs a small JavaScript component. They are the kin of the noble lineages, not a standing army
(§2). To make up for it, both champions cost 10 % less than their parents and
train 20 % faster.

**No siege, no cavalry.** Buildings fall to capture and to clubs (crush).
Cavalry's roles go to the Deer hunter (hunting, raiding, scouting) and the
Camp dog (scouting).

## 6. Technologies

55 technologies (including the two phase techs, excluding the mound and
wonder upgrades). Costs are absolute; effects are relative and follow vanilla
patterns (`soldier_attack_ranged_01` multiplies damage by 1.15,
`gather_wicker_baskets` multiplies a gather rate, `barracks_batch_training`
adds to `Trainer/BatchTimeModifier`…).

### Plaza centre

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 1 | Newcomers from the uplands | 1 | 200 food, 100 wood | Farmstead houses train Woman farmers and Earth carriers (pattern `unlock_females_house`) | §3.1 (upland people moved to the bottomland), §4 (20–30 % immigrants) |
| 2 | Deer drives on the bluffs | 1 | 150 food, 100 wood | Soldiers +20 % meat gather rate | §5 (deer brought from the eastern bluffs) |
| 3 | Gourd containers | 1 | 100 wood | Woman farmers +5 food capacity | §5, §6 (bottle gourd, gourd vessels) |
| 4 | Drying racks | 2 | 200 wood, 100 food | Meat and fish capacity +5 for all gatherers | §3.4 (racks for meat, gourds, maize, inferred) |
| 5 | Great feast | 2 | 600 food, 200 wood | Structures and upgrades build 15 % faster (feeding the labour) | §3.2 (Mound 51 feasting pit) |
| 6 | Phase 2: Planned centre | 1→2 | see section 2 | Phase 2 | §1, §3.2 |
| 7 | Phase 3: Paramount centre | 2→3 | see section 2 | Phase 3 | §3.2 |

### Pit granary (farming)

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 8 | Fire-cleared prairie | 1 | 100 food, 50 wood | Garden plots −25 % wood cost, −20 % build time | §5 (clearing by burning) |
| 9 | Mussel-shell hoes | 1 | 150 food, 50 wood | Woman farmers +10 % grain gather rate | §6 (hoes of mussel shell), §13 |
| 10 | Hunger-gap crops | 1 | 200 food, 100 wood | Garden plots +10 % gather rate; maygrass and chenopod added to the plot's look | §5 (maygrass ripens before green corn) |
| 11 | Maize | 2 | 400 food, 200 wood | Woman farmers +15 % grain gather rate; maize appears in the plots | §5 (maize present, rising) |
| 12 | Mill Creek chert hoes | 2 | 300 food, 150 flint | Woman farmers +15 % grain gather rate (requires Mussel-shell hoes) | §5, §6 (imported chert hoes) |
| 13 | Green-corn harvest | 3 | 800 food, 300 wood, 100 flint | Woman farmers +15 % grain gather rate (requires Maize) | §5 (maize dominant late) |

### Farmstead house (housing)

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 14 | Curtain-wall framing | 1 | 100 wood | Farmstead houses −30 % build time | §3.4 (Alt and Pauketat's prefabricated walls) |
| 15 | Sleeping platforms | 2 | 200 food, 200 wood | Farmstead houses +1 population | §3.4 (platforms along the walls) |
| 16 | Earth-banked walls | 2 | 150 food, 150 wood | Farmstead houses +30 % health, +30 % capture points | §3.4 (earth banked against mat walls) |

### Open-sided shelter (gathering and tools)

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 17 | Ground-stone celts | 1 | 200 food, 50 stone | Workers +15 % wood gather rate | §6 (celts) |
| 18 | Girdling and burning | 2 | 250 food, 200 wood | Workers +15 % wood gather rate (requires Ground-stone celts) | §5 (girdling trees, burning underbrush) |
| 19 | Antler billets and pressure flakers | 1 | 200 food, 100 wood | Workers +15 % flint gather rate | §6 (bone and antler tools) |
| 20 | Tabular chert nodules | 2 | 300 food, 200 wood | Workers +15 % flint gather rate, +5 flint capacity | §5 (Mill Creek tabular nodules) |
| 21 | Pecking and grinding | 1 | 200 food, 100 wood | Workers +15 % stone gather rate | §6 (pecked chunkey stones, ground celts, grinding stones) |
| 22 | Burden baskets | 1 | 150 wood | Workers +5 wood, stone and flint capacity | §6, §8 (baskets carried stone and earth) |
| 23 | Mussel-shell scrapers | 2 | 200 food, 100 wood | Workers +10 % meat gather rate (butchering) and +10 % wood gather rate for Earth carriers | §6 (shell knives and scrapers for wood, bone, hide) |

### Canoe landing

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 24 | Seine nets | 1 | 150 wood, 50 food | Woman farmers can fish from the shore (food.fish 0.5); fishing dugouts +10 % gather rate | §5 (seine nets, fish taken in shrinking pools) |
| 25 | Bone hooks and fish weirs | 2 | 250 wood, 100 food | Fish gather rate +20 % for all | §5, §6 (bone hooks; weirs among perishables) |
| 26 | Charred and adzed dugouts | 2 | 200 wood, 100 stone | Boats −25 % build time, +15 % health | §8 (charring and tool marks on the Guth dugout, *analogy*) |

### Council house (weapons and war parties)

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 27 | Cahokia points | 1 | 200 food, 100 flint | Ranged soldiers +15 % attack | §6, §7 (small notched points) |
| 28 | Sorted arrow bundles | 2 | 400 food, 200 flint | Archers −15 % spread (more accurate) | §7 (Mound 72 points sorted into categories) |
| 29 | Long-distance points | 3 | 600 food, 400 flint | Ranged soldiers +15 % attack (requires Cahokia points) | §5, §7 (Mound 72 points from Oklahoma to Wisconsin) |
| 30 | Hardwood war clubs | 2 | 300 food, 200 wood | Melee soldiers +15 % attack | *hypothesis* (§12) |
| 31 | Celt-headed clubs | 3 | 500 food, 300 flint, 100 stone | Melee soldiers +15 % attack and +25 % crush against structures | *hypothesis* (§7 axe damage in the eastern woodlands, §6 celts) |
| 32 | Hide and fur mantles | 2 | 400 food, 200 wood | Soldiers +1 hack and +1 pierce resistance | §4 (deerskin, furs and hide capes; *hypothesis* as protection) |
| 33 | Kin war parties | 2 | 300 food, 200 wood | Council house batch time modifier −0.1 (pattern `barracks_batch_training`) | §2 (kin-based leadership); *hypothesis* |
| 34 | Bluff runners | 2 | 300 food, 150 wood | Deer hunters +10 % walk speed, +10 m vision | §5 (deer from distance); *hypothesis* |

### Sweat lodge, Lookout platform, stockade

| # | Tech | Building | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|---|
| 35 | Sweat bath | Sweat lodge | 1 | 150 wood, 50 stone | Garrison heal rate +50 % | §3.4 (sweat lodges) |
| 36 | Lookout watch | Lookout platform | 1 | 100 food, 100 wood | Lookout platforms +1 default arrow (pattern `tower_watch`) | *hypothesis* |
| 37 | Clay-coated posts | Bastioned stockade | 3 | 300 food, 300 wood | Palisade and stockade +25 % health | §3.3 (perhaps clay-covered against fire and moisture) |
| 38 | Archers in the bastions | Bastioned stockade | 3 | 400 food, 200 flint | Bastions and Lookout platforms +1 arrow per garrisoned archer beyond the parent | §3.3 (bastions from which archers could shoot) |
| 39 | Stockade rebuilding | Bastioned stockade | 3 | 500 food, 300 wood | Wall set −20 % build time, repair rate +50 % | §3.3 (rebuilt four times, 20,000 logs each) |
| 40 | Screened entrances | Bastioned stockade | 3 | 200 food, 200 wood | Stockade gates +30 % health and capture points | §3.3 (screened entrances) |

### Mound-top temple

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 41 | Black Drink | 2 | 300 food, 100 flint | Curers +25 % heal rate | §9 (Black Drink beakers, imported holly) |
| 42 | Red-goddess figurines | 2 | 300 food, 150 stone | Woman farmers +10 % grain gather rate | §6, §9 (Birger and Keller figurines; fertility symbolism) |
| 43 | Sacred bundles | 3 | 400 food, 200 flint | Mound-top temple aura range +30 %, Curers +20 % heal range (requires the Copper workshop) | §6 (copper sheet for plates on sacred bundles) |

### Post circle

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 44 | Solstice and equinox sightings | 2 | 300 food, 200 wood | Post circle aura becomes +10 % (from +5 %) | §3.2, §9 (posts aligned to sunrise) |
| 45 | Rebuilt circle | 3 | 500 food, 400 wood | Post circle +50 % health; aura also gives Woman farmers +5 % walk speed | §3.2 (rebuilt at least three times, 126 m) |

### Chunkey ground

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 46 | Quartzite chunkey stones | 2 | 300 food, 150 stone | Infantry +5 % walk speed | §6 (discoidals pecked from hard rock) |
| 47 | Games between towns | 3 | 500 food, 200 stone | Plaza centre and Mound towns +20 % territory influence; Mound towns −10 % cost | §9 (Pauketat: chunkey integrated far-flung communities; his reading) |

### Exchange ground

| # | Tech | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 48 | Down-the-line exchange | 2 | 300 food, 200 wood | Barter prices recover 25 % faster after a trade (JavaScript: vanilla barter recovery is a fixed constant) | §5 (down-the-line exchange) |
| 49 | Shell-bead microdrills | 2 | 300 food, 150 flint | Porters and Trade dugouts +10 % trade gain | §6 (microdrills; shell beads as the first craft specialisation) |
| 50 | Ramey ware abroad | 3 | 500 food, 300 wood | Porters and Trade dugouts +10 % trade gain, +20 % health | §6, §10 (Ramey Incised and Powell Plain at Spiro) |

### Copper workshop, Ridge-top mound, Paramount's mound house

| # | Tech | Building | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|---|
| 51 | Repoussé copper plates | Copper workshop | 3 | 400 food, 400 flint | Hero auras +50 % range | §6, §9 (copper plates; hammering and annealing) |
| 52 | Copper gifts | Copper workshop | 3 | 300 food, 300 flint | Tributes sent cost nothing extra and allies receive +10 % (JavaScript: vanilla tribute has no multiplier); trade gain +5 % | §5 (copper worked and exported as diplomatic gifts, one reading) |
| 53 | Shell-bead bier | Ridge-top mound | 2 | 300 food, 200 stone | Heroes +20 % health | §9 (beaded burial on 20,000 shell beads) |
| 54 | Great mortuary rite | Ridge-top mound | 3 | 800 food, 300 flint | Ridge-top mound aura range ×2; all structures +1 capture points regeneration | §9 (Mound 72 mass graves; O'Brien's threat-of-force reading) |
| 55 | Noble lineages | Paramount's mound house | 3 | 500 food, 300 flint | Champion cap 15 → 20; champions −10 % train time | §2 (ranked clans and lineages) |

That is 55 technologies. Mound and wonder upgrades come on top: *Raise the
chief's mound*, *Raise the temple mound*, *Add a terrace*, and the Great
Mound's three terraces (section 9).

## 7. Civilisation bonuses

1. **Earth carried in baskets.** Structures with the `Mound` class (Plaza
   centre, Mound-top temple, Paramount's mound house, Ridge-top mound, Great
   Mound) and all mound upgrades cost food where vanilla charges stone, and
   take longer; Earth carriers build them 40 % faster. *Damping:* the saving
   in stone is paid in food and time, and time is spent by units that do not
   gather meanwhile. Basis §3.2 (50 million cubic feet of earth in baskets),
   §13.1.
2. **Women's fields.** Woman farmers +10 % grain gather rate; Garden plots
   −20 % wood. *Damping:* no corral and no livestock to add a second food
   engine; Pit granaries are fragile, scattered dropsites, so a farming
   economy is a raidable one. Basis §4, §5 (Fritz: women the main farmers).
3. **A bow people.** Bowmen and Noble bowmen +4 m range; soldiers +25 % meat
   gather rate. *Damping:* no armour techs beyond hide mantles, melee
   infantry is fragile (−1 hack resistance), and hunting is a finite map
   resource. Basis §7 (the bow the principal weapon), §5 (deer).
4. **Floodplain lakes.** Canoe landings and boats are 25 % cheaper; Woman
   farmers fish from the shore once *Seine nets* is researched. *Damping:*
   worthless on dry maps; dugouts are weaker than vanilla boats. Basis §3.1
   (oxbow lakes and sloughs), §5 (aquatic food), §8.

**Snowball check.** No bonus multiplies itself: farming and fishing scale with
the number of workers like vanilla, and the large farming tech total
(+75 % for women from techs and buildings, comparable to vanilla's farming
line) is paid in food and flint over three phases. The cheap Pit granary
shortens the walk from field to dropsite as a well-placed vanilla farmstead
does, without growing with the number of houses; its low health makes the
farming economy raidable rather than compounding.

## 8. Heroes

No named person is known from Cahokia (§10). The three heroes are archetypes
from the dossier's candidates, never presented as named individuals. One hero
at a time (vanilla limit).

| Hero | Who | Parent | Effect | Basis |
|---|---|---|---|---|
| **The paramount** | The chief living in the summit building on the great mound, who greets the solstice sun from the mound top (a museum reconstruction) | `template_unit_hero_infantry_archer` | Aura *Command of labour*: own structures and foundations within 60 m are built and repaired 25 % faster. Aura *Solstice greeting*: when garrisoned in the Paramount's mound house or the Great Mound, all soldiers +10 % attack (global; the garrison condition needs a JavaScript component) | §3.2 (summit residence), §9, §10 |
| **The noblewoman of the beaded burial** | The female half of the central male–female pair on the shell-bead bed in Mound 72; nobility of both sexes (Emerson 2016) | `template_unit_hero_infantry_archer`, attack −50 % | Aura *Noble lineage*: Woman farmers and Earth carriers within 80 m +15 % gather and build rate. Aura *Kin obligations*: champions −15 % cost while she lives | §4, §9 (Mound 72 reanalysis), §10 |
| **The falcon dancer** | A ritual performer in a falcon costume, from engraved shell scenes and the Bird Man Tablet (an illustration, not a find) | `template_unit_hero_infantry_swordsman` (long chert knife) | Aura *Falcon dance*: own soldiers within 40 m +15 % attack and +10 % walk speed. Aura *Upper world*: own Mound-top temples heal 30 % faster | §4, §6 (Ramey knives), §9, §10 |

## 9. Wonder

**The Great Mound** (Monks Mound), parent `template_structure_wonder`.

- A four-terraced platform mound with a large thatched summit house. Built
  in **stages** with the worked mound upgrades of section 4: the player builds
  the base (the first terrace, the widest, with the south ramp of log steps),
  then raises the second, third and summit terraces as three upgrades.
- **Cost:** base 1500 food, 1000 wood, 300 stone, long build time (vanilla
  wonder time +20 %); each terrace 800 food, 200 wood, 120 s. No terrace
  costs stone. The total resource cost matches a vanilla wonder, shifted to
  food, and the total time is longer.
- **Effects:** base: the vanilla wonder aura and the *Glorious Expansion*
  tech (pattern `wonder_population_cap`). Second terrace: +15 m vision and
  +2 default arrows. Third terrace: territory influence +20 % for all own
  centres. Summit house: heroes trained at the Great Mound (in addition to
  the Paramount's mound house) and +10 % health for the hero.
- The staged build lets a player who loses the race to a wonder still gain
  from a partial mound, and gives an opponent time to raid it.
- Basis §3.2 (four terraces, south ramp, summit building of 400–800 m²,
  largely built by 1100–1200), §13.1–2.

## 10. Missing roles

| Role | Status | Compensation | Basis |
|---|---|---|---|
| Livestock (`Corral`) | **Missing**: the dog is the only domestic animal; turkey keeping is unstated | Strong hunting (Deer hunter, meat bonuses), shore and canoe fishing, the farming line | §5, §11 |
| Cavalry | Missing (no riding animal) | Deer hunter (fast archer, scout, hunter), Camp dog (scout) | §8, §11 |
| Siege | Missing | Clubmen with crush bonus, *Celt-headed clubs*, capture | §7 |
| Forge | **Split**: weapon techs at the Council house, tool techs at the Open-sided shelter; the Copper workshop is prestige only | Weapon and tool lines still exist, at two buildings; no armour line | §6 (no workshops apart from copper) |
| Armour | Weak: hide mantles only | Range, numbers, mound-raised buildings and the stockade | §4, §7 |
| Warships | Missing (no evidence of naval fighting) | Trade dugouts ferry infantry; archers fight from the bank | §8 |
| Stone towers and walls | Missing | Lookout platforms, bastioned timber stockade | §3.3 |

## 11. Common core

Core: **Americas** (Mississippian, Ancestral Puebloans). No `cores.md` exists
yet; the items below are proposed for it, each checked in both dossiers. A
core holds only what both members had.

| Item | Mississippian | Ancestral Puebloan | Verdict |
|---|---|---|---|
| Maize as a crop (field look and a maize tech) | §5: present, rising, dominant late | §5.1: the staple | **Core**, with different weight: a late tech here, the base crop there |
| Squash | §5: eastern squash, cushaw | §5.1: *Cucurbita pepo*, *C. moschata* | **Core** (field look) |
| Mano and metate maize grinding | §5 | §6.1 | **Core** (art prop, Woman farmer animation) |
| Dog as the shared domestic animal | §5 (burials, refuse) | §5.2 (about 12 dogs) | **Core**: a scout dog unit, cheap, not a war dog |
| Bow and arrow as the main weapon; no sling | §7, §11 | §7, §11 | **Core**: archer citizen-soldier as the basic ranged unit; no slinger, no javelin unit |
| No wheel, no draught or pack animal; loads carried on foot | §8, §11 | §8, §11 | **Core**: traders on foot (Porter-type, slower, cheaper), no wagon, no cavalry |
| Deer hunting | §5 (white-tailed deer, from the bluffs) | §5.2 (mule deer dominate) | **Core**: a meat-gathering tech for soldiers |
| Long-distance prestige exchange in marine shell | §5 (Gulf, Atlantic shell) | §5.3 (Gulf of California shell) | **Core**: an exchange building with prestige-trade techs |
| Elite burial on a bed of beads, male–female or matrilineal nobility | §9 (20,000 shell beads, male–female pair) | §9 (Burial 14, thousands of turquoise and shell beads; matriline) | **Core** as a hero archetype pattern; forms differ |
| Solar alignments | §3.2 (woodhenges) | §9 (corner doorway, solstice) | **Core** as a calendar tech; the building differs (Post circle here) |
| Household pottery, mats, baskets | §6 | §6.2–6.3 | **Core** (art and a basket-capacity tech) |
| Monumental building by carried loads | §3.2 (earth in baskets) | §5.3 (timber carried 75–100 km) | **Core role**, unique forms: mounds here, masonry great houses there |

**Unique to the Mississippian** (not core): earth mounds and mound upgrades;
Earth carrier; fishing and dugout canoes (fish
are absent at Chaco, §5.2 of the Puebloan dossier); the bastioned timber
stockade; cold-worked native copper (Chaco only imported copper bells, its
§5.3, §11); chunkey; Black Drink; Mill Creek chert hoes; Eastern Agricultural
Complex crops (maygrass, chenopod, sunflower, marshelder); the Ridge-top
mound; the Post circle.

**Lacking against the Puebloans:** beans (unattested at Cahokia, §11), the
domestic turkey (unstated, §12) and hence any turkey pen, irrigation canals
and check dams (§5, §11), roads (§8), masonry.

**Clubs** are attested at Chaco (grooved-cobble and antler clubs, its §7) but
only a hypothesis here (§12): a club-armed melee unit can be shared in form,
with the Mississippian one flagged as a hypothesis.

## 12. Anachronism check

Every row of the dossier's §11, checked against this design.

| Dossier §11 item | Status | In the design |
|---|---|---|
| Metal smelting, casting, alloys, iron | Absent | Absent. No metal weapon, tool or armour anywhere |
| Copper | Cold-worked, prestige use | Only the Copper workshop, Phase 3, prestige techs (hero auras, gifts, sacred bundles); no copper weapon or armour |
| Writing | Absent | Absent; no library, no writing tech |
| Wheel, wheeled vehicles, potter's wheel | None reported | Absent: Porters on foot, no cart or wagon, no wheel tech |
| Draught and pack animals, horse, riding | None | No cavalry, no pack animal; Porter walks |
| Domestic livestock | None | No corral, no sheep, goats, cattle or pigs |
| Bow and arrow | Present | Core of the army |
| Sling | Not reported | No slinger |
| Pottery | Present, household | Art only (Ramey ware tech for trade) |
| Weaving, textiles | Present, little preserved; no loom | Mats, nets, baskets in techs; no loom, no cotton |
| Boats | Dugouts; no sail | Dugout canoes only; no sail, no warship |
| Irrigation | None | Absent; no irrigation tech |
| Ridged fields | Not in the American Bottom | Absent |
| Common bean | Not listed | Absent from fields and techs |
| Wattle-and-daub houses | Not known from the American Bottom | Houses are mat-walled, earth-banked wall-trench houses; no daub look |

Also checked: no atlatl or javelin (not in §7 for the window), no turkey pen,
no stone tower or masonry wall, no state machinery (no taxation, no
bureaucracy, champions capped as nobles).

## 13. Hypotheses

| Element | Reasoning |
|---|---|
| Clubman and Noble clubman (war clubs) | No club found in the sources read (§12). Pauketat's "war clubs" are his reading (§7); stone-axe damage is reported for the eastern woodlands (§7); SECC imagery shows warriors with weapons (§9). A melee citizen-soldier is needed by the mechanics, and a club is the most plausible weapon |
| Celt-headed clubs | Ground celts exist (§6); hafting them as weapons is inferred from axe trauma in the region (§7) |
| Hide and fur mantles as protection | Clothing of deerskin and furs is inferred from ethnohistory (§4); their protective value is game abstraction |
| Lookout platform | Bastions are attested on the stockade (§3.3); free-standing towers are not. A tower role is needed early; a raised log platform is the least invented form |
| Camp dog as scout | Dogs are attested (§5); their use in scouting or hunting is not (§8). The unit is weak and capped |
| Curer and Black Drink as healing | Black Drink is attested in beakers (§9); its use as medicine or purification is inferred. Healers are a vanilla role |
| Sweat lodge healing | Small round buildings with atypical hearths are read as sweat lodges (§3.4); healing is the game's reading of them |
| Canoes at Cahokia itself | Attested for Mississippian peoples by an Arkansas dugout later than most of the window (§8); likely at Cahokia given floodplain fishing and bulk exchange |
| Trade dugout carrying soldiers | Transport of people by canoe is not attested; needed on water maps |
| Chunkey ground XP aura | Chunkey is attested (§6, §9); its effect on fighting skill is game abstraction. No vanilla aura grants experience; a JavaScript component does |
| Pit granary cheaper than the parent | Storage pits and semi-subterranean granaries are attested (§3.4, §5); their low cost, as dug and mat-lined rather than built of timber, is game abstraction |
| Earth carrier as a male civilian | Basket carriers of both sexes are likely (§3.2: earth carried "on people's backs"); a separate builder unit splits labour from farming (women as main farmers, §5) for gameplay |
| Noblewoman hero fighting with a bow | Her rank is attested; her bow is not. Heroes must be units |
| Falcon dancer as a fighting hero | The falcon dancer is a museum reconstruction from engraved shell (§4), and the warrior reading of this iconography is criticised (§7). Kept as a ritual leader whose aura inspires, with a ritual knife |
| Mound upgrades adding arrows | Mound tops gave height; their defensive use is not attested. Arrows reflect height and garrisoned archers |
| Copper gifts as tribute bonus | One reading of the copper workshop (§5); debated |
| Games between towns | Pauketat's interpretation (§9), not consensus |
| Great mortuary rite as capture regeneration | O'Brien's threat-of-force reading of the sacrifices (§2), a minority view; the rite is kept abstract (section 15) |
| Long-distance points as an attack tech | The points' far sources are attested (§5); better damage from them is abstraction |
| Bluff runners | Deer came from the bluffs (§5); fast hunters are abstraction |
| Phase 3 requires a Mound-top temple | The platform-mound programme defines the centre (§3.2); the requirement itself is a design choice |

## 14. Art notes

General look: floodplain of tall grass and oxbow lakes, oak and hickory on
the bluffs, red-cedar posts. Thatch of bundled grass, woven-mat walls, earth
banked against the walls. Earth mounds in light brown with turf, faceted by
basket loads. No daub, no stone masonry. Colour accents: red (Monks Mound Red
pottery, red ochre), white shell, copper sheen for elites.

| Entity | Look | Basis | Reuse |
|---|---|---|---|
| Plaza centre | Rectangular wall-trench house with steep thatch on a low flat-topped mound with a log-step ramp; levelled plaza in front with a single tall post | §3.2, §3.4 | Woikos longhouse roof logic, retextured to grass thatch and mat walls |
| Mound town | Smaller mound with one house, a few houses at its foot | §3.1 | as above |
| Farmstead house | Small rectangular semi-subterranean house (about 5 × 4 m), steep thatch, mat walls, earth banked to knee height, a smoke hole | §3.4 | new small house |
| Pit granary | Two or three round pits with mat lids, a low semi-subterranean granary under grass thatch, a drying rack with meat, gourds and maize | §3.4 | Woikos granary, sunk and re-roofed in grass thatch; Woikos work camp for the rack |
| Garden plot | Mixed hills of maygrass, chenopod, sunflower and squash; maize added after *Maize*; no rows, no ridges | §5, §11 | vanilla field mesh, new crop props |
| Open-sided shelter | Thatched roof on posts, no walls; piles of chert nodules, logs, baskets | §3.4 | Woikos work camp |
| Canoe landing | Mud bank with posts, nets drying, two dugouts drawn up | §8 | new; nets from Woikos props if any |
| Council house | Square house about 10 m a side, tall thatch, benches visible through a wide door | §3.4 | new |
| Sweat lodge | Small round dome of bent poles under mats or hides | §3.4 | new |
| Log palisade, Bastioned stockade | Logs about 0.3 m across and 6 m tall, lashed with horizontal poles; bastions as square projections; screened (offset) gates; optional clay coat after *Clay-coated posts* | §3.3 | Woikos palisade, scaled up (taller logs, bastions added) |
| Lookout platform | Log platform on four posts with a ladder | *hypothesis* | new |
| Mound-top temple | Thatched rectangular temple on a flat-topped mound with a ramp; upgrade raises the mound | §3.2 | new |
| Ridge-top mound | Low, long ridge-topped mound on a NW–SE axis, with a tall post at one end | §3.2, §9 | new (terrain-like) |
| Post circle | Ring of red-cedar posts, a taller central post, a sighting post at the east | §3.2 | new (simple) |
| Chunkey ground | Packed, levelled plaza; two posts marking the lane; a discoidal stone | §6 | new (decal and props) |
| Exchange ground | Open ground with mats of goods: hoes, shell, mica, baskets; a canoe landing post | §5 | vanilla market props, new goods |
| Paramount's mound house | Large thatched house (the biggest building) on a terraced mound with a broad ramp; upgrade adds a terrace | §3.2 | new |
| Copper workshop | Small house on a mound with an open fire, anvil stones, thin copper sheets | §6 | new (small) |
| Great Mound | Four terraces, the first the widest, south ramp with log steps, a summit house, small conical mounds on the first and third terraces; each upgrade adds a terrace | §3.2 | new; the main art piece |
| Woman farmer | Deerskin skirt, shell-bead necklace, hair knotted; Mill Creek hoe or shell hoe; gourd and burden basket | §4, §6 | Woikos LBK female actor, new skirt and props |
| Earth carrier | Breechcloth, large burden basket of earth on the back held by a strap | §4, §3.2 | Woikos LBK male actor, new basket prop |
| Bowman | Deerskin breechcloth, hair in a roach or knot, geometric tattoos, self bow, quiver | §4, §7 | Woikos LBK archer actor, new textures |
| Deer hunter | As Bowman, lighter, deerskin cape | §4 | as above |
| Clubman | Breechcloth, hide mantle, wooden club | §4, *hypothesis* | Woikos LBK melee actor with new club prop |
| Noble bowman, Noble clubman | Shell gorgets, ear spools, shell beads at wrists and ankles, feather or fur mantle | §4 | as above with ornaments |
| Curer | Hide cape, shell beads, beaker of Black Drink | §9 | new props on a male actor |
| Porter | Burden basket, staff | §8 | Woikos actor with basket |
| Camp dog | Medium village dog | §5 | vanilla dog (wolfhound/mastiff mesh, smaller, brown) |
| Fishing dugout, Trade dugout | Charred, adzed log canoes, no sail; trade dugout longer (over 6 m) with baskets | §8 | new; vanilla fishing boat logic |
| The paramount | Copper-clad ear spools, shell gorget, feather mantle | §4, §3.2 | new head and props |
| The noblewoman | Long shell-bead mantle (the bead bed as costume), copper beads | §4, §9 | new |
| The falcon dancer | Feather cape, falcon mask with forked-eye mark, shell beads at arms, legs and waist, long chert knife | §4 | new |

**Fauna on maps:** deer (vanilla `fauna_deer`), bear (black), wolf, fish;
waterfowl, turkey, bison and elk have no vanilla model (bison and elk rare
anyway, §5). No livestock models are needed.

## 15. Open questions

1. **Mound 72 sacrifice.** The mass sacrifices are a distinctive trait
   (§13.4). This design keeps them abstract (the Ridge-top mound and
   *Great mortuary rite*). Alternative: the rite consumes garrisoned support
   units for its effect, as a real cost (a JavaScript component, so the choice
   is one of fidelity, not of engine). Which fits the project's fidelity
   standard better without making the mechanic gratuitous?
2. **Food-for-stone shift.** Mound structures, phases and the wonder move
   stone costs to food. Does that leave stone too useless? If stone piles up,
   lower the barter penalty for selling stone or give the Earth carrier a
   stone tech line.
3. **Champion cap of 15–20.** Enough to compete late against civilisations
   with uncapped champions? Measure with the self-play win matrix.
4. **No armour line.** Hide mantles are the only resistance tech. If the
   civilisation loses melee fights badly, add a second protective tech
   (for example cane or hide shields) only if a dossier source supports it;
   otherwise raise Bowman range or numbers.
5. **The 1350 end of the window.** The design has no Moorehead or Sand
   Prairie content beyond the copper workshop. Should the stockade rebuilds
   or late maize dominance carry a cost (flood-prone fields, §12) as flavour,
   or stay out because phases are growth?
6. **Code.** JavaScript components: the Chunkey ground's experience aura; the
   worked mound upgrades (builders, garrison, production queue and health kept);
   the champion cap raised by *Noble lineages*; the paramount's
   garrison-conditioned global aura; barter recovery for *Down-the-line
   exchange*; the ally bonus of *Copper gifts*. No mechanic in this design
   needs a change to the C++ engine.
7. **Engine checks:** shore fishing by Woman farmers needs fish placed within
   reach of the shore, or a new resource; whether a `BuildTimeModifier` per
   template (vanilla sets 0.7 in `special/filter/foundation.xml`) can soften
   diminishing returns for many builders on mounds, as an alternative to the
   Earth carrier bonus.
8. **Turkey.** If future research shows turkeys were kept at Cahokia in the
   window, a small pen (corral role) could be added; until then there is none.

### AI adaptations

Needed in the mod's copy of Petra, to check in self-play:

- **Pit granaries.** Build the cheap pits beside the garden plots, more of them
  than vanilla farmsteads, and rebuild them after raids.
- **Earth carriers.** Send them to build and to work mound upgrades, never to
  the fields (they cannot gather grain); keep Woman farmers on the fields.
- **Mound upgrades.** Decide when to raise a mound and send builders to the
  worked upgrade, which vanilla Petra does not know.
- **No cavalry.** Hunt with Deer hunters and Bowmen and scout with Deer
  hunters and Camp dogs, where vanilla Petra uses cavalry for both.
- **Food in place of stone.** Plan phases, mound structures and the wonder on
  their food costs, and sell surplus stone at the Exchange ground.
- **Shore fishing.** After *Seine nets*, send Woman farmers to shore fish when
  fields are full.
- **Chunkey ground.** Park idle soldiers within its aura.
