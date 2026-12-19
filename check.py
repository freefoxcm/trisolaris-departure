"""Offline checks for the cut, narration and optional release downloads."""

import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
film = root / "Voyage180/voyage55"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def check_cut():
    ships = json.loads(read(root / "fleet.json"))
    assert len({s["id"] for s in ships}) == len(ships) == 10
    assert [s["frame"] for s in ships] == [0, 129, 257, 343, 472, 558, 686, 815, 901, 1030]
    desc = read(root / "README.md")
    for ship in ships:
        label = "{id} {role} · {name}".format(**ship)
        assert label in desc, label
        for folder in ["docs/R8", "docs/B48", "credits/plates"]:
            path = root / folder / (ship["id"] + ".png")
            assert path.stat().st_size > 10000 and path.relative_to(root).as_posix() in desc
    chapters = read(film / "chapters.txt")
    spans = [(int(a), int(b)) for a, b in re.findall(r"START=(\d+)\nEND=(\d+)", chapters)]
    assert len(spans) == 21 and spans[0][0] == 0 and spans[-1][1] == 180000
    assert all(a < b and (i == 0 or spans[i - 1][1] == a) for i, (a, b) in enumerate(spans))
    lines = list(csv.reader(read(root / "voice/cues.csv").splitlines()))[1:]
    subs = read(film / "B55.zh.srt").strip().split("\n\n")
    styles = [x.split(",", 9) for x in read(film / "B55.ass").splitlines() if x.startswith("Dialogue:")]
    assert len(lines) == len(subs) == len(styles) == 39
    end = 0
    for i, (line, sub, style) in enumerate(zip(lines, subs, styles), 1):
        n, text, lo, hi, start, stop, *_ = line
        assert n == str(i)
        assert end <= float(lo) <= float(start) < float(stop) <= float(hi)
        end = float(hi)

        def stamp(t):
            mm, cs = divmod(round(float(t) * 100), 6000)
            return f"0:{mm:02}:{cs // 100:02}.{cs % 100:02}"

        a, b = stamp(lo), stamp(hi)
        assert style[1:3] == [a, b] and re.sub(r"^\{[^}]*\}", "", style[9]) == text
        span = " --> ".join("0" + x.replace(".", ",") + "0" for x in (a, b))
        assert sub.splitlines() == [n, span, text], n
    assert end == 120.24
    print("OK · 10 ships / 30 plates / 39 cues / 21 feature chapters")


def check_models():
    models = root / "models"
    for line in read(models / "SHA256SUMS").splitlines():
        expected, name = line.split()
        with (models / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Checksum mismatch: {name}")
        print("OK", name)
    with zipfile.ZipFile(models / "proxies.zip") as cache:
        assert len(cache.namelist()) == 234
        for entry in cache.infolist():
            assert re.fullmatch(r"proxies/[\w.]+_[0-4]\.(lod|bin)", entry.filename)
            assert (models / entry.filename).stat().st_size == entry.file_size, entry.filename


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--models", action="store_true", help="also verify downloaded and extracted assets"
    )
    args = parser.parse_args()
    check_cut()
    if args.models:
        check_models()
