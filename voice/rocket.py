from pathlib import Path
import re
import subprocess as sp
import sys
import numpy as np

folder = Path(__file__).resolve().parents[1] / "work/audio"
rate = 48000
ff = ["ffmpeg", "-nostdin", "-hide_banner", "-y"]
pcm = ["-f", "f32le", "-ar", "48000", "-ac", "2"]
rng = np.random.default_rng(55)


def decode(name, *selection):
    data = sp.check_output(ff + ["-v", "error", *selection, "-i", folder / name, *pcm, "-"])
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def loudness(y):
    run = sp.run(
        ff + pcm + ["-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
        input=y.astype("<f4").tobytes(),
        stderr=sp.PIPE,
        check=True,
    )
    return float(re.findall(rb"I:\s+(-?[0-9.]+) LUFS", run.stderr)[-1])


def write(path, y):
    sp.run(
        ff + ["-v", "error", *pcm, "-i", "-", "-c:a", "pcm_s24le", path],
        input=y.astype("<f4").tobytes(),
        check=True,
    )


def samples(sec):
    return round(sec * rate)


def rms_curve(y):
    blocks = y.reshape(-1, 960, 2)
    kernel = np.hanning(25)
    energy = np.mean(blocks**2, axis=(1, 2))
    smooth = np.convolve(np.pad(energy, 12, mode="edge"), kernel / kernel.sum(), "valid")
    return np.interp(np.arange(len(y)), np.arange(len(blocks)) * 960 + 480, np.sqrt(smooth))


def extend(source, length):
    # Overlap varied portions of the continuous exhaust, excluding the fading tail.
    y = np.zeros((length + rate, 2))
    for offset in range(0, len(y) - samples(0.68), samples(0.076)):
        size = samples(rng.uniform(0.32, 0.67))
        speed = rng.uniform(0.72, 1.04)
        start = rng.uniform(0.035, 1.09 - size * speed / rate) * rate
        index = start + np.arange(size) * speed
        grain = np.column_stack([np.interp(index, np.arange(len(ch)), ch) for ch in source.T])
        pan = rng.uniform(-0.62, 0.62)
        grain *= np.sqrt([1 - pan, 1 + pan]) / np.sqrt(np.mean(grain**2))
        y[offset : offset + size] += grain * np.hanning(size)[:, None]
    return y[rate // 2 : rate // 2 + length]


source = decode(folder.parents[1] / "local/rocket.mp3")
local = decode("B55-Rocket-Engines.wav", "-ss", "117", "-t", "19")
mix = decode("B55-Rocket-Mix.wav", "-ss", "117", "-t", "19")
start = samples(3.24)
reference = local[start:]
tail = extend(source, len(reference))
tail /= rms_curve(tail)[:, None]
attack = source / np.sqrt(np.mean(source[: samples(0.2)] ** 2))
t = np.arange(len(source)) / rate
fade = np.clip((t - 0.22) / 0.63, 0, 1) * np.pi / 2
tail[: len(source)] = attack * np.cos(fade[:, None]) + tail[: len(source)] * np.sin(fade[:, None])
# Keep the take's own ignition, shape the sustained thrust to the shot.
envelope = rms_curve(reference)
envelope[: samples(0.18)] = envelope[samples(0.18)] * np.linspace(0, 1, samples(0.18)) ** 0.45
tail *= envelope[:, None]
for _ in range(2):
    tail *= 10 ** ((loudness(reference) - loudness(tail)) / 20)
print("engines LUFS", loudness(reference), loudness(tail))
alternate = local.copy()
alternate[start:] = tail


def master_b():
    # Use the selected take before the comparison clip's artificial fade.
    # Crossfade the engines only so the music stays at unity across the join.
    master = decode("B55-Rocket-Mix.wav").copy()
    first = samples(120.24)
    end = samples(136)
    transition = samples(0.4)
    engines = alternate[start:].copy()
    angle = np.linspace(0, np.pi / 2, transition)[:, None]
    engines[-transition:] = engines[-transition:] * np.cos(angle) + reference[-transition:] * np.sin(
        angle
    )
    master[first:end] = master[first:end] - reference + engines
    assert len(master) == samples(180) and np.max(abs(master)) < 1
    path = folder / "B55-Rocket-B-Mix.wav"
    write(path, master)
    sp.run(
        ff + ["-v", "error", "-i", path, "-c:a", "aac", "-b:a", "320k", path.with_suffix(".m4a")],
        check=True,
    )


master_b()
