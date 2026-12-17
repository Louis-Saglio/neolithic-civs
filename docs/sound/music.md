# Music

What each civilisation plays, what it rests on, and how it is made. The
ground is each culture's language-and-music dossier in
[../research/language-and-music/](../research/language-and-music/). No
melody survives from the Neolithic: every track is an invention. What can
rest on evidence is the sound world, that is which instruments and which
uses of the voice a track is made of, and that is where the tracks stay
close to the dossiers.

## Direction

- **The culture's own instruments.** A track is made of the instruments the
  dossier finds in the culture's window, then of those it names as
  analogies (a neighbouring culture, a later phase of the same region), and
  of the voice and the body (clapping, stamping), which leave no trace. An
  instrument without any find is a hypothesis and is named as one below.
- **What the period lacked stays out:** strings, metal (bells, horns of
  metal, cymbals), keyboards, bagpipes, harps and lyres, modern drum kits and
  anything electronic. Where a dossier finds no drum (Linear Pottery,
  Cardial), the rhythm comes from feet, hands, sticks and rattles.
- **No modern folk tradition stands in for an ancient one:** the dossiers
  warn against presenting Slavic or Romanian folk melodies or overtone
  singing as Neolithic; the descriptions given to the music model avoid any
  modern region or genre.
- **Songs are sung in the civilisation's language:** the words come from its
  language sheet in this folder (Proto-Indo-European praise formulae for the
  Yamnaya, the Pre-Basque words of the Cardial lines, the invented words of
  Linear Pottery and Cucuteni–Trypillia), or are vocables.
- **Each civilisation sounds like no other:** a clay flute and no drum for
  Linear Pottery, clay drums and women's choirs for Cucuteni–Trypillia, men's
  chant, horn and frame drum for the Yamnaya, bone pipes and shell trumpets
  for the Cardial.

## When the game plays it

0 A.D. plays the tracks a civilisation lists in its
`simulation/data/civs/<civ>.json` (`Music`) for the player's civilisation:
`peace` tracks in turn, `battle` tracks while fighting goes on near the
player, and `victory` or `defeat` at the end. The menu keeps 0 A.D.'s music.

## Linear Pottery

Sound world ([dossier](../research/language-and-music/linear-pottery.md) §4, §6.3):

| Element | Evidence | Status |
|---|---|---|
| Clay vessel flute: shrill, breathy, with a chiff, five notes within about a major sixth (344–750 Hz on the replicas) | Brunn am Gebirge, the oldest LBK site and its Milanovce phase | attested (identification debated) |
| Voice, clapping, stamping | none possible | hypothesis |
| Rattling ornaments of shell (Spondylus) and bone | the ornaments are found; their use as rattles is not | hypothesis |
| Wooden clappers | none | hypothesis |
| Dry acoustics | measured in a replica longhouse | attested (replica) |
| Drums | none in the LBK; clay drums come 1,200 to 2,000 years later | left out |

Tracks: *Flute at Dawn* (solo flute), *Bean-pulling Song* (women's work song),
*Two Flutes over the Loess*, *Hearth Humming* (peace); *Stamp and Shout*,
*Signal Flutes* (battle); *The Houses Stand* (victory, a passage of the
*Bean-pulling Song*); *Lament for the Longhouse* (defeat).

## Cucuteni–Trypillia

Sound world ([dossier](../research/language-and-music/cucuteni-trypillia.md) §4, §6.3):

| Element | Evidence | Status |
|---|---|---|
| Clay rattle with pellets | a hollow figurine with nine pellets, early 4th millennium BC | attested object; its use as a rattle is not |
| Clay hand drums with a hide head | goblet and hourglass vessels read as drums by one specialist; central European goblet drums | hypothesis, by analogy |
| Bone whistles of cattle phalanges | Trypillia A, before the window | analogy (earlier phase) |
| Clay vessel or globular flute | Balkan Neolithic | analogy |
| Clay horn | a figurine holding a horn-like object (contested); a playable clay horn in Copper Age Hungary | hypothesis |
| Women's choir, call and response, ring dance | the Frumuşica ring of six women, open-mouthed figurines | hypothesis (a dance reading of a support) |
| Grinding querns as rhythm | querns in every house | hypothesis |

Tracks: *Ring Dance*, *Grinding Song*, *Painted Houses* (instrumental),
*Assembly Chant* (peace); *Clay Drums*, *Horn and Whistle* (battle); *Feast
of the Ring* (victory); *The Burning of the House* (defeat).

## Yamnaya

Sound world ([dossier](../research/language-and-music/yamnaya.md) §6, §7, §9):

| Element | Evidence | Status |
|---|---|---|
| Men's chant: lines of equal length, parallel phrases, the melody following the pitch accent of the words | the reconstructed metre and style of Proto-Indo-European poetry; the praise poet among the chief's clients | reconstruction (poetics), hypothesis (melody) |
| Praise formulae *ḱléwos ń̥dʰgʷʰitom* "imperishable fame", *ḱléwos wéru* "wide fame"; interjections *ō*, *wai* | reconstructed from matching Vedic and Greek formulae, and from the daughter languages | reconstruction |
| Bone tube or whistle with no finger hole | Khvalynsk, Volga steppe, a millennium earlier | analogy |
| Animal horn, skin frame drum | a conjecture of West's on Indo-European riddles (the horn, beside the bone flute and the skin drum); no find | hypothesis |
| Overtone singing, lyre, chariot imagery | not in the window | left out |

Tracks: *The Praise Singer*, *Horn over the Grass* (instrumental),
*Herders' Chant*, *Feast at the Mound* (peace); *Drive On* (battle);
*Imperishable Fame* (victory); *Dirge* (defeat).

## Cardial

Sound world ([dossier](../research/language-and-music/cardial.md) §4, §6):

| Element | Evidence | Status |
|---|---|---|
| End-blown pipes of single vulture and eagle bones, 69–233 mm, read as panpipe tubes | Cova de l'Or, Alicante, Cardial layer | attested (function debated) |
| Circle dance with raised, linked hands and feather headdresses | a Cardial pot from the same cave | attested (the authors' reading) |
| *Charonia* shell trumpets: loud, about 395–470 Hz with the octave and fifth above, for signals | Catalonia, 4690–3800 BC | analogy (same region, later) |
| Rattles of shell and bone, clapping, stamping | none | hypothesis |
| Cave and shelter reverberation | painted shelters chosen for their acoustics, date disputed | hypothesis |
| Drums | none found | left out |

Tracks: *Vulture-bone Pipes*, *Linked Hands* (dance song), *Shell Horns
over the Sea* (instrumental), *Shore Song* (peace); *Shell Alarm* (battle);
*Dance of the Feathers* (victory); *Cave Lament* (defeat).

## Making

`tools/music_tracks.json` holds each track: its civilisation, when it
plays, its title, its length, the description given to the music model,
the lyrics of songs, and the seed (or, for a passage of another track, the
track and the start). `tools/build_music.py` has each track generated by
**ACE Music v1 Flash** (an open-weight music model, run locally through
audio.cpp), keeps the takes in `tools/.music-cache/` (not committed), sets
them to the loudness of 0 A.D.'s music and writes them to
`audio/music/neolithic/<civ>/`, with the civilisation's `Music` list. The
output is committed.

A music model renders a "clay flute" or a "bone pipe" with the sounds it
learnt from modern recordings (ocarinas, whistles, panpipes): the timbre is
an approximation and the measured pitches of the finds are not imposed. It
also drifts towards modern styles: a conch or an animal horn tends to bring
a brass band with it, a fast war dance a drumline or techno, a short
celebration a pop jingle. The descriptions therefore ask for a raw outdoor
field recording and name the only sounds wanted. Each track was generated
one to four times, rewording the description after a failed take, and the
take kept is one that an AudioSet sound classifier and a music-description
model heard without string, keyboard, brass-band, metal or electronic
sound. A track with no such take was left out: the Yamnaya and the Cardial
have one battle track each, and Linear Pottery's victory is a passage of a
peace track.

ACE Music claims no rights in what it generates (its licence, §6). The files
are marked as AI-generated in their metadata.
