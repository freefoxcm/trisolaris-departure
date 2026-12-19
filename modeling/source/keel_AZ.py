import bpy as b, sys,random as r, math
from math import *
from mathutils import Vector
mode=sys.argv[-1]; pre=mode=='layout'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='三体舰队 · 启航';s['舰队名称']='三体舰队'; L=s.collection.objects.link
s.render.engine='CYCLES';s.view_settings.view_transform='AgX'
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
for d in p.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=3 if pre else 32;s.cycles.use_denoising=True;s.cycles.max_bounces=4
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
 a=b.data.lights.new('Sun','SUN');a.energy=power;a.color=c;a.angle=radians(1.0 if power>5 else 10.0)
 obj('Sun',a,pos).rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler()
sun((3.24,5,2.21),(1,.811,.648),7.8);sun((-2,-1,-3),(.31,.59,1),2.43)
sun((3,-4,1),(.52,.71,1),1.78)
sun((.41,-5,3.2),(.65,.77,1),.72)
sun((3,-1,-4),(.32,.56,.96),1.05)
def ball(pos,R,a):
 b.ops.mesh.primitive_uv_sphere_add(segments=384,ring_count=192,radius=R,location=pos)
 o=b.context.object;o.data.materials.append(a)
 for f in o.data.polygons:f.use_smooth=True
 return o
planet=mat('Ocean',(.08,.18,.32))
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.0004,.0008,.0016,1)
N=s.world.node_tree.nodes;ln=s.world.node_tree.links.new
src=N.new('ShaderNodeTexCoord');stars=N.new('ShaderNodeTexVoronoi');stars.inputs['Scale'].default_value=58
ln(src.outputs['Normal'],stars.inputs[0])
sky=N.new('ShaderNodeValToRGB');ln(stars.outputs['Distance'],sky.inputs[0])
for e,pos,color in zip(sky.color_ramp.elements,[0,.029],[(.42,.54,.71,1),(.0018,.0033,.0065,1)]):e.position=pos;e.color=color
skycolor=sky.outputs[0]
for freq,radius,col in [(156,.041,(.33,.37,.44)),(295,.048,(.165,.146,.119))]:
 fineStars=N.new('ShaderNodeTexVoronoi');fineStars.inputs['Scale'].default_value=freq
 ln(src.outputs['Normal'],fineStars.inputs[0])
 glow=N.new('ShaderNodeValToRGB');ln(fineStars.outputs['Distance'],glow.inputs[0])
 for el,pos,color in zip(glow.color_ramp.elements,[0,radius],[(*col,1),(0,0,0,1)]):el.position=pos;el.color=color
 addSky=N.new('ShaderNodeMixRGB');addSky.blend_type='ADD';addSky.inputs[0].default_value=.68;ln(skycolor,addSky.inputs[1]);ln(glow.outputs[0],addSky.inputs[2]);skycolor=addSky.outputs[0]
ln(skycolor,N['Background'].inputs[0])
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
  rim=ramp(f.outputs['Facing'],(.004,.014,.037),(.204,.452,.862),.876,.999)
  link(rim,q['Emission Color']);geo=N.new('ShaderNodeNewGeometry')
  dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';link(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(.45,.86,-.06)
  light=N.new('ShaderNodeMapRange');light.inputs[1].default_value=-.18;light.inputs[2].default_value=.726;light.inputs[3].default_value=.19;light.inputs[4].default_value=2.6
  link(dot.outputs[1],light.inputs[0]);link(light.outputs[0],q['Emission Strength'])
 else:
  n=N.new('ShaderNodeBump');n.inputs['Distance'].default_value=.006;link(noise(1.2),n.inputs['Height']);link(n.outputs[0],q['Normal']);
  # Different finishes on rolled sheet, castings and coatings
  lo,hi,anis={'三体舰队 · 隔热陶金层':(.294,.608,.16),'Cold worked rail steel':(.405,.56,.12),'Brushed replacement jacket':(.422,.53,.34),'Bead blasted end shells':(.535,.645,.06),'Satin nickel pressure shell':(.269,.4,.25),'Cargo enamel':(.365,.469,.09),'Titanium':(.252,.386,.32),'Oxidised tungsten':(.325,.521,.08),'Gunmetal':(.462,.587,.03),'Heat stained ceramic':(.26,.37,.18)}.get(a.name,(.44,.62,.0))
  vec=N.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(4.4,1.7,4.4) if a.name=='Titanium' else (2.1,2.3,2.1)
  link(N.new('ShaderNodeTexCoord').outputs['Object'],vec.inputs[0])
  grain=N.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=1.2;grain.inputs['Detail'].default_value=3;link(vec.outputs[0],grain.inputs[0])
  rough=ramp(grain.outputs[0],(lo,)*3,(hi,)*3,.305,.685);finish=N.new('ShaderNodeMixRGB');finish.blend_type='MULTIPLY';finish.inputs[0].default_value=.66
  link(rough,finish.inputs[1]);link(ramp(noise(.19),(.904,)*3,(1.18,)*3,.345,.665),finish.inputs[2]);link(finish.outputs[0],q['Roughness'])
  (q.get('Anisotropic') or q['Anisotropic IOR Level']).default_value=anis
  normal=N.new('ShaderNodeNewGeometry').outputs['Normal']
  tangent=N.new('ShaderNodeVectorMath');tangent.operation='CROSS_PRODUCT';link(normal,tangent.inputs[0]);tangent.inputs[1].default_value=(.03,1,.01)
  link(tangent.outputs[0],q['Tangent'])
  if a.name=='Satin nickel pressure shell':
   # Mild, broad rolling waviness in the reflective jacket
   wave=N.new('ShaderNodeBump');wave.inputs['Distance'].default_value=240;wave.inputs['Strength'].default_value=.48
   link(noise(.23),wave.inputs['Height']);link(n.outputs[0],wave.inputs['Normal']);link(wave.outputs[0],q['Normal'])
texture(planet,(.004,.012,.031),(.016,.035,.053),6,True)
texture(steel,(.138,.15,.164),(.18,.184,.183),1.72)
bronze=mat('Heat stained ceramic',(.15,.097,.069),.53)
ice=mat('Service lamps',(.42,.77,1),0,4)
ember=mat('Marker',(1,.11,.02),0,9)
texture(dark,(.024,.029,.037),(.038,.042,.049),4.1)
texture(bronze,(.088,.057,.039),(.164,.108,.079),.84)
port=mat('Dock Fresnel',(.48,.75,1),0,1.5)
scar=mat('Scraped alloy',(.46,.43,.39),.81)
s.use_nodes=True
g=b.data.node_groups.new('Lens scatter','CompositorNodeTree');s.compositing_node_group=g
g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
a=g.nodes.new('CompositorNodeRLayers');h=g.nodes.new('CompositorNodeGlare');h.inputs[1].default_value='Fog Glow';h.inputs['Strength'].default_value=1.02
out=g.nodes.new('NodeGroupOutput');g.links.new(a.outputs[0],h.inputs[0]);g.links.new(h.outputs[0],out.inputs[0])
ball((-16.3e6,4.5e6,-21.25e6),16e6,planet)
plume=mat('Ionised exhaust',(1,.31,.085),0,8)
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
cloud=mat('Cirrus',(.48,.54,.615))
n=cloud.node_tree.nodes;ln=cloud.node_tree.links.new
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=10;noise.inputs['Detail'].default_value=11;noise.inputs['Roughness'].default_value=.65;noise.inputs['Distortion'].default_value=.35
mp=n.new('ShaderNodeMapRange');ln(noise.outputs[0],mp.inputs[0]);mp.inputs[1].default_value= .478;mp.inputs[2].default_value=.617
fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=230;fine.inputs['Detail'].default_value=8
blend=n.new('ShaderNodeMixRGB');blend.inputs[0].default_value=.235
ln(noise.outputs[0],blend.inputs[1]);ln(fine.outputs[0],blend.inputs[2]);ln(blend.outputs[0],mp.inputs[0])
coord=n.new('ShaderNodeTexCoord').outputs['Generated']
warp=n.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=5.6;warp.inputs['Detail'].default_value=5
ln(coord,warp.inputs[0])
shift=n.new('ShaderNodeVectorMath');shift.operation='MULTIPLY_ADD';shift.inputs[1].default_value=(.194,.16,.227);ln(warp.outputs[1],shift.inputs[0]);ln(coord,shift.inputs[2])
wind=n.new('ShaderNodeVectorMath');wind.operation='MULTIPLY';wind.inputs[1].default_value=(1.2,.71,2.9);ln(shift.outputs[0],wind.inputs[0])
ln(wind.outputs[0],noise.inputs[0]);ln(coord,fine.inputs[0])
front=n.new('ShaderNodeTexNoise');front.inputs['Scale'].default_value=3.45;front.inputs['Detail'].default_value=3.5;front.inputs['Roughness'].default_value=.48
ln(wind.outputs[0],front.inputs[0])
weather=n.new('ShaderNodeMixRGB');weather.inputs[0].default_value=.438
ln(blend.outputs[0],weather.inputs[1]);ln(front.outputs[0],weather.inputs[2]);ln(weather.outputs[0],mp.inputs[0])
relief=n.new('ShaderNodeBump');relief.inputs['Strength'].default_value=.45;relief.inputs['Distance'].default_value=11700;ln(noise.outputs[0],relief.inputs['Height']);ln(relief.outputs[0],n['Principled BSDF'].inputs['Normal'])
albedo=n.new('ShaderNodeValToRGB');ln(blend.outputs[0],albedo.inputs[0])
for e,v,c in zip(albedo.color_ramp.elements,[.357,.615],[(.135,.193,.29,1),(.67,.714,.756,1)]):e.position=v;e.color=c
ln(albedo.outputs[0],n['Principled BSDF'].inputs['Base Color'])
n['Principled BSDF'].inputs['Roughness'].default_value=.92
fade=n.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHERSTEP';fade.inputs[1].default_value=.51;fade.inputs[2].default_value=.94;fade.inputs[3].default_value=1;fade.inputs[4].default_value=0
ln(n.new('ShaderNodeLayerWeight').outputs['Facing'],fade.inputs[0])
opacity=n.new('ShaderNodeMath');opacity.operation='MULTIPLY';ln(fade.outputs[0],opacity.inputs[0]);ln(mp.outputs[0],opacity.inputs[1]);ln(opacity.outputs[0],n['Principled BSDF'].inputs['Alpha'])
ball((-16.3e6,4.5e6,-21.25e6),16029000,cloud)
high=cloud.copy();high.name='三体舰队 · 高层卷云'
for nd in high.node_tree.nodes:
 if nd.bl_idname=='ShaderNodeMapRange' and nd.inputs[1].default_value<.49:
  nd.inputs[1].default_value=.532;nd.inputs[2].default_value=.635
 if nd.bl_idname=='ShaderNodeTexNoise' and abs(nd.inputs['Scale'].default_value-10)<.1:
  nd.inputs['Scale'].default_value=14.12
high.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.86
cirrus=ball((-16.3e6,4.5e6,-21.25e6),16051000,high);cirrus.rotation_euler[2]=.018
armor=mat('Oxidised tungsten',(.155,.164,.17),.72)
slate=mat('Gunmetal',(.066,.08,.096),.56)
drive=mat('Ion ribbons',(.19,.59,1),0,19)
shade=mat('Radiator',(.006,.007,.008),.26)
texture(armor,(.157,.177,.19),(.214,.229,.239),1.7)
texture(slate,(.049,.059,.073),(.066,.074,.084),2.8)
for metal in (armor,steel,slate,bronze):
 ns=metal.node_tree.nodes;ln=metal.node_tree.links.new;surface=ns['Principled BSDF'].inputs
 occ=ns.new('ShaderNodeAmbientOcclusion');occ.samples=4;occ.only_local=True;occ.inputs['Distance'].default_value=7900
 mix=ns.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.018,.012,.008,1)
 ln(surface['Base Color'].links[0].from_socket,mix.inputs[2]);ln(occ.outputs['AO'],mix.inputs[0]);ln(mix.outputs[0],surface['Base Color'])
 edge=ns.new('ShaderNodeNewGeometry')
 wear=ns.new('ShaderNodeMapRange');wear.inputs[1].default_value=.515;wear.inputs[2].default_value=.64;wear.inputs[4].default_value=.24
 ln(edge.outputs['Pointiness'],wear.inputs[0])
 polish=ns.new('ShaderNodeMixRGB');polish.inputs[2].default_value=(.51,.46,.38,1)
 patches=ns.new('ShaderNodeTexNoise');patches.inputs['Scale'].default_value=3.38;patches.inputs['Detail'].default_value=5;ln(ns.new('ShaderNodeTexCoord').outputs['Object'],patches.inputs[0])
 chipped=ns.new('ShaderNodeMapRange');chipped.inputs[1].default_value=.37;chipped.inputs[2].default_value=.63;chipped.inputs[3].default_value=.49;chipped.inputs[4].default_value=.824
 ln(patches.outputs[0],chipped.inputs[0])
 mask=ns.new('ShaderNodeMath');mask.operation='MULTIPLY';ln(wear.outputs[0],mask.inputs[0]);ln(chipped.outputs[0],mask.inputs[1])
 roughFinish=ns.new('ShaderNodeMixRGB');roughFinish.inputs[2].default_value=(.16,.16,.16,1);ln(mask.outputs[0],roughFinish.inputs[0]);ln(surface['Roughness'].links[0].from_socket,roughFinish.inputs[1]);ln(roughFinish.outputs[0],surface['Roughness'])
 ln(mask.outputs[0],polish.inputs[0]);ln(mix.outputs[0],polish.inputs[1]);ln(polish.outputs[0],surface['Base Color'])
 fineAO=ns.new('ShaderNodeAmbientOcclusion');fineAO.only_local=True;fineAO.samples=4;fineAO.inputs['Distance'].default_value=3020
 grime=ns.new('ShaderNodeMixRGB');grime.inputs[1].default_value=(.021,.018,.016,1);ln(fineAO.outputs['AO'],grime.inputs[0]);ln(polish.outputs[0],grime.inputs[2])
 ln(grime.outputs[0],surface['Base Color'])
scar.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.225
vessel=mat('Satin nickel pressure shell',(.48,.51,.52),.755)
texture(vessel,(.37,.428,.475),(.514,.561,.613),.39)
ceramic=mat('Cargo enamel',(.104,.126,.146),.38)
texture(ceramic,(.102,.124,.144),(.12,.14,.163),1.2)
yellow=mat('Baked ochre service paint',(.47,.214,.036),.36)
rubber=mat('Compliant sealing ring',(.012,.016,.019),.06)
rubber.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.63
red=mat('Fleet | iron oxide red',(.32,.027,.012),.24)
ivory=mat('Fleet | ceramic stencil',(.72,.69,.57),.18)
texture(red,(.175,.022,.012),(.256,.034,.019),1.38)
texture(ivory,(.36,.35,.3),(.61,.597,.49),2.31)
cap=mat('Bead blasted end shells',(.136,.159,.181),.55)
texture(cap,(.208,.244,.276),(.256,.282,.303),1.42)
cap.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.31
rub=mat('Burnished traffic line',(.248,.248,.228),.81)
rub.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.317
spun=mat('Brushed replacement jacket',(.32,.37,.44),.695)
texture(spun,(.288,.355,.417),(.407,.447,.481),.42)
sill=mat('Cold worked rail steel',(.312,.308,.29),.62)
texture(sill,(.186,.193,.201),(.324,.32,.297),1.13)
sheath=mat('三体舰队 · 隔热陶金层',(.18,.207,.221),.42)
texture(sheath,(.117,.145,.178),(.162,.183,.208),.58)
# Sparse rectilinear thermal tile seams on the large dorsal ceramic surfaces
for smat in [sheath,armor]:
 group=smat.node_tree.nodes;ln=smat.node_tree.links.new;inputs=group['Principled BSDF'].inputs
 tex=group.new('ShaderNodeTexCoord')
 space=group.new('ShaderNodeVectorMath');space.operation='MULTIPLY';space.inputs[1].default_value=(.24,.095,.39)
 ln(tex.outputs['Object'],space.inputs[0])
 tiles=group.new('ShaderNodeTexVoronoi');tiles.inputs['Scale'].default_value=1.;tiles.inputs['Randomness'].default_value=.0
 ln(space.outputs[0],tiles.inputs[0])
 edges=group.new('ShaderNodeTexVoronoi');edges.feature='DISTANCE_TO_EDGE';edges.inputs['Scale'].default_value=1.;edges.inputs['Randomness'].default_value=0
 ln(space.outputs[0],edges.inputs[0])
 curve=group.new('ShaderNodeValToRGB');ln(edges.outputs['Distance'],curve.inputs[0])
 for e,l,v0 in zip(curve.color_ramp.elements,[.002,.017],[.64,1.]):e.position=l;e.color=(v0,v0,v0,1)
 toned=group.new('ShaderNodeMixRGB');toned.blend_type='MULTIPLY';toned.inputs[0].default_value=.113 if smat==sheath else .077
 ln(inputs['Base Color'].links[0].from_socket,toned.inputs[1]);ln(tiles.outputs['Color'],toned.inputs[2])
 lining=group.new('ShaderNodeMixRGB');lining.blend_type='MULTIPLY';lining.inputs[0].default_value=.71
 ln(toned.outputs[0],lining.inputs[1]);ln(curve.outputs[0],lining.inputs[2]);ln(lining.outputs[0],inputs['Base Color'])
 gloss=group.new('ShaderNodeMixRGB');gloss.inputs[0].default_value=.15 if smat==sheath else .095
 ln(inputs['Roughness'].links[0].from_socket,gloss.inputs[1]);ln(tiles.outputs['Color'],gloss.inputs[2]);ln(gloss.outputs[0],inputs['Roughness'])
aura=mat('三体舰队 · 霜蓝弧光',(.21,.71,1),0,2.1)
aur=aura.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for frame0,value in [(1,1.8),(300,3.25),(710,2.36),(1170,3.8),(1590,2.4),(1800,1.9)]:
 aur.default_value=value*.67
 aur.keyframe_insert('default_value',frame=frame0)
zones={}
def hull(i):
 V=[];F=[];I=[]
 M=[steel,dark,fire,bronze,ice,ember,port,scar,armor,slate,drive,shade,vessel,ceramic,yellow,rubber,red,ivory,cap,rub,spun,sill,sheath,aura]
 rng=r.Random(861+i);U=rng.uniform;C=rng.choice
 hero=i==0;big=i<=0
 smooth_faces=[]
 def beam(profile,a,bevel=.28):
  # Round only the shoulders of large chamfers, preserving planar centre faces.
  k=len(V)
  fillet=max(min(p[3],p[4]) for p in profile)>2.9 and profile[-1][0]-profile[0][0]>5
  n=32 if fillet else 8
  for y,x,z,w,h in profile:
   d=min(w,h)*bevel
   outline=[(w,h-d),(w-d,h),(-w+d,h),(-w,h-d),(-w,-h+d),(-w+d,-h),(w-d,-h),(w,-h+d)]
   for idx,(u,v) in enumerate(outline):
    if not fillet:V.append((x+u,y,z+v));continue
    left=Vector(outline[idx-1])-Vector((u,v));right=Vector(outline[(idx+1)%8])-Vector((u,v))
    distance=min(.415*min(left.length,right.length),2.35 if hero else .85)
    left.normalize();right.normalize()
    for t in [0,.33,.67,1]:
     offset=distance*((1-t)**2*left+t*t*right)
     V.append((x+u+offset.x,y,z+v+offset.y))
  j=k+n*(len(profile)-1)
  F.extend([tuple(range(k,k+n)),tuple(reversed(range(j,j+n)))]);I.extend([M.index(a)]*2)
  for u in range(k,j,n):
   for v in range(n):
    if fillet and v%4!=3:smooth_faces.append(len(F))
    p=u+v;q=u+(v+1)%n;F.append((p,p+n,q+n,q));I.append(M.index(a))
 def bar(y,Y,x,z,w,h,a):
  beam([(y,x,z,w,h),(Y,x,z,w,h)],a)
 def ring(x,y,z,rad,width,h,a,n=96):
  for j in range(n):
   A=tau*j/n;B=tau*(j+1)/n;k=len(V)
   for t in (A,B):
    for R,Z in [(rad-width,-h),(rad+width,-h),(rad+width,h),(rad-width,h)]:
     V.append((x+R*cos(t),y+R*sin(t),z+Z))
   for d in range(4):
    u=k+d;v=k+(d+1)%4;F.append((u,u+4,v+4,v));I.append(M.index(a))
 def lathe(x,y,z,profile,mat,vertical=False,N=32):
  if hero:N=64
  if role=='Supply' and N==32 and max(r0 for a0,r0 in profile)>6:N=80
  K=len(V)
  for ax,R in profile:
   for k in range(N):
    u=R*cos(tau*k/N);v=R*sin(tau*k/N)
    V.append((x+u,y-v,z+ax) if vertical else (x+u,y+ax,z+v))
  for k in range(len(profile)-1):
   for j in range(N):
    if abs(profile[k][0]-profile[k+1][0])>.01:smooth_faces.append(len(F))
    p=K+N*k+j;q=K+N*k+(j+1)%N
    F.append((p,p+N,q+N,q));I.append(M.index(mat))
 def tube(path,radius,a,N=10):
  start=len(V);points=list(map(Vector,path));axis=Vector((1,0,0))
  for n,p in enumerate(points):
   D=(points[min(n+1,len(points)-1)]-points[max(0,n-1)]).normalized()
   axis=(axis-D*axis.dot(D)).normalized();v=D.cross(axis)
   for u in range(N):
    A=tau*u/N;V.append(tuple(p+radius*(axis*cos(A)+v*sin(A))))
   if n:
    for u in range(N):
     k=start+(n-1)*N;f=k+u;g=k+(u+1)%N
     smooth_faces.append(len(F));F.append((f,g,g+N,f+N));I.append(M.index(a))
 def hub(side,depth,y,z,radius,material,segments=12):
  # Axial stepped flange with captive cap
  start=len(V)
  for offset,rr in [(-.34,1),(.09,1),(.21,.87),(.21,.65),(.32,.56)]:
   for m in range(segments):
    angle=side*m*tau/segments
    V.append((side*(depth+radius*offset),y+radius*rr*cos(angle),z+radius*rr*sin(angle)))
  for layer in range(4):
   for m in range(segments):
    u=start+segments*layer+m;v=start+segments*layer+(m+1)%segments
    F.append((u,v,v+segments,u+segments));I.append(M.index([slate,material,material,dark][layer]))
  F.append(tuple(range(start+4*segments,start+5*segments)));I.append(M.index(material))
 def engine(x,y,z,R):
  def shell(P,m):lathe(x,y,z,[(a*R,b*R) for a,b in P],m)
  shell([(-.45,.74),(-.52,.84),(-.51,.921),(-.47,.96),(-.38,.984),(.3,1.02),(.8,.97),(1.05,1),(3,.75)],slate)
  if role=='Supply' and R>8:
   shell([(-.52,.86),(-.523,.882),(-.516,.894)],rub)
   for m in range(44):
    a0=tau*m/44;px=x+.925*R*cos(a0);pz=z+.925*R*sin(a0)
    lathe(px,y,pz,[(-.52*R,0),(-.52*R,.157),(-.46*R,.16)],steel if m%5 else bronze,False,8)
   for val in [-.22,-.12,.39,.46,.74,1.14,1.21,1.33]:
    rad=1 if val<1 else 1-.13*(val-1)
    shell([(val,rad-.034),(val+.014,rad+.019),(val+.038,rad+.02),(val+.054,rad-.03)],bronze if val in [.74,-.12] else dark)
  for q in [-.37,.07,.61,.92]:
   shell([(q,.96),(q+.017,1.047),(q+.082,1.047),(q+.106,.96)],steel if q!=.61 else slate)
  if role=='Supply' or hero and R>8:
   for k in range(32):
    ang=k*tau/32
    X=x+R*.999*cos(ang);Z=z+R*.999*sin(ang)
    bar(y-.29*R,y+.55*R,X,Z,.031*R,.031*R,steel if k%4 else bronze)
    bar(y-.39*R,y-.31*R,X,Z,.045*R,.046*R,dark)
   for u in [-.41,.24,.48]:
    shell([(u,1.015),(u+.043,1.03)],bronze if u<0 else dark)
   shell([(-.515,.78),(-.53,.815),(-.515,.834)],bronze)
  shell([(-.51,.74),(-.15,.55)],bronze)
  shell([(-.25,0),(-.25,.62)],drive)
  shell([(-.27,.4),(-.27,.51)],ice)
  for q in range(12):
   t=tau*q/12;bar(y-.32*R,y+.86*R,x+R*cos(t),z+R*sin(t),R*.029,R*.031,armor)
 def crest(side,dep,t,z,h,number):
  # Three separated chevrons, baked mesh outlines on both hull sides
  def ink(points,paint=ivory):
   ids=[]
   for u,v in points:
    ids.append(len(V));V.append((side*dep,t+side*u*h,z+v*h))
   F.append(tuple(ids));I.append(M.index(paint))
  for m in range(3):
   th=tau*m/3
   ink([(u*cos(th)-v*sin(th),u*sin(th)+v*cos(th)) for u,v in [(-.182,.176),(0,.535),(.182,.176),(.062,.176),(0,.296),(-.062,.176)]])
  ink([(.077*cos(tau*m/8),.077*sin(tau*m/8)) for m in range(8)],red)
  strokes=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
  for j,ch in enumerate('%02d'%number):
   xx=.77+j*.61
   for c in strokes[int(ch)]:
    u,v,w,d=dict(a=(.21,.37,.38,.085),b=(.41,.19,.088,.31),c=(.41,-.19,.088,.31),d=(.21,-.37,.38,.085),e=(.01,-.19,.088,.31),f=(.01,.19,.088,.31),g=(.21,0,.38,.08))[c]
    if ch=='1':
     u=.21
     if c=='b':ink([(xx+.04,.27),(xx+.19,.41),(xx+.25,.32),(xx+.04,.16)])
    ink([(xx+u+du*w*.5,v+dv*d*.5) for du,dv in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 def crescent(x,t,z,k,theta0,theta1,rad,fac,depth,mat0,roll=.0,sweep=0):
  # Broken crescent ornaments. The local basis follows each arc in real 3D.
  count=max(3,int((theta1-theta0)*(1.48 if hero else .56)))
  for n in range(count+1):
   w=n/count;ang=radians(theta0+(theta1-theta0)*w)
   ct=cos(ang);st=sin(ang);p=len(V)
   for r1,h1 in [(-1,-.72),(-.72,-1),(.72,-1),(1,-.72),(1,.72),(.72,1),(-.72,1),(-1,.72)]:
    rr=rad+fac*r1*(.55+.45*sin(w*pi)**.54)
    u=rr*ct;v=rr*st
    V.append((x+k*(u*cos(roll)-v*sin(roll)),t+k*(depth*h1+sweep*st),z+k*(u*sin(roll)+v*cos(roll))))
   if n==0:F.append(tuple(reversed(range(p,p+8))));I.append(M.index(mat0))
   if n:
    for h0 in range(8):
     q0=p+h0;q1=p+(h0+1)%8
     if h0 in (1,3,5,7) and 1<n<count:smooth_faces.append(len(F))
     F.append((q1-8,q1,q0,q0-8));I.append(M.index(mat0))
   if n==count:F.append(tuple(range(p,p+8)));I.append(M.index(mat0))
 def build_mantle(x,t,z,k):
  if hero and k>1.3:
   # Broken mantle over the deck. Independent depth and slope on both sides.
   for sg in [-1,1]:
    def mantle(P,m):
     beam([(t+dy*k,x+sg*dx*k,z+dz*k,w*k,h*k) for dy,dx,dz,w,h in P],m,.46)
    mantle([(-65,6,-7,1,.5),(-46,12,-5,6,2),(-18,15,-3,12,5),(6,16,-3,11,5),(32,14,-4,6,3),(64,6,-8,1,.4)],slate)
    mantle([(-49,14,-5,2,1),(-26,18,-2,5,3),(-11,19,1,6,5),(4,19,2,5,4),(31,14,-2,3,2),(53,10,-6,1,.5)],armor)
    mantle([(-36,16,-1,.7,.4),(-19,17,5,5,3),(-7,17,9,4.2,5),(6,16,7,4,4),(28,12,3,2,2),(55,6,-2,.5,.23)],slate)
    mantle([(-32,15,1,1,.42),(-18,18,7,4,2.1),(-6,18,11,4.1,3),(3,17,9,3.5,2),(29,13,4,1.5,.6)],ceramic)
    # Sculpted side cheeks with flush pigment and recessed metal seams.
    pset=[(-39,16,-1,1.4,.6),(-28,19,2.25,3,2.25),(-14,22,6,3.42,3.24),(-5,22,7.5,3.85,3.72),(5,21,6.52,3.28,3.68),(20,16,3,1.91,1.68),(25,14,2,1,.6)]
    mantle(pset,slate)
    for n0,(p0,p1) in enumerate(zip(pset,pset[1:])):
     def panel(a,b,h,hh,extra,ds,material):
      points=[]
      for j0 in (a,b):
       dy,dx,dz,w0,h0=[v*(1-j0)+u*j0 for v,u in zip(p0,p1)]
       points.append((dy,dx+w0+extra,dz+h0*h,ds,h0*hh))
      mantle(points,material)
     panel(.021,.978,0,.482,.004,.15,armor if n0!=2 else sheath)
     panel(.047,.946,-.244,.084,.163,.046,red if n0 in [1,2,3] else sill)
     if n0 in [1,2,3,4]:
      panel(.083,.836,.17,.174,.174,.074,dark)
      for m0 in range(11 if n0==2 else 5):
       v=.132+m0*(.058 if n0==2 else .115)
       panel(v,v+.041,.17,.115,.26,.05,bronze if m0==0 else sill)
      for v in [.074,.89]:
       panel(v,v+.021,-.055,.072,.221,.07,ivory)
     if n0 in [1,4]:panel(.52,.65,-.226,.153,.23,.059,ivory)
    for d0 in (0,1,2):
     tube([(x+sg*k*(w+d0*.27),t+dy*k,z+k*(h-.28*d0)) for w,dy,h in [(18,-34,0),(21,-26,1),(23,-19,3),(23.3,-14,3.48),(23,-8,3.84),(23.4,3,3)]],k*.145,bronze if d0==1 else dark,10)
    mantle([(-13,15,5,4,3),(9,16,6,4,4),(24,14,7,2,2.2),(51,11,8,.82,.67),(55,11,8,.3,.21)],steel)
    mantle([(7,16,9,4,.57),(18,15,9,3,1.04),(33,13,9,1,.35),(46,12,9,.41,.18)],slate)
    for n in range(7):
     v=-13+2.5*n
     mantle([(v,24,2,.94,1.82),(v+1.89,24,2,.96,1.9)],dark)
     mantle([(v,25,2,.28,1.78),(v+.59,25,2,.32,1.82)],sill if n!=5 else bronze)
    for v0 in [-13.8,-5.1,3.3]:
     hub(sg,sg*x+(25.6 if v0<0 else 24.61)*k,t+v0*k,z+(6.01 if v0<-10 else 7.18)*k,.42*k,sill,12)
    # Interrupted service cowling near the deck, shadow gap and inset accents.
    mantle([(-44,18,-5,2,1),(-26,24,-2,3,2.2),(-12,25,-1,3,2.4),(5,25,-1,3,2.4),(22,18,-3,4,2.1),(37,16,-5,1,.6)],dark)
    for n0,(lo,hi) in enumerate([(-12,-8.4),(-8.2,-2),(-1.7,.5),(.71,4.91)]):
     mantle([(v,27.85,-1,.43,1.71) for v in (lo,hi)],slate if n0==1 else armor)
     mantle([(v,28.32,-1,.17,.94) for v in (lo+.23,hi-.23)],dark)
     for v in [lo+.47,hi-.86]:
      mantle([(v,28.51,-1,.16,.83),(v+.36,28.51,-1,.16,.84)],sill)
     if n0 in [0,1,3]:
      mantle([(v,28.51,-.68,.09,.126) for v in [lo+1,hi-1.03]],port if n0==1 else bronze)
    for n0 in range(8):
     v=-24+n0*1.39
     mantle([(q,25.85+.061*(q+24),.62+.091*(q+24),.85,.26) for q in [v,v+.85]],sill if n0!=5 else bronze)
    for v in [-5,1,4]:
     mantle([(v,18,12,1,.3),(v+1.23,18,11.83,1,.3)],sill)
    # The two interleaved skins have staggered ends and a dark reveal.
    first=len(V)
    def ridge(dy,a,b,rad,width,depth,m):
     crescent(x,t+dy*k,z+8*k,k,a if sg>0 else 180-b,b if sg>0 else 180-a,rad,width,depth,m)
    ridge(-6,-11,69,17.1,2.39,2.31,dark)
    for ix,(lo,hi) in enumerate([(-10,16),(17,42),(43,56),(57,69)]):
     ridge(-6,lo,hi,17.7,2.51,2.69,[armor,steel,armor,sheath][ix])
     ridge(-8.77,lo+1,hi-1,17.82,1.02,.15,slate)
     ridge(-8.93,lo+2,hi-2,17.64,.21,.073,aura if ix in (1,3) else rub)
     ridge(-5.81,lo+.6,lo+1.75,18.1,2.32,3.33,bronze if ix==1 else slate)
     for h0 in (2.9,4.35,5.8):
      ridge(-6,lo+h0,lo+h0+.53,19.91,.42,1.79,slate)
    ridge(5,-13,48,15.4,1.68,1.18,armor)
    ridge(3.76,7,46,15.22,.28,.14,slate)
    for j0 in range(first,len(V)):
     X,Y,Z=V[j0];h=(Z-z)/k-8
     V[j0]=(x+(X-x)*(1-.013*h),Y+k*h*(1.13 if Y<t else 1.51),z+(8+.948*h)*k)
   # A continuous dark keel and interrupted enamel along the raised deck line.
   beam([(t+dy*k,x,z+dz*k,w*k,h*k) for dy,dz,w,h in [(-42,-2,2,1),(-20,6,5,3),(0,13,4,7),(19,14,3,4),(47,15,1,1)]],dark,.5)
   for sg in [-1,1]:
    mantle([(-28,3,5,.6,.28),(-9,4,15,2,.89),(3,3,20,1.84,.82),(17,3,19,1.4,.51),(50,2,17,.55,.37)],sheath)
    mantle([(7,3,20,.49,.54),(15,3,19.6,.32,.3)],red)
    for n in range(7):
     v=3+n*2.31
     mantle([(v,3.3,18,.59,.58),(v+.68,3.3,18,.6,.61)],bronze if n==1 else steel)
  elif hero and k>.94:
   for sg in [-1,1]:
    for r0,r1 in [(-21,55),(125,201)]:
     crescent(x,t+sg*2*k,z+8*k,k,r0,r1,11.68,1.87,1.46,armor,.0,sg*7)
     crescent(x,t+(sg*2-1.51)*k,z+8*k,k,r0+19,r1-8,11.5,.42,.16,slate,.0,sg*7)
    beam([(t+dy*k,x+sg*dx*k,z+dz*k,w*k,h*k) for dy,dx,dz,w,h in [(-19,5,1,2,1),(-8,6,9,4,4),(7,5,14,3,3),(28,4,13,1.5,.5)]],slate,.51)
  elif role=='Escort' and i%2:
   for r0,r1 in [(-15,54),(126,195)]:
    crescent(x,t,z+6*k,k,r0,r1,14.31,2.31,2.9,slate,.0,12.0)
    crescent(x,t-2.97*k,z+6*k,k,r0+11,r1-5,14.31,.34,.16,aura,.0,12.0)
  # Two distinct nonfunctional, sculptural screen silhouettes
  if hero and (k<1.2):
   lathe(x,t,z,[(-6*k,12*k),(2*k,13*k),(3*k,11*k),(3*k,0)],slate,True,48)
   def skin(P,m):
    beam([(t+v*k,x+sg*d*k,z+q*k,w*k,h*k) for v,d,q,w,h in P],m,.61)
   if k>.94:
    for sg in [-1,1]:
     skin([(-24,6,-2,2,1),(-11,9,3,7,6),(7,9,4,6,6),(27,6,-2,1,1)],ceramic)
     skin([(-21,8,1,1,.8),(-4,10,10,6,2),(14,8,9,4,1.2),(22,7,4,1,.5)],spun)
     skin([(-6,14,6,.8,.6),(9,14,6,.8,.7)],bronze)
    lathe(x,t,z,[(2*k,8*k),(8*k,9*k),(14*k,7*k),(16*k,4*k),(16*k,0)],shade,True,40)
    for zz,r0,mat0 in [(10,10,steel),(12,9,bronze),(14,8,armor)]:
     ring(x,t,z+zz*k,r0*k,1.2*k,.48*k,mat0,48)
   else:
    for sg in [-1,1]:
     skin([(-21,4,-2,2,2),(-7,6,4,9,6),(12,6,4,7,5),(25,4,0,2,1)],slate)
     skin([(-15,9,4,2,.7),(2,11,8,6,1.3),(26,8,3,1,.4)],armor)
     for n0 in range(3):
      v=-8+5*n0
      skin([(v,5,9,4,.5),(v+2,5,10,5,.65)],steel)
    ring(x,t,z+9*k,6*k,.56*k,.41*k,bronze,32)
   return
  # Low faired deck surround. Vary the painted shoulder profiles by hull.
  if hero:
   for d0 in [-1,1]:
    def surround(values,material):
     beam([(t+dy*k,x+d0*dx*k,z+dz*k,w*k,h*k) for dy,dx,dz,w,h in values],material,.65)
    if k>1.2:
     surround([(-41,7,-5,4,1),(-23,10,-2,9,4),(-9,15,0,7,5),(10,15,0,7,4),(35,10,-4,3,1)],armor)
     surround([(-26,12,1,2,.3),(-10,15,5,3,.55),(9,15,4,2,.33)],slate)
     for m in range(6):
      v=-10+m*3
      surround([(v,18,4,2,.87),(v+1.65,18,4,2,.65)],steel if m!=1 else red)
    elif k>.8:
     surround([(-28,8,-4,2,1),(-16,11,-1,6,5),(12,10,-1,8,4),(23,11,-3,2,1)],steel)
    else:
     surround([(-21,6,-2,4,1),(-8,9,2,7,5),(3,9,1,8,4),(26,6,-3,3,1)],ceramic)
  # Nonfunctional sci-fi silhouette
  lathe(x,t,z,[(-6*k,14*k),(1*k,14*k),(4*k,12*k),(4*k,0)],slate,True,32)
  ring(x,t,z+3*k,12.3*k,.65*k,.64*k,steel,32)
  for sign in [-1,1]:
   beam([(t+dy*k,x+sign*dx*k,z+dz*k,w*k,h*k) for dy,dx,dz,w,h in [(-23,7,-2,5,2),(-11,10,2,6,5),(7,10,2,6,5),(28,10,-2,3,2)]],slate,.68)
   for m0 in range(7):
    y0=t+(-10+2.7*m0)*k
    bar(y0,y0+2*k,x+sign*12*k,z+6*k,3.4*k,1.3*k,steel if m0%3 else armor)
   for u0 in [-7,4]:
    hub(sign,sign*x+15.8*k,t+u0*k,z+2*k,1.6*k,steel,12)
  for s0 in [-1,1]:
   def part(P,m):beam([(t+dy*k,x+dx*s0*k,z+dz*k,w*k,h*k) for dy,dx,dz,w,h in P],m,.68)
   part([(-19,4,4,3,2),(-6,6,8,6,5),(6,6,8,5,5),(17,5,7,3,3)],armor)
   part([(4,5,9,3.3,2.7),(19,5,10,2.8,2),(39,4,12,1.62,1.18),(44,4,12.6,1,.49)],slate)
   part([(11,5,11.61,2,.24),(15,5,11.9,2.41,.21)],red)
   part([(-9,7,11,4,.9),(-4,7,13.1,4,.8),(3,7,13,3,.65)],steel)
   # Faceted ornamental skins for the fictional screen prop
   if k>1.3:
    part([(-24,5,5,1,.7),(-13,8,9,5,3),(-5,8,13,5.6,3),(7,7,13,4,2),(15,6,10,2,.7)],slate)
    part([(-26,5,4,1,.6),(-15,7,11,4,1.61),(-8,9,14,4,2.1),(1,9,15,3,1.7),(12,7,12,2,.75)],armor)
    for n1,(lo,hi) in enumerate([(-24,-16),(-15.8,-11),(-10.8,-8),(-7.82,-5),(-4.8,-2),(-1.8,.4)]):
     def line(v):
      a,b,c,e=((-26,5,4,1) if v<-15 else (-15,7,11,4) if v<-8 else (-8,9,14,4))
      A,B,C,E=((-15,7,11,4) if v<-15 else (-8,9,14,4) if v<-8 else (1,9,15,3))
      q=(v-a)/(A-a)
      return (v,b+(B-b)*q,c+(C-c)*q+1.61+.53*min(1,max(0,(v+15)/7)),.73*(e+(E-e)*q),.21)
     part([line(lo),line(hi)],slate if n1%3==2 else steel)
    part([(-21,7,6,1,.4),(-9,12,10,2,.64),(5,11,11,1,.45)],red)
    part([(-17,8,8,1,.6),(-10,11,9,1.6,.8),(-7,12,9,1.3,.6)],ceramic)
    for r0 in range(3):
     v=-14+1.51*r0
     part([(v,12.9,8.33,.52,.28),(v+.87,13,8.6,.47,.29)],port)
   elif role=='Strike' or k<.69:
    part([(-18,3,6,1,.7),(-5,5,10,6,3),(18,6,10,4,2),(30,5,11,2,.5)],ceramic)
    part([(-10,4,12,2,.43),(2,5,13,3,.4),(9,5,12.5,1,.4)],red)
   else:
    part([(-15,5,5,2,.4),(-4,10,10,4,2),(12,8,9,2,.4)],spun)
   for n0 in range(4):
    v=-8+n0*3
    part([(v,11,8,1.3,2),(v+2,11,8,1.3,2)],dark)
    part([(v,12.5,8,.4,1.7),(v+.76,12.5,8,.4,1.7)],bronze if n0==0 else steel)
   if k>1.3:
    part([(-30,4,4,1,.61),(-15,4,10,3,3),(1,3,15,2,2.6),(14,3,11,1,.38)],steel)
    part([(-11,7,12,1,.31),(-5,8,15.8,2,.31),(6,8,14.6,1,.27)],slate)
   part([(14,5,11,2.96,.73),(23,5,11.6,2.6,.6),(34,4,12.7,1.53,.32)],armor)
   part([(17,7.54,10,.25,.22),(29,6.23,11.12,.21,.15)],port)
   if hero and k>.78:
    part([(-21,6,7,.9,.42),(-12,10,10,2,.82),(-4,12,12,1.35,.68),(7,11,11,.6,.32)],red)
    part([(-10,13,9,.31,.38),(-4,13.7,10,.34,.29)],ice)
  bar(t-6*k,t+10*k,x,z+8*k,k*1.65,k*.88,port)
 def crown(x,t,z,k):
  head=len(V)
  build_mantle(x,t,z,k)
  name='舰背主造型' if hero and k>1.3 else '侧舷造型' if hero and abs(x)>1 else '舰背次级造型'
  zones.setdefault(i,[]).append((head,len(V),name+' · '+str(round(t))+(' L' if x<0 else ' R' if x>0 else ''),[]))
 def finish():
  # Hull maintenance panels fitted to planar quads, in the face's own tangent space.
  rc=r.Random(4061+i)
  for idx in range(len(F)):
   face=F[idx]
   if len(face)!=4 or M[I[idx]] not in (armor,steel,slate,ceramic,dark,sheath):continue
   p,q,u,v=[Vector(V[k]) for k in face]
   longest=max((q-p).length,(v-p).length)
   focal=hero and abs(p.x)<51 and 63<p.y<302 and p.z>54
   detail_first=len(V)
   if longest<(5.3 if focal else 19 if hero else 13):continue
   if (q-p).length<(v-p).length:p,q,u,v=q,u,v,p
   width=min((v-p).length,(u-q).length)
   if width<(1.56 if focal else 5.0 if hero else 3.8) or longest>435:continue
   normal=(q-p).cross(v-p).normalized()
   if abs(normal.y)>.83 or abs(normal.z)<.36 and abs(normal.x)<.73:continue
   if abs((u-p).dot(normal))>(1.25 if focal else .38) or rc.random()<(.04 if focal else .16):continue
   if hero and abs(p.x)>165 and p.y<185:continue
   def at(a,b):return p.lerp(q,a).lerp(v.lerp(u,a),b)
   def pad(a,b,c,d,base,height,finish):
    if b<=a or d<=c:return
    K=len(V)
    for offset,inset in [(base,0),(base+height,.021)]:
     for la,lb in [(a,c),(b,c),(b,d),(a,d)]:
      V.append(tuple(at(la+(a+b-2*la)*inset,lb+(c+d-2*lb)*inset)+normal*offset))
    F.append((K+4,K+5,K+6,K+7));I.append(M.index(finish))
    for m in range(4):
     r0=K+m;r1=K+(m+1)%4
     F.append((r0,r1,r1+4,r0+4));I.append(M.index(slate))
   count=min(9,max(1,round(longest/(8.1 if focal else 26 if hero else 15))))
   spans=[rc.uniform(.56,1.56) for _ in range(count)]
   for j0 in range(count):
    a=.04+.92*sum(spans[:j0])/sum(spans);b=a+.92*spans[j0]/sum(spans)
    if rc.random()<(.06 if focal else .27):continue
    tag=rc.random();dep=.154 if focal else .28 if hero else .11
    A=a+.02*(b-a);B=b-.02*(b-a);H=rc.choice([.38,.53,.71,.79])
    pad(A,B,.12,H,-.04,dep,rc.choice([slate,armor,ceramic,steel]) if tag>.28 else dark)
    if hero and normal.z>.19 and tag>.29 and width>4:
     worn=r.Random(6201+idx*31+j0)
     for i0 in range(5 if tag<.72 else 9):
      edgeV=(.12+.027*(H-.12)) if i0%3 else H-.028*(H-.12)
      w0=worn.uniform(.16,.72)
      x0=A+(B-A)*w0
      x1=x0+(B-A)*worn.uniform(.054,.18)
      thick=min(.024,worn.uniform(.06,.225)/width)
      pos=dep-.031+i0*.0012
      ids=[]
      for t0,b0 in [(x0,0),(.63*x0+.37*x1,-.74),(.39*x0+.61*x1,-.91),(x1,0),(.33*x0+.67*x1,.32),(.74*x0+.26*x1,.89)]:
       ids.append(len(V));V.append(tuple(at(t0,edgeV+b0*thick)+normal*pos))
      F.append(tuple(ids));I.append(M.index(worn.choice([scar,rub,sill,steel])))
    if tag>.53:
     for e in [A+.047*(B-A),B-.066*(B-A)]:
      pad(e,e+.012*(B-A),.15,H-.028,dep-.041,.032,dark)
      for v0 in [.17,H-.055]:
       pad(e-.015*(B-A),e+.024*(B-A),v0,v0+.026,dep-.024,.047,rub)
    if tag<.28:
     for j1 in range(6):
      a1=A+(.09+.14*j1)*(B-A)
      pad(a1,a1+.066*(B-A),.155,H-.045,dep-.08,dep*.9,steel)
    elif tag<.64:
     pad(A+.07*(B-A),A+.32*(B-A),.18,H-.06,dep-.07,dep*.6,slate)
     pad(A+.10*(B-A),A+.21*(B-A),.21,.246,dep*1.6-.1,.095,ivory)
    if H<.6:
     pad(A,B,.64,.718,-.02,dep*.78,dark)
     pad(A+.07*(B-A),B-.13*(B-A),.67,.69,dep*.78-.046,.063,bronze)
   if len(V)>detail_first:
    for a0,b0,name,extras in zones.get(i,[]):
     if a0<=face[0]<b0:
      extras.extend(range(detail_first,len(V)));break
  mesh=__import__('bpy').data.meshes.new(role);mesh.from_pydata(V,[],F)
  for a in M:mesh.materials.append(a)
  mesh.polygons.foreach_set('material_index',I);mesh.update()
  flags=[False]*len(F)
  for ix in smooth_faces:flags[ix]=True
  mesh.polygons.foreach_set('use_smooth',flags)
  return mesh
 if not hero:
  length={'Escort':186,'Strike':131,'Supply':207,'Watch':156}[role]
  wide={'Escort':18,'Strike':14,'Supply':26,'Watch':16}[role]
  y=-length*.5;w=wide
  beam([(y,0,0,.65*w,7),(y+22,0,0,w,11),(-y*.6,0,0,.65*w,8),(-y,0,0,w*(.45 if role=='Supply' else .12),3)],armor,.76)
  for side in (-1,1):
   x=side*w*.52
   bar(y-5,y+23,x,0,w*.33,6,dark)
   engine(x,y-8,0,min(w*.34,7))
   if role=='Strike':
    if i in (6,14,16):
     beam([(-67,side*35,21,2,.6),(-46,side*26,13,6,2.8),(19,side*10,5,6,4)],slate)
     bar(-52,-45,side*27,15,3,.51,red)
    beam([(y-14,side*56,-5,2,1),(y+13,side*28,0,26,3),(16,side*11,1,6,5)],steel)
    bar(y-11,y+24,side*24,0,4.6,5,slate)
    engine(side*24,y-12,0,4)
    beam([(y-18,side*43,7,1,1),(y+14,side*26,4,17,2),(32,side*10,2,2,1)],armor)
    beam([(-22,side*10,9,6,3),(12,side*9,9,8,5),(58,side*6,3,2,2)],steel,.87)
    bar(y+12,y+17,side*38,.6,9,2.3,bronze)
   if role=='Supply':
    engine(side*27,y-7,0,12)
    for m in range(15):
     ang=(m+.25)*tau/15
     xx=side*(27+11.96*cos(ang));zz=11.96*sin(ang)
     lathe(xx,-94,zz,[(-4.7,.142),(-1.45,.149),(-1.36,.209),(-.81,.21),(-.62,.14),(1.3,.14)],bronze if m%4==1 else steel,False,8)
    # Interrupted heat shields at the aft service deck
    for st0,stop0 in [(.14,1.09),(1.45,1.98),(2.63,3.2),(4.0,4.56),(5.17,5.49)]:
     # Shared arc vertices for continuous reflection across the protective skin
     steps=40
     last0=len(V)
     for k0 in range(steps+1):
      ang=st0+(stop0-st0)*k0/steps
      for pos0,rad in [(-4.2,12.3),(-3.62,12.8),(-3.45,12.819),(-.5,13.08),(1.6,13.134),(3,13.13),(5,12.99),(6.67,12.7),(7,12.03)]:
       V.append((side*(27+rad*cos(ang)),y-7+pos0+.77*sin(2*ang),rad*sin(ang)))
      if k0==0:continue
      for a2 in range(8):
       f0=last0+(k0-1)*9+a2
       if a2 not in (0,7):smooth_faces.append(len(F))
       F.append(tuple([f0,f0+1,f0+10,f0+9][::side]));I.append(M.index(slate if a2 in (0,7) else steel if st0<1 else ceramic))
    beam([(32,side*17,0,21,16),(66,side*15,0,19,14),(81,side*13,0,16,12),(97,side*10,1,12,8),(107,side*7,1,7,4),(110,side*5,1,5,2)],slate,.71)
    for up0 in [-1,1]:
     beam([(65,side*30,up0*6,4,3),(78,side*26,up0*6,4,3.8),(95,side*17,up0*4,5,2.9),(108,side*9,up0*2,3,1)],ceramic,.64)
     beam([(68,side*32,up0*3,2,.5),(84,side*27,up0*2.6,2.1,.7),(100,side*18,up0*2,1,.3)],steel)
    for m0 in range(8):
     v=75+m0*3.6
     beam([(v,side*(31-(v-75)*.48),0,1.26,1.5),(v+3.3,side*(29.45-(v-75)*.48),0,1.22,1.38)],dark)
     if m0 in (0,2,3,6):bar(v+.3,v+1,side*(32.2-(v-75)*.48),.35,.16,.19,port)
    # Backbone, transfer lines and variable length cargo cradles
    bar(-88,68,side*21,0,9,8,slate)
    for z in [-10,10]:
     bar(-85,62,side*16,z,3,2,steel)
     for u in [0,3]:
      lathe(side*(17+u),0,z*1.34,[(-84,1.1),(42,1.1)],bronze if u else steel)
     for p0 in [-84,32]:
      bar(p0-2,p0+4,side*18,z*1.29,5,3,slate)
      bar(p0-2.4,p0+1,side*18,z*1.46,4,.6,armor)
     for p0 in [-76,-61,-34,-23,0,21]:
      bar(p0,p0+1,side*18,z*1.34,5,1.45,dark)
      for u in [0,3]:
       lathe(side*(17+u),p0,z*1.34,[(-.35,1.15),(0,1.58),(1,1.58),(1.2,1.11)],steel,False,12)
     for u in [0,3]:
      X=side*(17+u)
      for py in [-78,-57,-22,27]:
       lathe(X,py,z*1.34,[(-1.8,1.07),(-1.32,1.46),(-.42,1.46),(-.31,1.19),(.33,1.19),(.47,1.46),(1.26,1.46),(1.8,1.07)],steel,False,20)
       lathe(X,py,z*1.34,[(-.33,1.29),(.3,1.29)],rubber,False,16)
      bar(39,45,X,z*1.21,1.52,2.95,slate)
      lathe(X,39,z*1.34,[(-1.6,1.1),(-.93,1.45),(1,1.45)],bronze,False,20)
    for k in range(20):
     v=-80+5.5*k
     bar(v,v+5.28,side*7,11.1,6.8,.48,slate if k%5 else steel)
     bar(v+.2,v+5,side*10,11.76,2.7,.32,armor)
     if k%4:
      for m in range(4):bar(v+.4+m,v+.93+m,side*4,11.8,2.6,.34,dark)
    t=-80
    for j,span in enumerate([(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]):
     end=t+span-3
     x=side*32
     tank=(j+i+(side==1))%3!=0
     R=14 if tank else 12
     for p0 in [t+3,end-4]:
      bar(p0,p0+2,side*27,0,17,5,dark)
      for k in [-1,1]:
       beam([(p0-1,side*15,k*10,2,2),(p0+4,side*32,k*15,2,1.5)],steel)
     if tank:
      dome=[(0,0),(0,7),(.37,8.65),(1.06,10.41),(2.1,12.03),(3.32,13.11),(4.57,13.73),(6,R)]
      lathe(x,t,0,dome,cap,False,80)
      lathe(x,t,0,[(6,R),(span-9,R)],(spun if (i+j)%2 else vessel),False,80)
      lathe(x,end,0,[(-p,q) for p,q in dome[::-1]],cap,False,80)
      # Broken longitudinal jacket seams and a satin repair panel
      for a0,a1 in [(.18,.198),(.81,.84),(1.06,1.082),(-.95,-.924),(-.35,-.32)]:
       for p0,p1 in [(t+6.8,(t+end)/2-.35),((t+end)/2+.35,end-6.8)]:
        q0=len(V)
        for v0,ang in [(p0,a0),(p0,a1),(p1,a1),(p1,a0)]:
         V.append((x+side*14.046*cos(ang),v0,14.046*sin(ang)))
        F.append(tuple(range(q0,q0+4))[::-side]);I.append(M.index(slate))
      if (i+j)%2 and span>=25:
       for az in [.28,.32]:
        for m0 in range(6):
         angle=az+.089*m0
         g0=len(V)
         for yy,ang in [(t+7,angle),(t+7,angle+.043),(t+8,angle+.043),(t+8,angle)]:
          V.append((x+side*14.085*cos(ang),yy,14.085*sin(ang)))
         F.append(tuple(range(g0,g0+4))[::-side]);I.append(M.index(steel if m0!=3 else bronze))
      if (i+j)%2==0:
       for py in [t+8,end-8]:
        lathe(x,py,0,[(-.38,14.01),(-.32,14.11),(.27,14.11),(.38,14.01)],rub,False,64)
      if span>44:
       for ang in [.56,.624]:
        xx=x+side*15.18*cos(ang);zz=15.18*sin(ang)
        lathe(xx,t,zz,[(5,.32),(span-8,.32)],bronze if ang>.6 else steel,False,12)
        for v0 in [t+6,end-6,(t+end)*.5]:
         bar(v0-.41,v0+.41,xx-side*.52,zz-.36,1.04,.95,slate)
      if span>30:
       for ang in [1.185,1.228]:
        lathe(x+side*14.09*cos(ang),t,14.09*sin(ang),[(6,.165),(span-9,.165)],slate,False,10)
      for py in [t+3.35,end-3.35]:
       lathe(x,py,0,[(-.14,13.02),(0,13.33),(.19,13.37),(.34,13.06)],slate,False,64)
      for p0 in [t+5,end-6]:
       lathe(x,p0,0,[(-.6,13.6),(0,15),(1.8,15),(2.3,13.6)],slate)
       lathe(x,p0,0,[(.2,15.08),(.65,15.08)],bronze)
       for h0 in range(16):
        ang=h0*tau/16;xx=x+15.1*cos(ang);zz=15.1*sin(ang)
        bar(p0+.22,p0+1.26,xx,zz,.258,.263,steel)
        bar(p0+.47,p0+.94,xx+.22*cos(ang),zz+.22*sin(ang),.17,.16,dark)
      mid=(t+end)/2
      for py in [t+1.6,end-1.6]:
       lathe(x,py,0,[(-.64,10.8),(-.49,11.55),(.49,11.55),(.64,10.8)],rubber,False,48)
      for h in [0,1]:
       y0=mid-2+h*4;dz=h*1.04
       tube([(side*47,y0,2),(side*47.8,y0,3),(side*47.8,y0,5.4+dz),(side*47.45,y0,6.4+dz),(side*45.6,y0,8.3+dz),(side*43,y0,11.3+dz),(side*40,y0,13.3+dz),(side*37,y0,14.5+dz),(side*34,y0,14.5+dz),(side*32,y0,13.45)],.249,steel if h else bronze)
       lathe(side*47.8,y0,4, [(-.61,.41),(-.42,.64),(.42,.64),(.59,.41)],slate,True,12)
       lathe(side*34,y0,14, [(-1,.87),(.1,1.11),(.55,1.11),(.88,.63)],steel,True,16)
      for d0 in [mid-1.3,mid+1.3]:
       lathe(x,d0,0,[(-.24,13.94),(0,14.18),(.32,14.18),(.4,13.94)],slate,False,48)
      for k in [-1,1]:
       for p0 in [t+6,end-7]:
        bar(p0-1,p0+1,side*45,k*6,1.45,1.35,steel)
        bar(p0-.47,p0+.47,side*46.46,k*6,.12,.55,bronze)
       for u in ([0] if span>28 else []):
        lathe(side*44,t,k*(7.6+u*.75),[(5,.26),(span-8,.26)],bronze if u else dark,False,10)
       bar(t+4,end-4,side*45,k*6,.49,.54,slate)
      for k in [-1,1]:
       for v in [t+6,end-6]:
        bar(v-1,v+1,side*45.8,k*6,1.08,1.04,slate)
        for n0 in range(3):
         bar(v-.76+n0*.55,v-.48+n0*.55,side*46.94,k*6,.15,.82,steel)
       for n0 in range(2):
        beam([(v,side*xx,k*(2.1+.86*n0),.23,.22) for v,xx in [(t+3,45),(t+7,46.3),(mid-2,46.3),(mid,47)]],bronze if n0 else steel)
       bar(mid+2,end-4,side*46.1,k*2,.42,.57,slate)
       bar(mid+2.5,end-5,side*46.55,k*2,.14,.16,scar)
      bar(mid-3,mid+3,side*46,0,.74,3.2,dark)
      bar(mid-2.6,mid+2.6,side*46.8,0,.3,2.8,steel)
      for m in range(5):bar(mid-2.1+m,mid-1.62+m,side*47.13,0,.1,1.92,slate)
      for v in [t+5.6,end-5.4]:
       hub(side,47.25,v,0,1.55,slate,16)
       hub(side,47.7,v,0,.88,steel,8)
       for k in [-1,1]:
        bar(v-.6,v+.6,side*46.9,k*2.85,.55,1.8,steel)
        hub(side,47.5,v,k*3,.6,bronze,8)
      for m in range(4):
       hub(side,47.23,mid+(-1 if m%2 else 1)*2.21,(-1 if m<2 else 1)*2.32,.26,scar,6)
      bar(t+5,end-5,side*32,14,3,.8,slate)
      for k in range(3):bar(t+6+k*2,t+7+k*2,side*32,15,2,.3,steel)
     else:
      beam([(t,x,0,9,8),(t+4,x,0,13,12),(end-4,x,0,13,12),(end,x,0,9,8)],slate,.72)
      # staggered ribbed freight doors with narrow seals and inset service sockets
      pack=r.Random(i*918+j*251+side)
      for sign in [-1,1]:
       bar(t+2,end-2,side*43,sign*9.6,1.85,1.24,dark)
       for el in [-1,1]:
        bar(t+3,end-3,side*44.8,sign*9.6+el*1.16,.24,.11,steel)
       for u in range(17):
        v=t+3.45+u*(span-10)/17
        bar(v,v+.31,side*44.9,sign*9.6,.22,1.16,steel if u%4 else bronze)
        if (u+i+j)%7==0:bar(v+.32,v+.96,side*44.72,sign*9.6,.25,.14,port)
      left=t+4.2
      parts=max(3,int((end-t)/6));widths=[pack.uniform(.78,1.42) for _ in range(parts)]
      for nn,wd in enumerate(widths):
       right=left+(end-t-8.4)*wd/sum(widths)
       for sig in [-1,1]:
        z0=sig*3.96
        bar(left,right-.12,side*45,z0,.35,3.74,pack.choice([ceramic,armor,slate,ceramic]))
        bar(left+.18,right-.33,side*45.39,z0,.105,3.39,dark)
        bar(left+.25,right-.4,side*45.52,z0,.12,3.26,steel if (nn+sig+j)%4==0 else ceramic)
        bar(left+.5,left+1,side*45.71,z0-sig*2.51,.09,.14,ivory)
        if (nn+j+sig)%3==1:
         for step0 in range(5):
          bar(left+.63,right-.81,side*45.71,z0+.3+step0*.38,.108,.12,slate)
        for dy in [.52,right-left-.76]:
         hub(side,45.69,left+dy,z0+sig*2.9,.122,rub,6)
       left=right
      for sign in [-1,1]:
       for z1 in [.43,7.85]:
        bar(t+3.5,end-3.5,side*45.81,sign*z1,.27,.19,slate)
       bar(t+2.6,end-2.6,side*32,sign*12,8,.61,ceramic)
      for u in [t+3.65,end-3.65,(t+end)/2]:
       bar(u-.36,u+.36,side*45.46,0,.6,8.12,slate)
       for v in [-7.8,-.2,7.8]:
        hub(side,46.26,u,v,.49,steel,12)
        hub(side,46.44,u,v,.226,dark,6)
      for sign0 in [-1,1]:
       end0=t+3.45 if sign0<0 else end-3.45
       for up1 in [-1,1]:
        # corner shoes over door junctions
        beam([(end0-1.71,side*45.1,up1*7.5,.67,.53),(end0-.51,side*45.91,up1*7.5,.78,1.37),(end0+1.9,side*46.2,up1*7.5,.41,.62)],steel,.6)
        hub(side,46.65,end0+.4,up1*7.55,.28,rub,8)
      for p0 in [t+4.9,end-5.8]:
       for sig in [-1,1]:
        bar(p0,p0+.68,side*45.93,sig*4,.19,2.67,steel)
        for dz in [-1.8,.72]:
         bar(p0+.16,p0+.44,side*46.18,sig*4+dz,.06,.39,bronze)
      if i==8 and j==0:
       for top0 in [-1,1]:
        beam([(t+3,side*44,top0*10,1.72,.2),(t+9,side*44,top0*10,1.9,1.05),(t+17,side*44,top0*10,1.9,1.05),(t+18,side*44,top0*10,1.66,.51)],slate,.67)
        for m0 in range(6):
         bar(t+10+m0,t+10.56+m0,side*45.97,top0*10,.17,.83,steel if m0%3 else bronze)
       for q1 in range(3):
        v=t+6+q1*1.33
        bar(v,v+.66,side*45.78,5.78,.09,.74,ivory if q1<2 else red)
       for sig in [-1,1]:
        beam([(t+4,side*46.49,sig*7.5,.14,.16),((t+end)*.5,side*46.5,sig*.72,.14,.2),(end-4,side*46.49,sig*7.5,.18,.24)],steel)
     # Service retrofits follow the individual ship and cargo station
     if tank and (i+j)%2 and span>29:
      for sign in [-1,1]:
       depth=side*46.6
       beam([(t+3,depth,sign*6,1,1),(t+7,depth,sign*6,1.2,3.2),(end-6,depth,sign*6,1.2,3.2),(end-2,depth,sign*6,1,1)],ceramic,.6)
       for u0 in [t+7,end-7]:
        bar(u0-.36,u0+.36,side*47.88,sign*6,.15,2.45,bronze)
        hub(side,48.1,u0,sign*6,.45,scar,6)
     if not tank and i in [9]:
      for wz in [-1,1]:
       bar(t+3,end-3,side*46.2,wz*6,.65,1.24,slate)
       for m in range(5):
        dy=(end-t-6)/5;p1=t+3+m*dy
        bar(p1+.1,p1+dy-.1,side*47.3,wz*6,.25,.79,steel if m!=2 else bronze)
      for v0 in [t+5,end-5]:
       bar(v0-1,v0+1,side*47,0,.94,8.6,slate)
       for wz in [-1,1]:hub(side,48,v0,wz*6.3,.81,steel)
     t+=span
    for z in [-1,1]:
     beam([(-96,side*25,z*9,6,3),(-78,side*32,z*17,9,1.2),(-47,side*32,z*17,9,1.24),(-24,side*29,z*14,4,1)],steel)
     beam([(26,side*29,z*14,4,1),(51,side*26,z*18,12,1.2),(66,side*21,z*17,12,1.4),(76,side*18,z*16,10,1.22),(95,side*10,z*9,5,.7)],armor)
    for k in range(6):
     t0=52+4*k
     bar(t0,t0+3,side*(35-k),0,3.7,10,slate if k!=2 else bronze)
     bar(t0+.23,t0+2.8,side*(38.74-k),0,.18,8.2,dark)
     for m0 in range(9):
      bar(t0+.37,t0+2.6,side*(38.94-k),-7+1.75*m0,.13,.38,steel if m0%3 else ceramic)
    # Bridge facets, glazing, service trunks and split radiator vanes
    beam([(17,side*6,12,5,1),(38,side*8,18,8,5),(61,side*7,19,7,5),(90,side*4,13,4,1)],slate,.68)
    for k in [0,1]:
     z=20+4*k
     beam([(27+k*6,side*7,z-3,6,1),(39+k*4,side*8,z,9,1.5),(61-k*5,side*7,z,8,1.45),(78-8*k,side*4,z-4,4,1)],armor,.8)
     for m in range(11-4*k):
      v=40+4*k+m*1.84
      bar(v,v+1.45,side*(16-.15*m),z-1.72,.25,.32,port if m%4 else shade)
    for v in [35,61]:
     for m in range(6):
      bar(v+m,v+.72+m,side*10,22.7,4,.43,steel if m%2 else dark)
    for m in range(7):
     bar(42+2*m,43.65+2*m,side*8,25.7,5,.48,steel if m%3 else slate)
    if i==17:
     if side>0:
      lathe(0,51,25,[(0,8),(2,8),(2.4,6),(3,7),(5,6.7),(8,4),(9,0)],ceramic,True,40)
      ring(0,51,27.4,7.3,.45,.29,bronze,40)
     bar(37,60,side*11,25.7,1.4,1.2,slate)
    if i==9:
     beam([(30,side*8,22,2,1),(45,side*8,27,4,3),(60,side*8,26,3,1)],slate)
    for m in range({8:3,9:1,17:0,18:2}[i]):
     zz=35.2-1.7*m if side>0 else 32+m*.7
     py=46.5+4*m;cx=side*(4+1.26*m)
     lathe(cx,py,0,[(25,.96),(26.35,.96),(26.5,.76),(26.7,.54),(28,.42),(zz-.46,.103),(zz,.098)],slate,True,12)
     for v0 in [26.76,27.7,zz-.53]:
      lathe(cx,py,0,[(v0,.5 if v0<28 else .149),(v0+.21,.48 if v0<28 else .142)],steel,True,12)
     for d0 in [-1,1]:
      beam([(py-1.86,cx+1.18*d0,26,.14,.21),(py,cx,28.4,.14,.2)],steel)
     if m==0 and side>0:bar(py-.092,py+.092,cx,zz,.106,.115,ember)
    # Stepped cowling shoulders, thermal breaks and recessed vents
    for z0 in [-1,1]:
     for row0 in [0,1]:
      ww=side*(29-4.7*row0)
      beam([(49,ww,z0*18.7,2,.26),(57,ww,z0*19.22,3,.51),(78,ww-side*7,z0*17.77,2.45,.65),(92,ww-side*12,z0*13.15,1,.24)],slate if row0 else steel)
     for m0 in range(7):
      v=60+2.17*m0
      bar(v,v+1.46,side*(33-(v-60)*.34),z0*(19.43-(v-60)*.08),1.94,.28,ceramic if m0%3 else steel)
     for m0 in range(5):
      p0=-70+19*m0
      for w0 in [18.46,21.5]:
       lathe(side*w0,p0,z0*14.27,[(-6,.139),(13,.139)],rub,False,8)
      for offset in [-4,3]:
       bar(p0+offset,p0+offset+.48,side*18.63,z0*14.38,2.88,.36,slate)
       bar(p0+offset+.09,p0+offset+.31,side*18.63,z0*14.79,2.43,.11,steel)
    for u,v,cx,zz in [(-76,-49,32,19),(52,72,24,20)]:
     for sign in [-1,1]:
      bar(u,v,side*cx,zz*sign,7,.56,dark)
      for m in range(12):
       p0=u+m*(v-u)/12
       bar(p0,p0+(v-u)/16,side*cx,(zz+.67)*sign,6.3,.38,slate)
      for k in [-1,1]:
       bar(u-1,v+1,side*(cx+7*k),sign*(zz+.5),.56,.7,steel)
    for m in range(12):
     ang=m*tau/12
     bar(-100,-80,side*27+11*cos(ang),11*sin(ang),.46,.47,slate if m%3 else bronze)
   if role=='Escort':
    variant=(i-1)%4
    if variant in (0,3):
     beam([(y-28,side*30,2,4,4),(y+6,side*28,3,10,9),(-13,side*24,2,9,8),(42,side*16,2,4,3)],steel,.65)
     engine(side*31,y-29,2,4.3)
     for j in range(5):
      t=-82+j*12
      bar(t,t+10,side*(33-j),4,4,6,armor if j!=i%5 else bronze)
    if variant==1:
     beam([(-40,side*9,8,7,6),(-12,side*9,18,9,6),(13,side*8,17,8,6),(56,side*5,6,3,2)],steel,.77)
     for j in range(4):
      bar(-17+j*6,-13+j*6,side*9,25,7,1.7,slate)
    if variant==2:
     beam([(-11,side*19,3,9,7),(33,side*17,4,9,8),(95,side*9,1,4,4),(108,side*8,0,3,2)],armor,.55)
     bar(-6,39,side*17,11,3,2,bronze)
    if variant==3:
     beam([(-57,side*15,11,6,3),(-32,side*13,29,4,5),(-17,side*12,29,4,4),(9,side*12,9,5,3)],slate)
     bar(-36,-15,side*13,34,4,1.8,steel)
    for j in range(8):
     t=-65+10*j
     bar(t,t+8,side*26,1,4,3.7,slate)
     bar(t+1,t+7,side*30,1,.2,.72,bronze)
     for q in [1,6]:bar(t+q,t+q+1,side*29.7,1,1,4,steel)
    beam([(y-21,side*24,1,6,5),(y+16,side*23,0,10,8),(33,side*14,0,8,6),(75,side*7,0,2,2)],slate)
    engine(side*24,y-23,1,6.2)
    for k in range(8):
     t=y+5+7*k
     beam([(t,side*9,0,3,6),(t+3,side*24,0,3,6)],steel)
    high=[13,17,12,21][variant]+U(-1,1)
    beam([(-52,side*18,6,4,4),(-31,side*16,high,3,4),(-16,side*16,high-1,3,4),(11,side*13,6,5,3)],slate)
    for j in range(6):
     t=-49+9*j;z=6+(high-6)*min(1,(t+52)/21,(12-t)/28)
     bar(t,t+7,side*16,z,3.95,3.2,C([steel,armor,bronze]))
     beam([(t,side*16,7,1.1,2),(t+4,side*16,z,1.1,1)],steel)
    for j in range(17):
     t=-75+6*j
     x=side*(23-9*j/17)
     bar(t,t+5.65,x,6,7,U(1.4,3.6),C([slate,armor,steel]))
     bar(t,t+1,x+side*7,2,.65,3,bronze)
    for j in range(4):
     bar(-35,-12,side*(13+j*1.5),high+3,.43,.65,steel)
    # recessed observation strip, split upper bridge and stiffeners
    for deck in range([1,2,1,3][variant]):
     y0=-48+deck*6
     z=10+deck*3.9
     beam([(y0,side*14,z,4,1.4),(y0+5,side*14,z,8,1.6),(-6-deck*3,side*12,z,7,1.6),(7-deck*4,side*10,z,2,.75)],armor,.72)
     bar(y0+5,-8-deck*3,side*20,z-1.68,1,1,dark)
     for k in range(6):
      t=y0+6+k*3
      bar(t,t+1.65,side*21.08,z-1.7,.13,.26,port if (k+i)%3 else dark)
    for j in range(28):
     t=-83+5*j
     X=side*(29.8-14.5*(j/28)**1.58)
     bar(t,t+4.8,X,0,1.75,4.5,C([armor,steel,slate]))
     bar(t,t+4.4,X+side*1.85,.45,.32,.54,dark)
     if (j+i)%6==0:bar(t,t+1,X+side*2.22,.46,.19,.28,ice)
    for j in range(3):
     bar(-33+j*4,-32+j*4,side*16,high+1,.46,U(3,7),steel)
    bar(y+13,54,side*14,1,6,4,steel)
   if role=='Watch':
    bar(-20,14,side*11,17,3,11,slate)
    bar(-5,3,side*25,25,23,2,steel)
   for j in range(42):
    t=U(y+10,-y*.7)
    bar(t,t+U(1,12),U(-w*.5,w*.5),8,U(.5,2),U(.5,3),C([steel,slate,dark]))
   for j in range(10):bar(y+20+j*8,y+21+j*8,side*w*.79,4,.7,.55,ice)
  if role=='Watch':
   ring(0,0,26,46,6,3,armor);ring(0,0,29,46,1,1,bronze)
   lathe(0,0,24,[(0,23),(6,22),(15,13),(16,0)],armor,True,48)
   ring(0,0,33,19,1.3,1.2,slate)
   for j in range(24):
    t=j*tau/24
    bar(46*sin(t)-2,46*sin(t)+2,46*cos(t),30,2,.9,slate if j%3 else port)
   bar(-49,49,0,25,3,2,dark);bar(-16,16,0,27,12,6,armor)
  if role in ['Escort','Strike']:
   crown(0,15 if role=='Escort' else -9,10,.84 if role=='Escort' else .63)
  for side in [-1,1]:
   if role=='Supply':
    # Painted identification along the upper cargo spine
    beam([(v,side*36,16,w,h) for v,w,h in [(-83,2,1),(-76,5,3.3),(-49,5,3.3),(-38,1,1)]],slate,.56)
    crest(side,41.045,-68 if side>0 else -62,16,4.13,i+1)
    for t0,w0,m0 in [(-56,1,ivory),(-54,3.6,red),(-75,2,red)]:
     bar(t0,t0+w0,side*41.03,16,.026,2.04,m0)
    for t0 in [-75,-71,-57,-50]:
     for z0 in [13.65,18.35]:hub(side,41.06,t0,z0,.24,steel,6)
   else:
    x0={'Escort':31,'Strike':23,'Watch':14}[role]
    bar(-52,-26,side*(x0-1),2,3.1,4,slate)
    bar(-51,-48,side*(x0+2.12),2,.045,3.1,red)
    bar(-47,-30,side*(x0+2.1),2,.05,3.5,slate)
    crest(side,x0+2.19,-42 if side>0 else -35,2,5.9,i+1)
  return finish()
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
     pattern=[1.63,.58,.92,1.29,.68,1.71,.47,.85]
     spans=[pattern[(m+int(a*10)+int(up<0)*3)%len(pattern)] for m in range(count)]
     t=a+(b-a)*sum(spans[:j])/sum(spans);u=t+(b-a)*spans[j]*.978/sum(spans)
     q=U(.25,2.6);stagger=U(-.6,1.8)
     beam([edge(t),edge(t+.0006,q,.72),edge(u-.0006,q*.84,stagger),edge(u)],(lambda a:red if (.20<t<.245 or .628<t<.65) else ivory if .65<=t<.668 else sheath if a==armor and j%3 else a)(C([armor]*4+[slate,steel,bronze])),.64)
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
   x=side*W*(.148+.252*j);z=(1-j)*H*.072;y=-68+3*j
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
  for sign in [-1,1]:
   for j in range(12):
    t=-147+11*j
    cx=side*(141+min(7,j*1.6))
    z=sign*min(34,29.7+j*.96)
    bar(t,t+10.82,cx,z,22,.46,steel if j%3 else armor)
    for u in [-1,1]:
     bar(t+.2,t+10.65,cx+u*19,z+sign*.48,.36,.11,slate)
    if j%4==1:
     bar(t+1,t+9,cx,z+sign*.5,12,.23,slate)
     for m in range(8):bar(t+1.3+m*.95,t+1.84+m*.95,cx,z+sign*.83,11,.14,dark)
  # Twin deck bays with open lateral galleries
  for up in [-1,1]:
   beam([(-158,side*141,up*22,32,6),(-104,side*148,up*25,42,9),(180,side*144,up*25,41,9),(315,side*108,up*19,28,7),(416,side*85,up*15,9,4)],armor,.67)
   for j in range(33):
    y=-122+j*9
    bar(y,y+8.7,side*149,up*33,33,U(.7,2.2),C([steel,slate,armor]))
    bar(y,y+8,side*184,up*23,2,5,slate)
    for k in range(4):
     bar(y+2*k,y+2*k+1.2,side*186,up*23,.5,.55,port if j%4 else dark)
   for idx in [0,2,4,7,8,11]:bar(-127+idx*28,-110+idx*28,side*167,up*16,.47,.3,port)
  bar(-147,220,side*110,0,8,22,dark)
  bar(-143,210,side*150,0,34,1.3,slate)
  for j in range(12):
   y=-133+j*28
   bar(y,y+3,side*173,0,3,18,steel)
   bar(y,y+2,side*177,0,.6,12,bronze)
   for k in [-1,1]:
    bar(y+4,y+23,side*134,k*8,12,6,shade)
    bar(y+5,y+22,side*146,k*11,.46,.6,port)
  for j in range(2):
   x=side*(125+j*33)
   bar(-163,-135,x,0,15,21,dark)
   if j==1:
    # Close the service bulkhead between the hangar sill and drive cowling
    for z1,z2 in [(-18,-12),(-11.8,-2),(-1.8,4.4),(4.6,16.4)]:
     z0=(z1+z2)/2
     bar(-161.2,-136.2,side*173.12,z0,.74,(z2-z1)*.5,slate)
     bar(-159.85,-137.8,side*173.9,z0,.22,(z2-z1)*.41,ceramic if z0<0 else steel)
     for t1 in [-158.9,-139.5]:
      for offset in [-.33,.33]:hub(side,174.21,t1,z0+(z2-z1)*offset,.29,rub,8)
    for t1 in [-161,-155.8,-137.25]:
     beam([(t1,side*173.9,0,1.32,17),(t1+.83,side*174.31,0,1.49,18),(t1+1.47,side*173.65,0,1.07,17)],armor)
     for z0 in [-13,-3,6,14]:bar(t1-.14,t1+1.65,side*175.29,z0,.65,.54,steel)
    bar(-153,-139,side*174.4,9,.59,5.4,dark)
    for m in range(9):
     v=-152.3+m*1.42
     beam([(v,side*175.1,9,.34,4.63),(v+.56,side*175.63,9,.45,4.31)],slate if m%3 else steel)
    for k1 in range(3):
     t1=-153.3+k1*1.68
     tube([(side*174.0,t1,-14),(side*175.85,t1,-12),(side*176,t1,-6.7),(side*176,t1+1.72,-4),(side*176,t1+9,-4),(side*174,t1+10,-4)],.43 if k1==1 else .34,bronze if k1==1 else steel)
    for u1 in [-12,-8]:
     bar(-154.6,-148.8,side*176.33,u1,.63,.46,dark)
     bar(-154.4,-149,side*176.94,u1,.12,.17,rub)
    bar(-147,-139,side*174.76,-10,.61,3.67,dark)
    bar(-146.7,-139.3,side*175.47,-10,.35,3.32,armor)
    bar(-145.8,-144.3,side*175.93,-8.53,.15,.43,ivory)
    for m in range(4):
     v=-146.2+m*1.58
     bar(v,v+.66,side*175.88,-11.8,.123,.42,slate)
    bar(-152.5,-142,side*174.3,1,.47,.98,shade)
    for v in [-152,-149,-146]:
     bar(v,v+2.13,side*174.83,1,.18,.25,port if v==-152 else bronze)
    bar(-157.4,-153,side*176,15,.65,.24,slate)
   for k in [-1,1]:
    engine(x,-173,k*12,10.9)
  for j in range(11):
   y=-137+28*j
   if j in (0,3,7,10):beam([(y,side*175,-14,1,1),(y+24,side*175,14,1,1)],steel)
   for z in [-14,14]:
    bar(y+2,y+26,side*179,z,1.5,1,slate)
    if (j,z) in [(0,14),(2,-14),(4,14),(8,-14),(10,14)]:bar(y+5,y+7,side*180,z,.8,.4,ember)
   if j in (1,9):
    x=side*(173 if j==1 else 163)
    beam([(y+3,x,5,3,1.7),(y+11,x,5,4,2.3),(y+17,x,5,3,1.6),(y+23,x,5,1,.4)],armor,.72)
    for sign in [-1,1]:
     beam([(y+2,x+sign*7,4,1,.42),(y+7,x+sign*5,4,4,.68),(y+16,x+sign*2,5,1,.45)],steel)
     engine(x+sign*2,y+3,5,1.18) if j!=1 else lathe(x+sign*2,y+3,5,[(-.35,0),(-.35,.82),(-.46,1.15),(.8,1.16)],slate)
     bar(y+6,y+15,x+sign*3,2.4,.51,1.25,bronze)
    beam([(y+11,x,7,1,.21),(y+14,x,7,1.75,1),(y+18,x,6.6,1,.12)],shade)
    for sign in [-1,1]:
     for m in range(5):
      v=y+5+m*2
      bar(v,v+1.85,x+sign*3.36,5,.65,.88,slate if m%3 else steel)
      bar(v+.1,v+.6,x+sign*4,5,.15,.24,bronze)
     bar(y+5,y+14,x+sign*2,2,.45,.38,dark)
     bar(y+6,y+8,x+sign*5,5,.39,.19,port)
    for m in range(3):bar(y+9+m,y+9.55+m,x,7.1,1.6,.2,slate)
    if j==1:
     # Servicing trolley and a pair of sagging umbilicals attached to the docked craft
     for h in [0,1]:
      t=y+12+h*3
      beam([(t+u*1.43,side*(177.3+u*.78),5.4-2.18*sin(pi*u/7),.22,.22) for u in range(8)],bronze if h else dark)
      hub(side,183.02,t+10,5.4,.46,steel)
     bar(y+19,y+27,side*181.6,2.15,2.2,.5,slate)
     bar(y+21,y+26,side*181.75,4.6,1.72,2.1,yellow)
     bar(y+21.3,y+25.8,side*183.5,4.63,.25,1.57,steel)
     for h in range(3):
      t=y+20+h*2.9
      bar(t,t+.45,side*183.75,2.77,.15,.33,yellow)
     for h in range(4):bar(y+21.6+h,y+22.14+h,side*183.79,4.1,.1,.75,dark)
     for t in [y+20,y+25.7]:
      hub(side,183.8,t,2.05,.78,steel)
     for h in range(2):
      t=y+12+3*h
      hub(side,177.1,t,5.4,.96,dark)
      hub(side,177.43,t,5.4,.71,scar)
      bar(t-.7,t+.7,side*177.16,4.11,.36,.24,yellow)
     for h in range(2):
      z0=1.4
      bar(y+7,y+28,side*(178.8+3*h),z0,.56,.095,dark)
      for u in range(17):
       t=y+7.2+u*1.19
       bar(t,t+.8+.28*sin(u),side*(178.8+3*h+.12*sin(u)),z0+.105,.25,.035,scar if u%5 else steel)
     for n0 in range(2):
      yy=y+20.2+n0*5
      bar(yy,yy+.59,side*183.52,4.29,.37,1.52,slate)
      for hh in [3.27,5.36]:hub(side,183.92,yy+.26,hh,.23,scar,6)
     for h in range(11):
      t=y+7+h*1.86
      bar(t,t+1.68,side*184.53,.4,.19,.57,slate if h%2 else yellow)
      bar(t+.11,t+.66,side*184.75,.71,.055,.081,scar if h%3 else dark)
     bar(y+21.8,y+23.9,side*183.84,5.65,.12,.18,ember)
     bar(y+22,y+23,side*181,8.4,.3,2.3,slate)
     bar(y+21,y+24,side*181,10.6,1.2,.45,steel)
     bar(y+21.2,y+23.8,side*180.46,10.13,.63,.16,ice)
   # Recessed service walk, asymmetric transfer bays and small task lamps
   rng1=r.Random(8776+j+side)
   for level in [-1,1]:
    if level<0 and j in [2,5,8] or level>0 and j in [1,3,8,9]:continue
    kx=rng1.choice([159,162,167,170])
    deck=6.7 if level==1 else -8.7
    span1=rng1.choice([10,14,18,22])
    y1=y+rng1.choice([5,7,9])
    bar(y1,y1+span1,side*(kx-4),deck,5,.24,steel)
    bar(y1,y1+span1,side*(kx-3.5),deck-.62,4,.42,dark)
    for zz in [.94,1.92]:
     bar(y1,y1+span1,side*(kx+1),deck+zz,.115,.088,bronze if zz<1 else steel)
    for m in range(0,span1,3):
     bar(y1+m,y1+m+.19,side*(kx+1),deck+1,.13,1,steel)
    for m in range(rng1.choice([2,4,5])):
     y2=y1+1+m*1.66
     h1=rng1.uniform(.59,1.58)
     bar(y2,y2+1.46,side*(kx-1.1),deck+h1,1.28,h1,ceramic if m%3 else bronze)
     bar(y2+.19,y2+1.21,side*(kx+.21),deck+h1,.062,.24,ivory if m%2 else slate)
    for m in range(2 if span1>15 else 1):
     v=y1+span1-2-m*4
     bar(v,v+.49,side*(kx-2),deck+2.33,.31,2.33,slate)
     bar(v-.52,v+1,side*kx,deck+4.5,2.53,.21,steel)
     bar(v-.26,v+.69,side*(kx+2.1),deck+4.23,.52,.15,ice if j in (0,4,6,7) else port)
    if j in (0,4,6,7):
     for h1 in range(7):
      bar(y1+span1-3.1,y1+span1-.67,side*(kx+1.1),deck-h1*.76,.14,.11,steel)
     for u in [-3.1,-.78]:
      bar(y1+span1+u,y1+span1+u+.19,side*(kx+1.1),deck-2.35,.16,2.63,bronze)
   # Gallery hatches, articulated loaders, overhead utility runs
   if j in (3,6,8,10):
    bottom={3:2,6:6,8:10,10:1}[j]
    bar(y+5,y+30,side*170,(15+bottom)/2,1,(15-bottom)/2,dark)
    for k in range(bottom,15,2):
     bar(y+5,y+30,side*171.2,k+.83,.56,.79,slate if k!=bottom else steel)
    bar(y+6,y+28,side*172,bottom,.38,.33,bronze)
   if j in (2,4,5,9):
    for k in [0,1]:
     bar(y+6,y+28,side*(168+8*k),13,1.25,.74,steel)
    p0=y+(12 if j==4 else 20)
    bar(p0-2,p0+2,side*172,12,6,.8,slate)
    ex=183 if j==4 else 171
    beam([(p0-1,side*173,12,.86,1),(p0+4,side*ex,9,.9,1)],bronze)
    beam([(p0-4,side*ex,6,.7,.65),(p0+4,side*ex,9,.86,.92)],steel)
    lathe(side*ex,p0-4,6,[(-1,1.35),(1,1.35)],dark)
    bar(p0-5,p0-3,side*ex,4,1.25,1.25,bronze)
    bar(p0-5,p0-3,side*(ex+1.3),4,.1,.23,port)
   if j in (0,4,6,7):
    for k in range([2,1,3][j%3]):
     t=y+7+k*6
     bar(t,t+5,side*165,-7,6,4,slate)
     bar(t+.3,t+4.7,side*171,-7,.3,3,steel)
     for u in [.7,3.8]:bar(t+u,t+u+.37,side*165,-7,6.8,4.3,bronze)
   for z in [-11,1.55]:
    for X in [155,171]:
     bar(y+1,y+25,side*X,z,.33,.26,scar)
    for k in range(8):
     bar(y+k*3,y+k*3+1,side*163,z,7,.18,dark)
   for k in range([2,5,3,0][j%4]):
    t=y+3+k*4
    bar(t,t+.45,side*180,12,1.3,1,bronze)
   for k in range(12):
    z=U(19,25);t=y+U(2,23)
    bar(t,t+U(.1,2.1),side*186.04,z,.085,U(.03,.11),C([scar,dark,bronze]))
  for up in [-1,1]:
   for j in range(42):
    y=-152+7.75*j
    x=min(190,173+(y+158)*.305)-max(0,y+104)*.019
    z=up*(23+min(2,(y+158)*.041))
    if j in ([1,2,13,19,20,29,32,39] if up>0 else [4,10,11,14,21,27,28,33,40]):
     bar(y+.45,y+6.26,side*(x+1.67),z,.14,2.5,dark)
     bar(y+.7,y+6.07,side*(x+1.84),z,.14,2.24,slate)
     for k in range(7):
      bar(y+.8+k*.69,y+1+k*.69,side*(x+2.01),z,.15,1.69,steel)
    for k in range(13 if j in (4,8,10,22,34) else 4):
     t=y+U(.2,6.6)
     bar(t,t+U(.05,1),side*(x+1.565),z+up*C([-3.1,3.25])+U(-.4,.4),.032,U(.012,.083),C([bronze,dark,scar]))
  for j in range(11):
   y=-133+j*28
   if j in (1,2,4,9):
    # Metal rub at gate feet and guide rail edges
    for cnt in range(2):
     p1=y+5+cnt*20
     bar(p1-.55,p1+.65,side*182,1.6,2.37,.33,dark)
     bar(p1-.27,p1+.42,side*182,1.99,2.28,.13,scar)
    for n0 in range(17):
     p1=y+5+n0*1.21
     if n0%5!=2:bar(p1,p1+.62+.34*sin(n0),side*184.39,-.69+.1*sin(n0),.09,.092,rub if n0%5 else dark)
   if j in (0,1,3,4,6,7,9):
    a0=y+(6 if j%3 else 16)
    b0=a0+(8 if j%2 else 11)
    bar(a0,b0,side*184.49,1.55,1.09,.16,slate)
    for n0 in range(5):
     v0=a0+(b0-a0)*n0/4
     bar(v0-.088,v0+.087,side*185.41,2.43,.09,.88,steel)
     bar(v0-.22,v0+.21,side*185.41,1.8,.2,.24,bronze)
    for h0 in [2.32,3.31]:bar(a0,b0,side*185.41,h0,.08,.088,yellow if j==1 else sill)
    for n0 in range(9):
     v0=a0+(b0-a0)*n0/9
     bar(v0,v0+.41,side*184.47,1.731,.81,.04,rub if n0%3 else steel)
    for m0 in range(2):
     beam([(a0+(b0-a0)*u/18,side*(184.98+.24*m0),1.48-(2.4+.37*m0)*sin(pi*u/18),.102,.102) for u in range(19)],dark if m0 else bronze)
   if j in (1,4,5,8):
    for v0 in [y+6,y+7.82]:
     bar(v0,v0+.16,side*180.2,7.12,.155,5.3,sill)
    for u0 in range(11):
     bar(y+6,y+8,side*180.31,2.15+u0,.089,.087,bronze if u0%4 else steel)
   # Segmented sliding thresholds, local clamping pads and rail scuffs
   for sign in [-1,1]:
    x=side*(177 if sign>0 else 176)
    for u in [0,1]:
     z=sign*(1.53+u*11.9)
     bar(y+5,y+29,x,z,.38,.42,dark)
     for m in [6,15,27]:
      bar(y+m,y+m+1,x,z,.59,.58,steel)
   for m in range(5):
    t=y+4+5.55*m
    bar(t,t+5.38,side*184.1,0,.24,1.15,steel if (m+j)%4 else slate)
    bar(t+.2,t+5.1,side*184.38,.12,.08,.28,dark)
    if m in [0,4]:bar(t+.4,t+1.5,side*184.5,.14,.08,.15,port if j in [1,2,4,9] else bronze)
    for u in range(3):
     bar(t+.12+u*.55,t+.43+u*.55,side*183,1.36,.91,.06,scar if u==2 else bronze)
   bar(y+1,y+3,side*178,12,3,.88,slate)
   if j in (0,3,5,8,10):
    bar(y+.5,y+2.6,side*177,0,1.28,13,slate)
    for d0 in [-1,1]:
     beam([(y+1,side*177,d0*7,.7,.8),(y+8,side*177,d0*13,.72,.74)],armor)
   if j in [1,4,9]:
    rngwear=r.Random(606+j+side)
    for m in range(46 if j==1 else 20):
     p0=y+rngwear.uniform(5,25)
     ht=rngwear.choice([-.78,.97,1.16])+rngwear.uniform(-.14,.14)
     bar(p0,p0+rngwear.uniform(.19,2.53),side*184.36,ht,.06,rngwear.uniform(.028,.104),rngwear.choice([scar,steel,dark,dark]))
    for h in [0,1]:
     for m in range(11):
      t=y+4+m*1.88
      bar(t,t+1.4,side*(179.6+2*h+.075*sin(m)),1.38,.12,.027,scar if m%4 else dark)
    for t in [y+2,y+26]:
     bar(t,t+1.13,side*182,1.62,2,.29,bronze)
     hub(side,184.1,t+.55,1.65,.34,steel,6)
   if j in [1,4,9]:
    for n0 in range(7):
     p0=y+6+n0*3.44
     bar(p0,p0+2.74,side*184.24,1.19,.4,.17,steel if n0%3 else dark)
     bar(p0+.2,p0+1.9,side*184.61,1.34,.13,.05,scar)
   for h0 in [-9,-5,4,9]:
    bar(y-.24,y+3.2,side*176,h0,.78,.61,slate)
    bar(y+.29,y+2.65,side*176.8,h0,.16,.37,steel)
   for m in range(3):
    x=side*(177.6+m*.48)
    beam([(y+2+u*1.82,x,12.5-(1.1+(j%3)*.55)*sin(pi*u/14),.17,.19) for u in range(15)],bronze if m==1 else dark)
   if j in (0,5,8):
    top={0:-7.4,5:-2.2,8:-6.1}[j]
    bar(y+4,y+27,side*172,(top-14)/2,2,(top+14)/2,dark)
    for idx in range(int(top+14)):
     bar(y+4.2,y+26.6,side*174,-13.5+idx,.44,.42,slate if idx%3 else steel)
    bar(y+4,y+27,side*174.6,top,.52,.64,steel)
    for t0 in [y+5,y+25]:bar(t0,t0+1.2,side*175,top,.36,.31,yellow)
   if j in (2,4,6,9):
    for d0 in [0,1]:
     t=y+6+13*d0
     bar(t,t+1,side*180,-6,1.32,5,slate)
     bar(t+.2,t+.82,side*181.4,-6,.25,4,steel)
    bar(y+6,y+20,side*181,-10,1.4,.6,steel)
    for u in range(7):
     t=y+6+2*u
     bar(t,t+1.2,side*182.4,-10,.15,.39,bronze if u%2==0 else dark)
    for u in range({2:0,4:2,6:3,9:1}[j]):
     t=y+7+3.3*u
     bar(t,t+3,side*180,-8,1.8,1.5,slate if u==1 else armor)
     bar(t+.27,t+2.74,side*181.85,-8,.1,.84,dark)
   if j in (1,2,4,9):
    for m in range(22):
     t=y+5+(m*7.233)%21
     bar(t,t+.33+(m%7)*.28,side*(180+3*sin(m*2)),1.34,.046,.035,scar if m%2 else dark)
   # Contact marks follow real sill edges, interrupted at each plate break.
   wear_rng=r.Random(7101+side*471+j*37)
   Rw=wear_rng.uniform
   def chip(x,y,z,length,thickness,dy,a):
    pts=[(0,0),(.17,-.65),(.45,-.44),(.72,-.83),(1,0),(.56,.42),(.28,1)]
    ids=[]
    for f,q in pts:
     ids.append(len(V));V.append((side*x,y+f*length,z+f*dy+q*thickness))
    F.append(tuple(ids[::side]));I.append(M.index(a))
   if j in [1,2,4,9]:
    # Chipped threshold paint follows the directions of traffic
    for m0 in range(5):
     p0=y+4+5.55*m0
     if j!=1 and m0 in (1,2,3):
      bar(p0,p0+5.38,side*184.54,-.16,.195,.79,bronze if j==9 else yellow)
      for n0 in range(8):
       yy=p0+Rw(.12,4.1)
       chip(184.79,yy,Rw(-.82,.5),Rw(.28,1.26),Rw(.074,.32),Rw(-.32,.25),wear_rng.choice([slate,rub,dark]))
     for n0 in range(3):
      xx=177.7+1.69*n0
      bar(p0,p0+5.22,side*xx,1.367,.68,.055,dark if m0 in (1,3) else slate)
      for s0 in range(4):
       yy=p0+Rw(.15,1.64)
       bar(yy,yy+Rw(1.9,3.46),side*(xx+Rw(-.48,.48)),1.438,Rw(.044,.166),.013,wear_rng.choice([scar,steel,rub]))
    for t0 in [y+.05,y+27.95]:
     bar(t0,t0+2.85,side*177.73,6.8,.36,4.21,slate)
     for n0 in range(12):
      chip(178.16,t0+Rw(.04,1.52),Rw(3.08,10.3),Rw(.18,1.21),Rw(.074,.21),Rw(-.56,.43),wear_rng.choice([rub,scar,dark]))
   if j in (1,2,4,9):
    # Scuffed, camera-facing bevel of the rail interrupts the dark deck channel.
    rr=r.Random(414+j)
    ramp0=y+3.7; ramp1=y+27
    def edge_strip(a,b,off,th,metal,depth=0):
     ids=[]
     for yy,dd in [(a,off),(b,off),(b,off+th),(a,off+th)]:
      ids.append(len(V));V.append((side*(185.94-dd*.6+depth),yy,1.02+dd+depth*.6))
     F.append(tuple(ids[::side]));I.append(M.index(metal))
    bar(ramp0,ramp1,side*184.09,1.16,1.6,.85,slate)
    for base in [ramp0,ramp0+11.81]:
     edge_strip(base,base+11.52,0,1.15,slate)
     heavy=(j==1 or (j==2 and base==ramp0) or (j==4 and base>ramp0))
     # Pressure varies at the ends of a carriage run. Broken longitudinal islands.
     for n0 in range(5 if heavy else 2):
      length=rr.uniform(7.8,11.1) if heavy else rr.uniform(4.5,8.6)
      start0=base+rr.uniform(.18,11.2-length)
      centre=rr.uniform(.28,.85)
      width0=rr.uniform(.047,.135)
      depth0=.046+n0*.019
      outline=[]
      for ix0 in range(17):
       u0=ix0/16
       p0=start0+length*u0
       mid0=centre+.072*sin(u0*6+n0)
       w0=width0*rr.uniform(.42,1.19)*(.1+.9*sin(pi*u0)**.58)
       for s0 in [-1,1]:
        dd=mid0+s0*w0
        outline.append(len(V));V.append((side*(185.94-dd*.6+depth0),p0,1.02+dd+depth0*.6))
      for off in range(0,32,2):
       F.append(tuple(outline[off+h0] for h0 in [0,2,3,1])[::side]);I.append(M.index([slate,rub,steel,sill,rub][n0]))
     for tr in range(11 if heavy else 5):
      a0=base+rr.uniform(.2,10.35)
      edge_strip(a0,min(base+11.3,a0+rr.uniform(.13,2.82)),rr.uniform(.13,.98),rr.uniform(.027,.075),rr.choice([sill,steel,dark]),.144+.0008*tr)
    if j==1 or j==4:
     for delta in [0,.25]:
      edge_strip(y+5.72,y+20.7,delta+.11,.083,steel if delta else rub,.169)
     for s0 in range(7):
      p1=y+rr.uniform(9,24)
      chip(185.86,p1,1.18+rr.uniform(-.08,.08),rr.uniform(.4,1.5),rr.uniform(.044,.108),rr.uniform(-.11,.16),rub)
    for yy in [y+4,y+26]:
     bar(yy,yy+.67,side*185.36,1.42,.71,.87,slate)
     hub(side,186.07,yy+.33,1.44,.31,steel,8)
    # Fine brush lines cut across the broader rubbed patches
    for n1 in range(5):
     upper=rr.uniform(.086,.976)
     left0=y+rr.uniform(3.8,9.1)
     length0=rr.uniform(11.3,17.9)
     for m1 in range(9):
      if rr.random()<.14:continue
      p11=left0+length0*m1/9
      edge_strip(p11,p11+length0/9,upper+.013*sin(m1+n1),rr.uniform(.039,.107),sill if n1 in [0,2] else dark,.18+n1*.011)
    # Twin guide paths. Service lanes extend out of occupied bays.
    for m0 in (0,1):
     p0=y+7.1+m0*13.2
     bar(p0,p0+2.65,side*172,1.56,12.2,.143,slate)
     for offset in [.49,1.42,2.1]:
      bar(p0+offset,p0+offset+.21,side*173.6,1.755,10.1,.035,rub)
     bar(p0-.3,p0+2.96,side*184.61,.12,.59,1.54,slate)
     for dz in [-1.12,1.24]:
      bar(p0-.12,p0+2.8,side*185.26,dz,.13,.21,rub)
     for m1 in range(18):
      chip(185.28,p0+Rw(.08,1.83),Rw(-1.16,1.22),Rw(.07,.62),Rw(.052,.118),Rw(-.83,.12),wear_rng.choice([scar,rub,steel,dark]))
    for m0 in range(3):
     start=y+8.75+m0*4.4
     bar(start,start+4.3,side*184.52,-1.05,.28,.21,slate)
     for h in [0,1]:
      chip(184.85,start+.11,-1.08+.12*h,3.92-Rw(.12,.8),.079,Rw(-.09,.09),rub if h else scar)
   if j in [1,2,4,5,9]:
    for m0 in range(5):
     base=y+4+m0*5.55
     for z0 in [-.92,.86]:
      chip(184.372,base+.18,z0,Rw(2.1,4.98),Rw(.1,.26),Rw(-.1,.1),dark)
      for n0 in range(6):
       chip(184.41,base+Rw(.22,3.32),z0+Rw(-.14,.17),Rw(.36,1.83),Rw(.026,.135),Rw(-.12,.11),wear_rng.choice([scar,rub,steel]))
    for cc in [1,27]:
     t0=y+cc
     for zz in [-9,-5,4,9]:
      for n0 in range(5):
       chip(177.02,t0+Rw(-.32,.63),zz+Rw(-.29,.28),Rw(.14,.78),.068,Rw(-.29,.18),wear_rng.choice([rub,scar,dark]))
   if j==1:
    for n0 in range(32):
     chip(183.79,y+17.5+Rw(.1,3.78),Rw(3.14,5.62),Rw(.12,.59),Rw(.026,.085),Rw(-.15,.15),wear_rng.choice([dark,rub,bronze]))
    for m0 in [0,2,4,6,8,10]:
     for n0 in range(6):
      chip(184.78,y+3.1+m0*1.86+Rw(0,.94),Rw(.05,.85),Rw(.16,.68),.079,Rw(-.18,.18),wear_rng.choice([rub,steel,dark]))
  # Return rail, deployed service gantry and dock umbilicals
  for j in [2,5,8]:
   y=-137+28*j
   for t in [y+4,y+19]:
    bar(t,t+2,side*165,-13,17,1.5,slate)
    bar(t+.2,t+1.8,side*175,-11,10,1,bronze)
    bar(t+.5,t+1.5,side*185,-10,4,.47,scar)
   reach=193 if j==2 else 174
   bar(y+3,y+21,side*reach,-10.4,2.4,.65,steel)
   for k in range(6):
    bar(y+4+k*2.65,y+5+k*2.65,side*(reach+2.4),-10.4,.22,.54,bronze if k%2 else dark)
   if j==2:
    for t in [y+6,y+16]:
     bar(t,t+2,side*191,-7,1.3,3.8,bronze)
     bar(t,t+2,side*186,-3.8,6,1.1,steel)
     bar(t,t+.5,side*192,-2.4,.7,.4,ember)
   for k in range(3):
    xx=side*(178+k*1.4)
    beam([(y+1+n*1.5,xx,-3-5*sin(pi*n/14),.24,.24) for n in range(15)],bronze if k==1 else dark)
  # Service skin: follow tapered hardpoints across the bay mouth.
  for up in [-1,1]:
   for j in range(42):
    y=-152+7.75*j
    x=min(190,173+(y+158)*.305)-max(0,y+104)*.019
    z=up*(23+min(2,(y+158)*.041))
    bar(y,y+7.62,side*(x-.15),z,1.7,4.6,C([armor]*5+[steel,slate]))
    bar(y+.13,y+7.27,side*(x+1.55),z+up*3.6,.12,.17,scar)
    for k in range(3):
     t=y+.42+k*3.21
     if (j+int(up)+k)%5:bar(t,t+.19,side*(x+1.6),z-up*2.8,.16,.16,slate if j%4 else steel)
    if j in ([8,9,11,16,22,26] if up<0 else [13,16,24,27,36]):
     for q in [1,6]:
      for n0 in range(9):
       chip(x+1.62,y+q+Rw(-.53,.4),z-up*2.8+Rw(-.51,.49),Rw(.21,1),Rw(.035,.124),Rw(-.4,.3),wear_rng.choice([slate,rub,dark]))
    if j in ([2,9,20,23,36] if up>0 else [4,6,13,24,29,39]):
     for k in range(8):bar(y+.45+k*.83,y+.88+k*.83,side*(x+1.6),z,.26,1.88,dark)
    if j in ((4,5,11,23,35) if up>0 else (8,12,15,18,38)):
     bar(y+.52,y+7.13,side*(x+1.6),z,.13,.86,bronze)
   for start,stop,kind in ([(-47,-23,0),(7,37,1),(49,61,2),(92,119,0)] if up>0 else [(-118,-98,1),(-74,-49,2),(-19,9,0),(35,64,1),(112,132,2)]):
    xx=min(190,173+(start+158)*.305)-max(0,start+104)*.019
    zz=up*25
    bar(start,stop,side*(xx+2),zz,1.26,4.64,slate)
    if kind==0:
     for u0 in range(3):
      bar(start+.6,stop-.5,side*(xx+3.24),zz+2.35*(u0-1),.36,.56,bronze if u0==1 else steel)
     for py in [start+2,stop-3]:
      bar(py,py+1.18,side*(xx+3.6),zz,.43,3.71,armor)
    elif kind==1:
     for u0 in range(2):
      t0=start+(stop-start)*.5*u0
      beam([(v,side*(xx+3.5),zz,.61,h) for v,h in [(t0+.19,2.7),(t0+1.55,4.1),(t0+(stop-start)*.5-.23,4.1)]],ceramic if not u0 else armor)
      bar(t0+1.6,t0+4,side*(xx+4.2),zz+2,.14,.34,ivory)
    else:
     bar(start+.4,stop-.4,side*(xx+3.27),zz,.17,3.1,shade)
     for k0 in range(4):bar(start+.8,stop-.8,side*(xx+3.6),zz-2.4+k0*1.54,.33,.44,steel)
   for j in range(16):
    y=-94+16*j
    bar(y,y+15.75,side*186.7,up*27,.9,2.5,armor if j%5 else steel)
    bar(y,y+15.75,side*187.64,up*25,.16,.19,scar)
    for k in [1,14]:
     hub(side,187.64,y+k,up*27,.164,slate,8)
    for k in range(9):
     t=y+U(.3,13);bar(t,t+U(.14,2),side*187.66,up*U(24.7,26),.09,.045,C([dark,scar]))
   for j in range(18):
    y=-101+j*15
    # raised edge caps with narrow polished return
    bar(y,y+14.8,side*184.9,up*30.1,.94,.91,C([steel,slate,armor]))
    bar(y+.12,y+14.73,side*185.87,up*30.3,.09,.09,scar)
    for k in range(2):
     t=y+1.3+k*11
     bar(t,t+.46,side*185.94,up*29.9,.18,.25,dark)
    for k in range(16):
     t=y+U(.3,13)
     bar(t,t+U(.3,1.23),side*185.87,up*U(29.5,30.55),.06,.038,C([bronze,scar,dark]))
  for j in range(4):
   y=-96+72*j
   for k in range(9):
    bar(y+k*5,y+k*5+3.6,side*149,35,15,.55,slate)
   bar(y-1,y+46,side*130,35,1,.5,bronze)
  # Paired box trusses keyed into the side channels.
  for up in [-1,1]:
   for a0,b0 in [(.029,.159),(.165,cut-.01),(cut+.008,.73),(.747,.915)]:
    def track(t,depth,width,zoff,half):
     w,h=dims(t)
     return (t*L,side*(w+depth),up*(h*zoff),width,half)
    phase=int(a0*100)+int(up>0)*3+int(side<0)*2
    for level in [.145,.51]:
     sections=max(3,int((b0-a0)*L/34))
     for ix in range(sections):
      u0=a0+(b0-a0)*ix/sections;u1=a0+(b0-a0)*(ix+1)/sections
      alloy=[slate,steel,ceramic,slate,steel][(ix+int(level*10))%5]
      beam([track(v,3.4,2.7,level,1.55) for v in [u0,u1]],alloy)
      beam([track(v,6.2,.45,level,.41) for v in [u0+.0004,u1-.0004]],steel if ix%4 else scar)
      beam([track(v,3.63,3.26,level,1.78) for v in [u0,u0+.0015]],slate)
    n=max(4,int((b0-a0)*L/22))
    for k in range(n):
     def station(m):
      return a0+(b0-a0)*(m+(.23*sin(m*1.71+phase) if 0<m<n else 0))/n
     t=station(k);u=station(k+1)
     high=.49 if k%2 else .17
     if .486<t<.555 or .68<t<.718 or .348<t<.381 or .601<t<.659:continue
     beam([track(t,3.2,1.7,high,1.22),track(u,3.2,1.7,.66-high,1.22)],bronze if k%5==0 else slate)
     beam([track(t,3.9,2.45,high,2),track(t+.002,3.9,2.45,high,2)],steel)
     if (k+phase)%7==3:beam([track(t,6.35,.57,.15,.46),track(t+.006,6.35,.57,.15,.46)],port)
     if not (.325<t<.47 or .572<t<.679) and ((k+phase)%11 in [0,1,4,7,8,9] or k==0) and t<.8:
      h=dims(t)[1]
      beam([track(t,5.9,1.35,.329,h*.105),track(t+.002,6.7,1.65,.329,h*.18),track(u-.002,6.7,1.65,.329,h*.18),track(u,5.9,1.35,.329,h*.108)],armor if k%3 else steel,.4)
      for z in [.237,.421]:
       beam([track(t+.002,8.35,.16,z,.35),track(u-.002,8.35,.16,z,.35)],slate)
     if .325<t<.46:continue
     if (k+phase)%11==4:
      for m in range(5):
       s0=t+.002+m*(u-t-.004)/5
       beam([track(s0,8.52,.56,.33,2.88),track(s0+(u-t)*.063,8.52,.56,.33,2.88)],dark)
     elif (k+phase)%11==5:
      for lev in [.25,.34,.39]:
       beam([track(t,5,.63,lev,.6),track(u,5,.63,lev,.6)],bronze if lev==.34 else steel)
    for a1,b1 in [(.268,.317),(.451,.577),(.665,.75)]:
     l0=max(a1,a0);l1=min(b1,b0)
     if l1-l0<.018:continue
     h=dims(l0)[1]
     beam([track(l0,6.2,3,.33,2),track(l0+.009,8.3,4,.33,.217*h),track(l1-.006,7,3.6,.33,.186*h),track(l1,6,2,.33,2)],slate,.58)
     if l1-l0>.047:
      for end0,end1 in [(l0+.009,l0+.33*(l1-l0)),(l0+.33*(l1-l0)+.001,l1-.006)]:
       def flush(v):
        a=(v-l0-.009)/(l1-l0-.015)
        return track(v,12.32-1.68*a,.43,.33,dims(v)[1]*(.177-.03*a))
       beam([flush(end0),flush(end1)],ceramic if up>0 else armor,.44)
     else:
      beam([track(l0+.009,12.36,.4,.34,1.5),track(l1-.006,10.7,.37,.34,.85)],steel)
    for t in (a0,b0-.006):
     beam([track(t,4,4,.34,8),track(t+.005,4,4,.34,8)],slate)
  # A deep service recess with staggered shell breaks, followed by a long bow fairing
  def flank(profile,m):
   beam([(p*L,side*(dims(p)[0]+dx),dims(p)[1]*height,hw,dims(p)[1]*hh) for p,dx,height,hw,hh in profile],m,.52)
  flank([(.32,5,-.08,3,.15),(.342,11,0,5,.53),(.395,12,0,5,.47),(.418,6,.15,4,.21)],slate)
  flank([(.332,14,.12,2,.17),(.345,16,.06,2,.36),(.39,17,.06,2,.376),(.415,12,.17,1,.13)],shade)
  for y0 in [.347,.353,.365,.383,.389]:
   flank([(y0,18,.05,1,.34),(y0+.002,18.7,.05,1,.34)],steel if y0!=.365 else red)
  for zz in [-.29,.42]:
   flank([(.339,16,zz,.75,.029),(.395,18,zz,.81,.035)],steel)
  for p,q in [(.354,.36),(.371,.38)]:
   flank([(p,18,.248,.56,.018),(q,18.3,.248,.55,.018)],port)
  flank([(.566,8,-.25,3,.17),(.61,13,.01,6,.47),(.67,11,.13,4,.32),(.722,6,.21,3,.12)],slate)
  flank([(.574,12,-.21,2,.09),(.613,18.4,.074,2,.302),(.668,15.4,.14,2,.21),(.71,11,.22,1,.085)],armor)
  flank([(.607,20.35,.024,.75,.042),(.661,17.44,.12,.6,.04),(.703,12.42,.213,.55,.022)],dark)
  for v in [.618,.623,.628]:
   flank([(v,20.6-(v-.618)*55,.22,.46,.078),(v+.002,20.5-(v-.618)*55,.22,.4,.077)],red)
  for y in (-96,-51,52,161):
   for z in (-25,25):
    bar(y,y+8,side*186,z,3,5.7,dark)
    beam([(y+q,side*189,z,w,h) for q,w,h in [(0,.3,3),(1,1.4,5),(7,1.4,5),(8,.3,3)]],steel)
    for delta in (-3,3):
     bar(y+2,y+6,side*190.35,z+delta,.22,.42,scar)
    for k in range(18):
     t=y+U(1.4,5.4)
     bar(t,t+U(.12,1.2),side*190.42,z+U(-2.6,2.6),.044,.046,C([scar,bronze,slate]))
  # Raised twin longitudinal rails and louvred cooling cassettes
  for j in range(4):
   y=-105+j*70
   for x in (122,170):
    bar(y,y+67,side*x,36,2.1,2.75,slate)
    bar(y+2,y+65,side*x,38.8,.68,.25,steel)
    for t in [y+5,y+55]:bar(t,t+5,side*x,37,3.6,2,bronze)
   bar(y+3,y+58,side*146,36,18,1.25,shade)
   if j in (0,2):
    for n0 in range(2 if j==0 else 3):
     t=y+4+n0*(52/(2 if j==0 else 3));l=52/(2 if j==0 else 3)
     beam([(t,side*146,37,14,.6),(t+3,side*146,38,16,1.6),(t+l-.8,side*146,38,16,1.5)],armor if n0!=1 else slate,.6)
     for m0 in [-1,1]:bar(t+4,t+l-1.2,side*(146+m0*11),39.6,.38,.23,dark)
    continue
   for k in range(12):
    t=y+5+4.22*k
    beam([(t,side*146,37.4,16,.49),(t+2.5,side*146,39.4,16,.57)],steel)
 for up in [-1,1]:
  beam([(t*L,0,up*h*H*.66,w*W*.47,h*H*.32) for t,w,h in stations],slate,.74)
  for j in range(45 if big else 9):
   t=U(.02,.78);u=t+U(.01,.162);f=U(-.37,.37)
   w,h=dims(t);X,Z=dims(u)
   beam([(t*L,w*f,up*h*.94,w*.075,3),(u*L,X*f,up*Z*.94,X*.075,2)],C([armor,dark,steel]))
  if hero:
   for side in [-1,1]:
    for a0,b0 in [(.035,.155),(.164,cut-.005),(cut+.005,.727),(.748,.904)]:
     def dorsal(t,k,offset,wid,hh):
      w,h=dims(t);return (t*L,side*w*k,up*(h+offset),wid,hh)
     beam([dorsal(t,.365,1,5,3) for t in [a0,b0]],dark)
     for k in [.325,.401]:
      beam([dorsal(t,k,4,1.15,1.26) for t in [a0,b0]],steel)
     for j in range(10):
      t=a0+(b0-a0)*j/10
      beam([dorsal(t,.365,5,5.4,1.2),dorsal(t+.002,.365,5,5.4,1.2)],bronze if not j%3 else armor)
   # Swept shoulder fairings and a recessed transverse thermal deck.
   for side in [-1,1]:
    def sweep(P,mat):
     def knot(t,f,d,w,z):
      W0,H0=dims(t)
      return (t*L,side*W0*f,up*(H0*.782+d),W0*w,z)
     beam([knot(*k) for k in P],mat,.62)
    for start,stop,span0 in [(.256,.327,.158),(.458,.586,.213),(.687,.803,.149)]:
     sweep([(start,.51,0,.07,2),(start+.016,.59,3,span0,6),(stop-.015,.669,4,span0*.77,5),(stop,.76,1,.038,1.5)],slate)
     sweep([(start+.007,.54,4,.044,1),(start+.019,.59,8,span0*.84,2),(stop-.017,.669,8,span0*.68,2),(stop-.004,.746,3,.042,.6)],ceramic if start>.4 else armor)
     sweep([(start+.018,.59,10,.012,.49),(stop-.017,.669,10,.01,.51)],steel)
    sweep([(.383,.616,2,.145,3),(.437,.616,2,.145,3)],shade)
    for n0 in range(11):
     v0=.385+n0*.00462
     sweep([(v0,.61,5,.137,.6),(v0+.0023,.61,7,.137,.64)],steel if n0!=7 else bronze)
    for level in [.485,.735]:
     sweep([(.378,level,5,.019,2.5),(.442,level,5,.019,2.5)],slate)
   segments=[.06,.083,.14,.155,.192,.246,.271,.289,.383,.434,.463,.495,.554,.568,.6]
   for j,(t,u) in enumerate(zip(segments,segments[1:])):
    w,h=dims(t);u-=.001;X,Z=dims(u)
    d=2+10*sin(j*pi/14)**2
    for q in [-1,1]:
     beam([(t*L,q*w*.26,up*h,w*.024,d*.5),(u*L,q*X*.26,up*Z,X*.024,d*.5)],bronze)
    beam([(t*L,0,up*h,w*.24,1),(t*L+2,0,up*h,w*.23,d),(u*L,0,up*Z,X*.22,d*.91)],C([armor,slate,dark]))
  if i==-1:
   beam([(.09*L,0,up*H*.8,17,6),(.21*L,0,up*H*1.12,19,H*.29),(.48*L,0,up*H,10,H*.195),(.72*L,0,up*H*.48,3,4)],armor)
 if big:
  for j in range(620):
   t=U(.01,.89);w,h=dims(t);x=U(-w*.4,w*.4)
   bar(t*L,t*L+U(1,22),x,h*.996,U(.16,2.7),U(.4,1.05),C([steel,dark,bronze,slate]))
 if hero:
  for side in [-1,1]:
   # Registry and two oblique recognition stripes
   beam([(v,side*x,24.85,w,h) for v,x,w,h in [(-130,181,4,4),(-119,186,5.7,6.65),(-66,186,5.7,6.65),(-54,185,4,5)]],slate,.47)
   crest(side,191.76,-111 if side>0 else -99,24.85,8.04,1)
   for y0,w0,paint in [(-89,1.6,ivory),(-85,8.5,red),(-75,2.1,red)]:
    ids=[]
    for v,h0 in [(0,-1),(w0,-1),(w0,1),(0,1)]:
     ids.append(len(V));V.append((side*191.744,y0+v+h0*1.5,24.85+h0*4.91))
    F.append(tuple(ids[::side]));I.append(M.index(paint))
   for y0 in [-118,-94,-69]:
    bar(y0,y0+.23,side*191.75,24.85,.055,5.47,dark)
    for zz in [20.41,29.22]:hub(side,191.75,y0+1,zz,.32,steel,8)
   for zz in [19.52,30.18]:
    bar(-119,-66,side*191.79,zz,.09,.16,steel)
   rng0=r.Random(566+side)
   for m in range(90):
    t0=rng0.choice([-117,-95,-93,-86,-76,-70])+rng0.uniform(-1.5,1.48)
    zz=rng0.uniform(20.05,29.65)
    if m%3==0:t0=rng0.uniform(-116,-70);zz=rng0.choice([20,29.6])+rng0.uniform(-.32,.34)
    dz=rng0.uniform(-.31,.27)
    thick=rng0.uniform(.018,.084)
    beam([(t0,side*191.84,zz,.032,thick),(t0+rng0.uniform(.13,.93),side*191.84,zz+dz,.032,.014)],rng0.choice([steel,scar,slate,dark]))
   for t0 in [-118,-96,-76,-71]:
    for zz in [20.15,29.91]:
     for m in range(7):
      t1=t0+rng0.uniform(.2,2.87)
      x1=191.83 if -119<t1<-66 else 187.73
      bar(t1,t1+rng0.uniform(.11,.77),side*x1,zz+rng0.uniform(-.29,.34),.04,rng0.uniform(.03,.091),rng0.choice([dark,steel,scar]))
   for j0 in [0]:
    t0=100+120*j0
    crown(side*(145 if j0==0 else 121),t0,36.5,.89)
   for y0 in [441,902]:
    w0,h0=dims(y0/L)
    crown(side*w0*.615,y0,h0*.77,(1.08 if y0<760 else .57))
  crown(0,185,66,1.78)
  crown(0,604,dims(604/L)[1]+9,.77)
  for y in [63,126,188]:
   w,h=dims(y/L)
   bar(y,y+27,w+2,25,2.4,10,dark)
   for k in range(10):
    if y==126 and 2<=k<=7:continue
    bar(y+1+2.5*k,y+3.3+2.5*k,w+4.2,25,.8,9,slate if k!=5 else bronze)
   for z in [17,33]:
    bar(y,y+27,w+5,z,.65,.54,steel)
    for k in range(8):bar(y+2+3*k,y+2.6+3*k,w+5.62,z,.22,.31,scar)
   if y==126:
    for k in range(10):
     bar(y+6,y+21,w+4,17+k*1.72,.47,.43,bronze if k!=7 else ice)
    for k in [6,19]:
     bar(y+k,y+k+1,w+5.1,25,.7,9,scar)
    bar(y+6,y+20,w+5.5,31,.91,3,armor)
    continue
   bar(y+1,y+26,w+5,24,.49,1,dark)
   for k in range(6):bar(y+2+4*k,y+4+4*k,w+5.5,24,.12,.27,port)
 return finish()
S=5000
fleet=obj('三体舰队 · Departure',None,(0,0,0));fleet.scale=(S,)*3
roster=[('Mothership',0,0,0)]
slots=[[370,-10,410],[855,130,-95],[370,850,410],[855,990,-95],[120,1920,230],[320,1700,-100],[520,1480,230],[180,-530,270],[360,-370,-260],[-370,-10,410],[-855,130,-95],[-370,850,410],[-855,990,-95],[-120,1920,230],[-320,1700,-100],[-520,1480,230],[-180,-530,270],[-360,-370,-260],[0,890,457],[0,780,-570]]
for role,xyz in zip((['Escort']*4+['Strike']*3+['Supply']*2)*2+['Watch']*2,slots):
 roster.append((role,*xyz))
for i,(role,x,y,z) in enumerate(roster):
 o=obj(role,hull(i), (x,y,z));o.parent=fleet
 for a0,b0,name,extras in zones.get(i,[]):
  o.vertex_groups.new(name=name).add(list(range(a0,b0))+extras,1,'REPLACE')
 if i:
  hue={'Supply':(.29,.54,.85),'Watch':(.43,.68,.79),'Escort':(.29,.55,.93),'Strike':(.45,.73,.96)}[role]
  o.data.materials[10]=mat('三体舰队 · 尾光 %02d'%(i+1),hue,0,[12,9,16,6,4,8,5,5,17,12,9,6,8,4,6,5,6,14,13,8,6][i])
  if role in ('Escort','Strike'):
   from mathutils import Matrix
   sx,sy,sz=({1:(1.05,1.11,1.06),2:(.94,.92,.86),3:(1.24,1.03,1.27),4:(.82,1.19,.84),10:(.89,1.07,.94),11:(1,1,1.14),12:(.91,.83,.88),13:(1.16,1.12,1.27)}.get(i,[(1.15,.9,1),(.8,1.25,.83),(.94,.85,.82)][i%3]))
   o.data.transform(Matrix.Diagonal((sx,sy,sz,1)))
   o.data.update()
   # cooler ceramic finish for the outlying group
   if i in [10,11,12,13,14,15,16]:
    for slot in [0,8]:
     finish=o.data.materials[slot].copy();finish.name='三体舰队 · 外列 '+str(i+1)+' '+str(slot)
     ns=finish.node_tree.nodes;link=finish.node_tree.links.new
     base=ns['Principled BSDF'].inputs['Base Color']
     filt=ns.new('ShaderNodeMixRGB');filt.blend_type='MULTIPLY';filt.inputs[0].default_value=1;filt.inputs[2].default_value=(.47,.61,.78,1)
     link(base.links[0].from_socket,filt.inputs[1]);link(filt.outputs[0],base)
     o.data.materials[slot]=finish
 if not i:
  o['舰名']='三体舰队 · 01'
  mod=o.modifiers.new('Edge roll','BEVEL');mod.width=.075;mod.segments=3;mod.use_clamp_overlap=False;mod.harden_normals=True
l=b.data.lights.new('Service trolley worklight','AREA');l.shape='RECTANGLE';l.size=3*S;l.size_y=1.3*S;l.color=(.68,.82,1);l.energy=29400*S*S
o=obj('Service trolley worklight',l,(180,-86.5,9.83));o.parent=fleet;o.rotation_euler=Vector((-4,-5,-6)).to_track_quat('-Z','Y').to_euler()
for j in [1,2,4,5,9]:
 y=-137+28*j
 l=b.data.lights.new('Apron beam','SPOT');l.color=(.65,.82,1) if j%2 else (1,.64,.36);l.energy=[0,16800,38000,0,24000,15200,0,0,0,31000][j]*S*S;l.spot_size=1.64;l.spot_blend=.68;l.shadow_soft_size=2*S
 low=j in (2,5)
 m=obj('Apron beam',l,(188 if low else 183,y+7,-2 if low else 13));m.parent=fleet;m.rotation_euler=Vector((-5 if low else -10,6,-8)).to_track_quat('-Z','Y').to_euler()
for j,lev in [(0,1),(1,-1),(4,1),(6,-1),(7,1)]:
 l=b.data.lights.new('Gallery bounce','POINT');l.color=(.95,.72,.42) if lev>0 else (.54,.73,1);l.energy=2600*S*S;l.shadow_soft_size=1.33*S
 obj('Gallery bounce',l,(168,-117+j*28,10 if lev>0 else -4)).parent=fleet
for j in [0,1,2,4]:
 l=b.data.lights.new('Bay flood','POINT');l.color=(1,.61,.32);l.energy=4200*S*S;l.shadow_soft_size=1.5*S
 obj('Bay flood',l,(173,-99+56*j,11)).parent=fleet
for x in [-155,155]:
 l=b.data.lights.new('Exhaust spill','POINT');l.color=(.16,.54,1);l.energy=97000*S*S;l.shadow_soft_size=19*S
 obj('Exhaust spill',l,(x,-194,7)).parent=fleet
for x in [-49,49]:
 l=b.data.lights.new("Ion reflection","POINT");l.color=(.2,.56,1);l.energy=80000*S*S;l.shadow_soft_size=10*S
 obj("Ion reflection",l,(x,-68,0)).parent=fleet
lamp=b.data.lights.new('Maintenance flood','POINT');lamp.color=(1,.49,.19);lamp.energy=6800*S*S;lamp.shadow_soft_size=1.1*S
o=obj('Maintenance flood',lamp,(136,138,22));o.parent=fleet
cam=s.camera=obj('Dolly',b.data.cameras.new('Lens'),(0,0,0));cam.data.clip_end=6e7;cam.data.clip_start=150;cam.data.lens=33
s.render.use_motion_blur=True;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=2.8
for f in range(1,1802,10):
 t=(f-1)/1799
 fleet.location.y=S*175*t*t;fleet.keyframe_insert('location',frame=f)
 cam.location=Vector((389+2011*t,-242-816*t,54+1140*t))*S+fleet.location
 aim=Vector((0,121+462*t,19))*S+fleet.location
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
s.view_settings.exposure=-.235
import os
s.render.filepath='//Trisolaris_frames/'
s['作品']='三体舰队 · 启航'
s['镜头说明']='Dolly 为主镜头，Supply inspection 为补给舰独立检查机位。'
for obj0 in s.objects:
 if obj0.type=='MESH' and obj0.parent==fleet:
  obj0['编队']='三体舰队'
for fr,name in [(1,'机库 · 离泊'),(820,'编队 · 加速'),(1799,'舰群 · 远航')]:
 s.timeline_markers.new(name,frame=fr)
s.render.image_settings.file_format='PNG'
if not pre:
 s.render.resolution_x=1920;s.render.resolution_y=1080
 s.frame_set(1799)
 for scr in b.data.screens:
  for area in scr.areas:
   if area.type=='VIEW_3D':
    space=area.spaces.active;space.clip_end=1e8;space.clip_start=100;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.color_type='SINGLE';space.shading.single_color=(.52,.57,.65)
 for label,position in [('Top',(0,645,4400)),('Starboard',(4400,645,0)),('Stern',(0,-3150,0))]:
  aux=obj(label,b.data.cameras.new(label),position);aux.parent=fleet;aux.rotation_euler=(Vector((0,645,0))-Vector(position)).to_track_quat('-Z','Y').to_euler()
  if label=='Top':aux.rotation_euler.z=pi/2
  aux.data.type='ORTHO';aux.data.ortho_scale=19e6 if label=='Top' else 15e6;aux.data.clip_start=100;aux.data.clip_end=6e7
 low=obj('Ventral',b.data.cameras.new('Keel optics'),(1050,-422,-540));low.parent=fleet
 low.rotation_euler=(Vector((0,421,-10))-low.location).to_track_quat('-Z','Y').to_euler()
 low.data.clip_start=100;low.data.clip_end=6e7;low.data.lens=31
 cargo=obj('Supply inspection',b.data.cameras.new('Cargo optics'),(452,-694,342));cargo.parent=fleet
 cargo.rotation_euler=(Vector((180,-530,270))-cargo.location).to_track_quat('-Z','Y').to_euler()
 cargo.data.clip_start=100;cargo.data.clip_end=6e7;cargo.data.lens=39
 optic=obj('Crown inspection',b.data.cameras.new('Crown optics'),(136,61,139));optic.parent=fleet
 optic.rotation_euler=(Vector((0,191,83))-optic.location).to_track_quat('-Z','Y').to_euler()
 optic.data.clip_start=100;optic.data.clip_end=6e7;optic.data.lens=40
 s['镜头说明']+=' Crown inspection 为舰背道具独立检查机位。'
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Keel-'+mode+'.blend'))
 if mode in ['Q','R']:s.render.resolution_x=1280;s.render.resolution_y=720
shots=[(f,cam,'') for f in range(1,1801,60)] if pre else [(1,cam,''),(820,cam,''),(820,optic,'Crown')]
for f,camera,label in shots:
 s.camera=camera;s.frame_set(f);s.render.filepath=os.path.abspath(mode+label+str(f)+'.png')
 b.ops.render.render(write_still=True)
s.camera=cam
