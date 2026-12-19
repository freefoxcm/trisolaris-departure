from pathlib import Path
import bpy as b,sys,math
from mathutils import Vector as V
D=Path(__file__).resolve().parent
ranges=[(1,72,'01 · 封舱前'),(73,144,'02 · 掠过下颌'),(145,240,'03 · 晨界')]
def shot(j,u):
 t=u+(.049 if j!=2 else .079)*math.sin(math.pi*u)
 def p(a,z):return V(a).lerp(V(z),t)
 if j==0:
  return p((79.25,439.3,31.78),(82.05,440.36,31.68)),p((84.4,446.26,31.27),(84.68,446.59,31.28)),34
 if j==1:
  return p((1134,1540,-506),(1240,1240,-429)),p((60,663,-105),(55,584,-92)),44
 return p((1598,-970,414),(1790,-584,883)),p((0,335,-25),(0,400,-16)),45
def install(s,cgroup):
 s.frame_start=1;s.frame_end=240;s.render.fps=24;s.render.fps_base=1
 s.timeline_markers.clear();cams=[]
 for j,(st,en,name) in enumerate(ranges):
  c=b.data.cameras.new(name);a=b.data.objects.new(name,c);cgroup.objects.link(a)
  c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.clip_end=1.e8;c.clip_start=.083;c.dof.use_dof=True;c.dof.aperture_fstop=[3.2,5.6,6.3][j];c.dof.aperture_blades=9
  a.rotation_mode='QUATERNION'
  for f in range(st-2,en+3):
   eye,aim,c.lens=shot(j,(f-st)/(en-st))
   a.location=eye;a.rotation_quaternion=(aim-eye).to_track_quat('-Z','Y');c.dof.focus_distance=(aim-eye).length
   for prop in ['location','rotation_quaternion']:a.keyframe_insert(prop,frame=f)
   c.dof.keyframe_insert('focus_distance',frame=f)
  s.timeline_markers.new(name,frame=st).camera=a;cams.append(a)
 s.camera=cams[0];s.frame_set(1)
 return cams
if __name__=='__main__':
 b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
 s.render.engine='CYCLES'
 sys.path.insert(0,str(D.parent));from camera import gpu
 gpu();s.render.resolution_x=448;s.render.resolution_y=252;s.render.resolution_percentage=100
 s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.render.use_persistent_data=True
 s.world=b.data.worlds.new('Space');s.world.color=(.007,.012,.019)
 mats=[]
 for rgb in [(.42,.43,.47),(.16,.18,.21),(.05,.068,.08),(.39,.067,.033),(.66,.54,.29)]:
  m=b.data.materials.new('Blocking');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*rgb,1);mats.append(m)
 def shape(x,w,p,k):
  n=len(p);pts=[(a,u,v) for a in (x-w/2,x+w/2) for u,v in p]
  fs=[list(range(n-1,-1,-1)),list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
  m=b.data.meshes.new('proxy');m.from_pydata(pts,[],fs);m.materials.append(mats[k]);ob=b.data.objects.new('proxy',m);s.collection.objects.link(ob)
 def cube(x,y,z,w,d,h,k=1):
  shape(x,w,[(y-d/2,z-h/2),(y+d/2,z-h/2),(y+d/2,z+h/2),(y-d/2,z+h/2)],k)
 cube(0,423,-19,364,590,90);cube(0,451,29,198,302,2);cube(0,450,66,352,515,12,0)
 cube(0,207,125,92,102,102,2);cube(0,210,192,40,37,43)
 shape(0,137,[(606,-88),(703,-254),(799,-305),(859,-299),(1040,-49),(1018,9),(625,5)],0)
 shape(0,301,[(4,-92),(14,-244),(186,-247),(498,-75),(406,0),(0,0)],1)
 for k in (-1,1):
  cube(k*209,42,-18,89,420,74,2);cube(k*120,861,43,151,420,61,0);cube(k*120,973,75,148,42,5,3);cube(k*237,440,41,142,339,56,0)
  for j in [-1,1]:shape(k*303,143,[(15,j*102),(177,j*103),(357,j*41),(357,j*18),(176,j*83),(15,j*88)][::j],0)
  cube(k*102,451,44,6,275,28)
  for y in range(356,550,38):cube(k*95,y,43,8,3,26,2)
 cube(84.7,446.4,30.81,2.33,1.17,1.56,4);cube(85.2,447.2,31.05,1.93,.15,1.98,3)
 cube(83.05,451.6,32.51,5.56,2.7,5,1)
 cube(88.5,445.9,31.51,1,1,3,1)
 for xyz,p in [((4,5,3),8),((1,-2,-2),1.3)]:
  b.ops.object.light_add(type='SUN',location=xyz);a=b.context.object;a.rotation_euler=(-V(xyz)).to_track_quat('-Z','Y').to_euler();a.data.energy=p
 b.ops.object.light_add(type='AREA',location=(82,443,37));a=b.context.object;a.data.energy=1220;a.data.size=5
 cams=install(s,s.collection)
 d=D/'blocking';d.mkdir(exist_ok=True)
 for i in range(40):
  s.frame_set(i*6+1);s.render.filepath=str(d/f'{i:03d}.png');b.ops.render.render(write_still=True)
