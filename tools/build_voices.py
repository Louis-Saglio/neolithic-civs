#!/usr/bin/env python3
"""Write the voices of the mod's people from the language sheets in docs/sound/.

    XAI_API_KEY=... tools/build_voices.py [civ...]

0 A.D.'s units speak the language of their civilisation (`audio/voice/<lang>/civ/`, Greek by default:
`Identity.GetLang`); `simulation/components/Identity_Lang.js` gives the mod's units `neolithic_<civ>`. Each
civilisation's sheet (docs/sound/<sheet>.md) holds its lines in IPA and a `Synthesis:` line naming the
synthesiser's language hint and voices. The script sends every line, in every voice of each sex, to xAI's
text-to-speech API, which reads IPA directly, and keeps each answer in tools/.voice-cache/ (not committed) so
that a rerun only synthesises changed lines. Each take is trimmed of silence, set to the loudness of 0 A.D.'s
own voices and written as mono Ogg Vorbis; each sound group the units play (`civ_male_attack`...) lists one
take per line of its sheet group and voice. The output is committed: rerun after a sheet changes or a new
sound group appears in the templates.
"""

import hashlib
import io
import json
import os
import re
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

import check_assets
import numpy as np


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/audio/voice"
SHEETS = REPO / "docs/sound"
CACHE = Path(__file__).resolve().parent / ".voice-cache"
API = "https://api.x.ai/v1/tts"
# civilisation: its sheet in docs/sound/
SHEET = {"lbk": "linear-pottery", "tryp": "cucuteni-trypillia", "yamn": "yamnaya", "card": "cardial"}
RATE = 44100
# Loudness of 0 A.D.'s voice clips: median mean volume -25 dB, median peak -10 dB (181 clips of 0.28).
TARGET_RMS_DB = -25.0
MAX_PEAK_DB = -3.0
GROUP = """<?xml version="1.0" encoding="utf-8" standalone="no" ?>
<!-- {comment} (tools/build_voices.py from docs/sound/{sheet}.md). -->
<SoundGroup>
\t<Gain>1</Gain>
\t<Priority>100</Priority>
\t<ConeGain>1</ConeGain>
\t<Looping>0</Looping>
\t<RandOrder>1</RandOrder>
\t<Distanceless>1</Distanceless>
\t<RandGain>1</RandGain>
\t<RandPitch>1</RandPitch>
\t<Threshold>1</Threshold>
\t<Path>audio/voice/neolithic_{civ}/civ</Path>
{sounds}</SoundGroup>
"""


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


def read_sheet(text: str) -> tuple[str, dict[str, list[str]], list[dict[str, str]]]:
    """(language hint, {sex: voices}, line rows) of a sheet."""
    m = re.search(r"^Synthesis: language ([\w-]+); men ([\w, ]+); women ([\w, ]+)\.$", text, re.M)
    if not m:
        raise ValueError("no 'Synthesis: language xx; men a, b; women c, d.' line")
    voices = {sex: [v.strip() for v in names.split(",")] for sex, names in (("male", m[2]), ("female", m[3]))}
    lines = re.search(r"^## Lines\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    rows = [r for r in (lines[1] if lines else "").splitlines() if r.startswith("|")]
    head = [c.strip() for c in rows[0].strip("|").split("|")]
    cells = ([c.strip() for c in r.strip("|").split("|")] for r in rows[2:])
    return m[1], voices, [dict(zip(head, row, strict=True)) for row in cells]


def synthesise(ipa: str, voice: str, language: str) -> bytes:
    """WAV bytes of `ipa` spoken by `voice`, from the cache or the API."""
    request = {
        "text": f"/{ipa}/",
        "voice_id": voice,
        "language": language,
        "output_format": {"codec": "wav", "sample_rate": 24000},
    }
    key = hashlib.sha256(json.dumps(request, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]
    cached = CACHE / f"{key}.wav"
    if cached.exists():
        return cached.read_bytes()
    token = os.environ.get("XAI_API_KEY")
    if not token:
        raise RuntimeError(f"{ipa!r} ({voice}) is not in tools/.voice-cache/: set XAI_API_KEY")
    http = urllib.request.Request(
        API,
        data=json.dumps(request).encode(),
        method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(http, timeout=120) as answer:
        data = answer.read()
    CACHE.mkdir(exist_ok=True)
    cached.write_bytes(data)
    return data


def write_take(data: bytes, out: Path) -> None:
    """Trim, level and encode one synthesised take as mono Ogg Vorbis."""
    with wave.open(io.BytesIO(data)) as w:
        rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
        frames = w.readframes(w.getnframes())
    if width != 2:
        raise ValueError(f"unexpected sample width {width}")
    audio = np.frombuffer(frames, dtype="<i2").astype(np.float64).reshape(-1, channels).mean(axis=1) / 32768
    # Trim to the first and last 10 ms window above -40 dB, keeping 30 ms either side.
    win = rate // 100
    energy = np.array([np.sqrt(np.mean(audio[i : i + win] ** 2)) for i in range(0, len(audio) - win + 1, win)])
    loud = np.flatnonzero(energy > 10 ** (-40 / 20))
    if loud.size:
        pad = 3 * win
        audio = audio[max(0, loud[0] * win - pad) : min(len(audio), (loud[-1] + 1) * win + pad)]
    voiced = energy[loud] if loud.size else energy
    rms = float(np.sqrt(np.mean(voiced**2))) or 1e-9
    gain = min(10 ** (TARGET_RMS_DB / 20) / rms, 10 ** (MAX_PEAK_DB / 20) / (float(np.abs(audio).max()) or 1e-9))
    pcm = (np.clip(audio * gain, -1, 1) * 32767).astype("<i2").tobytes()
    fade = "afade=t=in:d=0.01,areverse,afade=t=in:d=0.03,areverse"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "-",
            "-af", f"aresample={RATE},{fade}", "-c:a", "libvorbis", "-q:a", "4", "-map_metadata", "-1",
            "-fflags", "+bitexact", "-flags:a", "+bitexact", str(out),
        ],
        input=pcm, check=True,
    )  # fmt: skip


def build(civ: str, names: list[str]) -> None:
    sheet = SHEET[civ]
    language, voices, rows = read_sheet((SHEETS / f"{sheet}.md").read_text())
    folder = OUT / f"neolithic_{civ}/civ"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*"):
        old.unlink()
    for name in names:
        sex, group = re.fullmatch(r"civ_(male|female)_(.+)", name).groups()
        lines = [r for r in rows if r["Group"] == group]
        if not lines:
            raise ValueError(f"docs/sound/{sheet}.md has no line for the group {group!r}")
        sounds = []
        for row in lines:
            for voice in voices[sex]:
                target = folder / f"{name}_{len(sounds) + 1}.ogg"
                write_take(synthesise(row["IPA"], voice, language), target)
                sounds.append(target.name)
        listing = "".join(f"\t<Sound>{s}</Sound>\n" for s in sounds)
        lines_text = ", ".join(r["Line"].strip("*") for r in lines)
        (folder / f"{name}.xml").write_text(GROUP.format(comment=lines_text, sheet=sheet, civ=civ, sounds=listing))
    print(f"{civ}: {len(names)} groups from docs/sound/{sheet}.md in {folder.relative_to(REPO)}")


def main() -> int:
    names = sorted(used_groups(check_assets.Files()))
    for civ in sys.argv[1:] or SHEET:
        build(civ, names)
    return 0


if __name__ == "__main__":
    sys.exit(main())
