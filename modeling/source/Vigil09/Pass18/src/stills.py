import bpy as b,os
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=b.context.scene
os.environ['OPTIX_CACHE_PATH']=os.environ['CUDA_CACHE_PATH']=str(D.parent/'cache')
pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX'
for device in pref.get_devices_for_type('OPTIX'):device.use=device.type=='OPTIX'
s.cycles.device='GPU';s.render.use_persistent_data=True
out=D/'r18';out.mkdir(exist_ok=True)
s.frame_set(101);s.timeline_markers.clear()
assert s.render.resolution_x==1920 and s.render.resolution_y==1080
s.render.use_motion_blur=False
s.cycles.adaptive_threshold=.018
for nm,prefix in [('Watch','24 E '),('Bridge','24 D '),('Wide','24 C ')]:
 if (out/(nm+'.png')).exists():continue
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(prefix))
 s.render.filepath=str(out/(nm+'.png'))
 print(nm,s.camera.name,flush=True);b.ops.render.render(write_still=True)
print('DONE')
