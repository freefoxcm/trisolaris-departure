import bpy as b,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent));from camera import gpu
s=b.context.scene
gpu()
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX' and s.frame_start==1 and s.frame_end==240
assert s.cycles.device=='GPU'
out=D/'master';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.render.use_overwrite=False;s.render.use_placeholder=False
s.render.filepath=str(out/'Dawn-');s.render.use_file_extension=True
assert s.render.resolution_x==1920 and s.render.resolution_y==1080 and s.render.fps==24
if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=True
start=time.monotonic()
def tick(scene,*args):
 f=scene.frame_current
 with (D/'render.tsv').open('a',encoding='utf8') as w:w.write('%03d\t%.3f\t%s\n'%(f,time.monotonic()-start,scene.camera.name))
 if f%24==0:print('WRITTEN',f,round(time.monotonic()-start,2),flush=True)
b.app.handlers.render_write.append(tick)
b.ops.render.render(animation=True)
assert len(list(out.glob('Dawn-*.png')))==240
print('DAWN_MASTER_OK',flush=True)
