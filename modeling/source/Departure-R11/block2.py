from pathlib import Path
import sys,numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import *
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.render.resolution_x=448;s.render.resolution_y=252;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.render.use_persistent_data=True;s.cycles.samples=5;s.cycles.use_denoising=False;s.cycles.max_bounces=1
s.world=b.data.worlds.new('深空');s.world.color=(.007,.01,.016)
mats=[]
for c in [(0.34,.39,.46),(.11,.16,.21),(.56,.59,.61),(.54,.08,.01),(.22,.16,.04)]:
 m=b.data.materials.new('scale');m.diffuse_color=(*c,1);mats.append(m)
def obj(name,xyz,faces,k,center):
 m=b.data.meshes.new(name);m.from_pydata(xyz,[],faces);m.materials.append(mats[k]);o=b.data.objects.new(name,m);s.collection.objects.link(o);o.location=center
def cube(x,y,z,w,d,h,k):
 arr=[(x+a*w/2,y+l*d/2,z+c*h/2) for a in (-1,1) for l in (-1,1) for c in (-1,1)]
 obj('bay',arr,[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],k,(0,0,0))
for k,v in roster.items():
 for name in [v['object']]+(['Array.'+k,'Radar.'+k] if k in ['20','21'] else []):
  p=np.fromfile(D.parent/'Voyage180'/(name+'_3.bin'),'f').reshape(-1,10)[:,:3]
  obj(name,p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),int(k)%3,origin[k])
cube(0,451,29,198,302,2,1);cube(0,450,66,352,515,12,0);cube(84.7,446.4,30.81,2.33,1.17,1.56,4);cube(85.2,447.2,31.05,1.93,.15,1.98,3)
cube(83.05,451.6,32.51,5.56,2.7,5,1);cube(88.5,445.9,31.51,1,1,3,1)
b.ops.mesh.primitive_uv_sphere_add(radius=16000000,location=(-16300000,4500000,-21250000));b.context.object.data.materials.append(mats[1])
for xyz,power in [((4,5,3),8),((1,-2,-2),1.8)]:
 b.ops.object.light_add(type='SUN',location=xyz);a=b.context.object;a.rotation_euler=(-V(xyz)).to_track_quat('-Z','Y').to_euler();a.data.energy=power
b.ops.object.light_add(type='AREA',location=(82,443,37));a=b.context.object;a.data.energy=1220;a.data.size=5
cams=install(s);s.render.fps=6
for c in cams:c.data.dof.use_dof=False
s.render.frame_map_old=10;s.render.frame_map_new=1
s.render.frame_map_new=100;s.render.frame_map_old=100
s.frame_step=10;s.render.filepath=str(D/'block2'/'frame-')
b.ops.render.render(animation=True)
