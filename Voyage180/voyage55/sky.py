"""Three individually projected photospheres, atmospheric eclipse and reduced lens glare."""

from math import sin, cos, radians
import numpy as np

bodies = [(-49.0, -4.45, 0.023), (-54.2, -7.16, 0.012), (-57.9, -3.52, 0.0075)]


def smooth(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def direction(az, alt):
    h, a = radians(az), radians(alt)
    return np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])


def orbit(t):
    # As the camera leaves orbit the sky moves left as a whole; the three
    # stars keep their angular separation. Only the foreground globe crosses them.
    retreat = 41 * smooth(100.0, 156.0, t)
    u = smooth(23.0, 83.0, t)
    pole = direction(-81.0 + 27.8 * u - retreat, -10.9 + 3.05 * u)
    radius = 0.124 + 0.039 * u - 0.068 * smooth(104.0, 155.0, t)
    bodies3 = [direction(h - retreat, a) for h, a, r in bodies]
    return pole, radius, bodies3


def geometry(t):
    # B5 delayed eclipse, followed by the reverse view on the last orbit.
    if t >= 166:
        da = smooth(184.0, 210.0, t)
        pole = direction(-154.7 + 0.2 * da, 1.2 - 0.32 * da)
        axes = [direction(h, a) for h, a in [(-148.65, 1.92), (-160.0, 0.1), (-152.0, 4.75)]]
        return pole, 0.041 - 0.007 * da, axes
    delay = 6.2 * smooth(28.0, 56.0, t) * (1.0 - smooth(57.0, 76.0, t))
    pole, rad, stars = orbit(t - delay)
    recession = 1.0 - 0.40 * smooth(81.0, 112.0, t)
    axes = [pole + recession * (axis - pole) for axis in stars]
    return (
        pole,
        rad * (1.0 + 0.11 * smooth(62.0, 76.0, t) * (1.0 - smooth(80.0, 99.0, t))) * recession,
        [v / (v @ v) ** 0.5 for v in axes],
    )


def setup(t, view, focal, K, G):
    pole, radius, stars = geometry(t)
    K["home"] = (*pole, radius)
    for i, ((h, a, r), axis) in enumerate(zip(bodies, stars)):
        edge = np.arccos(np.clip(axis @ pole, -1.0, 1.0)) - radius
        K["star" + str(i)] = (*axis, float(edge))
        if i == 0:
            q = view @ axis
            uv = q[:2] * [focal, focal * 16 / 9] / max(q[2], 0.01) + 0.5
            weight = smooth(0, 0.09, min(*uv, *(1 - uv))) * smooth(-0.82 * r, 1.05 * r, edge)
            G["sunPos"] = (*uv, float(weight))


import numpy as np, math, re
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path


def cosmos():
    rng = np.random.default_rng(612)
    n = 2048

    def noise(k):
        return np.asarray(
            Image.fromarray(rng.normal(size=(k, k)).astype("f")).resize(
                (n, n), Image.Resampling.BICUBIC
            )
        )

    a = sum(noise(2**k) * (2 ** (-0.53 * (k - 4))) for k in range(4, 12))
    b = sum(noise(2**k) * (2 ** (-0.7 * (k - 4))) for k in range(3, 12))
    c = sum(abs(noise(2**k)) * (2 ** (-0.5 * (k - 4))) for k in range(4, 12))
    return (
        np.dstack([127 + 36 * a, 127 + 29 * b, 32 + 65 * c, 128 + 40 * noise(1573)])
        .clip(0, 255)
        .astype("uint8")
    )


def stars():
    rng = np.random.default_rng(12)
    W = 6144
    H = 3072
    sky = np.zeros((H, W, 3), "uint8")
    for k, v in [(61000, 0.42), (12000, 0.8), (1260, 1.65)]:
        y = rng.integers(4, H - 4, k)
        x = rng.integers(4, W - 4, k)
        col = (
            (np.array([0.68, 0.83, 1]) + rng.normal(size=(k, 1)) * [0.23, 0.11, -0.09])
            * rng.uniform(0.35, 1.2, (k, 1))
            * 255
            * v
        )
        for i in range(-2, 3):
            for j in range(-2, 3):
                lum = col * np.exp(-(i * i + j * j) / (0.4 + v * 0.89))
                sky[y + i, x + j] = np.maximum(sky[y + i, x + j], lum.clip(0, 255).astype("uint8"))
    return sky
