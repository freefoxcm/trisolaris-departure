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
import bmesh
class Panels:
 def __init__(self,o=mother,zone='06'):
  self.o=o;self.bm=bmesh.new();self.bm.from_mesh(o.data)
  self.layer=self.bm.verts.layers.deform.active
  self.zone=next((g.index for g in o.vertex_groups if g.name.startswith(zone)),None)
 def vertex(self,xyz):
  v=self.bm.verts.new(xyz)
  if self.zone!=None and self.layer is not None:v[self.layer][self.zone]=1.
  return v
 def face(self,points,mat):
  f=self.bm.faces.new(points);f.material_index=mat
 def shell(self,rows,mat,edge=None):
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for i in range(len(vs)):
     self.face((last[i-1],last[i],vs[i],vs[i-1]),edge if edge!=None and k in (1,len(rows)-1) else mat)
   else:self.face(vs[::-1],mat)
   last=vs
  self.face(last,mat)
 def panel(self,x,y,z,wx,wy,h,mat,c=.55,bev=.106,edge=None,axis=None):
  # Half extents in the XY plane, lower height at z.
  cham=min(wx*.68,wy*.68,c);r=min(bev,h*.35,cham*.5)
  rows=[]
  for lift,cut in [(0,r),(r,0),(h-r,0),(h,r)]:
   X,Y,k=wx-cut,wy-cut,cham-.48*cut
   row=[(x+u,y+v,z+lift) for u,v in [(X,-Y+k),(X,Y-k),(X-k,Y),(-X+k,Y),(-X,Y-k),(-X,-Y+k),(-X+k,-Y),(X-k,-Y)]]
   rows.append([axis(*p) for p in row] if axis else row)
  self.shell(rows,mat,edge)
 def strut(self,start,end,r,mat,n=8):
  u=Vector(start);v=Vector(end);d=(v-u).normalized();a=d.orthogonal().normalized();e=d.cross(a)
  self.shell([[p+r*(cos(tau*j/n)*a+sin(tau*j/n)*e) for j in range(n)] for p in (u,v)],mat)
 def finish(self):
  self.bm.normal_update();self.bm.to_mesh(self.o.data);self.bm.free();self.o.data.update()
def cap_material(mat,name,c,m,rough):
 x=mat.copy();x.name=name;tree=x.node_tree;q=bs(x)
 for k in ('Base Color','Metallic','Roughness','Normal'):
  for wire in list(q[k].links):tree.links.remove(wire)
 q['Base Color'].default_value=(*c,1);q['Metallic'].default_value=m;q['Roughness'].default_value=rough
 mother.data.materials.append(x)
 return len(mother.data.materials)-1
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX'
 devices=p.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 if any(d.type=='OPTIX' for d in devices):s.cycles.device='GPU'
except Exception as error:print(str(error))
s.render.use_persistent_data=True
from mathutils import Matrix
import json

vessels=[mother]+[min((ob for ob in s.objects if ob.type=='MESH' and ob.parent==fleet),key=lambda ob:(ob.location-Vector(row)).length) for row in [[347,7,420],[885,-159,279],[728,878,162],[742,847,-689],[145,1405,-258],[-370,2400,-791],[510,751,-166],[209,-358,228],[320,-340,-256],[-347,7,420],[-885,-159,279],[-728,878,162],[-742,847,-689],[-145,1405,-258],[-650,2400,-791],[-225,1095,277],[-209,-358,228],[-320,-340,-256],[0,1140,382],[0,486,-508]]]
assert len(set(vessels))==21
def axes(i):
 if i in (8,19,20):return Matrix.Identity(4)
 if i in (9,17,18):return Matrix.Diagonal((*{9:(1.04,1.08,1.07),17:(.94,.94,.95),18:(.92,.85,.97)}[i],1))
 else:
   sx,sy,sz=({1:(1.05,1.11,1.06),2:(.94,.92,.86),3:(1.24,1.03,1.27),4:(.82,1.19,.84),10:(.89,1.07,.94),11:(1,1,1.14),12:(.91,.83,.88),13:(1.16,1.12,1.27)}.get(i,[(1.15,.9,1),(.8,1.25,.83),(.94,.85,.82)][i%3]))
   # Small bank and heading differences remain fixed in the shared moving reference frame.
   bank,yaw,stretch={1:(-6,-1,1.08),2:(-3,1.6,1),3:(4,-2,1.03),4:(-2,-.7,1.1),5:(13,2,.83),6:(-9,1,.86),7:(-5,-1.8,1.09),10:(-11,2.8,.84),11:(9,-2.38,.91),12:(8,1,.84),13:(4,1.7,1.08),14:(-13,-2.2,1.11),15:(14,-1.4,1.18),16:(-10,3,1.03)}[i]
   lightFrame=Matrix.Rotation(radians(yaw),4,'Z') @ Matrix.Rotation(radians(bank),4,'Y') @ Matrix.Diagonal((sx*stretch,sy*stretch,sz*stretch,1))
   return lightFrame
class Yard(Panels):
 def __init__(self,i):
  ob=vessels[i];assert ob!=mother
  super().__init__(ob,zone='航行附属');self.ax=axes(i)
 def vertex(self,p):return super().vertex(self.ax@Vector(p))
 def spine(self,rows,mat,corner=.42,edge=None):
  # y, x, z, half width, half height. Clockwise when looking along the keel.
  rings=[]
  for y,x,z,w,h in rows:
   k=min(w,h)*corner
   rings.append([(x+u,y,z+v) for u,v in [(w,-h+k),(w-k,-h),(-w+k,-h),(-w,-h+k),(-w,h-k),(-w+k,h),(w-k,h),(w,h-k)]])
  self.shell(rings,mat,edge)

import sys
class OriginalDeck:
 def setup(self,i):
  self.i=i;self.v=(i-5)%9;self.port=i>10
  self.a=[26.84,28.8,21.17][self.v]
  self.w=[34.9,34.55,43.4][self.v]+(-1.72 if i>10 else .0)
  self.start=[-71.55,-73.1,-72.45][self.v]+(1.14 if self.port else 0.)
  self.up=[-.8,2.62,.68][self.v] *(-.6 if i==14 else 1)
  self.taper=[4.4,2.17,8.1][self.v]
  self.stations=[(self.start,self.w*.87,8.21,-7.68),(self.start+.61,self.w*.91,8.7,-8.05),(self.start+4.7,self.w*.947,9.68,-8.77),(-54,self.w,11.44,-9.52),(-43,self.w*.982,12.17,-10.34),(-26,self.w*.905,12.59,-10.68),(-12,self.a*1.123,12.96,-10.01),(-2,self.a*1.053,13.91,-9.79),(7,self.a*.99,14.11,-9.32),(12.4,self.a*.935,12.18,-8.31)]
 def section(self,t):
  A,C=next(((a,c) for a,c in zip(self.stations,self.stations[1:]) if t<=c[0]),self.stations[-2:])
  u=(t-A[0])/(C[0]-A[0])
  return [a+u*(c-a) for a,c in zip(A[1:],C[1:])]
 def along(self,f,t):
  return t-max(0,min(1,(-t-12)/54))*(self.taper*max(0,(abs(f)-.47)/.53))
 def pt(self,f,t,h=0.):
  w,z,bot=self.section(t);u=abs(f);v=self.up*min(1.,max(0.,(-t-7)/39))
  keys=[(0,z+.39),(.39,z),(.64,z-1.24),(.902,z-5.14+v),(.976,z-6.6+v),(1,z-7.53+v)]
  a,c=next(((l,r) for l,r in zip(keys,keys[1:]) if u<=r[0]),keys[-2:])
  y=self.along(f,t)
  return (w*f,y,a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0])+h)
 def band(self,d,left,right,t0,t1,base,height,mat,edge=9,skew=0):
  # Cladding follows the same breakpoints as the underlying cross sections.
  fs=sorted(set([left,right]+[f for f in [.39,.64,.902,.976] if left+.001<f<right-.001]))
  ts=sorted(set([t0,t0+.168,t1-.168,t1]+[t for t,*_ in self.stations if t0+.19<t<t1-.19]))
  rows=[]
  for j,t in enumerate(ts):
   k=.007 if j in (0,len(ts)-1) else 0;pts=[]
   for f in fs:
    u=f+k if f==left else f-k if f==right else f
    pts.append(self.pt(d*u,t+skew*(f-left),base+height-(.074 if k else 0)))
   pts.extend([self.pt(d*f,t+skew*(f-left),base) for f in fs[::-1]])
   rows.append(pts if d>0 else pts[::-1])
  self.shell(rows,mat,edge)

# Visual orientation in the baked, banked mesh frame. Only the two
# upper assemblies move. The collars and the faceted skin stay fixed.
def align_art(i):
 ob=vessels[i]
 deck=OriginalDeck()
 deck.setup(i)
 ax=axes(i).to_3x3()
 inv=ax.inverted()
 Z=(ax@Vector((0,0,1))).normalized()
 Y=(ax@Vector((0,1,0))).normalized()
 seat=[21.3,21.4,24.3][deck.v]-(.65 if deck.port else 0)
 verts=ob.data.vertices
 for d,idx in [(-1,6),(1,7)]:
  assert '双联副炮' in ob.vertex_groups[idx].name
  def edge(t):
   x,y,_=deck.pt(d,t)
   return ax@Vector((x,y,0))
  V=(edge(-26)-edge(-43)).normalized()
  theta=math.atan2(Z.dot(Y.cross(V)),Y.dot(V))
  center=ax@Vector((seat*d,-42.15,14.4))
  rot=Matrix.Rotation(theta,3,Z)
  vs=[v for v in verts if any(g.group==idx for g in v.groups)]
  # Identify the integral ring from its connected component.
  ids={v.index for v in vs}
  nbr={j:[] for j in ids}
  for e in ob.data.edges:
   a,c=e.vertices
   if a in ids:nbr[a].append(c);nbr[c].append(a)
  todo=[min(ids,key=lambda j:(inv@verts[j].co).z)]
  fixed=set()
  while todo:
   j=todo.pop()
   if j in fixed:continue
   fixed.add(j);todo.extend(nbr[j])
  assert len(fixed)==320
  for j in ids-fixed:
   v=verts[j];v.co=center+rot@(v.co-center)
  print(ob.name,idx,round(math.degrees(theta),3),len(ids-fixed),flush=True)
 ob.data.update()
for i_art in (5,6,7,14,15,16):align_art(i_art)
s['修订说明']='三体舰队 · 攻击舰左右副炮顺各自舷边内收。保留原折面装甲、座圈和主炮。'


stepsave("LF")
