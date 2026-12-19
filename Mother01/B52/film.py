import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scene51 import *


def setup(width, n):
    p = b.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    for dev in p.get_devices_for_type("OPTIX"):
        dev.use = dev.type == "OPTIX"
    cy.device = "GPU"
    cy.denoiser = "OPTIX"
    cy.denoising_use_gpu = True
    cy.use_denoising = True
    cy.use_adaptive_sampling = False
    cy.volume_step_rate = 4.0
    cy.max_bounces = 4
    cy.samples = n
    rd.use_persistent_data = True
    rd.image_settings.compression = 12
    rd.resolution_percentage = 100
    rd.resolution_x = width
    rd.resolution_y = width * 9 // 16
    rd.image_settings.file_format = "PNG"
    rd.image_settings.color_mode = "RGB"
    rd.image_settings.color_depth = "8"
    rd.use_sequencer = False
    print("START", tag, v, width, n, flush=True)


def shot(prefix, f, sub=0.0, label=None, c=None):
    p = w / f"{v}-{prefix}-{label or '%04d' % f}.png"
    if p.exists():
        return
    start = time.time()
    s.frame_set(f, subframe=sub)
    if c:
        s.camera = c
    if prefix == "hi":
        b.context.view_layer.update()
        cam = s.camera
        spec = [
            f,
            cam.name,
            val(cam.matrix_world.translation),
            val(cam.matrix_world.to_quaternion()),
            cam.data.lens,
            cam.data.dof.focus_distance,
            cam.data.dof.aperture_fstop,
        ]
        p.with_suffix(".json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf8")
        print("LENS", spec, flush=True)
    rd.filepath = str(p)
    b.ops.render.render(write_still=True)
    print("FRAME", prefix, f, round(sub, 3), s.camera.name, round(time.time() - start, 2), flush=True)


if __name__ == "__main__":
    mode, width, n, *fs = args
    setup(int(width), int(n))
    for f in list(map(int, fs)) or list(range(1, 193)):
        shot(mode, f)
