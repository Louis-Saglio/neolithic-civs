# Yamnaya

Design of the Yamnaya (Pit-Grave) civilisation, Pontic–Caspian steppe,
c. 3300–2600 BC. Ground: the research dossier
[../research/yamnaya.md](../research/yamnaya.md); references such as "§5" point
to its sections. Format and roles: [README.md](README.md). General rules:
[../DESIGN.md](../DESIGN.md).

Numbers are relative to the named vanilla 0 A.D. 0.28 parent template unless a
cost is natural to state. Every parent named here exists in
`binaries/data/mods/public/simulation/templates/` of the 0.28 source. They are
starting values for a first playable version, to be tuned in self-play.

**Reading of the copper criterion.** This design reads the Yamnaya metal
(smelted copper and arsenic-bearing copper cast in two-piece moulds, no tin
bronze reported) as "copper" in the sense of DESIGN (§2, §11). Copper is not a
resource: it appears as technologies and as a few elite units. Arsenical copper
is one late technology that depends on exchange with the Caucasus, because the
dossier puts most of it in imports and in the western zone (§2, §5).

## 1. Identity

The Yamnaya play as **wagon herders without a town**. Their food comes from
herds, not fields: stock pens are food dropsites, cattle are available from the
start, and animals kept in a pen give a steady trickle of milk while the
player decides when to slaughter them for meat. A pen grazed without rest
wears out, so the herds move between pens as the Yamnaya moved between valley
and plateau pastures. Ox wagons are slow mobile
dropsites, and with painted mat covers they become dwellings, so part of the
population cap moves with the herds. The few fixed buildings are light (reed
mats, hides, timber) and fall quickly; the one solid place, a stone-walled hill
camp like Mikhailovka III, comes only at the height of the culture. The monument
of the Yamnaya is the burial mound: kurgans hold territory, heal, and anchor the
landscape, and a great kurgan is the wonder.

The army is built around **archers** (flint arrowheads are the commonest weapon
in the graves) and **axe-hammer warriors** with drilled stone axe-hammers, with
dart throwers and herding dogs for the fast roles cavalry fills elsewhere. Copper
arrives in the second phase as daggers, sleeved axes and maces for a small
elite.

- **Strengths:** a food economy that needs few workers once the pens are full;
  mobile dropsites and mobile housing (fast expansion to any resource); strong
  ranged infantry; robust citizens (+health); cheap, quick buildings; kurgans
  that keep territory when cut off.
- **Weaknesses:** buildings with low hit points and no defence tower; few and
  late walls; little body armour (two hide techs, no shields); scarce crop
  farming; wagons and pens are soft targets whose loss costs both food and
  population room; pens overgraze unless their herds are rotated; copper elites are expensive and late; no boats.

## 2. Phases

The phases are the growth of a Yamnaya community within the window, following
the Mikhailovka sequence and the spread of the late horizon (§1, §3).

| Phase | Name | Content | Basis |
|---|---|---|---|
| 1 | **Valley camp** | Early Yamnaya (c. 3300–3000 BC): a river-valley camp of pit-houses and mat tents, herds of cattle, sheep and goats, ox wagons, flint bows and axe-hammers, the first small kurgans. | §1, §3 (Mikhailovka II, Repin), §5, §8 |
| 2 | **Seasonal round** | Herders move between valley and plateau pastures; wagon camps, horses kept and milked, copper smelting and casting, exchange with the Caucasus, larger kurgans with stone circles. | §5 (Shishlina's cycle), §6, §8, §9 |
| 3 | **Central place** | Late Yamnaya (3000–2600 BC): stone-walled hill camp (Mikhailovka III), stone foundations, rich chiefs' graves (Utyevka, Kutuluk), arsenical copper, great kurgans. | §1, §3, §4, §7, §10 |

Phase costs (vanilla phase_town 500 food 500 wood; phase_city 750 stone 750
flint), shifted toward food because the culture is rich in herds and poor in
timber:

- **Seasonal round**: 650 food, 350 wood; requires five Village structures as in
  vanilla (tents, pit-houses, pens, store pits, kurgans count; wagons do not).
- **Central place**: 300 food, 600 stone, 600 flint; requires the vanilla Town
  structure count.

## 3. Start

| Entity | Count | Note |
|---|---|---|
| Valley camp (civic centre) | 1 | |
| Herder | 4 | the support worker (men and women) |
| Archer | 2 | |
| Axe-hammer warrior | 2 | |
| Ox wagon | 1 | mobile dropsite, as the vanilla Germans start with one |
| Herding dog | 1 | the scout, in place of vanilla's starting cavalry |
| Sheep | 3 | a starting flock, in place of the cavalry's early hunting |

## 4. Buildings

"HP" is hit points. "Pop" is population cap.

| Building | Role, vanilla parent | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Valley camp** | Centre; `template_structure_civic_civil_centre` | 1 | Herder, Archer, Axe-hammer warrior, Ox wagon; phase, wagon, foraging and ditch techs | Cost 250 wood, 150 stone, 100 flint (vanilla 300/300/250); HP −25 %; arrows as vanilla. Class `ValleyCamp` (used by limits). A camp of tents and pit-houses round a hearth, on a river terrace | §3 (Mikhailovka, Repin, Generalka 2) |
| **Wagon camp** | Secondary centre; `template_structure_civic_civil_centre_military_colony` | 2 | Herder, Archer, Ox wagon | Cost 150 wood, 100 stone, 50 flint, 150 food (vanilla 200/200/150 flint); HP −30 %. Built in own territory only (`Territory` own; the parent also allows neutral), so it extends an existing territory rather than founding one apart; territory radius +20 % over the parent (75 → 90 m) to reach the summer pastures from the valley's edge. Raises the pen limit (+2) like a Valley camp. The summer camp on the plateau | §4 (winter/summer kurgan groups), §5 (plateau pastures 15–50 km from the valley, used in a "localized" cycle) |
| **Mat tent** | Housing; `template_structure_civic_house` | 1 | — | Pop 5 (as parent); cost 40 wood, 25 food (hides) instead of 75 wood; build time −40 %; HP −50 % | §3 (portable houses, reed-mat lining: hypothesis on shape) |
| **Pit-house** | Housing; `template_structure_civic_house_big` | 1 | — | Pop 10 (as parent); cost −20 % wood; HP +10 % (sunken, earth-banked); cannot be built outside the territory of a Valley camp (it is a valley house, not a wagon camp one) | §3 (Mikhailovka II pit-houses) |
| **Store pits** | Wood, stone and flint dropsite; `template_structure_economic_storehouse` | 1 | Gathering and capacity techs | Cost 75 wood (vanilla 100); HP −30 %. Pits and a covered woodpile | §3 (pits at Mikhailovka II); layout hypothesis |
| **Stock pen** | Livestock **and food dropsite**; `template_structure_resource_corral` + `DropsiteFood` | 1 | Sheep, Goat, Cattle (phase 1), Horse (phase 2, tech), Herding dog; dairy and herd techs | Garrison 6 (vanilla 8); garrisoned animals give the vanilla corral trickle (small +1, medium +2, large +3 food per 5 s). **Overgrazing** (JavaScript component): after 5 minutes with animals inside, the pen's trickle falls 10 % per minute to a floor of 60 %; an empty pen recovers 20 % per minute. No pigs. Build limit: 2, +2 per Valley camp or Wagon camp (`EntityLimits` with `LimitChangers`). HP −20 % | §5 (herds, dairy; Shishlina: repeated use degraded soils), §11 (no pig in the dossier) |
| **Grain plot** | Crops; `template_structure_resource_field` | 2 (tech) | — | Unlocked by *Small grain plots*. Limit 1 per Valley camp (not per Wagon camp); 3 farmers per plot (vanilla 5). Barley/wheat patch hoed by hand | §5 (occasional small fields at Mikhailovka, Anthony; against Kaiser) |
| **Feasting ground** | Military training; `template_structure_military_barracks` | 1 | Archer, Axe-hammer warrior, Dart thrower; feasting and hunting techs | An open-air ground with hearths, spits and a heap of cattle bones; cost 150 wood, 100 food (vanilla 200 wood 100 stone); HP −40 %; cannot be garrisoned beyond 5 | §2, §3 (feasting reading of the Mikhailovka bone deposit, Anthony); the structure is a hypothesis |
| **Smith's hearth** | Craft; `template_structure_military_forge` | 1 | Flint, hide and copper techs | Cost 150 wood, 50 stone; HP −25 %. Knapping floor in phase 1; crucible, bivalve moulds, anvil stones from phase 2 | §5 (Turganik), §6 (smiths' kits, moulds, flint inventory), §7 |
| **Exchange ground** | Exchange; `template_structure_economic_market` | 2 | Trade wagon; barter; exchange techs | Cost 200 wood, 100 food; HP −30 %. A meeting place at a river crossing | §3 (crossings of the Dnieper and Don), §5 (Caucasus contacts, Usatovo silver); site form hypothesis |
| **Kurgan** | Worship; `template_structure_civic_temple` | 1 | Ritual elder; burial and ancestor techs | Cost 150 food (funeral feast), 100 wood (grave roof), 100 stone (vanilla 300 stone); build time +20 % (earth moving). **Rooted territory** (`TerritoryInfluence/Root` true) of the temple's radius; heals garrisoned units as a temple; vision +25 %. Cannot be captured, only destroyed | §9 (kurgans, ochre, cromlechs), §13 |
| **Carved stela** | Aura monument; `template_structure` (as the vanilla Germanic totem) | 2 (tech) | — | Limit 5 (vanilla `Monument` limit); cost 100 stone, 50 food; aura: soldiers within 40 m +1 capture attack and +10 % melee attack. Must be 30 m or less from a Kurgan | §9 (stelae, set up before reuse as grave covers); attribution to Yamnaya alone not secure (§9, §13 hypothesis) |
| **Ditch and bank** | Defence; palisade wall set (`template_structure_defensive_palisade`) | 2 (tech) | — | HP +30 % against hack, −20 % against crush; cannot be captured; low, so it blocks walking but not arrows | §3 (ditches at Mikhailovka and Samsonovka) |
| **Dry-stone wall** | Defence; wall set (`template_structure_defensive_wall_long/medium/short`, `_wall_gate`, `_wall_tower`) | 3 (tech) | — | Wall HP −25 % (dry stone, 2.5 m); gate as parent; the wall tower is a **wall corner without arrows** (no garrison fire) | §3 (Mikhailovka III, Skelya-Kamenolomnya, Liventsovka, Durna Skelya); gate and corners hypothesis |
| **Walled central place** | Elite; `template_structure_military_fortress` | 3 | Champions, heroes; chief and stone techs | **Limit 1.** Stone-founded buildings inside a stone wall on a hill shelf; HP −15 %; arrows as parent; territory root. Cost 200 wood, 500 stone, 100 food | §3 (Mikhailovka III, "central place"), §13 trait 6 |
| **Great kurgan** | Monument; `template_structure_wonder` | 3 | — | A class 1 kurgan (≥50 m, up to 110 m) with ditch, stone circle and a wagon grave at its centre. Cost 1500 food, 500 wood, 1200 stone, 300 flint (vanilla 1000 wood, 1500 stone, 1000 flint) | §9 (class 1 kurgans, Utyevka 110 m, Zunda-Tolga) |

16 buildings (the wall set counted as one, the two houses as two).

Roles merged: the stock pen is both livestock and food dropsite; the ox wagon
is a mobile dropsite for every resource and, after a technology, a dwelling.
Roles absent: tower, dock (section 10).

## 5. Units

| Unit | Role, vanilla parent | Weapon | Phase | Trained at | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Herder** | Support worker; `template_unit_support_civilian` (men and women) | flint knife | 1 | Valley camp, Wagon camp, (Ox wagon after *Wagon households*) | Meat gather ×1.25; grain ×0.6; other rates as parent. +10 % health (civ bonus) | §5; §12 (division of labour unknown, so both sexes do the same work) |
| **Ox wagon** | Mobile dropsite; `template_unit_support_wagon` | — | 1 | Valley camp, Wagon camp | Four solid three-plank wheels; cost 75 food (the ox team), 60 wood (vanilla Germans 25 food 50 wood); speed −10 % (already the slowest unit); HP as parent. Dropsite for every resource. With *Painted mat tilts*: +5 pop | §6, §8 (wagons; oxen are a hypothesis) |
| **Trade wagon** | Trader; `template_unit_support_trader` | — | 2 | Exchange ground | Speed −30 %, gain per trip +30 %, HP +50 %. Carries hides, metal and ornaments | §5 (exchange), §8; trade by wagon is a hypothesis |
| **Archer** | Ranged citizen-soldier; `template_unit_infantry_ranged_archer` | self bow, triangular concave-based flint arrowheads | 1 | Valley camp, Wagon camp, Feasting ground | Cost 50 food, 35 wood, 10 flint (vanilla 50 food 50 wood); range as parent; pierce −5 % before techs. The main soldier | §7 (97 arrowheads in North Pontic graves), §11 (bow present, bows not preserved) |
| **Axe-hammer warrior** | Melee citizen-soldier; `template_unit_infantry_melee_maceman` | drilled stone axe-hammer or ground flint axe-adze | 1 | Valley camp, Feasting ground | Cost 50 food, 25 wood, 20 stone (vanilla 50 food 50 wood); crush +15 %, hack −10 %; the civilisation's building breaker | §6, §7 (axe-hammers read as weapons) |
| **Dart thrower** | Skirmisher citizen-soldier; `template_unit_infantry_ranged_javelineer` | hand-thrown darts with large flint bifacial heads | 2 | Feasting ground | Cost 50 food, 40 wood, 15 flint; HP −10 %, speed +5 %; fills the fast harassment role | §7 (24 dart heads among the large bifaces); throwing by hand is a hypothesis |
| **Herding dog** | Scout, raider, herd guard; `template_unit_dog` | bite | 1 | Stock pen | Cost 60 food (vanilla war dog 100); HP −25 %, attack −25 %; pop 0 as parent; limit 3 per Stock pen (`LimitChangers`); vision +20 % | §5 (dog among grave sacrifices); herding use is a hypothesis |
| **Ritual elder** | Healer; `template_unit_support_healer` (men and women) | — | 1 | Kurgan | Cost 100 food, 20 stone (red ochre) instead of 30 flint; heal rate −10 % before techs | §9 (ritual, ochre); the healer role is a hypothesis |
| **Mace-bearer** | Champion; `template_unit_champion_infantry_maceman` | copper club or porphyrite mace | 3 | Walled central place | Crush +20 %; cost: vanilla champion's flint share paid half in stone, half in flint; HP as parent | §7 (Kutuluk copper club, 48.7 cm; Kalmyk porphyrite maces) |
| **Copper-axe warrior** | Champion; `template_unit_champion_infantry_axeman` | sleeved copper axe and tanged copper dagger | 3 | Walled central place | Hack +10 %, attack speed +10 %; cost as Mace-bearer | §6, §7 (sleeved axes, tanged daggers; Utyevka grave set) |
| **Chief's bowman** | Champion; `template_unit_champion_infantry_archer` | bow, flint arrowheads | 3 | Walled central place | Range +10 %, HP −10 %; no copper | §7 (arrowheads); an elite archer is a hypothesis |
| **Sheep** | Livestock; `gaia/fauna_sheep_trainable` | — | 1 | Stock pen | As parent (small corral aura) | §5 |
| **Goat** | Livestock; `gaia/fauna_goat_trainable` | — | 1 | Stock pen | As parent | §5 |
| **Cattle** | Livestock; `gaia/fauna_cattle_cow_trainable` | — | **1** (vanilla: phase 3) | Stock pen | Cost 130 food (vanilla 150); large corral aura | §5 (cattle 60–66 % of bones at Mikhailovka) |
| **Horse** | Livestock; `gaia/fauna_horse_trainable` | — | 2 (tech) | Stock pen | Cost 90 food; medium corral aura; walks faster than cattle | §5, §8 (horses kept, eaten, milked) |
| **Heroes** (4) | section 8 | | 3 | Walled central place | | §10 |

11 trained human or working units, 4 livestock, 4 heroes. The optional mounted
herder (section 13, hypothesis H1) would be a twelfth.

**Siege.** No siege engine. Axe-hammer warriors and Mace-bearers have the crush
damage to break buildings; capture works as in vanilla.

## 6. Technologies

Costs are in the usual 0 A.D. range for their phase; the table gives the effect
and basis. "Ph" is the phase. Vanilla files reused as patterns are named.

### Valley camp

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Seasonal round | 1→2 | Phase 2 (vanilla phase effects) | §5 |
| Central place | 2→3 | Phase 3 (vanilla phase effects) | §3 |
| Goosefoot and amaranth | 1 | Fruit/forage gather +20 % for Herders | §5 (Anthony proposes wild goosefoot and amaranth were eaten) |
| Doweled plank wheels | 1 | Ox wagons −25 % train time, +20 % HP | §6 (two- or three-plank doweled wheels) |
| Painted mat tilts | 1 | Ox wagons +5 pop (pattern: Germanic `support_wagon_house`) | §6 (painted reed mats as wagon tilts), §8 |
| Ox teams | 2 | Ox wagons and Trade wagons +15 % speed | §8 (oxen inferred, hypothesis) |
| Wagon households | 2 | Ox wagons train Herders (pattern: `wagon_trains`) | §8 (Anthony: eastern Yamnaya "spent much of their lives in wagons") |
| Small grain plots | 2 | Unlocks the Grain plot | §5 (Anthony; Kaiser doubts it, hence the limit) |
| Fortification ditches | 2 | Unlocks Ditch and bank | §3 |

### Stock pen

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Milking | 1 | Pen trickle +25 % | §5 (milk proteins in 15 of 16 EBA individuals) |
| Stockbreeding | 1 | Livestock −25 % breeding time (vanilla `gather_animals_stockbreeding`) | §5 |
| Herding dogs | 1 | Livestock within 20 m of a Herding dog +25 % speed; dogs +2 hack armour | §5 (dogs); herding use hypothesis |
| Horse keeping | 2 | Horses trainable at the pen | §5, §8 |
| Soured milk and cheese | 2 | Pen trickle +20 %; Herders and citizen-soldiers +0.5 HP/s regeneration while garrisoned in a pen or Valley camp | §5 (processed products likely because lactase persistence was rare) |
| Mare's milk | 3 | Horses give the large corral aura instead of medium | §5 (horse milk proteins, Krivyanskiy 9) |
| Great herds | 3 | Pen garrison +2 (pattern: `tower_garrison`) | §3 (≥1627 cattle at Mikhailovka) |

### Store pits

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Hide sacks | 1 | Workers +5 capacity for every resource (pattern: `gather_wicker_baskets`) | §4 (hides from the herds); sacks hypothesis |
| Ground flint axe-adzes | 1 | Wood gather +15 % | §6 (ground flint axe-adzes) |
| Drawknives and spokeshaves | 2 | Wood gather +15 % | §6 (drawknives, spokeshaves) |
| Bifacial knapping | 1 | Flint gather +15 % | §6, §7 (large bifaces) |
| Hammerstones and drills | 2 | Flint gather +15 % | §6 (hammerstones, drills, piercers) |
| Ore mortars and crushing hammers | 2 | Stone gather +20 % | §5 (Turganik: mortars, crushing hammers) |
| Flint reaping knives | 2 | Grain gather +15 % (requires Small grain plots) | §5 (only a few reaping knives: one level only) |

### Feasting ground

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Chiefs' feasts | 2 | Batch training −20 % time (pattern: `barracks_batch_training`) | §2, §3 (Anthony's sponsored feasts) |
| Feasts for outside guests | 3 | Citizen-soldiers trained here −15 % food cost | §3 (bone deposit read as feasting for guests) |
| Hunting on the steppe | 1 | Citizen-soldiers meat gather +25 % from wild animals; Archers +10 % vision | §5 (hunting a complementary source, Kaiser) |

### Smith's hearth

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Concave-based arrowheads | 1 | Archers and Chief's bowmen +15 % pierce | §6, §7 |
| Tanged arrowheads | 2 | Archers and Chief's bowmen +15 % pierce | §7 (tanged variants) |
| Large flint bifaces | 2 | Dart throwers +20 % pierce; Herders +1 hack (knife-daggers) | §7 (knife-daggers and dart heads) |
| Drilled axe-hammers | 1 | Melee citizen-soldiers +15 % attack | §6, §7 |
| Porphyrite maces | 2 | Axe-hammer warriors and Mace-bearers +15 % crush (requires Caucasian exchange) | §5, §7 (Caucasian porphyrite, Kalmykia) |
| Hide garments | 1 | Citizen-soldiers +1 hack, +1 pierce resistance | §4 (hides; clothing not preserved, hypothesis) |
| Layered hides and furs | 2 | Citizen-soldiers +1 hack, +1 pierce resistance. **No third level** (vanilla has three) | §4 (hypothesis) |
| Smelting and bivalve moulds | 2 | Required by every copper technology; Smith's hearth −15 % research time | §6 (moulds, crucible, slag), §5 (Kargaly, Turganik) |
| Copper awls and chisels | 2 | Builders +15 % build rate | §6 (awls, chisels) |
| Tanged copper daggers | 2 | Melee citizen-soldiers +1 hack; champions +10 % hack | §6, §7 |
| Sleeved copper axes | 3 | Axe-hammer warriors +10 % hack; Copper-axe warriors +15 % hack; wood gather +10 % | §6, §7 |
| Arsenical copper | 3 | Copper techs' bonuses +50 % of their value (requires Caucasian exchange) | §2, §5, §11 (arsenical metal imported from the North Caucasus) |

### Kurgan

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Red ochre | 1 | Ritual elders +20 % heal rate; Kurgans +1 capture regeneration | §4, §9 |
| Reused ancestral mounds | 2 | Kurgans −30 % build time | §9 (Revova 3, reuse of Eneolithic mounds) |
| Cromlechs and ditches | 2 | Kurgan territory radius +25 % | §9 (ditches, stone circles, retaining walls) |
| Carved stelae | 2 | Unlocks the Carved stela | §9 (attribution caution) |
| Plateau kurgans | 2 | Kurgans +30 % vision and +20 % HP | §3, §4 (summer kurgan groups on the plateaus) |
| Ancestor cult | 3 | Units within 30 m of a Kurgan or the Great kurgan +10 % attack | §9 (Anthony's hypothesis) |
| Trepanation | 3 | Ritual elders +25 % heal rate, +20 % range | §7 (a case cited via a source not checked: hypothesis) |

### Exchange ground

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Caucasian exchange | 2 | Trade gain +15 %; required by Porphyrite maces and Arsenical copper | §5 (Maikop/Novosvobodnaya contact, imports) |
| Silver hair rings | 3 | Barter fees −10 %; heroes +10 % aura range | §4, §5 (silver rings in 42 graves, same silver as Usatovo) |
| Wagon convoys | 3 | Trade wagons +25 % HP and +10 % speed | §8; hypothesis on use |

### Walled central place

| Technology | Ph | Effect | Basis |
|---|---|---|---|
| Stone foundations | 3 | Pit-houses, Valley camps and the Walled central place +25 % HP | §3 (stone foundations at Mikhailovka III) |
| Dry-stone walls | 3 | Unlocks the Dry-stone wall | §3 |
| Chiefs' retinues | 3 | Champions −15 % training time | §2 (ranked society, chiefs); retinue hypothesis |

**Total: 51 technologies** (9 + 7 + 7 + 3 + 12 + 7 + 3 + 3, the two phase
technologies included). Optional variant: *Riding*, a 52nd (hypothesis H1).

Vanilla technologies deliberately left out: ploughs, seed drill and every
farming chain beyond *Flint reaping knives* (§11), the third armour level,
every ship and siege technology, towers.

## 7. Civilisation bonuses

| Bonus | Effect | Trait | Damping |
|---|---|---|---|
| **Herders, not farmers** | Cattle from phase 1; Stock pens are food dropsites; garrisoned animals give the corral trickle from the start. Grain plots limited and late | §5, §13 trait 3 | Pen limit 2 + 2 per camp, pen garrison 6 (vanilla 8), dairy techs capped at about +45 % trickle in total, overgrazing after 5 minutes of use; animals cost food and breeding time, and a raided pen ejects its animals to be killed. Worked example: one pen of 6 cattle gives 6 × 3 food / 5 s = 3.6 food/s (5.2 with every dairy tech) for 780 food of cattle plus 100 wood, so it pays back in about 3.5 minutes, before overgrazing starts; left grazed it falls to 2.2 food/s (3.1). Two pens per camp cap the trickle per territory, and moving the herd between them keeps it near full |
| **Wagon dwellers** | Ox wagons are mobile dropsites for every resource; with *Painted mat tilts* each one houses 5 | §8, §13 trait 1 | Wagons are slow (the slowest unit), soft to crush damage, cost food and wood per 5 pop at twice the price of a tent; a lost wagon removes its pop room |
| **Tall and robust** | Herders and citizen-soldiers +10 % health | §4 (Volga Yamnaya "very tall and robust"; stature figure unverified) | Offsets the lack of shields and of the third armour level |
| **Ancestors' mounds** | Kurgans root their own territory (they keep it when cut off from a camp) and heal garrisoned units | §9, §13 trait 2 | Kurgans can only be built in own territory; they cannot be captured but can be destroyed |

## 8. Heroes

Archetypes taken from burials, named by place, never by an invented personal
name. One hero at a time, as in vanilla.

| Hero | Parent | Who | Effect |
|---|---|---|---|
| **The Mace-bearer of Kutuluk** | `template_unit_hero_infantry_maceman` | The man of Kutuluk I, kurgan 4 (Samara), buried with a 48.7 cm, 750 g copper club on his left arm, 2900–2700 BC (§7, §10) | Aura 30 m: soldiers +15 % melee attack; his own crush +25 % against structures |
| **The Chief of Utyevka** | `template_unit_hero_infantry_axeman` | The man under the 110 m Utyevka I kurgan, with gold rings, tanged dagger, flat and sleeved axes, 2800–2500 BC; the richest known grave (§4, §10) | Aura 40 m: citizen-soldiers trained in range −15 % food cost; Kurgans and the Great kurgan +25 % build rate in range. His forged-iron pin is **not** shown (§11) |
| **The Smith of Pershin** | `template_unit_hero_infantry_maceman` | A man buried with a two-piece mould for a sleeved axe (Orenburg, c. 2900–2700 BC) (§6, §10) | Weak fighter (attack −30 %). Aura: Smith's hearth research −30 % time and −20 % cost while he is within 30 m; Copper-axe warriors and Mace-bearers in 30 m +1 hack and pierce resistance |
| **The Elder woman of Peschany IV** | `template_unit_hero_healer` | An elderly woman with a bone spiral hair ring of one and a half coils, in a kurgan cemetery where a whole family was buried (Sal–Manych, 2900–2700 BC) (§4, §10, §5) | Heals as a hero healer. Aura 40 m: Herders +15 % gather rate and Stock pen trickle +10 % |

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
the vanilla wonder population bonus (`wonder_population_cap`), plus an aura
across the player's territory: Kurgans +20 % heal rate. Its build time is +20 %
over the parent; the Chief of Utyevka speeds it.

## 10. Missing roles

| Role | Why missing | Compensation |
|---|---|---|
| Defence tower | No towers or watch posts in the dossier; fortification is ditches and, late, stone walls in the west (§3) | Archers are the strongest early ranged infantry; Valley camp and Walled central place shoot arrows; Kurgans heal and keep territory; Herding dogs give early warning |
| Dock, boats, fishing | No boats attested; fish only a minor food (§8, §5) | Pen trickle as the steady food source; on water maps the civilisation stays inland (a known weakness) |
| Cavalry | Riding disputed (§8) | Herding dogs (scouting, raiding, chasing), Dart throwers (fast skirmish), Ox wagons (mobile dropsites). Optional variant H1 |
| Siege engines | None in the Neolithic | Crush damage of Axe-hammer warriors, Mace-bearers and the Kutuluk hero; capture |
| Shielded heavy infantry | No shield or body armour in the dossier (§4, §7) | +10 % health bonus, two hide armour levels, healers and kurgan healing |
| Large-scale farming | Crops minor or absent (§5, §11) | Herds and dairy; one small grain plot per Valley camp |

## 11. Common core

The Yamnaya are the only member of the **Steppe** core ([README.md](README.md)),
so the steppe core is this design. What they share comes from the herding the
README says was borrowed from the farmers' core (**Fertile Crescent → Europe**),
and from the thin core of every culture.

**Taken as shared** (each item present in the Yamnaya dossier and in the
sibling dossiers cited):

| Item | Yamnaya | Siblings |
|---|---|---|
| Cattle, sheep, goats as trainable livestock in a pen | §5 | Linear Pottery §5.2 (cattle, sheep, goats); Cucuteni–Trypillia §5.2 (cattle, sheep/goat) |
| Dairying as a pen product (milk trickle) | §5 (proteomics) | Linear Pottery §5.2 (milk residues, dairy husbandry); Cucuteni–Trypillia §5.2 (milk); and in the Africa core, Saharan pastoralists §5 (dairying in pots) |
| Dog | §5 | Linear Pottery §5.2 |
| Flint for arrowheads and blades, flint as the `metal` resource | §6, §7 | every European dossier |
| Bow and arrow (inferred from flint arrowheads; no bow survives) | §7 | Linear Pottery §7 (arrowheads in graves, bow inferred) |

**Proposed for the thin core of every culture with herds:** a pen that is a
livestock trainer whose garrisoned animals give a food trickle, with dairying as
its first technology. Evidence of milk: Yamnaya §5 [6], Linear Pottery §5.2
[25][26], Saharan pastoralists §5 [7]. Each culture keeps its own animal list
(no pig here, §5; Linear Pottery has pigs, §5.2).

**What the Yamnaya lack from the farmers' core:** pigs (absent from the
dossier's herds, §5), wheat and barley as the staple (§5, §11), the longhouse or
any settled village architecture beyond a few western sites (§3), the plough
(§11).

**Unique to the Yamnaya:** four-wheeled ox wagons as mobile dropsites and
dwellings; horses as herd animals and mare's milk; kurgans as rooted territory
and healing buildings; stelae; copper and arsenical copper as technologies and
elites; the feasting ground; the walled central place limited to one; pens
that overgraze and must be rested.

Copper is shared with Cucuteni–Trypillia (§2 and §13 of its dossier: copper
axes and ornaments, present but scarce) but not with the other Fertile Crescent members, so it
stays out of any core.

## 12. Anachronism check

Every line of the dossier's §11 "Absent technologies", against this design:

| Item (§11) | Dossier status | In the design |
|---|---|---|
| Wheel / wagon | Present | Ox wagon, Trade wagon; solid plank wheels only |
| Copper | Present | Techs from phase 2; copper champions in phase 3 |
| Arsenical copper | Present, mostly imported or western | One phase 3 tech requiring Caucasian exchange |
| Tin bronze | Not reported | **Absent.** No "bronze" in any name |
| Iron | Anomaly (Utyevka pin) | **Absent**; the Utyevka hero's pin is not shown |
| Gold, silver | Present, rare | Silver hair rings tech; hero ornaments (art) |
| Bow and arrow | Present | Archer, Chief's bowman |
| Sling | No evidence | **Absent.** No slinger (the vanilla Germans' slinger is not inherited) |
| Mace, axe, dagger | Present | Axe-hammer warrior, Mace-bearer, Copper-axe warrior, dagger techs |
| Pottery | Present | Art only |
| Loom weaving, wool cloth, felt | No evidence; felt asserted, not found | **Absent.** Clothing is hide and fur; no wool, felt or textile tech |
| Cultivated crops | Minor or absent | Grain plot: phase 2, one per Valley camp, three farmers |
| Plough | No evidence | **Absent** |
| Cattle, sheep/goat, dog | Present | Livestock and Herding dog |
| Domestic horse | Kept and milked | Herd animal, phase 2; Mare's milk |
| Riding | Disputed | **Absent from the default design**; optional variant H1, weak and marked |
| Draught animals | Inferred (oxen) | Ox wagon; marked hypothesis |
| Chariot, spoked wheel | Absent | **Absent**; wagon art must replace the vanilla spoked wheels |
| Pack animals | No evidence | **Absent**; no donkey; trade by wagon |
| Boats, sails | No evidence | **Absent**; no dock |
| Writing, state, cities | Absent | No library or administrative building; the central place is limited to one and is a walled camp |
| Lactase persistence | Rare | Dairy is a trickle plus *Soured milk and cheese*; no fresh-milk bonus |

Further checks outside §11: **spear** (only a "spear or knife tip" on a stela of
uncertain attribution, §9): no spearman. **Shield**: not in the dossier: none.
**Pig, chicken**: not in the herds: not trainable.

## 13. Hypotheses

Each item is not attested; the game shows it without any label.

| # | Element | Reasoning |
|---|---|---|
| H1 | **Optional mounted herder** (variant, off by default). Parent `template_unit_cavalry`; tech *Riding* (phase 3, Stock pen, 300 food 100 wood); a herder on a horse, trained at the pen, limit 5; dagger only (attack −60 % of a cavalry melee unit), HP −40 %, speed −15 % of vanilla cavalry, gathers meat only, vision +30 %. Default version without it: dogs and dart throwers fill the role | Five western Yamnaya individuals (3021–2501 BC) with rider traits (Trautmann) against several negative studies (§8); even its defenders say early riding had limited military use, hence a scout, not a soldier |
| H2 | Oxen pull the wagons | Cattle dominate the herds, a thill is attested; harness unknown (§8) |
| H3 | Mat tent shape and covering | Mats and hides attested, the dwelling is not (§3) |
| H4 | Feasting ground as a structure | The feasts are Anthony's reading of a bone deposit; no public building is known (§3) |
| H5 | Herding dogs used for herding and scouting | Dogs are attested as sacrifices only (§5) |
| H6 | Ritual elder as healer, Trepanation tech | Ritual is attested, healers are not; the trepanation case is cited through a source the dossier did not check (§7) |
| H7 | Hide garments and layered hides as armour | Clothing is not preserved; hides are available (§4) |
| H8 | Dart throwers throw by hand | Dart heads are attested, the delivery is not (§7) |
| H9 | Chief's bowman as an elite archer | Arrows are the commonest weapon; an elite archer class is not attested (§7) |
| H10 | Trade by wagon, Wagon convoys | Exchange is attested, its means are not (§5, §8) |
| H11 | Stelae as Yamnaya | Attributed to Yamnaya and Kemi-Oba; Anthony dates them 3300–2500 BC (§9) |
| H12 | Ancestor cult aura | Anthony's hypothesis (§9) |
| H13 | Gates and wall corners on the stone wall | Only wall lengths and heights are reported (§3) |
| H14 | Pit-house restricted to Valley camp territory | Pit-houses are attested only at Mikhailovka; the east had no settlements (§3) |
| H15 | Copper costs paid in stone and wood, not flint | Ore (malachite, azurite) is rock and smelting needs fuel (§5); flint stays for flint |
| H16 | Overgrazing at the scale of a pen | Shishlina reports soils degraded by repeated use of the pastures by the end of the period (§5); a pen's trickle wearing out in minutes and recovering when rested is the game's rendering of that cycle |
| H17 | Wagon camp extending the valley territory | Summer kurgan groups lie on plateaus 15–50 km from the valley ones (§4, §5); a camp joined to the home territory renders the "localized" cycle, not a separate settlement |

## 14. Art notes

**Buildings.**
- *Valley camp*: a hearth with a ring of mat tents and two pit-houses, a woodpile,
  an ochre-red painted mat hung as a screen, a wagon parked at the side; on a
  terrace above a river.
- *Wagon camp*: three or four wagons in a ring with mat tilts, tents between,
  a hearth; on open grass.
- *Mat tent*: low tent of reed mats and hides on a light frame (H3). Mats
  painted with red, white and black stripes and curves (§6).
- *Pit-house*: sunken floor, low earth bank, timber and reed roof (§3).
- *Store pits*: lidded pits, a covered woodpile, a stack of stone and flint
  nodules.
- *Stock pen*: wattle and post fence. **Woikos's pen actor** fits after a
  retexture (steppe grass, no Linear Pottery longhouse beside it).
- *Feasting ground*: hearths, spits, a heap of cattle skulls and bones, mats on
  the ground (§3).
- *Smith's hearth*: stone anvil, heavy stone hammers, a round clay crucible,
  two-piece moulds, ore mortars (§5, §6; Lebedi I kit for the look of the
  tools).
- *Exchange ground*: wagons and bundled hides at a ford.
- *Kurgan*: round turf mound 15–40 m across, low (0.5–3 m), with a ditch and
  stone circle once *Cromlechs and ditches* is researched (§9). The *Great
  kurgan* is the same at 2–3 times the scale, with small mounds at its foot.
- *Carved stela*: stone slab 1–2.4 m with a face, belt, necklace, hair down the
  back, a bow, a mace and axes in relief (§9; Kernosovka type).
- *Ditch and bank*: an earth bank behind a ditch.
- *Dry-stone wall* and *Walled central place*: grey dry-stone walls to 2.5 m on
  a hill shelf, stone-founded houses inside (§3).

**Units.**
- *Everyone*: hide and fur tunics, leggings, leather (§4 hypothesis); no woven
  cloth. Hair long, falling down the back, sometimes braided at the neck (§4,
  stelae). Ornaments: silver or copper spiral hair rings at the temple,
  hammer-headed bone pins, canine-tooth pendants (§4). Red ochre on skin for
  the Ritual elder.
- *Herder*: men and women, a staff or shepherd's crook (stelae, §4), flint knife.
- *Archer*: self bow, quiver of triangular flint-tipped arrows.
- *Axe-hammer warrior*: polished drilled stone axe-hammer.
- *Dart thrower*: a sheaf of darts with large leaf-shaped flint heads.
- *Mace-bearer*: copper club with a diamond section, or a dark-green porphyrite
  mace head.
- *Copper-axe warrior*: single-bladed sleeved copper axe, tanged copper dagger
  at the belt.
- *Heroes*: the Chief of Utyevka with gold rings; the Elder woman of Peschany IV
  with a bone spiral hair ring.
- *Ox wagon*: four solid wheels of two or three planks doweled together,
  50–80 cm; bed 1 m × 2–2.5 m; driver's box seat on vertical struts; tilt of
  painted reed mats; a pair of oxen on a pole (§6, §8). The **vanilla Germanic
  wagon actor** can supply proportions only: its wheels must be replaced by
  solid plank wheels (no spokes, §11).

**Fauna**: vanilla cattle, sheep, goat and dog exist; vanilla also has
`fauna_horse` and `fauna_horse_pony` (the brief's list omits horse; the pony
model is the closer match to a steppe horse). No pig, no chicken, no donkey.

**Reusable from Woikos**: the pen; the work camp (for Store pits); the
palisade is **not** used (ditches and stone walls instead); the longhouse and
granary are **not** used. The Linear Pottery unit actors can lend bodies and
animations but not clothing (linen and LBK ornaments are wrong here).

## 15. Open questions

1. **Arsenical copper as "copper"**: this design takes it as copper (one
   imported late tech, §2). If the project rules otherwise, *Arsenical copper*
   disappears and the copper champions lose 50 % of their tech bonus; the
   culture still passes on clean Kargaly copper.
2. **Mounted herder (H1)**: include the optional variant, or keep the
   civilisation strictly on foot?
3. **Pen limits**: 2 + 2 per camp is a guess; measure the dairy economy in
   self-play against the field economies of farming civilisations, and whether
   pens snowball (how often the player with more camps at 12 minutes wins).
   The limits stay tied to camps (`LimitChangers`) because the herds follow
   the camps; none grows with a technology.
4. **Overgrazing values** (5 minutes of grace, −10 % per minute, floor 60 %,
   recovery 20 % per minute): tune in self-play so that rotating two pens per
   camp is worth the clicks without being mandatory micro.
5. **Rooted kurgans** could become cheap territory anchors in team games: watch
   kurgan spam; a `Kurgan` limit per camp is the fallback.
6. **Code and engine checks before building.** Overgrazing needs a JavaScript
   component (a pen trickle that decays with use and recovers when empty).
   Arsenical copper multiplies other technologies' bonuses, which needs either
   a JavaScript modifier or the bonuses restated in its own data. Data checks:
   `TerritoryInfluence/Root` is read from any entity by `CCmpTerritoryManager`,
   so a rooted temple needs data only; confirm a corral parent accepts
   `ResourceDropsite`. No mechanic here needs a change to the C++ engine.
7. **Grain plot**: one plot per Valley camp follows Anthony for the west; Kaiser
   doubts any grain. Drop it entirely if play shows the civilisation fine
   without.
8. **Window edges**: Turganik layer 5 and the Repin phase are Yamnaya for some
   authors, pre-Yamnaya for others (§12); the design uses only finds inside
   3300–2600 BC.

### AI adaptations

Needed in the mod's copy of Petra; the game is not shaped around them.

- **Champions without metal**: the copper champions cost stone and flint
  (H15); Petra's champion planning must budget those instead of `metal`.
- **Pens as the food economy**: Petra must treat Stock pens as food dropsites,
  keep them garrisoned with animals, slaughter surplus for meat, and move herds
  to a rested pen when overgrazing sets in.
- **Wagons as dwellings and dropsites**: Petra must count Ox wagons with
  *Painted mat tilts* as housing and park them by resources, and protect them
  as it protects houses.
- **No towers**: Petra's defence must rely on the Valley camp, the Walled
  central place, archers and garrisoned kurgans.
