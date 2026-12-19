from mechanics import *
from thermal import cooling
from airlock import door


def schedules():
    # Keep the B51 master fader and all individual ignition curves in the chain.
    lamps = 0
    count = 0
    active = []
    for k, ob in sorted(ships.items()):
        num = int(k)
        lights = [
            q
            for q in ob.children_recursive
            if q.type == "LIGHT"
            and not q.hide_render
            and not q.data.animation_data
            and q.data.users == 1
            and any(
                p in q.name for p in ("工作灯", "交班照明", "检视灯", "货台灯", "值班室   /   内装漫射")
            )
        ]
        for j, o in enumerate(lights):
            p0 = o.data.energy
            f0 = 95 + (num * 241 + 347 * j) % 1555
            seq = [
                (1, 0.72),
                (f0, 0.72),
                (f0 + 30, 1.16),
                (f0 + 179, 1.12),
                (f0 + 235, 0.45),
                (f0 + 453, 0.74),
            ]
            if "工作灯" in o.name and k == "05":
                seq.extend([(1799, 0.71), (1856, 1.92), (1916, 0.62)]) if f0 < 1250 else None
            program(o.data, "energy", [(f, p0 * m) for f, m in sorted(seq)])
            lamps += 1
        seen = set()
        for a in ob.children_recursive:
            if a.type != "MESH" or "尾焰" not in a.name:
                continue
            for m in a.data.materials:
                if not m or not m.node_tree or m in seen:
                    continue
                tree = m.node_tree
                n = tree.nodes.get("B51 thrust")
                if not n:
                    continue
                if m.get("B52 assigned") and m.get("B52 assigned") != k:
                    raise Exception("shared thrust material " + m.name)
                m["B52 assigned"] = k
                seen.add(m)
                gain = tree.nodes.new("ShaderNodeMath")
                gain.operation = "MULTIPLY"
                gain.name = "B52 load"
                gain.label = "B52 · 分舰负载 " + k
                gain.location = (n.location.x + 189, n.location.y - 90)
                outs = [x.to_socket for x in n.outputs[0].links]
                for sock in outs:
                    tree.links.new(gain.outputs[0], sock)
                tree.links.new(n.outputs[0], gain.inputs[0])
                # Offset by ship and engine bank to avoid lock-step firing.
                delay = (num * 41) % 129 + len(seen) * 2
                lo = 0.54 + 0.036 * (num % 7)
                seq = [
                    (1, lo),
                    (430 + delay, lo),
                    (610 + delay, 1.04),
                    (886 + delay, 0.84),
                    (1200 + delay, 0.88),
                    (1395 + delay, 1.12),
                    (1740 + delay, 0.79),
                    (1940 + delay, 0.82),
                    (2345 + delay, 0.58),
                ]
                if k == "08":
                    j = len(seen)
                    seq = seq[:7] + [
                        (2012, 0.28),
                        (2040 + 2 * j, 0.28),
                        (2089 + 3 * j, 1.24),
                        (2122 + 3 * j, 1.03),
                        (2159, 0.87),
                        (2400, 0.63),
                    ]
                if k in ("06", "07"):
                    seq = seq[:7] + [
                        (1918, 0.31 if k == "06" else 0.71),
                        (1978, 0.73),
                        (2048, 1.08),
                        (2400, 0.75),
                    ]
                program(gain.inputs[1], "default_value", seq)
                count += 1
        if seen:
            active.append(k)
        ob["B52 工况"] = str(len(lights)) + " 组值守灯 / " + str(len(seen)) + " 组负载通道"
    print("PROFILE", count, lamps, active, flush=True)


def systems():
    for k in ("12", "14"):
        cooling(k)
    door()
    schedules()
