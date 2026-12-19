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
picks=[20,21,120]
# HM. Inner sectors share a pivot, but never touch each other or the main ring.
INNER_PERIODS=(22.0,26.0)
def receiver_light(ship,outer,number,k):
 name=('右舷','舰背','左舷','舰腹')[k]
 mat=b.data.materials.new('%02d · %s感应窗'%(number,name));mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 emit=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
 emit.location=(80,0);out.location=(350,0);emit.inputs[0].default_value=(.007,.121,.417,1)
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

# Keep the scanned primary ring, moving lights, markings and all other ships intact.
def finish_coat(ob,slot,label,tint,metal,rough,mix,glow=1.,brushed=False):
 old=ob.data.materials[slot];m=old.copy();m.name=label+' · %02d'%slot
 ob.data.materials[slot]=m
 q=bs(m);nt=m.node_tree;wire=nt.links.new
 def node(kind,x,y):
  nd=nt.nodes.new('ShaderNode'+kind);nd.location=(x,y);return nd
 def feed(source,sock):
  if isinstance(source,(float,int,tuple)):sock.default_value=source
  else:wire(source,sock)
 def setval(name,x):
  for l in list(q[name].links):nt.links.remove(l)
  q[name].default_value=x
 def oldinput(n):
  return q[n].links[0].from_socket if q[n].is_linked else q[n].default_value
 oldcol=oldinput('Base Color')
 # Mul preserves panel masks, grime, paint boundaries and pre-existing hue shifts.
 col=node('MixRGB',-440,-940);col.blend_type='MULTIPLY';col.inputs[0].default_value=1
 feed(oldcol,col.inputs[1]);col.inputs[2].default_value=(*tint,1.)
 current=col.outputs[0]
 if brushed:
  coord=node('TexCoord',-1330,-1280);scale=node('VectorMath',-1100,-1280);scale.operation='MULTIPLY'
  wire(coord.outputs['Object'],scale.inputs[0]);scale.inputs[1].default_value=(.52,4.2,3.7)
  noise=node('TexNoise',-850,-1280);noise.inputs['Scale'].default_value=1.68;noise.inputs['Detail'].default_value=2.55
  wire(scale.outputs[0],noise.inputs[0])
  t=node('ValToRGB',-595,-1260);wire(noise.outputs['Fac'],t.inputs[0])
  t.color_ramp.elements[0].color=(.61,.68,.72,1)
  t.color_ramp.elements[1].color=(1.21,1.23,1.26,1)
  grain=node('MixRGB',-175,-1220);grain.blend_type='MULTIPLY';grain.inputs[0].default_value=.63
  wire(current,grain.inputs[1]);wire(t.outputs[0],grain.inputs[2]);current=grain.outputs[0]
 wire(current,q['Base Color'])
 setval('Metallic',metal)
 r=oldinput('Roughness')
 if isinstance(r,float):setval('Roughness',rough)
 else:
  mp=node('MapRange',-130,-900)
  mp.inputs[1].default_value=.135;mp.inputs[2].default_value=.73
  mp.inputs[3].default_value=rough-.093;mp.inputs[4].default_value=rough+.131
  wire(r,mp.inputs[0]);wire(mp.outputs[0],q['Roughness'])
 setval('Specular IOR Level',mix)
 if brushed:
  setval(next(inp.name for inp in q if inp.name.startswith('Anisotrop') and inp.type=='VALUE' and 'Rotation' not in inp.name),.24)
 if glow<1.:setval('Emission Strength',q['Emission Strength'].default_value*glow)
def finishes(hull,array,n):
 # Matte graphite lacquer on broad panels. Keep a lighter alloy edge in shadow.
 for slot,tint,metal,rough,spec,glow in [
  (9,(.63,.68,.737),.37,.49,.246,.60),
  (24,(.246,.295,.354),.41,.468,.243,.395),
  (25,(.281,.328,.386),.38,.47,.255,.43),
  (45,(.246,.296,.356),.42,.437,.251,.49),
  (47,(.392,.439,.508),.56,.39,.29,.49),
  (48,(.415,.456,.517),.446,.465,.26,.48),
  (50,(.374,.434,.504),.53,.422,.263,.45),
  (51,(.679,.73,.781),.647,.356,.318,.62)]:
  finish_coat(hull,slot,'%02d 石墨灰舰壳'%n,tint,metal,rough,spec,glow)
 # Blue-grey brushed alloy and desaturated, champagne-coloured key strips.
 for slot,tint,metal,rough,spec,glow in [
  (9,(.42,.63,.89),.565,.378,.361,.36),
  (45,(.456,.831,1.31),.606,.347,.373,.38),
  (47,(.413,.783,1.19),.603,.355,.39,.46),
  (48,(.331,.648,1.02),.527,.391,.34,.5),
  (50,(.505,.897,1.26),.598,.361,.386,.46),
  (51,(.9,1.04,1.135),.722,.28,.412,.61),
  (53,(1.02,2.54,2.08),.57,.364,.324,.39)]:
  finish_coat(array,slot,'%02d 冷灰拉丝阵列'%n,tint,metal,rough,spec,glow,slot!=53)
def optic_slot(ship,n):
 m=b.data.materials.new('%02d · 感应窗光学玻璃'%n)
 m.use_nodes=True;nt=m.node_tree;q=bs(m)
 q['Base Color'].default_value=(.70,.915,.987,1)
 q['Metallic'].default_value=0.;q['Roughness'].default_value=.067
 q['Transmission Weight'].default_value=1.
 q['IOR'].default_value=1.49
 q['Coat Weight'].default_value=.18
 q['Coat Roughness'].default_value=.043
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-610,-230)
 noise.inputs['Scale'].default_value=5.8;noise.inputs['Detail'].default_value=2.3
 uv=nt.nodes.new('ShaderNodeTexCoord');uv.location=(-835,-230)
 nt.links.new(uv.outputs['Object'],noise.inputs['Vector'])
 rr=nt.nodes.new('ShaderNodeMapRange');rr.location=(-290,-255)
 rr.inputs[3].default_value=.021;rr.inputs[4].default_value=.065
 nt.links.new(noise.outputs['Fac'],rr.inputs[0]);nt.links.new(rr.outputs[0],q['Roughness'])
 ship.data.materials.append(m)
 return len(ship.data.materials)-1

def reflection_lights():
 # The broad return approximates light reflected by a planetary limb.
 # Keep these lights out of the primary rings and the other ships.
 def group(name,members):
  g=b.data.collections.new(name)
  for member in members:g.objects.link(member)
  return g
 hulls=[objects['Watch'],objects['Watch.001']]
 arcs=[objects['Array.20'],objects['Array.21']]
 backs=group('HM · 舰腹与内弧受光',hulls+arcs)
 plates=group('HM · 预警舰壳受光',hulls)
 metals=group('HM · 弧板受光',arcs)
 def fill(name,origin,energy,diameter,rgb,receivers):
  lamp=b.data.lights.new('HM · '+name,'SUN')
  lamp.energy=energy;lamp.angle=radians(diameter);lamp.color=rgb
  obj=objects.new(lamp.name,lamp);s.collection.objects.link(obj)
  obj.rotation_euler=Vector(origin).to_track_quat('Z','Y').to_euler()
  obj.light_linking.receiver_collection=receivers
  return obj
 fill('行星反射',(.34,-.45,-1.),2.78,54,(.74,.87,1.),backs)
 fill('舰腹掠光',(-.88,.51,-.31),1.64,39,(.73,.84,1.),plates)
 fill('阵列反射',(-.47,-1.,-.09),1.06,54,(.742,.843,1.),metals)
 # A narrow reflected strip on the convex glazing.
 fill('舷窗反光',(-.40,-.815,.461),.046,10,(.74,.875,1.),plates)
 # A soft rectangular source reflected across the curved upper window.
 for i,hull in enumerate(hulls):
  lens=Vector((0,-9.6-i*.52,28.31))
  lamp=b.data.lights.new('HM · 窗面反射 %d'%(20+i),'AREA')
  lamp.shape='RECTANGLE';lamp.size=S*21.4;lamp.size_y=S*1.8
  lamp.color=(.79,.9,1);lamp.energy=S*S*344.
  ob=objects.new(lamp.name,lamp);s.collection.objects.link(ob);ob.parent=hull
  ob.location=lens+Vector((-21.2,-35.4,24.5))
  ob.rotation_euler=((ob.location-lens).to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(radians(28),3,'Z')).to_euler()
  ob.scale=(1/S,1/S,1/S)
  ob.light_linking.receiver_collection=group('HM · 感应座 %d'%(20+i),[hull])
  ob.visible_camera=False
def chined_panels(p):
 # Return flanges laid directly on the rear taper and belly chamfer.
 for d in (-1,1):
  for i,(start,finish,x0,x1,z0,z1,w) in enumerate([
    (-69,-55,22.359,26.645,11.18,16.754,.965),
    (-55,-34,26.645,30.103,16.754,19.293,1.67),
    (-34,-15,30.103,30.103,19.293,19.293,1.92),
    (-15,7,30.103,30.103,19.293,19.293,1.92),
    (7,24,30.103,30.103,19.293,19.293,1.92)]):
   def chine(u,y,h):
    f=(y-start)/(finish-start)
    return (d*(x0+(x1-x0)*f+(h-d*u)*.70710678),y,-z0-(z1-z0)*f-(h+d*u)*.70710678)
   t=(start+finish)/2;L=(finish-start)*.5-.15
   def plate(x,y,z,a,c,h,m,b=.105):
    p.panel(x,y,z,a,c,h,m,min(.59,w*.46),b,9,axis=chine)
   plate(0,t,-.46,w,L,.84,9)
   plate(0,t,.233,.89*w,L-.26,.36,47 if i in (1,3) else 50,.089)
   if i==0:continue
   plate(.49*w*d,t,.513,.13*w,L-.74,.177,51,.039)
   plate(-.18*w*d,t+.31,.476,.368*w,L-1.23,.196,9,.042)
   for j in (-1,1):
    plate(-.18*w*d,t+j*(L-2.39),.587,.31*w,.42,.18,47,.045)
   if i==1:
    for index in range(4):
     plate(-.18*w*d,t-4.6+index*1.48,.621,.242*w,.337,.167,3 if index==3 else 51,.035)
  def keel(u,y,h):return (-u,y,-h)
  for i,(a,c) in enumerate([(-33.48,-24.51),(-24.17,-5.77),(-5.47,8.14),(8.51,23.43)]):
   t=(a+c)*.5;L=(c-a)*.5
   p.panel(-d*23.04,t,21.14,2.61,L-.97,1.14,9,.68,.097,47,axis=keel)
   p.panel(-d*23.04,t,22.212,2.29,L-1.28,.263,50 if i%2 else 47,.52,.071,9,axis=keel)
   p.panel(-d*21.696,t,22.41,.272,L-1.92,.159,51,.121,.036,47,axis=keel)
class ReceiverDeck(Panels):
 def add(self,outer,number,k):
  self.zone=0
  side=k%2==0
  channel=receiver_light(self.o,outer,number,k)
  # Local XY follows the deck. On the flanks X points along the ship.
  sign=1 if k in (0,1) else -1
  if side:
   root=36.04-(1.5 if number==21 else 0)
   X,Y,H=6.88,4.68,4.26
   def local(x,y,h):return (sign*(root+h),-4.01+x,-6.31+sign*y)
  else:
   X,Y,H=(9.17,9.61,3.58) if k==1 else (9.73,9.41,4.92)
   root=25.06 if k==1 else 18.07
   cy=(-10.4 if k==1 else -2.5)-.52*(number-20)
   def local(x,y,h):return (sign*x,cy+y,sign*(root+h))
  def lid(x,y,z,w,l,d,mat,c=.29,bv=.083,rim=9):
   self.panel(x,y,z,w,l,d,mat,c,bv,rim,axis=local)
  def edge(x,y,z,w,l,c):
   return [local(x+u,y+v,z) for u,v in [(w,-l+c),(w,l-c),(w-c,l),(-w+c,l),(-w,l-c),(-w,-l+c),(-w+c,-l),(w-c,-l),(w,-l+c)]][:-1]
  # Sheared, shallow footing progressively tapers into the existing deck.
  self.shell([edge(0,Y*dy,z,X*wx,Y*wy,min(X,Y)*bevel) for z,wx,wy,dy,bevel in [
   (-2.82,1.012,1.04,.03,.34),(-.19,1.045,1.05,.03,.35),
   (.25,1.03,1.033,.03,.34),(.40*H,.951,.856,.02,.30),
   (.58*H,.92,.744,.02,.26),(.63*H,.884,.701,.018,.238)]],48,9)
  # Recess with an outer bevel, machined bright edge, a dark rubber return
  # and a deep stepped inner wall. Each loop is joined at both sides.
  y0=.083*Y
  track=[]
  for z,wx,wy,c,mat in [(.54,.88,.54,.26,9),(.65,.923,.566,.265,9),(.72,.914,.55,.255,47),
    (.935,.868,.442,.23,50),(.972,.847,.425,.207,51),(.975,.78,.341,.161,47),
    (.927,.751,.314,.14,51),(.812,.726,.286,.117,9),(.78,.705,.265,.102,47),(.54,.705,.265,.102,9)]:
   row=[self.vertex(p) for p in edge(0,y0,z*H,X*wx,Y*wy,min(X,Y)*c)]
   if track:
    for j in range(8):self.face((track[-1][j-1],track[-1][j],row[j],row[j-1]),mat)
   track.append(row)
  for j in range(8):self.face((track[-1][j-1],track[-1][j],track[0][j],track[0][j-1]),9)
  # Insulated dark cavity, two active cells, a narrow separator and retained seal.
  lid(0,y0,H*.56,X*.722,Y*.284,H*.112,9,.58,.077)
  lid(0,y0,H*.657,X*.681,Y*.249,H*.031,27,.39,.038,47)
  # A dark receiver with a fine light guide, four shorter active elements and metal contacts.
  lid(0,y0,H*.678,X*.61,Y*.121,.107,34,.23,.035,9)
  for j,(a,c) in enumerate([(-.573,-.409),(-.387,-.25),(-.208,.199),(.244,.577)]):
   mid=X*(a+c)*.5;half=X*(c-a)*.5
   lid(mid,y0,H*.678+.084,half,.091*Y,.074,50,.09,.022,9)
   lid(mid,y0-Y*.021,H*.678+.135,half-.059,Y*.026,.065,channel,.041,.014,27)
   if j>=2:
    for f in (-1,1):
     lid(mid+f*.72*half,y0+Y*.052,H*.678+.139,.079,.141,.046,14,.031,.011,47)
  for d in (-1,1):
   lid(0,y0+d*Y*.184,H*.66,X*.63,Y*.019,.138,47,.078,.044)
   lid(d*X*.653,y0,H*.66,.167,Y*.207,H*.176,48,.103,.045,9)
  # Closed cylindrically crowned cover. Only the narrow perimeter enters the rebate.
  # The varying normal allows a moving highlight to sweep across the dark glass.
  def optic(xwidth,ywidth,floor,rise,bulge,place):
   n=24;last=None
   for j in range(n+1):
    t=2*j/n-1;u=abs(t)
    radius=xwidth-min(xwidth*.092,ywidth*.29)*max(0,(u-.75)*4)
    edge=rise*.184
    ht=rise+bulge*(1-t*t)
    v=[self.vertex(place(x,t*ywidth,floor+z)) for x,z in
       [(-radius+edge,0),(radius-edge,0),(radius,edge),(radius,ht-edge),
        (radius-edge,ht),(-radius+edge,ht),(-radius,ht-edge),(-radius,edge)]]
    if last:
     for l in range(8):
      fs=self.bm.faces.new([last[l-1],last[l],v[l],v[l-1]])
      fs.material_index=self.glass;fs.smooth=(l==5)
    else:self.face(v[::-1],self.glass)
    last=v
   self.face(last,self.glass)
  optic(X*.689,Y*.251,H*.813,H*.051,H*.046,lambda u,v,h:local(u,y0+v,h))
  for d in (-1,1):
   for m in (-1,1):
    # Seated quarter-turn locks with dark centers.
    x=X*m*.736;y=y0+d*.333*Y
    self.strut(local(x,y,H*.896),local(x,y,H*.994),.207,51,12)
    self.strut(local(x,y,H*.988),local(x,y,H*1.002),.093,9,8)
   if not side:
    # Shallow forward and aft repeaters keep the signal visible at grazing angles.
    def wall(u,v,h):
     t=(v/H-.4)/.18
     return local(-d*u,Y*.02+d*(Y*(.856-.112*t)+h),v)
    self.panel(0,.485*H,-.205,X*.671,H*.126,.275,9,.24,.049,47,axis=wall)
    self.panel(0,.485*H,.028,X*.599,H*.096,.108,27,.158,.028,9,axis=wall)
    for left,right in [(-.535,-.32),(-.302,.302),(.32,.535)]:
     self.panel(X*(left+right)/2,H*.485,.113,X*(right-left)/2,H*.029,.071,channel,.062,.019,9,axis=wall)
    for j in (-1,1):
     self.panel(j*X*.592,H*.485,.023,X*.042,H*.106,.325,47,.122,.04,9,axis=wall)
    optic(X*.574,H*.092,.222,.078,.026,lambda u,v,h:wall(u,H*.485+v,h))
   lid(X*d*.804,y0-.292*Y,.877*H,.236,Y*.065,.126,53,.071,.027)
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
 finishes(hull,piece,ship_number)
 socket=ReceiverDeck(hull);socket.glass=optic_slot(hull,ship_number);initial_count=len(socket.bm.faces)
 for k in range(4):socket.add(outboard,ship_number,k)
 chined_panels(socket)
 bmesh.ops.recalc_face_normals(socket.bm,faces=list(socket.bm.faces)[initial_count:])
 socket.finish()
reflection_lights()
s.frame_set(820)
s['修订说明']='三体舰队 · 行星反射补光、双层悬浮阵列与曲面玻璃感应窗。'
# end HM
stepsave('HMcheck')
