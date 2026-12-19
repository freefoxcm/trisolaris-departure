"""Reapply the production edits to takes with the original alignment only."""

from record import OUT, LOCAL, WORK, RATE, decode, fit_line, samples, segment_take, write_wave
import csv, json
import numpy as np

OUT.mkdir(parents=True, exist_ok=True)
with (WORK / "cues.csv").open(encoding="utf-8-sig") as source:
    cues = list(csv.reader(source))[1:]
groups = json.loads((WORK / "alignment.json").read_text(encoding="utf8"))
voice = np.zeros(samples(180), dtype="f4")


def lines_from(first, take):
    group = next(group for group in groups if group["first"] == first)
    rows = cues[first - 1 : group["last"]]
    recording = group["takes"][take - 1]
    return dict(enumerate(segment_take(recording, rows)[2], first))


def insert(number, clip, start, end):
    cue = cues[number - 1]
    left, right = map(float, cue[2:4])
    assert left <= start < end <= right
    fitted, speed = fit_line(clip, samples(end - start))
    voice[samples(left) : samples(right)] = 0
    voice[samples(start) : samples(start) + len(fitted)] = fitted
    print(number, round(speed, 3), round(start + len(fitted) / RATE, 3))


for group in groups:
    a, b = group["first"], group["last"]
    for j, rec in enumerate(group["takes"], 1):
        selected = [row for row in cues[a - 1 : b] if row[-1] == "V1" and row[6] == rec["file"]]
        if not selected:
            continue
        lines = lines_from(a, j)
        for row in selected:
            i = int(row[0])
            insert(i, lines[i], float(row[4]), float(row[5]))
first = lines_from(23, 1)
second = lines_from(23, 2)
# Discard only the breath after 里, so the syllables get the whole time slot.
insert(24, first[24][: samples(0.76)], 70.745, 71.725)

# Shorten the silence between the two halves to give the words more room.
phrase = second[28]
pause = samples(0.94)
fade = samples(0.012)
left = phrase[:pause].copy()
right = phrase[pause + samples(0.125) :].copy()
left[-fade:] *= np.linspace(1, 0, fade)
right[:fade] *= np.linspace(0, 1, fade)
insert(28, np.concatenate([left, right]), 79.19, 81.475)
insert(29, second[29], 81.57, 84.20)

# The new contextual take has a lower, gentler onset following 追悼.
fleet = decode(LOCAL / "takes" / "fleet-1.mp3")[samples(4.51) : samples(5.92), 0]
insert(36, fleet, 106.065, 107.94)


def take(first, number):
    group = next(item for item in groups if item["first"] == first)
    rows = cues[first - 1 : group["last"]]
    recording = group["takes"][number - 1]
    lines = segment_take(recording, rows)[2]
    return dict(enumerate(lines, first))


def shorten_pause(line, begin, end):
    left = line[: samples(begin)].copy()
    right = line[samples(end) :].copy()
    fade = samples(0.009)
    assert max(abs(left[-fade:]).max(), abs(right[:fade]).max()) < 0.015
    left[-fade:] *= np.linspace(1, 0, fade)
    right[:fade] *= np.linspace(0, 1, fade)
    return np.concatenate([left, right])


def replace(number, clip, start, end):
    left, right = map(float, cues[number - 1][2:4])
    assert left <= start < end <= right
    fitted, speed = fit_line(clip, samples(end - start))
    voice[samples(left) : samples(right)] = 0
    voice[samples(start) : samples(start) + len(fitted)] = fitted
    print(number, round(speed, 3), start, round(start + len(fitted) / RATE, 3))


# Move some of the silence before the second clause into its spoken words.
opening = take(1, 1)
replace(5, shorten_pause(opening[5], 0.81, 0.95), 12.53, 15.84)
gravity = take(8, 1)
replace(11, gravity[11], 31.45, 33.49)
replace(13, gravity[13], 37.70, 39.68)
home = take(16, 2)
replace(16, shorten_pause(home[16], 1.24, 1.34), 45.76, 49.38)
replace(17, shorten_pause(home[17], 0.75, 0.96), 49.73, 52.10)
sun = take(23, 1)
replace(23, shorten_pause(sun[23], 0.73, 0.86), 67.78, 70.44)
replace(25, take(23, 2)[25], 71.83, 73.245)

# Source boundaries are in the quiet gaps of the continuous 29–35 pickup.
vow = decode(LOCAL / "takes" / "vow-1.mp3")[:, 0]
promise = vow[samples(3.52) : samples(7.69)]
replace(30, shorten_pause(promise, 0.81, 1.16), 84.57, 89.16)
replace(31, vow[samples(8.46) : samples(11.08)], 89.87, 93.01)
replace(32, vow[samples(11.49) : samples(14.16)], 93.42, 96.60)
replace(33, vow[samples(14.58) : samples(16.98)], 97.10, 100.35)

write_wave(OUT / "voice.wav", voice, 1)
