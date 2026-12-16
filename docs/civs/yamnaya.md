# Yamnaya

Design of the Yamnaya (Pit-Grave) civilisation, Pontic–Caspian steppe,
c. 3300–2600 BC. Civilisation code `yamn`. Ground: the research dossier
[../research/yamnaya.md](../research/yamnaya.md); references such as "§5" point
to its sections. Format and roles: [README.md](README.md). General rules:
[../DESIGN.md](../DESIGN.md).

Numbers are relative to the named vanilla 0 A.D. 0.28 parent template unless a
cost is natural to state. Every parent named here exists in
`binaries/data/mods/public/simulation/templates/` of the 0.28 source. They are
starting values for a playable version, to be tuned in self-play.

**Reading of the copper criterion.** The Yamnaya metal (smelted copper and
arsenic-bearing copper cast in two-piece moulds, no tin bronze reported) counts
as copper in the sense of DESIGN (§2, §11). Copper is not a resource: it
appears as technologies and as a few elite units. Arsenical copper is one late
technology that depends on exchange with the Caucasus, because the dossier puts
most of it in imports and in the western zone (§2, §5).

## 1. Identity

The Yamnaya play as **wagon herders without a town and without a field**. Their
food is a herd standing on the map: cattle and horses fatten as they live and
give milk wherever they graze, sheep are slaughtered for quick meat, and Stock
pens are food dropsites. The herd is limited by the number of people who tend
it, one head per 2.5 population, so it grows with the community and stays out
in the open, where a raider can take it. Ox wagons are slow mobile dropsites
for every resource, and with painted mat tilts they become dwellings, so part
of the population moves with the herds. A Wagon camp on the summer pastures
fattens the herds faster, at the price of driving them away from the valley.
The few fixed buildings are light (reed mats, hides, timber) and fall quickly;
the one solid place, a stone-walled hill camp like Mikhailovka III, comes only
at the height of the culture. The monument of the Yamnaya is the burial mound:
kurgans hold territory, heal, and anchor the landscape, and a great kurgan is
the wonder.

The army is built around **archers** (flint arrowheads are the commonest weapon
in the graves) and **axe-hammer warriors** with drilled stone axe-hammers, with
dart throwers and herding dogs for the fast roles cavalry fills elsewhere.
Copper arrives in the second phase as daggers, sleeved axes and maces for a
small elite.

- **Strengths:** a food economy that needs few workers once the herd is grown;
  mobile dropsites and mobile housing (fast expansion to any resource); strong
  ranged infantry; robust citizens (+health); cheap, quick buildings; kurgans
  that keep territory when cut off.
- **Weaknesses:** a slow start (a cow repays its price in milk only after
  about twelve minutes, so the first minutes run on sheep, game and berries);
  food on the hoof that raiders kill or take; buildings with low hit points
  and no defence tower; one late, plain earthwork as the only wall; little
  body armour (two hide technologies, no shields); wagons are soft targets
  whose loss costs a dropsite and population room; copper elites are expensive
  and late; no boats.

## 2. Phases

The phases are the growth of a Yamnaya community within the window, following
the Mikhailovka sequence and the spread of the late horizon (§1, §3).

| Phase | Name | Content | Basis |
|---|---|---|---|
| 1 | **Valley camp** | Early Yamnaya (c. 3300–3000 BC): a river-valley camp of pit-houses and mat tents, herds of cattle and sheep, ox wagons, flint bows and axe-hammers, the first small kurgans. | §1, §3 (Mikhailovka II, Repin), §5, §8 |
| 2 | **Seasonal round** | Herders move between valley and plateau pastures; wagon camps, horses kept, copper smelting and casting, exchange with the Caucasus, larger kurgans with stone circles. | §5 (Shishlina's cycle), §6, §8, §9 |
| 3 | **Central place** | Late Yamnaya (3000–2600 BC): stone-walled hill camp (Mikhailovka III), stone foundations, rich chiefs' graves (Utyevka, Kutuluk), mare's milk, arsenical copper, great kurgans. | §1, §3, §4, §6, §7, §10 |

Phase costs (vanilla `phase_town` 500 food 500 wood; `phase_city` 750 stone
750 flint), shifted toward food because the culture is rich in herds and poor
in timber:

- **Seasonal round**: 500 food, 350 wood; requires five Village structures as
  in vanilla (tents, pit-houses, pens, the Feasting ground, the Smith's hearth
  and kurgans count; wagons do not). Food stays at vanilla's 500 because every
  Herder and every Sheep is already paid in food.
- **Central place**: 300 food, 400 stone, 400 flint; requires one Wagon camp
  and two Kurgans. With the Wagon camp (250) and the two Kurgans (700) the bill
  is 2,050 resources, about Linear Pottery's phase 3 (research and mandatory
  buildings), instead of 2,650.

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Valley camp (civic centre) | 1 | |
| Herder | 4 | the support worker (men and women) |
| Archer | 2 | |
| Axe-hammer warrior | 2 | |
| Ox wagon | 1 | mobile dropsite, as the vanilla Germans start with one |
| Herd dog | 1 | the scout, in place of vanilla's starting cavalry |
| Sheep | 3 | a starting flock, in place of the chickens |

## 4. Buildings

"HP" is hit points. "Pop" is population cap.

| Building | Role, vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Valley camp** | Centre; `template_structure_civic_civil_centre` | 1 | Herder, Archer, Axe-hammer warrior, Staff herder, Ox wagon, Shelter wagon (phase 2); phases, wagon, foraging, ditch and hide techs | Cost 250 wood, 150 stone, 100 flint (vanilla 300/300/250 flint as `metal`); HP −25 %; arrows as vanilla. Class `ValleyCamp`. A camp of tents and pit-houses round a hearth, on a river terrace | §3 (Mikhailovka, Repin, Generalka 2) |
| **Wagon camp** | Secondary centre; `template_structure_civic_civil_centre_military_colony` | 2 | Herder, Archer, Staff herder, Ox wagon, Shelter wagon | Cost 100 food, 100 wood, 50 stone (vanilla 200/200/150 flint): half a Valley camp, which would otherwise be the better second centre (radius, health, arrows, every unit); HP −30 %. Built in own territory only (the parent also allows neutral), at least 120 m from any centre as the parent, so it extends an existing territory rather than founding one apart; territory radius 90 m (parent 75 m) to reach the summer pastures from the valley's edge, raised by the phase technologies as every centre's (112 m in phase 2, 141 m in phase 3); 20 population, as the parent. Class `WagonCamp`. Aura *Summer pasture* (60 m, not stacking): Cattle and Horses fatten 50 % faster. Each Wagon camp allows 6 more Horses. The summer camp on the plateau | §4 (winter/summer kurgan groups), §5 (plateau pastures 15–50 km from the valley, used in a "localized" cycle) |
| **Mat tent** | Housing; `template_structure_civic_house` | 1 | — | Pop 5 (as parent); cost 40 wood, 25 food (hides) instead of 75 wood; build time −40 %; HP −50 % | §3 (portable houses, reed-mat lining: hypothesis on shape) |
| **Pit-house** | Housing; `template_structure_civic_house_big` | 1 | — | Pop 10 (as parent); cost 120 wood; HP +10 % (sunken, earth-banked); at most 120 m from a Valley camp (it is a valley house, not a wagon camp one) | §3 (Mikhailovka II pit-houses) |
| **Stock pen** | Livestock **and food dropsite**; `template_structure_resource_corral` + `DropsiteFood` | 1 | Sheep, Cattle, Horse (after *Horse keeping*), Herd dog, Pack dog (phase 2), Mounted herder (phase 3, *Horse keeping*); herd and dairy techs, *Hide sacks* | Cost 100 wood; HP −20 %; takes 6 animals in as shelter from a raid, which gives nothing (no corral trickle); no build limit. No pigs | §5 (herds, dairy), §11 (no pig in the dossier) |
| **Feasting ground** | Military training; `template_structure_military_barracks` | 1 | Archer, Axe-hammer warrior, Staff herder, Dart thrower (phase 2); feasting, hunting, arrowhead and rank techs | An open-air ground with hearths, spits and a heap of cattle bones; cost 150 wood, 100 food (vanilla 200 wood 100 stone); HP −40 %; garrison 5 | §2, §3 (feasting reading of the Mikhailovka bone deposit, Anthony); the structure is a hypothesis |
| **Smith's hearth** | Craft; `template_structure_military_forge` | 1 | Weapon and copper techs; wood, flint and stone gathering techs | Cost 150 wood, 50 stone; HP −25 %; class `Village` instead of the parent's `Town`. Knapping floor in phase 1; crucible, bivalve moulds, anvil stones from phase 2 | §5 (Kargaly), §6 (smiths' kits, moulds, flint inventory), §7 |
| **Exchange ground** | Exchange; `template_structure_economic_market` | 2 | Trade wagon; barter; exchange techs, Porphyrite maces | Cost 200 wood, 100 food; HP −30 %. A meeting place at a river crossing | §3 (crossings of the Dnieper and Don), §5 (Caucasus contacts, Usatovo silver); site form hypothesis |
| **Kurgan** | Worship; `template_structure_civic_temple` | 1 | Ritual elder; burial and ancestor techs | Cost 150 food (funeral feast), 100 wood (grave roof), 100 stone (vanilla 300 stone); build time +20 % (earth moving). **Rooted territory** (`TerritoryInfluence/Root`); heals garrisoned units as a temple; vision +25 %. Cannot be captured, only destroyed. Class `Village` instead of `Town`, class `Kurgan`. Limit 2, +1 per Valley camp, +1 per Wagon camp | §9 (kurgans, ochre, cromlechs), §13 |
| **Carved stela** | Aura monument; `template_structure` (as the vanilla Germanic totem) | 2 (tech) | — | Limit 5 (category `Monument`); cost 100 stone, 50 food; at most 30 m from a Kurgan; aura 40 m, not stacking: soldiers +1 capture attack and +10 % melee attack | §9 (stelae, set up before reuse as grave covers); attribution to Yamnaya alone not secure (§9, §13 hypothesis) |
| **Ditch and bank**, **Causeway** | Defence; the plain ditch of the cores ([cores.md](cores.md)) | 2 (tech) | — | A bank behind a ditch, never palisaded; the Causeway is its opening; plain ends, no tower | §3 (ditches at Mikhailovka and Samsonovka) |
| **Walled central place** | Elite; `template_structure_military_fortress` | 3 | Champions, heroes; chief and stone techs | **Limit 1.** Stone-founded buildings inside a dry-stone wall on a hill shelf, the wall part of the model; HP −15 %; arrows as parent; territory root. Cost 200 wood, 500 stone, 100 food | §3 (Mikhailovka III, "central place"), §13 trait 6 |
| **Great kurgan** | Monument; `template_structure_wonder` | 3 | — | A class 1 kurgan (≥50 m, up to 110 m) with ditch, stone circle and a wagon grave at its centre. Cost 1500 food, 500 wood, 1200 stone, 300 flint (vanilla 1000 wood, 1500 stone, 1000 flint) | §9 (class 1 kurgans, Utyevka 110 m, Zunda-Tolga) |

13 buildings (the ditch set counted as one, the two houses as two).

**Materials** (values and fire: [cores.md](cores.md#materials-and-fire)).
The Mat tents, the Valley and Wagon camps, the Feasting ground and the
Exchange ground are reed mats and hides, which burn fast; the Pit-house,
sunken under sods, is clay and burns much less; the Stock pen is timber;
the kurgans, the Ditch and bank and the Smith's hearth are earth; the
Walled central place and the stela are stone, which no fire takes.

Roles merged: the stock pen is both livestock and food dropsite; the ox wagon
is a mobile dropsite for every resource and, after a technology, a dwelling.
Roles absent: wood, stone and flint dropsite as a building (the wagon and the
camps fill it), field, tower, dock (section 10).

## 5. Units

| Unit | Role, vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Herder** | Support worker; `template_unit_support_civilian` (men and women) | flint knife | 1 | Valley camp, Wagon camp, Ox wagon (after *Wagon households*) | Meat gather ×1.25; other rates as parent. +10 % health (civ bonus) | §5; §12 (division of labour unknown, so both sexes do the same work) |
| **Ox wagon** | Mobile dropsite; `template_unit_support_wagon` | — | 1 | Valley camp, Wagon camp | Four solid plank wheels; cost 75 food (the ox team), 60 wood (vanilla Germans 25 food 50 wood); 1 pop; walk speed 4.5 (parent 5.0, already the slowest unit); HP as parent. Dropsite for every resource. *Painted mat tilts* turns every Ox wagon into a Tilt wagon: +5 pop | §6, §8 (wagons; oxen are a hypothesis) |
| **Trade wagon** | Trader; the draught trader of the cores (`template_core_trader_draught`, from `template_unit_support_trader`) | — | 2 | Exchange ground | Cost 100 food, 80 wood (vanilla's flint paid in wagon wood); speed −20 %, gain per trip +25 %, HP 150 (+50 %). Carries hides, metal and ornaments | §5 (exchange), §8; trade by wagon is a hypothesis |
| **Archer** | Ranged soldier; the bowman of the cores (`template_core_infantry_bowman`) | self bow, triangular concave-based flint arrowheads | 1 | Valley camp, Wagon camp, Feasting ground | The main soldier. As the core: strong arrows, no melee, hunts. | §7 (97 arrowheads in North Pontic graves), §11 (bow present, bows not preserved) |
| **Axe-hammer warrior** | Melee soldier; the axe-man of the cores (`template_core_infantry_axe`) | drilled stone axe-hammer or ground flint axe-adze | 1 | Valley camp, Feasting ground | As the core: fells trees and builds the Ditch and bank, no other work. | §6, §7 (axe-hammers read as weapons) |
| **Dart thrower** | Skirmisher citizen-soldier; the dart thrower of the cores (`template_core_infantry_dart`, from `template_unit_infantry_ranged_javelineer`) | hand-thrown darts with large flint bifacial heads | 2 | Feasting ground | As the core: 50 food, 40 wood, 15 flint; fast, short range, no melee; hunts. | §7 (24 dart heads among the large bifaces); throwing by hand is a hypothesis |
| **Staff herder** | Club soldier; the club soldier of the cores (`template_core_infantry_club`) | herder's crook | 1 | Valley camp, Wagon camp, Feasting ground | As the core: every work badly, builds everything at half rate, 35 food, 25 wood, 6 s; the unit to rebuild with. | §4 (shepherd's crooks on the stelae, whose attribution is not secure, §9); the crook as a weapon is a *hypothesis* |
| **Herd dog** | Scout and herd guard; the herd dog of the cores (`template_core_herd_dog`) | bite | 1 | Stock pen | As the core: health 80, a bite that holds; goes for dogs first.
| **Pack dog** | Hunting and raiding dog; the pack dog of the cores (`template_core_pack_dog`, from `template_unit_dog`) | bite | 2 | Stock pen | As the core: 50 food, health 40, fast, a bite that holds; at most 12. Raids workers and archers, holds game for the hunters. | §5 (dogs among the sacrificed animals, 5 %); hunting and raiding use *hypothesis* |
| **Shelter wagon** | Mobile defence point; `template_unit_support_wagon` with `BuildingAI` and `GarrisonHolder`, as vanilla's siege tower | arrows of its garrison | 2 | Valley camp, Wagon camp | Takes up to 5 infantry in and shoots one arrow per garrisoned Archer (none empty), range 60; cost 100 food, 100 wood, 1 population; health 400, pierce resistance 20 (the hides), hack 3, crush 2: axes and maces break it; walk speed 4.5, as the Ox wagon; not a dropsite. Stands by the herds and the camps in place of a tower | §6, §8 (heavy wagons on solid wheels), §3 (a life spent in wagons, after Anthony); a wagon as shelter in a fight is a *hypothesis* (the later *Wagenburg* is only an analogy) |
| **Mounted herder** | Scout and herd guardian; `template_unit_cavalry` without attack | herder's crook | 3, *Horse keeping* | Stock pen | Unarmed: no attack, no capture, no gathering; aura: own domestic animals within 30 m +30 % walk speed, so that a herd outruns a raid; cost 120 food, 40 wood; health 120, the horse's speed, vision 90; at most 3 at a time; class `Runner` | §8, §11: riding is **debated** (skeletal markers of riding on five individuals of 3021–2501 BC, disputed by other studies; little military use even for its defenders); kept, horses drawn and eaten (§5, §8) |
| **Ritual elder** | Healer; the healer of the cores (`template_unit_support_healer`: 100 food, 20 stone, heal rate −10 %) | — | 1 | Kurgan | Men and women; red ochre (the stone of the cost) | §9 (ritual, ochre); the healer role is a hypothesis |
| **Mace-bearer** | Champion; the champion mace-bearer of the cores (`template_core_champion_mace`) | copper club or porphyrite mace | 3 | Walled central place | Health and attack +10 % (the strongest champions); cost 80 food, 60 wood, 40 stone, 40 flint. | §7 (Kutuluk copper club, 48.7 cm; Kalmyk porphyrite maces) |
| **Copper-axe warrior** | Champion; the champion axe-man of the cores (`template_core_champion_axe`) | sleeved copper axe and tanged copper dagger | 3 | Walled central place | Health and attack +10 %; cost as the core (80 food, 60 wood, 40 stone, 40 flint). | §6, §7 (sleeved axes, tanged daggers; Utyevka grave set) |
| **Dagger bearer** | Champion; the champion dagger-man of the cores (`template_core_champion_dagger`) | tanged copper dagger | 3 | Walled central place | Health and attack +10 %; fast and lightly protected (walk speed 12.5, resistance 1): goes for archers and workers first and reaches them before they step back; cost as the other champions. | §6, §7 (tanged copper daggers, 24 flint knife-daggers); fighting with the dagger as a main weapon is a *hypothesis* |
| **Cattle** | Kept animal; the cow of the cores (`gaia/fauna_cattle_cow_trainable`) | — | **1** (vanilla: phase 3) | Stock pen | Cost 150 food, born carrying 150 food and fattening to 300 (2 food per 8 s, 10 min); milk 2.5 food per 5 s wherever it stands (the mod's core gives 2: without fields, the herders' cattle are the better milkers, and their herd is twice as large for the population, one head per 2.5); the carcass rots while nobody butchers it (after a minute, 5 food a second); counts in the herd limit | §5 (cattle 60–66 % of bones at Mikhailovka; milk proteins) |
| **Horse** | Kept animal; `gaia/fauna_horse_trainable` | — | 2 (tech) | Stock pen | Cost 100 food, 50 s; born carrying 100, fattening to 200 at the cattle's rate; walk speed 5.0 (cattle 2.5); no milk before *Mare's milk*. A limit of its own beside the cattle herd: 6, +6 per Wagon camp, so that horses add to the herd instead of taking the places of cows (which give milk from phase 1 and carry 300). The herd that keeps up with the wagons to the summer pastures and escapes a raid | §5, §8 (horses kept, eaten, milked) |
| **Sheep** | Slaughter animal; `gaia/fauna_sheep_trainable` | — | 1 | Stock pen | Cost 50 food, 20 s, 150 meat at once; no fattening, no milk; sheep and goat looks of one animal. The staple of a people without fields: at three times its price a Herder keeps two thirds of what it butchers (0.83 food/s; the farmers' Pig returns 2.5 times its price as a side dish), and at 20 s a Stock pen makes 7.5 food/s gross and feeds six Herders |  §5 (sheep/goat 32 % of bones, 65 % of grave sacrifices) |
| **Heroes** (4) | section 8 | | 3 | Walled central place | | §10 |

14 trained human or working units, 3 animals, 4 heroes.

**The herd.** Cattle are limited to one head per 2.5 population, at least 4
(one head per 2 with *Great herds*); Horses to 6, plus 6 per Wagon camp. A limit that falls
below the herd kills nothing; it only stops new animals. Herders slaughter a
kept animal on an explicit order only: having butchered one, they do not walk
on to the next live Cow or Horse (they do walk on from Sheep to Sheep).

No elite archer: it would be a hypothesis too (§7) and repeat the Archer;
three champions keep the list short, and the Dagger bearer gives the army a
profile it has nowhere else.

**Siege.** No siege engine. Every soldier sets fire to buildings, and axes
cut palisades ([cores.md](cores.md#materials-and-fire)); capture works as in
vanilla.

## 6. Technologies

Each technology starts from what can change a game ([DESIGN](../DESIGN.md),
"Technologies"); its name comes from the dossier. "Ph" is the phase.

**Gathering.** One line per resource, a tier per phase, each tier requiring
the one before. The Yamnaya gather no grain: their food lines are meat
(Herders butchering the herd, soldiers hunting), milk (the herd's own
income, without workers) and the herd itself. Wood and stone have three
tiers; flint two, since the late weapons are copper and the dossier shows no
later flint work. A tier is priced to repay itself in 3 to 5 minutes with the
gatherers Petra has on that resource in that phase (two 30-minute games;
Phase 1: 11 on meat, 12 on wood, 5 on stone, 2 on flint, 4 on fruit; Phase 2:
17 on meat, 12 on wood, 10 on stone, 8 on flint, about 30 head of Cattle),
the meat ones a little faster, so that a Yamnaya player buys his food first.
Payback is the price over the extra income, each gatherer's income being
C / (C / rate + 2 d / v) (capacity C 10, walk speed v 9 m/s, d the walk to the
dropsite: 8 m for a Sheep at its pen, 20 to 30 m for trees and mines with
wagons).

| Line | Phase 1 | Phase 2 | Phase 3 |
|---|---|---|---|
| Meat | *Hunting on the steppe* | *Large flint bifaces* | — (milk and the herd) |
| Milk | *Milking* | *Soured milk and cheese* | *Mare's milk* |
| Herd | *Stockbreeding* | *Horse keeping* | *Great herds* |
| Wood | *Ground flint axe-adzes* | *Drawknives and spokeshaves* | *Sleeved copper axes* |
| Stone | *Kargaly ore* | *Cromlechs and ditches* | *Stone foundations* |
| Flint | *Bifacial knapping* | *Hammerstones and drills* | — |

**Soldiers.** Rank technologies at the Feasting ground; weapon technologies
per weapon at the Smith's hearth (the arrowheads beside the archers' ranks);
the two hide technologies for every soldier at the Valley camp. A weapon
technology's worth is the army it adds: +20 % damage is worth √1.2 ≈ 1.095
times the units it upgrades (DESIGN's first-order fight value), so it repays
its price once about ten times the price in that soldier is in the field.

### Valley camp

| Technology | Ph | Cost | Effect | Worth | Basis |
|---|---|---|---|---|---|
| Seasonal round | 1→2 | 500 food, 350 wood | Phase 2 (vanilla phase effects) | | §5 |
| Central place | 2→3 | 300 food, 400 stone, 400 flint | Phase 3 (vanilla phase effects) | | §3 |
| Goosefoot and amaranth | 1 | 100 food, 50 wood | Herders +30 % fruit gather rate | 4 on berries: +0.63 food/s, 4.0 min | §5 (Anthony proposes wild goosefoot and amaranth were eaten) |
| Doweled plank wheels | 1 | 100 food, 100 wood | Ox wagons −25 % training time, +20 % health | | §6 (two- or three-plank doweled wheels) |
| Painted mat tilts | 1 | 150 food, 150 wood | Ox wagons become Tilt wagons, +5 population (pattern: vanilla `wagon_trains`) | | §6 (painted reed mats as wagon tilts), §8 |
| Ox teams | 2 | 300 food, 150 wood | Ox wagons and Trade wagons +15 % walk speed | | §8 (oxen inferred, hypothesis) |
| Wagon households | 2 | 300 food, 200 wood | Tilt wagons train Herders | | §8 (Anthony: eastern Yamnaya "spent much of their lives in wagons") |
| Fortification ditches | 2 | 200 food, 100 wood | Unlocks the Ditch and bank | | §3 |
| Hide garments | 1 | 200 food, 50 wood | Soldiers, champions and heroes +1 hack and +1 pierce resistance | an arrow does 10 % less: about +5 % army | §4 (hides; clothing not preserved, hypothesis) |
| Layered hides and furs | 2 | 400 food, 100 wood | The same again (requires *Hide garments*, whose place it takes in the panel). **No third level** | as above | §4 (hypothesis) |

Hides are worked in the camp, by the households that wear them, and every
warrior wears them: clothing is not a weapon's line.

### Stock pen

| Technology | Ph | Cost | Effect | Worth | Basis |
|---|---|---|---|---|---|
| Milking | 1 | 200 food, 100 wood | Cattle +0.5 milk (2.5 → 3 food per 5 s): the first dairy technology of every civilisation of the mod, here in Phase 1 | +0.1 food/s a head: 5.0 min with 10 head, 3.3 with 15 | §5 (milk proteins in 15 of 16 EBA individuals) |
| Soured milk and cheese | 2 | 450 food, 200 wood | Cattle +20 % milk (3.5 food per 5 s with *Milking*: 0.7 food/s a head, the farmers' best 0.5); requires *Milking*, whose place it takes | +0.1 food/s a head: 3.6 min with 30 head | §5 (processed products likely because lactase persistence was rare) |
| Mare's milk | 3 | 600 food, 200 wood | Horses give milk, 1.5 food per 5 s; requires *Soured milk and cheese*, whose place it takes, and *Horse keeping* | +0.3 food/s a Horse: 3.7 min with 12 | §5 (horse milk proteins, Krivyanskiy 9) |
| Stockbreeding | 1 | 100 food | Animals −25 % training time (vanilla `gather_animals_stockbreeding`): a pen raises a Sheep every 15 s instead of 20 | a pen's 7.5 food/s of Sheep becomes 10 | §5 |
| Herding dogs | 1 | 100 food, 50 wood | Domestic animals within 20 m of a Herd dog +25 % walk speed; Herd dogs +2 hack resistance | | §5 (dogs); herding use hypothesis |
| Hide sacks | 1 | 150 food, 100 wood | Workers +5 capacity for every resource (pattern: `gather_wicker_baskets`) | 11 butchering, 12 on wood, 5 on stone: +1.4/s, 3 min | §4 (hides from the herds); sacks hypothesis |
| Horse keeping | 2 | 300 food, 150 wood | Horses trainable at the pen | | §5, §8 |
| Great herds | 3 | 600 food, 300 wood | Herd limit one head per 2 population (from 2.5) | at 150 population, 15 more head: +10 food/s of milk once bought | §3 (≥1627 cattle at Mikhailovka) |

### Feasting ground

| Technology | Ph | Cost | Effect | Worth | Basis |
|---|---|---|---|---|---|
| Hunting on the steppe | 1 | 200 food, 150 wood | Meat gather rate +20 %: Herders butchering the herd, soldiers hunting | 11 butchering Sheep: +1.8 food/s, 3.3 min (hunters add a little) | §5 (hunting a complementary source, Kaiser; meat from the herds) |
| Chiefs' feasts | 2 | 400 food | Faster batch training at the Feasting ground (vanilla `barracks_batch_training`: batch time exponent −0.1) | | §2, §3 (Anthony's sponsored feasts) |
| Feasts for outside guests | 3 | 400 food, 200 wood | Basic soldiers −20 % training time | | §3 (bone deposit read as feasting for guests; feasts drew followers, Anthony) |
| Concave-based arrowheads | 1 | 150 food, 75 flint | Archers +20 % pierce attack | repays with about 24 Archers | §6, §7 |
| Tanged arrowheads | 2 | 300 food, 150 flint | Archers +20 % pierce attack (requires *Concave-based arrowheads*, whose place it takes) | about 45 Archers | §7 (tanged variants) |
| Arrowmakers' kits | 2 | 600 food, 400 flint | Archers trained at the Advanced rank | | §7 (arrowmakers' manufacture kits in graves) |
| Chiefs' archers | 3 | 1000 food, 600 flint | Archers trained at the Elite rank (replaces the above) | | §2 (chiefs who sponsored feasts, Anthony); a following of archers is a *hypothesis* |
| Feasting contests | 2 | 600 food, 400 stone | Axe-hammer warriors trained at the Advanced rank | | §2, §3 (Anthony's feasts); contests are a *hypothesis* |
| Men of forty | 3 | 1000 food, 600 stone | Axe-hammer warriors trained at the Elite rank (replaces the above) | | §7 (axe-hammers and axe-adzes with men aged 40–50, read as weapons) |
| Plateau pastures | 2 | 400 food, 300 wood | Staff herders trained at the Advanced rank | | §5 (summer pastures 15–50 km from the valley) |
| Crooks on the stelae | 3 | 700 food, 400 wood | Staff herders trained at the Elite rank (replaces the above) | | §4, §9 (crooks on the stelae; attribution not secure) |
| Grave dart heads | 2 | 600 food, 400 flint | Dart throwers trained at the Advanced rank | | §7 (24 dart heads among the large bifaces in graves) |
| Youth bands | 3 | 1000 food, 600 flint | Dart throwers trained at the Elite rank (replaces the above) | | §7: bands of young warriors (Kristiansen and colleagues), against which Furholt finds no remarkable trauma: **debated** |

The last eight are the rank technologies of every civilisation of the mod
(prices, rank effects and mechanism: [cores.md](cores.md#rank-technologies)),
one chain per basic soldier, at the ground where the soldiers are made.

### Smith's hearth

| Technology | Ph | Cost | Effect | Worth | Basis |
|---|---|---|---|---|---|
| Ground flint axe-adzes | 1 | 150 food, 100 wood | Wood gather rate +25 % | 12 on wood: +1.15 wood/s, 3.6 min | §6 (ground flint axe-adzes) |
| Drawknives and spokeshaves | 2 | 150 food, 150 wood | Wood gather rate +25 % (requires *Ground flint axe-adzes*, whose place it takes) | 12 on wood: +1.1/s, 4.5 min | §6 (drawknives, spokeshaves) |
| Sleeved copper axes | 3 | 250 food, 150 stone | Wood gather rate +25 %; Copper-axe warriors +15 % hack attack (requires *Drawknives and spokeshaves*, whose place it takes, and *Smelting and bivalve moulds*) | 15 on wood: +1.2/s, 5.4 min from the wood alone | §6, §7 |
| Kargaly ore | 1 | 50 food, 50 wood | Stone gather rate +25 % | 5 on stone: +0.32/s, 5.2 min | §5 (Kargaly, a Yamnaya mining pit with Yamnaya-era dates; ore mortars and crushing hammers) |
| Bifacial knapping | 1 | 100 food, 50 wood | Flint gather rate +25 % | 8 on flint (Phase 2): +0.47/s, 5.3 min; in Phase 1 few gather flint | §6, §7 (large bifaces) |
| Hammerstones and drills | 2 | 100 food, 50 wood | Flint gather rate +25 % (requires *Bifacial knapping*, whose place it takes) | 8 on flint: +0.54/s, 4.6 min | §6 (hammerstones, drills, piercers) |
| Large flint bifaces | 2 | 400 food, 150 flint | Meat gather rate +20 % (knife-daggers); Dart throwers +20 % pierce attack (dart heads); requires *Hunting on the steppe* | 17 butchering: +3.0 food/s, 3.0 min | §7 (24 knife-daggers and 24 dart heads among the large bifaces) |
| Drilled axe-hammers | 1 | 150 food, 75 stone | Axe-hammer warriors +20 % hack attack | about 22 Axe-hammer warriors | §6, §7 |
| Smelting and bivalve moulds | 2 | 300 food, 300 wood | Required by every copper technology; Smith's hearth −15 % research time | | §6 (moulds, crucible, slag), §5 (Kargaly) |
| Copper awls and chisels | 2 | 250 food, 250 wood | Workers +15 % build rate | | §6 (awls, chisels) |
| Tanged copper daggers | 2 | 300 food, 150 stone | Axe-hammer warriors +1 hack attack (a copper dagger at the belt, 7 → 8); Dagger bearers +15 % hack attack | | §6, §7 |
| Arsenical copper | 3 | 600 food, 400 stone | Champions +10 % attack and +1 hack resistance; Axe-hammer warriors +1 hack attack (requires *Caucasian exchange*) | | §2, §5, §11 (arsenical metal imported from the North Caucasus) |

The Smith's hearth keeps the flint, stone and copper work and the weapons
but the arrowheads, which went to the Feasting ground beside the archers'
rank technologies; the hides went to the Valley camp, the Porphyrite maces,
made of a stone the Caucasian exchange brings, to the Exchange ground. A
building's panel shows ten buttons (a technology that replaces another
shares its button; `tools/check_assets.py` checks it).

### Kurgan

| Technology | Ph | Cost | Effect | Worth | Basis |
|---|---|---|---|---|---|
| Red ochre | 1 | 150 food, 50 stone | Ritual elders +20 % heal rate; Kurgans heal garrisoned units +1 health per second | | §4, §9 |
| Reused ancestral mounds | 2 | 250 food, 100 wood | Kurgans −30 % build time | | §9 (Revova 3, reuse of Eneolithic mounds) |
| Cromlechs and ditches | 2 | 150 food, 50 wood | Stone gather rate +25 % (requires *Kargaly ore*) | 10 on stone: +0.67/s, 5.0 min | §9 (ditches, stone circles and retaining walls round the mounds: stone dug and moved by the hundred) |
| Carved stelae | 2 | 200 food, 200 stone | Unlocks the Carved stela | | §9 (attribution caution) |
| Plateau kurgans | 2 | 250 food, 150 stone | Kurgans +25 % territory radius and +30 % vision | | §3, §4 (summer kurgan groups on the plateaus) |
| Ancestor cult | 3 | 500 food, 300 stone | Units within 30 m of a Kurgan +10 % attack | | §9 (Anthony's hypothesis) |

### Exchange ground

| Technology | Ph | Cost | Effect | Basis |
|---|---|---|---|---|
| Caucasian exchange | 2 | 300 food, 200 wood | Trade gain +15 %; required by *Porphyrite maces* and *Arsenical copper* | §5 (Maikop/Novosvobodnaya contact, imports) |
| Silver hair rings | 3 | 400 food, 200 flint | Barter fees −10 % (buy prices −5 %, sell prices +5 %) | §4, §5 (silver rings in 42 graves, same silver as Usatovo) |
| Wagon convoys | 3 | 400 food, 300 wood | Trade wagons +25 % health and +10 % walk speed | §8; hypothesis on use |
| Porphyrite maces | 3 | 300 food, 200 stone | Mace-bearers +20 % crush attack (requires *Caucasian exchange*) | §5, §7 (Caucasian porphyrite, Kalmykia) |

### Walled central place

| Technology | Ph | Cost | Effect | Worth | Basis |
|---|---|---|---|---|---|
| Stone foundations | 3 | 150 food, 100 wood | Stone gather rate +25 % (requires *Cromlechs and ditches*) | 12 on stone: +0.83/s, 5.0 min | §3 (stone foundations and dry-stone walls 2.5 m high at Mikhailovka III) |
| Chiefs' retinues | 3 | 500 food, 200 flint | Champions −15 % training time | | §2 (ranked society, chiefs); retinue hypothesis |

**Total: 55 technologies** (10 + 8 + 13 + 12 + 6 + 4 + 2, the two phase
technologies included).

Vanilla technologies deliberately left out: every farming technology (no
field, §5, §11), the third armour level, every ship and siege technology,
towers, stone walls. Left out by the direction on technologies: discounts on
a unit's cost, and health of ordinary buildings.

## 7. Civilisation bonuses

| Bonus | Effect | Trait | Damping |
|---|---|---|---|
| **Herders, not farmers** | No field; Cattle from phase 1; a herd limit of one head of cattle per 2.5 population, horses beside it (6, +6 per Wagon camp); Sheep as the slaughter animal; Stock pens are food dropsites | §5, §13 trait 3 | Animals cost food and time and repay slowly (a Cow's milk repays it in 750 s); the herd stands in the open and dies or is taken in a raid; the limit follows the population, so a lost battle stops the herd's growth |
| **Wagon dwellers** | The Ox wagon is the only dropsite outside the camps and the Stock pen; with *Painted mat tilts* each one houses 5 | §8, §13 trait 1 | Wagons are slow, soft to crush damage, cost food and wood per 5 pop at twice the price of a tent; a lost wagon removes its pop room |
| **Tall and robust** | Herders and basic soldiers +10 % health | §4 (Volga Yamnaya "very tall and robust"; stature figure unverified) | Offsets the lack of shields and of the third armour level |
| **Ancestors' mounds** | Kurgans root their own territory (they keep it when cut off from a camp) and heal garrisoned units | §9, §13 trait 2 | Kurgans are limited by camps, can only be built in own territory, and can be destroyed |

**Expected economy, per food worker** (nominal, before walking; to measure in
self-play): a vanilla or Linear Pottery farmer without technology makes 0.50
food/s; a Herder on Sheep (50 food → 150 meat, meat ×1.25) 0.83, 1.0 after
*Hunting on the steppe*, 1.2 after *Large flint bifaces*; a Stock pen makes a Sheep every 20 s (7.5 food/s
gross) and feeds six Herders; a Herder on a grown Cow (150 → 300) 0.63 from meat
plus 300 food of milk given while it grew; milk itself takes no worker, 0.5
food/s per Cow (0.7 with both dairy technologies). At 100 population the
limit is 40 head: 20 food/s of milk (28 with technologies) for 6,000 food of
animals on the map, 12,000 once grown.
Targets: food income per food worker at minute 10 within 15 % of Linear
Pottery's, and no more than half of the food from milk at minute 20.

## 8. Heroes

Archetypes taken from burials, named by place, never by an invented personal
name. One hero at a time, as in vanilla.

| Hero | Parent | Who | Effect |
|---|---|---|---|
| **The Mace-bearer of Kutuluk** | `template_unit_hero_infantry_maceman` | The man of Kutuluk I, kurgan 4 (Samara), buried with a 48.7 cm, 750 g copper club on his left arm, 2900–2700 BC (§7, §10) | Aura 30 m: soldiers +15 % melee attack; his own crush +25 % against structures |
| **The Chief of Utyevka** | `template_unit_hero_infantry_axeman` | The man under the 110 m Utyevka I kurgan, with gold rings, tanged dagger, flat and sleeved axes, 2800–2500 BC; the richest known grave (§4, §10) | Aura 40 m: structures in range train units at −15 % food cost; Workers in range +25 % build rate. His forged-iron pin is **not** shown (§11) |
| **The Smith of Pershin** | `template_unit_hero_infantry_maceman` | A man buried with a two-piece mould for a sleeved axe (Orenburg, c. 2900–2700 BC) (§6, §10) | Weak fighter (attack −30 %). Aura 30 m: Smith's hearths research −30 % time and −20 % cost; Copper-axe warriors and Mace-bearers +1 hack and pierce resistance |
| **The Elder woman of Peschany IV** | `template_unit_hero_healer` | An elderly woman with a bone spiral hair ring of one and a half coils, in a kurgan cemetery where a whole family was buried (Sal–Manych, 2900–2700 BC) (§4, §10, §5) | Heals as a hero healer. Aura 40 m: Herders +15 % gather rate; Cattle and Horses +10 % milk |

Kept out: the wagon driver of Sharakhalsun, who belongs to the Steppe
Maikop–Yamnaya transition rather than to Yamnaya proper (§7, §8); he inspires
the look of the Ox wagon instead.

## 9. Wonder

**Great kurgan**: a class 1 mound, 50 m and more across (Utyevka reaches 110 m),
of turf over a timber-roofed central pit, ringed by a ditch and a circle of
stones, with smaller mounds at its foot and a dismantled wagon, its wheels at
the corners of the grave, at the centre (§9, §10). Parent
`template_structure_wonder`, costs in section 4, food-heavy for the funeral
feasts and the man-days of labour (over 500 for a class 1 mound, §2). Effects:
the vanilla wonder population bonus, plus an aura for the player: Kurgans
+20 % heal rate. Its build time is +20 % over the parent.

## 10. Missing roles

| Role | Why missing | Compensation |
|---|---|---|
| Wood, stone and flint dropsite as a building | The camp's stores were pits and wagons (§3, §8) | Ox wagons, the Valley camp and Wagon camps take every resource |
| Field | Grain played a small role at most; Kaiser judges grain unlikely (§2, §5) | Herds: milk without workers, meat from Sheep and grown animals; berries and game |
| Defence tower | No towers or watch posts in the dossier; fortification is ditches and, late, stone walls in the west (§3) | Archers are the strongest early ranged infantry; Valley camp and Walled central place shoot arrows; Shelter wagons shoot from their garrison by the herds; Kurgans heal and keep territory; Herd dogs give early warning |
| Stone wall | Attested at five western sites only (§3) | The Walled central place carries its wall in its model; the Ditch and bank is the only wall set |
| Dock, boats, fishing | No boats attested; fish only a minor food (§8, §5) | On water maps the civilisation stays inland (a known weakness) |
| Cavalry | Riding disputed (§8) | Herd dogs (scouting), Pack dogs (raiding, hunting), Dart throwers (fast skirmish), the Dagger bearer (a fast champion), the unarmed Mounted herder (scouting, herding), Ox wagons (mobile dropsites), Horses (a fast herd) |
| Siege engines | None in the Neolithic | Crush damage of Axe-hammer warriors, Mace-bearers and the Kutuluk hero; capture |
| Shielded heavy infantry | No shield or body armour in the dossier (§4, §7) | +10 % health bonus, two hide armour levels, healers and kurgan healing |

## 11. Common core

The Yamnaya are the only member of the **Steppe** core ([README.md](README.md)),
so the steppe core is this design. What they share comes from the herding the
README says was borrowed from the farmers' core (**Fertile Crescent → Europe**),
and from the thin core of every culture.

**Taken from the shared items of [cores.md](cores.md)**, as the same templates
and numbers as the farming civilisations: the livestock rule (the Cow, the
herd limit by population, the first dairy technology's +0.5 milk, the pen as
trainer and shelter, butchers who leave kept animals alone), the bowman, the
axe-hammer warrior, the dart thrower and the draught trader (shared with
Cucuteni–Trypillia), the healer, the herd dog and the plain ditch with its
causeway. Each item is present in the Yamnaya dossier and in the sibling
dossiers:

| Item | Yamnaya | Siblings |
|---|---|---|
| Cattle and sheep as trainable livestock | §5 | Linear Pottery §5.2; Cucuteni–Trypillia §5.2 |
| Dairying (milk from living animals) | §5 (proteomics) | Linear Pottery §5.2 (milk residues); Cucuteni–Trypillia §5.2 (milk); Saharan pastoralists §5 (dairying in pots) |
| Dog | §5 | Linear Pottery §5.2 |
| Flint for arrowheads and blades, flint as the `metal` resource | §6, §7 | every European dossier |
| Bow and arrow (inferred from flint arrowheads; no bow survives) | §7 | Linear Pottery §7 (arrowheads in graves, bow inferred) |
| Drilled stone axe-hammer | §6, §7 | Cucuteni–Trypillia (axe-hammer warrior) |
| Ditch | §3 | Linear Pottery, Cucuteni–Trypillia |

**What changes against the farming civilisations** is only the weight and the
numbers listed in sections 4 and 5: the herd limit (one head per 2.5
population against 5), Cattle fattening written as 2 food per 8 s so that the
Wagon camp's aura adds a whole number, the Horse as a second kept animal, the
Sheep as the slaughter animal, and the Stock pen as a food dropsite.

**What the Yamnaya lack from the farmers' core:** pigs (absent from the
dossier's herds, §5), wheat and barley as the staple (§5, §11), the longhouse or
any settled village architecture beyond a few western sites (§3), the plough
(§11).

**Unique to the Yamnaya:** four-wheeled ox wagons as mobile dropsites and
dwellings; horses as herd animals and mare's milk; kurgans as rooted territory
and healing buildings; stelae; copper and arsenical copper as technologies and
elites; the feasting ground; the walled central place limited to one; a camp
whose aura fattens the herds.

Copper is shared with Cucuteni–Trypillia (§2 and §13 of its dossier: copper
axes and ornaments, present but scarce) but not with the other Fertile Crescent
members, so it stays out of any core.

## 12. Anachronism check

Every line of the dossier's §11 "Absent technologies", against this design:

| Item (§11) | Dossier status | In the design |
|---|---|---|
| Wheel / wagon | Present | Ox wagon, Tilt wagon, Trade wagon; solid plank wheels only |
| Copper | Present | Techs from phase 2; copper champions in phase 3 |
| Arsenical copper | Present, mostly imported or western | One phase 3 tech requiring Caucasian exchange |
| Tin bronze | Not reported | **Absent.** No "bronze" in any name |
| Iron | Anomaly (Utyevka pin) | **Absent**; the Utyevka hero's pin is not shown |
| Gold, silver | Present, rare | Silver hair rings tech; hero ornaments (art) |
| Bow and arrow | Present | Archer |
| Sling | No evidence | **Absent.** No slinger |
| Mace, axe, dagger | Present | Axe-hammer warrior, Mace-bearer, Copper-axe warrior, Dagger bearer, dagger techs |
| Pottery | Present | Art only |
| Loom weaving, wool cloth, felt | No evidence; felt asserted, not found | **Absent.** Clothing is hide and fur; no wool, felt or textile tech |
| Cultivated crops | Minor or absent | **Absent**: no field |
| Plough | No evidence | **Absent** |
| Cattle, sheep/goat, dog | Present | Cattle, Sheep (with goat looks), Herd dog |
| Domestic horse | Kept and milked | Kept animal, phase 2; Mare's milk |
| Riding | Disputed | Mounted herder only: Phase 3, unarmed, at most 3 (debated is not absent) |
| Draught animals | Inferred (oxen) | Ox wagon; marked hypothesis |
| Chariot, spoked wheel | Absent | **Absent**; the wagons have solid plank wheels |
| Pack animals | No evidence | **Absent**; no donkey; trade by wagon |
| Boats, sails | No evidence | **Absent**; no dock |
| Writing, state, cities | Absent | No library or administrative building; the central place is limited to one and is a walled camp |
| Lactase persistence | Rare | Milk is the processed product of *Soured milk and cheese* in the technology names; no fresh-milk bonus |

Further checks outside §11: **spear** (only a "spear or knife tip" on a stela of
uncertain attribution, §9): no spearman. **Shield**: not in the dossier: none.
**Pig, chicken**: not in the herds: not trainable.

## 13. Hypotheses

Each item is not attested; the game shows it without any label.

| # | Element | Reasoning |
|---|---|---|
| H1 | Oxen pull the wagons | Cattle dominate the herds, a thill is attested; harness unknown (§8) |
| H2 | Mat tent shape and covering | Mats and hides attested, the dwelling is not (§3) |
| H3 | Feasting ground as a structure | The feasts are Anthony's reading of a bone deposit; no public building is known (§3) |
| H4 | Herd dogs used for herding and scouting | Dogs are attested as sacrifices only (§5) |
| H5 | Ritual elder as healer | Ritual is attested, healers are not (§7, §9) |
| H6 | Hide garments and layered hides as armour | Clothing is not preserved; hides are available (§4) |
| H7 | Dart throwers throw by hand | Dart heads are attested, the delivery is not (§7) |
| H8 | Dagger bearer as a fast champion | Tanged daggers and flint knife-daggers are attested in graves (§6, §7); weapons are rare in the graves and war is not shown (§7) |
| H9 | Trade by wagon, Wagon convoys | Exchange is attested, its means are not (§5, §8) |
| H10 | Stelae as Yamnaya | Attributed to Yamnaya and Kemi-Oba; Anthony dates them 3300–2500 BC (§9) |
| H11 | Ancestor cult aura | Anthony's hypothesis (§9) |
| H12 | Pit-house restricted to the surroundings of a Valley camp | Pit-houses are attested only at Mikhailovka; the east had no settlements (§3) |
| H13 | Copper costs paid in stone and wood, not flint | Ore (malachite, azurite) is rock and smelting needs fuel (§5); flint stays for flint |
| H14 | Wagon camp extending the valley territory, its aura fattening the herds | Summer kurgan groups lie on plateaus 15–50 km from the valley ones (§4, §5); a camp joined to the home territory renders the "localized" cycle, and faster fattening on the summer grass renders why the herds were driven there |
| H15 | Herd size tied to the number of people | Herds of the dossier are known by bones, not by herd sizes per person; the ratio is a game value |
| H16 | Animals fattening over ten minutes | A game value; the dossier reports no slaughter ages |
| H17 | One animal with sheep and goat looks | Sheep and goat bones are reported together as "sheep/goat" (§5) |
| H18 | Shelter wagon | Heavy wagons are attested (§6, §8); a wagon screened with hides as a fighting shelter is not; the *Wagenburg* is far later |
| H19 | The crook as a weapon (Staff herder) | Crooks are carved on the stelae (§4); their use in a fight is not attested |
| H20 | Pack dogs hunting and raiding | Dogs are attested among sacrificed animals (§5); their use is not |
| H21 | Rank technologies | Weapons, herding and feasts are attested (§2, §5, §7); the training of warriors is not, and large-scale war is neither shown nor ruled out (§7) |

## 14. Art notes

Sizes follow the units (people are about 3.8 m tall in mesh units, 2.3 times
real): heights scaled to the units, footprints close to the vanilla
equivalents.

**Buildings.**
- *Valley camp*: no great building. A ring of four mat tents and two
  pit-houses round a hearth, about 32 m across, with what shows its roles: a
  woodpile, a heap of flint nodules, a drying rack, a short pen fence, an
  unyoked wagon, a painted mat hung as a screen, and a tall pole with ox
  skulls and a painted hide that marks the camp from afar (*hypothesis*).
- *Wagon camp*: five wagons in a ring with mat tilts (the ring:
  *hypothesis*), tents between them and inside, a hearth; the wagons are the
  mod's own (§6).
- *Mat tent*: about 8 m across and 6 m high; a round tent of bent poles under
  reed mats and hides (H2): plain mats at the foot, a band of painted mat (red,
  white and black stripes, §6) where the owner's colour shows, hides over the
  crown.
- *Pit-house*: footprint 14 × 12 m, ridge 7.6 m (1.5 times real); sunken floor
  behind a turf bank, a reed roof weighed with sods (§3; plan and roof
  reconstructed).
- *Stock pen*: wattle hurdles on stakes round a trodden yard, a painted mat
  windbreak at the back with a hide awning before it, hay, a log trough, an ox
  skull on a gate post (the pen itself: *hypothesis*, no enclosure is
  excavated).
- *Feasting ground*: hearths, spits, a heap of cattle skulls and bones, mats on
  the ground (§3).
- *Smith's hearth*: stone anvil, heavy stone hammers, a round clay crucible,
  two-piece moulds, ore mortars (§5, §6; Lebedi I kit for the look of the
  tools).
- *Exchange ground*: wagons and bundled hides at a ford; awnings over goods
  laid on mats (hides, fleeces, pots, copper axes, flint, ore).
- *Kurgan*: round turf mound 24 m across and 4 to 5 m high, with a ditch and
  stone circle (§9). The *Great kurgan* is 50 m across and 9 m high, with
  small mounds at its foot.
- *Carved stela*: stone slab 1–2.4 m with a face, belt, necklace, hair down the
  back, a bow, a mace and axes in relief (§9; Kernosovka type).
- *Ditch and bank*: an earth bank behind a ditch, no palisade.
- *Walled central place*: grey dry-stone walls to 2.5 m (4.2 m at the scale of
  buildings) on a hill shelf, stone-founded houses inside under reed roofs
  (§3; house plans reconstructed), a gate.

**Units.**
- *Everyone*: hide and fur tunics, leggings, leather (§4 hypothesis); no woven
  cloth. Hair long, falling down the back, sometimes braided at the neck (§4,
  stelae). Ornaments: silver or copper spiral hair rings at the temple,
  hammer-headed bone pins, canine-tooth pendants (§4). Red ochre on skin for
  the Ritual elder. Classes are told apart by the hide's value and how much
  of the body it covers (*hypothesis*, as all dress); each person draws one
  of several hides of the class, a hair style (long, braided, tied) and
  colour, a tooth pendant or a hair ring on some. Ranks add a hair-on hide
  wrap over the shoulders (advanced), a long fur wrap open down the front
  with a heavy collar and a fur cap rimmed with fleece (elite): no cloak is
  shown on the stelae, a hide wrap is the hypothesis by elimination (research
  §4) (`tools/build_actors.py`).
- *Herder*: men and women in light hide tunics and dresses, some with a
  fleece at the hem; a staff or shepherd's crook (stelae, §4), flint knife.
- *Archer*: dark hide tunic with sleeves, fur at the hem; self bow, quiver of
  triangular flint-tipped arrows. Covered and dark where the Dart thrower is
  bare and ochred: with bare arms both looked alike at game zoom.
- *Axe-hammer warrior*: sheep or goat skin with the hair on; polished drilled
  stone axe-hammer.
- *Dart thrower*: bare chest, ochre on the arms, hide leggings; a bag of darts
  with large leaf-shaped flint heads.
- *Mace-bearer*: copper club with a diamond section, or a dark-green porphyrite
  mace head, drawn for each man.
- *Copper-axe warrior*: single-bladed sleeved copper axe, tanged copper dagger
  at the belt.
- *Staff herder*: a long hide coat with fur at the hem, a long crook hooked
  at the top, thrust like a spear.
- *Dagger bearer*: bare chest painted with ochre, hide leggings, a tanged
  copper dagger with a midrib, drawn larger than life and held forward at rest
  (0 A.D.'s swordsman's ready stance) to read at game zoom.
- *Pack dog*: a larger dog than the Herd dog (scale 0.85 against 0.7),
  wolf-grey, grizzled or sandy, with a broad collar in the owner's colour.
- *Mounted herder*: 0 A.D.'s horse with a hide blanket and a rope rein, a
  herder in hide with a crook in the rider's animations; no saddle cloth
  of metal, no weapon.
- *Shelter wagon*: the Ox wagon with whole hides tied by their legs and wattle
  hurdles between tall stakes along both sides, a painted mat across each end.
- *Heroes*: each a mantle in the owner's colour, each told by his grave (§7,
  §4, §6). The Mace-bearer of Kutuluk in a hide coat reddened with ochre, a
  dark fur hem, the solid copper club of kurgan 4 (drawn 0.95 m, to read at game zoom), copper arm
  rings; the Chief of Utyevka in a pale fleece coat with an ochre band and a
  long mantle, the two gold hair rings at his temples, a copper axe, a
  copper necklace and arm rings; the Smith of Pershin, grey-bearded, bare
  arms blackened with soot, a scorched leather apron (*hypothesis*), a heavy
  stone hammer (its head drawn 37 cm) and a two-piece mould at his hip; the Elder woman of
  Peschany IV with a bone spiral hair ring.
- *Ox wagon*: four solid wheels of two or three planks doweled together,
  50–80 cm; bed 1 m × 2–2.5 m; driver's box seat on vertical struts; tilt of
  painted reed mats; a pair of oxen on a pole (§6, §8). The model is the
  mod's own, on the skeleton and animations of the vanilla Germanic wagon:
  solid plank wheels, no spokes (§11).

**Fauna**: vanilla cattle, sheep, goat, horse and dog. No pig, no chicken, no
donkey.

**Reusable from Woikos**: the pen. The people share the bodies, animations
and tools of the mod's other civilisations, with hide clothing and without the
Linear Pottery ornaments.

## 15. Open questions

1. **Herd ratio**: one head per 2.5 population is twice Linear Pottery's;
   measure Yamnaya's food income per food worker against Linear Pottery's in
   self-play (targets in section 7). The levers are the ratio and the milk
   technologies; the Cow itself stays common.
2. **Rooted kurgans** could become cheap territory anchors in team games; the
   limit per camp is the damping, to watch.
3. **Window edges**: the Repin phase is Yamnaya for some authors, pre-Yamnaya
   for others (§12); the design uses only finds inside 3300–2600 BC.
4. **Riding**: the owner chose to show the Mounted herder although the
   dossier's verdict is "disputed" and its defenders grant early riding
   little military use (§8): it rides but does not fight, and stays capped at
   three. If the debate settles against riding, it goes.

### AI adaptations

Needed in the mod's copy of Petra; the game is not shaped around them.

- **Food without fields**: Petra's economy expects fields. It feeds itself
  from Sheep trained at the Stock pens for slaughter (a pen per four food
  gatherers, one standing Sheep per two food gatherers, those beyond what
  the gatherers need now only from food no other plan has set aside),
  berries and game, keeps
  a herd of Cattle up to the herd limit for milk and Horses up to theirs (a
  Horse for two head of Cattle), and slaughters grown Cattle of a full herd
  so that young ones replace them.
- **Wagons as dropsites and dwellings**: Petra trains Ox wagons for its wood,
  stone and flint gatherers (vanilla Petra already moves mobile dropsites to
  its gatherers), and counts Tilt wagons as housing.
- **Wagon camps in own territory**: Petra's expansion looks for neutral
  ground; the Wagon camp is placed inside the territory, at the distance its
  restriction asks.
- **Gathering technologies at the Smith's hearth**: Petra builds its forge
  only after a Market and at a large population; the Yamnaya build the
  Smith's hearth in phase 1 (from population 20) for its wood and flint
  technologies.
- **Phase 3** requires a Wagon camp and two Kurgans: Petra builds the Kurgans
  in Phase 2 (two, a third in Phase 3).
- **Phase 2 timing**: Petra phases up at the farming civilisations'
  population. Phasing up at a quarter of it (minute 6–7) keeps Petra saving
  for the phase for 7 to 17 minutes, through the opponent's first attacks,
  with too few soldiers to hold them.
- **No towers**: Petra's defence relies on the Valley camp, the Walled central
  place, archers and garrisoned kurgans.
- **Shelter wagons**: Petra does not garrison units it moves. The mod's Petra
  keeps one Shelter wagon in Phase 2 and two in Phase 3, fills each with four
  Archers taken from its workers, and stands it by the largest herd away
  from the centre; the first follows the largest attack under way
  (`ai/petra/neolithicUnits.js`).
- **Pack dogs**: four in Phase 2, six in Phase 3; three idle dogs raid the
  nearest enemy worker, herd animal or archer guarded by at most two
  soldiers, with up to two idle melee soldiers as escort (the dogs hold,
  they kill); the others hunt game around the camp. A dog that Petra's
  defence enlisted returns to the pack afterwards instead of joining the
  next army.
- **Mounted herders**: two in Phase 3; the first rides out to look at the
  enemy centres one after another, stopping 70 m short, the second stays
  with the largest herd (its aura speeds the animals).
- **Staff herders**: Petra chooses soldiers by strength for their cost and
  would train mostly guards; the mod's Petra trains a guard only while the
  guards are fewer than three, plus one per enemy dog or runner, plus a
  tenth of its citizen soldiers (every rank counted).
