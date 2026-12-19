import bpy as b,sys
from pathlib import Path
D=Path(__file__).parent
sys.path.insert(0,str(D))
from optics import gpu
s=b.context.scene
gpu(s)
s.camera=s.objects['R3 Angle']
s.frame_set(820);s.render.use_motion_blur=False;s.render.use_persistent_data=False
s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
s.cycles.samples=24;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=12;s.cycles.max_bounces=5;s.cycles.use_denoising=True
s.render.filepath=str(D/'Fleet.png')
print('Fleet start',s.cycles.device,flush=True)
b.ops.render.render(write_still=True)
