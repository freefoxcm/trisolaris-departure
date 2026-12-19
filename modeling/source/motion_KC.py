"""Transient bow close-up. Run with Keel-KC.blend. No project is saved."""
import bpy as b
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
s=b.context.scene;O=b.data.objects
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX';devices=p.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 if any(d.use for d in devices):s.cycles.device='GPU'
except Exception as error:print(error)
o=O['Watch']
for obj in s.objects:
 if obj.type=='MESH' and obj!=o:obj.hide_render=True
cam=b.data.cameras.new('Flow proof');ob=O.new('Flow proof',cam);s.collection.objects.link(ob);s.camera=ob
cam.clip_start=100;cam.clip_end=1.5e8;cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
eye=Vector((230,268,29));target=Vector((0,198,0))
cam.lens=36*(target-eye).length/154
ob.rotation_quaternion=((target-eye).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(-5),3,'Z')).to_quaternion()
s.render.use_motion_blur=False;s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.resolution_x=1152;s.render.resolution_y=648
s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.use_animated_seed=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
dest=Path('KC-motion');dest.mkdir(exist_ok=True)
for ix in range(45):
 s.frame_set(776+ix*2)
 ob.location=o.matrix_world.translation+eye*5000
 path=dest/('%04d.png'%ix)
 if path.exists():continue
 s.render.filepath=str(path.resolve())
 b.ops.render.render(write_still=True)
print('SWEEP FINISHED',flush=True)
