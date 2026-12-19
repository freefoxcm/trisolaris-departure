"""Render the 180-second B55 master in restartable three-second intervals."""

import sys, time, subprocess as sp, os, shutil, json, ctypes, msvcrt
from pathlib import Path
from PIL import Image

here = Path(__file__).resolve().parent
root = here.parents[1]
out = root / "work/B55/film"
out.mkdir(exist_ok=True, parents=True)
lock = (out / "render.lock").open("a+b")
msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)


def note(state, **kw):
    data = dict(state=state, time=time.time(), pid=os.getpid(), **kw)
    print(data, flush=True)
    with (out / "events.jsonl").open("a") as f:
        print(json.dumps(data), file=f)
    tmp = out / "state.tmp"
    tmp.write_text(json.dumps(data))
    tmp.replace(out / "state.json")


def imagefile(i):
    return out / f"f{i:05}.png"


def check(i):
    f = imagefile(i)
    with Image.open(f) as im:
        assert (
            im.size == (2580, 1080) and im.mode == "RGB" and im.info["cycles.ViewLayer.samples"] == "24"
        ), i
        im.verify()


def render():
    with (out / "worker.log").open("ab", buffering=0) as log:
        for t in range(0, 180, 3):
            batch = range(t, t + 3)
            ids = range(t * 60, (t + 3) * 60)
            if not all(imagefile(i).is_file() for i in ids):
                if shutil.disk_usage(out).free < 10_000_000_000:
                    raise RuntimeError("Insufficient scratch space")
                for attempt in range(2):
                    note("render", second=t, attempt=attempt + 1)
                    command = [
                        sys.executable,
                        "-X",
                        "utf8",
                        "-B",
                        "-u",
                        here / "run.py",
                        "--series",
                        "film",
                        "--batch",
                        "3",
                        *map(str, batch),
                    ]
                    result = sp.run(command, stdout=log, stderr=sp.STDOUT, cwd=root)
                    if result.returncode == 0:
                        break
                    if attempt:
                        raise RuntimeError(f"Batch {t} failed twice. See worker.log and run-{t}.log")
                    time.sleep(10)
            for i in ids:
                check(i)
            note("batch-ok", frames=(t + 3) * 60)
    if "--encode" not in sys.argv:
        note("complete", frames=10800)
        return
    note("encode", frames=10800)
    with (out / "encode.log").open("ab", buffering=0) as log:
        sp.run(
            [sys.executable, "-X", "utf8", "-B", "-u", here / "finish.py"],
            cwd=root,
            stdout=log,
            stderr=sp.STDOUT,
            check=True,
        )
    note("complete", frames=10800)


if __name__ == "__main__":
    wake = ctypes.windll.kernel32.SetThreadExecutionState
    try:
        note("start", awake=bool(wake(0x80000001)))
        render()
    except BaseException as err:
        note("stopped", error=repr(err))
        raise
    finally:
        wake(0x80000000)
        lock.close()
