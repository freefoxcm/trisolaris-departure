"""Conform the continuous 60 Hz frames to the original 180 s dialogue and score."""

from pathlib import Path
from PIL import Image
import io, json, os, subprocess as sp, sys, time, csv, re, hashlib
import numpy as np

here = Path(__file__).resolve().parent
voyage = here.parent
root = voyage.parent
film = root / "work/B55/film"
master = root / "work/feature.mp4"
source = root / "work/audio/B55-Rocket-B-Mix.m4a"
if not source.exists():
    source = source.with_name("B55-Rocket-Mix.m4a")
dialogue = root / "voice/cues.csv"
ass = here / "B55.ass"
rate = 60
N = 180 * rate
W, H = 2580, 1080
sys.path.insert(0, str(voyage))
from caption import title_texture


def smooth(a, b, t):
    x = np.clip((t - a) / (b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


class Credits:
    """Only the final lettermark and its local contrast mask from the B52 grade pass."""

    def __init__(self):
        prev = Path.cwd()
        try:
            os.chdir(voyage)
            tex = title_texture().resize((1920, H), Image.Resampling.LANCZOS)
        finally:
            os.chdir(prev)
        self.left = 1040
        self.top = 760
        uvx = (np.arange(self.left, W, dtype="f")[None, :] + 0.5) / W
        u = 1.0 - (1.0 - uvx) * W / 1920
        v = (np.arange(self.top, H, dtype="f")[:, None] + 0.5) / H
        art = np.asarray(tex.crop((self.left - (W - 1920), self.top, 1920, H)), dtype="f")
        self.rgb = art[:, :, :3]
        self.alpha = art[:, :, 3:4] / 255
        self.shade = (0.68 * smooth(0.41, 0.556, uvx) * (1 - smooth(0.158, 0.29, 1.0 - v)))[:, :, None]
        self.launch = (u > 0.844) & (v < 0.895)
        self.delay = (u - 0.56) * 1.25
        self.sweep = (u - 0.85156) * 9.34 * 0.30

    def title(self, im, sec):
        t = sec / 0.9
        reveal = smooth(190.9, 191.85, t - self.delay)
        mark = smooth(193.05, 193.42, t - self.sweep)
        alpha = np.where(self.launch, mark, reveal)[:, :, None] * self.alpha
        img = np.asarray(im.crop((self.left, self.top, W, H)), dtype="f")
        img *= 1 - self.shade * smooth(190.9, 192.02, t)
        result = np.clip(img * (1 - alpha) + self.rgb * alpha + 0.5, 0, 255).astype("uint8")
        im.paste(Image.fromarray(result), (self.left, self.top))
        return im


def audio_hash(path):
    return (
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-i",
                path,
                "-map",
                "0:a:0",
                "-c:a",
                "copy",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )
        .decode()
        .strip()
    )


def probe(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,codec_type,sample_aspect_ratio,r_frame_rate,nb_frames,start_time,duration,sample_rate,channels,color_space:chapter=start_time,end_time:chapter_tags=title",
                "-of",
                "json",
                path,
            ]
        )
    )


def captions():
    with dialogue.open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))[1:]
    template = ass.read_text(encoding="utf-8-sig")
    head, _, body = template.partition("Dialogue: ")
    design = [x.strip().split(",", 9) for x in body.split("Dialogue: ")]
    assert len(rows) == len(design) == 39
    subs = []

    def stamp(t, srt=False):
        mm, cs = divmod(round(float(t) * 100), 6000)
        ss, cs = divmod(cs, 100)
        return f"00:{mm:02}:{ss:02},{cs:02}0" if srt else f"0:{mm:02}:{ss:02}.{cs:02}"

    for fields, row in zip(design, rows):
        n, text, lo, hi = row[:4]
        tag = re.match(r"^\{[^}]+\}", fields[9])[0]
        fields[1:3] = [stamp(lo), stamp(hi)]
        fields[9] = tag + text
        head += "Dialogue: " + ",".join(fields) + "\n"
        subs.append(f"{n}\n{stamp(lo, True)} --> {stamp(hi, True)}\n{text}\n")
    ass.write_text(head, encoding="utf8", newline="\n")
    (here / "B55.zh.srt").write_text("\n".join(subs), encoding="utf-8-sig", newline="\n")


def prepare():
    film.mkdir(exist_ok=True, parents=True)
    captions()
    meta = (here / "chapters.txt").read_text(encoding="utf8").replace("B52", "B55")
    assert meta.count("[CHAPTER]") == 21
    path = film / "flight.txt"
    path.write_text(meta, encoding="utf8")
    assert ass.read_text(encoding="utf-8-sig").count("Dialogue:") == 39
    return path


def verify(path):
    result = probe(path)
    v, a = result["streams"][:2]
    assert (v["width"], v["height"], v["r_frame_rate"], v["sample_aspect_ratio"]) == (
        W,
        H,
        "60/1",
        "1:1",
    )
    assert v["codec_name"] == "h264" and int(v["nb_frames"]) == N
    assert a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2
    assert all(float(st["duration"]) == 180 and float(st["start_time"]) == 0 for st in (v, a))
    assert len(result["chapters"]) == 21 and float(result["chapters"][-1]["end_time"]) == 180
    result["audio_sha256"] = audio_hash(path)
    assert result["audio_sha256"] == audio_hash(source)
    times = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "csv=p=0",
            path,
        ]
    ).splitlines()
    assert len(times) == N and all(
        abs(t - i / rate) < 1.0e-6 for i, t in enumerate(sorted(map(float, times)))
    )
    sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "6",
            "-i",
            path,
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    result.update(
        frames=N,
        subtitle_lines=39,
        soundtrack=source.name,
        script=dialogue.name,
        subtitle_sha256=hashlib.sha256(ass.read_bytes()).hexdigest(),
        bytes=path.stat().st_size,
        verified_at=time.time(),
    )
    (film / "verified.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return result


def encode(count=N, test=False):
    meta = prepare()
    title = Credits()
    if not test:
        assert count == N
        for i in range(N):
            assert (film / f"f{i:05}.png").stat().st_size > 20000
    part = film / ("V3-check.mp4" if test else "B55-master.part.mp4")
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-y",
        "-threads",
        "4",
        "-f",
        "image2pipe",
        "-framerate",
        "60",
        "-c:v",
        "png",
        "-i",
        "pipe:0",
        "-i",
        source,
        "-f",
        "ffmetadata",
        "-i",
        meta,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map_metadata",
        "2",
        "-map_chapters",
        "-1" if test else "2",
        "-filter_threads",
        "4",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,ass=B55.ass",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-preset",
        "fast",
        "-threads",
        "8",
        "-g",
        "120",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:a",
        "copy",
        "-metadata:s:a:0",
        "language=zho",
        "-movflags",
        "+faststart",
        "-t",
        str(count / rate),
        part,
    ]
    proc = sp.Popen(args, cwd=here, stdin=sp.PIPE)
    try:
        for i in range(count):
            frame = film / f"f{i:05}.png"
            if i < 171 * rate:
                payload = frame.read_bytes()
            else:
                with Image.open(frame) as im, io.BytesIO() as buffer:
                    title.title(im, i / rate).save(buffer, "PNG", compress_level=1)
                    payload = buffer.getvalue()
            proc.stdin.write(payload)
            if (i + 1) % 300 == 0:
                print("Encoded input", i + 1, time.time(), flush=True)
    finally:
        proc.stdin.close()
        code = proc.wait()
    assert code == 0
    if test:
        v, a = probe(part)["streams"][:2]
        assert int(v["nb_frames"]) == count and v["r_frame_rate"] == "60/1" and a["channels"] == 2
        print(v, a)
        return
    result = verify(part)
    part.replace(master)
    print(master, result["bytes"], result["audio_sha256"], flush=True)


if __name__ == "__main__":
    if "--captions" in sys.argv:
        captions()
    elif "--check" in sys.argv:
        encode(int(sys.argv[-1]), True)
    else:
        encode()
