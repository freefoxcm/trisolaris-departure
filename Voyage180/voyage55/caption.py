"""In-shot lower-right title art for 1280x720. Original three-sector fleet insignia."""

import numpy as np, re, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def title_texture():
    k = 3
    im = Image.new("RGBA", (1280 * k, 720 * k))
    draw = ImageDraw.Draw(im)
    white = "#f9faf9"
    red = "#ff372b"
    fonts = Path(__file__).resolve().parents[2] / "local/fonts"

    def label(chars, face, size, left, right, center, tint, weight=None):
        if not face.exists():
            face = Path("C:/Windows/Fonts/msyh.ttc")
            weight = None
        font = ImageFont.truetype(str(face), size * k)
        if weight is not None:
            font.set_variation_by_axes([weight])

        # Fit by visible bounds. Keep the original glyph shapes and baseline.
        def bounds(ch):
            x, y, _, _ = font.getbbox(ch)
            l, t, r, b = font.getmask(ch).getbbox()
            return x + l, t + y, x + r, b + y

        glyphs = [bounds(ch) for ch in chars if ch != " "]
        origin = left * k - glyphs[0][0]
        y = center * k - (min(g[1] for g in glyphs) + max(g[3] for g in glyphs)) / 2
        width = sum(font.getlength(ch) for ch in chars[:-1]) + glyphs[-1][2]
        space = 3.5 * k
        tracking = (right * k - origin - width - space * chars.count(" ")) / (len(chars) - 1)
        for ch in chars:
            draw.text((round(origin), round(y)), ch, font=font, fill=tint)
            origin += font.getlength(ch) + tracking + (space if ch == " " else 0)

    draw.rectangle((812 * k, 578 * k, 819 * k, 670 * k), fill=red)
    sc = fonts / "SourceHanSansSC-VF.ttf"
    label("三体舰队", sc, 46, 833, 1070, 608, white, 700)
    label("启航", fonts / "yuweij.ttf", 70, 1090, 1227, 604, red)
    label(
        "DEPARTURE OF THE TRISOLARAN FLEET", fonts / "BebasNeue-Regular.ttf", 30, 833, 1227, 659, white
    )
    svg = (
        (fonts.parents[1] / "Trisolaris-Emblem.svg")
        .read_text(encoding="utf8")
        .replace("H62", "L62 -176")
    )
    pts = [
        np.array(list(map(float, re.findall(r"-?\d+(?:\.\d+)?", line)))).reshape(-1, 2)
        for line in re.findall(r' d="([^"]+)"', svg)
    ]
    for i in range(4):
        a = math.radians(120 * i)
        c, s = math.cos(a), math.sin(a)
        q = (pts[int(i == 3)] @ np.array([[c, s], [-s, c]]) * 0.113 + [737, 639]) * k
        draw.polygon([tuple(p) for p in q], fill=white if i < 3 else red)
    return im
