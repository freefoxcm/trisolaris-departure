import bpy as b,sys,time,os
from pathlib import Path
D=Path(__file__).resolve().parent;s=b.context.scene
args=sys.argv[sys.argv.index('--')+1:]
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA'
devices=p.get_devices_for_type('CUDA')
for dev in devices:dev.use=dev.type=='CUDA'
print('DEV',[(dev.name,dev.use)for dev in devices],flush=True)
assert any(dev.use and dev.type=='CUDA' for dev in devices)
s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False;s.cycles.device='GPU';s.render.use_persistent_data=True
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
for f in map(int,args):
 s.frame_set(f)
 start=time.monotonic();s.render.filepath=str(D/f'R{s["精修轮次"]:02d}-{f:04d}.png')
 print('Start',f,s.camera.name,s.cycles.samples,flush=True)
 b.ops.render.render(write_still=True)
 print('DONE',f,round(time.monotonic()-start,2),flush=True)
