"""B55 final ten seconds and a 24-beat reprise with a sustained resolution."""

import json, subprocess as sp
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
import credits as c


def mix(bed, rock, seconds):
    # The optional replacement cue is already cut to the intended tempo.
    return (
        f"[{bed}:a]atrim=end_sample={seconds * 48000},asetpts=PTS-STARTPTS,afade=t=out:st={seconds - 1.75}:d=1.25:curve=hsin[bed];"
        f"[{rock}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=end_sample=960000,asetpts=PTS-STARTPTS,"
        "afade=t=in:d=1.20:curve=hsin,afade=t=out:st=17.50:d=2.46:curve=qsin[rock];"
        "[bed][rock]concat=n=2:v=0:a=1[a]"
    )


def preview(film_tail):
    c.lists(timing=c.timing)
    # Stretch only the title animation from 15 to 20 seconds. Ship cuts
    # stay frame-aligned. The first image after 30 black frames starts at 1/48.
    graph = (
        "[0:v]fps=60,format=rgb24[ship];[1:v]fps=60,format=rgba[tag];"
        "[ship][tag]overlay=x=120:y=882:format=rgb[left];"
        "[2:v]format=gbrp,framerate=fps=60:flags=0:interp_start=0:interp_end=255,"
        "format=rgb24,tpad=stop=3:stop_mode=clone,trim=end_frame=1200[roll];"
        "[left][roll]hstack=inputs=2:shortest=1,fade=out:s=1144:n=55,"
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,"
        "tpad=start=1:start_mode=clone,fade=in:s=0:n=48,trim=start_frame=1:end_frame=1201,setpts=PTS-STARTPTS[end];"
        "[3:v]trim=end_frame=600,setpts=PTS-STARTPTS,fade=out:s=495:n=75[old];"
        "[old][end]concat=n=2:v=1:a=0,setparams=color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709"
    )
    if film_tail:
        # Frame 479 in the review is the last intra frame before the fade begins.
        graph += ",trim=start_frame=479,setpts=PTS-STARTPTS[v]"
        output = [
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
            "-color_trc",
            "iec61966-2-1",
            "-color_primaries",
            "bt709",
            film_tail,
        ]
    cmd = c.ff + [
        "-xerror",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        c.tmp / "images.txt",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        c.tmp / "labels.txt",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-video_size",
        "900x1080",
        "-framerate",
        "45",
        "-i",
        "pipe:0",
        "-ss",
        "170",
        "-i",
        c.film,
        "-filter_complex",
        graph,
        "-map",
        "[v]",
        "-map_chapters",
        "-1",
        "-r",
        "60",
        *output,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for frame in c.titles():
            proc.stdin.write(frame)
        proc.stdin.close()
        assert proc.wait() == 0


ff = c.ff + ["-xerror"]
head = c.tmp / "final-head.mp4"
tail = c.tmp / "final-tail.mp4"
master = c.root / "work" / "三体舰队·启航-B55-完整版-200s.mp4"


def inspect(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_data",
                "-show_chapters",
                "-of",
                "json",
                path,
            ]
        )
    )


def build():
    if "--reuse-tail" not in sys.argv:
        preview(tail)
    sp.run(
        ff
        + [
            "-i",
            c.film,
            "-map",
            "0:v:0",
            "-map_chapters",
            "-1",
            "-c:v",
            "copy",
            "-frames:v",
            "10679",
            head,
        ],
        check=True,
    )
    original = inspect(c.film)
    listing = c.tmp / "film.ffconcat"
    lines = ["ffconcat version 1.0"]
    for part, count in [(head, 10679), (tail, 1321)]:
        v = inspect(part)["streams"][0]
        assert v["extradata"] == original["streams"][0]["extradata"]
        assert int(v["nb_frames"]) == count and v["time_base"] == "1/15360"
        lines.extend([f"file '{part.as_posix()}'", f"duration {count / 60:.9f}"])
    listing.write_text("\n".join(lines) + "\n", encoding="utf8")
    meta = c.tmp / "film.ffmeta"
    meta.write_bytes(
        sp.check_output(ff + ["-i", c.film, "-f", "ffmetadata", "-"])
        + "\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=180000\nEND=200000\ntitle=片尾致谢\n".encode()
    )
    sp.run(
        ff
        + [
            "-copyts",
            "-f",
            "concat",
            "-safe",
            "0",
            "-auto_convert",
            "0",
            "-i",
            listing,
            "-i",
            c.bed,
            *(
                ["-i", c.music]
                if c.music.exists()
                else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=20"]
            ),
            "-f",
            "ffmetadata",
            "-i",
            meta,
            "-filter_complex",
            mix(1, 2, 180),
            "-map",
            "0:v:0",
            "-map",
            "[a]",
            "-map_metadata",
            "3",
            "-map_chapters",
            "3",
            "-metadata",
            "title=三体舰队 · 启航",
            "-metadata:s:a:0",
            "language=zho",
            "-c:v",
            "copy",
            *c.audio,
            master,
        ],
        check=True,
    )
    result = inspect(master)
    assert result["chapters"][:-1] == original["chapters"]
    assert result["chapters"][-1]["tags"]["title"] == "片尾致谢"
    v, a = result["streams"][:2]
    assert (
        v["duration"] == a["duration"] == "200.000000"
        and v["start_time"] == a["start_time"] == "0.000000"
    )
    assert v["nb_frames"] == "12000" and v["r_frame_rate"] == "60/1"
    print(master, master.stat().st_size, len(result["chapters"]))


if __name__ == "__main__":
    build()
