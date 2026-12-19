"""B55 sky, camera, fleet and depth-tested exhaust. The rig is resolved at 2580 × 1080."""

from pathlib import Path
import sys, os, json
import moderngl as gl

job = Path(__file__).resolve().parent
voyage = job.parent
sys.path.insert(0, str(voyage))
os.chdir(voyage)
from voyage34.flight import *
from voyage44.rail import camera, scene, flight, arc
from voyage42 import rail as base42
import sky as eclipse_sky
from sky import cosmos, stars

W, H = R = (2580, 1080)
SS = 1


def glsl(key):
    return (job / "glsl" / (key + ".glsl")).read_text(encoding="utf8")


quad = glsl("quad")


def move(s, xyz):
    if s < 60:
        return flight(s, xyz)
    if s < 70:
        xyz = arc.place(s, xyz)
    elif s < 108:
        xyz = base42.place(s, xyz)
    return xyz, np.zeros(25), np.zeros(25), np.eye(3)[None].repeat(25, axis=0), np.zeros(25)


ctx = gl.create_standalone_context()
print(ctx.info["GL_RENDERER"], R, flush=True)


def shader(v, f):
    return ctx.program(vertex_shader=v, fragment_shader=f)


def panel(f):
    p = shader(quad, f)
    return p, ctx.vertex_array(p, [])


def texture(a, mips=True):
    a = np.asarray(a)
    tex = ctx.texture(a.shape[:2][::-1], a.shape[2], a.tobytes())
    if mips:
        tex.build_mipmaps()
    return tex


def target(size, kind="f2", z=False):
    c = ctx.texture(size, 4, dtype=kind)
    c.repeat_x = False
    c.repeat_y = False
    return ctx.framebuffer([c], ctx.depth_renderbuffer(size) if z else None)


def setcam(p):
    p["focal"] = focal
    p["view"].write(view.T.astype("f").tobytes())
    if "eye" in p:
        p["eye"] = tuple(eye)
        p["near"] = near


def cache(fn, make):
    f = voyage.parent / "work" / (fn + ".npy")
    if not f.exists():
        np.save(f, make())
    return texture(np.load(f))


# Only depth survives the hull pass. Color and material shading happen in Cycles.
S = shader(glsl("shipvert"), "#version 330\nvoid main(){}")
J = shader(glsl("jetsvert"), glsl("jetsfrag"))
K, back = panel(glsl("sky"))
G = {}
tex = cache("cosmos", cosmos)
starsTex = cache("stars", stars)
main = target(R, z=True)
buf = ctx.buffer(reserve=60000 * 56, dynamic=True)
jvao = ctx.vertex_array(J, [(buf, "4f 4f 3f 3f/i", "start", "fire", "tint", "dir44")])
levels, jets, bounds = json.loads(Path("beacon/models.json").read_text())
rescale(jets, bounds)
assert len(jets) == len(names) == 25
sizes = np.array([np.ptp(np.array(bounds[n]), axis=0).max() for n in names])

models = {}


def model(n, l, data, spin=0):
    if (n, l) not in models:
        verts = np.fromfile(voyage.parent / "models/proxies" / f"{n}_{l}.bin", "<f4")
        verts *= scale_by_name.get(n, 1.0)
        raw = ctx.buffer(verts)
        fmt = (raw, "3f", "pos")
        ib = ctx.buffer(reserve=256 * 24, dynamic=True)
        vao = ctx.vertex_array(S, [fmt, (ib, "4f 2f/i", "place", "state")], skip_errors=True)
        models[n, l] = (vao, ib)
    vao, ib = models[n, l]
    ib.write(data.astype("f").tobytes())
    S["spin"] = spin
    vao.render(instances=len(data))


eye = np.zeros(3)
view = np.eye(3)
focal = 0.9
near = 1.0
ctx.enable(gl.DEPTH_TEST)
S["shadow"] = 0
# jet arrays with explicit attachment points per nozzle, converging to one star at long range
id0 = np.array([i for i, js in enumerate(jets) for j in js])
ports = np.concatenate(jets)
from streaks import Exposure

streak_layer = Exposure(ctx, gl)


def frame(t, sec):
    global eye, view, focal, near
    screen31 = t * 0.9
    t = opening33(t)
    eye, view, focal = camera(sec) if sec < 108 else cam(t)
    near = (
        0.15
        if t < 12
        else (0.5 if t < 65 else (6.0 if t < 125 else (16.0 - 15.35 * smooth(167.0, 171.0, t))))
    )
    near = max(
        near,
        21.0 * smooth(6.0, 12.0, screen31) * (1.0 - smooth(142.0, 150.0, screen31)),
        24.0 * smooth(167.0, 171.0, screen31),
    )
    eclipse_sky.setup(t, view, focal, K, G)
    main.use()
    main.clear()
    ctx.disable(gl.DEPTH_TEST | gl.BLEND)
    setcam(K)
    K["tex"] = 2
    K["st"] = 3
    K["t"] = t
    tex.use(2)
    starsTex.use(3)
    back.render(vertices=3)
    background = main.read(components=3, dtype="f2", alignment=1)
    main.clear()
    main.color_mask = (False, False, False, False)
    main.use()
    setcam(S)
    ctx.enable(gl.DEPTH_TEST)
    xyz, age, ramp, burn, flash = dynamics(t)
    xyz, heading44, pitch44, rot44, speed44 = move(sec, xyz)
    ref = view @ (xyz[hero, 0] + nozzle[0] - eye)
    G["leadNozzle"] = tuple(
        0.5 + ref[:2] * [focal * 0.7441860465116279, focal * 16.0 / 9.0] / max(ref[2], 0.001)
    )
    # frustum culling and instanced meshes by projected width
    active = len(centers)
    if active == 1:
        xyz, age, ramp, burn, flash = [a[hero : hero + 1] for a in (xyz, age, ramp, burn, flash)]
    V = (xyz - eye) @ view.T
    d = V[:, :, 2]
    px = focal * 1280 / np.maximum(d, 1)
    visible = (
        (d + sizes > near)
        & (np.abs(V[:, :, 0]) < d * (0.674 / focal) + sizes)
        & (np.abs(V[:, :, 1]) < d * (0.282 / focal) + sizes)
    )
    span = px * sizes
    instances = np.concatenate(
        [xyz, np.zeros_like(d[:, :, None]), (ramp + burn * 1.7 + flash * 2)[:, :, None], d[:, :, None]],
        axis=-1,
    )
    instances[:, :, 5] = 0.0
    instances[hero, :, 3] = heading44
    instances[hero, :, 5] = pitch44
    for i, n in enumerate(names):
        lim = [0, 4.1, 16, 69, 196, (245 if i == 0 and screen31 >= 166.0 else 404), 10000000]
        for k in range(1, len(lim) - 1):
            take = visible[:, i] & (span[:, i] >= lim[k]) & (span[:, i] < lim[k + 1])
            if not np.any(take):
                continue
            lev = len(lim) - 2 - k
            data = instances[take, i]
            model(n, lev, data)
            if i in (19, 20):
                for part, period in [
                    ("Radar", 30 if i == 19 else 36),
                    ("Array", -22 if i == 19 else -26),
                ]:
                    model(part + "." + str(i + 1), lev, data, tau * t / period)
    main.color_mask = (True, True, True, True)
    main.use()
    state = dict(
        xyz=xyz,
        eye=eye,
        view=view,
        f=focal,
        sec=sec,
        t=t,
        hero=hero,
        names=names,
        near=near,
        rot=rot44,
        sz=sizes,
        scale=[scale_by_name.get(n, 1.0) for n in names],
    )
    # Screen projected plasma beams with depth testing and energy-preserving subpixel lights
    ctx.enable(gl.BLEND)
    ctx.blend_func = (gl.ONE, gl.ONE)
    main.depth_mask = False
    setcam(J)
    J["res"] = R
    if t >= 0:
        ctx.depth_func = "<="
    outjets = []
    for grouped in [False, True]:
        blend = smooth(13, 36, span)
        weight = 1 - blend if grouped else blend
        take = (
            (weight > 0.001)
            & (d > near)
            & (abs(V[:, :, 0]) < d * (0.847 / focal) + sizes)
            & (abs(V[:, :, 1]) < d * (0.37 / focal) + sizes)
        )
        if not grouped:
            take = take[:, id0]
        g, h = np.nonzero(take)
        if not len(g):
            continue
        i = h if grouped else id0[h]
        key = (g, i)
        p = xyz[key].copy()
        scale = px[key]
        mother = i == 0
        if not grouped:
            p += ports[h, :3]
        else:
            p += nozzle[i]
        a = age[key]
        b = burn[key]
        f = flash[key]
        r = ramp[key]
        w = weight[key] * smooth(120.0, 124.5, t)
        if grouped:
            radius = np.where(mother, 1.56, 0.76) * (0.7 + 0.3 * r + 0.56 * b + 0.41 * f)
            power = np.where(mother, 1.2, 0.61) * (0.013 + r * 0.77 + 1.82 * b + 2 * f)
            power *= np.minimum(1, 218000 / np.maximum(d[key], 1)) ** 1.36
        else:
            radius = np.sqrt((scale * ports[h, 3]) ** 2 + np.where(mother, 0.87, 0.73) ** 2) * (
                0.74 + 0.31 * r + 0.6 * b + 0.25 * f
            )
            power = 0.022 + 0.7 * r + 1.74 * b + 1.95 * f
        far = smooth(9100, 51000, d[key])
        radius *= SS * (H / 720) * 1.18 * (1 - 0.43 * far)
        power *= (1 - 0.723 * far) * (0.84 + 0.16 * np.cos(i * 3 + g * 21))
        # Short ignition cones lengthen into fast streaming trails
        length = (np.where(mother, 3750, 1650) + np.minimum(7500, np.maximum(a, 0) * 4200)) * smooth(
            -0.16, 0.74, a
        )
        length *= 1 - 0.46 * smooth(145.0, 151.0, t)
        length += r * r * np.where(mother, 146, 62)
        length *= 1.0 - far * (0.14 + 0.852 * smooth(1.35, 5.3, a))
        lum = (0.47 * r + 1.75 * b + 1.3 * f) * w * (1 - 0.83 * far)
        f = f * (1 - 0.82 * far)
        rgb = np.tile([0.035, 0.34, 1.0], (len(a), 1))
        rgb[mother] = [0.09, 0.47, 1.0]
        rgb[np.isin(i, supply)] = [0.26, 0.59, 1.0]
        if t < 157.0:
            idle = (1.0 - smooth(-5.5, -0.2, a)) * smooth(54.0, 235.0, d[key]) * smooth(13.0, 26.0, t)
            idle *= 0.55 + 0.55 * smooth(3000.0, 14500.0, d[key])
            length += idle * np.where(mother, 104.0, 41.0)
            lum += idle * 0.48
            if grouped:
                power = power * w + weight[key] * idle * 0.46
            else:
                power = power * w + weight[key] * idle * 0.29
            warm = mother & (idle > 0)
            tint = smooth(-5.5, -1.0, a[warm])[:, None]
            rgb[warm] = tint * rgb[warm] + (1.0 - tint) * np.array([1.0, 0.43, 0.105])
            power[warm] *= 1.28 - 0.28 * tint.ravel()
            w = np.ones_like(w)
            radius *= 1.0 + idle * 0.485
        extra = subsidiary[key] * (1.0 - smooth(150.0, 157.0, t))
        length *= 1.0 - 0.64 * extra
        power *= 1.0 - 0.43 * extra
        lum *= 1.0 - 0.60 * extra
        f *= 1.0 - 0.5 * extra
        length *= 1.0 - smooth(0.45, 4.7, a) * 0.83
        length *= 1.0 - smooth(135.0, 145.0, t) * 0.44
        lum *= 0.58 - 0.23 * smooth(134.0, 142.0, t)
        radius *= 1.0 - 0.19 * smooth(7400.0, 20500.0, d[key]) * (1.0 - smooth(130.0, 143.0, t))
        radius *= (
            1.0
            - 0.15 * smooth(0.0, 0.55, b)
            + 0.12 * smooth(149.0, 156.0, t) * (1.0 - smooth(163.0, 170.0, t))
        )
        power *= 1.0 - 0.34 * smooth(0.05, 0.56, b)
        power *= 1.0 + 0.63 * smooth(140.0, 148.0, t) * (1.0 - smooth(157.0, 164.0, t))
        # Stream from the individual nozzles into sustained parallel ion wakes.
        farfield = smooth(24500.0, 106000.0, d[key])
        live = smooth(0.08, 1.95, a) * (1.0 - smooth(165.0, 173.8, t))
        rank = smooth(70000.0, 203000.0, d[key])
        stretch = (1.0 + 0.36 * farfield) * (0.87 + 0.13 * np.cos(i * 4.72))
        density = (
            smooth(144.0, 154.0, t)
            * (1.0 - smooth(162.0, 170.0, t))
            * smooth(-1.0, 2.5, col[g])
            * smooth(-1.0, 4.0, row[g])
        )
        stretch *= 1.0 - 0.36 * density
        length += live * stretch * np.where(mother, 11200.0, 4640.0)
        lum += (
            live
            * weight[key]
            * np.where(mother, 0.295, 0.056)
            * (1.0 - 0.57 * rank)
            * (1.0 - 0.34 * density)
        )
        layer = smooth(142.0, 155.0, t) * (1.0 - smooth(164.0, 172.0, t))
        power *= 1.0 + layer * (1.47 - 1.89 * rank - 0.32 * density)
        radius *= 1.0 + layer * (0.19 - 0.34 * rank - 0.052 * density)
        rgb[:, 1] *= 1.0 + layer * (0.35 - 0.56 * rank)
        # The wave front crosses the central flagships, then the outer flights.
        charge = smooth(-6.4, -0.27, a) * (1.0 - smooth(0.05, 0.75, a))
        power *= 1.0 + charge * np.where(mother, 3.6, 0.72)
        radius *= 1.0 + charge * np.where(mother, 0.44, 0.09)
        lum += charge * weight[key] * np.where(mother, 0.54, 0.13)
        # Raise the central bank first, and let the edges answer before their own burns.
        wave = smooth(
            127.2 + ring[g] * 0.50 + np.where(mother, 0.0, 0.75), 130.4 + ring[g] * 0.5, t
        ) * (1.0 - smooth(-1.7, 0.05, a))
        # Bring up the hero first, then successive rings, then the outer tenders.
        # Film seconds here. Do not move or light a thrust plume before launch.
        sec = 0.9 * t
        if 108.0 < sec < 122.8:
            first = (g == hero) & mother
            on = np.where(
                first,
                108.35,
                109.88
                + 1.05 * ring[g]
                + np.where(mother, 0.0, 0.5)
                + np.where(np.isin(i, supply), 0.17, 0.0),
            )
            front = smooth(on, on + 1.27, sec)
            charged = front * (1.0 - smooth(-1.7, 0.05, a))
            wave += (charged - wave) * (1.0 - smooth(119.32, 122.72, sec))
            pre = front * (1.0 - smooth(116.4, 120.15, sec))
            power *= 1.0 + pre * np.where(first, 1.75, np.where(mother, 0.44, 0.35))
            radius *= 1.0 + pre * np.where(first, 0.29, 0.1)
            lum += pre * weight[key] * np.where(first, 0.125, 0.04)
        rgb += wave[:, None] * (np.array([0.09, 0.52, 1.0]) - rgb)
        power *= 1.0 + wave * np.where(mother, 1.16, 0.44)
        radius *= 1.0 + wave * 0.084
        lum += wave * weight[key] * np.where(mother, 0.135, 0.042)
        crest = smooth(146.0, 153.5, t) * (1.0 - smooth(154.0, 162.0, t))
        power *= 1.0 + 0.58 * crest + 0.32 * smooth(161.0, 169.0, t)
        length *= 1.0 + 0.36 * crest
        lum *= 1.0 + 0.60 * crest
        length *= 1.0 - 0.86 * smooth(160.0, 169.0, t)
        facing = smooth(182.0, 189.0, t)
        coast = smooth(164.0, 169.0, t)
        power *= 1.0 - coast * (0.66 + 0.18 * facing)
        radius *= 1.0 - coast * 0.32
        length = length * (1.0 - coast) + coast * np.where(mother, 480.0, 170.0)
        lum = lum * (1.0 - coast) + coast * weight[key] * np.where(mother, 0.56, 0.165)
        if 93.0 < t < 115.0:
            vdir = p - eye
            vdir /= np.maximum(1.0, np.linalg.norm(vdir, axis=1))[:, None]
            gap = np.linalg.norm(vdir - [-0.10724, 0.99299, -0.04965], axis=1)
            mute = 1.0 - 0.63 * smooth(93.0, 100.3, t) * (1.0 - smooth(105.0, 115.0, t)) * (
                1.0 - smooth(0.023, 0.10, gap)
            )
            power *= mute
            lum *= mute
        if 111.0 < t < 136.0:
            mass = smooth(111.0, 119.0, t) * (1.0 - smooth(129.0, 136.0, t))
            deep = smooth(18500.0, 43900.0, d[key])
            power *= 1.0 + mass * (0.14 - 0.43 * deep)
            lum *= 1.0 + mass * (0.09 - 0.32 * deep)
            rgb += mass * deep[:, None] * 0.21 * (np.array([0.13, 0.45, 0.93]) - rgb)
        if 127.0 < t < 165.0:
            pulse = smooth(-0.15, 0.14, a) * (1.0 - smooth(0.22, 0.81, a))
            power *= 1.0 + pulse * np.where(mother, 0.79, 0.38)
            radius *= 1.0 + pulse * np.where(mother, 0.13, 0.06)
            lum += pulse * weight[key] * np.where(mother, 0.16, 0.046)
            rgb += pulse[:, None] * 0.53 * (np.array([0.58, 0.88, 1.0]) - rgb)
            outer = smooth(2.0, 6.8, ring[g])
            stay = smooth(154.0, 158.3, t) * (1.0 - smooth(159.4, 164.2, t)) * outer
            length *= 1.0 + stay * 0.34
            lum *= 1.0 + stay * 0.48
        if t > 184.0:
            away = smooth(184.0, 190.0, t) * smooth(7000.0, 24500.0, d[key])
            power *= 1.0 - 0.18 * away
            lum *= 1.0 - 0.21 * away
        if 118.0 < screen31 < 125.0:
            first = (g == hero) & mother
            fire = screen31 - 120.20
            # Boost the nozzle and short jet rather than blowing out the whole sky.
            onset = smooth(-0.12, 0.09, fire) * (1.0 - smooth(0.25, 1.0, fire)) * first
            sustain = smooth(-0.08, 0.23, fire) * (1.0 - smooth(0.62, 1.83, fire)) * first
            power *= 1.0 + onset * 2.7 + sustain * 0.58
            radius *= 1.0 + onset * 0.65 + sustain * 0.25
            length *= 1.0 + sustain * 1.15
            lum += weight[key] * (onset * 1.15 + sustain * 1.55)
            rgb += onset[:, None] * 0.6 * (np.array([0.61, 0.92, 1.0]) - rgb)
        moving = (g == hero) & (speed44[i] > 0)
        dirs = np.zeros_like(p)
        dirs[:, 1] = 1.0
        if moving.any():
            idx = i[moving]
            offset = p[moving] - xyz[hero, idx]
            p[moving] = xyz[hero, idx] + np.einsum("ijk,ik->ij", rot44[idx], offset)
            dirs[moving] = rot44[idx, :, 1]
            effort = np.minimum(1.0, speed44[idx] / 450.0) * weight[key][moving]
            length[moving] += effort * 54.0
            power[moving] += effort * 0.47
            lum[moving] += effort * 0.49
        outjets.append(np.column_stack((p, radius, length, power * w, lum, f * w, rgb, dirs)))
    if outjets:
        jetsData = np.concatenate(outjets).astype("f")
        buf.write(jetsData.tobytes())
        jvao.render(gl.TRIANGLE_STRIP, vertices=4, instances=len(jetsData))
    if 159.95 < t < 185.4:
        streak_layer.draw(t, eye, view, focal, near, (xyz + nozzle).reshape(-1, 3))
    main.depth_mask = True
    ctx.disable(gl.DEPTH_TEST | gl.BLEND)
    return state, background, main.read(components=3, dtype="f2", alignment=1)


if __name__ == "__main__":
    second = int(sys.argv[1])
    assert 0 <= second < 180
    dest = Path(os.environ["B54_LAYERS"])
    for k in range(60):
        sec = second + k / 60
        state, sky, jets = frame(scene(sec) / 0.9 if sec < 108 else sec / 0.9, sec)
        assert ctx.error == "GL_NO_ERROR" and len(sky) == len(jets) == W * H * 6
        for key, raw in [("sky", sky), ("jets", jets)]:
            (dest / f"{second}-{k:02}-{key}.bin").write_bytes(raw)
        np.savez(dest / f"{second}-{k:02}.npz", **state)
