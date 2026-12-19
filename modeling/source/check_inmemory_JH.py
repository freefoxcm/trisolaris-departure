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
def coat_ship(i,slot,color,factor,metal,rough):
 ob=vessels[i];assert ob!=mother
 m=ob.data.materials[slot].copy();ob.data.materials[slot]=m;m.name='三体舰队 · %02d 局部合金 %02d'%(i+1,slot)
 q=bs(m);nt=m.node_tree;ln=nt.links.new
 q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.276
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=factor;mix.inputs[2].default_value=(*color,1)
 base=q['Base Color']
 if base.is_linked:ln(base.links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=base.default_value
 ln(mix.outputs[0],base)
 rr=q['Roughness']
 if rr.is_linked:
  remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs[3].default_value=rough-.064;remap.inputs[4].default_value=rough+.105
  ln(rr.links[0].from_socket,remap.inputs[0]);ln(remap.outputs[0],rr)
 else:rr.default_value=rough
 for nd in nt.nodes:
  if nd.bl_idname=='ShaderNodeTexVoronoi' and nd.feature=='DISTANCE_TO_EDGE':
   for l in nd.outputs['Distance'].links:
    if l.to_node.bl_idname=='ShaderNodeValToRGB':
     e=l.to_node.color_ramp.elements[0];e.color=(.93,.93,.93,1)
 return m

class Fold(Yard):
 def skin(self,rows,m,edge=None):
  # Individual polygon courses run across the entire beam.
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for i in range(len(vs)):
     slot=m[i-1] if isinstance(m,list) else m
     self.face((last[i-1],last[i],vs[i],vs[i-1]),edge if edge is not None and k in (1,len(rows)-1) else slot)
   else:self.face(vs[::-1],9)
   last=vs
  self.face(last,9)
 def hull(self,stations,m,lip=8):
  rows=[]
  for y,w,top,low in stations:
   h=top-low
   half=[(0,top+.042*h),(.41*w,top),(.76*w,top-.069*h),(.971*w,top-.251*h),(w,top-.311*h),(w,low+.41*h),(.95*w,low+.31*h),(.66*w,low+.073*h),(.41*w,low),(0,low-.035*h)]
   rows.append([(u,y,v) for u,v in half]+[(-u,y,v) for u,v in half[-2:0:-1]])
  self.skin(rows,[m,m,lip,0,25,9,8,25,9,9,25,8,9,25,0,lip,m,m])
 def cuff(self,x,y,z,r,side,depth,slot=24):
  # Match a round opening to a chamfered octagonal socket.
  rings=[]
  for t,w,h,flat in [(-.38,.887,.887,0),(-.804,.989,.989,.18),(-.827,1.14,1.12,.91),(-.734,1.192,1.16,1),(.05,1.218,1.218,1),(depth,1.46,1.57,1)]:
   row=[]
   for j in range(64):
    a=j*tau/64;u=cos(a);v=-sin(a)
    k=1+flat*(1/max(abs(u),abs(v),.632*(abs(u)+abs(v)))-1)
    row.append(self.vertex((x+r*k*u*w,y+t*r,z+r*k*v*h)))
   rings.append(row)
  for j in range(len(rings)):
   A=rings[j-1];C=rings[j]
   for h in range(64):
    self.face((A[h-1],A[h],C[h],C[h-1]),[9,25,21,8,slot,slot][j])
 def lid(self,xy,base,rise,mat,rim=9,bv=.2):
  # Convex XY footprint and a planar, sloping seat.
  if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(xy,xy[1:]+xy[:1]))<0:xy=xy[::-1]
  n=len(xy);center=sum((Vector(t) for t in xy),Vector((0,0)))/n
  ins=[]
  for j,pt in enumerate(xy):
   a=Vector(pt)-Vector(xy[j-1]);b=Vector(xy[(j+1)%n])-Vector(pt)
   u=Vector((-a.y,a.x)).normalized();v=Vector((-b.y,b.x)).normalized()
   ins.append((u+v)/max(.43,1+u.dot(v)))
  self.shell([[(x+off.x*w,y+off.y*w,base(x+off.x*w,y+off.y*w)+h) for (x,y),off in zip(xy,ins)] for h,w in [(0,bv),(bv,0),(rise-bv,0),(rise,bv)]],mat,rim)

G_GROUP=(8,9,17,18,19,20)
def gparts(p):
 bm=p.bm;inv=p.ax.inverted()
 for v in bm.verts:v.tag=False
 for v in bm.verts:
  if v.tag:continue
  todo=[v];vv=[]
  while todo:
   u=todo.pop()
   if u.tag:continue
   u.tag=True;vv.append(u);todo.extend(e.other_vert(u) for e in u.link_edges)
  coords=[inv@u.co for u in vv]
  lo,hi=[tuple(op(q[k] for q in coords) for k in range(3)) for op in (min,max)]
  yield vv,lo,hi

# JG. The crown remains intact. Bring shield forward edge and collar back together.
class FlushBow(Fold):
 def __init__(self,i):
  super().__init__(i)
  self.i=i; self.inv=self.ax.inverted()
  self.zone=self.o.vertex_groups[-1].index
  self.w=(81,77,71,94,88,75,74,79)[(1,2,3,4,10,11,12,13).index(i)]
  self.gunmetal,self.grey,self.red,self.dark,self.nickel,self.shadow,self.ink,self.white=range(len(self.o.data.materials)-8,len(self.o.data.materials))
 def prep(self):
  gone=[];count=0;temp=0
  for vs,a,c in gparts(self):
   layer=vs[0][self.layer].keys()
   if 0 in layer and a[1]>-10.32 and c[1]<34. and c[2]>6 and max(abs(a[0]),abs(c[0]))<21:
    count+=1;gone.extend(vs);continue
   shield=self.zone in layer
   if shield and len(vs) in (56,64,48,40) and a[1]>22.9:
    temp+=1;gone.extend(vs);continue
   if not shield and c[1]<0:continue
   for v in vs:
    q=self.inv@v.co
    if shield:q.y-=18.
    elif q.y>6.4:q.y=6.4+(q.y-6.4)*.67
    else:continue
    v.co=self.ax@q
  assert (count,temp)==(95,8),(count,temp)
  bmesh.ops.delete(self.bm,geom=gone,context='VERTS')
 def ramp(self):
  # Follow the rear edge of each individual shield above the deck.
  z0=(16.6,14.3,10.1,18.6,14.9,10.1,18.4,10.1)[self.j]
  S,G,N,K=self.dark,self.gunmetal,self.nickel,self.shadow
  def surface(u,t,h=0):
   a=abs(u);q=min(1.,t)
   w=20.+8.5*q*q*(3.-2.*q)
   x=u*w; f=abs(x)/self.w;p=f*f
   lip=self.stop-119.+21.*sin(pi*f/.91)-27.*p-(self.sweep-65.)*f**5
   z1=self.rise+6.4-(self.rise+29.)*(.31*p+.55*p*p+.14*f)-4.8*(1.-.78*p)+2.25*max(0.,1.-f/.166)-1.39
   z1+=.26*(self.rise+29.)*(max(0.,f-.32)/.68)**2
   base=-23.4+9.*a*a
   y=base+(lip-base)*t
   ease=q*q*(2.5-1.5*q)
   zz=(1.-ease)*(z0-2.7*a*a)+ease*z1+max(t-1.,0.)*4.
   zz-=4.8*max(0.,(a-.63)/.37)**1.65+.68*a*a
   zz-=.094*max(0.,1.-abs(a-.483)/.009)
   if t<.75:zz-=.077*max(0.,1.-abs(t-.646)/.009)
   return x,y,zz+h
  cuts=[0.,.153,.275,.464,.475,.483,.491,.503,.63,.73,.752,.78,.804,.94,.958,.98,1.]
  ul=[]
  for a,b0 in zip(cuts,cuts[1:]):
   n=math.ceil(36*(b0-a))
   ul.extend([a+(b0-a)*k/n for k in range(n)])
  ul=sorted(ul+[1]+[-x for x in ul if x]+[-1])
  ts=sorted(set([i/42 for i in range(43)]+[.637,.646,.655,.927,.943,.971,.984,1.05,1.13,1.21]))
  prev=None
  for j,t in enumerate(ts):
   top=[surface(u,t) for u in ul]
   x,y,z=top[-1]
   low=[(x*.978,y,6.2),(x*.92,y,2.),(.7*x,y,-1.4),(-.7*x,y,-1.4),(-x*.92,y,2.),(-x*.978,y,6.2)]
   row=[self.vertex(v) for v in top+low]
   if prev is None:self.face(row[::-1],S)
   else:
    for k,v in enumerate(row):
     mat=S
     if 0<k<len(ul):
      a=abs((ul[k]+ul[k-1])*.5);mid=(t+ts[j-1])*.5
      mat=G if a<.48 else S
      if .475<a<.491 or .637<mid<.655:mat=K
      if .73<a<.752 or .927<mid<.943:mat=N
      if .78<a<.804:mat=self.red
      if a>.94:mat=S if a>.958 else G
      if mid>.971:mat=K
     face=self.bm.faces.new((prev[k-1],prev[k],v,row[k-1]));face.material_index=mat
     face.smooth=0<k<len(ul)
   prev=row
  self.face(prev,S)
  # Small access marks, aligned to the inclined surface.
  for d in (-1,1):
   for u,mat in [(.343,K),(.402,K)]:
    self.panel(u,.79,-.105,.016,.041,.188,mat,.007,.002,mat,axis=lambda x,y,z:surface(d*x,y,z))
   for j in range(3):
    self.panel(.52+.043*j,.562,-.114,.012,.013,.209,self.red if j==0 else N,.004,.001,S,axis=lambda x,y,z:surface(d*x,y,z))
 def chin(self):
  S,G,N,K=self.dark,self.gunmetal,self.nickel,self.shadow
  # One swept lower shell with a broad chine. Ends inside the arch.
  stations=[(1,26.,6.5,-7.1),(15,27.,9.3,-10.1),(24,27.4,14.8,-11.4),(31,27.,18.3,-11.8),(38,25.6,20.,-11.81),(46,24.,21.1,-10.47),(54,21.8,21.5,-8.07),(62,19.,21.,-4.1),(69,15.9,20.1,-.02),(76,12.,18.7,3.87),(81,8.6,17.9,7.1),(85,5.7,16.44,8.8)]
  last=None
  for y,w,hi,lo in stations:
   half=[(0,hi),(.52*w,hi-.82),(.79*w,hi-2.4),(.981*w,hi-(hi-lo)*.345),(w,hi-(hi-lo)*.421),(.997*w,hi-(hi-lo)*.479),(.98*w,hi-(hi-lo)*.49),(.97*w,hi-(hi-lo)*.54),(.963*w,hi-(hi-lo)*.57),(.794*w,lo+.16*(hi-lo)),(.59*w,lo+.054*(hi-lo)),(.54*w,lo+.039*(hi-lo)),(.36*w,lo),(0,lo)]
   section=half+[(-x,z) for x,z in half[-2:0:-1]]
   row=[self.vertex((x,y,z)) for x,z in section];mat=[S,S,S,G,G,K,K,N,G,S,K,S,S]
   if last is None:self.face(row[::-1],S)
   else:
    for j,v in enumerate(row):
     face=self.bm.faces.new((last[j-1],last[j],v,row[j-1]))
     face.material_index=(mat+mat[::-1])[j-1]
     face.smooth=(j in (0,1,2,12,13,14,15,25))
   last=row
  self.face(last,S)
 def build(self,j):
  self.j=j;self.rise=(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)[j]
  self.stop=(120,118,121,119,117,122,119,120)[j];self.sweep=(68,63,69,74,64,72,66,71)[j]
  self.prep()
  self.zone=0;self.o.vertex_groups[0].name='舰艏 · 盾根过渡甲'
  n=len(self.bm.faces)
  self.chin();self.ramp()
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces)[n:])
  self.finish()
for gj,gi in enumerate((1,2,3,4,10,11,12,13)):FlushBow(gi).build(gj)
s['修订说明']='三体舰队 · 八艘护卫舰去除前部首座突起舱段，前盾内收并沿甲板弧面过渡。'
import json
from mathutils.bvhtree import BVHTree
def geom(vv):
 ids={v:i for i,v in enumerate(vv)}
 faces={f for v in vv for f in v.link_faces}
 return BVHTree.FromPolygons([v.co for v in vv],[[ids[v] for v in f.verts] for f in faces],epsilon=.0001)
report={}
for i in (1,2,3,4,10,11,12,13):
 p=Fold(i);inv=p.ax.inverted();zones=[0]+[g.index for g in p.o.vertex_groups][-2:]
 new=[];old=[];centers=[];bad=zero=0
 for vv,a,c in gparts(p):
  if any(z in vv[0][p.layer] for z in zones):
   new.append(geom(vv));centers.append([round((x+y)/2,2) for x,y in zip(a,c)])
   bad+=sum(not e.is_manifold for e in {e for v in vv for e in v.link_edges})
   zero+=sum(f.calc_area()<1e-10 for f in {f for v in vv for f in v.link_faces})
  else:old.extend(vv)
 done=[geom(old)];left=set(range(len(new)))
 while done and left:
  base=done.pop()
  hit=[k for k in left if base.overlap(new[k])]
  left.difference_update(hit);done.extend(new[k] for k in hit)
 report[str(i+1)]=dict(parts=len(new),detached=len(left),where=[centers[k] for k in sorted(left)[:12]],bad=bad,zero=zero)
 p.bm.free()
print('CHECKJ '+json.dumps(report))
