"""Conform the new ElevenLabs narration to B45 and rebuild the soundtrack."""

import csv
import json
import math
import re
import subprocess as sp
from pathlib import Path

import numpy as np


WORK = Path(__file__).resolve().parent
LOCAL = WORK.parent / "local"
OUT = WORK.parent / "work" / "audio"
RATE = 48000
BLOCK = 480
FF = ["ffmpeg", "-v", "error", "-nostdin", "-y"]
K_WEIGHT = (
    "biquad=b0=1.53512485958697:b1=-2.69169618940638:b2=1.19839281085285:"
    "a0=1:a1=-1.69065929318241:a2=0.73248077421585,"
    "biquad=b0=1:b1=-2:b2=1:a0=1:a1=-1.99004745483398:a2=0.99007225036621"
)


def samples(seconds):
    return round(seconds * RATE)


def decode(path, channels=1):
    return np.frombuffer(
        sp.check_output(
            FF + ["-i", str(path), "-ar", str(RATE), "-ac", str(channels), "-f", "f32le", "-"]
        ),
        "<f4",
    ).reshape(-1, channels)


def filter_audio(audio, effect):
    return np.frombuffer(
        sp.check_output(
            FF
            + [
                "-f",
                "f32le",
                "-ar",
                str(RATE),
                "-ac",
                "1",
                "-i",
                "-",
                "-af",
                effect,
                "-f",
                "f32le",
                "-",
            ],
            input=np.asarray(audio, dtype="<f4").tobytes(),
        ),
        "<f4",
    ).copy()


def write_wave(path, audio, channels):
    sp.run(
        FF
        + [
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            str(channels),
            "-i",
            "-",
            "-c:a",
            "pcm_s24le",
            str(path),
        ],
        input=np.asarray(audio, dtype="<f4").tobytes(),
        check=True,
    )


def han(text):
    return "".join(re.findall(r"[\u3400-\u9fff]", text))


def alignment(words, rows):
    chars = [(char, word["start"], word["end"]) for word in words for char in han(word["text"])]
    expected = "".join(han(row[1]) for row in rows)
    assert "".join(char[0] for char in chars) == expected, "Alignment text differs from script"
    result = []
    pos = 0
    for row in rows:
        end = pos + len(han(row[1]))
        result.append((chars[pos][1], chars[end - 1][1], chars[end - 1][2]))
        pos = end
    return result


def energy(audio):
    count = math.ceil(len(audio) / BLOCK)
    frame = np.pad(audio, (0, count * BLOCK - len(audio))).reshape(-1, BLOCK)
    return np.sqrt(np.mean(frame**2, axis=1))


def segment_take(take, rows):
    source = decode(LOCAL / "takes" / take["file"])[:, 0]
    timing = alignment(take["words"], rows)
    rms = energy(source)
    # Locate quiet boundaries near each aligned sentence onset. Alignment includes
    # punctuation and can lag the waveform by a few hundred milliseconds.
    cuts = [0]
    cut_quality = []
    for previous, following in zip(timing, timing[1:]):
        onset = following[0]
        lower = max(previous[1] - 0.10, onset - 0.65, cuts[-1] / RATE + 0.15)
        upper = min(onset + 0.04, len(source) / RATE - 0.05)
        indices = np.arange(max(1, round(lower * 100)), max(2, round(upper * 100)))
        assert len(indices), (take["file"], previous, following)
        smooth = np.convolve(rms, np.ones(5) / 5, mode="same")
        target = onset - 0.18
        score = smooth[indices] + 0.003 * abs(indices / 100 - target)
        point = indices[np.argmin(score)]
        cut_quality.append(float(smooth[point]))
        cuts.append(int(point * BLOCK))
    cuts.append(len(source))

    lines = []
    threshold = max(0.00045, float(rms.max()) * 0.009)
    for lo, hi in zip(cuts, cuts[1:]):
        clip = source[lo:hi]
        envelope = energy(clip)
        active = np.flatnonzero(envelope > threshold)
        assert len(active) > 3, (take["file"], lo, hi)
        # Keep small consonants and breath tails around detected speech.
        start = max(0, int(active[0] * BLOCK - samples(0.035)))
        end = min(len(clip), int((active[-1] + 1) * BLOCK + samples(0.045)))
        lines.append(clip[start:end].copy())

    ratios = np.array(
        [len(line) / RATE / (float(row[5]) - float(row[4])) for line, row in zip(lines, rows)]
    )
    error = np.log(ratios)
    score = float(np.mean(error**2) + 0.35 * np.max(error**2) + 6 * np.mean(cut_quality or [0]))
    return score, ratios, lines, cut_quality


def fit_line(audio, length):
    # Limit slowing to a natural range, allowing a short pause if the source is
    # substantially shorter. Faster speech must fit the existing subtitle slot.
    tempo = max(0.72, len(audio) / length)
    if abs(tempo - 1) > 0.015:
        result = filter_audio(audio, f"atempo={tempo:.8f}")
    else:
        result = audio.copy()
    if len(result) > length:
        result = filter_audio(audio, f"atempo={tempo * len(result) / length * 1.008:.8f}")
    result = result[:length]
    fade = min(samples(0.018), len(result) // 4)
    ramp = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
    result[:fade] *= ramp
    result[-fade:] *= ramp[::-1]

    # Use the same gated K-weighted dialogue loudness as the B45 music master.
    weighted = filter_audio(result, K_WEIGHT)
    power = 2 * energy(weighted) ** 2
    if len(power) >= 40:
        windows = np.lib.stride_tricks.sliding_window_view(power, 40)[::10].mean(axis=1)
    else:
        windows = np.array([power.mean()])
    gated = windows[windows > max(1e-8, windows.mean() * 0.1)]
    db = 10 * np.log10(gated.mean()) - 0.691
    gain = min(10 ** ((-17.35 - db) / 20), 0.62 / max(np.max(abs(result)), 1e-8))
    result *= gain
    return result, tempo


def record():
    OUT.mkdir(exist_ok=True, parents=True)
    with (WORK / "cues.csv").open(encoding="utf-8-sig") as f:
        cues = list(csv.reader(f))[1:]
    voice = np.zeros(samples(180), dtype="f4")
    for n, text, left, right, start, end, *_ in cues:
        source = LOCAL / "lines" / f"{int(n):02}.wav"
        audio = decode(source)[:, 0]
        assert np.any(audio) and len(audio) > samples(0.05), source
        a, b = samples(float(start)), samples(float(end))
        assert samples(float(left)) <= a < b <= samples(float(right))
        line, tempo = fit_line(audio, b - a)
        voice[a : a + len(line)] = line
        print(n, text, round(tempo, 3))
    write_wave(OUT / "voice.wav", voice, 1)


if __name__ == "__main__":
    record()
