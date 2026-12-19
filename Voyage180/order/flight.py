"""Five fixed ranks. Positions in metres relative to each flagship (+Y forward)."""

from wake.flight import *
from wake import flight as wake

supply = [17, 8, 9, 18]
factor = 1.26
scale_by_name = {names[i]: factor for i in supply}


def scaled_geometry(name, blob):
    if name not in scale_by_name:
        return blob
    v = np.frombuffer(blob, dtype=np.float32).copy().reshape(-1, 10)
    v[:, :3] *= scale_by_name[name]
    return v.tobytes()


def rescale(jets, bounds):
    for i in supply:
        jets[i] = (np.asarray(jets[i]) * factor).tolist()
        bounds[names[i]] = (np.array(bounds[names[i]]) * factor).tolist()


_, jets0, boxes = json.loads((Path(__file__).resolve().parents[1] / "beacon/models.json").read_text())
rescale(jets0, boxes)
nozzle = np.array(
    [np.mean(np.array(a)[:, :3], axis=0) for a in jets0 + [jets0[5], jets0[2], jets0[11]]]
)
top = [24, 5, 27, 6, 26]
upper = [1, 13, 3, 11, 28, 10, 4, 12]
spine = [19, 23, 0, 25, 20]
lower = [2, 21, 14, 7, 16, 15, 22, 29]
base = supply
assert sorted(top + upper + spine + lower + base) == list(range(30))
target = slots.copy()


def rank(ids, pitch, z, y):
    x = (np.arange(len(ids)) - 0.5 * (len(ids) - 1)) * pitch if np.isscalar(pitch) else pitch
    target[ids, 0] = x - nozzle[ids, 0]
    target[ids, 2] = z - nozzle[ids, 2]
    target[ids, 1] = y - nozzle[ids, 1]


rank(top, 232, 656, [1000, 1320, 1480, 1320, 1000])
rank(upper, 328, 335, [-115, -15, 80, 160, 160, 80, -15, -115])
rank(spine, [-1350, -760, 0, 760, 1350], 0, [-20, -180, -140, -180, -20])
rank(lower, 300, -416, [185, 365, 450, 540, 540, 450, 365, 185])
rank(base, 312, -665, [-445, -395, -395, -445])
target[0] = slots[0]
fixed = centers[:, None, :] + target[None, :, :]


def dynamics(t):
    xyz, age, r, b, f = wake.dynamics(t)
    # One translation per squadron. Preserve the ignition ripple in the engines only.
    xyz = fixed.copy() + np.array([0.0, 1.0, 0.0]) * xyz[:, 0:1, 1:2]
    return xyz, age, r, b, f


def pose(t):
    p = wake.pose(t)
    glide = smooth(22.0, 44.0, t) * (1.0 - smooth(44.0, 69.0, t))
    p[0] -= glide * 90
    p[2] -= glide * 135
    p[3] += glide * 0.6
    p[4] += glide * 1.35
    return p


def cam(t):
    x, y, z, h, a, l = pose(t)
    h, a = np.radians([h, a])
    f = np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])
    r = np.array([cos(h), -sin(h), 0])
    return np.array([x, y, z]), np.stack([r, np.cross(r, f), f]), l / 36
