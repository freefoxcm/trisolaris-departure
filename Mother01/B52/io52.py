from pathlib import Path
import numpy as np, sys, json, subprocess as sp
from PIL import Image, ImageDraw, ImageFont

d = Path(__file__).resolve().parent
w = d.parents[1] / "work" / "B52"


def font(sz, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/msyh" + ("bd" if bold else "") + ".ttc", sz)


def ffout(p, fps, width, height):
    return sp.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-framerate",
            str(fps),
            "-i",
            "pipe:0",
            "-an",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-movflags",
            "+faststart",
            str(p),
        ],
        stdin=sp.PIPE,
    )


def check(p, n, fps):
    j = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(p)]))[
        "streams"
    ]
    assert len(j) == 1 and int(j[0]["nb_frames"]) == n and j[0]["r_frame_rate"] == str(fps) + "/1"
    sp.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(p), "-f", "null", "-"], check=True)
    print(p.name, j[0]["width"], j[0]["height"], n, fps, j[0]["duration"], flush=True)
