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
# HJ. Inner sectors share a pivot, but never touch each other or the main ring.
INNER_PERIODS=(22.0,26.0)
def receiver_light(ship,outer,number,k):
 name=('右舷','舰背','左舷','舰腹')[k]
 mat=b.data.materials.new('%02d · %s感应窗'%(number,name));mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 emit=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
 emit.location=(80,0);out.location=(350,0);emit.inputs[0].default_value=(.018,.31,1.,1)
 nt.links.new(emit.outputs[0],out.inputs[0])
 driver=emit.inputs[1].driver_add('default_value').driver
 phase=outer.data.materials[-3].node_tree
 value=next(v for v in phase.nodes if v.type=='VALUE')
 for varid,obj,field,typ in [('spin',outer,'rotation_euler[1]','OBJECT'),('scan',outer.data.materials[-3],'node_tree.'+value.outputs[0].path_from_id('default_value'),'MATERIAL')]:
  v=driver.variables.new();v.name=varid;v.type='SINGLE_PROP'
  src=v.targets[0];src.id_type=typ;src.id=obj;src.data_path=field
 # Local azimuth in the rotating shell equals fixed azimuth plus Y spin.
 driver.expression='0.36+7.6*((1+cos(3*spin+6.28318530718*(scan+%.5f-0.48)))*0.5)**8'%(k*.75)
 ship.data.materials.append(mat);return len(ship.data.materials)-1

class ReceiverDeck(Panels):
 def add(self,outer,number,k):
  self.zone=0;side=k%2==0
  channel=receiver_light(self.o,outer,number,k)
  alpha=k*pi/2
  xdir,zdir=cos(alpha),sin(alpha)
  base=37.3 if side else (22.7 if k==1 else 15.42)
  H=10.31 if side else (12.30 if k==1 else 15.68)
  cy=outer.location.y-zdir*(base+H)*math.tan(radians(14))
  w=7.18 if side else (12.38 if k==1 else 13.64);L=7.46 if side else 12.3
  def local(x,y,h):
   return (zdir*x+xdir*(base+h),cy+y,zdir*(base+h)-xdir*x)
  def block(x,y,h,ww,ll,depth,m,c=.46,e=.115,trim=9):
   self.panel(x,y,h,ww,ll,depth,m,c,e,trim,axis=local)
  def taper(layers,slot):
   rows=[]
   for a,bw,bl,rake in layers:
    X=w*bw;Y=L*bl;c=min(X,Y)*.314
    rows.append([local(u,v+rake,a) for u,v in [(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c),(-X+c,-Y),(X-c,-Y)]])
   self.shell(rows,slot,9)
  taper([(-2,1.06,1.16,0),(.49,1.12,1.19,0),(.35*H,1.08,1.12,0),(.76*H,.77,.76,-.25),(.83*H,.725,.73,-.25)],48 if side else 50)
  taper([(.65*H,.73,.71,0),(.79*H,.79,.77,0),(.90*H,.73,.72,0),(.93*H,.708,.70,0)],47)
  block(0,0,H*.915,w*.65,L*.64,H*.092,9,.78,.13,51)
  block(0,0,H*.989,w*.536,L*.55,.44,27,.49,.11)
  for j in (-1,0,1):
   block(0,j*L*.332,H*.989+.34,w*(.392 if j else .5),L*.079,.27,channel,.26,.057,47)
  # The forward and after faces carry a narrow repeater of the outward-facing lens.
  for d in (-1,1):
   # A local plate following the actual inclined wall.
   def slope(u,v,h):return local(-d*u,d*(L*(1.12-.36*(v/H-.35)/.41)+h)-.25*(v/H-.35)/.41,v)
   self.panel(0,.55*H,-.48,w*.665,.185*H,.75,9,.51,.109,47,axis=slope)
   self.panel(0,.56*H,.19,w*.53,.088*H,.27,27,.24,.052,9,axis=slope)
   for j in (-1,0,1):
    self.panel(w*.329*j,.56*H,.39,w*.142,.046*H,.18,channel,.143,.047,9,axis=slope)
   block(d*w*.62,0,.90*H,w*.063,L*.561,.112*H,53 if k==1 else 50,.22,.074,9)
  if not side:
   for d in (-1,1):
    block(d*w*.88,-1,.21*H,1.14,L*.84,.313*H,47,.53,.13)
    for j in (-1,1):block(d*w*.88,j*L*.61,.50*H,.78,1.36,.51,51,.25,.1)

class Sectors(Panels):
 def arc(self,angle,span,ri,ro,zlo,zhi,mat,bv=.23,end=.026,trim=9):
  # Variable section closed extrusion, in the local XZ plane.
  steps=max(3,math.ceil(span*91));end=min(span*.19,end)
  bevel=min((ro-ri)*.29,(zhi-zlo)*.32,bv)
  tt=[0.,end*.29,end]+[end+(span-2*end)*i/steps for i in range(1,steps)]+[span-end,span-end*.29,span]
  rows=[]
  for t in tt:
   a=angle-span*.5+t
   u=max(0,1-min(t,span-t)/end)
   cut=u*min(1.55,(ro-ri)*.19,end*52);v=u*min(.78,(zhi-zlo)*.17)
   r0=ri+cut;r1=ro-cut;h0=zlo+v;h1=zhi-v
   pts=[(r0,h0+bevel),(r0+bevel,h0),(r1-bevel,h0),(r1,h0+bevel),(r1,h1-bevel),(r1-bevel,h1),(r0+bevel,h1),(r0,h1-bevel)]
   rows.append([(r*cos(a),h,r*sin(a)) for r,h in pts])
  self.shell(rows,mat,trim)
 def build(self,ship,outer,n):
  obj=self.o;mesh=obj.data
  obj.parent=ship;obj.location=outer.location;obj.rotation_mode='YXZ';obj.rotation_euler.x=outer.rotation_euler.x
  obj['旋转周期秒']=INNER_PERIODS[n-20];obj['原始相位']=.298 if n==20 else -.175
  obj['独立弧段']=8
  drv=obj.driver_add('rotation_euler',1).driver
  for key,prop in [('period','旋转周期秒'),('phase','原始相位')]:
   var=drv.variables.new();var.name=key;var.type='SINGLE_PROP';var.targets[0].id=obj;var.targets[0].data_path='["'+prop+'"]'
  drv.expression='phase-(frame-820)*6.283185307179586/(60*period)'
  for mat in outer.data.materials:mesh.materials.append(mat)
  ice=len(mesh.materials)-2
  for j in range(8):
   # Paired heavy and light sectors have different sweep, inset and longitudinal offset.
   heavy=(j+n)%2==0
   a=j*tau/8;span=radians((38.5 if heavy else 33.0)+[.3,1.2,-1.25,0][j%4])
   ri=53.46 if heavy else 54.62;ro=67.32 if heavy else 66.91
   y=(4.12 if heavy else -.89)+(.53 if n==21 else 0)
   h=4.35 if heavy else 3.54
   A=self.arc
   A(a,span,ri,ro,y-h,y+h,48 if heavy else 47,.83,.044)
   A(a+.009,span-.049,ri-.38,ri+1.45,y-h*.71,y+h*.68,50,.28,.016)
   A(a,span-.061,ro-.59,ro+.24,y-h*.55,y+h*.57,9,.19,.015)
   # Recessed radial channel, metal bezels and a narrow live strip on both faces.
   for d in (1,-1):
    def cap(t,s,r0,r1,z0,z1,m,b=.12,e=.014):
     lo,hi=sorted((y+d*(h+z0),y+d*(h+z1)))
     A(a+t,s,r0,r1,lo,hi,m,b,e)
    cap(.0,span-.056,ri+1.18,ro-1.11,-.48,.49,9,.22,.021)
    cap(.0,span-.083,ri+1.63,ri+2.06,.33,.63,51,.083,.009)
    cap(.006,span-.104,ri+2.46,ri+3.22,.38,.68,ice,.065,.008)
    start=-span/2+.044;end=span/2-.044
    widths=([.19,.495,.315] if heavy else [.43,.39,.18])
    if j in (2,3,5):widths=widths[::-1]
    for which,fraction in enumerate(widths):
     width=fraction*(span-.088);centre=start+width/2
     finish=50 if which==1 else (47 if (which+j)%3 else 45)
     cap(centre,width-.007,ri+3.81,ro-1.57,.33,1.12,finish,.18,.013)
     if which==1:
      cap(centre,width-.031,ri+4.63,ro-2.36,1.04,1.28,9,.074,.008)
      cap(centre+.006,width-.057,ri+4.99,ro-2.8,1.18,1.44,48,.07,.008)
      for r in (ri+5.38,ro-3.26):
       cap(centre,width-.069,r,r+.25,1.38,1.54,47,.046,.004)
     if fraction<.26:
      cap(centre,.032,ri+4.02,ro-1.95,1.01,1.36,53 if j not in (1,6) else 3,.09,.006)
      cap(centre+.024,.008,ri+4.1,ro-2.02,1.01,1.32,52,.064,.002)
     if fraction>.27 and which!=1:
      for q in range(3 if heavy else 2):
       cap(centre-.025+q*.024,.013,ri+4.86,ro-2.87,1.019,1.33,9,.077,.003)
     start+=width
   for d in (-1,1):
    A(a+d*(span*.5-.016),.048,ri+2.42,ro-2.21,y-h*.69,y+h*.69,9,.31,.007)
    A(a+d*(span*.5+.001),.021,ri+3.2,ro-3.14,y-h*.49,y+h*.49,47,.21,.006)
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces))
  self.finish()
for ship_number in (20,21):
 outboard=objects['Radar.%02d'%ship_number];hull=outboard.parent
 piece=objects.new('Array.%02d'%ship_number,b.data.meshes.new('分段悬浮阵列 %02d'%ship_number))
 hull.users_collection[0].objects.link(piece)
 Sectors(piece).build(hull,outboard,ship_number)
 socket=ReceiverDeck(hull)
 for k in range(4):socket.add(outboard,ship_number,k)
 bmesh.ops.recalc_face_normals(socket.bm,faces=[f for f in socket.bm.faces if f.material_index>=len(hull.data.materials)-4])
 socket.finish()
s.frame_set(820)
s['修订说明']='三体舰队 · 双层反向悬浮环阵与四方感应基座。'
stepsave("HJsync")
