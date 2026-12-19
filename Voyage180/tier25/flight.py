"""25 ships, same Beacon geometry. Local x right, y forward and z up."""

from wake.flight import *
from wake import flight as wake
from collections import Counter

# Hull index in the original R11 cache. Two existing supply variants are repeated.
source_ids = [0, 1, 17, 3, 4, 5, 6, 7, 8, 9, 25, 5, 9, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
names = [wake.names[i] for i in source_ids]
supply = [17, 8, 9, 12, 18, 2]
watch = [19, 20]
relay = [24]
scale_by_name = {names[i]: 1.26 * 1.30 for i in supply}
scale_by_name.update({names[i]: 1.40 for i in watch})
scale_by_name.update({names[i]: 1.35 for i in relay})
for part in ["Radar.20", "Radar.21", "Array.20", "Array.21"]:
    scale_by_name[part] = 1.40


def scaled_geometry(name, blob):
    if name not in scale_by_name:
        return blob
    v = np.frombuffer(blob, dtype=np.float32).copy().reshape(-1, 10)
    v[:, :3] *= scale_by_name[name]
    return v.tobytes()


def rescale(jets, bounds):
    # Duplicate outlets by hull, but scale every mesh and bounding box only once.
    jets[:] = [
        (np.asarray(jets[old]) * scale_by_name.get(n, 1.0)).tolist()
        for old, n in zip(source_ids, names)
    ]
    for n, k in scale_by_name.items():
        bounds[n] = (np.array(bounds[n]) * k).tolist()


_, jets0, boxes = json.loads((Path(__file__).resolve().parents[1] / "beacon/models.json").read_text())
rescale(jets0, boxes)
nozzle = np.array([np.mean(np.array(a)[:, :3], axis=0) for a in jets0])
top = [5, 11, 6]
upper = [13, 1, 4, 3]
spine = [19, 23, 0, 10, 20]
lower = [21, 14, 7, 16, 15, 22]
base = supply
rows = [top, relay, upper, spine, lower, base]
assert sorted(sum(rows, [])) == list(range(25))
target = np.zeros((25, 3))


def rank(ids, x, z, y):
    target[ids] = np.column_stack([x, y, np.full(len(ids), z)]) - nozzle[ids]


rank(top, [-270, 0, 270], 968, [2540, 2750, 2540])
# Align the actual hull along the flagship axis, independent of its off-centre nozzle.
target[24] = [0.0, 1480.0, 660.0]
rank(upper, [-1360, -675, 675, 1360], 340, [710, 1140, 1140, 710])
rank(spine, [-1510, -760, 0, 760, 1510], 0, [-270, -420, -140, -420, -270])
rank(lower, [-875, -525, -175, 175, 525, 875], -409, [1510, 1710, 1910, 1910, 1710, 1510])
rank(base, [-975, -585, -195, 195, 585, 975], -705, [-1370, -1250, -1140, -1140, -1250, -1370])
target[0] = 0
# Mirrored steps down from the flagship. Preserve all fore-aft and lateral offsets.
strategic = [23, 10]
target[strategic, 2] -= 140.0
target[watch, 2] -= 270.0
fixed = centers[:, None, :] + target[None, :, :]


def dynamics(t):
    xyz, *stats = wake.dynamics(t)
    result = fixed.copy()
    result[:, :, 1] += xyz[:, 0:1, 1]
    return (result, *(arr[:, source_ids] for arr in stats))


def validate():
    counts = Counter(n.split(".")[0] for n in names)
    assert counts == dict(
        Mothership=1, Vigil=2, Attack=6, Scout=3, Escort=4, Supply=6, Relay=1, Watch=2
    )
    mn, mx = np.array([boxes[n] for n in names]).transpose(1, 0, 2)
    for i in watch:
        for part in ("Radar", "Array"):
            b = np.array(boxes[part + "." + str(i + 1)])
            mn[i] = np.minimum(mn[i], b[0])
            mx[i] = np.maximum(mx[i], b[1])
    lo = target + mn
    hi = target + mx
    gap = np.maximum(lo[:, None] - hi[None, :], lo[None, :] - hi[:, None])
    for title, axes in [("Top", [0, 1]), ("Rear", [0, 2])]:
        dist = gap[:, :, axes].max(2)
        print(title, "min projected separation", dist[np.triu_indices(25, 1)].min())
        assert not np.any(np.triu(dist < 0, 1))
    assert hi[supply, 1].max() < lo[relay, 1].min()
    assert target[24, 0] == target[0, 0] and lo[24, 1] > hi[0, 1]
    print("Bow clearance:", lo[24, 1] - hi[0, 1])
    assert lo[lower, 1].min() > hi[[0, 23, 10], 1].max()
    print(counts, "overall bounds", lo.min(0), hi.max(0))
    for r in rows:
        if r == relay:
            continue
        if r == spine:
            assert np.allclose((target + nozzle)[r, 2], [-270, -140, nozzle[0, 2], -140, -270])
            continue
        tails = target[r] + nozzle[r]
        assert np.max(abs(tails[:, 0] + tails[::-1, 0])) < 0.1 and np.ptp(tails[:, 2]) < 1.0


if __name__ == "__main__":
    validate()

# Hold the previous dolly and heading. Open up for the deeper rear transport rank.
from order.flight import pose as original_pose


def pose(t):
    p = original_pose(t)
    first = smooth(38.0, 74.0, t) * (1.0 - smooth(79.0, 106.0, t))
    outer = smooth(112.0, 126.0, t) * (1.0 - smooth(128.0, 142.0, t))
    p[4] -= 4.8 * first + 1.85 * outer
    p[5] *= 1.0 - 0.112 * first - 0.075 * outer
    return p


def cam(t):
    x, y, z, h, a, l = pose(t)
    h, a = np.radians([h, a])
    f = np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])
    r = np.array([cos(h), -sin(h), 0])
    return np.array([x, y, z]), np.stack([r, np.cross(r, f), f]), l / 36
