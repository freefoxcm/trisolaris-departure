"""B26 uses B25 flight and bank everywhere except on the exit from the first gate."""

from glide25.flight import *
import glide25.flight as b25

# Integrate velocity so the turn has no hold at the apex. Match acceleration
# there, and rejoin the original starboard roll at its exact angle and rate.
rise = 0.285
rate = 96.0
accel = in_rate / (brake * k)
change = 0.70
taper = 0.46
rejoin = 154.64
ease_back = 0.70
last = rejoin - apex
end_angle = b25.bank25(rejoin / 0.9)


def lift_area(x):
    u = x / rise
    return rate * rise * (u**3 - 0.5 * u**4) + accel * rise**2 * (
        0.5 * u * u - 2 * u**3 / 3 + 0.25 * u**4
    )


first = lift_area(rise) + rate * (change - rise + taper * 0.5)
cruise = (peak + end_angle - first - late_rate * ease_back * 0.5) / (
    last - change - 0.5 * (taper + ease_back)
)


def bank26(t):
    s = 0.9 * t
    if s <= apex or s >= rejoin:
        return b25.bank25(t)
    x = s - apex
    if x < rise:
        return -peak + lift_area(x)
    return (
        -peak
        + lift_area(rise)
        + rate * (x - rise)
        + (cruise - rate) * integral(x - change, taper)
        + (late_rate - cruise) * integral(x - last + ease_back, ease_back)
    )


def cam(t):
    eye, view, lens = b25.cam(t)
    if apex < 0.9 * t < rejoin:
        delta = np.radians(bank26(t) - b25.bank25(t))
        c, s = np.cos(delta), np.sin(delta)
        view = view.copy()
        view[:2] = np.array([[c, -s], [s, c]]) @ view[:2]
    return eye, view, lens
