"""Forward flight through layered squadrons. Same rail and final slots."""

from voyage_forward import *
import voyage_ranks as reference

orig = orig.copy()
launch = launch.copy()
reflow = json.loads((Path(__file__).parent / "cohort/layout.json").read_text())
subsidiary = np.zeros_like(launch)
for g, i, x, y, z, row, bank in reflow:
    orig[g, i] = x, y, z
    if row < 0:
        continue
    subsidiary[g, i] = 1
    launch[g, i] = 135.00 + (11 - row) * 0.81 - bank * 0.405
prime = launch - 2.3
prime[hero] = 124.95 + offsets * 0.62
duration = arrival - launch
v = (target[:, :, 1] - orig[:, :, 1]) / travel(duration)
overtakes = np.array([[g, i] for g, i, *_ in passes])
pg, pii = overtakes.T
# First 3 s of a flyby follow its authored velocity; blend the remaining distance by cruise.
pass_speed = np.array([j[-1] for j in passes])
dv = pass_speed - v[pg, pii]
# Every ship in the same unit keeps its relative position during the initial burn.
cruise = v.copy()
for g in np.where(subsidiary.any(axis=1))[0]:
    slots = subsidiary[g] > 0
    cruise[g, slots] = v[g, slots].mean()
delta = cruise - v
# Match both the previous end-card coordinates and their velocity without a cut.
end_speed_delta = reference.v * (1 - (1.5 / (reference.duration + 1.5)) ** 2) - v * (
    1 - (1.5 / (duration + 1.5)) ** 2
)


def dynamics(t):
    if t >= arrival:
        return reference.dynamics(t)
    a = t - launch
    u = np.maximum(a, 0)
    y = orig[:, :, 1] + (v + delta * (1 - ease((u - 3.0) / 9))) * travel(u)
    y[pg, pii] += dv * travel(u[pg, pii]) * (1 - ease((u[pg, pii] - 3.2) / 9))
    # The following squadrons begin aft of the lane, never parked across the camera route.
    y[pg, pii] -= pass_speed * 9 * ease(np.clip(-a[pg, pii] / 13.0, 0, 1))
    if t > 151:
        y += end_speed_delta * (t - arrival) * ((t - 151) / (arrival - 151)) ** 5
    lateral = ease((a - 3.35) / np.maximum(3, duration - 3.35))
    xyz = orig + (target - orig) * lateral[:, :, None]
    xyz[:, :, 1] = y
    if t > 161:
        xy = reference.dynamics(t)[0][:, :, ::2]
        xyz[:, :, ::2] += (xy - xyz[:, :, ::2]) * ease((t - 161) / 4)
    ramp = smooth(0, 2.1, t - prime)
    kick = smooth(-0.23, 0.29, a)
    burn = (0.36 + 0.64 * np.exp(-(((a - 0.42) / 0.84) ** 2))) * kick
    flash = np.exp(-(((a - 0.15) / 0.37) ** 2))
    return xyz, a, ramp, burn, flash
