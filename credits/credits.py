"""Ten ship cards and the original credits scroll for the 200-second cut."""

import subprocess as sp
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
import json

root = here.parent
tmp = root / "work/credits"
tmp.mkdir(parents=True, exist_ok=True)
music = root / "local/outro.wav"
film = root / "work/feature.mp4"
bed = root / "work/audio/B55-Rocket-B-Mix.wav"
if not bed.exists():
    bed = bed.with_name("B55-Rocket-Mix.wav")
ff = ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y"]
catalog = json.loads((root / "fleet.json").read_text(encoding="utf8"))
ships = [(d["id"], d["role"] + " · " + d["name"], d["en"]) for d in catalog]
timing = [d["frame"] for d in catalog] + [1200]
# The scroll was authored at 60 fps for 15 seconds and plays at 45 fps.
scroll_cuts = [
    round(i * 120 / 86 / (round(44100 * (101.72 - 57.07) / (166 - 120.24)) / 44100) * 60)
    for i in range(10)
] + [900]
roles = (
    [("导演", "Mr.Lu"), ("制片", "Mr.Lu")]
    + [(x, "Astra 6.3") for x in "策划 建模 灯光 剪辑 声音 台词".split()]
    + [
        ("", "DeepSeek v4.1-Flash"),
        ("原画", "Astra 6.3"),
        ("配音", "ElevenLabs"),
        ("音色", "Sage Soothing & Gentle"),
        ("音效", "ElevenLabs"),
    ]
)
white = (241, 244, 247)
mute = (164, 186, 204)
red = (247, 60, 49)
dark = (1, 2, 5)
roles = [
    (
        "渲染" if role == "灯光" else role,
        name + "  ·  Blender 5.2.3" if role in ("建模", "灯光") else name,
    )
    for role, name in roles
]
fonts = root / "local/fonts"
sc = fonts / "SourceHanSansSC-VF.ttf"
if not sc.exists():
    sc = Path("C:/Windows/Fonts/msyh.ttc")
en = Path("C:/Windows/Fonts/segoeui.ttf")
cond = fonts / "BebasNeue-Regular.ttf"
if not cond.exists():
    cond = Path("C:/Windows/Fonts/arial.ttf")


def text(d, x, y, label, size, color=white, face=sc, weight=450, align="l", track=0):
    f = ImageFont.truetype(str(face), size)
    if face == sc and face.name.endswith("VF.ttf"):
        f.set_variation_by_axes([weight])
    # Independent of ascenders/descenders in the particular credit.
    w = f.getlength(label) + track * (len(label) - 1)
    x -= w * {"l": 0, "c": 0.5, "r": 1}[align]
    a, t, _, bt = f.getbbox("航" if face == sc else "H")
    top = round(y - (t + bt) / 2)
    if not track:
        d.text((round(x), top), label, font=f, fill=color)
    else:
        for c in label:
            d.text((round(x), top), c, font=f, fill=color)
            x += f.getlength(c) + track
    return w


def lists(timing=timing, plates=None):
    plates = {} if plates is None else plates
    for is_label in (False, True):
        lines = ["ffconcat version 1.0"]
        for i, (k, cn, eng) in enumerate(ships):
            p = plates.get(k, here / "plates" / (k + ".png"))
            if is_label:
                p = tmp / (k + "-label.png")
                im = Image.new("RGBA", (720, 140))
                d = ImageDraw.Draw(im)
                d.rectangle((3, 24, 8, 112), fill=red)
                text(d, 34, 67, k, 112 if cond.name.startswith("Bebas") else 86, white, cond)
                text(d, 153, 48, cn, 46, white, sc, 600, track=5)
                text(d, 155, 101, eng, 30 if cond.name.startswith("Bebas") else 23, mute, cond, track=3)
                im.save(p)
            lines += [
                f"file '{p.as_posix()}'",
                "option framerate 60",
                f"duration {(timing[i + 1] - timing[i]) / 60:.9f}",
            ]
        lines += [f"file '{p.as_posix()}'", "option framerate 60"]
        (tmp / ("labels.txt" if is_label else "images.txt")).write_text(
            "\n".join(lines) + "\n", encoding="utf8"
        )


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def titles():
    strip = Image.new("RGB", (900, 2700), dark)
    d = ImageDraw.Draw(strip)
    y = 812
    for role, name in roles:
        if role:
            text(d, 155, y, role, 36, mute, align="r", track=8)
        assert text(d, 210, y, name, 46, face=en) < 613
        y += 72 if role != "台词" else 54
    y += 12
    text(d, 155, y, "BGM", 38, mute, en, align="r", track=2)
    for j, song in enumerate(["太空电梯", "开启新征程"]):
        line = y + j * 116
        text(d, 210, line, "一人乐队 摇滚版", 36, white)
        text(d, 210 + 264, line, "《" + song + "》", 36, white, weight=560)
        text(d, 210, line + 48, "@万伟康music", 34, mute)
    stop = scroll_cuts[9]
    height = stop * 2 - 30
    sy = height + 540
    text(d, 388, sy - 54, "特别鸣谢", 39, mute, align="c", track=10)
    text(d, 388, sy + 34, "@阿刁不会飞", 59, white, weight=550, align="c", track=3)
    d.rectangle((363, sy + 109, 413, sy + 113), fill=red)
    static = Image.new("RGB", (900, 1080), dark)
    mask = Image.new("L", (900, 1080))
    m = ImageDraw.Draw(mask)
    for j in range(1080):
        m.line((0, j, 899, j), fill=round(255 * smooth(64, 220, j) * smooth(1016, 878, j)))
    for n in range(900):
        pos = 2 * n if n < stop - 30 else height - round(max(0, stop - n) ** 2 / 30)
        panel = strip.crop((0, pos, 900, pos + 1080))
        if n > stop - 72:
            # Clear the music block on the sustained final note.
            y0 = sy - pos - 98
            panel.paste(
                dark,
                (0, 0, 900, y0),
                Image.new("L", (900, y0), round(255 * smooth(stop - 72, stop - 3, n))),
            )
        yield Image.composite(panel, static, mask).tobytes()


audio = ["-c:a", "aac", "-ar", "48000", "-b:a", "320k", "-movflags", "+faststart"]
