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

F_FLEET=(8,9,17,18,19,20)
class BridgeFore(Fold):
 def __init__(self,i):
  assert i in F_FLEET
  super().__init__(i)
  self.i=i;self.n=i+1;self.v=F_FLEET.index(i)
  self.freight=i<19
  self.layer=self.bm.verts.layers.deform.verify()
  self.zone=self.o.vertex_groups.new(name='舰首 · 折面前舱').index
  assert self.zone==0
  self.cut()
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  mt=mats[24].copy();mats.append(mt);mt.name='三体舰队 · %02d 舰首%s'%(self.i+1,name)
  nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
  for k in ['Base Color','Roughness','Metallic','Normal']:
   for l in list(q[k].links):nt.links.remove(l)
  q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.295
  co=new('ShaderNodeTexCoord');scale=new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.83,.365,2.53)
  ln(co.outputs['Object'],scale.inputs[0]);noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.94;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.62
  ln(scale.outputs[0],noise.inputs[0])
  ramp=new('ShaderNodeValToRGB');ln(noise.outputs[0],ramp.inputs[0])
  for e,m,f in zip(ramp.color_ramp.elements,[.91,1.035],[.241,.74]):e.position=f;e.color=(*(z*m for z in c),1)
  ln(ramp.outputs[0],q['Base Color'])
  remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.26;remap.inputs[2].default_value=.73;remap.inputs[3].default_value=rough-.031;remap.inputs[4].default_value=rough+.047
  ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
  bevel=new('ShaderNodeBevel');bevel.samples=4;bevel.inputs['Radius'].default_value=.095*S;ln(bevel.outputs[0],q['Normal'])
  for n,x,y in [(co,-1440,910),(scale,-1220,910),(noise,-987,910),(ramp,-711,1050),(remap,-680,774),(bevel,-420,562)]:n.location=(x,y)
  return len(mats)-1

 def cut(self):
  bm=self.bm;inv=self.ax.inverted()
  for u in bm.verts:u.tag=False
  removed=[]
  for u in bm.verts:
   if u.tag:continue
   stack=[u];vv=[]
   while stack:
    v=stack.pop()
    if v.tag:continue
    v.tag=True;vv.append(v)
    stack.extend(e.other_vert(v) for e in v.link_edges)
   co=[inv@v.co for v in vv]
   start=min(p.y for p in co);stop=max(p.y for p in co)
   side=min(abs(p.x) for p in co);extent=max(abs(p.x) for p in co)
   z=max(abs(p.z) for p in co)
   if self.freight:
    endcap=start>64.3 and extent<41
    shell=(len(vv) in (288,40) and start>25 and stop>94)
    strakes=(len(vv)==32 and start>48 and stop>91 and side>10)
    straps=(start>51.7 and stop<76 and len(vv)==16 and side>23 and z<=10.1)
    louvers=(start>48 and stop<76 and side>15.91 and len(vv)==16 and z>17.5 and extent<32.2)
    if endcap or shell or strakes or straps or louvers:
     removed.extend(vv);continue
    if stop>63 and start>16 and z>18 and extent<=17.01:
     for v,p in zip(vv,co):
      if p.y>62:
       p.z=min(p.z,24.3-.307*(p.y-62))
       v.co=self.ax@p
   else:
    if len(vv)==192 and stop>77:
     for v,p in zip(vv,co):
      if p.y>32:
       p.y=32+(p.y-32)*.54
       v.co=self.ax@p
  if removed:bmesh.ops.delete(bm,geom=removed,context='VERTS')
  print('BOW',self.n,len(removed),flush=True)
 def design(self):
  v=self.v
  if self.freight:
   self.tip=tip=[109.31,110.51,107.64,108.33][v]
   self.B=B=[20.4,23.6,24.61,19.12][v]
   self.A=A=[62.,63.5,64.,62.81][v]
   self.end=end=[11.86,12.2,13.06,12.53][v]
   self.start=mark=[77.,80.3,74.3,78.5][v]
   self.h=20.13
   self.courses=[(34,22,11),(45,30.61,14.19),(54,38.24,17.18),(A,39.62,self.h),(A+4,39.42,self.h),(91,32.8,16.96),(tip-3.3,B+3.3,end+1.9),(tip-1.17,B+1.34,end+.82),(tip,B,end)]
  else:
   self.tip=tip=79.2 if v==4 else 77.46
   self.B=B=9.95 if v==4 else 12.22
   self.A=A=40.61
   self.h=11.82
   self.end=end=5.73 if v==4 else 6.41
   self.start=mark=55.4 if v==4 else 59.51
   self.courses=[(16.52,13.51,7.3),(28,18.92,10.28),(A,20.73,self.h),(49.71,20.21,11.18),(66.45,16.38,8.26),(tip-2.6,B+2.22,end+1.07),(tip-.86,B+.88,end+.61),(tip,B,end)]
  self.cross=[(0,1),(.489,1),(.516,.989),(.811,.806),(.956,.512),(.987,.393),(1,.226),(.991,.177),(.921,.136),(.921,-.129),(.992,-.184),(1,-.228),(.942,-.558),(.706,-.845),(.456,-.965),(0,-.965)]
 def at(self,y):
  a,c=next(((a,c) for a,c in zip(self.courses,self.courses[1:]) if y<=c[0]),self.courses[-2:])
  f=(y-a[0])/(c[0]-a[0])
  return (a[1]+(c[1]-a[1])*f,a[2]+(c[2]-a[2])*f)
 def rings(self):
  tip=self.tip;start=self.start
  rowends=[start,start+(5.14 if self.freight else 3.24),start+(6.73 if self.freight else 4.28)]
  ends=sorted([t[0] for t in self.courses]+rowends)
  rows=[]
  for y in ends:
   w,z=self.at(y)
   p=[(x*w,y,h*z) for x,h in self.cross]
   rows.append(p+[(-x,t,h) for x,t,h in p[-2:0:-1]])
  deck=self.titan if self.freight else self.porcelain
  shoulder=self.lip if self.freight else self.porcelain
  last=None
  for j,row in enumerate(rows):
   now=[self.vertex(q) for q in row]
   if not j:self.face(now[::-1],25)
   else:
    y=(ends[j-1]+ends[j])/2
    m=[deck,self.lip,shoulder,deck,self.titan,self.lip,9,25,34,25,9,self.titan,8,25,9]
    if start<y<rowends[-1]:
     m=[self.ox if y<rowends[1] else self.porcelain if self.freight else self.titan]*6+m[6:11]+[self.ox if y<rowends[1] else self.porcelain]*2+m[13:]
    if y>tip-1.12:m=[self.lip]*7+m[7:11]+[self.lip]*4
    for k,mat in enumerate(m+m[::-1]):
     u=(k+1)%len(row)
     self.face((last[k],last[u],now[u],now[k]),mat)
   last=now
  self.face(last,25)
 def visor(self):
  P=self.panel;w=self.B;h=self.end;tip=self.tip
  def face(x,v,z):return (x,tip+z,-v)
  P(0,0,-.29,w*.885,h*.704,.574,9,2.41,.126,25,axis=face)
  P(0,0,.232,w*.836,h*.646,.227,34,2.13,.064,25,axis=face)
  if self.freight:
   for d in (-1,1):
    P(w*.402*d,0,.418,w*.391,h*.59,.322,self.titan,1.39,.081,9,axis=face)
    P(w*.41*d,0,.719,w*.306,h*.43,.176,self.lip,1.,.058,25,axis=face)
    for u in [-1,1]:
     P(w*.641*d,u*h*.343,.858,.734,.238,.127,14,.119,.037,9,axis=face)
  else:
   P(0,0,.373,w*.788,h*.547,.217,27,1.83,.064,9,axis=face)
   for d in (-1,1):
    P(w*.54*d,.18,.524,w*.151,.227,.109,28,.196,.028,axis=face)
  for d in (-1,1):
   y0=self.A+1.26
   y1=tip-2.89
   for j in range(11 if self.freight else 8):
    t=y0+(y1-y0)*j/(11 if self.freight else 8)
    width=1.97 if self.freight else 1.49
    h0=.298 if self.freight else .211
    self.spine([(y,d*(self.at(y)[0]*.921+.071),.19,.154,h0) for y in (t,t+width)],28 if (j+self.v)%4 else 3,.55)
 def detail(self):
  P=self.panel
  y1=self.A+4 if self.freight else 49.71
  y2=self.start-.66
  def axis(x,y,z):return (x,y,self.at(y)[1]+z)
  wx=14.81 if self.freight else 7.3
  P(0,(y1+y2)/2,-.27,wx,(y2-y1)*.49,.408,25,1.09,.068,9,axis=axis)
  P(0,(y1+y2)/2,.108,wx-.38,(y2-y1)*.49-.28,.207,self.lip if self.freight else self.titan,.946,.06,9,axis=axis)
  for d in (-1,1):
   def slope(x,y,z):
    w,h=self.at(y)
    return (x,y,h*.989-(abs(x)/w-.516)*h*.183/.295+z)
   p=self.start+7.52 if self.freight else self.start+4.72
   q=90.16 if self.freight else 66.03
   if q-p>1.7:
    w=self.at(q)[0]
    P(w*.678*d,(p+q)*.5,-.154,w*.102,(q-p)*.46,.288,9,.47,.071,25,axis=slope)
    P(w*.678*d,(p+q)*.5,.101,w*.089,(q-p)*.46-.198,.146,self.titan,.33,.042,9,axis=slope)
 def build(self):
  self.design();self.rings();self.visor();self.detail();self.finish()
class Raked(BridgeFore):
 def __init__(self,i):
  Fold.__init__(self,i)
  self.i=i;self.n=i+1;self.v=F_FLEET.index(i);self.freight=i<19;self.zone=0
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('舰首'+suffix)))
  bm=self.bm;inv=self.ax.inverted()
  bmesh.ops.delete(bm,geom=[u for u in bm.verts if self.zone in u[self.layer]],context='VERTS')
  if not self.freight:return
  drop=[]
  for v in bm.verts:v.tag=False
  for v in bm.verts:
   if v.tag:continue
   p=inv@v.co
   if not (57<p.y<69 and abs(p.z)>17.5 and abs(p.x)>28):continue
   todo=[v];vv=[]
   while todo:
    o=todo.pop()
    if o.tag:continue
    o.tag=True;vv.append(o)
    todo.extend(e.other_vert(o) for e in o.link_edges)
   coords=[inv@o.co for o in vv]
   if len(vv)==16 and min(a.y for a in coords)>59 and min(abs(a.z) for a in coords)>18.1:
    drop.extend(vv)
  print('Clips',i+1,len(drop),flush=True)
  if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
 def design(self):
  super().design()
  if self.freight:
   v=self.v
   self.B=B=[20.87,23.6,24.9,21.11][v]
   self.end=h=[7.34,8.12,8.7,7.76][v]
   self.tip=tip=[108.12,108.3,106.25,108.14][v]
   self.start=[75.1,78.2,73.39,77.44][v]
   self.courses=[(34.,22.,11.),(46,31.1,15.25),(53.94,38.93,17.1),(self.A,40.62,19.4),(68.,40.24,19.42),(89.12,33.1,13.78),(tip-3.48,B+4.12,h+1.47),(tip-1.07,B+1.51,h+.86),(tip,B,h)]
   self.cross=[(0,1),(.489,1),(.516,.989),(.811,.806),(.956,.582),(.987,.493),(1,.321),(.991,.271),(.939,.231),(.939,-.112),(.99,-.15),(1,-.218),(.978,-.772),(.843,-.927),(.456,-.965),(0,-.965)]
  else:
   self.courses[2]=(40.61,19.7,11.43)
   self.courses[3]=(49.71,18.6,10.76)
   self.courses[4]=(66.45,15.04,7.51)
 def position(self,u,y,h):
  w,z=self.at(y)
  return (w*u,y,h*z)
 def rings(self):
  tip=self.tip;start=self.start
  rowends=[start,start+(5.14 if self.freight else 3.24),start+(6.73 if self.freight else 4.28)]
  ends=sorted([t[0] for t in self.courses]+rowends)
  rows=[]
  for y in ends:
   w,z=self.at(y)
   p=[(x*w,y,h*z) for x,h in self.cross]
   rows.append(p+[(-x,t,h) for x,t,h in p[-2:0:-1]])
  deck=self.titan if self.freight else self.porcelain
  shoulder=self.lip if self.freight else self.porcelain
  last=None
  for j,row in enumerate(rows):
   now=[self.vertex(q) for q in row]
   if not j:self.face(now[::-1],25)
   else:
    y=(ends[j-1]+ends[j])/2
    m=[deck,self.lip,shoulder,deck,self.titan,self.lip,9,25,34,25,9,self.titan,8,25,9]
    if start<y<rowends[-1]:
     m=m[:2]+[self.ox if y<rowends[1] else self.porcelain]*4+m[6:] if self.freight else [self.ox if y<rowends[1] else self.titan]*6+m[6:]
    if self.freight and y>89.12:m[2]=self.titan;m[3]=self.lip;m[5]=self.titan
    if self.freight and y>tip-3.47:m[0]=9
    if y>tip-1.12:m=[self.lip]*7+m[7:11]+[self.lip]*4
    for k,mat in enumerate(m+m[::-1]):
     u=(k+1)%len(row)
     self.face((last[k],last[u],now[u],now[k]),mat)
   last=now
  self.face(last,25)
 def visor(self):
  P=self.panel;w=self.B;h=self.end;tip=self.tip
  def face(x,v,z):return (x,tip+z,-v)
  P(0,0,-.29,w*.885,h*.704,.574,9,2.41,.126,25,axis=face)
  P(0,0,.232,w*.836,h*.646,.227,34,2.13,.064,25,axis=face)
  if self.freight:
   for d in (-1,1):
    P(w*.402*d,0,.418,w*.391,h*.59,.322,self.titan,1.39,.081,9,axis=face)
    P(w*.41*d,0,.719,w*.306,h*.43,.176,self.lip,1.,.058,25,axis=face)
    for u in [-1,1]:
     P(w*.641*d,u*h*.343,.858,.734,.238,.127,14,.119,.037,9,axis=face)
  else:
   P(0,0,.373,w*.788,h*.547,.217,27,1.83,.064,9,axis=face)
   for d in (-1,1):
    P(w*.54*d,.18,.524,w*.151,.227,.109,28,.196,.028,axis=face)
  for d in (-1,1):
   y0=self.A+1.26
   y1=tip-2.89
   for j in range(10 if self.freight else 8):
    t=y0+(y1-y0)*j/(11 if self.freight else 8)
    if self.freight and j in (0,1,4,8):continue
    width=1.97 if self.freight else 1.49
    h0=.298 if self.freight else .211
    self.spine([(y,d*(self.at(y)[0]*(.939 if self.freight else .921)+.071),.19,.154,h0) for y in (t,t+width)],28 if (j+self.v)%4 else 3,.55)
 def panelrun(self,d,u0,u1,y0,y1,mat,b=.08,h=.35):
  # Project to each local hull plane. Split the plates only at the crease lines.
  def p(u,y,offset):
   a,c=next((a,c) for a,c in zip(self.cross,self.cross[1:]) if a[0]<=u<=c[0])
   r=a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0])
   x,t,z=self.position(d*u,y,r)
   return (x,t,z+offset)
  rows=[]
  for t in sorted([y0,y0+.19,y1-.19,y1]+[y for y,w,z in self.courses if y0+.22<y<y1-.22]):
   e=t==y0 or t==y1
   f=u0+(.012 if e else 0);g=u1-(.012 if e else 0)
   row=[p(f,t,h-b if e else h),p(g,t,h-b if e else h),p(g,t,-b),p(f,t,-b)]
   rows.append(row if d==1 else row[::-1])
  self.shell(rows,mat,9)
 def detail(self):
  P=self.panel;B=self.spine
  if self.freight:
   for d in (-1,1):
    # Sloping connection to the forward cargo mounts.
    rows=[]
    for y,r,k,z,l in [(50.7,37.7,28.41,12.9,-12.8),(54.02,43.31,28.,15.22,-14.38),(60.74,43.14,28.21,16.3,-15.02),(65.,42.53,27.68,16.51,-15.55),(77.52,39.57,24,14.55,-13.61),(86.13,34.26,21.1,11.47,-10.02)]:
     vals=[(k,z),(r-3.44,z-.67),(r,z-4.01),(r,l+2.47),(r-2.47,l),(k,l)]
     rows.append([(d*x,y,h) for x,h in (vals if d==1 else vals[::-1])])
    m=[self.titan,self.lip,self.titan,9,25,25];self.skin(rows,m if d==1 else [25,9,self.titan,self.lip,self.titan,25])
    def cheek(u,v,h):
     return (d*(42.53-(v-65)*2.96/12.52+h),v,-d*u)
    P(.85,71.1,-.26,10.13,5.32,.521,25,1.46,.123,9,axis=cheek)
    P(.85,71.1,.23,9.79,4.96,.262,self.lip,1.17,.074,9,axis=cheek)
    P(.45,69.21,.44,8.79,2.44,.164,self.titan,.861,.05,9,axis=cheek)
    P(1.,74.51,.447,8.68,.84,.115,self.ox,.33,.042,axis=cheek)
    for a in (6.64,-5.65):
     P(a,69.29,.57,.43,1.47,.116,14,.32,.041,9,axis=cheek)
    for a,c in [(68.31,88.79),(89.42,self.tip-3.99)]:
     self.panelrun(d,.01,.464,a,c,self.titan if c<90 else self.lip,.074,.28)
    self.panelrun(d,.539,.789,68.57,self.start-.47,self.titan)
    self.panelrun(d,.539,.791,self.start+7.07,self.tip-4.03,self.titan)
    self.panelrun(d,.579,.741,91.1,self.tip-5.73,9,.034,.453)
    for j in range(5):
     y=92.12+j*1.61
     self.panelrun(d,.594,.724,y,y+.84,25,.052,.57)
    B([(y,d*x,z,dx,h) for y,x,z,dx,h in [(34.,20.,13.7,4.43,1.71),(48.2,22.13,15.3,6.76,2.72),(55.2,22.37,16.47,7.26,2.74),(62.1,21.78,17.94,6.22,1.86),(68.73,20.4,17.48,4.91,.87)]],self.titan,.56,9)
  else:
   for d in (-1,1):
    self.panelrun(d,.027,.451,49.86,self.start-.4,8,.051,.149)
    self.panelrun(d,.019,.465,self.start+4.63,self.tip-3.18,self.lip,.048,.194)
    self.panelrun(d,.536,.782,self.start+4.63,self.tip-3.18,self.titan,.06,.189)
    self.panelrun(d,.555,.748,67.51,self.tip-4,25,.055,.258)
    def top(x,y,h):return (x,y,self.at(y)[1]+h)
    P(3.23*d,70.28,.17,1.43,2.29,.168,25,.591,.047,9,axis=top)
    P(3.23*d,70.28,.283,1.18,2.03,.133,self.titan,.4,.042,9,axis=top)
    for k in (-1,1):
     P(3.2*d,70.28+k*1.32,.369,.69,.171,.104,21,.102,.027,axis=top)
class FinishingFore(Raked):
 def design(self):
  super().design()
  if not self.freight:
   self.tip=t=78.6 if self.v==4 else 77.3
   self.B=w=10.78 if self.v==4 else 12.73
   self.end=h=3.38 if self.v==4 else 3.18
   self.start=53.89 if self.v==4 else 56.33
   self.courses=[(14.7,13.4,7.5),(25.63,18.17,9.46),(37.4,21.13,10.77),(49.71,21.37,10.82),(66.45,18.75,6.99),(t-3.35,w+3.2,h+1.38),(t-.88,w+1,h+.51),(t,w,h)]
   self.cross=[(0,1),(.489,1),(.516,.989),(.811,.806),(.961,.43),(.986,.28),(1,.15),(.992,.107),(.976,.067),(.976,-.11),(.994,-.145),(1,-.193),(.951,-.51),(.722,-.892),(.443,-.975),(0,-.975)]
 def visor(self):
  if self.freight:return super().visor()
  P=self.panel;tip=self.tip;w=self.B;h=self.end
  def front(x,z,u):return (x,tip+u,-z)
  P(0,.09,-.17,.873*w,.684*h,.307,9,.951,.061,25,axis=front)
  P(0,.09,.078,.808*w,.561*h,.133,27,.767,.041,9,axis=front)
  for d in (-1,1):
   P(.647*w*d,.09,.182,.079*w,.104,.091,28,.09,.021,axis=front)
   P(.345*w*d,-.511,.194,.161*w,.312,.084,25,.16,.024,9,axis=front)
 def detail(self):
  if self.freight:
   super().detail()
   self.shoulder()
   return
  s=self.start;tip=self.tip
  for d in (-1,1):
   for a,c,m in [(43.12,49.44,self.titan),(50.05,s-.16,self.lip),(s+.11,s+3.01,self.ox),(s+3.24,65.97,self.titan),(66.65,tip-3.88,self.lip)]:
    self.panelrun(d,.019,.473,a,c,m,.05,.171)
   for a,c,m in [(46.,s-1.1,self.titan),(s-.98,s+3.17,self.porcelain),(s+3.3,65.92,self.lip),(66.74,tip-4.,self.porcelain)]:
    self.panelrun(d,.54,.779,a,c,m,.065,.182)
   self.panelrun(d,.217,.421,66.88,tip-4.61,9,.044,.251)
   for j in range(3):
    a=67.38+1.44*j
    self.panelrun(d,.25,.384,a,a+.77,25,.042,.312)
   # Broad swept wing roots carry the bevel through the neck, without a continuous belt.
   rows=[]
   for y,x,z,r,k in [(19.,13.8,5.64,7.18,-4.7),(34,21.82,8.63,11.84,-6.66),(43.4,22.87,8.58,12.33,-7.34),(52.74,22.18,7.26,12.93,-7.1),(64.6,19.13,4.81,13.27,-5.81),(69.44,15.9,2.14,11.31,-4.32)]:
    vals=[(r,z-.23),(x-4.32,z),(x-.43,z-2.51),(x,z-2.97),(x,k+1.37),(x-1.55,k),(r,k+.12)]
    row=[(d*u,y,v) for u,v in vals]
    rows.append(row if d==1 else row[::-1])
   m=[8,self.lip,self.titan,25,9,self.titan,25]
   self.skin(rows,m if d>0 else m[:-1][::-1]+m[-1:])
   def side(u,y,h):return (d*(22.87-(y-43.4)*.69/9.34+h),y,-d*u)
   self.panel(0,48.17,-.21,3.75,4.25,.366,self.titan,.94,.071,9,axis=side)
   self.panel(0,48.17,.112,3.24,3.77,.163,25,.78,.041,9,axis=side)
   for j in range(3):
    self.panel(-d*1.6,46.09+1.87*j,.231,.19,.549,.118,28,.12,.032,9,axis=side)
  # Rake and sweep the entire forebody, including glazing, access leaves and rim.
  for f in self.bm.faces:
   if self.zone not in f.verts[0][self.layer]:continue
   q=f.calc_center_median()
   if f.material_index==self.ox and abs(q.x)>self.at(q.y)[0]*.505:f.material_index=self.porcelain
   if f.material_index==34 and abs(q.x)>13:f.material_index=25
   if abs(q.x)>18.9 and q.z<4 and q.y<52 and f.material_index in (0,8,16,17,24,25,34):f.material_index=self.titan
   if q.y>63 and q.z>3. and f.material_index==self.lip and q.x<0:f.material_index=self.titan
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   x,y,z=v.co
   t=max(0.,min(1.,(y-42.)/33.))
   v.co.y-=t*(.87*z+1.31)
 def shoulder(self):
  P=self.panel
  for d in (-1,1):
   # Recessed interface at the cargo bulkhead, with a separate maintenance cover.
   def axis(u,v,h):
    return (d*(43.31-(v-54.02)*.17/6.72+h),v,-d*u+.26)
   P(.0,57.51,-.219,10.37,3.02,.352,9,.83,.089,25,axis=axis)
   for u,hw,m in [(-6.18,3.76,self.titan),(1.11,3.33,self.lip),(7.11,2.34,self.titan)]:
    P(u,57.51,.103,hw,2.72,.195,m,.67,.059,25,axis=axis)
   for k in (-1,1):
    P(k*5.,57.49,.262,.323,1.96,.137,3,.16,.038,9,axis=axis)
   # Matte outer flange joining the old rail above and below the inset.
   for k in (-1,1):
    self.spine([(y,x*d,z*k,r,h) for y,x,z,r,h in [(46.9,36.12,12.14,3.63,1.75),(53.29,38.61,12.41,4.64,2.14),(60.8,38.13,12.78,4.62,2.11),(69.,36.64,12.46,4.49,1.92),(77.49,34.26,11.13,4.05,1.62),(83.,30.21,9.47,3.71,1.49)]],self.titan,.54,9)
   # Scale the previously simple hatch into two fitted leaves.
   def cheek(u,v,h):return (d*(42.53-(v-65)*2.96/12.52+h),v,-d*u)
   for k in (-1,1):
    P(k*4.49+.48,69.21,.57,2.89,1.778,.102,25,.431,.032,9,axis=cheek)
    P(k*4.49+.48,69.21,.642,2.64,1.51,.092,self.titan,.39,.028,9,axis=cheek)
   for v in (66.92,72.85):
    for u in (-7.33,8.51):P(u,v,.455,.32,.28,.138,9,.161,.033,25,axis=cheek)
  # Soften the leading crease, allow the lower lip to project past the door.
  inv=self.ax.inverted()
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   q=inv@v.co
   q.y-=max(0,min(1,(q.y-91)/13))*(.396*q.z+.078*abs(q.x))
   v.co=self.ax@q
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
class GFore(Fold):
 def __init__(self,i):
  super().__init__(i);self.i=i;self.n=i+1;self.v=G_GROUP.index(i);self.zone=0
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('舰首'+suffix)))
 def trim(self):
  drop=[]
  if self.i>=19:drop=[v for v in self.bm.verts if self.zone in v[self.layer]]
  else:
   for vv,lo,hi in gparts(self):
    r=max(abs(lo[0]),abs(hi[0]))
    old=self.zone not in vv[0][self.layer]
    canopy=lo[1]>16.7 and hi[1]<=90.1 and hi[1]>30 and hi[2]>17.5 and lo[2]>10.8 and r<17.6
    rail=not old and lo[1]>32 and hi[1]<69 and lo[2]>10 and r>25 and len(vv)==40
    if (old and canopy) or rail:drop.extend(vv)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  self.zone=self.o.vertex_groups.new(name='精修 · 前舱上层' if self.i<19 else '精修 · 前部船壳').index if self.i<19 else 0
  print('Replaced',self.n,len(drop),flush=True)
 def cargo(self):
  v=self.v;P=self.panel
  yc=[48.1,49.92,50.81,48.94][v];W=[23.31,22.78,22.02,24.9][v]
  H=[26.51,26.93,27.45,25.73][v]
  # A single transverse bridge. Shoulder surfaces blend the cargo coaming into the foredeck.
  floor=[(26.3,11.2,13.09),(32.61,17.45,17.76),(yc-10.34,W+.46,20.16),(yc-5,W+3.1,21.17),(yc+9.3,W+3.51,21.57),(yc+13.2,W+2.41,21.15),(70.,21.78,19.18),(76.,17.13,16.4)]
  rows=[]
  for y,w,t in floor:
   half=[(0,t),(.65*w,t),(.89*w,t-1.41),(w,t-4.01),(.913*w,10.47),(0,9.21)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[-2:0:-1]])
  self.skin(rows,[self.titan,self.titan,self.lip,25,9,9,25,self.lip,self.titan,self.titan])
  # Octagonal horizontal courses with a recessed wraparound glazed clerestory.
  def course(dx,dy,cy,corner,z):
   return [(x,y+cy,z) for x,y in [(dx,-dy+corner),(dx,dy-corner),(dx-corner,dy),(-dx+corner,dy),(-dx,dy-corner),(-dx,-dy+corner),(-dx+corner,-dy),(dx-corner,-dy)]]
  courses=[(W+1.3,16.74,yc,6.63,15.11,9),(W+1,16.12,yc,6.51,19.1,25),(W-.71,14.88,yc,6.14,H-5.02,self.titan),(W-2.04,13.01,yc,5.68,H-4.47,self.lip),(W-2.39,12.7,yc,5.48,H-4.19,9),(W-2.92,12.19,yc,5.25,H-4.07,34),(W-3.15,11.92,yc,5.1,H-2.52,27),(W-2.47,12.41,yc,5.2,H-2.28,25),(W-2.46,12.45,yc,5.31,H-1.96,9),(W-4.67,10.45,yc-.41,4.24,H-.23,self.titan),(W-5.18,10.04,yc-.39,4.13,H,self.lip)]
  for j,(x,y,cy,r,z,slot) in enumerate(courses):
   now=[self.vertex(a) for a in course(x,y,cy,r,z)]
   if j==0:self.face(now[::-1],25)
   else:
    for k in range(8):self.face((prev[k-1],prev[k],now[k],now[k-1]),slot)
   prev=now
  self.face(now,self.titan)
  for d in (-1,1):
   # Lights are behind the upper lip and interrupted by solid frame sections.
   for j in range(5):
    t=yc-5.67+2.53*j
    self.spine([(u,d*(W-2.99),H-3.27,.153,.282) for u in (t,t+1.81)],28 if j!=v else 3,.27)
   for j in range(5):
    P(d*(1.47+2.29*j),yc+12.06,H-3.62,.806,.19,.602,28 if j!=3 else 3,.091,.064)
  P(0,yc-.23,H-.198,W-6.11,8.95,.314,9,3.76,.075,25)
  P(0,yc-.23,H+.061,W-6.48,8.61,.214,self.lip,3.51,.069,9)
  P(0,yc-4.71,H+.238,W-7.24,1.03,.106,self.ox,.43,.038,9)
  P(-2+v,yc+1.47,H+.237,7.61,3.82,.194,25,1.13,.046,9)
  P(-2+v,yc+1.47,H+.389,7.32,3.59,.16,self.titan,1.02,.041,9)
  for d in (-1,1):
   P(d*(W-9.61),yc+1.93,H+.22,.74,3.47,.21,9,.42,.063,25)
  self.finish()
 def watch(self):
  # Low forebody with its widest section set under the ring and a swept planform.
  variant=self.i==20
  self.tip=t=68.8 if variant else 69.72
  self.width=fw=7.84 if variant else 6.97
  self.fore=stations=[(6.81,12.76,6.74),(18.73,18.09,8.88),(29.27,21.41,10.13),(37.4,21.72,10.49),(43.74,20.61,10.03),(50.71,18.26,8.46),(56.27,16.02,7.11),(61.62,13.04,5.53),(t-2.24,fw+2.38,3.69),(t-.66,fw+.81,3.19),(t,fw,2.81)]
  if variant:
   self.fore=[(y,w*(1.0 if y>61 else .946),z*.959) for y,w,z in stations]
  self.shell_watch();self.watch_detail();self.finish()
 def at(self,y):
  a,b=next(((a,b) for a,b in zip(self.fore,self.fore[1:]) if y<=b[0]),self.fore[-2:])
  c=(y-a[0])/(b[0]-a[0]);return [u+c*(v-u) for u,v in zip(a[1:],b[1:])]
 def shell_watch(self):
  self.keys=[(0,1),(.448,1),(.512,.979),(.793,.743),(.962,.392),(.993,.321),(1,.096),(.974,-.006),(.948,-.065),(.948,-.298),(.993,-.369),(.914,-.613),(.591,-.934),(.415,-.987),(0,-1)]
  for j,(y,w,z) in enumerate(self.fore):
   half=[(x*w,y,k*z) for x,k in self.keys]
   now=[self.vertex(a) for a in half+[(-x,t,h) for x,t,h in half[-2:0:-1]]]
   if j==0:self.face(now[::-1],25)
   else:
    m=[self.titan,self.lip,self.porcelain,self.titan,self.lip,8,9,25,34,9,self.titan,25,9,25]
    if j==6:m[2:5]=[self.ox]*3
    if j in (9,10):m[0:4]=[self.lip,8,self.titan,25]
    for k,slot in enumerate(m+m[::-1]):
     h=(k+1)%28
     self.face((prev[k],prev[h],now[h],now[k]),slot)
   prev=now
  self.face(now,25)
 def skinpanel(self,d,l,r,a,b,ma,H=.17):
  def pt(f,y,h):
   w,z=self.at(y)
   p,q=next((p,q) for p,q in zip(self.keys,self.keys[1:]) if p[0]<=f<=q[0])
   return (w*d*f,y,z*(p[1]+(q[1]-p[1])*(f-p[0])/(q[0]-p[0]))+h)
  rows=[]
  for y in sorted([a,a+.14,b-.14,b]+[y for y,w,z in self.fore if a+.18<y<b-.18]):
   edge=y in (a,b);k=.014 if edge else 0.
   row=[pt(l+k,y,H-.046*edge),pt(r-k,y,H-.046*edge),pt(r,y,-.091),pt(l,y,-.091)]
   rows.append(row if d==1 else row[::-1])
  self.shell(rows,ma,9)
 def watch_detail(self):
  P=self.panel;t=self.tip
  for d in (-1,1):
   self.skinpanel(d,.012,.428,36.22,49.87,self.titan)
   self.skinpanel(d,.012,.428,50.02,58.22,self.lip)
   self.skinpanel(d,.012,.428,58.39,t-3.04,self.titan)
   self.skinpanel(d,.543,.763,39.42,50.21,8)
   self.skinpanel(d,.542,.766,56.58,t-3.29,self.porcelain)
   self.skinpanel(d,.114,.321,52.61,57.02,25,.294)
   for j in range(5):
    a=41.45+j*2.83
    self.spine([(y,d*(self.at(y)[0]*.948+.066),-.152*self.at(y)[1],.134,.215) for y in [a,a+1.44]],28 if j!=1 else 3,.45)
  def face(x,z,h):return (x,t+h,-z)
  P(0,.23,-.379,self.width*.76,.967,.513,9,.453,.079,25,axis=face)
  P(0,.23,.072,self.width*.68,.583,.123,34,.32,.036,9,axis=face)
  # Consistent rake for every layer of the front edge.
  for v in self.bm.verts:
   if self.zone in v[self.layer]:
    x,y,z=v.co;v.co.y-=min(1.,max(0.,(y-40.)/24.))*(.93*z+.86)
 def build(self):
  self.trim()
  if self.i<19:self.cargo()
  else:self.watch()
class CargoLoft(GFore):
 def trim(self):
  self.zone=1
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
 def cargo(self):
  v=self.v;P=self.panel
  yc=[48.1,49.92,50.81,48.94][v];W=[23.31,23.64,21.71,24.9][v]
  H=[25.98,26.24,26.61,26.32][v]
  # A single transverse bridge. Shoulder surfaces blend the cargo coaming into the foredeck.
  floor=[(19.8,16.5,13.04),(24.9,21.64,16.94),(32.61,22.76,19.42),(yc-10.34,W+.46,20.16),(yc-5,W+4.68,20.78),(yc+9.3,W+5.33,20.95),(yc+13.2,W+3.66,20.48),(70.,21.78,19.07),(76.,17.13,16.14)]
  rows=[]
  for y,w,t in floor:
   half=[(0,t),(.65*w,t),(.89*w,t-1.41),(w,t-4.01),(.913*w,10.47),(0,9.21)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[-2:0:-1]])
  self.skin(rows,[self.titan,self.titan,8,25,9,9,25,8,self.titan,self.titan])
  # Forward service deck closes the opening towards the cargo bay.
  self.spine([(12,0,12.5,14.38,1.75),(19.65,0,14.1,20.15,2.36),(27.3,0,15.56,22.6,2.84),(35.4,0,16.,22.96,3.51),(41.3,0,15.08,19.23,2.54)],25,.56,9)
  for d in (-1,1):
   rows=[]
   for y,r,top,f in [(23.3,24.4,15.83,13.),(31.,27.4,18.24,15.),(yc-6,31.33,19.5,16.71),(yc+7.4,32.11,19.43,16.8),(67.21,29.6,18.16,15.47),(72.,23.3,16.92,14.71)]:
    row=[(d*x,y,z) for x,z in [(f,top),(r-4.61,top-.45),(r-.5,top-3.53),(r,top-4.38),(r-1.,11.47),(f,11.31)]]
    rows.append(row if d>0 else row[::-1])
   self.skin(rows,[self.titan,8,self.lip,25,25,25] if d>0 else [25,25,self.lip,8,self.titan,25])

  # Octagonal horizontal courses with a recessed wraparound glazed clerestory.
  def course(dx,dy,cy,corner,z):
   return [(x,y+cy,z) for x,y in [(dx,-dy+corner),(dx,dy-corner),(dx-corner,dy),(-dx+corner,dy),(-dx,dy-corner),(-dx,-dy+corner),(-dx+corner,-dy),(dx-corner,-dy)]]
  courses=[(W+3.13,18.94,yc,6.63,15.11,9),(W+2.78,17.92,yc,6.51,19.1,25),(W+.35,15.61,yc,6.14,H-5.02,self.titan),(W-1.63,13.43,yc,5.68,H-4.47,self.lip),(W-2.39,12.7,yc,5.48,H-4.19,9),(W-2.92,12.19,yc,5.25,H-4.07,34),(W-3.15,11.92,yc,5.1,H-2.52,27),(W-2.29,12.71,yc,5.2,H-2.28,25),(W-2.28,12.72,yc,5.31,H-1.96,9),(W-4.67,10.45,yc-.41,4.24,H-.23,self.titan),(W-5.18,10.04,yc-.39,4.13,H,self.lip)]
  for j,(x,y,cy,r,z,slot) in enumerate(courses):
   now=[self.vertex(a) for a in course(x,y,cy,r,z)]
   if j==0:self.face(now[::-1],25)
   else:
    for k in range(8):self.face((prev[k-1],prev[k],now[k],now[k-1]),slot)
   prev=now
  self.face(now,self.titan)
  for d in (-1,1):
   # Lights are behind the upper lip and interrupted by solid frame sections.
   for j in range(5):
    t=yc-5.67+2.53*j
    self.spine([(u,d*(W-2.99),H-3.27,.153,.282) for u in (t,t+1.81)],28 if j!=v else 3,.27)
   for j in range(5):
    P(d*(1.47+2.29*j),yc+12.06,H-3.62,.806,.19,.602,28 if j!=3 else 3,.091,.064)
  P(0,yc-.23,H-.198,W-6.11,8.95,.314,9,3.76,.075,25)
  P(0,yc-.23,H+.061,W-6.48,8.61,.214,self.lip,3.51,.069,9)
  # A flush maintenance door shares the roof plane with a small registration patch.
  J=[-2.8,1.24,0.,3.3][v]
  P(J,yc+1.09,H+.23,7.98,5.19,.141,25,1.69,.042,9)
  P(J,yc+1.09,H+.34,7.62,4.89,.102,self.titan,1.63,.028,9)
  P(0,yc-5.91,H+.233,W-8.7,.95,.099,self.ox,.38,.029,9)
  for d in (-1,1):
   P(J+d*5.94,yc+4.67,H+.411,.82,.188,.108,9,.11,.031,25)
   P(d*(W-8.71),yc+.56,H+.211,.55,3.83,.143,25,.32,.051,9)
  # A sunken, two-piece threshold at the foot of the bridge.
  def apron(x,y,h):return (x,y,19.42-(y-68)*5.64/21.12+h)
  for d in (-1,1):
   P(d*8.31,72.47,.192,7.81,3.61,.199,25,.77,.06,9,axis=apron)
   P(d*8.31,72.47,.34,7.47,3.21,.139,self.titan,.61,.041,9,axis=apron)
   for j in (-1,1):
    P(d*(8.31+j*5.58),74.52,.428,.53,.27,.097,21,.161,.022,9,axis=apron)
  self.finish()

def match_livery(p):
 # Reuse the ship's actual hull material slots, never copy over the paints of another class.
 inv=p.ax.inverted()
 for f in p.bm.faces:
  if not f.verts[0][p.layer].keys():continue
  m=f.material_index;x,y,z=inv@f.calc_center_median()
  if p.i>=19:
   if m==50:m=9 if z<2 else 24
   elif m==51:m=45
   elif m==52:m=45 if y>50 else 48
   elif m==53:m=32
   elif m==8 and y>32:m=45
   elif m==25 and y>31:m=48
  else:
   if m==50:m=8 if z>11.5 else 25
   elif m==51:m=44 if z>18.2 else 24
   elif m==52:m=17
   elif m==53:m=16
   elif m==25 and z>21.25:m=9
  f.material_index=m
def ring_seat(i):
 p=GFore(i);P=p.panel
 # Same profile as the adjacent keel, extending under the ring. Preserve the ring's own mesh.
 for d in (-1,1):
  rows=[]
  for y,x,b,a,h,z in [(-17.34,16.83,9.41,7.12,5.41,-4.2),(-7.98,19.42,9.55,8.13,6.41,-5.89),(6.2,20.93,10.73,8.14,7.51,-6.94),(22.16,22.16,11.35,8.87,9.12,-7.11),(32.05,22.91,11.61,10.16,10.04,-7.21),(39.21,22.43,10.39,9.51,9.63,-6.81),(46.62,20.9,8.23,8.06,7.66,-4.58),(53.3,16.72,6.31,6.61,4.14,-3.5)]:
   q=[(a,b),(x*.75,h),(x-.86,h-2.78),(x,h-4.04),(x,z+2.69),(x-1.36,z+1.22),(a,z)]
   row=[(d*u,y,v) for u,v in q]
   rows.append(row if d>0 else row[::-1])
  m=[9,45,48,24,9,25,9]
  p.skin(rows,m if d>0 else m[:-1][::-1]+m[-1:])
  # Swept buttresses with a broad bearing surface under the ring.
  rows=[]
  for y,u,w,z,b in [(13.0,9,6,10.42,4.8),(22.1,10,7.4,14.19,5.11),(33.5,11.39,7.8,19.32,5.66),(38.91,11.82,7.07,22.68,6.17),(43.24,12.03,6.45,22.86,7.8),(45.01,11.98,6.11,21.84,7.93),(49.83,11.42,5.17,13.75,6.9),(53.13,10.51,3.76,8.62,5.86)]:
   q=[(u-w,z-.69),(u-w+.96,z),(u+w*.56,z),(u+w,z-1.23),(u+w+.98,b+1.23),(u+w,b),(u-w-.49,b)]
   row=[(d*x,y,v) for x,v in q]
   rows.append(row if d>0 else row[::-1])
  m=[25,9,45,24,9,25,25]
  p.skin(rows,m if d>0 else m[:-1][::-1]+m[-1:])
  def side(a,t,h):
   return (d*(22.91-(t-32.05)*.48/7.16+h),t,-d*a+.41)
  P(0,35.56,-.24,3.48,3.02,.351,9,.73,.08,25,axis=side)
  P(0,35.56,.088,3.17,2.71,.156,48,.58,.05,9,axis=side)
  for j in range(2):
   P(-d*1.58,34.38+j*2.16,.196,.192,.64,.117,28,.098,.033,axis=side)
  # Two subdued indicators at the forward rim.
  def prow(x,z,h):
   return (x,p.tip-.86+.93*z+h,-z)
  p.tip=68.8 if i==20 else 69.72
  P(d*3.13,.23,.166,.83,.129,.102,21,.111,.022,9,axis=prow)
 match_livery(p)
 p.finish()
def tanker_deck(i):
 p=GFore(i);p.zone=1
 # Taper the tank-side apron and replace the hot angular glints with the parent trim.
 inv=p.ax.inverted()
 for v in p.bm.verts:
  if 1 not in v[p.layer]:continue
  q=inv@v.co
  if q.z<21 and abs(q.x)>18 and q.y>35:
   q.x*=1-.045*max(0,min(1,(abs(q.x)-18)/10))
   v.co=p.ax@q
 match_livery(p);p.finish()
def run_set():
 shots=json.loads(Path('DC-portraits/shots.json').read_text(encoding='utf8'))
 for tag in ('GD','GE'):
  src=Path('pass_'+tag+'.py')
  for _ in range(1800):
   if src.exists():
    code=src.read_text(encoding='utf8')
    if code.strip().endswith('# end '+tag):break
   time.sleep(.5)
  else:raise TimeoutError(str(src))
  print('BEGIN',tag,flush=True)
  exec(compile(code,str(src),'exec'),globals())
  stepsave(tag)
  assert 2<=len(picks)<=3
  s.render.use_motion_blur=False
  cam=b.data.cameras.new('Studio');ob=objects.new('Studio',cam);s.collection.objects.link(ob);s.camera=ob
  cam.clip_start=100;cam.clip_end=1.5e8;cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
  cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
  for n in picks:
   rear=n>100
   if rear:n-=100
   info=shots[n-1];assert info['object']==vessels[n-1].name
   for v in vessels:v.visible_camera=(v==vessels[n-1])
   ob.location=info['position'];ob.rotation_quaternion=info['rotation'];cam.lens=info['lens']
   if rear:
    vec=Vector((153,-193,147));target=Vector((0,-41,7))
    ob.location=vessels[n-1].matrix_world.translation+vec*S
    ob.rotation_quaternion=(target-vec).to_track_quat('-Z','Y');cam.lens=65
   if n==21:
    vec=Vector((203,165,71));target=Vector((0,5,12))
    ob.location=vessels[n-1].matrix_world.translation+vec*S
    ob.rotation_quaternion=(target-vec).to_track_quat('-Z','Y');cam.lens=51
   if n==18:cam.lens=55.513
   if n==20:cam.lens=54.46
   s.frame_set(820)
   out=tag+('-Aft' if rear else '-')+info['id']+'.png'
   import numpy as np
   ship=vessels[n-1];v=ship.data.vertices;pts=np.empty(len(v)*3,np.float32);v.foreach_get('co',pts)
   local=(pts.reshape((-1,3))@np.array(ship.matrix_world.to_3x3()).T+np.array(ship.matrix_world.translation)-np.array(ob.location))@np.array(ob.rotation_quaternion.to_matrix())
   extent=np.max(np.abs(local[:,:2]/local[:,2:]*cam.lens/np.array([36.,20.25])),axis=0)
   if not rear:assert max(extent)<.494
   Path(out[:-4]+'.json').write_text(json.dumps(dict(id=info['id'],lens=cam.lens,position=list(ob.location),rotation=list(ob.rotation_quaternion),file=out,object=ship.name,frame=820),indent=2))
   print('FRAMING',out,round(cam.lens,3),extent,flush=True)
   if not Path(out).exists():
    s.render.filepath=os.path.abspath(out)
    b.ops.render.render(write_still=True)
  for v in vessels:v.visible_camera=True
  s.render.use_motion_blur=True;standard()
  objects.remove(ob,do_unlink=True);b.data.cameras.remove(cam)
  print('FINISHED',tag,flush=True)
run_set()
