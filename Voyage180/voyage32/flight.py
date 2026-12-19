"""B32 moves the eye over the starboard shoulder of the flagship."""

from voyage31.flight import *
import voyage31.flight as orig


def opening32(t):
    return t


def oldkey(sec):
    eye, view, lens = orig.cam(sec / 0.9)
    fwd = view[2]
    return [sec, *eye, np.degrees(np.arctan2(fwd[0], fwd[1])), np.degrees(np.arcsin(fwd[2])), lens * 36]


# seconds, eye xyz, yaw, pitch, lens
moves = np.array(
    [
        [-1, 394.8, 188.1, 104.9, -25.6, -22.5, 45.0],
        [0, 393.5, 185.55, 105.6, -23.6, -23.1, 44.5],
        [1.0, 393.5, 182.1, 106.25, -21.6, -22.1, 42.0],
        [1.75, 392.4, 176.7, 106.76, -18.0, -20.0, 40.1],
        [2.45, 385.6, 163.0, 107.36, -17.5, -16.7, 37.3],
        [3.42, 364.3, 126.0, 110.2, -22.9, -11.9, 33.2],
        [4.30, 355.4, 74.0, 116.3, -28.8, -10.3, 30.5],
        [5.25, 381.0, 4.0, 141.0, -33.5, -9.6, 29.0],
        [6.25, 443.0, -90.0, 200.0, -36.2, -10.8, 28.05],
        [7.55, 548.0, -200.0, 298.0, -37.0, -13.1, 27.65],
        [8.75, 612.0, -279.0, 382.0, -37.5, -15.2, 27.7],
        [9.85, 639.0, -340.0, 442.0, -38.0, -16.45, 27.95],
        [11.0, 632.0, -399.0, 487.0, -38.35, -16.75, 28.15],
        [12.25, 586.0, -458.0, 533.0, -37.3, -15.45, 28.85],
        [13.45, 521.0, -510.0, 581.0, -35.25, -13.05, 30.0],
        oldkey(15.55),
        oldkey(16.4),
        oldkey(17.25),
        oldkey(18.25),
        oldkey(19.25),
    ],
    float,
)
track = curve(moves, np.arange(-100, 1926) * 0.01)
for i, width in enumerate([0.305, 0.302, 0.30, 0.34, 0.32, 0.32]):
    kern = np.exp(-0.5 * (np.arange(-125, 126) * 0.01 / width) ** 2)
    track[:, i] = np.convolve(track[:, i], kern / kern.sum(), "same")


def cam(t):
    s = t * 0.9
    if s >= 17.3:
        return orig.cam(t)
    u = (s + 1.0) * 100
    j = int(u)
    q = track[j] + (u - j) * (track[j + 1] - track[j])
    if s > 14.8:
        q += ease31(14.8, 17.3, s) * (np.asarray(oldkey(s)[1:]) - q)
    return q[:3], angles(*q[3:5]), q[5] / 36.0


def dynamics(t):
    xyz, age, r, b, f = orig.dynamics(t)
    s = t * 0.9
    if 8.0 < s < 19.8:
        xyz = xyz.copy()
        xyz[hero, 24, 1] -= 145.0 * pulse31(s, 8.0, 13.9, 14.3, 19.8)
    return xyz, age, r, b, f
