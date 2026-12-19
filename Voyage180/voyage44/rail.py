"""B43 camera with staggered arrivals along the flagship's flight lanes."""

from pathlib import Path
import sys

out = Path(__file__).resolve().parent
voyage = out.parent
sys.path.insert(0, str(voyage))
from voyage43 import rail as arc
from voyage43.rail import prev, np, scene, ease, hero, station, dynamics, camera, base

# Time of passage, time at station, side offset, vertical clearance, initial
# tangent relative to the camera's horizontal bearing, slope, tangent length.
high = {
    5: (12.3, 22.8, -10, 44, -0.19, -0.245, 1490),
    11: (14.1, 24.7, 12, 54, 0.02, -0.225, 1550),
    6: (15.9, 27.3, 22, 63, 0.21, -0.225, 1420),
    1: (19.3, 34.0, -25, 126, -0.16, -0.25, 1160),
    4: (36.2, 51.6, 43, 148, 0.24, -0.19, 1290),
}
# Remaining ships use parallel lanes, indexed by ship. Cruise speed is in
# scene units per second. Brake progressively into the B43 station.
lanes = {
    13: (29.0, 355),
    3: (44.8, 294),
    21: (34.8, 545),
    14: (37.5, 492),
    7: (39.2, 575),
    16: (42.4, 540),
    15: (44.3, 505),
    22: (46.1, 462),
    23: (39.5, 214),
    10: (55.8, 188),
}
ids = list(high) + list(lanes)
starts = {}
for i, (t, end, dx, dz, side, slope, length) in high.items():
    eye, v, f = camera(t)
    start = eye + dx * v[0] + [0, 0, dz]
    direction = v[2].copy()
    direction[2] = 0
    direction /= np.linalg.norm(direction)
    handle = start + (direction + v[0] * side + [0, 0, slope]) * length
    starts[i] = start, handle


def arrival(s, i, target):
    if i in lanes:
        end, speed = lanes[i]
        left = max(0, end - s)
        brake = 7 if i in (10, 23) else 4.8
        u = min(left / brake, 1)
        lag = speed * (max(0, left - brake) + brake * (u**3 - 0.5 * u**4))
        p = target - [0, lag, 0]
        vel = np.array([0.0, speed * u * u * (3 - 2 * u), 0.0])
        if i in (21, 22, 3):
            # Clear the outsides of both strategic ships before moving in.
            x, start, dt = {21: (-570.0, 25.0, 8.0), 22: (560.0, 33.0, 10.0), 3: (-270.0, 35.0, 9.0)}[i]
            z = np.clip((s - start) / dt, 0.0, 1.0)
            p[0] += x * (1 - ease(start, start + dt, s))
            vel[0] = -x * 30 * z * z * (1 - z) ** 2 / dt
        return p, vel
    t, end, *_ = high[i]
    a, b = starts[i]
    if s >= end:
        return target, np.zeros(3)
    rate = 2.15 / (end - t)
    if s < t:
        vel = 3 * (b - a) * rate
        return a + (s - t) * vel, vel
    c = target - [0, 850, 0]
    z = (end - s) / (end - t)
    w = z**2.15
    u = 1 - w
    p = w**3 * a + 3 * w * w * u * b + 3 * w * u * u * c + u**3 * target
    vel = 3 * rate * z**1.15 * (w * w * (b - a) + 2 * w * u * (c - b) + u * u * (target - c))
    return p, vel


def flight(s, xyz):
    xyz = arc.place(s, xyz)
    velocity = np.zeros((25, 3))
    for i in ids:
        xyz[hero, i], velocity[i] = arrival(s, i, xyz[hero, i])
    speed = np.linalg.norm(velocity, axis=1)
    h = np.arctan2(velocity[:, 0], velocity[:, 1])
    a = np.arctan2(velocity[:, 2], np.linalg.norm(velocity[:, :2], axis=1))
    ch, sh = np.cos(h), np.sin(h)
    ca, sa = np.cos(a), np.sin(a)
    rot = np.array(
        [[ch, sh * ca, -sh * sa], [-sh, ch * ca, -ch * sa], [np.zeros(25), sa, ca]]
    ).transpose(2, 0, 1)
    return xyz, h, a, rot, speed


def place(s, xyz):
    return flight(s, xyz)[0]
