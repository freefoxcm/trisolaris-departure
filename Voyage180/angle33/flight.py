from voyage33.flight import *
import voyage33.flight as base33
import os


# Adjust orbit azimuth, elevation, distance, aim offset and focal length.
def orbit(t, params):
    eye, v, l = base33.cam(t)
    s = 0.9 * t
    if s < 165.5:
        return eye, v, l
    factor = ease31(165.74, 169.40, s)
    if params is None:
        # Let the foreground fill the frame again as the camera settles.
        u = ease31(169.6, 179.96, s)
        first = np.array([4.7, -2.05, 0.185, 1.15, 1.35, 0.06])
        last = np.array([3.8, -1.55, 0.155, 1.55, 1.55, 0.044])
        params = first * (1.0 - u) + last * u
    offset, tilt, pull, pan, pitch, scale = np.asarray(params) * factor
    anchor = base33.dynamics(t)[0][hero, 0]
    rel = eye - anchor
    R = np.linalg.norm(rel)
    az = np.arctan2(*rel[:2]) + np.radians(offset)
    el = np.arcsin(rel[2] / R) + np.radians(tilt)
    rel = R * (1.0 + pull) * np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)])
    h = np.degrees(np.arctan2(*v[2, :2])) + pan
    a = np.degrees(np.arcsin(v[2, 2])) + pitch
    b = np.arctan2(-v[0, 2], v[1, 2])
    w = angles(h, a)
    w[:2] = np.array([[np.cos(b), -np.sin(b)], [np.sin(b), np.cos(b)]]) @ w[:2]
    return anchor + rel, w, l * (1.0 + scale)


options = {"A": None, "B": (4.0, -1.94, 0.33, 1.1, 1.4, 0.012), "O": (0, 0, 0, 0, 0, 0)}
grid = [(n + str(i), t, p) for n, p in options.items() for i, t in enumerate((169.75, 172.4, 179.958))]
preset = options[os.getenv("LOOK", "A")]


def cam(t):
    return orbit(t, preset)
