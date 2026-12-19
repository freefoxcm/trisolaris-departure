import bpy as b,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from orbit import gpu
gpu()
s=b.context.scene
s.cycles.samples=16
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.056
s.cycles.adaptive_min_samples=5
s.render.use_overwrite=False;s.render.use_placeholder=False;s.render.use_persistent_data=True
s.render.filepath=str(D/'frames'/'Pulse-')
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=9
s.render.image_settings.color_mode='RGB'
s.frame_set(1)
start=time.monotonic()
def pulse(s,*args):
 with (D/'time.tsv').open('a') as f:f.write(f'{s.frame_current}\t{time.monotonic()-start:.2f}\n')
b.app.handlers.render_write.append(pulse)
b.ops.render.render(animation=True)
assert len(list((D/'frames').glob('Pulse-*.png')))==216
print('MASTER COMPLETE',flush=True)
