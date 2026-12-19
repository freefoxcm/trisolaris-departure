from camera51 import *


def sidecam():
    def side(t):
        a = V((408.38, 88.84, -94.98))
        off = V((22.18, -5.66 + 4.4 * t, 5.6 - 1.75 * t))
        return a, off, a

    o = mount("B52 · 检修臂侧视", 55, 4, 97, 96, side)
    return o


def append():
    out = []
    for k, desc, tar, shift, drift, lens, start, span in [
        ("14", "散热翼 · 双列百叶", (55, -2, 18), (22, 43, 44), (-8, 1, 0), 58, 2161, 180),
        ("27", "C08 · 压力门", (-13.1, 14.1, -32.25), (-5.9, 23, 3.2), (2.2, 0, -0.9), 55, 2341, 240),
    ]:
        a = ships[k].matrix_world @ V(tar)

        def pose(t):
            delta = t - 0.5
            off = V(shift) + V(drift) * delta
            return a, off, a

        out.append(mount("B52 · " + desc, lens, 4.5, start, span, pose))
    s.frame_end = 2580
    return out


def custom(k):
    pos, shift, mm = {
        "12": ((43, -3, 8), (16, -42, 29), 54),
        "08": ((4, -72, 4), (120, -193, 85), 55),
        "tools": ((409.18, 91.95, -96.25), (8, -2.8, 1.9), 53),
        "arm": ((408.4, 88.6, -94.96), (22, -6, 7), 53),
    }[k]
    a = ships[k if k.isdigit() else "01"].matrix_world @ V(pos)
    off = V(shift)
    cd = b.data.cameras.new(k)
    q = b.data.objects.new(k, cd)
    s.collection.objects.link(q)
    q.location = a + off
    q.rotation_euler = (-off).to_track_quat("-Z", "Y").to_euler()
    cd.lens = mm
    cd.clip_end = 30000
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 5.6
    cd.dof.focus_distance = off.length
    return q
