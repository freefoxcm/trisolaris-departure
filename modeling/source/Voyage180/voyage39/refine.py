from pathlib import Path
import bpy as b,numpy as np,sys,os
from mathutils import Vector,Matrix
d=Path(__file__).resolve().parent
root=b.data.objects['Mothership'];lamp=b.data.objects['01 / 1 · 舷缘识别灯'];s=b.context.scene
solo=Path(b.data.filepath).name.startswith('Mothership')
b.context.preferences.filepaths.save_version=0
if solo:
 for ob in s.objects:
  if ob.type=='LIGHT' and ob.name.startswith('B39 · '):
   if '主光' in ob.name:ob.data.energy=5.7;ob.data.color=(.905,.922,1.)
   if '斜向' in ob.name:ob.data.energy=.37;ob.data.color=(.88,.91,1.)
   if '轮廓' in ob.name:ob.data.energy=.55
 fill=b.data.objects.new('B39 · 天光补光',b.data.lights.new('高位补光','SUN'));b.data.collections['B39 / 展示照明'].objects.link(fill)
 fill.rotation_euler=(-Vector((-.25,.29,1.))).to_track_quat('-Z','Y').to_euler()
 fill.data.energy=1.36;fill.data.angle=.37;fill.data.color=(.88,.915,1.)
 fill.location=(0,0,1600)
 s.cycles.samples=24;s.cycles.adaptive_threshold=.046
 for n in s.world.node_tree.nodes:
  if n.type=='BACKGROUND' and n.inputs[0].is_linked:n.inputs[1].default_value=.33
for m in b.data.materials:
 if not m.name.startswith('B39'):continue
 if '拉丝甲板' in m.name:
  for n in m.node_tree.nodes:
   if n.type=='VECT_MATH' and n.operation=='MULTIPLY':n.inputs[1].default_value=(.49,.525,.56)
 if '光学罩' in m.name:
  for n in m.node_tree.nodes:
   if n.type=='MAP_RANGE':
    n.inputs['To Min'].default_value*=2.2;n.inputs['To Max'].default_value*=1.38
B=Matrix(((.99394914,0.,.10984132),(-.00209035,.9998189,.01891553),(-.10982143,-.01903068,.99376913))).transposed()
for name,pos,vec,clr,power,w,h in [
 ('琥珀指示灯',(0,-3.24,.645),(0,-1,-.74),(1.,.258,.026),7.5,1.43,.099),
 ('冰白边灯',(1.15,-1.45,1.015),(1,-.42,-.64),(.18,.68,1.),3.5,.78,.12),
 ('绿色边灯',(1.16,1.22,1.13),(1.,0.,-.6),(.008,1.,.46),4.6,1.73,.14)]:
 data=b.data.lights.new('B39 · '+name,'AREA')
 ob=b.data.objects.new(data.name,data)
 lamp.users_collection[0].objects.link(ob);ob.parent=lamp
 ob.location=Vector((390,192.45,101.96668))+B@Vector(pos)
 forward=(B@Vector(vec)).normalized()
 right=(B@Vector((1,0,0) if pos[0]==0 else (0,1,0))).normalized()
 up=(-forward).cross(right).normalized();right=up.cross(-forward)
 ob.rotation_euler=Matrix([right,up,-forward]).transposed().to_euler()
 data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=power;data.color=clr
root['B39_count']=len(root.children_recursive)
assert len(root.children_recursive)==324
path=str(d/('Solo-final.blend' if solo else 'Fleet-final.blend'))
if not solo:path=str(d.parents[1]/'Departure-R11/Keel-R11.B39-final.blend')
b.ops.wm.save_as_mainfile(filepath=path,compress=True,relative_remap=False)
print('SAVED FINAL',path,flush=True)
