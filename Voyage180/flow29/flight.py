"""B29. Continue rolling through level, with the original B28 entry and right bank."""

from bank28.flight import *
import bank28.flight as b28

# Film seconds. Integrate the angular speed so neither ease is centered on
# the horizontal attitude as a stop. Both ends match angle, rate and acceleration.
level = 3668 / 24
width = 0.96
recover = 154.45
join = 155.60
fast = peak / original.peak * original.rate


def rate_for(mid):
    start_roll = mid - width * 0.5
    span = join - recover
    distance = b28.bank28(join / 0.9) - b28.bank28(start_roll / 0.9)
    return (distance - fast * width * 0.5 - late_rate * span * 0.5) / (join - mid - span * 0.5)


def through(sec, mid, carry):
    begin = mid - 0.5 * width
    return (
        b28.bank28(begin / 0.9)
        + fast * (sec - begin)
        + (carry - fast) * integral(sec - begin, width)
        + (late_rate - carry) * integral(sec - recover, join - recover)
    )


# Constrain the crossing to the same frame as B28.
lo, hi = 152.72, 152.98
for _ in range(42):
    mid = (lo + hi) * 0.5
    if through(level, mid, rate_for(mid)) < 0:
        lo = mid
    else:
        hi = mid
carry = rate_for(mid)
begin = mid - width * 0.5
assert apex + rise < begin < apex + change and 0 < carry < late_rate < fast


def bank29(t):
    sec = t * 0.9
    if begin < sec < join:
        return through(sec, mid, carry)
    return b28.bank28(t)


def cam(t):
    eye, view, lens = b28.cam(t)
    if begin < 0.9 * t < join:
        delta = np.radians(bank29(t) - b28.bank28(t))
        c, s = np.cos(delta), np.sin(delta)
        view = view.copy()
        view[:2] = np.array([[c, -s], [s, c]]) @ view[:2]
    return eye, view, lens
