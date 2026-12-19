"""Run one persistent B55 worker per batch."""

import argparse, os, sys, time, json, subprocess as sp, tempfile, shutil
from pathlib import Path

job = Path(__file__).resolve().parent
prior = job
sys.path.insert(0, str(prior))
from planner import ROOT

WORK = ROOT / "work/B55"
exe = os.getenv("BLENDER", "blender")
model = ROOT / "models/Keel-R11-B52.blend"


def record(path, row):
    with path.open("a", encoding="utf8") as log:
        print(json.dumps(row), file=log)
    print(row, flush=True)


def launch(output, seconds, parameters):
    with (output / "gpu.csv").open("ab", buffering=0) as gpu:
        monitor = sp.Popen(
            [
                "nvidia-smi",
                "--query-gpu=timestamp,memory.used,utilization.gpu,power.draw,temperature.gpu",
                "--format=csv,noheader,nounits",
                "-lms",
                "500",
            ],
            stdout=gpu,
            stderr=sp.STDOUT,
        )
        try:
            with (output / f"run-{seconds[0]}.log").open("ab", buffering=0) as out:
                start = time.time()
                proc = sp.Popen(
                    [exe, "-b", model, "--python-exit-code", "1", "-P", *parameters],
                    stdout=out,
                    stderr=sp.STDOUT,
                )
                code = proc.wait()
                end = time.time()
            record(
                output / "sessions.jsonl",
                dict(seconds=seconds, pid=proc.pid, begin=start, end=end, code=code),
            )
            if code:
                raise RuntimeError(f"Blender exit code {code}, see {out.name}")
        finally:
            monitor.terminate()
            monitor.wait()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("seconds", type=int, nargs="*", default=[19, 52, 153])
    p.add_argument("--series", default="main")
    p.add_argument("--frames", type=int, default=60)
    p.add_argument("--batch", type=int, default=3, help="max one-second blocks per process")
    p.add_argument("--no-warm", action="store_true", help="no separate warmup for production")
    args = p.parse_args()
    if not (
        args.series.isalnum()
        and 1 <= args.frames <= 60
        and args.batch >= 1
        and len(set(args.seconds)) == len(args.seconds)
        and all(0 <= x < 180 for x in args.seconds)
    ):
        p.error("Use a distinct list of seconds 0..179, an alphanumeric series name and 1..60 frames.")
    out = WORK / args.series
    out.mkdir(parents=True, exist_ok=True)
    os.environ.update(OPTIX_CACHE_PATH=str(WORK), TEMP=str(WORK), TMP=str(WORK))
    todo = [
        x
        for x in args.seconds
        if not all((out / f"f{x * 60 + k:05}.png").exists() for k in range(args.frames))
    ]
    for pos in range(0, len(todo), args.batch):
        group = todo[pos : pos + args.batch]
        with tempfile.TemporaryDirectory(dir=WORK, prefix="plates-") as layers:
            os.environ["B54_LAYERS"] = layers
            for second in group:
                start = time.time()
                sp.run([sys.executable, "-X", "utf8", "-B", job / "layers.py", str(second)], check=True)
                record(out / "plates.jsonl", dict(second=second, elapsed=time.time() - start))
            plan = out / f"plan-{group[0]}.json"
            plan.write_text(
                json.dumps(
                    dict(output=str(out), seconds=group, count=args.frames, warm=not args.no_warm)
                ),
                encoding="utf8",
            )
            launch(out, group, [job / "render.py", "--", plan])


if __name__ == "__main__":
    main()
