"""Film time to B41 scene time, seconds. Slopes are camera speed ratios."""

from pathlib import Path
import numpy as np

out = Path(__file__).resolve().parent
voyage = out.parents[1]
anchors = np.array(
    [
        (0, 0, 1),
        (8, 8, 1),
        (15.5, 18.8, 1.65),
        (21, 27.85, 1.74),
        (23.62, 31.78, 1.03),
        (25.75, 33.72, 1.01),
        (32, 40.54, 1.07),
        (39, 48.04, 1.055),
        (43, 52.08, 1.02),
        (46, 55.46, 1.32),
        (49.76, 61.30, 1.69),
        (52.34, 65.95, 1.8),
        (55.8, 72.04, 1.76),
        (59.6, 79.18, 1.48),
        (62.15, 82.05, 0.89),
        (69.85, 88.6, 0.78),
        (74.7, 92.1, 0.61),
        (82, 96, 0.47),
        (94, 100.9, 0.42),
        (102, 104.44, 0.52),
        (108, 108, 1),
        (180, 180, 1),
    ]
)


def scene(s):
    i = np.clip(np.searchsorted(anchors[:, 0], s, side="right") - 1, 0, len(anchors) - 2)
    a, x, m = anchors[i].T
    b, y, n = anchors[i + 1].T
    u = (s - a) / (b - a)
    return x + (y - x) * u * u * (3 - 2 * u) + (b - a) * u * (1 - u) * (m * (1 - u) - n * u)


def film(t):
    seconds = np.linspace(0, 180, 180001)
    return np.interp(t, scene(seconds), seconds)
