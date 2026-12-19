from scene51 import *


def mount(name, lens, stop, first, count, fn):
    cd = b.data.cameras.new(name)
    cam = b.data.objects.new(name, cd)
    s.collection.objects.link(cam)
    cam.rotation_mode = "QUATERNION"
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.1
    cd.clip_end = 28000
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = stop
    cd.dof.aperture_blades = 9
    prior = None
    for j in range(-2, count + 2):
        t = j / (count - 1)
        aim, off, focus = fn(t)
        cam.location = aim + off
        q = (-off).to_track_quat("-Z", "Y")
        if prior and q.dot(prior) < 0:
            q.negate()
        cam.rotation_quaternion = q
        prior = q.copy()
        cd.dof.focus_distance = (focus - cam.location).dot((-off).normalized())
        f = first + j
        for a in ("location", "rotation_quaternion"):
            cam.keyframe_insert(data_path=a, frame=f)
        cd.dof.keyframe_insert(data_path="focus_distance", frame=f)
    marker = next((m for m in s.timeline_markers if m.frame == first), None)
    if marker is None:
        marker = s.timeline_markers.new(name, frame=first)
    marker.name = name
    marker.camera = cam
    return cam


def rail(t):
    # C2 ease-out, with a slight continued dolly during the final second.
    x = min(t / 0.755, 1.0)
    p = (x - x**3 + 0.5 * x**4) / 0.5
    p = p if x < 1 else 1.0
    a = V((419.3, 68.2, -101.0)).lerp(V((408.45, 85.25, -95.1)), p)
    off = V((22.0, -29.0, 19.0)).lerp(V((14.35, -19.92, 18.60)), p) + V((1.5, -0.9, 0.8)) * (1.0 - t)
    off.x += 2.5 * (1.0 - p) * p
    f = V((418.3, 68.0, -100.4)).lerp(V((406.72, 85.0, -91.17)), p)
    u = max(0.0, min((t - 0.52) / 0.24, 1.0))
    f = f.lerp(V((407.2, 84.1, -97.1)), u * u * (3 - 2 * u))
    return a, off, f


def passes():
    cams = []
    for i, (k, name, mm, ap, at, travel, shift, arc) in enumerate(
        [
            ("05", "护卫舰 · 翼面检修", 52, 4.0, (46, -4, 12), (32, 7, 0), (70, 82, 105), (-27, 14, 5)),
            (
                "06",
                "侦察舰 · 双喷口",
                52,
                4.5,
                (0, -48, -1.3),
                (-4, 1, 0),
                (19, -100, -14),
                (-28, -3, 9),
            ),
            (
                "08",
                "攻击舰 · 受热肩甲",
                55,
                4.0,
                (4, -72, 4),
                (14, 8, 2),
                (120, -193, 85),
                (24, 18, -9),
            ),
        ]
    ):
        root = ships[k].matrix_world.copy()

        def pose(t):
            u = (t - 0.5) * 0.85 + 0.075 * sin(pi * (t - 0.5))
            a = root @ (V(at) + V(travel) * u)
            off = root.to_3x3() @ (V(shift) + V(arc) * u)
            return a, off, a

        cams.append(mount("B51 · " + name, mm, ap, 1801 + i * 120, 120, pose))
    s.frame_end = 2160
    return cams


def deck():
    return mount("B51 · 检修灯与接驳口", 47, 2.8, 97, 96, rail)
