import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from film import *
from camera51 import *


def isolate(keys):
    # Keep the original world, sun rig and local practicals. Discard off-set geometry only for the pass tests in RAM.
    hide = set()
    for k, ship in ships.items():
        if k not in keys:
            hide.update([ship, *ship.children_recursive])
    b.data.batch_remove(ids=list(hide))
    b.context.view_layer.update()
    print("trim", len(hide), len(s.objects), flush=True)


def play(prefix, start, end, step):
    rd.filepath = str(w / (v + "-" + prefix + "-####.png"))
    rd.use_file_extension = True
    rd.use_overwrite = False
    rd.use_placeholder = False
    s.frame_start = start
    s.frame_end = end
    s.frame_step = step
    s.frame_set(start)
    b.ops.render.render(animation=True)


if __name__ == "__main__":
    mode, width, n, *rest = args
    setup(int(width), int(n))
    if fleet:
        if v == "B50":
            passes()
        if mode != "wide":
            isolate(("05", "06", "08"))
        if mode == "pass":
            play("pass", 1801, 2159, 2)
        elif mode == "wide":
            for f in list(map(int, rest)) or [92, 286, 501, 719, 930, 1130, 1330, 1650]:
                shot("wide", f)
        else:
            for f in list(map(int, rest)) or [1861, 1981, 2101, 1801, 1921, 2041, 1919, 2039, 2159]:
                shot(mode, f)
    else:
        play("solo", 1, 192, 1)
