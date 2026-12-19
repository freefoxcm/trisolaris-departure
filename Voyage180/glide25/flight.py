"""B25: an absolute 75 degree port bank with a continuous change of direction."""

from rim21.flight import *
import rim21.flight as base

start, apex, release = 150.28, 151.875, 156.50
peak = 75.0
initial = base.bank18(start / 0.9)
rate0 = (base.bank18((start - 0.001) / 0.9) - base.bank18((start + 0.001) / 0.9)) / 0.002
lead, brake = 0.60, 0.38
k = 2.0 / np.pi
in_rate = (peak + initial - 0.5 * lead * rate0) / (apex - start - 0.5 * lead - brake * (1.0 - k))
out_rate = 49.5
# Match angular acceleration at the reversal. There is no constant-bank interval.
lift = brake * out_rate / in_rate
switch, blend, finish, tail = 153.31, 0.90, 156.43, 0.83
late_rate = (peak + 64.0 - out_rate * (switch - apex - lift * (1.0 - k) + blend * 0.5)) / (
    finish - switch - 0.5 * (blend + tail)
)


def integral(x, d):
    """Area under a half-cosine ease from 0 to 1."""
    if x <= 0:
        return 0.0
    if x >= d:
        return x - d * 0.5
    return 0.5 * (x - d / np.pi * np.sin(x * np.pi / d))


def bank25(t):
    s = 0.9 * t
    old = base.bank18(t)
    if s <= start or s >= release:
        return old
    if s < apex - brake:
        x = s - start
        b = initial - rate0 * x - (in_rate - rate0) * integral(x, lead)
        return b + (old - initial + rate0 * x) * (1.0 - easing(start, start + 0.23, s))
    if s < apex:
        return -peak + in_rate * brake * k * (1.0 - np.cos((apex - s) / (brake * k)))
    if s < apex + lift:
        return -peak + out_rate * lift * k * (1.0 - np.cos((s - apex) / (lift * k)))
    b = -peak + out_rate * (s - apex - lift * (1.0 - k))
    b += (late_rate - out_rate) * integral(s - switch, blend)
    b -= late_rate * integral(s - finish + tail, tail)
    return b + (old - b) * easing(155.95, release, s)


def cam(t):
    eye, view, lens = base.cam(t)
    if start < 0.9 * t < release:
        delta = np.radians(bank25(t) - base.bank18(t))
        c, s = np.cos(delta), np.sin(delta)
        view = view.copy()
        view[:2] = np.array([[c, -s], [s, c]]) @ view[:2]
    return eye, view, lens
