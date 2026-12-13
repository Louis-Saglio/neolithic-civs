# Saharan pastoralists — civilisation design

Culture: Middle and Late Pastoral Neolithic of the central Sahara (Tadrart
Acacus, Messak Settafet, Wadi Tanezzuft, south-west Libya), c. 5200–2500 BC.
Research dossier: [../research/saharan-pastoralists.md](../research/saharan-pastoralists.md).
In the tables, "§n" refers to a section of that dossier, and "hypothesis"
refers to section 13 of this design.

Vanilla parents named below were checked against 0 A.D. 0.28
(`simulation/templates/`). Costs are absolute; other stats are given relative
to the parent. "Flint" is the engine resource `metal`.

## 1. Identity

A herding people who follow the rains with their cattle. The civilisation
has no houses, no fields of domesticated crops, no towers and no walls. In
their place it has herd camps and cattle pens, managed stands of wild grass,
and the gatherings around bull-sacrifice monuments. Its food is milk,
gathered from living cows that renew it, plus wild millet, game and lake
fish. Its army is mostly bowmen, with club-bearers in support and heavy
stone maces as the elite. Its economic buildings can be put down in neutral
territory, so the civilisation spreads across the map like a seasonal round
of camps rather than a growing town. In phase 3 it builds a ritual landscape
of stone circles at the wadis, where the herds and their people gather.

- **Strengths**: renewable, worker-light food from milk cows; cheap
  dropsites and housing that can be built where the resources are; strong,
  mobile archery; good scouting and raiding (dogs, cattle raiders able to
  retake stolen herds and slaughter enemy livestock); ritual monuments
  with strong economic and military auras; little need for wood.
- **Weaknesses**: light buildings (low health, few arrows) and no towers or
  stone walls; no spearmen, no shields and no armour line beyond hide, so the
  melee line is soft; a slower plant economy (wild stands, not fields); camps
  outside territory slowly decay; herds are both the economy and the housing,
  and any enemy can capture them, so a raid on the pens hurts twice.

## 2. Phases

The three phases are the growth of the pastoral camp within the window,
following the seasonal cycle the dossier describes: small dry-season groups
in the mountains, large wet-season camps on the lake shores, and gatherings
at the monuments (§3, §5, §9). Phase 3 is the culture at its height: the
Messak ceremonial monuments, dated 6080–5120 BP (c. 5200–3800 BC) and
clustering at 5400–5200 BP (§9), together with the first Late Pastoral
tumuli (c. 3800–2500 BC, §9).

| Phase | Name | Requirement and cost | Content |
|---|---|---|---|
| 1 | **Herding Camp** | start | Herders' camp, herd camp, seed store, wild-grass stand, quarry camp, muster ground, knapping workshop, thorn hedge. Herding women, herder archers, club-bearers, camp dogs; milk cows, sheep, goats. |
| 2 | **Lakeshore Gathering** | 5 Village structures (as `phase_town_generic`), of which at least 3 herd camps. Cost food 700, wood 300 (template: food 500, wood 500). | Dry-season shelter camp, painted shelter, corbeille (bull-sacrifice ring), barter ground. Cattle raiders, ochre healers, flint carriers. Shore fishing, larger herds. |
| 3 | **Meeting of the Herds** | 3 Town structures (as `phase_city_generic`), of which at least 1 corbeille. Cost food 500, stone 600, flint 500 (template: stone 750, flint 750). | Gathering ground (elite), route tumulus, the Ceremonial meander wonder. Champions, heroes. Late Pastoral flocks of sheep and goats. |

The phase technologies keep the vanilla side effects (larger centre
territory, sturdier structures). Their costs lean on food rather than wood,
because the civilisation is wood-poor and food-rich.

The two pastoral periods are folded into one window: the Middle Pastoral
supplies the core (dairying, seed storage, monuments), and the Late Pastoral
(goat flocks, higher mobility, tumuli) supplies a few phase 3 options. The
phases do not stand for the passage from one period to the other (see §13).

## 3. Start

- 1 **Herders' camp** (centre).
- 4 **herding women**, 2 **herder archers**, 2 **club-bearers**.
- 1 **camp dog** (scout; in place of the vanilla starting cavalry).
- 3 **milk cows** next to the camp (their food is the start's renewable
  supply; vanilla starting chickens are replaced by them).

Starting resources as in vanilla.

## 4. Buildings

15 buildable structures, 16 counting the hedge gate (vanilla: about 22). The ones marked *neutral* can
be built in own **or neutral** territory (civilisation bonus "Following the
rains", section 7).

| Building | Role · vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Herders' camp** | Centre (`CivCentre`) · `template_structure_civic_civil_centre` | 1 | Herding women, herder archers, club-bearers, camp dogs; phases; 4 technologies | A ring of light shelters, hearths, ash dumps and a tethering-stone line around an open floor. Cost wood 250, stone 100, flint 100 (template 300/300/250); build time −30 %; health −35 %; default arrows −1; territory radius −10 %; population +25 (template +20). | §3, §5 (lakeshore camps); form *hypothesis* |
| **Dry-season shelter camp** | Secondary centre (`CivCentre`, colony) · `template_structure_civic_civil_centre_military_colony` | 2 | Herding women, herder archers, club-bearers, camp dogs | The occupation of a rock shelter: hearths, mats, dung floor, a low stone enclosure in front. Cost wood 120, stone 100, flint 50 (template 200/200/150); health −30 %; territory −15 %; population +10. Can be built closer to other centres than a vanilla colony (min. distance 90 m instead of 120). | §3, §5 (Takarkori, dry-season shelters, dung layers) |
| **Herd camp** | Housing **and** livestock (`House Corral`) · `template_structure_resource_corral` with a `Population` bonus | 1 | Milk cows, sheep, goats; 6 technologies | Replaces the house. A pen of stones and thorn with tethering stones, and a few windbreaks around it. Population +6 (a vanilla small house gives +5). Cost wood 80, stone 20 (corral: wood 100). Keeps the corral's animal garrison (8) and food trickle. Each herd camp raises the milk-cow limit by 3. It is the mobile people's camp, housing and pen together, and takes no food: like the vanilla corral it is not a dropsite, and milk, grain and meat go to the seed store or the herders' camp. *neutral*. | §3, §4 (tethering stones, dung layers, pen no. 21); shelters *hypothesis* |
| **Seed store** | Food dropsite (`DropsiteFood`) · `template_structure_economic_farmstead` | 1 | 6 technologies | A winnowing floor with baskets, querns and a shallow storage pit. Cost wood 60, stone 20 (template wood 100); build time −30 %; health −30 %. *neutral*. | §5, §6 (stored, sieved, winnowed wild cereals; querns) |
| **Wild-grass stand** | Crops (`Field`) · `template_structure_resource_field` | 1 | — | A stand of wild fonio, jungle rice and wild sorghum, weeded and protected, never sown as a crop. Cost wood 40 (template 100); build time −40 %; grain gather rate −20 % for every unit; max gatherers 4 (template 5). *neutral*. | §5 ("cultivation without domestication") |
| **Quarry camp** | Wood, stone and flint dropsite · `template_structure_economic_storehouse` | 1 | 4 technologies | A windbreak and a knapping floor, scattered with flakes and roughouts. Cost wood 60 (template 100); build time −30 %; health −30 %. *neutral*. | §5, §6 (quartzarenite quarries, exotic flint) |
| **Muster ground** | Military training (`Barracks`) · `template_structure_military_barracks` | 1 | Herder archers, club-bearers, cattle raiders (P2), camp dogs; 4 technologies | An open hearth ground with racks for bows and a brush windbreak. Cost wood 150, stone 50 (template 200/100); health −30 %. | *hypothesis* |
| **Knapping workshop** | Craft (`Forge`) · `template_structure_military_forge` | 1 | 7 technologies | Where maces are shaped by bifacial flaking and arrowheads are made. Cost wood 100, stone 50 (template wood 200). | §6 (maces made by façonnage, bifacial tools, arrowhead) |
| **Thorn hedge** | Defence (palisade) · `template_structure_defensive_palisade` (and its gate) | 1 | — | A hedge of cut acacia branches, of the kind that would fence a pen. Health −40 %, cost −40 %, build time −30 %; no stone wall at any phase. | *hypothesis* (§3 pens, §5 acacia charcoal) |
| **Painted shelter** | Worship (`Temple`) · `template_structure_civic_temple` | 2 | Ochre healers; 5 technologies | An overhang painted with cattle, milking and herd scenes, with a hearth and an ochre grindstone. Cost stone 200, wood 50 (template stone 300); garrison heal as template. | §9 (rock art), §4 (ochre); healer use *hypothesis* |
| **Corbeille** (bull-sacrifice ring) | Monument with aura · `template_structure` (like vanilla `structures/iber/monument.xml`) | 2 | 4 technologies | A ring of upright slabs with a central standing stone, over the burnt bones and the skull of a bull. Cost food 150, stone 120; health 1000. Aura (40 m, does not stack): own units +10 % gather rate and +10 % build rate. Several may be built. | §9 (Messak corbeilles, rite) |
| **Barter ground** | Exchange (`Market`) · `template_structure_economic_market` | 2 | Flint carriers; 3 technologies | An open meeting place for exchanging stone, beads and hides. Cost wood 150, stone 50 (template wood 300); trade gain −15 % (exchange on foot, without pack animals). | §5 (exotic flint, debated exchange) |
| **Gathering ground** | Elite (`Fortress`) · `template_structure_military_fortress` | 3 | Mace-bearers of the bull, painted bowmen, heroes; 3 technologies | A ring of engraved standing stones and hearths where the camps meet. Cost stone 400, wood 100, flint 100 (template wood 300, stone 600); health −30 % (open-air); arrows −50 %. | §2, §9 (gatherings of "hundreds"); function *hypothesis* |
| **Route tumulus** | Outpost-like marker · `template_structure_defensive_outpost` | 3 | 1 technology | A stone cist mound on a height above a route. Cost stone 150 (template wood 60); vision +50 %; cannot be garrisoned; does not decay in neutral territory. Aura (30 m): own units +10 % walk speed. | §9, §10 (Wadi Tanezzuft Tumulus 1 above a route) |
| **Ceremonial meander** | Monument (`Wonder`) · `template_structure_wonder` | 3 | — | See section 9. | §9, §10 |

(The **dock**, the **tower**, the **house** as a separate building and the
**stone wall** are absent: see section 10.)

## 5. Units

15 trainable entities (vanilla: 25 to 31), as many as the evidence carries.

| Unit | Role · vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Herding woman** | Support worker · `template_unit_support_female_citizen` | none | 1 | Herders' camp, shelter camp | Cost food 50 (as template). Gathers milk (`food.milk` 0.8/s, between grain 0.5 and fruit 1); builds; can fish from the shore after *Shore fishing*. | §4, §5, §9 (women in shelter burials and camp-life art) |
| **Herder archer** | Ranged citizen-soldier · `template_unit_infantry_ranged_archer` | self bow, stone-tipped arrows | 1 | Herders' camp, shelter camp, muster ground | Cost food 50, wood 40 (template 50/50); range −10 %; walk speed +5 %; meat gather rate +20 %. The civilisation's main soldier. | §7 (bows in rock art, arrowheads) |
| **Club-bearer** | Melee citizen-soldier · `template_unit_infantry_melee_maceman` | wooden club or light stone mace | 1 | Herders' camp, shelter camp, muster ground | Cost food 50, wood 40; health −10 % and hack/pierce resistance −1 (no shield, hide only); builds +10 % faster. Holds the line badly; captures and wrecks buildings. | *hypothesis* (§6, §7: no spear attested; mace as a possible club) |
| **Cattle raider** | Raider/scout (fills the cavalry role) · `template_unit_infantry_ranged_archer` | self bow | 2 | Muster ground | Cost food 60, wood 30, flint 10; walk speed +25 %; health −25 %; attack −15 %; vision +20 %; gathers only meat. Captures this civilisation's livestock (stolen or enemy herds) at twice the normal rate; ×3 attack against other domestic animals (section 7). | *hypothesis* (§7 cattle raiding, by analogy) |
| **Camp dog** | Scout, hunting help · `template_unit_dog` | bite | 1 | Herders' camp, muster ground | Cost food 40 (template 100); attack −40 %, health −30 % (a herding dog, not a war mastiff); vision +30 %. Aura (15 m): own units +15 % meat gather rate. Limit 10. | §9, §11 (dog in Tassili rock art; no bone cited) |
| **Ochre healer** | Healer · `template_unit_support_healer` | none | 2 | Painted shelter | Cost food 100, flint 20 (template 100/30); heal rate −10 %, heal range +10 %. | *hypothesis* (§4 ochre on grindstones and in graves) |
| **Flint carrier** | Trader · `template_unit_support_trader` | none | 2 | Barter ground | On foot, carrying stone, beads and hides. Cost food 80, flint 60 (template 100/80); gain −15 % (with the barter ground's); health +10 %. | §5 (flint from hundreds of km; non-local rock in the Late Pastoral) |
| **Mace-bearer of the bull** | Melee champion · `template_unit_champion_infantry_maceman` | quartzarenite mace (c. 2.8 kg) | 3 | Gathering ground | Cost food 80, wood 30, stone 40, flint 60 (template food 80, wood 60, flint 80); crush damage +50 %, repeat time +30 %; ×2 damage against structures; walk speed −5 %. The civilisation's building-breaker. | §6, §9 (Messak maces); use in battle *hypothesis* (§7) |
| **Painted bowman** | Ranged champion · `template_unit_champion_infantry_archer` | bow, exotic-flint points | 3 | Gathering ground | Cost food 80, wood 50, flint 80; range +10 %, health −10 %, walk speed +5 %. Body paint and elaborate hairstyles. | §4, §7, §9 (bowmen and body paint in rock art); elite rank *hypothesis* |
| **Master of the bull sacrifice** | Hero · `template_unit_hero_infantry_maceman` | mace | 3 | Gathering ground | Section 8. | §9 |
| **Elder woman of the shelter** | Hero · `template_unit_hero_healer` | none | 3 | Gathering ground | Section 8. | §4, §9, §10 |
| **Leader of the route tumulus** | Hero · `template_unit_hero_infantry_archer` | bow | 3 | Gathering ground | Section 8. | §2, §9 |
| **Milk cow** | Domestic animal · `gaia/fauna_cattle_cow_trainable` | — | 1 | Herd camp | Cost food 100. Gathered **without being killed**: `food.milk`, 200 food stock, regrows +1 every 2 s up to that stock (like a vanilla fruit bush), max 2 gatherers. Limit 3 per herd camp. Slaughtered, it yields 300 meat (as the vanilla cow). Milk while alive and meat when killed need a JavaScript component (two food stocks on one animal). Capturable (section 7). | §5 (dairying, cattle) |
| **Sheep** | Domestic animal · `gaia/fauna_sheep_trainable` | — | 1 | Herd camp | As vanilla (meat). Capturable (section 7). | §5 |
| **Goat** | Domestic animal · `gaia/fauna_goat_trainable` | — | 1 | Herd camp | As vanilla (meat); milkable at a lower yield after *Dry-season flocks* (P3). Capturable (section 7). | §5; milking *hypothesis* |

Not trained: spearmen, pikemen, slingers, javelineers, cavalry, siege engines,
ships, pigs and chickens (section 12).

## 6. Technologies

50 technologies (including the two phase technologies), by building and phase. "Pattern" names the vanilla
technology whose mechanism is reused.

### Herders' camp

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Lakeshore Gathering** | 1→2 | Phase 2 (see section 2). | §3, §5 (wet-season lake camps) |
| **Meeting of the Herds** | 2→3 | Phase 3 (see section 2). | §9 (monument gatherings) |
| **Twined baskets** | 1 | Workers +5 carry capacity for all resources (pattern `gather_capacity_basket`). Cost food 150, wood 100. | §6 (twined grass basketry) |
| **Cord of hair and bark** | 1 | Workers +10 % gather rate for meat and fruit. Cost food 100, wood 50. | §6 (cordage of stems, bark, animal fibre) |
| **Seasonal round** | 2 | Structures in neutral territory decay −60 % (pattern `resettlement`). Cost food 300, wood 100. | §3, §5 (seasonal camps, rising mobility) |
| **Transhumance** | 2 | All units +5 % walk speed; herd camps and shelter camps build −25 % time. Cost food 400, flint 100. | §8 (seasonal circuits on foot) |
| **Shore fishing** | 2 | Herding women and herder archers can gather fish from shoals within reach of the shore, at 50 % of a vanilla fishing boat's rate. Cost food 200, wood 100. | §5 (fish remains at Takarkori), §8 (no boat) |

### Herd camp

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Tethering stones** | 1 | Domestic animals train −25 % time (pattern `gather_animals_stockbreeding`). Cost food 100. | §3, §4 (tethering stones by the hundred) |
| **Milk in pots** | 1 | Milk gather rate +15 %. Cost food 100, wood 50. | §5, §6 (dairy fats in half the pots) |
| **Larger herds** | 2 | Milk-cow limit +1 per herd camp (3→4); a limit that grows with a technology needs a JavaScript component. Cost food 400. | §5 (reliance on cattle) |
| **Hide windbreaks** | 2 | Herd camp population +20 % (pattern `pop_house_01`). Cost food 200, wood 100. | §4, §6 (skinning cuts, hides); shelters *hypothesis* |
| **Dung floors** | 2 | Herd camp garrison heals animals ×2; corral food trickle +50 %. Cost food 200, stone 50. | §3 (dung layers, animals kept inside) |
| **Dry-season flocks** | 3 | Goats can be milked (`food.milk` 100 stock, regrowth half the cow's) and keep their meat, through the milk cow's JavaScript component; goat cost −30 %, goat limit 4 per herd camp (set by the technology, JavaScript as for *Larger herds*). Cost food 500, wood 100. | §5, §3 (Late Pastoral flock mostly sheep and goat); goat milking *hypothesis* |

### Seed store

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Threshing and winnowing** | 1 | Grain gather rate +15 %. Cost food 150, wood 50. | §5 (threshed, winnowed spikelets) |
| **Gathering fruit** | 1 | Fruit gather rate +40 % (pattern `gather_wicker_baskets`). Cost wood 80. | §5 (*Balanites*, dates, colocynth) |
| **Sieving baskets** | 2 | Grain gather rate +15 %. Cost food 300, wood 150. | §5, §6 (sieving "possibly with baskets") |
| **Querns** | 2 | Grain gather rate +10 %; seed store +20 % health. Cost stone 200. | §6 (querns at Takarkori; heavy use in Late Pastoral) |
| **Jungle rice** | 2 | Wild-grass stands cost −25 % and take 5 gatherers. Cost food 300, wood 100. | §5 (jungle rice arrives with the herders; their inference) |
| **Seed storage** | 3 | Grain gather rate +10 %; seed stores +2 garrison and +20 % capture resistance (stores to defend). Cost food 500, stone 200. | §5 (low-level storage facility, c. 4500 BC) |

The four grain technologies bring the −20 % base back to about +40 % at
full research; vanilla fields reach more. The gap is the price of
renewable milk (section 7).

### Quarry camp

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Acacia and tamarisk cutting** | 1 | Wood gather rate +20 % (pattern `gather_lumbering_*`). Cost food 150. | §5 (acacia and tamarisk charcoal) |
| **Quartzarenite quarrying** | 1 | Stone gather rate +20 %. Cost food 150, wood 50. | §5, §6 (Messak quarries, In Habeter III) |
| **Exotic flint** | 2 | Flint gather rate +20 %; flint carrier gain +5 %. Cost food 300, wood 100. | §5 (flint from hundreds of km) |
| **Bifacial roughouts** | 2 | Stone and flint gather rate +15 %. Cost food 300, stone 100. | §6 (façonnage, bifacial tools) |

### Knapping workshop

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Stone arrowheads** | 1 | Ranged units +10 % pierce damage (pattern `soldier_attack_ranged_01`). Cost food 200, flint 50. | §7 (arrowheads at Messak and Tassili) |
| **Shaped mace heads** | 1 | Melee units +10 % damage (pattern `soldier_attack_melee_01`). Cost food 200, stone 100. | §6 (maces by façonnage) |
| **Hide wraps** | 1 | Infantry +1 hack resistance. Cost food 200, wood 50. | §4 (skin wrapping); garments *hypothesis* |
| **Points of exotic flint** | 2 | Ranged units +15 % pierce damage. Cost food 400, flint 200. | §5, §7 |
| **Re-sharpened edges** | 2 | Melee units +15 % damage. Cost food 400, stone 150, flint 100. | §6 (mace active end re-sharpened before use) |
| **Thick cattle hide** | 2 | Infantry +1 pierce resistance. Cost food 500, flint 100. | §4, §6 (cattle hides); garments *hypothesis* |
| **Gouges and bifacial knives** | 2 | Workers +15 % build rate and +10 % wood gather rate. Cost wood 100, flint 150. | §6 (gouges, bifacial knives, a pick) |

Only two armour steps exist, against three in vanilla: no shield, woven
cloth or quilted armour is attested (§11). This is the soft melee line.

### Muster ground

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Dry-season hunting** | 1 | Soldiers +25 % meat gather rate. Cost food 100, wood 50. | §5 (hunting in small dry-season groups) |
| **Long marches** | 2 | Infantry +7 % walk speed. Cost food 300, flint 50. | §8 (east–west transhumance on foot) |
| **Raiding parties** | 2 | Cattle raiders +25 % capture rate, +10 % vision. Cost food 300, flint 100. | *hypothesis* (§7) |
| **Camp musters** | 3 | Muster ground batch training time −20 % (pattern `barracks_batch_training`). Cost food 500. | *hypothesis* |

### Painted shelter

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Ground ochre** | 2 | Healers +20 % heal rate (pattern `heal_rate`). Cost food 200, flint 50. | §4 (ochre grindstones) |
| **Shelter burials** | 2 | Herding women +50 % health (pattern `health_females_01`). Cost food 200. | §4, §9 (women and children buried in the shelter's deepest recess) |
| **Painted herds** | 2 | Domestic animals +30 % health; herd camps +20 % capture resistance. Cost food 300, wood 100. | §9 (more than 60 % of panels show cattle) |
| **Body painting** | 3 | Champions and heroes +10 % attack. Cost food 500, flint 200. | §4, §9 (body paint shown in rock art) |
| **Skin-wrapped dead** | 3 | Structures +1 garrison heal rate (pattern `garrison_heal`); healers +15 % heal range. Cost food 500, flint 150. | §9, §10 (Uan Muhuggiag child, Takarkori mummies) |

### Corbeille

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Burnt offerings** | 2 | Corbeille aura radius +30 %. Cost food 300, stone 100. | §9 (bones burnt and calcined, laid in the ring) |
| **Flowers and pots** | 2 | Corbeille aura also gives +1 HP/s regeneration to idle units. Cost food 300, wood 100. | §9 (sorrel, daisy flowers, pots near the skull) |
| **Engraved stelae** | 3 | Corbeille aura also gives soldiers +1 hack and pierce resistance. Cost stone 300, flint 100. | §9 (pastoral engravings on standing stones) |
| **Reopened rings** | 3 | Corbeilles cost −30 % and build −30 % faster; +25 % health. Cost food 400, stone 200. | §9 (monuments reopened and reused) |

### Barter ground

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Stones from afar** | 2 | Traders +10 % gain (pattern `trade_gain_01`). Cost food 200, flint 100. | §5 (non-local volcanic and metamorphic rock) |
| **Ostrich-eggshell beads** | 2 | Barter fees −20 %; flint carriers +10 % gain. Cost food 200, stone 100. | §4 (eggshell bead necklace, Uan Muhuggiag) |
| **Polished rings and axe blades** | 3 | Traders +10 % gain. Cost stone 300, flint 100. | §5 (MacDonald's exchange media; reported, *hypothesis*) |

### Gathering ground

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Maces made on the spot** | 3 | Mace-bearers +15 % crush damage, train −20 % time. Cost stone 400, flint 200. | §6, §9 (mace shaped beside the bull's head) |
| **Feast of the bull** | 3 | All soldiers +10 % health. Cost food 1000, flint 200. | §9 (one bull fed "many people") |
| **Mobile leaders** | 3 | Heroes +15 % walk speed and +20 % aura range. Cost food 500, flint 300. | §2 ("mobile elites", debated) |

### Route tumulus

| Technology | Phase | Effect | Basis |
|---|---|---|---|
| **Watching the route** | 3 | Route tumuli +33 % vision (pattern `outpost_vision`). Cost food 300. | §9, §10 (tumulus over a route through the Acacus) |

## 7. Civilisation bonuses

1. **Milk from the herd.** Milk cows are gathered while alive, and their
   stock regrows (section 5). This is a renewable food source that needs no
   field and no wood. *Damping*: a cow yields about 0.5 food/s at most, the
   rate of one worker on a vanilla field; cows are capped at 3 (later 4) per
   herd camp, so the herd grows only with the housing, in a straight line;
   each cow costs 100 food and can be killed or captured. Slaughtered, a cow
   gives its 300 meat once, so each cow is a choice between a lasting milk
   yield and a one-off meal. Basis: §5 (dairying is "unequivocal" in Middle
   Pastoral pots).
2. **Following the rains.** Herd camps, seed stores, quarry camps and
   wild-grass stands can be built in neutral territory, and all of them
   build 30 % faster. *Damping*: outside territory they decay to gaia
   (vanilla decay, slowed by *Seasonal round*); they root no territory;
   they are light (health −30 %) and have no arrows. The civilisation brings
   its dropsites to the resources, which are scattered on desert maps, but
   must keep coming back. Basis: §3, §5 (wet-season lake camps, dry-season
   shelters, no investment in durable buildings).
3. **Cattle are wealth.** This civilisation's own livestock templates (milk
   cow, sheep, goat) are capturable, by its enemies and by its own
   infantry; the livestock of other civilisations is not. Capturable living
   animals need a JavaScript component. Cattle raiders capture twice as
   fast, so stolen herds are taken back quickly, and a war between two
   pastoralist players is fought over the herds. Against the pens of other
   civilisations, raiders slaughter instead: ×3 attack against domestic
   animals, and they gather the meat they kill. The same herds are this
   civilisation's food and fill its herd camps, so raiding cuts both ways.
   *Damping*: animals regenerate capture points near their own pens; stolen
   cows count towards the cow limit. Basis: §7 (cattle raiding between
   herding groups, by analogy with the African Cattle Complex,
   *hypothesis*), §9 (cattle as the centre of the ritual world).

## 8. Heroes

All three are trained at the gathering ground in phase 3; one at a time, as
in vanilla. None has an invented name.

- **Master of the bull sacrifice** (archetype; parent
  `template_unit_hero_infantry_maceman`). The person who killed the bull with
  the heavy mace at a corbeille, as engraved at In Erahar above the monument
  that held the bull (§9, §10). Aura (30 m): own soldiers +15 % melee attack;
  own corbeilles in range double their aura effects. Basis: §9. That such a
  role existed is shown by the rite; that it was one person with standing is
  a *hypothesis* (§2, debate on rank).
- **Elder woman of the shelter** (archetype from known burials; parent
  `template_unit_hero_healer`). Built on the women buried in the deepest recess
  of Takarkori, two of them naturally mummified and directly dated (one
  c. 5200–4850 BC) (§4, §9, §10). She is not one of those women and has no
  name. Aura (40 m): herding women +20 % gather rate and milk regrowth
  +25 % for cows in range; heals as a hero healer. Basis: §4, §9; her
  standing is a *hypothesis*.
- **Leader of the route tumulus** (archetype from a known burial; parent
  `template_unit_hero_infantry_archer`). Taken from the occupant of Wadi
  Tanezzuft Tumulus 1, site 97/5 (2879 ± 162 BC): an isolated cist under a
  mound of stones over 100 kg, above a route through the Acacus, which Brass
  reads as a "mobile elite" (§2, §9, §10). The sex of the occupant is not
  given in the dossier, so the art keeps it open. Aura (40 m): own units +10 %
  walk speed; own structures in range do not decay in neutral territory.
  Basis: §2, §9 (debated).

## 9. Wonder

**Ceremonial meander** — parent `template_structure_wonder`.

A bend of a wadi on the hamada edge, with a dense cluster of corbeilles,
annexed rings, stone platforms, deflated tumuli and engraved stelae, and an
engraved panel of a bull being sacrificed above its own monument. It is
modelled on the Messak sites: the densest cluster at a meander of Wadi
Bedis, 83 % of the monuments within 75 m of a wadi bank, the In Erahar
engraving (§9, §10). It is a ritual landscape built ring by ring over
centuries, not a single building: it is shown as a cluster of rings,
not a tower.

- Cost food 1000 (the bulls), stone 1500, flint 500, wood 200 (template wood
  1000, stone 1500, flint 1000). Build time as template.
- Effects: vanilla wonder population bonus; aura (80 m) as a corbeille's, at
  double strength; all own corbeilles +20 % aura radius.
- Basis: §9, §10. Nabta Playa (Egypt) is a different tradition and gives
  nothing to the wonder (§9).

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| **House** | No dwelling is known for the pastoral phases (§3, §12). | Merged into the **herd camp**: population comes from pens and their camps, plus a larger centre (+25) and the shelter camp (+10). The herd camp takes no food; the seed store is the food dropsite. |
| **Fields** of domesticated crops | Absent (§5, §11). | **Wild-grass stand**, a degraded field (−20 % grain rate), plus renewable **milk**. |
| **Tower** and **stone wall** | No defence recorded (§3, §7). | Thorn hedge (*hypothesis*), arrows from centres and the gathering ground, route tumuli for vision, dogs and raiders for warning. The civilisation defends by moving and counter-raiding. |
| **Dock**, boats | Not attested (§8, §11). | **Shore fishing** for women and archers (§5). On water maps the civilisation has no navy and depends on land routes; maps with large lakes are its home. |
| **Cavalry** | None (mod rule; no riding, §11). | Camp dogs (scouting, hunting) and cattle raiders (fast raids, livestock capture). |
| **Siege** | None (mod rule; no wheel, §11). | Club-bearers and, above all, mace-bearers (×2 against structures); capture. |
| **Spearmen** | Spear not attested (§7). | Archers in numbers; with no cavalry in the mod, no anti-cavalry line is needed. |
| **Mobile dropsite** | No pack or draught animal (§8). | Dropsites buildable in neutral territory (bonus 2). |
| **Pigs, chickens** | Not part of the herd (§5). | Cows, sheep, goats. |

## 11. Common core

The Africa core has only this member, so nothing is shared yet and nothing
is taken from a sibling ([cores.md](cores.md) lists it as a single-member
core). What follows is a proposal for the core of the African origin. For
each item it gives the evidence in this dossier and whether it is likely to
hold for future African members (by the DESIGN.md table, "cattle herding
before farming, later sorghum").

**Proposed for the Africa core** (to be kept only if future members share it):

- **Cattle, sheep and goats as the herd; no pigs or chickens** (§5). The
  basis of the origin.
- **Dairying as a gathering mechanic** (milk from living animals, meat on
  slaughter, through one JavaScript component; §5, Dunne et al. [7]). Likely
  shared by any later African herding culture; for a member without dairy
  evidence the cow would keep only meat.
- **Housing through herd camps rather than houses**, for mobile members
  (§3). Only for mobile members; a sedentary African member would leave it.
- **Wild or managed grass stands as the plant role** before domesticated
  sorghum (§5, [9]). A later member with domesticated sorghum or pearl
  millet would have real fields instead; the shared part is the grass
  family and the grinding gear (querns).
- **Bow as the main weapon** (§7). Weak: it is near-universal and does not
  define the origin.
- **Rocker-stamped pottery** used for dairy (§6). The Dotted Wavy Line /
  rocker tradition is wide in the Sahara–Sahel (§6, also at Gobero [14]),
  but its spread outside the dossier's sources is not checked.
- **Cattle ritual monuments** (the corbeille or its equivalent). The dossier
  shows similar cattle monuments at Adrar Bous, Mankhor and Talak-Timenrsoi,
  and a different form at Nabta Playa (§9). The *role* (a monument with a
  sacrificed bovid) may be shared; the *form* (burnt, disarticulated bull in
  a slab ring) is Messak-specific.

**Unique to the Saharan pastoralists** (not proposed for the core): the
Messak corbeille in its burnt-bull form, the quartzarenite mace champion,
the painted shelter (Acacus rock art), the route tumulus, the dry-season
shelter camp, livestock capture as a civilisation bonus, and the Ceremonial
meander.

**Taken from the thin all-civilisation core**: flint as `metal`, no cavalry,
no siege engines, capture of buildings by infantry, healer, trader, the
three-phase structure.

## 12. Anachronism check

Each line of the dossier's §11 "Absent technologies", checked against this
design.

| Dossier item | Status | In this design |
|---|---|---|
| Wheel, wagon, chariot | Absent | No wheeled unit, no wagon dropsite, no chariot. Traders on foot. ✔ |
| Copper or other metal | Not attested | No copper, no metal tool or technology; flint only. Faience, carnelian and bifacial arrowheads of the post-2500 BC Tanezzuft phase are **not** used ("Stone arrowheads" is generic). ✔ |
| Bow and arrow | Present | Main weapon. ✔ |
| Sling | Not attested | No slinger. ✔ |
| Pottery | Present | Used in *Milk in pots*, corbeille offerings, art. ✔ |
| Basketry, cordage, twining | Present | *Twined baskets*, *Cord of hair and bark*, *Sieving baskets*. ✔ |
| Woven cloth, loom, spindle whorl | Not attested | No cloth anywhere; garments are hide (*hypothesis*); no cloth armour technology. ✔ |
| Domestic horse, riding | Absent | No cavalry, no horse. The wild equid of one Messak monument is not used. ✔ |
| Camel | Absent | No camel unit; vanilla camel fauna must not appear as livestock or as a map animal in this civilisation's scenarios. ✔ |
| Draught or pack animals, riding oxen | Not attested | Cows are not dropsites, carriers or mounts. ✔ |
| Boats, sail | Not attested | No dock, no ship; fishing from the shore only. ✔ |
| Writing | Absent | None; rock art is images only. Tifinagh and Garamantian material are not used. ✔ |
| Domesticated crops, plough, irrigation | Absent | Wild-grass stands only; no plough or irrigation technology. *Sorghum* is not a technology. ✔ |
| Permanent houses, mud brick | Not attested | No house, no mud brick; the herd camp is a pen with light shelters (*hypothesis*). The Late Acacus forager huts (stone walls, posts) are **not** given to the herders (§3). ✔ |
| Domestic dog | In rock art, no bones | Camp dog kept, its basis marked "rock art only". ✔ |
| Milk | Present | Central mechanic. ✔ |
| Mummification | Natural at Takarkori; possibly deliberate at Uan Muhuggiag | *Skin-wrapped dead* refers to skin wrapping and burial, not to embalming or organ removal. ✔ |

Also checked: Gobero (Niger) and Nabta/Gebel Ramlah (Egypt) are comparison
regions only (§1). Nothing in the design is taken from them: hippo-ivory
ornaments, felsite adzes, hollow-based points, Nabta megaliths and walk-in
wells are absent.

## 13. Hypotheses

Every element not directly attested, with its reasoning. None of it is shown
to the player as a certainty label.

- **Form of camps and centre** (herders' camp, herd camp windbreaks, shelter
  camp front enclosure): light pole, mat and hide shelters around pens.
  Reasoning: poles, twined mats and hides are attested, durable dwellings are
  not, and mobile groups did not invest in stone (§3).
- **Housing inside the herd camp**: a game abstraction joining the one
  attested camp structure (pens, tethering stones, dung layers) to the
  population role, so that no house is invented. It takes no food, so it
  stays a pen with its people, not a house-granary.
- **Thorn hedge**: thorn pens are a dossier hypothesis (§3); a fighting
  hedge is a game use of it, the degraded substitute for walls.
- **Muster ground**: no military building or warrior group is known; it is
  the barracks role in the lightest form.
- **Club-bearer**: no melee weapon is attested. Wooden tools and a 2.8 kg
  mace exist; using a club in a fight is plausible (§7) and avoids inventing
  a spear.
- **Mace-bearer of the bull** as a combatant: the maces are ritual killing
  tools (§6, §9); their use in war is a functional possibility only (§7).
- **Cattle raiding** and the **cattle raider**: by analogy with the African
  Cattle Complex (§7); no archaeological sign is cited. The dossier speaks of
  raiding between herding groups, hence capture of this civilisation's own
  herds and slaughter of other peoples' livestock.
- **Painted bowman** as an elite: bowmen and body paint are in the art; an
  elite of archers is not.
- **Healers** using ochre: ochre is attested on grindstones and in graves
  elsewhere (§4); medicinal use is not.
- **Goat milking** (*Dry-season flocks*): the dossier links dairying to
  "cattle, sheep and goats" in general (§5) but gives no species split.
- **Shore fishing** without boats: fish remains are attested at Takarkori,
  boats are not; how fish were taken in the window is not given.
- **Heroes' standing**: rank is debated (§2); the heroes are archetypes
  built on real burials and a rite, with no claim about their office.
- **Exchange** (barter ground, *Polished rings and axe blades*): exotic
  materials are attested; organised exchange and MacDonald's exchange media
  are a reported hypothesis (§5).
- **Phase compression**: Middle Pastoral (core) and Late Pastoral (goat
  flocks, tumuli, higher mobility) are in one civilisation; the dossier's
  window covers both, and the phases do not stand for the change of period.
- **Herding dog look**: dogs appear in rock art only (§11); their build is
  unknown.
- **Cattle coat and horns**: "variegated colours" in Tassili art (§12); horn
  shape not established.

## 14. Art notes

The art works from the rock art itself (British Museum African Rock Art
Image Project, Libya; UNESCO Tadrart Acacus; Tassili scenes) for clothing,
hairstyles, body paint and herd scenes (§14), and from site photographs for
objects.

**People.** Slender builds; garments of hide (cattle, sheep, goat skin),
fringed or wrapped as the Pastoral paintings show; body painting and
elaborate hairstyles from the paintings; no woven cloth, no metal. Ornaments:
ostrich-eggshell bead strings (§4). Ochre on skin for healers and painted
bowmen. Women: hide wraps, eggshell necklaces, baskets and globular pots.
The genetic lineage is local North African (§4); skin colour is not given by
the dossier, so the artists follow the paintings, which show both darker
and lighter-faced figures (the line between them "was not so firm", §4).

- *Herder archer*: self bow, quiver of hide (*hypothesis*), hide wrap.
- *Club-bearer*: wooden club or small stone mace, hide wrap, no shield.
- *Cattle raider*: lighter kit, bow, body paint.
- *Mace-bearer of the bull*: a heavy quartzarenite mace with a long worn
  handle (§6), ochre on the body.
- *Painted bowman*: full body painting and dressed hair, as in the
  Pastoral-style "hunter with bow" figures (§7, §14).
- *Heroes*: the Master carries the mace and a pot; the Elder woman wears a
  hide wrap and an eggshell necklace (Uan Muhuggiag, Takarkori); the Leader
  of the tumulus wears an eggshell bead (the only find of Tumulus 1).

**Buildings.** No straight walls, no roofs of durable material. Ground of
ash, dung and hearth stones everywhere.

- *Herders' camp*: a ring of pole-and-mat windbreaks and hide shelters,
  hearths, ash dumps, a line of notched tethering stones (c. 0.5 × 0.4 ×
  0.2 m, §3), stacked pots.
- *Dry-season shelter camp*: a rock overhang (cliff-backed model), hearths,
  mats, a dung floor, a low ring of unshaped sandstone slabs in front (the
  stone enclosures and platforms of Takarkori, §3).
- *Herd camp*: a pen of piled stones and thorn branches with tethering
  stones, two or three windbreaks beside it. **Reuse**: the Woikos *pen*
  actor as a base, re-dressed with thorn and stones instead of wattle.
- *Seed store*: a cleared floor with winnowing baskets, querns, a small
  storage pit. **Do not reuse** the LBK granary (a raised timber building).
- *Wild-grass stand*: a patch of tall wild grasses (fonio, sorghum) with
  pulled weeds; no furrows.
- *Quarry camp*: a knapping floor of flakes and mace roughouts by a
  windbreak. **Reuse**: the Woikos *work camp*, re-dressed.
- *Thorn hedge*: piled acacia branches. **Reuse**: the Woikos *palisade*
  footprint and logic with a new brush mesh; the posts must go.
- *Painted shelter*: an overhang with polychrome cattle and milking scenes,
  an ochre grindstone, a hearth.
- *Corbeille*: a ring of upright slabs with a central standing stone,
  sometimes with annexes; burnt bones and a skull visible in the fill, a
  mace and a globular rocker-stamped pot beside it (§9, §14 Fig. 2, 5–7 of
  [4]).
- *Gathering ground*: a wider ring of engraved standing stones with hearths
  and tethering stones.
- *Route tumulus*: a conical stone mound with a cist, on a rise.
- *Ceremonial meander*: a cluster of corbeilles along a dry wadi bend, an
  engraved panel of the bull sacrifice.

**Animals.** Vanilla *cattle (cow)* for the milk cow, re-textured with the
patched coats of the paintings. **Do not use** the vanilla *sanga* or *zebu*
cattle: zebu reached Africa long after the window, and sanga are a
taurine–zebu cross. Vanilla *sheep* and *goat*; vanilla *dog* re-textured
and slimmed (not the mastiff or the wolfhound look). Map fauna: gazelle,
giraffe, elephant, hippopotamus, crocodile, lion and fish fit a green
Sahara. No camel or horse.

**Not reusable**: the LBK longhouse, the LBK granary and the LBK-style unit
actors (different people and dress). Skeletons and animations can be shared.

## 15. Open questions

- **Shore fishing**: whether vanilla fish shoals near shores are reachable
  by land units, or a shallow-water fish entity is needed.
- **Neutral-territory dropsites** may be too strong on open maps (forward
  economic camps next to an enemy). If so, add a minimum distance from
  enemy territory, or allow it only from phase 2.
- **Balance of the soft melee line** against civilisations with spearmen and
  shields: if archers in numbers do not compensate, give club-bearers back
  their hack resistance rather than inventing a shield.
- **Whether to keep the thorn hedge** at all: no defence is recorded.
  Dropping it would make the civilisation the only one without walls; the
  hedge is a weak, honest substitute.
- **Window split**: if a later design pass wants a pure Middle Pastoral
  civilisation, the Late Pastoral items (*Dry-season flocks*, route tumulus,
  Leader of the tumulus) are the ones to remove.
- **Engine**: the new mechanics (milk and meat on one animal, capturable
  livestock, herd limits that grow with technologies) are JavaScript
  components; none needs a change to the C++ engine.

### AI adaptations

Changes needed in the mod's copy of Petra; the game is not shaped to suit it.

- **Herd camps as houses**: Petra sees both the `House` and `Corral` classes
  on the herd camp. It must count herd camps as its housing, build enough of
  them, place them with room for the large pen footprint, and train milk
  cows in them up to the limit.
- **Milk cows**: Petra must gather living cows as a renewable food source
  rather than send hunters to slaughter them, and slaughter only when it
  chooses meat over milk.
- **Building in neutral territory**: Petra must place seed stores, quarry
  camps, wild-grass stands and herd camps in neutral territory next to
  resources, and rebuild or abandon them as they decay.
- **Herds under raid**: Petra must garrison its animals in herd camps when
  raiders come, use cattle raiders to retake captured herds and capture or
  slaughter enemy livestock.
