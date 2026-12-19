"""Build Blender models from source, never inside the tracked archive."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from plan import steps

home = Path(__file__).resolve().parent
archive = home / "source"


def schedule(targets):
    order = []

    def visit(name):
        if not name or name in order:
            return
        source, _, _, _, needs = steps[name]
        visit(source)
        for dep in needs:
            visit(dep)
        order.append(name)

    for target in targets:
        visit(target)
    return order


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("targets", nargs="*", metavar="STEP")
    cli.add_argument("--out", type=Path, default=home.parent / "work" / "modeling")
    cli.add_argument("--blender", default=os.environ.get("BLENDER", "blender"))
    cli.add_argument("--resume", action="store_true")
    cli.add_argument("--plan", action="store_true", help="print dependency order only")
    args = cli.parse_args()
    for key in args.targets:
        if key not in steps:
            cli.error(f"Unknown step {key}. Options: {', '.join(steps)}")
    order = schedule(args.targets or ["attack5"])
    if args.plan:
        for key in order:
            source, script, options, output, needs = steps[key]
            print(key, "<-", ", ".join(filter(None, (source, *needs))) or "empty",
                  "|", script, "--", options, "->", output)
        return
    blender = shutil.which(args.blender)
    if not blender:
        cli.error("Pass --blender PATH or set BLENDER")
    blender = str(Path(blender).resolve())
    dest = args.out.resolve()
    if dest.is_relative_to(home) or home.is_relative_to(dest):
        cli.error("Output must be separate from modeling/ and its parents")
    stamps = dest / ".built"
    if args.resume:
        if not (stamps / "workspace").is_file():
            cli.error("Only resume a directory created by this builder")
    elif dest.exists() and any(dest.iterdir()):
        cli.error("Choose a fresh output directory or use --resume")
    stamps.mkdir(parents=True, exist_ok=True)
    (stamps / "workspace").touch()
    shutil.copytree(archive, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(home.parent / "fleet.json", dest / "credits.json")
    for key in order:
        source, script, options, output, _ = steps[key]
        path = dest / output
        stamp = stamps / key
        if key != "verify" and stamp.exists() and path.is_file() and path.stat().st_size:
            continue
        cmd = [blender, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1"]
        if source:
            cmd.append("Keel-KE.blend" if source == "KE" else steps[source][3])
        cmd.extend(["-P", script, "--", *options.split()])
        if script.startswith("@"):
            cmd = [sys.executable, "-X", "utf8", script[1:], *options.split()]
        log = stamps / (key + ".log")
        print(key, "->", output, flush=True)
        with log.open("wb") as f:
            status = subprocess.run(cmd, cwd=dest, stdout=f, stderr=subprocess.STDOUT).returncode
        if status or not path.is_file() or path.stat().st_size == 0:
            print(log.read_text(encoding="utf8", errors="replace")[-1400:], file=sys.stderr)
            raise SystemExit(f"{key} failed. See {log}")
        if key in ("KE", "JL", "LF"):
            alias = "LH" if key == "LF" else key
            shutil.copyfile(path, dest / f"Keel-{alias}.blend")
        stamp.touch()
    if "verify" in order:
        expected = json.loads((home / "expected.json").read_text(encoding="utf8"))
        actual = json.loads((dest / steps["verify"][3]).read_text(encoding="utf8"))
        changes = [key for key in sorted(expected.keys() | actual.keys())
                   if actual.get(key) != expected.get(key)]
        if changes:
            raise SystemExit("Hull statistics differ from v1.0.0: " + ", ".join(changes))
        print("Matched v1.0.0:", len(actual), "hulls,",
              sum(row["faces"] for row in actual.values()), "polygons")
    print("Built:", dest / steps[order[-1]][3])


if __name__ == "__main__":
    main()
