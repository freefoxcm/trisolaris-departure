"""B28 changes only the first port bank. Times are in screen seconds."""

from snap26.flight import *
import snap26.flight as original

peak = 45.0
entry_rate = (peak + initial - 0.5 * lead * rate0) / (apex - start - 0.5 * lead - brake * (1.0 - k))


def bank28(t):
    s = 0.9 * t
    b = original.bank26(t)
    if not start < s < 153.45:
        return b

    # Preserve the incoming drift and blend back after the zero crossing.
    def blend(x):
        u = min(1.0, max(0.0, x))
        return u**3 * (10.0 - 15.0 * u + 6.0 * u * u)

    if s < apex - brake:
        return b + (in_rate - entry_rate) * integral(s - start, lead)
    if s < apex:
        # Match the return acceleration in the final fraction of the turn.
        x = (apex - s) / brake
        r = entry_rate + (in_rate * peak / original.peak - entry_rate) * blend(1.0 - x)
        return -peak + r * brake * k * (1.0 - np.cos(x / k))
    w = blend((153.45 - s) / 0.62)
    return b * (1.0 + (peak / original.peak - 1.0) * w)


def cam(t):
    eye, view, lens = original.cam(t)
    if start < 0.9 * t < 153.45:
        delta = np.radians(bank28(t) - original.bank26(t))
        c, s = np.cos(delta), np.sin(delta)
        view = view.copy()
        view[:2] = np.array([[c, -s], [s, c]]) @ view[:2]
    return eye, view, lens
