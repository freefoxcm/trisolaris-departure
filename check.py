"""Offline checks for the cut, narration and optional release downloads."""

import argparse
import base64
import csv
import gzip
import hashlib
import json
import re
import struct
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


def check_mesh(path):
    packet = re.fullmatch(r'document\.currentScript\.mesh="([A-Za-z0-9+/=]+)";', read(path).strip())
    assert packet, path
    data = gzip.decompress(base64.b64decode(packet[1], validate=True))
    vertices, triangles = struct.unpack_from("<II", data)
    assert vertices and triangles and len(data) == 8 + vertices * 6 + triangles * 16, path
    assert max(data[-triangles:]) <= 1, path


def check_gallery():
    docs = root / "docs"
    script = read(docs / "ships.js")
    ships = json.loads(script.split("const ships = ", 1)[1].strip().removesuffix(";"))
    names = {s["id"]: s for s in json.loads(read(root / "fleet.json"))}
    objects = json.loads(read(root / "positions-R10.json"))
    assert len(ships) == len(objects) == 27
    for i, (s, obj) in enumerate(zip(ships, objects), 1):
        key = f"{i:02}"
        assert s["id"] == key and s["object"] == obj[0]
        assert names[s["design"]]["role"] == s["role"][0]
        check_mesh(docs / "models" / f"{key}.js")
        if key in names:
            ref = names[key]
            assert key == s["design"]
            assert s["name"][0] == ref["name"] and s["name"][1]
            assert s["role"] == [ref["role"], ref["en"].title()]
        else:
            assert s["name"] == ["", ""]
        for stage in ("R8", "B48", "B52"):
            data = (docs / "ships" / stage / f"{key}.webp").read_bytes()
            assert data[8:12] == b"WEBP" and len(data) > 1000
        for side in "ab":
            data = (docs / "ships/detail" / f"{key}-{side}.jpg").read_bytes()
            assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
    for lang, current, other in [("zh", "README.md", "README.en.md"),
                                 ("en", "README.en.md", "README.md")]:
        text = read(root / current)
        assert f"]({other})" in text and "](https://github.com/Mr-Diaolvyu)" in text
        for key in names:
            assert f"?lang={lang}&ship={key})" in text
            assert f"?lang={lang}&ship={key}&view=3d)" in text
        for path in re.findall(r"\]\(([^)]+)\)", text):
            if not path.startswith("https://"):
                assert (root / path).is_file(), path
    print("OK · bilingual README / 27 hulls and 3D meshes / 81 portraits / 54 details")


def check_modeling():
    from modeling.plan import steps

    folder = root / "modeling"
    index = read(folder / "INDEX.md")
    listed = re.findall(r"^\| `([^`]+)` \|", index, re.M)
    assert len(listed) == len(steps) and set(listed) == set(steps)
    seen = set()
    for key in listed:
        source, script, options, output, needs = steps[key]
        assert all(dep in seen for dep in (source, *needs) if dep), key
        path = "source/" + script.lstrip("@")
        assert (folder / path).is_file(), path
        row = next(line for line in index.splitlines() if line.startswith(f"| `{key}` |"))
        assert f"]({path})" in row and f"`{output}`" in row, key
        if options:
            assert f"`{options}`" in row, key
        seen.add(key)
    expected = json.loads(read(folder / "expected.json"))
    assert set(expected) == {f"{i:02}" for i in range(1, 28)}
    for ship in json.loads(read(root / "fleet.json")):
        hull = expected[ship["id"]]
        assert all(ship[k] == hull[k] for k in ("object", "name", "role")), ship
    print(f"OK · {len(steps)} modeling steps / {len(expected)} hull references")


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
    check_gallery()
    check_modeling()
    if args.models:
        check_models()
