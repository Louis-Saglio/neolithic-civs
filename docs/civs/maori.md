# Māori (North Island, AD 1500–1769)

Design of the Māori civilisation, built from the research dossier
[../research/maori.md](../research/maori.md) (cited below as §n). It follows
the format in [README.md](README.md). Stats and costs are given relative to the
vanilla 0 A.D. 0.28 parent template; every parent named here exists in
`binaries/data/mods/public/simulation/templates/`.

The civilisation is the **North Island horticultural chiefdom** the dossier
recommends (§2, caveat 1): Northland, Tāmaki/Auckland, Waikato, Bay of Plenty,
Hawke's Bay, between the first pā (c. 1500) and Cook's landfall (1769). The
South Island hunters and the moa-hunter phase are outside it.

---

## 1. Identity

A people of hill-forts, gardens and canoes. The Māori player builds open
hamlets (kāinga) for the economy and earthwork hill-forts (pā) to hold the
land, the stored kūmara and the people when war comes. The economy rests on
three legs instead of farming plus herding: **kūmara gardens** that wear out,
fall to bracken and must be re-dug (fallow), **fern-root grounds** that never
run out but yield little, and **the sea** (fishing canoes, shellfish, fowling). There is
no livestock: the only domestic animal is the small dog, the kurī, which
scouts and helps hunt. The army has **no bow and no sling**: it fights hand to
hand with spears, short clubs and hardwood staffs, backed by short-range dart
and stone throwers. What it lacks at range it gets back in close combat, in
capturing buildings and the people inside them, in earthworks that cost only labour, and in **war canoes**
that carry raiding parties along the coast faster than any army walks.

- **Strengths**: the strongest melee infantry of its phase; cheap and very
  tough earthworks; the Pā, a fortress that also roots territory, stores food
  and shelters the women; fast sea mobility and a rich fishing economy;
  strong capture.
- **Weaknesses**: the weakest ranged force (no bow or sling: short-range darts
  and thrown stones only); no shields, so low base armour; no livestock and no
  market (barter only in a degraded form); gardens that exhaust; healers only
  from phase 2; a land-only map strips away the canoe half of the economy and
  of the army.

Play pattern: an early fishing and garden economy defended by palisades, a
phase 2 built around the first pā and ditch-and-bank lines, then a phase 3
push with champions, heroes and war canoes. Against ranged-heavy civilisations
the Māori close the distance (fast unshielded infantry, war-canoe landings) or
make them come to the pā.

---

## 2. Phases

| Phase | Name | Window | Content | Basis |
|---|---|---|---|---|
| 1 | **Kāinga** (open hamlets) | c. AD 1500 | Unfortified hamlets on flat land, kūmara gardens in mounds behind reed fences, fern-root grounds, fishing canoes, shellfish and fowling; palisades; citizen-soldiers with spear, club, darts and stones. | §3.1, §5, §7.2 |
| 2 | **Pā** (hill-forts) | 16th–17th c. (Maungarei main occupation 1580–1660) | The Pā, ditch-and-bank earthworks, fighting stages, roofed kūmara pits on terraces, the pātaka (raised storehouse), war canoes and trading canoes, huata crews, tohunga healers, war captives. | §3.2, §3.4, §8, §10 |
| 3 | **Iwi** (the tribe at its height) | c. 1650–1769 | The land-war cycle seen in the Bay of Islands from c. 1650; layered pā (Station Bay), stone-faced banks; champions with taiaha, tewhatewha and patu in pauku cloaks; heroes; dog-skin cloaks, pounamu weapons and ornaments, tā moko; woven sails; the terraced volcanic cone as wonder. | §3.2, §4.2, §4.4, §5.6, §7.1, §8 |

Phase requirements follow vanilla (`phase_town_generic`: 5 Village-class
structures; `phase_city_generic`: 3 Town-class structures). The Pā counts as a
Town structure, so a Māori player usually reaches phase 3 through one Pā, the
Pātaka and a Carvers' shelter.

Phase names use the real Māori words *kāinga*, *pā* and *iwi* (§3.1, §2, §21
in the dossier's sources); the GUI can show the English gloss beside them.

---

## 3. Start

| Vanilla start | Māori start | Reason |
|---|---|---|
| Civic centre | **Kāinga** | §3.1 |
| 4 women | **4 Women** | §5.4 (shellfish and gardens largely women's work) |
| 2 melee + 2 ranged infantry | **2 Spear warriors, 2 Dart throwers** | §7.2 |
| 1 cavalry (scout, hunter) | **1 Kurī** (scout dog) and **1 Fowler** (hunter) | §5.3; no riding (§11) |

On maps with water the start is the same; the player builds the Waka landing
in phase 1 as usual (it is cheaper for this civ, §7 bonus 3).

---

## 4. Buildings

17 buildable structures (counting the three pieces of each wall set as one).
"Village/Town/City" is the phase class.

| Building | Role (vanilla parent) | Phase | Trains / researches | What sets it apart | Basis |
|---|---|---|---|---|---|
| **Kāinga** (hamlet) | Centre (`template_structure_civic_civil_centre`) | 1 | Women, Spear warriors, Club warriors, Dart throwers, Kurī; phase techs, Seasonal round, Kurī at night, Hapū | An open hamlet, not a fort: HP −20 %, default arrows 6 → 3 (darts and stones), garrison 20 → 15. Cost: no flint; 300 wood, 150 stone (vanilla 300 wood, 300 stone, 250 metal), so expanding is cheap but each kāinga is easy to take: the Pā is what holds land. | §3.1, §3.3 |
| **Wharepuni** (sleeping house) | Housing (`template_structure_civic_house_big`) | 1 | Sunken floors, Several families, Flax mats and fern bedding | +10 pop (big-house model: one house for several families); garrison 0 → 5 (women and children shelter). Build time +10 % (sunk floor, banked walls). Low silhouette with a front porch. | §3.3 |
| **Rua kūmara** (kūmara pit) | Food dropsite (`template_structure_economic_farmstead`) | 1 | Garden technologies | Accepts food only; a roofed semi-sunken pit, footprint −30 %, HP −30 %, cost −25 %. Also the place where an exhausted garden is re-dug cheaply after *Roofed storage pits*. | §3.4, §5.1 |
| **Whata** (drying platform) | Food dropsite (`template_structure_economic_farmstead`, no field techs) | 1 | Drying racks, Snares and troughs, Birds preserved in fat | Small (cost −50 %, footprint −50 %), accepts food only; meant for shores and forest edges: fish, shellfish, birds. Trains Fowlers. | §3.4, §5.3, §5.4, §5.5 |
| **Work floor** (stone and wood camp) | Wood, stone and flint dropsite (`template_structure_economic_storehouse`) | 1 | Adze and quarry technologies | Open work ground with hammerstones and grindstones, not a closed store: HP −25 %, cost −20 %. | §5.6, §6; form *hypothesis* |
| **Kūmara garden** | Crops (`template_structure_resource_field`) | 1 | — | **Wears out**: `ResourceSupply/Max` 2000 food instead of Infinity; when it is exhausted, bracken takes over and the garden turns into a Fern-root ground on the same spot, owned by the same player (JavaScript component: replace the entity on exhaustion). Gather rate +10 % over vanilla grain (sandy soils, weeded mounds), cost −20 % wood, 4 gatherers (vanilla 5). Re-digging is the damper on the food economy. | §5.1 (cropped about 3 years, then bracken took over exhausted plots) |
| **Fern-root ground** (aruhe) | Crops (`template_structure_resource_field`) | 1 | — | Infinite supply, but new subtype `food.root` (a data entry in the resource definitions) gathered at 70 % of the vanilla grain rate. Costs only 50 wood, builds 50 % faster. Also left behind by every exhausted Kūmara garden. **Re-digging**: once it has lain 3 minutes as fern ground (the fallow rest), it can be turned back into a Kūmara garden for the garden's cost and build time (vanilla `Upgrade`; the rest timer is part of the garden component). The safe, poor staple. | §5.1 (bracken on fallow ground, hard to clear), §5.2 |
| **Waka landing** | Water (`template_structure_military_dock`) | 1 | Fishing canoe; War canoe and Trading canoe (phase 2); canoe technologies | Cost −25 % (civ bonus); a beach with a canoe shed and net heaps; food dropsite as vanilla. | §5.4, §8 |
| **Palisade** | Defence (`template_structure_defensive_palisade` set) | 1 | — | Stout posts with rails; HP +15 % (vanilla palisade is the light wall). | §3.2 |
| **Gateway** | Defence (`template_structure_defensive_wall_gate`, palisade set) | 1 | — | "Narrow gap": width −30 %, HP +20 %. | §3.2 |
| **Weapon school** (para whakawai ground) | Military training (`template_structure_military_barracks`) | 1 | Citizen-soldiers; training technologies | An open practice ground with racks and a shelter, cost −20 %, HP −30 %. Does not train Huata crews (Pā only). | §7.3 (ethnographic); form *hypothesis* |
| **Ditch and bank** | Defence (new wall set from `template_structure_defensive_wall_long/medium/short`, no towers) | 2 | — | **Costs no resources**, only labour: build time ×2.5 of a stone wall segment. HP −30 % vs stone wall, but crush resistance as stone wall and +50 % hack resistance (earth does not chop). Not walkable, not garrisonable, blocks movement. Max length per segment as stone wall. | §3.2 |
| **Fighting stage** | Defence tower (`template_structure_defensive_tower_sentry`) | 1 | — | A raised platform rather than a tower: range −25 %, damage 50 % pierce / 50 % crush ("darts and stones"), garrison 3 → 5, wood only. Each garrisoned Dart or Stone thrower adds an arrow. Ideally placed against a palisade (see open questions). | §3.2 |
| **Pātaka** (raised storehouse) | Prestige and exchange (`template_structure_special_library`) | 2 | Prestige technologies; **degraded barter** | Limit 1. Gives the Barter class with sell prices −20 % (gift exchange, §7 missing roles). Required for phase 3 in practice (Town class). Carved bargeboards. | §3.4, §5.1, §5.6 |
| **Carvers' shelter** | Craft (`template_structure_military_forge`) | 2 | Weapon and armour technologies | Open-sided shelter where carvers work on frames and weapons; HP −20 %. | §6, §7.2; form *hypothesis* |
| **Pā** (hill-fort) | Elite + territory root + food store + refuge (`template_structure_military_fortress`) | 2 | Huata crews, Tohunga; Champions and Heroes (phase 3); fort, healer and captive technologies | `TerritoryInfluence/Root` true (as `template_structure_civic_civil_centre_military_colony`), so it holds land on its own; food dropsite (kūmara pits inside); garrison 20 → 30 and accepts Support units (refuge); default arrows 10 → 6, +1 per garrisoned Soldier. HP −15 %, cost: wood and stone only (−30 % total), build limit 4. Built in own territory only (the fortress rule). In phase 2 it trains only Huata crews and Tohunga. | §3.1, §3.2, §3.4 |
| **Terraced cone** | Wonder (`template_structure_wonder`) | 3 | — | See §9. | §3.2, §9, §10 |

Not built: corral, market, temple, arsenal, stone tower, stone wall, stable,
range, embassy (see §10).

Territory: no camp or dropsite stands outside the player's own territory. The
Kāinga, the Palisade and Gateway, and the Waka landing keep the rules every
civilisation's centre, palisade and dock have in vanilla; the Pā, though a
territory root, keeps the fortress rule (own territory only), so it holds and
widens land the player already has rather than leaping ahead.

---

## 5. Units

19 units: 18 trainable, plus the War captive, which is taken in war, not
trained. "CS" = citizen-soldier (gathers and fights).

| Unit | Role (vanilla parent) | Weapon | Phase | Where | What sets it apart | Basis |
|---|---|---|---|---|---|---|
| **Woman** | Support worker (`template_unit_support_female_citizen`) | — | 1 | Kāinga, Wharepuni (after *Several families*) | Shellfish (`food.fruit`) rate +15 %, garden rate as vanilla grain. Builds earthworks +25 % faster (civ bonus 2). Waist garment, flax cape, chin moko. | §4.2, §4.4, §5.4 |
| **Fowler** | Hunter (`template_unit_support_civilian`) | Long bird spear | 1 | Whata, Kāinga | `food.meat` rate +40 % vs vanilla civilian, other rates −30 %; speed +10 %, vision +20 %. Cannot fight beyond self-defence (vanilla civilian). Fills cavalry's hunting role. | §5.3 |
| **Kurī** | Scout dog (`template_unit_dog`) | Bite | 1 | Kāinga | Small (13–15 kg): HP −50 %, attack −60 %, ×3 bonus vs fauna, vision +25 %, speed as war dog (×1.5). Cost 40 food, limit 5. Not a war dog: scouts and runs game down for Fowlers. | §5.3 |
| **Spear warrior** (tao) | Melee CS (`template_unit_infantry_melee_spearman`) | Tao, 1.5–1.8 m spear | 1 | Kāinga, Weapon school | **No shield**: hack and pierce armour −2; attack +10 % and speed +8 % in exchange. Same cost as vanilla. | §7.2 |
| **Club warrior** (patu) | Melee CS (`template_unit_infantry_melee_maceman`) | Wooden patu with wrist thong; mat or cloak on the other arm | 1 | Kāinga, Weapon school | No shield (pierce armour −2, hack −1); repeat time −15 % (short, fast blows); capture attack +20 %. Main building-taker. | §7.2, §7.3 |
| **Dart thrower** | Ranged CS (`template_unit_infantry_ranged_javelineer`) | Kōpere darts, tete thrown spears | 1 | Kāinga, Weapon school | Range −10 % (27 m); wood cost −10. The only pierce ranged unit. | §7.2 |
| **Stone thrower** | Ranged CS (`template_unit_infantry_ranged_slinger`) | Hand-thrown stones | 1 | Weapon school | **No sling**: range −45 % (≈25 m), damage turned mostly crush (pierce −70 %, crush ×4), stone cost 30 → 15. Weak in the field, good from fighting stages and against buildings. | §7.3, §3.2, §11 |
| **Huata crew** | Defensive pike (`template_unit_infantry_melee_pikeman`) | Huata, 3.5–4 m spear held by several men | 2 | Pā | One entity = a crew; **population 2**, cost ×1.8 of pikeman, HP +80 %, range 8 → 11 m, pierce attack +30 %, speed −15 %, does not gather. Holds gates and breaches. | §3.2, §7.2 |
| **War captive** | Unpaid worker (`template_unit_support_slave`) | — | 2 | Taken in war (after *War captives*) | Not trained. An enemy Support unit (woman, civilian worker) killed by Māori infantry becomes a War captive of the Māori player at full health instead of dying, and enemy Support units garrisoned in a building the Māori capture come out as War captives (JavaScript component; in vanilla, units never change owner this way). Pop 0, limit 10; beyond the limit they die as usual. Gathers as vanilla slave; cannot build defences. | §2, §7.3 (prisoners, women and children, became slaves) |
| **Tohunga** | Healer (`template_unit_support_healer`) | Staff | 2 | Pā | Heal rate −10 %, HP +10 %; no temple to train it. | §9; healing *hypothesis* |
| **Taiaha warrior** | Champion (`template_unit_champion_infantry_spearman`) | Taiaha (point and flat blade) with kākā feathers and dog hair | 3 | Pā | Attack split hack 60 % / pierce 40 %; range +1 m; speed +8 %; no shield (pierce −2); cost flint +20 %. A man of rank: the taiaha "was not used by ordinary warriors". | §7.2 |
| **Pauku warrior** | Champion (`template_unit_champion_infantry_maceman`) | Patu ōnewa (stone) or patu paraoa (whalebone); twined pauku cloak | 3 | Pā | Pierce armour +3, hack −1 (cloak "impenetrable"); repeat time −15 %; capture attack +30 %. The anti-ranged shock troop. | §4.2, §7.2 |
| **Tewhatewha warrior** | Champion (`template_unit_champion_infantry_axeman`) | Tewhatewha (axe-shaped staff with feather tuft) | 3 | Pā | Aura *Signal*: infantry within 25 m walk +8 %. Attack −10 % vs vanilla champion axeman to pay for it. | §7.2 |
| **Ariki** (paramount chief) | Hero (`template_unit_hero_infantry_maceman`) | Mere pounamu | 3 | Pā | §8 | §2, §7.2 |
| **War leader** (rangatira of the war party) | Hero (`template_unit_hero_infantry_spearman`) | Taiaha | 3 | Pā | §8 | §7.3 |
| **Tohunga of the war god** | Hero (`template_unit_hero_healer`) | — | 3 | Pā | §8 | §7.3, §9 |
| **Fishing canoe** (waka tētē) | Fishing (`template_unit_ship_fishing`) | — | 1 | Waka landing | Gather rate +10 % (civ bonus 3), HP −15 %, cost −10 %. | §5.4, §8 |
| **Trading canoe** | Trade and small transport (`template_unit_ship_merchant`) | — | 2 | Waka landing | Trades between landings (obsidian and pounamu exchange); garrison 15 → 10, speed +5 %. | §5.6, §8 |
| **War canoe** (waka taua) | Transport and sea raider (`template_unit_ship_warship_arrow`) | Darts and stones of the crew | 2 | Waka landing | Garrison 30 → 40; **default arrows 0**: only garrisoned Dart and Stone throwers throw (1 each); speed +15 %; HP −30 % (no armour); cost wood +10 %, no flint. Carved prow and stern post, no outrigger. | §8, §7.3 |

Phase 1 roster: 4 citizen-soldiers (two melee, two ranged), as vanilla. All
infantry lack shields, which is the culture-wide rule that the civ bonuses
compensate (§7).

---

## 6. Technologies

58 technologies (including the two phase technologies). "Pattern" names the
vanilla technology whose mechanism is reused. Costs are indicative and follow
the vanilla pattern's level; flint stands for obsidian and traded pounamu.

### Kāinga (5)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Pā** (phase 2) | 1 | Phase 2. | `phase_town_generic` | §3.2 |
| **Iwi** (phase 3) | 2 | Phase 3. | `phase_city_generic` | §1, §7.1 |
| **Seasonal round** | 1 | Workers gather `food.fish`, `food.fruit`, `food.meat` +10 %. | `gather_wicker_baskets` | §3.1 (groups moved to fish, fowl, tend gardens), §5 |
| **Kurī at night** | 1 | Kurī vision +25 %, bonus vs fauna ×3 → ×4. | — | §5.3 (night hunting companions for kiwi and kākāpō) |
| **Hapū** | 2 | Kāinga and Pā population bonus +10, Kāinga batch time −10 %. | `pop_house_01` | §2, §3.1 (hapū of several hundred) |

### Wharepuni (3)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Sunken floors and banked walls** | 1 | Houses HP +25 %. | `tower_health`-like | §3.3 |
| **Several families under one roof** | 2 | Houses population +20 %; Wharepuni can train Women. | `pop_house_01`, `unlock_females_house` | §3.3 |
| **Flax mats and fern bedding** | 2 | Garrisoned units in houses and the Pā heal +1 HP/s. | `garrison_heal` | §3.3 |

### Rua kūmara (8)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Mounded planting** (puke) | 1 | Kūmara garden gather rate +15 %. | `gather_farming_plows` | §5.1 |
| **Reed fences and windbreaks** | 1 | Kūmara garden supply +25 % (2000 → 2500) before it falls to bracken. | — | §5.1 |
| **Digging and storing aruhe** | 1 | `food.root` gather rate +20 %. | `gather_wicker_baskets` | §5.2 (stored almost indefinitely) |
| **Kete and gourds** | 1 | Food capacity +5 for all workers. | `gather_capacity_basket` | §5.5 |
| **Gravel and sand soils** | 2 | Kūmara garden supply +50 %, gather rate +10 %. Cost includes stone. | `gather_farming_fertilizer` | §5.1 (plaggen soils, gravel, sand, charcoal) |
| **Taro hollows and yam beds** | 2 | Kūmara gardens accept 1 more gatherer. | — | §5.1 |
| **Roofed storage pits** | 2 | Re-digging a garden within 30 m of a Rua kūmara or Pā costs −50 % wood (stored seed tubers); a cost that depends on position needs a JavaScript component. | — | §3.4, §5.1, §3.2 (protecting stored food and seed) |
| **Stone rows and terraces** | 3 | Kūmara garden gather rate +15 %. | `gather_farming_fertilizer` | §5.1 |

### Whata (3)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Drying racks** | 1 | `food.fish` and `food.fruit` capacity +5; shellfish rate +10 %. | `gather_capacity_basket` | §5.5 (shellfish on flax cords, dried fish) |
| **Snares, perches and water troughs** | 1 | `food.meat` rate +20 %. | `gather_wicker_baskets` | §5.3 |
| **Birds preserved in fat** | 2 | `food.meat` capacity +10. | `gather_capacity_basket` | §5.3, §5.5 |

### Work floor (6)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Tahanga basalt adzes** | 1 | Wood rate +20 %. Cost wood + stone (no flint). | `gather_lumbering_ironaxes` | §5.6 |
| **Beach-cobble hammerstones** | 1 | Stone rate +20 %. | `gather_mining_wedgemallet` | §5.6 |
| **Nearby obsidian sources** | 1 | Flint (obsidian) rate +20 %. | `gather_mining_servants`-like | §5.6 (late period: nearer offshore sources) |
| **Greywacke and nephrite adzes** | 2 | Wood rate +20 %. | `gather_lumbering_strongeraxes` | §5.6 (late adzes, [35]) |
| **Fire-and-water splitting** | 2 | Stone rate +20 %. | `gather_mining_shaftmining` | §5.6 |
| **Flax carrying kete** | 2 | Wood, stone and flint capacity +5. | `gather_capacity_basket` | §5.5, §6 |

### Carvers' shelter (7)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Woven mat on the forearm** | 2 | Infantry hack armour +1. | `soldier_resistance_hack_01` | §7.2 |
| **Maire and rātā hardwoods** | 2 | Melee infantry attack +15 %. | `soldier_attack_melee_01` | §5.6, §7.2 |
| **Bone and stingray points** | 2 | Dart throwers and Dart-arrows of canoes and stages: pierce +15 %. | `soldier_attack_ranged_01` | §7.2 (tete with detachable point) |
| **Twined fighting cloaks** | 2 | Infantry pierce armour +1. | `soldier_resistance_pierce_01` | §4.2, §7.2 (pauku) |
| **Patu ōnewa** | 3 | Melee infantry attack +15 %; costs stone, research time ×1.5 (a stone patu "may have taken well over a year"). | `soldier_attack_melee_02` | §7.2 |
| **Whalebone weapons** | 3 | Champions attack +10 %. | `soldier_attack_melee_03` | §7.2, §5.3 (bone from strandings) |
| **Selected throwing stones** | 3 | Stone throwers crush +20 %. | `soldier_attack_ranged_02` | §7.3; *hypothesis* (stone selection is attested for hāngī stones, §5.5) |

### Weapon school (5)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Running drills** | 1 | Infantry walk speed +5 %. | — | §7.3 (boys practised running) |
| **Footwork and guards** | 2 | Citizen-soldiers are trained with +50 % of the XP needed for Advanced rank. | `unit_advanced`-like | §7.3 (para whakawai) |
| **Stick parrying** | 2 | Melee citizen-soldiers HP +10 %. | — | §7.3 |
| **Stone throwing from boyhood** | 2 | Stone throwers range +10 %, spread −20 %. | `archer_attack_spread` | §7.3 |
| **Hokowhitu** (companies of 140) | 3 | Batch training time −15 % at Weapon school and Pā. | `barracks_batch_training` | §7.3 |

### Pā (10)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Scarped slopes** | 2 | Pā and Fighting stages HP +20 %. | `tower_health` | §3.2 |
| **Fighting stages over the gates** | 2 | Fighting stage default arrows ×1.5. | `tower_watch` | §3.2 |
| **Huata over the palisade** | 2 | Huata crews attack +15 %, range +1 m. | — | §3.2, §7.2 |
| **Watching gong** | 2 | Pā and Fighting stage vision +20 %. | `outpost_vision` | §3.2 ([12], a 1966 encyclopedia entry) |
| **Karakia over the wounded** | 2 | Healers heal rate +25 %. | `heal_rate` | §9; *hypothesis* for the healing effect |
| **War captives** | 2 | Māori infantry take enemy Support units as War captives (see Units). | — | §2, §7.3 |
| **Stone-faced banks** | 3 | Ditch and bank HP +25 %; costs stone. | — | §3.2 (Bay of Islands, Taranaki) |
| **Fall-back zones** | 3 | Pā capture points +30 %, garrison +10. | — | §3.2 (Station Bay, Motutapu) |
| **Guardian stone** | 3 | Pā capture-point regeneration +50 %, territory decay −50 % around Pā. | — | §9 (stone holding the pā's mana under a corner post) |
| **Lore of the tohunga** | 3 | Healers heal range +30 %. | `heal_range` | §9 (ahurewa tohunga, whare wānanga) |

### Pātaka (5)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Carved bargeboards** | 2 | Kāinga, Pā and Pātaka capture points +20 %. | — | §3.4 (signs of tribal wealth), §6 |
| **Pounamu from the south** | 2 | Trading canoe gain +20 %; barter sell penalty −20 % → −10 %. | `trade_gain_01` | §5.6 (pounamu replaces obsidian as long-distance trade good after 1500) |
| **Kahu kurī** (dog-skin cloaks) | 3 | Champions and heroes HP +15 %. Cost includes 300 food (dogs). | — | §4.2, §5.3 |
| **Mere pounamu** | 3 | Champions attack +10 %; Ariki aura range +20 %. | — | §5.6, §7.2 (mere as mark of rank) |
| **Tā moko** | 3 | Soldiers need −20 % XP to rank up. | — | §4.4; link to rank is a *hypothesis* (moko marks status) |

### Waka landing (6)

| Technology | Phase | Effect | Pattern | Basis |
|---|---|---|---|---|
| **Composite hooks** | 1 | Fishing rate +15 %. | `fishing_boat_gather_rate` | §5.4 |
| **Great seine nets** | 2 | Fishing canoe capacity +50 %. | `fishing_boat_gather_capacity` | §5.4 (nets 400–500 fathoms) |
| **Trolling lures and pumice floats** | 2 | Fishing rate +15 %. | `fishing_boat_gather_rate` | §5.4 |
| **Mortise-and-tenon hulls** (haumi) | 2 | Ships HP +20 %. | `ship_health` | §8 |
| **Top-strakes** (rauawa) | 2 | War canoe garrison +10. | — | §8 |
| **Woven sails** | 3 | Ships speed +15 %. | `ship_movement_speed` | §8 ([45]; see §13) |

Total: 5 + 3 + 8 + 3 + 6 + 7 + 5 + 10 + 5 + 6 = **58**.

Gaps by design: no tower-range line beyond the fighting stage (no stone
towers), no ranged line 03 (no bow to improve), no siege line, no cavalry
techs, no market trade line, no wheel or cart capacity (`gather_capacity_carts`
is absent: no wheel, §11).

---

## 7. Civilisation bonuses

1. **Kāinga and pā.** The Pā is a territory root, a food dropsite and a
   refuge (Support units garrison; garrison 30). People lived in open hamlets
   and retreated to the pā when threatened; the pā held the kūmara pits. *§3.1,
   §3.2, §3.4.* Damping: the Pā trains no citizen-soldiers and is capped at 4.
2. **Earthworks.** Ditch and bank costs no resources, only build time, and
   Women and citizen-soldiers build earthworks and palisades +25 % faster.
   *§3.2 (scarps, ditch with internal bank, palisade).* Damping: very long
   build time (×2.5 stone wall), phase 2, and earthworks cannot be garrisoned.
3. **People of the canoe.** Waka landing −25 % cost; fishing canoes +10 %
   gather rate; war canoes +15 % speed and 40 garrison. *§5.4 ("the chief
   business"), §8.* Damping: fish are finite; a land map gives nothing.
4. **Hand to hand.** Melee infantry +10 % attack and +20 % capture attack,
   paid for by no shields and no bow or sling. *§7.2 (all weapons hand-to-hand),
   §7.3 (tricks to enter pā).*

**Team bonus — Gift of kūmara**: allies gather from fields +5 %. *§5.1
(kūmara central to gift exchange).*

---

## 8. Heroes

Archetypes, not named individuals: no individual is known from burials in the
window, and the names in oral tradition belong to tradition, some of them after
1769 (§10). The words *ariki*, *rangatira* and *tohunga* are attested (§2,
§7.3, §9). One hero alive at a time, as vanilla.

| Hero | Parent | Auras / effect | Basis |
|---|---|---|---|
| **Ariki** (paramount chief), with mere pounamu and kahu kurī cloak | `template_unit_hero_infantry_maceman` | *Mana*: soldiers within 50 m attack +15 %. *Senior line*: all Pā and Kāinga capture points +25 % while he lives (hapū chiefs ranked by seniority under an ariki). | §2, §7.2, §12 item 9 (extent of ariki authority unknown) |
| **War leader** (rangatira leading the taua), with taiaha | `template_unit_hero_infantry_spearman` | *Haka*: infantry within 30 m attack +10 % and hack armour +1. *From the rear*: his own attack −30 % but HP +20 % (the war leader stood at the rear). *Taua by canoe*: a war canoe carrying him moves +20 % (garrison aura). | §7.3, §8 |
| **Tohunga of the war god** | `template_unit_hero_healer` | *Medium*: soldiers within 40 m capture attack +20 %. *Planting rites*: kūmara gardens within 40 m gather +20 %. Heals as vanilla hero healer. | §7.3 (tohunga as war-god medium), §9 (karakia at kūmara planting) |

The Tohunga hero makes the player choose between a war bonus and a garden
bonus by where he stands, which keeps the economic aura from becoming a passive
global boost.

---

## 9. Wonder

**Terraced cone** — a whole volcanic cone reshaped into terraces, with kūmara
pits, houses and a fortified summit (tihi), on the model of Maungarei
(Mt Wellington) and the Auckland cones. The dossier names the pā terraces "the
monuments of the period" and the Auckland cones "spectacular" terraced
landscapes (§9, §10, §3.2).

- Parent `template_structure_wonder`; footprint +30 % (a hill, not a building),
  cost mostly wood and stone with a large food share (labour fed by the
  gardens), no flint beyond vanilla's share.
- Territory root, food dropsite, garrison 50 accepting Support units, default
  arrows 8 (+1 per garrisoned Soldier).
- Population bonus as vanilla wonder; research there the vanilla wonder
  population technology (`wonder_population_cap`), renamed *The cone's
  terraces filled*.
- Why not a carved meeting house: the large carved house (wharenui) is
  mid-19th century (§3.4, §11). Why not a giant canoe: a canoe is a unit, and
  the war canoe already carries that identity.

---

## 10. Missing roles

| Role | Status | Compensation |
|---|---|---|
| **Livestock (Corral)** | Absent: only the dog, a minor food source; pigs and chickens never established (§5.3, §11). | Fishing (bonus 3), finite but productive gardens that fall back to fern ground, infinite fern-root grounds, Fowlers and Kurī for hunting, shellfish for Women. |
| **Cavalry** (scout, hunt, raid) | Absent (§11). | Kurī scout; Fowler hunts; War canoe raids along the coast; unshielded infantry is fast (+8 % spear, *Running drills*). |
| **Bow and sling** (long-range infantry) | Absent: "no bow and arrow or stone-tipped projectiles of any kind" (§7.2, §11). | Degraded mode: hand-thrown darts and stones at short range; fighting stages; Pauku warriors (pierce armour) to close on enemy archers; capture bonus. |
| **Temple** | No worship building attested (§9 describes rites, a guardian stone, tohunga, no shrine form). | Tohunga healers and the Tohunga hero at the Pā; healing in garrisoned houses and Pā (*Flax mats and fern bedding*). |
| **Market** | No market or marketplace (exchange was gift exchange and canoe-borne trade, §5.1, §5.6). | Degraded barter at the Pātaka (sell −20 %); Trading canoes between landings; *Pounamu from the south*. |
| **Siege engines** | Absent (none in any civ of the mod). | Club and Pauku warriors (crush, fast repeat), Stone throwers (crush), and the capture bonus: pā fell to tricks and assault (§7.3). |
| **Stone towers and walls** | No stone architecture; stone only faced banks (§3.2). | Fighting stage; Ditch and bank (high hack and crush resistance, free); *Stone-faced banks*. |
| **Arsenal, stable, range, kennel** | Not needed. | Kurī trained at the Kāinga. |

---

## 11. Common core

The Pacific core (New Guinea → Pacific) has a single member so far, so this
section separates what the Māori take from the **thin core shared by every
civilisation**, what they **propose for a future Pacific core**, and what is
**unique** to them.

**From the thin all-civilisation core** (README roles): centre, housing, food
dropsite, wood/stone/flint dropsite, field, citizen-soldiers melee and ranged,
support worker, healer, champions, heroes, palisade, dock, wonder, three
phases. The Māori fill all of them except livestock, market (degraded) and
temple (absent), as §10 explains.

**Proposed for the Pacific core** (each item attested in the Māori dossier;
the dossier also shows which Pacific items the Māori lacked, so the core can
only hold the intersection):

| Item | Māori evidence | Note for siblings |
|---|---|---|
| Root-crop garden of **taro and yam**, planted in mounds or hollows | §5.1 (taro in hollows, yams like sweet potatoes; six cultigens) | Kūmara is the Māori-specific crop; banana, breadfruit, coconut did not survive in NZ (§5.1), so they cannot be core items. |
| **Bottle gourd** as container | §5.1, §5.5 | — |
| **Dog** as the domestic animal | §5.3 | Pig and chicken are absent for the Māori (§5.3, §11): a core with them would exclude the Māori. |
| **Polished stone adze** (toki) and its gather-rate line | §5.6, §6 | Stone sources differ (basalt, greywacke, nephrite here). |
| **Canoe**: fishing canoe, war/transport canoe, paddles, woven sail | §8 | Outriggers were rare in NZ and double hulls scarce in the North (§8): the hull form must be per civ. |
| **Composite fishhooks, nets, shellfish gathering** | §5.4 | — |
| **Earth oven** (umu) cooking with heated stones; no pottery | §5.5, §11 | Use as art (kāuta, oven pits) and, if a sibling also lacked pottery, a shared absence. |
| Hand-to-hand weapon tradition without the bow | §7.2, §11 | Only if siblings also lacked the bow; otherwise Māori-specific. |

**Unique to the Māori**: kūmara at its climatic limit (finite gardens with
soil additions), fern-root ground, the Pā with ditch and bank and fighting
stages, the pātaka, loomless flax weaving and kahu kurī cloaks, pounamu,
taiaha/tewhatewha/patu/huata weapons, tā moko with chisels, the plank war
canoe without outrigger, the porch of the wharepuni (§13 of the dossier).

---

## 12. Anachronism check

Every row of the dossier's §11 "Absent technologies", checked against this
design.

| Absent item (§11) | In the design? |
|---|---|
| Wheel, wheeled vehicles | Absent. No cart, wagon or wheelbarrow tech; `gather_capacity_carts` and `gather_capacity_wheelbarrow` not used. |
| Draught or pack animals | Absent. The Kurī carries nothing; no mobile dropsite. |
| Domestic horse, riding | Absent. No cavalry, no stable. |
| Metal (copper, bronze, iron) | Absent. Flint (`metal`) stands only for obsidian/chert and traded pounamu; no metal weapon or tool. |
| Pottery | Absent. Containers are gourds and kete (*Kete and gourds*); cooking by earth oven. |
| Bow and arrow, sling, stone-tipped projectiles | Absent. Ranged units throw darts and stones by hand; fighting stage and canoe "arrows" are darts and stones; dart points are bone or stingray (attested for the tete), not stone. |
| Loom | Absent. Cloaks are finger-twined (*Twined fighting cloaks*, *Kahu kurī*); no weaving building. |
| Bark cloth (tapa) | Absent. |
| Boats and sail | Present (not absent): fishing, trading and war canoes; *Woven sails* in phase 3. |
| Writing | Absent. |
| Pigs, chickens, cattle, sheep, goats | Absent. No corral; no livestock. |
| Cereals, legumes | Absent. Fields are kūmara (with taro, yam) and fern root; the vanilla subtype `food.grain` is reused by the engine for kūmara gardens only as a code. |
| Alcohol, tobacco | Absent. |
| Large carved meeting house (wharenui) | Absent. Houses are low wharepuni; carved lintels only on leaders' houses (art, phase 3); the wonder is a terraced cone. |
| Muskets | Absent. |
| Potatoes, maize | Absent. |
| Plough, draught-animal farming | Absent. Garden techs are mounds, fences, soil additions, stone rows; `gather_farming_plows` is used only as a mechanism pattern, named *Mounded planting*. |

Other checks within the window: no moa or seal hunting as an economy (gone
before 1500, §5.3); no South Island moa-hunter village; pounamu reaches the
north only by trade (§5.6), hence a Pātaka technology and not a resource
deposit.

---

## 13. Hypotheses

Every element below is not attested as such in the dossier; each is a game
abstraction or a reasoned guess.

1. **Kūmara gardens wearing out into fern ground** (2000 food, then bracken):
   abstracts cropping for about three years, then fallow under bracken
   (§5.1); the 3-minute rest stands for 7–14 years of fallow. The numbers are
   balance values.
2. **Fern-root ground as a built field**: aruhe was dug from bracken stands,
   which took over exhausted plots (§5.1, §5.2). A built "field" is a gameplay
   form; the low rate reflects a poor but storable staple. Needs a new food
   subtype `food.root` (data).
3. **Work floor, Carvers' shelter, Weapon school as buildings**: the
   activities are attested (quarry roughing-out, carving teams, para whakawai
   schools; §5.6, §6, §7.3), the building forms are not. The para whakawai
   evidence is ethnographic and its date uncertain (§7.3).
4. **Pātaka as a research and barter building**: pātaka stored food, weapons,
   garments and showed tribal wealth (§3.4); the barter role is a degraded
   stand-in for gift exchange.
5. **Pā as territory root, food dropsite and refuge**: grounded in §3.1–§3.2
   (retreat to the pā, kūmara pits inside); combining three roles in one
   building is a design choice. Build limit 4 is a balance value.
6. **Ditch and bank costing no resources**: earthworks needed only digging
   tools and labour (§3.2, §5.1 tools); the cost-free form is a gameplay
   choice.
7. **Stone throwers as field troops**: stone-throwing is attested in training
   and from fighting stages (§7.3, §3.2), not in open battle.
8. **Huata crew as one 2-population entity**: the huata was held by several
   men (§7.2); one entity for the crew is an abstraction.
9. **Fowler as a distinct unit**: fowling with snares, troughs and long spears
   is attested (§5.3); a specialist unit is a design choice to fill the hunt
   role of cavalry.
10. **Kurī as scout**: kurī hunted with people at night (§5.3); scouting is an
    extension.
11. **Tohunga heals**: tohunga were experts and war-god mediums (§9, §7.3);
    healing is the 0 A.D. role mapped onto them.
12. **War captives taken from killed Support units**: prisoners, women and
    children, became slaves (§7.3); turning a unit at the moment it falls,
    and the limit of 10, are game forms.
13. **War canoe "arrows" from garrisoned throwers**: no source describes
    throwing from canoes; it is the only way the vanilla warship mechanism
    makes a canoe fight.
14. **Woven sails in phase 3**: the first observation is Forster's, 1773,
    four years after the window ends (§8 [45]); sails belong to the Polynesian
    canoe tradition generally ([44]), so their use before 1769 is inferred.
15. **Tā moko lowering promotion XP**: moko marked status and rank (§4.4); a
    mechanical link to experience is a game reading.
16. **Watching gong**: from a 1966 encyclopedia entry, not excavation (§3.2).
17. **Selected throwing stones**: by analogy with selected hāngī stones (§5.5).
18. **Team bonus Gift of kūmara**: kūmara in gift exchange is attested (§5.1);
    the effect on allies' fields is a game form.
19. **Phase dating**: phase 2 tied to the 16th–17th-century pā, phase 3 to the
    post-1650 war cycle (§3.2, §7.1); the war cycle itself is debated (§12
    item 2).
20. **All numbers** (percentages, limits, costs) are first-pass balance values.

---

## 14. Art notes

General: the window's material culture is Cook-era for phase 3 (§4, §6), but
many museum objects are late 18th–19th century; phase 1 should look plainer
(fewer carvings, fewer pounamu ornaments, archaic moko), phase 3 richer
(spiral carving, kahu kurī, hei tiki). Carving style: curved patterns and
spirals from 1500; serpentine and eastern square styles both recorded in 1769
(§6). Body paint red ochre (kōkōwai) and soot (§4.3).

### Units

| Unit | Looks | Source |
|---|---|---|
| Woman | Waist garment always (kilt-like or belt), flax rain cape with hukahuka strips, chin (kauae) moko; hair loose; shell or kete for shellfish; digging stick or weeding blade for gardens. | §4.2, §4.4, §5.1 |
| Fowler | Maro and belt, short cape; long bone-barbed bird spear (scale the 9 m spear down to ~4 m for readability); gourd of preserved birds at the belt. | §5.3, §5.5 |
| Kurī | Small fox-like dog, pricked ears, bushy tail, ~40 cm at the shoulder; white, black or mixed coats (cloak colour names imply both). | §5.3, §4.2 |
| Spear warrior | Maro or kilt and tātua belt, bare chest, topknot with two or three white feathers, facial moko; tao 1.5–1.8 m; no shield. | §4.2, §4.3, §7.2 |
| Club warrior | Same dress; wooden patu with wrist thong; folded mat or cloak wrapped on the other forearm. | §7.2 |
| Dart thrower | Light dress, dark tōī-fibre cape; bundle of darts and a tete. | §4.2, §7.2 |
| Stone thrower | Young man, maro, a flax kete of stones. | §7.3 |
| Huata crew | Three men holding one 3.5–4 m spear in line; cloaks. Needs a multi-figure actor (props on one body, or a special mesh). | §7.2 |
| War captive | Plain flax garment, no ornaments, cropped or unkempt hair. | §4.2, §4.3 |
| Tohunga | Cloak, unkempt hair (tapu), staff; no ornaments of war. | §4.3, §9 |
| Taiaha warrior | Kilt and belt, dog-skin war cloak (tapahu) or none; taiaha with carved head, red kākā feathers and dog-hair tuft; whalebone comb (heru). | §7.2, §4.3 |
| Pauku warrior | Thick twined pauku cloak hanging from the shoulders; patu ōnewa (grey stone) or patu paraoa (whitish whalebone). | §4.2, §7.2 |
| Tewhatewha warrior | Tewhatewha with a feather tuft through its hole; topknot with feathers. | §7.2 |
| Ariki | Kahu kurī (tōpuni: black body, white borders), mere pounamu (green), hei tiki and long pounamu ear pendant, heru comb, full facial moko, rei puta whale tooth. | §4.2, §4.3, §7.2 |
| War leader | Kahu kurī with dog-hair tassels (māhiti), taiaha, huia tail feathers in the hair. | §4.2, §4.3 |
| Tohunga of the war god | Kaitaka cloak with tāniko border, red ochre, staff; no weapon. | §4.2, §7.3 |
| Fishing canoe | Waka tētē: shorter, plain hull, protruding tongue at the bow; nets and pumice floats aboard. | §8, §5.4 |
| Trading canoe | Waka tētē, larger, kete and bundles. | §8 |
| War canoe | Waka taua: tōtara (kauri in the north) hull of three joined sections, top-strakes, carved openwork prow (tauihu, waka pītau) and tall stern post (taurapa), no outrigger; paddlers. Phase 3 variant with the Te Rā sail (≈4.5 × 2 m, woven harakeke, feather tufts, dog-skin and kākā-feather loops). | §8 |

### Buildings

| Building | Looks | Source |
|---|---|---|
| Kāinga | A cluster of low wharepuni, a kāuta (thatched roof on poles, walls of stacked wood) apart from the sleeping houses, oven pits, a whata, net heaps "thatched like haycocks". No palisade. | §3.1, §3.3, §5.4 |
| Wharepuni | 2.8 × 6 m plan with a 1.4 m porch on the short side, partly sunk, low walls banked with earth, gable roof thatched with raupō, low door, smoke vent, single central post; carved lintel (pare) and gable figure (tekoteko) only in phase 3 / leader variant. | §3.3 |
| Rua kūmara | Rectangular pit ~4 × 1.75 m, ~1 m deep, with a low pitched thatched roof just above ground, two posts on the long axis. | §3.4 |
| Whata | Raised thatched platform on poles; fish and shellfish strung on flax cords. | §3.4, §5.5 |
| Work floor | Ground with basalt boulders, beach-cobble hammerstones, wet sandstone grindstones (hōanga), roughed-out adze blanks, obsidian flakes, a lean-to. | §5.6, §6 |
| Kūmara garden | Rows or quincunx of small mounds ("little molehills"), taro in circular hollows, a reed fence about 50 cm high; phase 3 variant with stone rows. | §5.1 |
| Fern-root ground | Bracken patch with dug soil and heaps of rhizomes drying. | §5.2 |
| Waka landing | Beach with canoes drawn up, a canoe shed (*hypothesis*), drying nets. | §8, §5.4 |
| Palisade, Gateway | Stout posts several metres high with rails ("fenced round with rails"); gateway as a narrow gap. Height is not attested (§12 item 4). | §3.2 |
| Ditch and bank | Deep ditch on the outside, spoil bank on the inside; stone facing after *Stone-faced banks*. | §3.2 |
| Fighting stage | Raised timber platform over a palisade line or gateway, reached by a ladder. | §3.2 |
| Pātaka | Raised storehouse on posts, removable ladder, carved bargeboards and doorway (Te Kaha style, 1500–1800). Size not attested. | §3.4 |
| Carvers' shelter | Open-sided thatched roof on posts, a hull or post being carved, adzes and chisels, chips swept aside (never burned). | §6 |
| Pā | Hilltop or headland with scarped slopes, outer ditch and bank, palisade with fighting stages, narrow entrance, terraces with houses and roofed kūmara pits, a summit platform (tihi). | §3.2 |
| Terraced cone | A volcanic cone wrapped in terraces, roofed pits, houses, summit pā with two fortified high points (Maungarei). | §3.2, §10 |

### Reusable models

- **Woikos palisade**: reusable for the Palisade with taller posts and added
  horizontal rails; check the post spacing against the Banks engraving (§14
  of the dossier, [47]).
- **Woikos work camp**: base for the Work floor (swap props for adze blanks,
  hammerstones, grindstones).
- **Woikos pen**: its low fence can become the reed fence of the Kūmara
  garden.
- **Woikos longhouse and granary**: not usable (LBK forms, wrong scale and
  plan).
- **LBK unit actors**: share skeletons and animations; textures and props
  must be new (flax, dog skin, moko).
- **Vanilla fauna**: dog actors (`template_unit_dog` / `units/brit/war_dog`)
  are too large and mastiff-like; rescale and retexture for the kurī. Vanilla
  fish (`gaia/fish`) and whales (`fauna_whale_fin`, `fauna_whale_humpback`)
  fit; a stranded whale could be a map treasure (bone and food), since whales
  were used only when stranded (§5.3). There are **no New Zealand birds or fur
  seals** in vanilla: on a New Zealand biome, huntable birds (kererū, weka,
  ducks) need new models. No moa: extinct before the window.

---

## 15. Open questions

No mechanic of this design needs a change to the C++ engine. JavaScript
components: gardens that wear out into fern ground and the fallow rest
(Buildings), the position-dependent discount of *Roofed storage pits*
(Technologies), War captives taken from enemy units (Units).

1. **Pā as a territory root.** It makes the civ's identity (land held by
   forts) but lets a fortress expand like a civic centre. Alternative: a
   normal fortress plus cheaper Kāinga. To test in play.
2. **Gardens wearing out.** Is re-digging fun or tedious? Tune the supply
   (2000) and the fallow rest (3 minutes) in play.
3. **Fern-root ground** as a built field versus a gaia bracken resource on
   maps (which would depend on the map).
4. **Ranged weakness**: is short-range darts plus pierce-armoured champions
   enough against bow civilisations? Measure with AI self-play (win matrix).
5. **Fighting stage placement**: should it be part of the palisade set (a
   wall tower) so it can only stand on a palisade line? That would be truer
   to §3.2 but loses free placement.
6. **Huata crew**: a multi-figure 2-pop unit needs special art; simpler
   fallback is a single pikeman with a very long spear.
7. **Degraded barter at the Pātaka**: keep, or no barter at all?
8. **War captives**: is turning every killed enemy Support unit too strong
   against civilisations whose women gather far from home? A chance per kill
   (e.g. 50 %) or a lower limit are the levers.
9. **Map dependence**: shellfish (as `food.fruit` gaia) and New Zealand birds
   exist only on maps that place them; on generic maps the civ uses whatever
   fauna is there.
10. **Sails**: accept the 1773 observation for a window ending 1769 (§13
    item 14)?
11. **Phase names in Māori** (kāinga, pā, iwi) with English glosses, or
    English names only?
12. **A Pacific core with one member**: the proposed items (§11) wait for a
    second Pacific culture to be researched before the core is fixed in
    [cores.md](cores.md).

### AI adaptations

Changes needed in the mod's copy of Petra; the civilisation itself is not
shaped to suit the AI.

- **Gardens that wear out.** Petra builds fields once and keeps them. It must
  re-dig Fern-root grounds into Kūmara gardens after the fallow rest, keep a
  few Fern-root grounds as a safe base, and place gardens near a Rua kūmara or
  Pā once *Roofed storage pits* is researched.
- **The `food.root` subtype.** Petra's gatherer planning must know the new
  subtype and its lower rate, and weigh gardens against fern grounds.
- **No cavalry.** Hunt with Fowlers and Kurī and scout with Kurī, where
  vanilla Petra uses cavalry for both.
- **The Pā.** Build it as a territory root and food store, not only as a
  fortress; garrison Women in it (and in Wharepuni) when attacked; train
  Huata crews, champions and heroes there.
- **Earthworks.** Petra builds wall sets poorly. The mod's Petra digs Ditch
  and bank lines around its Pā (they cost only builder time) and stands
  Fighting stages on its palisade lines.
- **Canoes.** Load Dart and Stone throwers into War canoes, since an empty
  war canoe does not fight, and use them for coastal landings; train Fishing
  canoes early on water maps.
- **Huata crews.** Count their population of 2 and keep them at gates and
  breaches rather than in the field.
- **War captives.** Research *War captives* and raid enemy gatherers to take
  them; put captives to gathering.
- **Barter at the Pātaka.** Petra barters through any `Barter`-class
  building, but decides it can barter only once it owns a `Market`
  (`ai/petra/headquarters.js`); it must count the Pātaka and allow for its
  sell penalty.
