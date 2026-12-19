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

from mathutils.bvhtree import BVHTree
import hashlib
r={}
for i in (19,20):
 ship=vessels[i];mesh=ship.data;inv=axes(i).inverted()
 def protected(v):
  x,y,z=inv@v.co
  if i>=19:return z>18.0 or (y<-81.0)
  return y<16.5 or abs(x)>17.7 or z<10.75
 verts=[v for v in mesh.vertices if not v.groups[:] and protected(v)]
 idx={v.index:k for k,v in enumerate(verts)}
 xyz=[tuple(v.co) for v in verts]
 faces=[(tuple(idx[w] for w in f.vertices),f.material_index,f.use_smooth) for f in mesh.polygons if all(w in idx for w in f.vertices)]
 base=hashlib.sha256(json.dumps([xyz,faces]).encode('utf-8')).hexdigest()
 bm=bmesh.new();bm.from_mesh(mesh);layer=bm.verts.layers.deform.active
 zone=0 if i>=19 else 1
 added=[v for v in bm.verts if zone in v[layer]]
 edges={e for v in added for e in v.link_edges}
 defect=sum(1 for e in edges if not e.is_manifold)
 bad=sum(1 for e in edges if e.is_manifold and not e.is_contiguous)
 invalid=sum(1 for f in bm.faces if zone in f.verts[0][layer] and f.calc_area()<1e-8)
 result=[base,len(xyz),len(faces),len(added),defect,bad,invalid]
 if i>=19:
  y=max(v.co.y for v in bm.verts)
  yc=max(v.co.y for v in bm.verts if v.co.z>18 and 0 not in v[layer])
  aft=min(v.co.y for v in bm.verts)
  result.extend([round(q,4) for q in (y,yc,y-yc,y-aft,2*max(v.co.x for v in added),min(v.co.z for v in added))])
 for u in bm.verts:u.tag=False
 comps=[]
 for u in bm.verts:
  if u.tag:continue
  st=[u];vv=[]
  while st:
   v=st.pop()
   if v.tag:continue
   vv.append(v);v.tag=True;st.extend(e.other_vert(v) for e in v.link_edges)
  fs={f for v in vv for f in v.link_faces};ids={v:j for j,v in enumerate(vv)}
  co=[v.co for v in vv]
  tree=BVHTree.FromPolygons(co,[[ids[v] for v in f.verts] for f in fs],epsilon=.0001)
  ctr=sum([inv@v.co for v in vv],Vector())/len(vv)
  comps.append((tree,[round(x,2) for x in ctr],len(vv)))
 links={j:{k for k,x in enumerate(comps) if k!=j and obj[0].overlap(x[0])} for j,obj in enumerate(comps)}
 if comps:
  seen=set();stack=[max(range(len(comps)),key=lambda j:len(links[j]))]
  while stack:
   u=stack.pop()
   if u in seen:continue
   seen.add(u);stack.extend(links[u]-seen)
  result.append([len(comps),len(seen),[x[1:] for j,x in enumerate(comps) if j not in seen][:20]])
  hull=[v.co for v in added if -23<v.co.z<26 and abs(v.co.x)<44]
  from mathutils import Matrix
  cen=Vector((0,(-7 if i==19 else -9),0))
  rot=Matrix.Rotation(radians(-ship['环阵后倾角度']),3,'X')
  ring=[rot@(v.co-cen) for v in bm.verts if zone not in v[layer]]
  assert len(seen)==len(comps) and not defect and not bad and not invalid
  assert min(math.hypot(v.x,v.z) for v in ring)>73
  assert max(v.y for v in ring)-min(v.y for v in ring)<15.1
  result.append([ship['环阵后倾角度'],round(5*(max(v.co.z for v in bm.verts)-min(v.co.z for v in bm.verts)),2)])
  result.append([round(5*val,2) for val in (min(math.hypot(v.x,v.z) for v in ring),max(math.hypot(v.x,v.z) for v in hull),max(v.z for v in ring)-min(v.z for v in ring),max(v.y for v in ring)-min(v.y for v in ring))])
  result.append([round(5*val,2) for val in (max(v.co.x for v in bm.verts)*2, max(x.y for x in hull)-min(x.y for x in hull),max(x.x for x in hull)*2)])
  result.append([len([f for f in bm.faces if f.material_index==len(ship.data.materials)-1]),min(v.co.y for v in bm.verts)])
 r[ship.name]=result
 bm.free()
print('CHECK_SHAPE '+json.dumps(r))
