"""B55 Blender worker. Load the Cycles rig once and change only active instances per block."""

from pathlib import Path
import os, sys, time, json, math

job = Path(__file__).resolve().parent
sys.path.insert(0, str(job))
from planner import block, read_block, ROOT, SHOTS

start_job = time.time()
plan = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf8"))
target = Path(plan["output"])
count = plan["count"]
index = SHOTS.get(plan["seconds"][0], 0)
import bpy as b
import numpy as np
from mathutils import Matrix, Vector

samples = 24
old = b.context.scene
old.frame_set(1)
p = b.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
devices = p.get_devices_for_type("OPTIX")
for gpu in devices:
    gpu.use = gpu.type == "OPTIX"
assert any(g.use for g in devices)
print("GPU", [g.name for g in devices if g.use], flush=True)
s = b.data.scenes.new("B53 | Cycles")
b.context.window.scene = s
s.render.engine = "CYCLES"
s.cycles.device = "GPU"
s.render.use_persistent_data = True
s.render.fps = 60
s.render.use_motion_blur = False
s.render.film_transparent = True
s.render.resolution_percentage = 100
s.render.use_compositing = True
s.render.use_sequencer = False
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "8"
s.render.image_settings.compression = 18
s.cycles.samples = samples
s.cycles.use_adaptive_sampling = False
s.cycles.use_denoising = True
s.cycles.denoiser = "OPTIX"
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = 2
s.cycles.glossy_bounces = 3
s.cycles.sample_clamp_indirect = 3
s.cycles.volume_bounces = 0
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.0
s.world = b.data.worlds.new("Interstellar fill")
s.world.use_nodes = True
bg = s.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.46, 0.64, 0.98, 1)
bg.inputs[1].default_value = 0.22
cam = b.data.objects.new("B45", b.data.cameras.new("35mm"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.sensor_width = 36.0
cam.data.sensor_fit = "HORIZONTAL"
cam.data.clip_end = 900000


def sun(name, axis, tint, angle):
    lamp = b.data.lights.new(name, "SUN")
    lamp.color = tint
    lamp.angle = math.radians(angle)
    ob = b.data.objects.new(name, lamp)
    ob.rotation_euler = (-Vector(axis)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(ob)
    return lamp


key = sun("Dawn", (0.98, -0.41, 1.13), (1, 0.913, 0.81), 3.5)
cold = sun("Bounce", (-0.412, 0.867, 0.311), (0.64, 0.82, 1), 6)
edge = sun("Edge", (0.33, 0.85, -0.59), (0.42, 0.63, 1), 7)
warm = sun("Amber", (-0.654, 0.755, 0.113), (1, 0.61, 0.38), 5)


def compositor():
    tree = b.data.node_groups.new("B45 Linear", "CompositorNodeTree")
    s.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    link = tree.links.new
    node = tree.nodes.new
    source = node("CompositorNodeRLayers")
    source.scene = s
    sky = node("CompositorNodeImage")
    plume = node("CompositorNodeImage")
    over = node("CompositorNodeAlphaOver")
    link(sky.outputs[0], over.inputs[0])
    link(source.outputs[0], over.inputs[1])
    mix = node("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "ADD"
    mix.inputs[0].default_value = 1.0
    link(over.outputs[0], mix.inputs[6])
    link(plume.outputs[0], mix.inputs[7])
    glow = node("CompositorNodeGlare")
    for name, value in [
        ("Type", "Fog Glow"),
        ("Quality", "High"),
        ("Size", 0.37),
        ("Strength", 0.85),
        ("Threshold", 0.84),
    ]:
        glow.inputs[name].default_value = value
    link(mix.outputs[2], glow.inputs[0])
    link(glow.outputs[0], node("NodeGroupOutput").inputs[0])
    return sky, plume, glow


sky, plume, glow = compositor()


def far_material(name, tint, emission=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*tint, 1)
    bs.inputs["Metallic"].default_value = 0.56
    bs.inputs["Roughness"].default_value = 0.37
    if emission:
        bs.inputs["Emission Color"].default_value = (*tint, 1)
        bs.inputs["Emission Strength"].default_value = emission
    return m


far_mats = [
    far_material("Hull " + str(j), color)
    for j, color in enumerate(
        [(0.05, 0.069, 0.086), (0.15, 0.18, 0.22), (0.30, 0.34, 0.4), (0.57, 0.61, 0.66)]
    )
]
far_mats += [far_material("Ion", (0.04, 0.42, 1), 3.8), far_material("Marker", (1, 0.37, 0.11), 2.5)]
deep_mats = [
    far_material("Distant alloy " + str(j), (0.038 * x, 0.071 * x, 0.126 * x))
    for j, x in enumerate([0.21, 0.39, 0.62, 0.98])
]
deep_mats += [
    far_material("Distant ion", (0.04, 0.37, 1), 1.35),
    far_material("Distant marker", (1, 0.39, 0.1), 1.05),
]


def distant(n, l):
    packed = np.fromfile(ROOT / "models/proxies" / f"{n}_{l}.lod", "<f4")
    triangles = len(packed) // 13
    raw = packed[: triangles * 9].reshape(-1, 3, 3)
    mesh = b.data.meshes.new(n + " L" + str(l))
    ntri = len(raw)
    mesh.vertices.add(ntri * 3)
    mesh.vertices.foreach_set("co", np.ascontiguousarray(raw[:, :, :3]).ravel())
    mesh.loops.add(ntri * 3)
    mesh.loops.foreach_set("vertex_index", np.arange(ntri * 3, dtype="i"))
    mesh.polygons.add(ntri)
    mesh.polygons.foreach_set("loop_start", np.arange(0, ntri * 3, 3, dtype="i"))
    for m in deep_mats if index == 6 and l >= 2 else far_mats:
        mesh.materials.append(m)
    c = packed[triangles * 9 :].reshape(-1, 4)
    m = np.digitize(c[:, :3].mean(axis=1), [0.09, 0.21, 0.4])
    lit = (c[:, 3] > 0) | (c[:, 3] < -3)
    m[lit] = np.where(c[lit, 0] > c[lit, 2], 5, 4)
    mesh.polygons.foreach_set("material_index", m.astype("i"))
    mesh.update()
    return b.data.objects.new(n, mesh)


cache = {}


def family(n, l):
    k = (n, l, index == 6)
    if k in cache:
        return cache[k]
    col = b.data.collections.new("Ships " + n + " " + str(l))
    if l == 0:
        root = old.objects[n]
        for ob in [root, *root.children_recursive]:
            if ob.hide_render:
                continue
            if ob.type == "LIGHT":
                if not ob.name.startswith(("B39", "B47", "B48", "B49", "B50", "B51", "B52")):
                    continue
            elif ob.type not in ["MESH", "FONT"]:
                continue
            if any(
                z in ob.name
                for z in (
                    "尾流",
                    "焰",
                    "尾迹",
                    "雾",
                    "辉光体",
                    "光晕",
                    "尾羽",
                    "尾喷光",
                    "光束",
                    "羽流",
                )
            ):
                continue
            obj = ob.copy()
            obj.parent = None
            obj.animation_data_clear()
            obj.constraints.clear()
            obj.matrix_world = Matrix.Translation(-root.matrix_world.translation) @ ob.matrix_world
            col.objects.link(obj)
    else:
        col.objects.link(distant(n, l))
        if n in ["Watch", "Watch.001"]:
            for prefix in ["Radar", "Array"]:
                col.objects.link(distant(prefix + (".20" if n == "Watch" else ".21"), l))
    cache[k] = col
    return col


assert "B52" in b.data.filepath and old["舰队修订"] == "B52"
w, h = 2580, 1080
rd = s.render
rd.resolution_x = w
rd.resolution_y = h
rd.image_settings.compression = 12
rd.fps = 60
rd.fps_base = 1
rd.use_motion_blur = index == 5
rd.motion_blur_shutter = 0.36
cy = s.cycles
cy.use_animated_seed = False
cy.denoising_use_gpu = True
cy.seed = 53
cam.data.sensor_width = 36 * w / 1920
cam.rotation_mode = "QUATERNION"
for prop in [
    "B48 周期秒数",
    "B48 流光亮度",
    "B48 舷灯脉冲",
    "B49 转运引导",
    "B51 推进功率",
    "B52 检修",
]:
    if prop in old:
        s[prop] = old[prop]


def bind(data):
    if not data.animation_data:
        return
    for fc in data.animation_data.drivers:
        for var in fc.driver.variables:
            for target in var.targets:
                if target.id == old:
                    target.id = s


for mat in b.data.materials:
    if mat.node_tree:
        bind(mat.node_tree)
for lamp in b.data.lights:
    bind(lamp)

cy.samples = 24
cy.use_adaptive_sampling = True
cy.adaptive_min_samples = 4
cy.adaptive_threshold = 0.05


def bake_static():
    # Cache only rigid, render-identical modifier stacks; leave all animated
    # shape keys, material drivers and nonrigid objects alone.
    candidates = []
    for (name, lod, _), col in cache.items():
        if lod or name not in mobile:
            continue
        for ob in col.objects:
            if ob.type != "MESH" or not ob.modifiers or ob.data.shape_keys:
                continue
            if not all(
                m.type in ("BEVEL", "WEIGHTED_NORMAL") and m.show_render == m.show_viewport
                for m in ob.modifiers
            ):
                continue
            if ob.data.animation_data or ob.animation_data:
                continue
            candidates.append(ob)
    if not candidates:
        return 0
    tmp = b.data.collections.new("B54 | build rigid geometry")
    s.collection.children.link(tmp)
    for ob in candidates:
        tmp.objects.link(ob)
    dg = b.context.evaluated_depsgraph_get()
    frozen_meshes = []
    for ob in candidates:
        mesh = b.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        assert len(mesh.materials) == len(ob.data.materials)
        frozen_meshes.append(mesh)
    for ob, mesh in zip(candidates, frozen_meshes):
        ob.modifiers.clear()
        ob.data = mesh
    b.data.collections.remove(tmp)
    b.context.view_layer.update()
    return len(candidates)


def locate(k):
    d = data[k]
    v = d["view"]
    cam.location = eyes[k]
    q = Matrix([v[0], v[1], -v[2]]).transposed().to_quaternion()
    if k and q.dot(cam.rotation_quaternion) < 0:
        q.negate()
    cam.rotation_quaternion = q
    cam.data.lens = 36 * float(d["f"])
    cam.data.clip_start = float(d["near"])
    for j in moving:
        insts[j].location = coords[k, j]
    for j in turning:
        insts[j].rotation_quaternion = Matrix(d["rot"][gi[j, 1]]).to_quaternion()
    if rd.use_motion_blur:
        for ob in [cam] + [insts[j] for j in moving]:
            ob.keyframe_insert(data_path="location", frame=first + k)
        for ob in [cam] + [insts[j] for j in turning]:
            ob.keyframe_insert(data_path="rotation_quaternion", frame=first + k)
        cam.data.keyframe_insert(data_path="lens", frame=first + k)


lights = np.array(
    [
        (3.6, 1.35, 0.85, 0.39, 1.0),
        (3.65, 1.36, 0.83, 3.2, 1.0),
        (3.2, 1.58, 1.1, 1.7, 2.3),
        (1.1, 0.55, 0.46, 0.5, 1.18),
        (2.65, 1.05, 1.22, 1.2, 2.4),
        (2.78, 1.7, 1.04, 2.8, 1.4),
    ]
)


def light_at(t):
    # Hold the B53 light settings over each tested second. Ease between
    # the end of one anchor and the beginning of the next without a jump.
    anchors = list(SHOTS)
    if t <= anchors[0]:
        return lights[0]
    for j, bound in enumerate(anchors[1:], 1):
        if t < bound:
            a = anchors[j - 1] + 1.0
            u = max(0.0, (t - a) / (bound - a))
            if not u:
                return lights[j - 1]
            return lights[j - 1] + u * u * (3 - 2 * u) * (lights[j] - lights[j - 1])
    return lights[-1]


sky.image = b.data.images.new("B53 sky", w, h, alpha=True, float_buffer=True)
plume.image = b.data.images.new("B53 exhaust", w, h, alpha=True, float_buffer=True)
rgba = np.ones((h, w, 4), "f")


def layer(k, node, label, gain):
    raw = np.fromfile(folder / f"{prefix}-{k:02}-{label}.bin", "<f2").reshape(h, w, 3)
    rgba[:, :, :3] = raw
    rgba[:, :, :3] *= gain
    node.image.pixels.foreach_set(rgba.ravel())
    node.image.update()
    node.update()


def setup(k):
    s.frame_set(first + k)
    if not rd.use_motion_blur:
        locate(k)
    for lamp, value in zip((key, cold, edge, warm), light_at(second + k / 60)):
        if abs(lamp.energy - value) > 1e-6:
            lamp.energy = float(value)
    layer(k, sky, "sky", 1.12)
    layer(k, plume, "jets", light_at(second + k / 60)[-1])
    b.context.view_layer.update()
    if rails:
        for rail in rails:
            phase = rail.data.materials[-1].node_tree.nodes["循环相位"].outputs[0].default_value
            assert (
                abs((phase - rail["相位"] - (first + k - 1) / 60 / s["B48 周期秒数"] + 0.5) % 1 - 0.5)
                < 0.0001
            )


def draw(k, warm=False):
    dst = target / (f"warm-{second}.png" if warm else f"f{second * 60 + k:05}.png")
    if not warm and dst.exists():
        return
    t0 = time.time()
    setup(k)
    rd.filepath = str(target / f"tmp-{second}.png")
    t1 = time.time()
    assert "FINISHED" in b.ops.render.render(scene=s.name, write_still=True)
    temp = Path(rd.filepath)
    assert temp.stat().st_size > 20000
    temp.replace(dst)
    t2 = time.time()
    row = dict(
        second=second, k=k, warm=warm, begin=t0, end=t2, total=t2 - t0, setup=t1 - t0, render=t2 - t1
    )
    with (target / "timing.jsonl").open("a") as fh:
        print(json.dumps(row), file=fh)
    print("DONE", dst.name, round(t2 - t0, 3), round(t2 - start_job, 2), flush=True)


# Identical IDs let Cycles keep geometry between adjacent blocks. Actions are
# local to this one-second shutter interval. Keep all source drivers intact.
active = {}
shared = {}


def reset_actions(objects):
    actions = set()
    for obj in objects:
        ad = obj.animation_data
        if ad and ad.action:
            actions.add(ad.action)
            obj.animation_data_clear()
    orphaned = [a for a in actions if a.users == 0]
    if orphaned:
        b.data.batch_remove(ids=orphaned)


for ordinal, second in enumerate(plan["seconds"]):
    begin = time.time()
    data, folder, prefix = read_block(second)
    assert all(abs(float(d["sec"]) - second - k / 60) < 1e-6 for k, d in enumerate(data))
    index = SHOTS.get(second, 6 if second >= 166 else 0)
    first = second * 60 + 1
    if ordinal:
        reset_actions([cam, cam.data, *active.values()])
    rd.use_motion_blur = 150 <= second < 166
    s.frame_start = first
    s.frame_end = first + 59
    info, gi, lods, coords, eyes, frozen, rotating = block(data, os.getenv("B54_WORLD") != "1")
    identities = [(int(g), int(i)) for g, i in gi]
    expired = active.keys() - set(identities)
    if expired:
        b.data.batch_remove(ids=[active.pop(q) for q in expired])
    reused = len(active)
    prior = len(cache)
    insts = []
    families = set()
    for (g, i), l in zip(identities, lods):
        name = str(data[0]["names"][i])
        col = family(name, int(l))
        families.add(col)
        inst = active.get((g, i))
        if inst is None:
            inst = b.data.objects.new(f"{name} {g}", None)
            inst.rotation_mode = "QUATERNION"
            s.collection.objects.link(inst)
            inst.instance_type = "COLLECTION"
            active[g, i] = inst
        if inst.instance_collection != col:
            inst.instance_collection = col
        inst.scale = (float(data[0]["scale"][i]),) * 3
        insts.append(inst)
    mobile = {
        str(data[0]["names"][i])
        for (_, i), l, f, r in zip(gi, lods, frozen, rotating)
        if not l and (not f or r)
    }
    info["baked"] = bake_static() if os.getenv("B54_BAKE", "1") == "1" else 0
    pins = []
    if os.getenv("B54_SHARE", "1") == "1":
        # Keep a second reference to mobile meshes so Cycles can reuse local
        # triangles. Place the references behind the camera for the entire interval.
        # No lights, indirect visibility or shadows. All changes are in RAM.
        directions = np.array([d["view"][2] for d in data])
        anchor = eyes[0] - directions[0] * (np.max(np.linalg.norm(eyes - eyes[0], axis=1)) + 10000) * 2
        if np.max(((anchor - eyes) * directions).sum(axis=1)) >= -100:
            anchor = None
        keep = set()
        for j, ((g, i), l) in enumerate(zip(gi, lods)):
            if l or (frozen[j] and not rotating[j]):
                continue
            col = family(str(data[0]["names"][i]), int(l))
            for obj in col.objects:
                if obj.type != "MESH" or obj.data in keep:
                    continue
                if anchor is None or not len(obj.data.polygons) or obj.modifiers or obj.data.shape_keys:
                    continue
                keep.add(obj.data)
                pin = shared.get(obj.data)
                if pin is not None:
                    pin.location = anchor
                    pins.append(pin)
                    continue
                pin = b.data.objects.new("B54 shared mesh", obj.data)
                shared[obj.data] = pin
                pin.visible_diffuse = pin.visible_glossy = pin.visible_transmission = False
                pin.visible_volume_scatter = pin.visible_shadow = False
                pin.location = anchor
                pin.scale = (0.001,) * 3
                s.collection.objects.link(pin)
                pins.append(pin)
        assert np.max(np.linalg.norm(eyes, axis=1)) < cam.data.clip_end * 0.5
    unused = set(shared) - {p.data for p in pins}
    if unused:
        b.data.batch_remove(ids=[shared.pop(mesh) for mesh in unused])
    info["shared"] = len(pins)
    rails = [a for c in families for a in c.objects if "灯片数" in a and "相位" in a]
    hero = int(data[0]["hero"])
    for j, ((g, i), o) in enumerate(zip(gi, insts)):
        o.location = coords[0, j]
        if g == hero:
            o.rotation_quaternion = Matrix(data[0]["rot"][i]).to_quaternion()
    moving = np.flatnonzero(~frozen)
    turning = np.flatnonzero(rotating)
    if rd.use_motion_blur:
        for k in range(60):
            locate(k)
        cam.data.clip_start = float(data[0]["near"])
    info.update(
        pid=os.getpid(),
        activeReused=reused,
        newFamilies=len(cache) - prior,
        cacheSize=len(cache),
        ordinal=ordinal,
        begin=begin,
        prepared=time.time(),
    )
    info.update(
        blur=rd.use_motion_blur,
        rails=len(rails),
        engine=rd.engine,
        view=s.view_settings.view_transform,
        gpu=[q.name for q in devices if q.use],
        width=w,
        height=h,
        version=b.app.version_string,
    )
    print("READY", info, flush=True)
    (target / f"scene-{second}.json").write_text(json.dumps(info, indent=2))
    if ordinal == 0 and plan["warm"]:
        draw(0, True)
    for k in range(count):
        draw(k)
    with (target / "blocks.jsonl").open("a") as f:
        print(json.dumps(dict(second=second, begin=begin, end=time.time(), pid=os.getpid())), file=f)
