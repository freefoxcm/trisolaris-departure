import bpy as b, math, os, random, time
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians,tau
s=b.context.scene
objects=b.data.objects
mats=b.data.materials
mother=objects['Mothership']
fleet=mother.parent
S=5000.
assert s['舰队名称']=='三体舰队'
def bs(mt):
 return (mats[mt] if isinstance(mt,str) else mt).node_tree.nodes['Principled BSDF'].inputs
def sun(index,loc,power,color,angle):
 obj=sorted([o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'],key=lambda o:o.name)[index]
 obj.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
 obj.data.energy=power;obj.data.color=color;obj.data.angle=radians(angle)
def light(label,xyz,power,color,radius):
 l=b.data.lights.new(label,'POINT');l.color=color;l.energy=power*S*S;l.shadow_soft_size=radius*S
 ob=objects.new(label,l);s.collection.objects.link(ob);ob.parent=fleet;ob.location=xyz
 return ob
def standard():
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.cycles.samples=32;s.camera=objects['Dolly'];s.frame_set(820);s.render.filepath='//Trisolaris_frames/'
def stepsave(tag):
 standard()
 s['修订']=tag+' · 三体舰队 · 启航'
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Keel-'+tag+'.blend'),copy=True)
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX'
 devices=p.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 if any(d.type=='OPTIX' for d in devices):s.cycles.device='GPU'
except Exception as error:print(str(error))
s.render.use_persistent_data=True
def run_stages():
 for iteration,letter in enumerate('BCDEFGHIJK',1):
  tag='C'+letter
  src=Path('pass_'+tag+'.py')
  for check in range(1800):
   if src.exists():
    body=src.read_text(encoding='utf-8')
    if body.strip().endswith('# end '+tag):break
   time.sleep(.5)
  else:raise TimeoutError(str(src))
  print('BEGIN',tag,flush=True)
  exec(compile(body, str(src),'exec'),globals())
  standard()
  if iteration in (3,6,9,10):stepsave(tag)
  shots={'wide':('Dolly','',820),'bow':('Bow inspection','Bow',820),'close':('Crown inspection','Crown',820),'island':('Island inspection','Island',820),'cargo':('Supply inspection','Supply',820),'open':('Dolly','',1),'late':('Dolly','',1750),'mid':('Dolly','',400)}
  assert 2<=len(selection)<=3
  if iteration<10:
   s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=20
  for key in selection:
   cam,lab,f=shots[key];out=tag+lab+str(f)+'.png'
   if Path(out).exists():continue
   s.camera=objects[cam];s.frame_set(f);s.render.filepath=os.path.abspath(out)
   b.ops.render.render(write_still=True)
  standard()
  print('FINISHED',tag,flush=True)
run_stages()
