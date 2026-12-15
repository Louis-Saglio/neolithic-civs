#!/usr/bin/env python3
"""Write the voices of the mod's people: words of no known language instead of 0 A.D.'s Greek.

    tools/build_voices.py

0 A.D.'s units speak the language of their civilisation (`audio/voice/<lang>/civ/`, Greek by default:
`Identity.GetLang`), so the people of the mod answered in Ancient Greek. The languages of Linear Pottery and
Cucuteni-Trypillia are unknown, and the Yamnaya's is reconstructed only as a hypothesis (docs/DESIGN.md: no
anachronism inside a civilisation). Each civilisation therefore gets a voice of its own made from 0 A.D.'s
recordings played backwards: the speakers' voices, rhythm and tone (an order taken, a war cry) stay, the
words are gone. Linear Pottery takes the Latin speakers, Cucuteni-Trypillia the Persian ones, the Yamnaya
the Napatan ones and the Cardial the Greek ones, each a little higher or lower in pitch, so that the four sound
apart.

For every sound group the mod's units play under `voice/{lang}/` (male and female), the script reverses each
clip of the source language's group of the same name (the Greek one where the source has none), fades its
last 40 ms (a reversed word ends where the recording began, often on a click) and writes the clips and the
group as `audio/voice/neolithic_<civ>/civ/`. `simulation/components/Identity_Lang.js` gives the mod's units
that language. The output is committed: rerun after a new sound group appears in the templates.
"""

import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import check_assets


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/audio/voice"
# civilisation: (0 A.D. language whose speakers lend their voices, pitch factor)
SOURCES = {"lbk": ("latin", 1.0), "tryp": ("persian", 1.05), "yamn": ("napatan", 0.94), "card": ("greek", 1.1)}
FALLBACK = "greek"


def used_groups(files: check_assets.Files) -> set[str]:
    """Names (`civ_male_attack`) of the voice groups the mod's units play, phenotypes resolved."""
    names = set()
    for path in sorted((check_assets.MOD / "simulation/templates").rglob("*.xml")):
        name = str(path.relative_to(check_assets.MOD / "simulation/templates").with_suffix(""))
        if not name.startswith(("units/", "template_core")):
            continue
        entity = check_assets.template(files, name)
        phenotypes = (entity.findtext("Identity/Phenotype") or "male").split()
        for group in entity.findall("Sound/SoundGroups/*"):
            m = re.fullmatch(r"voice/\{lang\}/civ/(.+)\.xml", (group.text or "").strip())
            if m:
                names.update(m.group(1).replace("{phenotype}", p) for p in phenotypes)
    return names


def source_group(archive: zipfile.ZipFile, language: str, name: str) -> tuple[str, list[str], str] | None:
    """(group XML, clip paths in the archive, language) of 0 A.D.'s group `name`, in `language` or Greek."""
    for lang in (language, FALLBACK):
        path = f"audio/voice/{lang}/civ/{name}.xml"
        if path in archive.namelist():
            text = archive.read(path).decode()
            m = re.search(r"<Path>([^<]+)</Path>", text)
            folder = m.group(1).strip() if m else f"audio/voice/{lang}/civ"
            clips = [f"{folder}/{s.strip()}" for s in re.findall(r"<Sound>([^<]+)</Sound>", text)]
            return text, clips, lang
    return None


def reverse_clip(data: bytes, pitch: float, out: Path) -> None:
    with tempfile.NamedTemporaryFile(suffix=".ogg") as source:
        source.write(data)
        source.flush()
        rate = 44100
        filters = (
            # Pitch, then backwards; the recording's trailing silence (now leading) cut, a short fade in, and a
            # fade over what was the recording's first 40 ms (now its end).
            f"aresample={rate},asetrate={round(rate * pitch)},aresample={rate},areverse,"
            "silenceremove=start_periods=1:start_threshold=-50dB,"
            "afade=t=in:d=0.01,areverse,afade=t=in:d=0.04,areverse"
        )
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y", "-i", source.name, "-af", filters, "-ac", "1",
                "-c:a", "libvorbis", "-q:a", "4", "-map_metadata", "-1",
                "-fflags", "+bitexact", "-flags:a", "+bitexact", str(out),
            ],
            check=True,
        )  # fmt: skip


def main() -> int:
    files = check_assets.Files()
    names = sorted(used_groups(files))
    archive = zipfile.ZipFile(check_assets.ZIP)
    for civ, (language, pitch) in SOURCES.items():
        folder = OUT / f"neolithic_{civ}/civ"
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*"):
            old.unlink()
        for name in names:
            found = source_group(archive, language, name)
            if found is None:
                print(f"no source for {name}", file=sys.stderr)
                return 1
            text, clips, lang = found
            sounds = []
            for k, clip in enumerate(clips, 1):
                target = folder / f"{name}_{k}.ogg"
                reverse_clip(archive.read(clip), pitch, target)
                sounds.append(target.name)
            body = re.sub(r"\s*<Sound>[^<]*</Sound>", "", text)
            body = re.sub(r"<Path>[^<]*</Path>", f"<Path>audio/voice/neolithic_{civ}/civ</Path>", body)
            listing = "".join(f"\t<Sound>{s}</Sound>\n" for s in sounds)
            body = body.replace("</SoundGroup>", f"{listing}</SoundGroup>")
            comment = f"<!-- 0 A.D.'s {lang} {name} played backwards (tools/build_voices.py). -->\n"
            body = re.sub(r"(<\?xml[^>]*\?>\s*)", lambda m, c=comment: m.group(1) + c, body, count=1)
            (folder / f"{name}.xml").write_text(body)
        print(f"{civ}: {len(names)} groups from {language} in {folder.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
