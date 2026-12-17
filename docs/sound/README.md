# Voices and music

What the people of each civilisation say, and how it is made. The ground is
each culture's language-and-music dossier in
[../research/language-and-music/](../research/language-and-music/); a sheet
here turns it into the lines the units speak, and `tools/build_voices.py`
turns the sheet into the game's sound files. The civilisations' music, on the
same ground, is in [music.md](music.md).

## What a sheet holds

- **Status of the language.** A *reconstruction* follows a scholarly
  reconstruction of a language the culture may have spoken; an *invention* is a
  language made for the game in the sound-world the dossier describes. Each line
  is marked:
  - **attested**: a form or sentence given as such by a reconstruction source;
  - **built**: a form assembled here from reconstructed roots and endings;
  - **invented**: no source behind the word, only the sound rules of the sheet.
- **Sounds**: the inventory the lines use, in IPA.
- **Voices**: the synthesiser's language hint and voices, in one line of the
  form `Synthesis: language xx; men a, b; women c, d.` The language hint is
  chosen for fidelity: the synthesiser speaks with the habits of that
  language, so the modern language whose native sounds overlap most with the
  civilisation's inventory is used. Each of the synthesiser's voices keeps
  some accent of its own speaker, the same text and hint giving a strong
  English accent in one voice and little in another, so the voices are
  chosen by ear from an audition of every voice on a few lines of the sheet.
- **Lines**: one table, `Group | Line | IPA | Gloss | Status | Basis`, one row
  per line. Every voice of a sex speaks every line, so a group gets one take
  per line and voice. Men and women speak the same lines.

## Sound groups

The units play these groups (`audio/voice/<lang>/civ/civ_<sex>_<group>.xml`):
`select`, `walk`, `attack`, `gather`, `build`, `repair`, `garrison`, `heal`,
`collect_treasure`, and `trade` for men only. The engine picks one take of a
group at random.

## Synthesis

Lines are spoken by xAI's Grok text-to-speech API, which reads IPA directly:
the `IPA` column is sent as it is, so the sounds are written as reconstructed
(pharyngeals, labialised and breathy stops, the Basque apical *s̺*), symbol by
symbol. Delivery is plain speech, not overplayed.

`tools/build_voices.py` (needs `XAI_API_KEY` for lines not synthesised yet)
keeps every API answer in `tools/.voice-cache/` (not committed), keyed by IPA,
voice and language, so a rerun only pays for changed lines. Each take is
trimmed of silence, set to the loudness of 0 A.D.'s own voices (median
-25 dB mean, peaks at most -3 dB), and written as mono Ogg Vorbis at
44.1 kHz with its group file. The output is committed.

## Planned: voices by role

0 A.D. 0.28 gives every unit of a civilisation the same voice groups, told
apart only by sex (`voice/{lang}/civ/civ_{phenotype}_<order>.xml`): heroes,
champions and healers use the same files as a soldier; only the set of orders
differs (healers add `heal`, traders `trade`). The paths are plain strings in
the templates, so the mod can later give roles lines of their own: heroes,
champions, priests and elders (an older or deeper voice), up to one voice per
hero. Not scheduled yet.

## Civilisations

| Civilisation | Language | Status |
|---|---|---|
| [Yamnaya](yamnaya.md) | late Proto-Indo-European | reconstruction |
| [Cardial](cardial.md) | Pre-Basque, on the hypothesis that Basque descends from the Cardial farmers' language | reconstruction of a later stage, on a hypothesis |
| [Linear Pottery](linear-pottery.md) | made from the pre-Indo-European substrates of Europe | invention |
| [Cucuteni–Trypillia](cucuteni-trypillia.md) | made from the Pre-Greek substrate | invention |
