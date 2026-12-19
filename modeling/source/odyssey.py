import bpy as b, sys,random as r, math
from math import *
from mathutils import Vector
mode=sys.argv[-1]; pre=mode=='prev'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene; L=s.collection.objects.link
s.render.engine='CYCLES';s.view_settings.view_transform='AgX'
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
for d in p.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=1 if pre else 16;s.cycles.use_denoising=not pre;s.cycles.max_bounces=2
s.render.fps=60;s.frame_end=1800;s.render.resolution_percentage=100
s.render.resolution_x,s.render.resolution_y=(480,270) if pre else (1280,720)
s.world=b.data.worlds.new('Vacuum');s.world.color=(.001,.002,.004)
def obj(name,data,pos):
 o=b.data.objects.new(name,data);L(o);o.location=pos;return o
def mat(name,c,m=0,e=0):
 a=b.data.materials.new(name);a.use_nodes=True
 q=a.node_tree.nodes.get('Principled BSDF').inputs
 q['Base Color'].default_value=(*c,1);q['Metallic'].default_value=m
 q['Emission Color'].default_value=(*c,1);q['Emission Strength'].default_value=e
 return a
steel=mat('Titanium',(.23,.26,.29),.65);dark=mat('Carbon',(.034,.041,.05),.5);fire=mat('Fusion',(1,.36,.08),0,17)
def sun(pos,c,power):
 a=b.data.lights.new('Sun','SUN');a.energy=power;a.color=c
 obj('Sun',a,pos).rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler()
sun((-1.2,5,2.2),(1,.74,.49),8);sun((-2,-1,-3),(.36,.6,1),2.1)
sun((-3,-4,1),(.43,.58,.8),.83)
def ball(pos,R,a):
 b.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=96,radius=R,location=pos)
 o=b.context.object;o.data.materials.append(a)
 for f in o.data.polygons:f.use_smooth=True
 return o
planet=mat('Ocean',(.08,.18,.32))
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.0004,.0008,.0016,1)
def texture(a,c,d,scale,planet=False):
 N=a.node_tree.nodes; link=a.node_tree.links.new;q=N['Principled BSDF'].inputs
 def noise(scale):
  n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.68
  uv=N.new('ShaderNodeTexCoord');link(uv.outputs['Generated' if planet else 'Object'],n.inputs[0]);return n.outputs[0]
 def ramp(src,c,d,l,h):
  n=N.new('ShaderNodeValToRGB');link(src,n.inputs[0])
  for e,col,v in zip(n.color_ramp.elements,[c,d],[l,h]):e.position=v;e.color=(*col,1)
  return n.outputs[0]
 color=ramp(noise(scale),c,d,.435,.595)
 link(color,q['Base Color'])
 if planet:
  f=N.new('ShaderNodeLayerWeight')
  rim=ramp(f.outputs['Facing'],(.008,.024,.055),(.23,.54,1),.82,.97)
  link(rim,q['Emission Color']);q['Emission Strength'].default_value=1.45
 else:
  n=N.new('ShaderNodeBump');n.inputs['Distance'].default_value=.027;link(noise(1.2),n.inputs['Height']);link(n.outputs[0],q['Normal']);link(noise(.15),q['Roughness'])
texture(planet,(.008,.025,.052),(.067,.087,.10),16,True)
texture(steel,(.109,.12,.133),(.232,.225,.21),.43)
bronze=mat('Heat stained ceramic',(.15,.097,.069),.53)
ice=mat('Service lamps',(.42,.77,1),0,6)
ember=mat('Marker',(1,.11,.02),0,9)
texture(dark,(.026,.032,.042),(.047,.051,.059),1.68)
texture(bronze,(.088,.057,.039),(.164,.108,.079),.84)
s.use_nodes=True
g=b.data.node_groups.new('Lens scatter','CompositorNodeTree');s.compositing_node_group=g
g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
a=g.nodes.new('CompositorNodeRLayers');h=g.nodes.new('CompositorNodeGlare');h.inputs[1].default_value='Fog Glow';h.inputs['Strength'].default_value=.56
out=g.nodes.new('NodeGroupOutput');g.links.new(a.outputs[0],h.inputs[0]);g.links.new(h.outputs[0],out.inputs[0])
ball((0,2e6,-7120000),6e6,planet)
plume=mat('Ionised exhaust',(1,.31,.085),0,12)
N=plume.node_tree.nodes;link=plume.node_tree.links.new
def mul(x,y):
 n=N.new('ShaderNodeMath');n.operation='MULTIPLY';link(x,n.inputs[0]);link(y,n.inputs[1]);return n.outputs[0]
uv=N.new('ShaderNodeTexCoord');sep=N.new('ShaderNodeSeparateXYZ');link(uv.outputs['Object'],sep.inputs[0])
mp=N.new('ShaderNodeMapRange');link(sep.outputs[1],mp.inputs[0]);mp.inputs[1].default_value=-220;mp.inputs[2].default_value=-45
v=mp.outputs[0];f=N.new('ShaderNodeLayerWeight')
inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;link(f.outputs['Facing'],inv.inputs[1])
v=mul(v,v);v=mul(v,v)
tr=N.new('ShaderNodeBsdfTransparent');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.37,.11,1)
gain=N.new('ShaderNodeMath');gain.operation='MULTIPLY';gain.inputs[1].default_value=.21
link(mul(mul(v,v),mul(inv.outputs[0],inv.outputs[0])),gain.inputs[0]);link(gain.outputs[0],em.inputs[1])
add=N.new('ShaderNodeAddShader');link(tr.outputs[0],add.inputs[0]);link(em.outputs[0],add.inputs[1]);link(add.outputs[0],N['Material Output'].inputs[0])
N['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
cloud=mat('Cirrus',(.19,.25,.32))
n=cloud.node_tree.nodes;ln=cloud.node_tree.links.new
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=63;noise.inputs['Detail'].default_value=11;noise.inputs['Roughness'].default_value=.65;noise.inputs['Distortion'].default_value=.38
mp=n.new('ShaderNodeMapRange');ln(noise.outputs[0],mp.inputs[0]);mp.inputs[1].default_value= .46;mp.inputs[2].default_value=.59
ln(mp.outputs[0],n['Principled BSDF'].inputs['Alpha'])
ball((0,2e6,-7120000),6002000,cloud)
def hull(i):
 V=[];F=[];I=[]
 def tube(profile,a,x=0,z=0,n=48,start=0,end=tau):
  k=len(V)
  for y,R in profile:
   for j in range(n+1):
    t=start+(end-start)*j/n;V.append((x+R*cos(t),y,z+R*sin(t)))
  for u in range(len(profile)-1):
   for j in range(n):
    h=k+u*(n+1)+j;F.append((h,h+n+1,h+n+2,h+1));I.append(M.index(a))
 M=[steel,dark,fire,bronze,ice,ember,plume]
 rng=r.Random(123+i);U=rng.uniform;C=rng.choice
 zones=[(-10,67),(45,85),(190,85),(250,62),(620,U(48,59)),(680,78),(U(730,840),78),(935,32),(980,1)]
 tube([(-10,0)]+zones,dark)
 near=i==0
 for (y,A),(yy,B) in zip(zones,zones[1:]):
  def R(v):return A+(B-A)*(v-y)/(yy-y)
  rows=int((yy-y)/(12 if near else 45))+1
  for row in range(rows):
   lo=y+(yy-y)*row/rows;hi=lo+(yy-y)/rows
   n=32 if near else 9
   for j in range(n):
    t=tau*j/n;end=t+tau/n-.009
    if rng.random()<.09:continue
    d=U(.4,1.65)
    tube([(lo,R(lo)),(lo+.6,R(lo)+d),(hi-.6,R(hi)+d),(hi,R(hi))],C([steel]*8+[dark,bronze]),n=4,start=t,end=end)
   if rng.random()<.45:
    tube([(lo-1,A if row==0 else R(lo)),(lo,R(lo)+5),(lo+2,R(lo)+5),(lo+3,R(lo))],C([steel,dark,bronze]))
  for j in range(70 if near else 11):
   t=U(0,tau);v=U(y,yy-6);w=U(.002,.021);l=U(.4,min(12,yy-v));d=U(2,3.85)
   tube([(v,R(v)),(v+.2,R(v)+d),(v+l,R(v+l)+d),(v+l+.2,R(v+l))],C([dark]*4+[steel]*4+[bronze]),n=1,start=t,end=t+w)
  for j in range(7 if near else 2):
   t=U(0,tau);v=U(y,yy-5)
   for k in range(8):
    t+=.033
    tube([(v,R(v)+6.2),(v+.65,R(v)+6.2)],ice,n=1,start=t,end=t+.014)
 for j in range(24 if near else 6):
  t=tau*j/(24 if near else 6)
  tube([(180,2),(210,4),(660,4),(676,1)],C([dark,steel,bronze]),64*cos(t),64*sin(t),48)
 count=6 if near else C([4,5,6])
 for j in range(count):
  t=j*tau/count;x=46*cos(t);z=46*sin(t)
  tube([(-45,13),(-46,20),(-39,21),(-24,18),(-14,21),(0,21)],steel,x,z)
  for k in range(9 if near else 2):
   y=-44+3.6*k
   tube([(y,17),(y,21),(y+1.7,21),(y+2,17)],C([dark,bronze]),x,z,32)
  tube([(-32,0),(-32,5)],fire,x,z)
  tube([(-46,13),(-43,11),(-37,9),(-33,6),(-31,5)],dark,x,z)
  for k in range(32):
   t=k*tau/32
   tube([(-46.1,13),(-43.1,10.9),(-37.1,8.9),(-33.1,5.9)],bronze if k%3 else steel,x,z,3,t,t+.11)
  tube([(-215,40),(-125,24),(-61,8),(-40,4)],plume,x,z,72 if near else 20)
  for k in range(22):
   t=k*tau/22
   tube([(-47,14),(-46,18),(-40,22)],dark,x,z,3,t,t+.23)
 tube([(-20,0),(-20,20),(-10,24)],dark)
 for k in range(7):
  tube([(-21,k*3),(-21,k*3+1)],steel)
 for j in range(C([3,4,5]) if not near else 4):
  t=j*tau/4+.46
  H=U(93,160)
  for k in range(18):
   y=310+k*16
   tube([(y,61),(y+3,H),(y+14,H),(y+15,61)],C([dark,steel]),n=2,start=t,end=t+.042)
   tube([(y+6,H+.1),(y+9,H+.1)],bronze,n=2,start=t,end=t+.043)
 if near:
  for j in range(8):
   t=2.45+j*.026
   tube([(23,1),(57,1),(204,1),(226,1)],bronze if j%3 else steel,92*cos(t),92*sin(t),32)
   for y in range(55,207,12):
    tube([(y,1.32),(y+1,1.32)],dark,92*cos(t),92*sin(t),12)
  for y in [20,220,62,145,190]:
   w=14 if y in (20,220) else 2
   tube([(y-3,70),(y,96),(y+1,97),(y+w,97),(y+w+1,96),(y+w+3,70)],dark,n=48,start=2.41,end=2.68)
   tube([(y,97),(y+.5,97.3),(y+1,97)],steel,n=48,start=2.41,end=2.68)
   if w==14:
    for side in (y+1.5,y+w-1.5):
     tube([(side-.16,97.05),(side+.16,97.05)],dark,n=64,start=2.41,end=2.68)
     for k in range(9):
      u=2.422+k*.03
      tube([(side-.38,97),(side-.38,97.48),(side+.38,97.48),(side+.38,97)],steel,n=3,start=u,end=u+.008)
      tube([(side-.15,97.5),(side+.15,97.5)],dark,n=1,start=u+.002,end=u+.006)
    for k in range(8):
     u=2.427+k*.032
     tube([(y+2.1,97),(y+2.55,97.45),(y+11.5,97.45),(y+12,97)],C([dark,bronze]),n=6,start=u,end=u+.028)
     for q in range(5):
      v=u+U(.001,.024);x=U(2.7,4)
      tube([(y+x,97.49),(y+x+U(.12,2.7),97.49)],steel,n=1,start=v,end=v+.0008)
  for j in range(435):
   t=U(2.69,3.22);y=C([U(95,97),U(122,124),U(96,123)])
   if 2.873<t<3.01:continue
   tube([(y,95.04),(y+U(.034,.17),95.04)],C([dark,bronze,steel]),n=1,start=t,end=t+U(.001,.009))
  for j in range(12):
   t=2.7+j*.044
   if j in (4,5,6):
    tube([(120,93),(123,96),(116,111),(115,111),(121,95)],steel,n=6,start=t,end=t+.043)
    tube([(95,87),(95,95),(96,95),(96,88),(122,88)],dark,n=6,start=t,end=t+.043)
    tube([(121,94),(121,96),(123,96),(123,94)],bronze,n=5,start=t+.003,end=t+.04)
    for k in range(5):
     u=t+.008*k
     tube([(96,89),(117,89)],ice if k==1 and j==4 else bronze,n=2,start=u,end=u+.005)
    for k in range(4):
     y=97+k*5
     tube([(y,89),(y,91),(y+1,91),(y+1,89)],steel,n=3,start=t,end=t+.04)
    for u in [t,t+.041]:
     tube([(104,89),(116,108),(116,107),(105,89)],steel,n=2,start=u,end=u+.003)
    continue
   for k in range(5):
    tube([(97+6*k,95),(97+6*k,95.5),(97.7+6*k,95.5),(97.7+6*k,95)],dark,n=2,start=t+.005,end=t+.012)
   tube([(94,91),(95,95),(124,95),(125,91)],steel,n=4,start=t,end=t+.04)
   for y in [96,121]:
    tube([(y,95.1),(y+1,95.1)],ember if j in (0,11) else dark,n=1,start=t+.01,end=t+.03)
 if i<0:
  V.clear();F.clear();I.clear()
  def radius(y):return sqrt(max(0,10000-y*y))
  tube([(100*sin(t*pi/128),100*cos(t*pi/128)) for t in range(-64,65)],dark,n=160)
  for k in range(72):
   a=(k-36)*pi/72
   for j in range(48):
    t=(j+k%2*.5)*tau/48
    d=U(.1,.75)
    tube([((100+dd)*sin(a+da),(100+dd)*cos(a+da)) for da,dd in [(0,0),(.003,d),(.041,d),(.043,0)]],C([dark]*14+[steel,bronze]),n=3,start=t,end=t+.128)
  if i in (-2,-5):
   for j in range(6):
    t=j*tau/6
    for k in range(8):
     y=-59+k*15
     tube([(y,73),(y+1,146-abs(y)*.65),(y+12,146-abs(y+12)*.65),(y+13,73)],C([dark,steel,bronze]),n=4,start=t,end=t+.065)
  if i==-1:
   for idx,(a0,t0,size) in enumerate([(-.76,2.25,1),(-.99,2.9,.65),(-.48,2.95,.52),(-1.19,1.64,.4),(-.83,1.32,.38),(-.74,3.62,.74),(-.52,1.95,.23)]):
    def arc(lo,hi,h,t,w,m):
     tube([(R*sin(v),R*cos(v)) for R,v in [(99,lo),(h,lo+.001),(h,hi-.001),(99,hi)]],m,n=6,start=t,end=t+w)
    for k in range(4):
     t=t0+.056*k*size
     arc(a0,a0+.31*size,104,t,.013*size,steel)
     for j in range(13):
      u=a0+j*.023*size
      arc(u,u+.011*size,105,t,.046*size,C([bronze,dark,steel]))
      arc(u,u+.003*size,105.3,t,.009*size,ice if j%4 else ember)
    for k in range(8):
     t=t0+.03*k*size
     arc(a0-.014,a0+.027,109,t,.017*size,dark)
     arc(a0-.008,a0+.012,109.5,t,.006*size,ice)
   for k in range(400):
    u=U(-1.22,-.23);t=U(.6,4.1)
    arc(u,u+U(.005,.059),U(101,102.3),t,U(.004,.026),C([dark]*3+[bronze,steel]))
  for k in range(51):
   t=U(0,tau);a=U(-1.4,.3)
   for j in range(22):
    u=t+rng.gauss(0,.049);v=a+rng.gauss(0,.04)
    h=U(101,105);w=U(.004,.019)
    tube([((R)*sin(v+da),(R)*cos(v+da)) for R,da in [(99,0),(h,.001),(h,w),(99,w+.001)]],C([dark,steel,bronze]),n=2,start=u,end=u+w)
    if j%4==0:tube([((h+.1)*sin(v+da),(h+.1)*cos(v+da)) for da in [.002,.004]],C([ice,ember]),n=1,start=u,end=u+w*.75)
  for k in range([0,2,0,3,1,0][-i]):
   R=116+k*5;y=-8+k*4
   tube([(y-1,R-1),(y-1,R),(y+1,R),(y+1,R-1),(y-1,R-1)],dark,n=224)
   for j in range(160):
    t=j*tau/160
    tube([(y-1.1,R-.6),(y-1.1,R)],C([dark]*8+[steel,ice]),n=2,start=t,end=t+.025)
  for j in range(19+i if i in [-1,-3,-4] else 0):
   t=j*tau/(19+i);w=U(.015,.064)
   for u in [t,t+w]:
    tube([(-11,98),(-10,124),(-8,124),(-7,98)],steel,n=1,start=u,end=u+.006)
   for k in range(8):
    R=100+3*k
    tube([(-10,R),(-10,R+.42)],bronze,n=2,start=t,end=t+w)
   H=U(119,135)
   tube([(-17,112),(-15,H),(2,H),(4,112)],dark,n=5,start=t,end=t+w)
   for k in range(11):
    u=t+U(0,w);R=U(116,H)
    tube([(-16,R),(-16,R+.35)],C([ice,steel,ember]),n=1,start=u,end=u+.003)
  for R in [22,47,69]:
   y=-radius(R)-3
   tube([(y+7,R-2),(y,R-1),(y,R+1),(y+7,R+2)],dark,n=160)
   for j in range(80):
    t=j*tau/80
    tube([(y-.1,R-.21),(y-.1,R+.21)],C([steel,bronze,dark,ice]),n=3,start=t,end=t+U(.01,.07))
  for j in range(15+i*2):
   t=tau*j/(15+i*2)
   X=32*cos(t);Z=32*sin(t)
   tube([(-92,6),(-102,5),(-103,4),(-99,3)],dark,X,Z,24)
   tube([(-101,0),(-101,2.7)],fire,X,Z,24)
 mesh=b.data.meshes.new('Ark');mesh.from_pydata(V,[],F)
 for a in M:mesh.materials.append(a)
 mesh.polygons.foreach_set('material_index',I);mesh.update()
 return mesh
r.seed(33)
fleet=obj('Departure',None,(0,0,0))
for i in range(20):
 pos=(0,0,0)
 if i:
  for attempt in range(200):
   x=r.uniform(-.22,1.08);z=r.uniform(-.34,.24);y=r.uniform(3900,26500)
   if -.32<z<.13 and -.102<x<.91:continue
   if all(hypot(x-X,z-Z)>.093 for X,Z in used):break
  used.append((x,z));pos=(x*y,y,z*y)
 else:used=[]
 o=obj('Vessel',hull(i),pos);o.parent=fleet
 if not i:
  mod=o.modifiers.new("Chamfer","BEVEL");mod.width=.145;mod.segments=2;mod.use_clamp_overlap=False
 if i:o.scale=(1,r.uniform(.68,1.45),1);o.rotation_euler.y=r.random()*tau
for i,(x,z,D,R) in enumerate([(.287,.09,15e6,1.93e6),(-.355,.064,21e6,1.39e6),(-.135,.155,29e6,1.07e6),(.064,.192,36e6,.96e6),(-.288,-.123,13e6,.46e6)]):
 pos=Vector((.325,.934,-.147))+x*Vector((.944,-.328,0))+z*Vector((.048,.139,.989))
 o=obj('Worldship',hull(-i-1),pos*D);o.scale=(R/100,R/100*[1.06,1.75,.6,1.4,.82][i],R/100*[1,.8,1.12,.6,1][i]);o.parent=fleet
 o.rotation_euler.x=.52-i*.13;o.rotation_euler.z=[.18,-.68,.4,-.24,.48][i];o.rotation_euler.y=.26*i
for j in range(13):
 x=.141+j*.011;z=.103+.026*sin(j*.56)+r.uniform(-.013,.013)
 d=r.uniform(1.9e6,4.5e6)
 ray=Vector((.325,.934,-.147))+x*Vector((.944,-.328,0))+z*Vector((.048,.139,.989))
 o=obj('Transit',b.data.objects['Vessel.%03d'%(1+j)].data,ray*d);o.parent=fleet
 sc=d*r.uniform(.000009,.000036);o.scale=(sc,sc*1.35,sc)
 o.location.y-=d*.05;o.keyframe_insert('location',frame=1)
 o.location.y+=d*.05;o.keyframe_insert('location',frame=1800)
r.seed(123)
for i in range(270):
 y=r.uniform(4e4,9e5);x=r.uniform(-.34,1.8);z=r.uniform(-.4,.22)
 if .25<x<.65 and -.24<z<-.05:continue
 o=obj('Convoy',b.data.objects['Vessel.%03d'%r.randint(1,19)].data,(x*y,y,z*y))
 sc=y*r.uniform(.000003,.000022);o.scale=(sc,sc*r.uniform(.6,1.8),sc);o.parent=fleet;o.rotation_euler.y=r.random()*tau
lamp=b.data.lights.new('Maintenance flood','POINT');lamp.color=(1,.49,.19);lamp.energy=3900;lamp.shadow_soft_size=1.1
o=obj('Maintenance flood',lamp,(96*cos(2.934),110,96*sin(2.934)));o.parent=fleet
cam=s.camera=obj('Dolly',b.data.cameras.new('Lens'),(0,0,0));cam.data.clip_end=6e7;cam.data.clip_start=2;cam.data.lens=38
s.render.use_motion_blur=True;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=2.8
for f in range(1,1802,10):
 t=(f-1)/1799
 fleet.location.y=800*t*t;fleet.keyframe_insert('location',frame=f)
 cam.location=(-190-520*t**2.25,-95-920*t,52+270*t)
 aim=Vector((0,180+850*t*t,0))
 cam.data.dof.focus_distance=(aim-cam.location).length;cam.data.dof.keyframe_insert("focus_distance",frame=f)
 cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
 for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=f)
for a in b.data.actions:
 for la in a.layers:
  for st in la.strips:
   for ch in st.channelbags:
    for fc in ch.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
s.render.use_persistent_data=True
s.render.resolution_x=1920;s.render.resolution_y=1080
import os
s.render.filepath='//odyssey_frames/'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Farbound.blend'))
s.render.resolution_x=1920;s.render.resolution_y=1080
for f in (range(1,1801,60) if pre else [1,820,1799]):
 s.frame_set(f);s.render.filepath=b.path.abspath('//') if False else __import__('os').path.abspath(mode+str(f)+'.png')
 b.ops.render.render(write_still=True)
