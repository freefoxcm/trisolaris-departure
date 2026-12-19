import bpy as b,time,sys,json
from pathlib import Path
D=Path(__file__).resolve().parent;s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
devices=p.get_devices_for_type('OPTIX')
for dev in devices:dev.use=dev.type=='OPTIX'
assert any(dev.use and dev.type=='OPTIX' for dev in devices)
s.cycles.device='GPU';s.render.use_persistent_data=True
out=D/'master';out.mkdir(exist_ok=True)
s.render.filepath=str(out/'F-')
s.render.use_overwrite=False;s.render.use_placeholder=False
s.render.use_file_extension=True
assert s.render.image_settings.file_format=='PNG'
shots=json.loads((D/'fleet.json').read_text(encoding='utf8'))['shots']
start=time.monotonic()
def saved(scene,*args):
 global start
 t=time.monotonic();f=scene.frame_current
 j=next(i+1 for i,v in enumerate(shots) if v[0]<=f<=v[1])
 with (D/'timing.tsv').open('a',encoding='utf8') as fp:fp.write(f'{f}\t{scene.camera.name}\t{t-start:.3f}\t{int(scene.camera.name.startswith(str(j).zfill(2)))}\n')
 start=t
b.app.handlers.render_write.append(saved)
s.frame_set(1)
print(s.render.engine,s.view_settings.view_transform,s.cycles.device,s.cycles.samples,s.render.fps,flush=True)
assert 'FINISHED' in b.ops.render.render(animation=True)
