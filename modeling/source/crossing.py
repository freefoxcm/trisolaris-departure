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
sun((-2.7,5,2.2),(1,.74,.49),5.2);sun((-2,-1,-3),(.34,.58,1),3.1)
sun((-3,-4,1),(.51,.66,.86),1.62)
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
  rim=ramp(f.outputs['Facing'],(.008,.024,.055),(.27,.53,1),.75,.97)
  link(rim,q['Emission Color']);q['Emission Strength'].default_value=1.45
 else:
  n=N.new('ShaderNodeBump');n.inputs['Distance'].default_value=.027;link(noise(1.2),n.inputs['Height']);link(n.outputs[0],q['Normal']);link(noise(.15),q['Roughness'])
texture(planet,(.008,.025,.052),(.067,.087,.10),16,True)
texture(steel,(.136,.144,.159),(.194,.194,.182),2.9)
bronze=mat('Heat stained ceramic',(.15,.097,.069),.53)
ice=mat('Service lamps',(.42,.77,1),0,6)
ember=mat('Marker',(1,.11,.02),0,9)
texture(dark,(.024,.029,.037),(.038,.042,.049),4.1)
texture(bronze,(.088,.057,.039),(.164,.108,.079),.84)
port=mat('Dock Fresnel',(.48,.75,1),0,1.5)
scar=mat('Scraped alloy',(.46,.43,.39),.81)
s.use_nodes=True
g=b.data.node_groups.new('Lens scatter','CompositorNodeTree');s.compositing_node_group=g
g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
a=g.nodes.new('CompositorNodeRLayers');h=g.nodes.new('CompositorNodeGlare');h.inputs[1].default_value='Fog Glow';h.inputs['Strength'].default_value=1.28
out=g.nodes.new('NodeGroupOutput');g.links.new(a.outputs[0],h.inputs[0]);g.links.new(h.outputs[0],out.inputs[0])
ball((0,2e6,-7020000),6e6,planet)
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
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=148;noise.inputs['Detail'].default_value=11;noise.inputs['Roughness'].default_value=.65;noise.inputs['Distortion'].default_value=.38
mp=n.new('ShaderNodeMapRange');ln(noise.outputs[0],mp.inputs[0]);mp.inputs[1].default_value= .46;mp.inputs[2].default_value=.59
ln(mp.outputs[0],n['Principled BSDF'].inputs['Alpha'])
ball((0,2e6,-7020000),6008300,cloud)
armor=mat('Oxidised tungsten',(.155,.164,.17),.72)
slate=mat('Gunmetal',(.066,.08,.096),.56)
drive=mat('Ion ribbons',(.24,.64,1),0,12)
shade=mat('Radiator',(.006,.007,.008),.26)
texture(armor,(.10,.116,.133),(.18,.19,.19),.77)
texture(slate,(.045,.054,.062),(.079,.082,.085),.48)
def hull(i):
 V=[];F=[];I=[]
 M=[steel,dark,fire,bronze,ice,ember,port,scar,armor,slate,drive,shade]
 rng=r.Random(861+i);U=rng.uniform;C=rng.choice
 hero=i==0;big=i<=0
 def beam(profile,a,bevel=.28):
  # closed swept octagonal sections, measured in metres
  k=len(V)
  for y,x,z,w,h in profile:
   d=min(w,h)*bevel
   for u,v in [(w,h-d),(w-d,h),(-w+d,h),(-w,h-d),(-w,-h+d),(-w+d,-h),(w-d,-h),(w,-h+d)]:V.append((x+u,y,z+v))
  j=k+8*(len(profile)-1)
  F.extend([tuple(range(k,k+8)),tuple(reversed(range(j,j+8)))]);I.extend([M.index(a)]*2)
  for u in range(k,j,8):
   for v in range(8):
    p=u+v;q=u+(v+1)%8;F.append((p,p+8,q+8,q));I.append(M.index(a))
 def bar(y,Y,x,z,w,h,a):
  beam([(y,x,z,w,h),(Y,x,z,w,h)],a)
 L=U(1070,1440) if not hero else 1200
 W=U(104,178) if not hero else 125
 H=U(44,82) if not hero else 63
 cut=U(.35,.58)
 # variable armour envelope
 stations=[(-.036,.74,.72),(.026,.94,.96),(.16,1,1),(cut,.74,.7),(.74,.43,.52),(.92,.26,.39),(1,.035,.08)]
 def dims(t):
  for (a,w,h),(b,X,Z) in zip(stations,stations[1:]):
   if t<=b+.0001:
    u=(t-a)/(b-a);return (W*(w+(X-w)*u),H*(h+(Z-h)*u))
 beam([(t*L,0,0,w*W*.85,h*H*.8) for t,w,h in stations],dark,.65)
 for side in [-1,1]:
  for up in [-1,1]:
   def edge(t,ox=0,oz=0):
    w,h=dims(t);return (L*t,side*(.685*w+ox),up*(h*.477+oz),w*.309,h*.31)
   beam([edge(t) for t,w,h in stations],slate,.63)
   for (a,_,_),(b,_,_) in zip(stations,stations[1:]):
    count=max(1,int((b-a)*(54 if big else 11)))
    for j in range(count):
     t=a+(b-a)*j/count;u=t+(b-a)*.978/count
     q=U(.3,2)
     beam([edge(t),edge(t+.0006,q,.6),edge(u-.0006,q,.6),edge(u)],C([armor]*6+[slate,steel]),.64)
   for j in range(520 if big else 12):
    t=U(.001,.91);u=min(.97,t+U(.001,.048));d=U(.25,.76);s1=U(.16,1.02);s2=U(.14,1.4)
    w,h=dims(t);X,Z=dims(u)
    beam([(t*L,side*(w*.994+1),up*h*d,s1,s2),(u*L,side*(X*.994+1),up*Z*d,s1,s2)],C([dark,slate,steel,bronze]))
  for k in range(6 if big else 2):
   f=(k-2.5)*.035
   beam([(t*L,side*w*W*.87,f*h*H,1.55,.72) for t,w,h in stations[:-1]],bronze if k==1 else dark)
  for j in range(220 if big else 14):
   t=U(.003,.916);w,h=dims(t)
   bar(t*L,t*L+U(1,7),side*w*.87,0,w*.078,h*.157,C([dark,bronze,slate]))
   if j%5==0:bar(t*L,t*L+.72,side*w*.95,0,.46,.5,port)
  # aft thrust banks
  for j in range(3):
   x=side*W*(.148+.252*j);z=(1-j)*H*.072;y=-48+8*j
   beam([(y,x,z,W*.113,H*.218),(24,x,z,W*.123,H*.30),(140,x,z,W*.10,H*.28)],slate,.46)
   bar(y-1,y,x,z,W*.103,H*.166,shade)
   for sign in [-1,1]:
    bar(y-13,y+17,x+sign*W*.108,z,W*.009,H*.156,bronze)
    for k in range(4):
     bar(y-2-2.4*k,y-1-2.4*k,x,z+sign*H*(.108+.017*k),W*.097,.59,steel)
   for k in range(16):
    bar(y-4,y-1,x+(k-7.5)*W*.012,z-H*.202,W*.004,.75,steel)
   for k in [-1,1]:
    bar(y-1.5,y-.98,x,z+k*H*.039,W*.096,H*.018,drive)
    bar(y-8,y+84,x,z+k*H*.187,W*.112,H*.026,armor)
   for k in [-1,1]:
    bar(y-3,y-1,x+W*k*.072,z,.14,H*.14,dark)
  # swept outriggers
  if i%3!=1:
   beam([(-99,side*.89*W,1,7,6),(-31,side*W,0,19,20),(174,side*W,0,22,17),(.59*L,side*W*.62,0,4,5)],slate,.72)
   for k in range(17):
    y=-28+11*k
    bar(y,y+10,side*W,0,21,19,C([dark,armor,slate]))
   bar(-99.3,-98.9,side*.89*W,1,5,1,drive)
 for up in [-1,1]:
  beam([(t*L,0,up*h*H*.66,w*W*.47,h*H*.32) for t,w,h in stations],slate,.74)
  for j in range(45 if big else 9):
   t=U(.02,.78);u=t+U(.01,.162);f=U(-.37,.37)
   w,h=dims(t);X,Z=dims(u)
   beam([(t*L,w*f,up*h*.94,w*.075,3),(u*L,X*f,up*Z*.94,X*.075,2)],C([armor,dark,steel]))
  if hero:
   for j in range(27):
    t=.07+j*.019;w,h=dims(t);u=t+.0186;X,Z=dims(u)
    d=2+13*sin(j*pi/27)**2
    beam([(t*L,0,up*h,w*.24,1),(t*L+2,0,up*h,w*.23,d),(u*L,0,up*Z,X*.22,d*.91)],C([armor,slate,dark]))
  if i==-1:
   beam([(.09*L,0,up*H*.8,17,6),(.21*L,0,up*H*1.12,19,H*.29),(.48*L,0,up*H,10,H*.195),(.72*L,0,up*H*.48,3,4)],armor)
 if big:
  for j in range(230):
   t=U(.01,.89);w,h=dims(t);x=U(-w*.4,w*.4)
   bar(t*L,t*L+U(1,22),x,h*.996,U(.16,2.7),U(.4,1.05),C([steel,dark,bronze,slate]))
 if i<0:
  for side in [-1,1]:
   if i in [-1,-3,-4]:
    for up in [-1,1]:
     beam([(-125,side*W*.82,up*H*.62,12,12),(-57,side*W*1.08,up*H*.68,36,21),(L*.32,side*W*.89,up*H*.85,32,26),(.76*L,side*W*.39,up*H*.48,15,11),(.96*L,side*W*.24,up*.32*H,1,2)],slate,.57)
     for k in range(60):
      t=k/60;y=-45+t*.34*L;x=side*W*(1.08-t*.19);z=up*H*(.68+.17*t)
      bar(y,y+L*.0055,x,z,35,22,C([armor,slate,dark]))
      bar(y,y+L*.003,x+side*35,z,1,1.3,port if k%7==0 else bronze)
    for k in range(8):
     y=15+42*k
     bar(y,y+18,side*W*.99,0,19,H*.65,dark)
     for n in range(9):
      bar(y+n*2,y+n*2+1,side*W*1.119,0,1,H*.43,steel)
   else:
    for k in range(9):
     y=L*(.035+.052*k);w,h=dims(y/L)
     beam([(y,side*w*.78,0,26,1.13*h),(y+9,side*w*.83,0,38,1.31*h),(y+L*.047,side*w*.69,0,24,1.2*h)],C([dark,slate,armor]))
   for k in range(900):
    t=U(.05,.8);w,h=dims(t)
    bar(t*L,t*L+U(.8,6),side*w*.99,U(-.53,.53)*h,1.5,U(.3,1.5),C([dark,bronze,steel,port]))
 if hero:
  for y in [63,126,188]:
   w,h=dims(y/L)
   bar(y,y+27,-w-2,25,2.4,10,dark)
   for k in range(10):
    if y==126 and 2<=k<=7:continue
    bar(y+1+2.5*k,y+3.3+2.5*k,-w-4.2,25,.8,9,slate if k!=5 else bronze)
   for z in [17,33]:
    bar(y,y+27,-w-5,z,.65,.54,steel)
    for k in range(8):bar(y+2+3*k,y+2.6+3*k,-w-5.62,z,.22,.31,scar)
   if y==126:
    for k in range(10):
     bar(y+6,y+21,-w-4,17+k*1.72,.47,.43,bronze if k!=7 else ice)
    for k in [6,19]:
     bar(y+k,y+k+1,-w-5.1,25,.7,9,scar)
    bar(y+6,y+20,-w-5.5,31,.91,3,armor)
    continue
   bar(y+1,y+26,-w-5,24,.49,1,dark)
   for k in range(6):bar(y+2+4*k,y+4+4*k,-w-5.5,24,.12,.27,port)
 mesh=__import__("bpy").data.meshes.new('Ark');mesh.from_pydata(V,[],F)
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
  mod=o.modifiers.new("Chamfer","BEVEL");mod.width=.065;mod.segments=2;mod.use_clamp_overlap=True
 if i:o.scale=(1,r.uniform(.68,1.45),1);o.rotation_euler.y=r.uniform(-.25,.25)
for i,(x,z,D,R) in enumerate([(.394,.046,14e6,6.6e6),(-.23,.034,16e6,5.9e6),(.106,.155,24e6,5.6e6),(.39,.203,31e6,4.5e6),(-.233,-.159,18e6,3.2e6)]):
 pos=Vector((.325,.934,-.147))+x*Vector((.944,-.328,0))+z*Vector((.048,.139,.989))
 o=obj('Worldship',hull(-i-1),pos*D);o.scale=(R/(max(v.co.y for v in o.data.vertices)-min(v.co.y for v in o.data.vertices)),)*3;o.parent=fleet
 o.rotation_euler=(.11,[-.63,.43,-.27,-.36,-.4][i],[.24,.65,.542,.54,.65][i]);o.scale.x*=[1.42,1.4,1.05,1.32,1.1][i];o.scale.z*=[1.88,2.15,1.9,2.45,1.5][i]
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
 sc=y*r.uniform(.000003,.000022);o.scale=(sc,sc*r.uniform(.6,1.8),sc);o.parent=fleet;o.rotation_euler.y=r.uniform(-.25,.25)
for x in [-49,49]:
 l=b.data.lights.new("Ion reflection","POINT");l.color=(.2,.56,1);l.energy=26000;l.shadow_soft_size=10
 obj("Ion reflection",l,(x,-68,0)).parent=fleet
lamp=b.data.lights.new('Maintenance flood','POINT');lamp.color=(1,.49,.19);lamp.energy=6800;lamp.shadow_soft_size=1.1
o=obj('Maintenance flood',lamp,(-136,138,22));o.parent=fleet
cam=s.camera=obj('Dolly',b.data.cameras.new('Lens'),(0,0,0));cam.data.clip_end=6e7;cam.data.clip_start=2;cam.data.lens=38
s.render.use_motion_blur=True;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=2.8
for f in range(1,1802,10):
 t=(f-1)/1799
 fleet.location.y=800*t*t;fleet.keyframe_insert('location',frame=f)
 cam.location=(-255-670*t**2.25,-142-970*t,81+290*t)
 aim=Vector((0,225+1210*t*t,0))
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
s.view_settings.exposure=-.22
s.render.resolution_x=1920;s.render.resolution_y=1080
import os
s.render.filepath='//odyssey_frames/'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Horizon.blend'))
s.render.resolution_x=1920;s.render.resolution_y=1080
for f in (range(1,1801,60) if pre else [1,820,1799]):
 s.frame_set(f);s.render.filepath=b.path.abspath('//') if False else __import__('os').path.abspath(mode+str(f)+'.png')
 b.ops.render.render(write_still=True)
