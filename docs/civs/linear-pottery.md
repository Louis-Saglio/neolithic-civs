# Linear Pottery (LBK)

Design of the Linear Pottery civilisation, built from the research dossier
[../research/linear-pottery.md](../research/linear-pottery.md) (cited as §n).
Window: the culture's span 5500–4900 BC, with the dossier's recommended focus
c. 5300–5000 BC (Flomborn to Younger LBK) as the civilisation at its height.
Region: the best-documented core (Rhineland, Saxony-Anhalt, Bohemia, the
Slovak–Hungarian west); where east and west differ, the design says which it
follows.

Numbers are relative to the named vanilla 0 A.D. 0.28 parent template unless a
cost is given in full. Every parent named below exists in
`binaries/data/mods/public/simulation/templates/`. Engine names (`metal`,
`Barracks`, `phase_town`) are given where they help translate the design into
templates.

## 1. Identity

The longhouse farmers. A Linear Pottery player builds a village of great timber
longhouses that grow section by section, keeps cattle from the first minute and
milks them, and clears the forest with the hafted stone adze, which is also the
weapon of every man. The economy is broad and sturdy: wood comes fast, food comes
from emmer fields, from a herd of milk cows grazing among the houses and from
pigs raised for slaughter, and the best flint comes from far away, by daughter
hamlets planted beside the mines or by exchange. The army is
narrow: adze-men and bowmen, with no spear line, no skirmisher and no tower. It
wins by numbers, by hitting buildings hard and by training soldiers from every
finished longhouse, not by unit variety. In the last phase the village closes
itself inside ditches and palisades, and its champions are raiders.

- **Strengths**: wood and construction (adze carpentry, cheap timber buildings),
  steady food from milk cows from Phase 1, distributed training (every full longhouse
  is a small barracks), adze-men strong against buildings, fast spread with
  daughter hamlets.
- **Weaknesses**: timber buildings with less health than stone ones, no
  defence tower, only two citizen-soldier types, no fast unit except a scouting
  dog, archers dependent on flint, almost no water presence.

## 2. Phases

| Phase | Name | Content | Basis |
|---|---|---|---|
| 1 (`phase_village`) | **Pioneer hamlet** | A few longhouses by a stream on loess, cattle and fields. The earliest LBK (c. 5500–5300 BC): small houses of one or two sections, sheep, goats and cattle from the start. | §1, §3.1, §3.2, §5.2 |
| 2 (`phase_town`) | **Settlement chamber** | A cluster of farms and daughter hamlets in one valley; full three-section longhouses, timber-lined wells, exchange of flint, adze rock and shell; cemetery. Flomborn to middle LBK (c. 5300–5150 BC). Requires 5 Village structures, cost 500 food, 500 wood (vanilla). | §3.1, §3.4, §5.3, §9.1 |
| 3 (`phase_city`) | **Agglomeration** | The large village of the Younger LBK (Vráble, 313 houses in three neighbourhoods; Langweiler 8), deep wells, double ditch and palisade enclosures, Great longhouse, raids; the Herxheim ritual enclosure as wonder. c. 5150–4950 BC. Requires 3 Town structures; cost 750 wood, 500 flint, 200 stone instead of vanilla 750 stone, 750 flint (timber society, stone used only for querns and adzes). | §3.1, §3.5, §7, §9.2, §10 |

The phase effects of vanilla (structure arrows ×1.2, capture regeneration,
civic centre territory ×1.25) are kept.

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Founders' longhouse (civic centre) | 1 | |
| Woman | 4 | vanilla start |
| Adze-man | 2 | replaces the 2 melee infantry |
| Bowman | 2 | replaces the 2 ranged infantry |
| Herd dog | 1 | replaces the starting cavalry: scouting and hunting the first animals |
| Cows | 2 (*hypothesis*) | two cows instead of the vanilla chickens (chickens do not belong to the LBK, §5.2); needs a JavaScript change to the random-map player-base helper, which places chickens for every civilisation |

## 4. Buildings

| Building | Role (vanilla parent) | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Founders' longhouse** | Centre (`template_structure_civic_civil_centre`) | 1 | Woman, Adze-man, Bowman, Clubman, Flint miner, Herd dog, Cow, from Phase 2 the Pack dog, the Master carpenter and the Arm-ring bearer; phase, household and rank techs | A full longhouse beside a yard (pits, woodstack, small pen) that shows its dropsite roles, 27 × 33 m (vanilla centre 32 × 32). Cost 550 wood, 100 stone, 200 flint (vanilla 300/300 stone/250 flint); health as parent (Timber builders: −10 %); pop bonus 20 as vanilla. Its byre is the only one in Phase 1 (class `Byre`); the two starting Cows stand in its yard. | §3.2 |
| **Daughter hamlet** | Secondary centre (`template_structure_civic_civil_centre_military_colony`) | 2 | Woman, Adze-man, Bowman, Clubman, Flint miner; rank techs | Cost 350 wood, 100 flint, build time −25 % (civ bonus); territory radius −30 % and pop bonus 10 vs the Founders' longhouse; roots territory. Producer settlement aura (civ bonus): workers within 50 m +15 % flint and stone rate. The settlement chamber of up to forty sites in one valley; planted beside a distant flint source, the mining village. | §3.1, §1, §5.3 |
| **Longhouse** | Housing (`template_structure_civic_house_big`), built in three stages by upgrade | 1 | Adze-man and Bowman (slowly, every stage); Woman (after *Extended households*); from stage 2 (Phase 2) Cow; herd and house techs | See below: grows by sections; every stage trains soldiers slowly; the byre raises the cattle; the full house is also a food dropsite. Large footprint (about 1.5× the big house), forcing space between houses as in the Hofplatz layout. | §3.1, §3.2 |
| **Storage pits** | Food dropsite (`template_structure_economic_farmstead`) | 1 | farming and gathering techs | A cluster of sealed beehive pits under a small shelter. As parent. | §3.3, §5.3 |
| **Carpentry yard** | Wood dropsite (`template_structure_economic_storehouse`) | 1 | wood techs, *Bark bags and cord*, *Tusk-tenon joinery* | Timber stacks, split planks, adze work. Takes wood only; otherwise as parent. | §3.4, §6.4 |
| **Stone yard** | Stone and flint dropsite (`template_structure_economic_storehouse`) | 1 | flint and stone techs | Heaps of flint nodules and adze-rock blocks brought from the sources, querns being pecked into shape, a shelter. Takes stone and flint only; cost 100 wood, 15 × 15 m, health 800, as parent; no build limit. | §5.3, §5.1, §6.1, §6.4 |
| **Emmer field** | Crops (`template_structure_resource_field`) | 1 | — | Emmer and einkorn with plots of lentil, pea and flax. A small hoed plot for one worker (parent five): the parent's 28 × 28 m and 22 × 22 m obstruction, so about 480 m² of ground per worker (parent about 100), and a village of farmers spreads far from its centre; cost 40 wood (parent 100), build time 20 s (parent 50). No larger ploughed field: no ard is attested | §5.1 (small long-lived plots; one person needed about 0.4 ha a year), §8 (no plough or draught animal attested) |
| **Stock pen** | Livestock (`template_structure_resource_corral`) | 1 | Pig; *Mixed herds*, *Hide scraping* | Raises Pigs for slaughter. No garrison and no trickle: the Cows live in the open and come from the byres (section 7). | §5.2 |
| **Toolmaker's yard** | Craft (`template_structure_military_forge`) | 2 | weapon and clothing techs | Knapping floor and adze grinding stones; cost 150 wood, 50 stone (vanilla 200 wood). | §6.1, §6.4 |
| **Cemetery** | Worship (`template_structure_civic_temple`) | 2 | Elder healer; rite techs | A flat-grave cemetery with a small timber shelter; heals garrisoned units as the vanilla temple. Cost 200 wood, 100 stone (vanilla 300 stone); health −30 %. | §9.1 |
| **Exchange place** | Exchange (`template_structure_economic_market`) | 2 | Exchange carrier; exchange techs | Barter and trade as vanilla; open ground with racks, no stalls. | §5.3, §9.4 |
| **Timber-lined well** | Unique economic (`template_structure_economic_farmstead` stripped of its dropsite) | 2 | upgrade to *Deep box well* | Non-stackable aura: Emmer fields within 30 m +10 % grain rate. Minimum 60 m between wells. Cost 150 wood, 50 stone. | §3.4, §5.1 |
| **Ditch and palisade** (long, medium, short) | Defence (`template_structure_defensive_wall_long`, `_medium`, `_short`) | 2 | ditch techs | An interrupted V-ditch with an inner palisade. Stone cost replaced by the same amount of wood plus half of it in food (the labour of digging); health 4730, 3150 and 1580 (long, medium, short): timber, which adzes cut, and the defence meant to be attacked; attacks from the ditch side do half damage (`DitchFront`); the wall-tower joints are **Corner posts** (`template_structure_defensive_wall_tower`) with no arrows and no garrison, health 4500, cost 12 food, 24 wood. Bowmen (any unit that can occupy a turret, the ranged infantry) stand on the bank of the long and medium pieces and shoot from it. No Phase 1 wall: 0 A.D.'s plain palisade is not built, the ditch is the civilisation's only wall. | §3.5 |
| **Screened gate** | Gate (`template_structure_defensive_wall_gate`) | 2 | — | Baffled or screened entrance. No garrison: up to 6 Bowmen stand on its bank, in sight, and shoot with their own bows; 1 default arrow (the only arrow-shooting defence besides the civic centres and the Great longhouse); health 5630. Its wattle hurdles swing open against the wings. | §3.5 |
| **Great longhouse** | Elite (`template_structure_military_fortress`) | 3 | Veteran adze-bearer, Disc-mace bearer, Raider bowman, heroes; raid techs | A longhouse of 45 m or more. Cost 700 wood, 150 stone, 150 flint (vanilla 300 wood, 600 stone); health −20 %. | §3.2 (largest houses), *hypothesis* (function) |
| **River landing** | Water (`template_structure_military_dock`) | 1 | Dugout canoe | Only fishing and a small transport; no warship. | *hypothesis* (§8) |
| **Ritual enclosure** | Wonder (`template_structure_wonder`) | 3 | — | Section 9. | §9.2, §7.2 |

**The Longhouse grows by sections** (engine `Upgrade` component; each stage
is a template):

| Stage | Name | Phase | Cost | Population | Health | Garrison | Function | Basis |
|---|---|---|---|---|---|---|---|---|
| 1 | Longhouse, living section | 1 | 75 wood, 30 s | 5 | 800 | 3 | housing; trains Adze-man and Bowman slowly; Women after *Extended households* | §3.2 (smaller buildings with one module [39]) |
| 2 | + byre section | 2 | +50 wood, 20 s | 8 | 1000 | 4 | raises Cows (as the Founders' longhouse) | §3.2 (north-west section read as winter stall) |
| 3 | + grain loft | 3 | +85 wood, 30 s | 10 | 1200 | 6; Infantry after *Bowmen at the door* | food dropsite; shoots 1 arrow per garrisoned Bowman, at most 3 | §3.2 (south-east section read as raised grain loft), §3.3 |

Every stage trains Adze-men and Bowmen eight times slower than a centre (80 s
instead of 10: house versions of the two soldiers, `infantry_adze_house` and
`infantry_bow_house`, which promote into the ordinary ranks; after a rank
technology, house versions of the higher rank), so that ten houses
train about as fast as one barracks and a village of many houses trains many
soldiers without a military building. Every stage also garrisons Support units
as the vanilla house, trains one unit at a
time (`BatchTimeModifier` 1.0, no batch discount) and researches the house and
herd technologies. The footprint is the full house plot (12 × 32 m) from
stage 1, so that the upgrades never collide with the neighbours. A full
longhouse costs 210 wood for 10 population, against 150 for the vanilla big
house: the extra 60 wood pays for the byre, the dropsite and the training
queue. Each upgrade houses more cheaply than a new house (stage 2: 16.7 wood
per population added, stage 1: 15 plus a builder and new ground), so a village
grows by upgrading in place. A house grows one section per phase: none in
Phase 1, the byre in Phase 2, the loft in Phase 3. The three-part reading is the usual one, but a
phosphate study found no functional difference between sections (§3.2); this
is noted in section 13.

**Two yards for raw materials.** Wood and stone came from different places:
oak was felled around the village (§3.4), while the flint and the adze rock
came from sources 25–30 km and more away, the flint dug from residual loams
and the adze blanks roughed out at the quarry (§5.3, §6.4), and querns are
everywhere (§5.1). So the vanilla storehouse role is split in two Phase 1
yards of the vanilla storehouse's size and price: the **Carpentry yard**
takes wood and holds the wood chain, *Bark bags and cord* (bark is a forest
product, and the first yard every village builds is the timber one) and
*Tusk-tenon joinery*; the **Stone yard** takes stone and flint and holds the
flint chain (*Residual-loam pits*, *Producer settlements*, *Banholt mines*) and the
stone chain (*Adze-rock quarries*, *Basalt from the Eifel*, *Blanks at the source*). A yard of its own for this
trade is not attested (*hypothesis*, section 13). Each building keeps one
role that no other fills:

- the **Stone yard** is the cheap dropsite inside the territory (100 wood,
  Phase 1, no territory of its own) and the place of the flint and stone
  technologies;
- the **Daughter hamlet** is the dropsite beyond it: Phase 2, 350 wood and
  100 flint, it roots territory, trains workers and soldiers and gives
  workers within 50 m +15 % flint and stone rate; beside a mine already in
  the territory, the Stone yard is the economical choice, and a mine outside
  it needs a hamlet;
- the **Toolmaker's yard** takes no resource: it is the Phase 2 workshop
  where specialists turn the raw stone into weapons and armour (its
  technologies). The Stone yard shows the raw material coming in (nodules
  in their cortex, adze-rock blocks, quern blanks), the Toolmaker's yard the
  finished work (blades, ground adzes, hafts).

Health in this section and in section 5 is the template value; the Timber
builders bonus (section 7) takes 10 % off every structure on top of it.

**Materials** (values and fire: [cores.md](cores.md#materials-and-fire)).
The longhouses, the Founders' longhouse, the Daughter hamlet and the Great
longhouse are wattle and daub under thatch, which burns fast: a raid with
torches is the threat to the village, and people inside the house fight the
fire. The yards, the Cemetery's shelter, the wells, the Stock pen, the River
landing and the Ditch and palisade with its posts and gates are timber,
which the Adze-men's blades cut; the Storage pits and the Ritual enclosure
are earth.

## 5. Units

Rates and stats are relative to the parent; "as parent" means unchanged.

| Unit | Role (vanilla parent) | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Woman** | Support worker (`template_unit_support_female_citizen`) | none | 1 | Founders' longhouse, Daughter hamlet, full Longhouse (tech) | Grain rate +10 % (saddle querns); otherwise as parent. Hide and linen clothing techs. | §4.4, §5.1, §6.4 |
| **Herd dog** | Scout and guard dog (the herd dog of the cores, `template_core_herd_dog`, from `template_unit_dog`) | bite | 1 | Founders' longhouse | As the core: 40 food, health 80, a bite that holds; goes for dogs first. | §5.2 (dogs domestic); herding/scouting use *hypothesis* |
| **Adze-man** | Melee soldier (the axe-man of the cores, `template_core_infantry_axe`) | hafted shoe-last adze | 1 | Founders' longhouse, Daughter hamlet; every Longhouse, slowly | Health and attack +10 % (quality); wood 0.72 (core 0.63: the carpenters of the longhouses); fells trees and builds the Ditch and palisade, no other work. Cost as the core (50 food, 30 wood, 25 stone: the blade is ground amphibolite). | §6.1, §7.1, §4.4, §5.3 |
| **Bowman** | Ranged citizen-soldier (the bowman of the cores, `template_core_infantry_bowman`, from `template_unit_infantry_ranged_archer`) | self bow, flint or bone arrowheads | 1 | Founders' longhouse, Daughter hamlet; every Longhouse, slowly | Health and attack +10 % (quality); otherwise as the core: no melee, hunts. | §7.1 |
| **Clubman** | Club soldier (the club soldier of the cores, `template_core_infantry_club`) | root-knob oak club | 1 | Founders' longhouse, Daughter hamlet | Health and attack +10 % (quality); otherwise as the core: every work badly, builds everything at half rate, 35 food, 25 wood, 6 s; the unit to rebuild with. | §7.3 ("weapons are adzes, clubs, and arrows"); no club is found: the wooden club is a *hypothesis* |
| **Pack dog** | Hunting and raiding dog (the pack dog of the cores, `template_core_pack_dog`, from `template_unit_dog`) | bite | 2 | Founders' longhouse | As the core: 50 food, health 40, fast, a bite that holds; at most 12. Raids workers and archers, holds game for the hunters. | §5.2 (dogs domestic); hunting and raiding use *hypothesis* |
| **Flint miner** | Specialist worker (the flint miner of the cores, `template_core_support_flint_miner`, from `template_unit_support_civilian`) | antler pick, bag of nodules | 1 | Founders' longhouse, Daughter hamlet | Cost 60 food, 20 wood; flint 0.85 a second (Adze-man 0.5), stone 0.55, poor at food and wood; does not fight; builds the Stone yard only. A reason to hold a Daughter hamlet by a distant flint source, and a target for raids. | §5.3 (Rijckholt-type flint from mining sites 25–30 km from the villages that used it; producer and user settlements) |
| **Elder** | Healer (the healer of the cores, `template_core_support_healer`, from `template_unit_support_healer`) | none | 2 | Cemetery | An older man or woman. Heal rate −10 %, cost 100 food, 20 stone (vanilla 30 flint); aura: soldiers within 15 m need −10 % experience to promote (status came with age). | §4.4, §12; healing *hypothesis* |
| **Exchange carrier** | Trader (`template_unit_support_trader`) | none | 2 | Exchange place | On foot, a pack on the back, no animal. Walk speed −10 %, cost 100 food, 40 flint (parent 80 flint). | §5.3, §8 |
| **Dugout canoe** | Fishing and small transport (`template_unit_ship_fishing`) | none | 2 | River landing | Fishing as parent; garrison 5 for crossing; health −30 %. | *hypothesis* (§8) |
| **Veteran adze-bearer** | Champion melee (the champion axe-man of the cores, `template_core_champion_axe`) | heavy U-section shoe-last adze | 3 | Great longhouse | Health and attack −10 % (Linear Pottery's champions are weaker); walk speed −5 %. The older men buried with the heavy adzes. | §4.4, §6.1, §7.1 |
| **Disc-mace bearer** | Champion melee (the champion mace-bearer of the cores, `template_core_champion_mace`) | drilled disc-shaped stone mace | 3 | Great longhouse | Health and attack −10 %; capture attack +25 %; limited to 10 at a time. | §6.1 (Schwanfeld *Scheibenkeule*); use as status weapon *hypothesis* |
| **Raider bowman** | Champion ranged (the champion archer of the cores, `template_core_champion_archer`) | bow, elongated triangular points | 3 | Great longhouse | Health and attack −10 %; walk speed +10 %; the core's dagger for melee. The western raiding bowmen of the late phase. | §7.1, §7.3 |
| **Master carpenter** | Hero (`template_unit_hero_infantry_axeman`) | adze | 2 | Founders' longhouse, Great longhouse | Section 8. | §3.4, §6.4 |
| **Arm-ring bearer of Vedrovice** | Hero (`template_unit_hero_infantry_axeman`) | light flat adze | 2 | as above | Section 8. | §4.3, §5.3 |
| **Raid leader** | Hero (`template_unit_hero_infantry_archer`) | bow | 3 | Great longhouse | Section 8. | §7 |
| **Cow** | Kept animal (the mod's core cow, `gaia/fauna_cattle_cow_trainable`) | — | 1 (vanilla 3) | Founders' longhouse, Longhouse with byre | Cost 150 food, 60 s, as parent. Born carrying 150 food, it grows to 300 in 10 minutes while alive and gives 2 food every 5 s (milk) wherever it stands, with no building. Its carcass keeps what it carried and rots while nobody butchers it (after a minute, 5 food a second). One Cow per 5 population, at least 2 (section 7). | §5.2 |
| **Pig** | Slaughter animal (the mod's core pig, `gaia/fauna_pig_trainable`) | — | 1 (vanilla 2) | Stock pen | Cost 60 food, 30 s, 150 meat at once (parent 75 food, 50 s). | §5.2; kept for slaughter *hypothesis* |

Count: 16 trainable units and heroes plus 2 livestock. Sheep and goats are
kept by the culture (§5.2) but not trainable: they wait for a role of their
own (section 15).

No spearman: spears are not attested (§7.1), and with no cavalry in the mod the
spearman's anti-cavalry role is gone. No slinger: the sling is not attested and
the Herxheim clay pellets are debated (§7.1, §11).

## 6. Technologies

Costs in food (F), wood (W), stone (S), flint (Fl). Basis in the last column.
What decides a Linear Pottery game, and so what the technologies act on:
the early economy (fields, wood, the herd), the army of strong basic
soldiers before the opponent's champions come, raids with torches on a
village of thatch, and the ditch of the last phase. House health, capture
of ordinary buildings, unit discounts and shared vision are left out.

### Gathering

One technology per resource and phase, each tier after the one before and
in its place in the panel (`supersedes`); grain at the Storage pits, wood
at the Carpentry yard, stone and flint at the Stone yard. They are priced
to pay back in about 3 to 5 minutes with the gatherers the AI has on that
resource in that phase, grain and wood first.

Payback: a gatherer carrying C who gathers at r a second and walks w
seconds a trip brings C / (C / r + w) a second; the technology's gain is
that rate after minus before, times the gatherers, and the payback its
price over the gain, from the end of the research. Walks: 8 s a trip from
a field (one worker a plot, a store within about 35 m), 4 s from the wood
and the mines (a yard beside them), 5 s from fruit. Rates: a Woman's
(grain 0.55, wood 0.7, stone and flint 0.35, carrying 10); flint is mined
by the two Flint miners in Phase 1 (0.85, carrying 15) and by miners and
Women about half and half later. Gatherers: the means of the AI's Linear
Pottery at the minutes it researches the technology (twelve 30-minute
games against the three other civilisations).

| # | Technology | Building | Phase | Cost | Effect | Gatherers | Gain a minute | Payback | Basis |
|---|---|---|---|---|---|---|---|---|---|
| 10 | **Flint sickle blades** | Storage pits | 1 | 100 W, 25 Fl | Grain rate ×1.2 | 12 | 36 | 3.5 min | §5.1 |
| 11 | **Saddle querns** | Storage pits | 2 | 150 W, 75 S | Grain rate ×1.2 | 17 | 54 | 4.2 min | §5.1, §6.1 |
| 12 | **Manured plots** | Storage pits | 3 | 150 F, 100 W | Grain rate ×1.2 | 15 | 50 | 5.0 min | §5.1 (manured crops at Vaihingen, long-lived plots) |
| 18 | **Hafted adzes** | Carpentry yard | 1 | 200 W, 50 S | Wood rate ×1.25 | 11 | 67 | 3.7 min | §6.1 |
| 19 | **Wedges and mauls** | Carpentry yard | 2 | 300 W, 100 S | Wood rate ×1.25 | 16 | 108 | 3.7 min | §3.4 |
| 20 | **Split planks** | Carpentry yard | 3 | 500 W, 150 S | Wood rate ×1.25 | 24 | 177 | 3.7 min | §3.4, §6.4 |
| 24 | **Adze-rock quarries** | Stone yard | 1 | 50 F, 25 W | Stone rate ×1.25 | 3 (5) | 12 (20) | 6.4 (3.8) min | §5.3 (amphibolite, Jistebsko) |
| 50 | **Basalt from the Eifel** | Stone yard | 2 | 100 F, 75 W | Stone rate ×1.25 | 8 | 37 | 4.7 min | §5.3 (basalt from the Siebengebirge or Eifel) |
| 25 | **Blanks at the source** | Stone yard | 3 | 200 F, 150 W | Stone rate ×1.25 | 13 | 69 | 5.1 min | §5.3, §6.4 (adze blanks at Wange) |
| 22 | **Residual-loam pits** | Stone yard | 1 | 50 F, 25 W | Flint rate ×1.25 | 2 miners | 16 | 4.7 min | §5.3 (Rijckholt-type flint from loams) |
| 23 | **Producer settlements** | Stone yard | 2 | 150 F, 100 W | Flint rate ×1.25 | 8 | 55 | 4.5 min | §5.3 |
| 51 | **Banholt mines** | Stone yard | 3 | 250 F, 150 W | Flint rate ×1.25 | 12 | 87 | 4.6 min | §5.3 (the mining sites of the Rijckholt flint, 25–30 km from its users) |
| 17 | **Bark bags and cord** | Carpentry yard | 1 | 150 F, 150 W | Everyone who gathers carries +5 of every resource | 28 | 72 | 4.2 min | §3.4 (Altscherbitz bark bags, cords) |
| 14 | **Beehive pits** | Storage pits | 2 | 200 F, 100 W | Everyone who gathers food carries +5 food | 19 | 83 | 3.6 min | §3.3 (sealed pits, one per house at Vráble) |
| 13 | **Wild apples and berries** | Storage pits | 1 | 100 W | Fruit rate ×1.5 | 3 | 34 | 2.9 min | §5.1 |

Stone and flint have few gatherers in Phase 1 (the AI keeps two or three),
so their first tier is cheap; a player who arms early with Adze-men (25
stone each) puts more on stone and repays it sooner. Grain gains less from
a rate than wood, since the walk from a far field takes a larger share of
each trip; carrying more (*Bark bags and cord*, *Beehive pits*) acts on the
walk instead. The rates act on everyone who gathers the resource: Women,
Adze-men on wood, Clubmen, Flint miners.

### Founders' longhouse

The rank technologies sit in the buildings that train the soldier at full
speed, the Founders' longhouse and the Daughter hamlets (the Longhouses
train them slowly and have no room left in their panel). Researching one
there holds that centre's training for a minute or more; a village with a
hamlet researches in one and trains in the other.

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 1 | **Settlement chamber** (phase 2) | 1 | 500 F, 500 W | Phase 2; vanilla phase effects. | §3.1 |
| 2 | **Agglomeration** (phase 3) | 2 | 750 W, 500 Fl, 200 S | Phase 3; vanilla phase effects. | §3.1, §10 |
| 3 | **Extended households** | 1 | 200 F, 100 W | Longhouses train Women at every stage (analogue `unlock_females_house`): every house a worker trainer. | §3.2 (extended families [16]) |
| 4 | **Wives from other villages** | 2 | 200 F | Women train 20 % faster. | §4.1 (virilocal pattern) |
| 5 | **Status by age** | 2 | 300 F, 100 Fl | Basic soldiers need −40 % experience to rise to the next rank (60 instead of 100: a little more than the worth of one basic soldier in damage dealt). | §4.4 (status came with age) |
| 44 | **Felling crews** | 2 | 600 F, 400 S | Adze-men trained at the Advanced rank, in the Longhouses too. | §3.4, §6.1 (oaks up to 1 m felled with hafted adzes), §7.1 (the adze as weapon) |
| 45 | **Adzes of the old men** (replaces 44) | 3 | 1000 F, 600 S | Adze-men trained at the Elite rank. | §4.4 (only older men buried with ground-stone adzes: status came with age) |
| 46 | **Hunting parties** | 2 | 600 F, 400 Fl | Bowmen trained at the Advanced rank, in the Longhouses too. | §5.2 (red deer, wild pig), §7.1 (arrowheads against game and people) |
| 47 | **Western bowmen** (replaces 46) | 3 | 1000 F, 600 Fl | Bowmen trained at the Elite rank. | §7.1 (points up to 20 % of the assemblages in the west), §7.3 |
| 48 | **Stick fighting** | 2 | 400 F, 300 W | Clubmen trained at the Advanced rank. | *hypothesis* (the club itself is one, §7.3) |
| 49 | **Village feuds** (replaces 48) | 3 | 700 F, 400 W | Clubmen trained at the Elite rank. | §7.3 (Vráble: tensions inside the large late villages) |

Techs 44 to 49 are the rank technologies of every civilisation of the mod
(prices, rank effects, promotion of the soldiers alive, mechanism:
[cores.md](cores.md#rank-technologies)), one chain per citizen soldier;
the Daughter hamlet lists them too.

### Longhouse

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 6 | **Wattle and daub** | 1 | 200 W | Thatched buildings (Longhouses, Founders' longhouse, Daughter hamlets, Great longhouse) +7 fire resistance, as thick daub: an empty Longhouse takes about twice as long to burn (×0.48 of the fire). | §3.2 (clay pits for daub) |
| 7 | **Bowmen at the door** | 3 | 200 W, 100 Fl | Full Longhouses take Infantry in their garrison and shoot 1 arrow per garrisoned Bowman, at most 3 (`BuildingAI`, no default arrow). | *hypothesis* (compensates the missing tower) |
| 8 | **Dairying** | 2 | 200 F, 100 W | Cows +0.5 milk (2.5 food every 5 s): the value and price of the first dairy technology of every civilisation of the mod ([cores.md](cores.md#shared-items)); pays back in 5 min with 10 Cows, 1.7 min with 30. | §5.2 (milk fats in pots), §6.2 |
| 9 | **Neighbourhood herds** | 3 | 400 F, 200 W | Herd limit one Cow per 4 population instead of 5. | §5.2 (Vráble neighbourhoods specialised in sheep, pigs, cattle) |

(The byre and grain-loft upgrades are listed in section 4 and not counted here.)

### Stock pen

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 15 | **Mixed herds** | 1 | 100 F | Cows and Pigs train −25 % time (analogue `gather_animals_stockbreeding`). | §5.2 |
| 16 | **Hide scraping** | 1 | 100 F | Women and Flint miners health ×1.5 (hide garments; analogue `health_females_01`): workers caught by a raid live longer. | §4.2, §4.4, §6.4 |

### Carpentry yard

Besides the wood line and *Bark bags and cord* (above):

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 21 | **Tusk-tenon joinery** | 3 | 300 W, 150 Fl | Builders (Women, Adze-men, Clubmen, Flint miners) +25 % build and repair rate: the ditch, the Great longhouse and the monument go up faster, and a palisade under attack is mended faster. | §3.4, §6.4 (the joints of the Altscherbitz well) |

### Toolmaker's yard

The weapon technologies go by weapon, each a line of two: adzes for the
Adze-men and every adze-bearer, arrowheads for every archer; clothing for
every soldier.

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 26 | **Shoe-last adzes** | 2 | 200 F, 100 S | Adze-men, Veteran adze-bearers and the adze heroes (class `Axeman`) +20 % hack damage. | §6.1 |
| 27 | **Heavy adze heads** (replaces 26) | 3 | 400 F, 200 S | The same again (+20 %). | §4.4 (100–400 g U-section adzes), §6.1 |
| 28a | **Elongated points** (pair with 28b) | 2 | 200 F, 150 Fl | Archers +20 % pierce damage: better Bowmen. | §7.1 (western triangular, retouched points) |
| 28b | **Bone points** (pair with 28a) | 2 | 200 F, 100 W | Bowmen −30 % training time, in the Longhouses too: more Bowmen sooner. | §7.1 (bone arrowpoints at Schwetzingen; eastern trapezes) |
| 29 | **Retouched armatures** | 3 | 400 F, 250 Fl | Archers +20 % pierce damage; after either arrowhead. | §6.1, §7.1 |
| 30 | **Hide wraps** | 2 | 200 F, 100 W | Soldiers, champions and heroes +1 hack and +1 pierce resistance (−10 % of each). | §4.2, §6.4; protective use *hypothesis* |
| 31 | **Thick hide wraps** (replaces 30) | 3 | 400 F, 200 W | The same again. | as 30, *hypothesis* |

A weapon technology of +20 % damage is worth about 10 % more soldiers of
the type in a fight (the fight value goes with the square root of damage
times health), so it repays its price for an army of about 30 of them.

### Cemetery

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 32 | **Burial among the houses** | 2 | 300 F, 100 W | Longhouses and centres heal the people inside +2 health a second (analogue `garrison_heal`): the workers who shelter from a raid or fight a fire come out healed. | §9.1 (settlement burials beside houses) |
| 33 | **Red ochre** | 2 | 200 F, 50 S | Elders +25 % heal rate. | §4.3, §9.1 (ochre in graves); healing *hypothesis* |
| 34 | **Broken figurines** | 2 | 200 F, 100 W | Founders' longhouse and Daughter hamlets +1 capture regeneration per person inside (2 instead of 1): the centre, whose capture ends a game, holds longer. | §9.3 (figurines broken in the settlements) |
| 35 | **Grave goods for the old** | 3 | 400 F, 200 S | Elite soldiers (Adze-men, Bowmen and Clubmen of the third rank) +15 % health: the old men honoured. | §4.4, §9.1 (older men and women buried with grave goods) |

### Exchange place

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 36 | **Spondylus exchange** | 2 | 150 W, 150 Fl | Trade gain +15 %. | §4.3, §5.3 |
| 37 | **Obsidian from the east** | 3 | 300 W, 200 Fl | Trade gain +15 %; Exchange carriers +10 % walk speed. | §5.3 (obsidian at Vráble) |
| 38 | **Boundary pots** | 2 | 250 F, 150 W | Founders' longhouse and Daughter hamlets +15 % territory radius (+32 % ground): room for fields, which each need about 480 m². | §9.4 (Limburg ware as boundary objects) |

### Great longhouse

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 39 | **Raiding parties** | 3 | 500 F, 200 Fl | Champions +10 % walk speed and their torches +50 % fire damage. | §7.2, §7.3 |

### Ditch and palisade

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 40 | **V-section ditch** | 3 | 300 F, 300 W | Ditch and palisade, Corner posts and Screened gates +25 % health. | §3.5 (V and Y sections) |
| 41 | **Baffled gates** | 3 | 300 W, 150 Fl | Screened gates +2 arrows. | §3.5 (baffled, offset, crab-claw gates) |

### Timber-lined well (upgrade)

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 42 | **Deep box well** (upgrade) | 3 | 200 W, 100 S | Aura becomes +15 % and also +1 capture regeneration to structures within 30 m (water secured inside the enclosure). | §3.4 (13–15 m wells, 5100 BC), §3.5 |

### River landing

| # | Technology | Phase | Cost | Effect | Basis |
|---|---|---|---|---|---|
| 43 | **Fire-hollowed hulls** | 2 | 200 W | Dugout canoes +20 % health and fish capacity +5. | *hypothesis* (§3.4 charring, §8) |

**Count: 51 technologies** (two of them a choice pair, 28a/28b), plus the two
Longhouse upgrades. Each one has an effect worth its price in the phase where
it comes: a technology whose effect is worth a few resources, or that unlocks
a single limited unit, is left out. Vanilla techs the civilisation does **not** get:
every `gather_farming_*` and `gather_lumbering_*` (iron plough, iron axes),
towers, siege, ships beyond fishing, cavalry,
`gather_capacity_carts`/`wheelbarrow`, `hellenistic`/`roman` specials.

## 7. Civilisation bonuses

1. **Timber builders** (§3.2, §3.4, §6.4). Every structure is timber: no
   structure costs stone beyond small amounts for querns and grave goods;
   structures build −15 % faster and have −10 % health (except the wonder).
   Damping: the health loss makes buildings easier to raze by adze-men and maces
   of others.
2. **Cattle first** (§5.2). Cows are trainable from Phase 1 (vanilla: Phase 3),
   at the Founders' longhouse, and from Phase 2 in the byres of the
   Longhouses; the civilisation starts with two. The rules
   are the mod's livestock core: a Cow is born carrying 150 food and grows to
   300 in 10 minutes while alive, and gives 2 food every 5 s (milk) wherever it
   stands, with no building and no garrison; *Dairying* adds half (the first
   dairy technology of every civilisation of the mod gives +0.5). The
   herd is limited to one Cow per 5 population, at least 2 (one per 4 with
   *Neighbourhood herds*). Slaughtering a Cow early wastes it: killed at birth
   it returns its price for the work of butchering it, and milk repays it in
   375 s (300 s with *Dairying*), so a Cow is kept. A Cow gives less food than
   a Woman on a field (0.4 food/s, 0.5 with *Dairying*, against 0.55 in
   Phase 1 and 1.1 with every grain technology and the deep well, alone on
   her plot) but takes
   nobody's work. Damping: the limit follows
   the population, so the herd grows with the village and never alone (at 200
   population, 40 Cows give 16 food/s, 20 with *Dairying*, the work of about
   eighteen Women on equipped fields); a Cow costs no population but a Phase 1
   Woman on a field repays her price and her plot's in 164 s, so Cows are a
   poor early boom; the herd
   grazes in the open, 300 food a head for a raider to kill and butcher, and
   a carcass left unbutchered rots away (after a minute, 5 food a second). A
   lower limit (after losses) refuses new Cows and kills none. Pigs are the
   slaughter animal: 60 food for 150 meat at once, from the Stock pen.
3. **Flint from afar** (§5.3). Barter buy price of flint ×0.85
   (`Player/BarterMultiplier/Buy/metal`, `template_player.xml`), and every
   Daughter hamlet is a producer settlement: aura 50 m, workers +15 % flint and
   stone rate (the mining villages 25–30 km from their users, and the
   producer/user settlements linked by exchange). Damping: barter needs the
   Phase 2 Exchange place; the aura needs a Phase 2 hamlet at the source, with
   its −30 % territory radius.
4. **One house plan across the loess** (§1, §3.1, §13.7). Daughter hamlets build
   −25 % faster. Damping: their territory radius is −30 % and pop bonus 10
   (vs 20), so they claim land cheaply but hold it weakly.

**Team bonus** (vanilla has one per civilisation): **Adze trade**: allies' wood
rate +5 %. Basis: LBK adzes were the first implements to reach northern
non-farmers (§9.4).

## 8. Heroes

No individual is known by name (§10). Heroes are two archetypes and one known
burial; no name is invented. One hero at a time, as vanilla. The Master
carpenter and the Arm-ring bearer come with Phase 2, from the Founders'
longhouse and the Great longhouse; the Raid leader with Phase 3, from the
Great longhouse.

| Hero | Who | Parent | Effect | Basis |
|---|---|---|---|---|
| **Master carpenter** | Archetype: the builders of the Altscherbitz, Kückhoven and Morschenich wells, felling oaks of up to 1 m with stone adzes | `template_unit_hero_infantry_axeman` | Aura 40 m: builders +30 % build and repair rate; own structures +15 % health. | §3.4, §6.4 |
| **Arm-ring bearer of Vedrovice** | The burial at Vedrovice that held a *Spondylus* arm ring, one of the earliest long-distance exchange goods; sex not stated in the sources read | `template_unit_hero_infantry_axeman` (attack −25 %, light flat adze) | Global: trade gain +15 % and barter buy price of flint ×0.9 (stacks with the civ bonus). Aura 30 m: workers +10 % gather rate. | §4.3, §5.3, §10 |
| **Raid leader** | Archetype: the leader of the late western raids (Talheim, Schöneck-Kilianstädten), whose victims were killed by adze blows and arrows | `template_unit_hero_infantry_archer` | Aura 40 m: soldiers +10 % walk speed and +10 % attack; enemy structures within 20 m −20 % capture regeneration. | §7.2, §7.3 |

The violence is given to an archetype, not to a people: the sources disagree on
who attacked whom (other LBK communities, hunter-gatherers, or ritual
executions, §7.3).

## 9. Wonder

**Ritual enclosure** (`template_structure_wonder`), after Herxheim: a double ring
of connected long pits around an open area, with feasting hearths and deposits of
smashed fine pottery, grinding stones, animal bones and human remains.

- Cost: 1500 food (feasting and digging), 1500 wood, 800 flint, 300 stone
  (vanilla 1000 wood, 1500 stone, 1000 flint). No masonry: the monument is an
  earthwork.
- Effect: vanilla wonder population bonus and research (`wonder_population_cap`);
  aura over the player's territory: Elders +20 % heal rate and soldiers +0.5
  health per second while idle (vanilla soldiers have no idle regeneration, so
  a percentage would do nothing). 0 A.D.'s auras cover a range or the whole
  map; the territory aura is a JavaScript component of the mod.
- Basis: §9.2 (a ritual of large scale, feasting, deep pits, fine pottery fired to
  be smashed), §7.2. The Herxheim enclosure is late LBK and its reading (ritual
  centre vs war) is disputed (§7.3); the design takes the ritual reading of its
  excavators, which fits a monument role. Alternatives in section 15.

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| Military training (`Barracks`) | **None.** No military building is attested. | Every centre trains Adze-men and Bowmen, one at a time without batch discount; every Longhouse trains them eight times slower, so that the village as a whole is the barracks. |
| Archery range, stable | None | No cavalry in the mod; Bowmen from houses. |
| Defence tower | **None.** No tower or lookout is attested (§3.5). | Screened gates shoot; *Bowmen at the door* lets full longhouses shoot up to 3 arrows; Great longhouse and centres shoot as vanilla. |
| Fortress | Filled by the **Great longhouse** (*hypothesis* on its function). | — |
| Temple | Filled by the **Cemetery**. | — |
| Dock and navy | Degraded: **River landing** with dugout canoe (*hypothesis*), from Phase 1 as the vanilla dock, fishing and small transport only; no warship. | On water maps the civilisation is weak by design; island maps need the canoe transport. |
| Siege engines | None (mod-wide). | every soldier's torch; Adze-men and Veteran adze-bearers cut palisades ([cores.md](cores.md#materials-and-fire)); capture. |
| Cavalry (raid, hunt, scout) | None (mod-wide). | Herd dog scouts; Pack dogs raid and hunt; Raider bowmen and *Raiding parties* for raids; Raid leader aura. |
| Spear line, skirmisher | None (not attested). | Adze-men hold the line; Clubmen are the cheap melee; Bowmen with arrowhead pair. |
| Arsenal, embassy, theatre, library | None. | — |

## 11. Common core

The Fertile Crescent → Europe core holds only what all five members had
(Çatal Höyük, Linear Pottery, Cardial, Cucuteni–Trypillia, Neolithic Orkney).
Proposed for the core, with dossier evidence:

| Proposed core item | Evidence in each dossier |
|---|---|
| **Cereal field** (role shared; crop and look per culture) | LBK emmer, einkorn, barley minor (§5.1); Çatal Höyük emmer, einkorn, naked barley (catalhoyuk §5); Cardial naked wheat, barley (cardial §5); Cucuteni emmer, einkorn, barley (cucuteni-trypillia §5.1); Orkney barley only (orkney §5.2). Barley is the one crop in all five. |
| **Cattle and sheep** as livestock | LBK (§5.2); Çatal sheep from the start, domestic cattle only from c. 6500 BC (catalhoyuk §5); Cardial (cardial §5); Cucuteni (§5.2); Orkney cattle and sheep (§5.1). |
| **Pottery** | present in all five (each §11). |
| **Bow and arrow** (bowman unit) | LBK arrowheads and wounds; Cardial yew bows at La Draga; Çatal, Cucuteni and Orkney arrowheads, bow probable (each §11). |
| **Spinning or weaving** (a women's clothing tech) | LBK whorls and loom weights; Çatal bast cloth; Cardial spindles and loom weights; Cucuteni loom weights; Orkney cloth impressions (each §11). |
| **Polished stone axe or adze** (wood-cutting tech, melee weapon) | LBK adzes (§6.1); Çatal axes (catalhoyuk §6); Cardial polished adzes and axes (cardial §8); Cucuteni axes and adzes (§5.3); Orkney polished axes (orkney §6). |
| **Grinding stones / querns** (grain tech) | LBK (§5.1); Çatal (catalhoyuk §6); Cucuteni (§5.3); Orkney saddle quern (§5.3). Cardial: not seen in the sections skimmed; **to check** before adding. |
| **Shared absences** | No wheel in use, no riding, no sail, no writing, no sling attested, in all five (each §11). Cucuteni has wheel models only and copper; neither enters the core. |

Not core, although several members share them: goats (absent from Orkney's
lists), pigs (not kept at Çatal Höyük), dogs (attested in LBK, Çatal Höyük,
Cardial; hypothesis for Cucuteni and Orkney), dairying (not shown for Orkney),
maceheads (not reported for the Cardial), boats (no LBK find).

**Unique to Linear Pottery**: the modular Longhouse and its byre and loft (houses
as food dropsites are shared only with Çatal Höyük and Cucuteni–Trypillia,
[cores.md](cores.md#patterns-across-origins)), the
Founders' longhouse and Daughter hamlets, the Timber-lined well and Deep box well,
Daughter hamlets as producer settlements beside the flint mines, the Adze-man as the main melee
soldier (shoe-last adze), milk cows from Phase 1 raised in the byres, the
Ditch and palisade with Screened gates, the Great longhouse, the Cemetery as worship
building, the Herxheim Ritual enclosure, *Spondylus* exchange, the three heroes.

## 12. Anachronism check

Each line of the dossier's §11, against the design.

| Dossier item | Status | In the design |
|---|---|---|
| Metal (copper, gold, bronze) | Absent | No copper unit, tech or look. Flint uses engine code `metal` only. |
| Wheel, cart, wagon | Absent | No cart, wagon or wheelbarrow tech; Exchange carrier on foot. |
| Domestic horse, riding | Absent | No cavalry, no horse in the Stock pen; wild horse may appear as map fauna only. |
| Draught animals, plough | Not attested | No plough tech (`gather_farming_plows` replaced by flint sickles); cows do not pull or carry. |
| Pottery | Present | In art, *Dairying*, wonder deposits. |
| Weaving, textile fibre | Present as tools and plants | In art only (linen and bast clothing); a textile resource is an open question (section 15). |
| Bow and arrow | Present | Bowman, Raider bowman, Raid leader. |
| Sling | Not attested | No slinger, no sling tech. |
| Boats and sails | No LBK boat; no sail | Dugout canoe kept as a marked hypothesis (degraded mode); no sail, no warship. |
| Writing | Absent | None; no signs on any building. |
| Stone axe blades | Absent (adzes do the felling) | All felling is by **adze**: tech names and art use adzes; the Woikos `axe` prop is not used. |
| Ard plough | Not attested | None. |
| Monumental stone architecture, megaliths | Absent | All buildings timber; the wonder is an earthwork. |
| State, cities, hereditary kings | Absent | No chief or king title; heroes are archetypes and one burial; the Great longhouse is a large house, not a palace. |

Also checked: no chicken (not in the LBK fauna, §5.2), no domestic aurochs
(aurochs were wild, §5.2), no poppy (not confirmed, §5.1), no stone tower, no
rondels (*Kreisgrabenanlagen* are later, §9.2).

## 13. Hypotheses

| Element | Reasoning |
|---|---|
| Longhouse sections with distinct functions (byre, loft) | The usual reading of the tripartite plan (§3.2); a phosphate study found no functional difference. Kept because it gives the house a playable growth; the look stays the same if the reading falls. |
| Longhouse trains soldiers; no barracks | No military building is attested; households as the unit of society (§3.1, §12) make the house the natural trainer. |
| Great longhouse as elite building | The largest houses (over 45 m) were once read as "clubhouses" but their finds do not differ (§3.2). Its function here is gameplay. |
| Daughter hamlet as producer settlement | Mining sites 25–30 km from user settlements and the producer/user distinction (§5.3) are a line of research; how access to the mines was organised is unknown. |
| Herd dog as scout | Dogs are domestic (§5.2); herding and scouting use is not attested. |
| Pack dog hunting and raiding | Dogs are domestic (§5.2); hunting with dogs and their use against people are not attested. |
| Clubman's wooden club | The late culture's weapons are "adzes, clubs, and arrows" (§7.3), but no club is found; a root-knob club of wood is the plainest reading. |
| Stone yard | Flint was knapped near each house (§6.4) and raw flint and adze rock came from distant sources (§5.3); no place set apart for storing and roughing them out is attested. The yard is the storehouse role filled with that trade; its lifting tripod is a reconstruction (cord and timber attested, §3.4). |
| Flint miner as a trained specialist | Mining sites and producer settlements are attested (§5.3); who dug the flint, and whether it was a trade of its own, is not. |
| Elder as healer | Status came with age (§4.4); no evidence of healing practice. |
| Hide wraps as protection | Leather and hide working attested (§4.2, §6.4); no armour of any kind is attested (§7.1). |
| Rank technologies (44–49) | Men felled, hunted and fought with these weapons (§6.1, §7.1, §7.3); no training of warriors is attested. Shared rule of the mod ([cores.md](cores.md#rank-technologies)). |
| Bowmen at the door | No evidence; compensates the missing tower. |
| Dugout canoe and River landing | No LBK boat find; oak felling and fire-hollowing skills attested (§3.4), fish among wild resources (§5.2, §8). Degraded mode rather than a ban. |
| Disc-mace bearer as status warrior | One broken disc mace head (§6.1); its use as a weapon of a few is a reading. |
| Raider bowman, Raid leader | Arrows and adzes at massacre sites (§7.2); who led raids, and whether there were raids or executions, is disputed (§7.3). |
| Women grain bonus (querns) | Querns ubiquitous (§5.1); who ground the grain is not stated. |
| Bow construction | No bow survives (§7.1, §12); arrowheads and arrow wounds imply it. |
| Thatched roofs | Roof covering not preserved (§3.2). |
| Starting cows | Cattle kept from the start (§5.2); two cows in place of chickens is a choice, not a finding. |
| Pigs kept for slaughter, Cows for milk | Pigs are in the fauna lists (§5.2) and milk fats in the pots (§6.2); that pigs were raised mainly for meat and cows kept mainly for milk is a reading of their roles, not stated in the dossier. |
| Herd limit and growth | One Cow per 5 population and 10 minutes to grow from 150 to 300 food are game values, not findings. |
| Byre as the place where cattle are raised | Follows the reading of the north-west section as a stall (§3.2). |
| All clothing and hair | No garment survives (§4.2); flax, sheep, hide tools attested. |

## 14. Art notes

General look (§4, §12): no clothing survives. Garments of linen or bast and
leather, simple wraps or tunics in natural undyed tones (*hypothesis*); *Spondylus*
beads, pendants and oval buckles, bone ornaments, red ochre in graves (§4.3).
Hair and skin: not documented; people vary within a neutral range (black to light
brown hair, several hair styles and skin tones, *hypothesis*). Tools: hafted adzes with the blade
**transverse** to the handle (§3.4), never axes; flint blades; bows plain.

**Buildings** are modelled for the civilisation by the scripts of
`tools/blender/` (models, scale and scripts: docs/DEVELOPER_GUIDE.md, section
Art). Parts of the models are *hypotheses* that no find shows, chosen to make
each building read from the game's camera: the painted gables and the paint on
hides (motifs taken from the pottery, §6.2), the tall poles with hides and shell
strings at the Founders' yard gate and the Exchange place, the racks of sheaves,
planks and hafts in the yards, the fish rack and net of the River landing, the
bank of ditch spoil behind the palisade, the wings of the Screened gate turned
outwards, the porch of the Great longhouse.

**People** are told apart by garment and colour mass from the game's camera
(*hypotheses*, as all clothing): pale linen and bast tunics for the adze-men,
hide vests on bare arms for the bowmen, skins with the hair on for the
clubmen, bare painted bodies for the raiders, leather and fur for the
champions. Each person draws one of several garments of the class (undyed
linen, bast and nettle tones, a woven band; hides of several colours, spotted
or fur-rimmed), a hair style and colour and the class's options (a pouch, a
brow band, a *Spondylus* or tooth necklace). Ranks: a hide or fleece wrap
over the shoulders (advanced), a long fur wrap open down the front and a fur
cap rimmed with fleece (elite); no cloak is attested, the wraps are a
hypothesis (research §4.2). The
actors and their looks: `tools/build_actors.py`.
**Reusable Woikos models** (`~/Projects/woikos/mod/art/actors/`): unit
actors `units/woikos/lbk/adze_male.xml`,
`adze_female.xml`, `bow_male.xml`, `bow_female.xml`, `unarmed_male.xml`,
`unarmed_female.xml`; props `adze.xml`, `bow.xml`, `quiver_back.xml`, `hoe.xml`,
`knife.xml`. The `axe_*` actors and `axe.xml` prop do **not** fit the LBK (no stone
axe blades, §11). Vanilla fauna: `fauna_cattle_cow`, `fauna_sheep`, `fauna_goat`,
`fauna_pig`, `fauna_dog_*` (look to adjust), `fauna_deer`, `fauna_boar`,
`fauna_wolf`, `fauna_bear_brown`, `fauna_horse` (wild only). No aurochs model
exists; `fauna_cattle_bull` is not one.

| Item | Look | Model |
|---|---|---|
| Founders' longhouse | A full three-section longhouse (about 28 m), gabled thatch, wattle-and-daub walls with the line of clay pits along both sides, NW–SE axis, entrance at the SE gable; beside it a yard with storage pits, oven, woodstack, flint and a small pen that show its dropsite roles | `lbk_longhouses.py` |
| Great longhouse | Over 45 m, three full sections | `lbk_longhouses.py` |
| Longhouse stages | Stage 1: 10–15 m living section; stage 2: + NW section with full wall trench (byre); stage 3: + SE section with heavy double posts (raised loft); 20–35 m long, 5.5–8 m wide (§3.2). While a section is added, its building site grows in three steps: posts in backfilled pits, then rafters and walls (boards in the trench, or wattle), then thatch and daub; the clay comes from the long pits dug beside the walls (§3.2, borrow pits for the daub); the order of the work, the reed bundles and the ladder are *hypotheses* | `lbk_longhouses.py`, `lbk_site.py` |
| Daughter hamlet | A small longhouse of two sections with palisaded yard | `lbk_longhouses.py` |
| Storage pits | Round sealed pits (beehive shape below ground), clay caps, a low shelter, coarse jars | `lbk_yards.py` |
| Carpentry yard | Oak trunks, split planks, wedges, mauls, charred ends; wood only, no stone | `lbk_yards.py` |
| Stone yard | A heap of black flint nodules in their pale cortex, a heap of dark green adze-rock blocks and blanks, querns of sandstone being pecked into shape and finished ones, a tall tripod of poles lifting a quern block on a cord (*hypothesis*), pack frames and baskets of the carriers, a shelter; trampled loam with spalls | `lbk_yards.py` |
| Emmer field | Five looks drawn at random: emmer with strips of peas, lentils and blue-flowered flax; einkorn with peas and a fallow corner; peas and lentils on manured soil, an emmer strip; flax beside einkorn; emmer half reaped with stooks (crops and manuring §5.1, fallow beside the fields §3.1). Barley, rye and spelt (small amounts, §5.1) are left out of the looks; poppy is not confirmed (§5.1). Stumps and brushwood of a newly cleared plot, wattle fences and stone heaps are *hypotheses* | `lbk_field_landing.py` |
| Stock pen | Wattle fence, hurdle gate, thatched shelter, trough; pigs | `lbk_pen_wells.py` |
| Toolmaker's yard | Knapping floor with long blades and cores, grinding slabs for adzes, blanks of dark green amphibolite | `lbk_yards.py` |
| Cemetery | Flat graves (no mounds), a few marker posts, a timber shelter | `lbk_sacred.py` |
| Exchange place | Open ground with racks of flint blades, adze blanks, shell, pots | `lbk_yards.py` |
| Timber-lined well | Square box of oak planks with notched corners, rising above a clay ring, a pole and a bark bucket (§3.4) | `lbk_pen_wells.py` |
| Ditch and palisade | Posts; V-ditch with interrupted causeways and an inner palisade; Screened gate with an offset or crab-claw entrance (§3.5) | `lbk_defences.py` |
| River landing | Bank with a log jetty, dugout under construction (*hypothesis*) | `lbk_field_landing.py` |
| Ritual enclosure | Two rings of connected long pits, feasting hearths, heaps of smashed decorated pottery, grinding stones, animal bones, skull caps (§9.2) | `lbk_sacred.py` |
| Pottery everywhere | Round-bottomed three-quarter-spherical bowls (*Kümpfe*) with incised bands of curved lines, spirals, meanders and later stroke ornament; plain coarse jars (§6.2). Surface colour not documented: earthy brown-grey (*hypothesis*) | props |
| Woman | Linen, bast or nettle dress, some with a hide apron or a band; *Spondylus* beads on some; quern, sickle, light flat adze (§4.4) | `lbk/woman` |
| Adze-man | Pale linen or bast tunic; hafted shoe-last adze (D-section blade) | `lbk/adze_b`, `adze_a`, `adze_e` |
| Bowman | Hide vest on bare arms, hair tied back; plain bow, quiver; elongated triangular points (west) or trapezes (east) | `lbk/bow_b`, `bow_a`, `bow_e` |
| Herd dog | Medium dog | vanilla `fauna_dog_*`, smaller |
| Pack dog | A larger hunting dog, wolf-grey, grizzled or sandy, a broad collar in the owner's colour | the wolfhound skeleton, scale 0.85 (`tools/build_fauna.py`) |
| Clubman | Goat or sheep skin with the hair on, grey-brown; a heavy root-knob club | `lbk/club_b`, `club_a`, `club_e` |
| Flint miner | Bare body and leggings pale with chalk dust, dark leather apron, bag of flint nodules on the back, antler pick | `lbk/miner` |
| Elder | Older man or woman, grey hair, long tunic or dress, hide shawl, *Spondylus* beads, staff | `lbk/elder_male`, `elder_female` |
| Exchange carrier | Linen tunic, pack frame, staff | `lbk/carrier` |
| Veteran adze-bearer | Older man, grey beard, leather tunic, wolf skin, heavy U-section adze, many ornaments | `lbk/champion_adze` |
| Disc-mace bearer | Linen tunic with ochre chevrons and an ochre skirt, brown fur, hair in a knot; drilled serpentinite disc on a haft | `lbk/champion_mace` |
| Raider bowman | Bare and painted with ochre, hair in a tuft; bow | `lbk/champion_bow` |
| Master carpenter | Leather tunic, mantle in the owner's colour; adze, wedges at the belt, maul on the back | `lbk/hero_carpenter` |
| Arm-ring bearer | Long linen tunic, mantle in the owner's colour; *Spondylus* arm rings, pectoral, buckle; light flat adze | `lbk/hero_armring` |
| Raid leader | Bare and painted, mantle in the owner's colour, headband with boar tusks and feathers; bow and adze | `lbk/hero_raid_leader` |
| Dugout canoe | Oak log hollowed by fire, adze marks | new |

## 15. Open questions

1. **Wonder choice.** Herxheim ritual enclosure (chosen), the Deep box well as
   wonder (the culture's most famous carpentry, 1000 m³ dug at Morschenich), or
   the Vráble double-ditch enclosure. The Herxheim theme is grim (dismembered
   bodies); same standard as any culture, but the owner may prefer the well.
2. **Longhouse as dropsite and trainer.** Strong merge of roles; needs testing
   against vanilla-style civilisations (Phase 2 timing, territory coverage).
3. **Herd values.** Milk of 2 food every 5 s, growth over 10 minutes and one
   Cow per 5 population are tuning values; if the herd proves too strong late,
   the limit goes down rather than the milk of a head. In Petra self-play the herd reaches 10–20 %
   of the population and milk 10–20 % of the food by minute 30; a human
   player may push it further.
4. **East or west.** Arrowheads (28a/28b) let the player choose; violence and
   fortification follow the western record (§7.3). Should the civilisation be
   explicitly western (Rhineland)?
5. **Women as soldiers.** Some flat adzes and arrowheads lie in women's graves
   (§4.4, disputed). Should Bowmen or Adze-men have female variants (Woikos has
   `bow_female`, `adze_female`), or should women stay civilian?
6. **Dugout canoe.** Keep the hypothesis (island maps playable) or drop water
   entirely?
7. **Arm-ring bearer's sex.** The sources read do not give it; check the
   Vedrovice publication before modelling the hero.
8. **Querns in the core.** Confirm grinding stones in the Cardial dossier before
   adding them to the common core.
9. **Sheep and goats.** Kept by the culture (§5.2) but not trainable: with
   the Pig as the slaughter animal and the Cow as the kept one, they would
   only be smaller copies. They come back with a role of their own, such as
   a textile resource (wool and goat hair; see the proposals in
   [../DESIGN.md](../DESIGN.md)).
10. **Captives.** The dossier reports a deficit of young women at Talheim and
   Schletz-Asparn, read as possible abduction (§7.2, §7.3). Capturing units
   would need a JavaScript component; left out because the reading is disputed
   and rests on missing bodies, not on finds.

No mechanic of this design needs a change to the C++ engine.

### AI adaptations

Changes needed in the mod's copy of Petra; the civilisation itself is not
shaped to suit the AI.

- **No barracks.** Petra launches early attacks only once it owns a `Barracks`
  or `Range` (`ai/petra/attackManager.js`, `headquarters.js`). The mod's Petra
  counts the Founders' longhouse, Daughter hamlets, the Great longhouse and
  one trainer per eight Longhouses, spreads training over many single queues
  instead of batches, and gives idle Longhouses part of each batch.
- **Longhouse growth.** Petra builds houses by class; it must upgrade
  Longhouses to stages 2 and 3, and use stage-3 Longhouses as food dropsites
  and trainers. A Longhouse that trains cannot start its upgrade, and one
  being upgraded cannot train: the mod's Petra upgrades only idle
  Longhouses and gives no soldier to one it has just ordered to upgrade.
- **Cattle.** Petra must train Cows at the Founders' longhouse and in the
  byres up to the herd limit, never
  slaughter a growing Cow (a full herd replaces its grown Cows by young
  ones), research the herd technologies once the herd is large enough, and
  build a Stock pen for Pigs, which its gatherers slaughter as any domestic
  animal.
- **Flint.** Petra must plant Daughter hamlets beside distant flint (the
  producer settlement aura).
- **Two yards.** Petra builds a dropsite where its gatherers of one resource
  walk too far, choosing among the buildings that take that resource, so the
  Carpentry yard goes by the woods and the Stone yard by the stone and flint
  (`baseManager.js`, `findBestDropsiteLocation`: the resource counts twice,
  every other resource the building takes once). Petra counts only its own
  workers there, not the Flint miners: when the miners find no flint served by
  a dropsite, the mod's Petra plans a Stone yard by the flint of its
  territory.
- **Ditch and palisade.** Petra builds walls rarely; it must build the Phase 3
  ditches and Screened gates from a surplus, accounting for their food cost,
  and put Bowmen on the bank of threatened gates.
- **Herd dog.** Petra scouts and hunts with cavalry; with no cavalry it must
  use the Herd dog for both.
- **Flint miners.** Petra never chooses them as workers; the mod's Petra
  keeps two from population 25, four in Phase 2 and five in Phase 3, and
  sends each to the nearest flint that a dropsite serves, else stone, else
  the nearest flint in its territory (`ai/petra/neolithicUnits.js`).
- **Pack dogs.** Petra does not attack with dogs. The mod's Petra keeps four
  in Phase 2 and six in Phase 3; three idle dogs raid together the nearest
  enemy worker, herd animal or Bowman guarded by at most two soldiers, with
  up to two idle melee soldiers as escort (the dogs hold, they kill), the
  others hunt game around the village, and a hurt dog comes home. A dog
  that Petra's defence enlisted returns to the pack afterwards instead of
  joining the next army.
- **River landing.** On a map that needs no fleet Petra builds no dock; the
  mod's Petra builds a landing by each sea with fish in Phase 2, for the
  fishing canoes.
- **Clubman.** Petra's choice of unit values a soldier by strength for its
  cost and took the cheap Clubman for half its melee army, though against
  soldiers he is worth about half an Adze-man for his cost (damage per
  second against the other civilisations' soldiers, times health, over
  damage taken). The mod's Petra trains a building breaker (a melee citizen
  soldier whose crush damage is more than twice the rest) only while the
  breakers are fewer than two plus an eighth of its citizen soldiers, so
  that the Adze-man stays the main melee soldier.
