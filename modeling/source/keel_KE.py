import bpy as b, sys,random as r, math
from math import *
from mathutils import Vector
mode='CK'; pre=False
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='三体舰队 · 启航';s['舰队名称']='三体舰队'; L=s.collection.objects.link
s.render.engine='CYCLES';s.view_settings.view_transform='AgX'
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX';devs=p.get_devices_for_type('OPTIX')
 for d in devs:d.use=d.type=='OPTIX'
except (TypeError,ValueError,RuntimeError):devs=[]
s.cycles.device='GPU' if any(d.type=='OPTIX' for d in devs) else 'CPU';s.cycles.samples=1 if pre else 32;s.cycles.use_denoising=True;s.cycles.max_bounces=4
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
 a=b.data.lights.new('Sun','SUN');a.energy=power;a.color=c;a.angle=radians(.78 if power>5 else 21.5)
 obj('Sun',a,pos).rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler()
sun((2.466,5.78,3.08),(1,.807,.65),9.19);sun((-2,-1,-3),(.291,.535,1),2.86)
sun((3,-4,1),(.476,.71,1),1.373)
sun((.76,-5,3.5),(.543,.725,1),.91)
sun((3,-1,-4),(.32,.56,.96),1.01)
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
 color=ramp(noise(scale),c,d,.435,.595) if planet or a.name not in ('Cargo enamel','Titanium','Oxidised tungsten','Gunmetal','Cold worked rail steel','三体舰队 · 磷灰色缎光钛板','甲板 · 烟灰钛包边') else ramp(noise(scale*.24),c,d,.268,.762)
 link(color,q['Base Color'])
 if planet:
  f=N.new('ShaderNodeLayerWeight')
  rim=ramp(f.outputs['Facing'],(.004,.014,.035),(.024,.061,.129),.832,.997)
  link(rim,q['Emission Color']);geo=N.new('ShaderNodeNewGeometry')
  dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';link(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(.45,.86,-.06)
  light=N.new('ShaderNodeMapRange');light.inputs[1].default_value=-.18;light.inputs[2].default_value=.726;light.inputs[3].default_value=.19;light.inputs[4].default_value=2.6
  link(dot.outputs[1],light.inputs[0]);link(light.outputs[0],q['Emission Strength'])
 else:
  n=N.new('ShaderNodeBump');n.inputs['Distance'].default_value=.006;link(noise(1.2),n.inputs['Height']);link(n.outputs[0],q['Normal']);
  # Different finishes on rolled sheet, castings and coatings
  lo,hi,anis={'三体舰队 · 隔热陶金层':(.294,.608,.16),'Cold worked rail steel':(.405,.56,.12),'Brushed replacement jacket':(.422,.53,.34),'Bead blasted end shells':(.535,.645,.06),'Satin nickel pressure shell':(.269,.4,.25),'Cargo enamel':(.319,.387,.21),'三体舰队 · 磷灰色缎光钛板':(.338,.417,.24),'Titanium':(.254,.352,.27),'Oxidised tungsten':(.291,.377,.19),'Gunmetal':(.462,.587,.03),'Heat stained ceramic':(.26,.37,.18)}.get(a.name,(.44,.62,.0))
  vec=N.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(13.3,1.56,11.72) if a.name in ('Titanium','Cargo enamel','Oxidised tungsten','三体舰队 · 磷灰色缎光钛板') else (2.1,2.3,2.1)
  link(N.new('ShaderNodeTexCoord').outputs['Object'],vec.inputs[0])
  grain=N.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=1.76;grain.inputs['Detail'].default_value=3;link(vec.outputs[0],grain.inputs[0])
  rough=ramp(grain.outputs[0],(lo,)*3,(hi,)*3,.305,.685);finish=N.new('ShaderNodeMixRGB');finish.blend_type='MULTIPLY';finish.inputs[0].default_value=.46
  link(rough,finish.inputs[1]);link(ramp(noise(.19),(.913,)*3,(1.127,)*3,.345,.665),finish.inputs[2]);link(finish.outputs[0],q['Roughness'])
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
a=g.nodes.new('CompositorNodeRLayers');h=g.nodes.new('CompositorNodeGlare');h.inputs[1].default_value='Fog Glow';h.inputs['Strength'].default_value=.61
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
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=10;noise.inputs['Detail'].default_value=10;noise.inputs['Roughness'].default_value=.584;noise.inputs['Distortion'].default_value=.35
mp=n.new('ShaderNodeMapRange');ln(noise.outputs[0],mp.inputs[0]);mp.inputs[1].default_value= .486;mp.inputs[2].default_value=.595
fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=326;fine.inputs['Detail'].default_value=8
blend=n.new('ShaderNodeMixRGB');blend.inputs[0].default_value=.131
ln(noise.outputs[0],blend.inputs[1]);ln(fine.outputs[0],blend.inputs[2]);ln(blend.outputs[0],mp.inputs[0])
coord=n.new('ShaderNodeTexCoord').outputs['Generated']
warp=n.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=5.6;warp.inputs['Detail'].default_value=5
ln(coord,warp.inputs[0])
shift=n.new('ShaderNodeVectorMath');shift.operation='MULTIPLY_ADD';shift.inputs[1].default_value=(.088,.104,.142);ln(warp.outputs[1],shift.inputs[0]);ln(coord,shift.inputs[2])
wind=n.new('ShaderNodeVectorMath');wind.operation='MULTIPLY';wind.inputs[1].default_value=(1.42,.626,2.83);ln(shift.outputs[0],wind.inputs[0])
# Planet-fixed cyclonic flow shared by the two cloud shells, independent of the observer.
def weather_cell(src,axis,radius,turns):
 # Shear the radius field in planet space so the fronts cannot close into circular rings.
 flow=n.new('ShaderNodeTexNoise');flow.inputs['Scale'].default_value=16.73;flow.inputs['Detail'].default_value=3.25
 flow.inputs['Roughness'].default_value=.49;ln(coord,flow.inputs[0])
 shear=n.new('ShaderNodeVectorMath');shear.operation='MULTIPLY_ADD';ln(flow.outputs[1],shear.inputs[0])
 shear.inputs[1].default_value=(.043,.029,.07);shear.inputs[2].default_value=(-.0215,-.0145,-.035)
 drift=n.new('ShaderNodeVectorMath');drift.operation='ADD';ln(shear.outputs[0],drift.inputs[0]);ln(coord,drift.inputs[1])
 v=n.new('ShaderNodeVectorMath');v.operation='DISTANCE';ln(drift.outputs[0],v.inputs[0])
 v.inputs[1].default_value=tuple(.5+.5*i for i in axis)
 fall=n.new('ShaderNodeMapRange');fall.interpolation_type='SMOOTHERSTEP'
 fall.inputs[1].default_value=.002;fall.inputs[2].default_value=radius;fall.inputs[3].default_value=turns;fall.inputs[4].default_value=0
 ln(v.outputs[1],fall.inputs[0])
 rot=n.new('ShaderNodeVectorRotate');rot.rotation_type='AXIS_ANGLE'
 rot.inputs['Center'].default_value=(.5,.5,.5);rot.inputs['Axis'].default_value=axis
 ln(src,rot.inputs['Vector']);ln(fall.outputs[0],rot.inputs['Angle'])
 return rot.outputs[0],v.outputs[1]
cell,dist0=weather_cell(coord,(.39849,-.09846,.91187),.107,1.38)
swirl,_=weather_cell(cell,(.5548,.312,.7713),.074,-1.08)
# Local convection stays independent of the large-scale wind, breaking up concentric filaments.
conv=n.new('ShaderNodeTexNoise');conv.inputs['Scale'].default_value=43;conv.inputs['Detail'].default_value=6.6;conv.inputs['Roughness'].default_value=.564
ln(coord,conv.inputs[0])
turb=n.new('ShaderNodeVectorMath');turb.operation='MULTIPLY_ADD';turb.inputs[1].default_value=(.019,.027,.028);turb.inputs[2].default_value=(-.0095,-.0135,-.014)
ln(conv.outputs[1],turb.inputs[0])
adv=n.new('ShaderNodeVectorMath');adv.operation='ADD';ln(swirl,adv.inputs[0]);ln(turb.outputs[0],adv.inputs[1])
ln(adv.outputs[0],warp.inputs[0]);ln(adv.outputs[0],shift.inputs[2]);ln(wind.outputs[0],noise.inputs[0]);ln(coord,fine.inputs[0])
# Broken central eye with a band of higher clouds around it.
eye=n.new('ShaderNodeValToRGB');ln(dist0,eye.inputs[0]);ramp0=eye.color_ramp;ramp0.interpolation='EASE'
ramp0.elements[0].position=.002;ramp0.elements[0].color=(.12,.12,.12,1)
ramp0.elements[1].position=.019;ramp0.elements[1].color=(.5,.5,.5,1)
ramp0.elements.new(.007).color=(.88,.88,.88,1)
ramp0.elements.new(.011).color=(.57,.57,.57,1)
front=n.new('ShaderNodeTexNoise');front.inputs['Scale'].default_value=3.45;front.inputs['Detail'].default_value=3.5;front.inputs['Roughness'].default_value=.48
ln(wind.outputs[0],front.inputs[0])
weather=n.new('ShaderNodeMixRGB');weather.inputs[0].default_value=.388
ln(blend.outputs[0],weather.inputs[1]);ln(front.outputs[0],weather.inputs[2]);cellboost=n.new('ShaderNodeMixRGB');cellboost.inputs[0].default_value=.038
ln(weather.outputs[0],cellboost.inputs[1]);ln(eye.outputs[0],cellboost.inputs[2]);mist=n.new('ShaderNodeMixRGB');mist.inputs[0].default_value=.177
ln(cellboost.outputs[0],mist.inputs[1]);ln(conv.outputs[0],mist.inputs[2]);ln(mist.outputs[0],mp.inputs[0])
relief=n.new('ShaderNodeBump');relief.inputs['Strength'].default_value=.416;relief.inputs['Distance'].default_value=42600;ln(weather.outputs[0],relief.inputs['Height']);ln(relief.outputs[0],n['Principled BSDF'].inputs['Normal'])
albedo=n.new('ShaderNodeValToRGB');ln(blend.outputs[0],albedo.inputs[0])
for e,v,c in zip(albedo.color_ramp.elements,[.357,.615],[(.073,.111,.159,1),(.379,.448,.536,1)]):e.position=v;e.color=c
ln(albedo.outputs[0],n['Principled BSDF'].inputs['Base Color'])
n['Principled BSDF'].inputs['Roughness'].default_value=.92
fade=n.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHERSTEP';fade.inputs[1].default_value=.51;fade.inputs[2].default_value=.94;fade.inputs[3].default_value=1;fade.inputs[4].default_value=0
ln(n.new('ShaderNodeLayerWeight').outputs['Facing'],fade.inputs[0])
opacity=n.new('ShaderNodeMath');opacity.operation='MULTIPLY';ln(fade.outputs[0],opacity.inputs[0]);ln(mp.outputs[0],opacity.inputs[1]);ln(opacity.outputs[0],n['Principled BSDF'].inputs['Alpha'])
# Each shell is a closed mesh with its own displaced cloud tops. Keep radii disjoint.
def cloud_level(r0,mt,title,amplitude,scale0):
 body=ball((-16.3e6,4.5e6,-21.25e6),r0,mt)
 body.name=title
 refine=body.modifiers.new('云顶细分','SUBSURF')
 refine.subdivision_type='SIMPLE';refine.levels=0;refine.render_levels=1
 cells=b.data.textures.new(title+' · 对流起伏',type='CLOUDS')
 cells.noise_scale=scale0;cells.noise_depth=2;cells.noise_basis='IMPROVED_PERLIN'
 mod=body.modifiers.new('云顶高度','DISPLACE')
 mod.texture=cells;mod.texture_coords='LOCAL';mod.strength=amplitude;mod.mid_level=.5;mod.direction='NORMAL'
 return body
lowCloud=cloud_level(16018000,cloud,'低层云底',19200,362000)
high=cloud.copy();high.name='三体舰队 · 高层卷云'
for nd in high.node_tree.nodes:
 if nd.bl_idname=='ShaderNodeMapRange' and .48<nd.inputs[1].default_value<.49:
  nd.inputs[1].default_value=.534;nd.inputs[2].default_value=.585
 if nd.bl_idname=='ShaderNodeTexNoise' and abs(nd.inputs['Scale'].default_value-10)<.1:
  nd.inputs['Scale'].default_value=10.092
# Low, cooler cloud base receives actual shadows from the luminous upper surface.
for elem,tint0 in zip(high.node_tree.nodes[albedo.name].color_ramp.elements,[(.158,.201,.254,1),(.468,.535,.604,1)]):
 elem.color=tint0
high.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.84
for elem,tint0 in zip(albedo.color_ramp.elements,[(.037,.055,.089,1),(.166,.236,.324,1)]):elem.color=tint0
high.node_tree.nodes[relief.name].inputs['Distance'].default_value=52500
middle=cloud.copy();middle.name='三体舰队 · 中层云脊'
middle.node_tree.nodes[mp.name].inputs[1].default_value=.514
middle.node_tree.nodes[mp.name].inputs[2].default_value=.582
middle.node_tree.nodes[blend.name].inputs[0].default_value=.123
middle.node_tree.nodes[noise.name].inputs['Scale'].default_value=10.055
middle.node_tree.nodes[relief.name].inputs['Distance'].default_value=36000
for e0,rgb0 in zip(middle.node_tree.nodes[albedo.name].color_ramp.elements,[(.071,.092,.128,1),(.345,.403,.493,1)]):e0.color=rgb0
middleCloud=cloud_level(16042100,middle,'中层云脊',21200,226000);middleCloud.rotation_euler[2]=.00046
cirrus=cloud_level(16075700,high,'高层云顶',28500,305000);cirrus.rotation_euler[2]=.00082
s.cycles.transparent_max_bounces=12
# A thin, sun-facing limb. Its path length changes with the view of the planet.
def upper_air():
 haze=mat('三体舰队 · 高层大气',(.012,.043,.116))
 tree=haze.node_tree;new=tree.nodes.new;plug=tree.links.new
 trans=new('ShaderNodeBsdfTransparent');emit=new('ShaderNodeEmission');out=new('ShaderNodeAddShader')
 geo=new('ShaderNodeNewGeometry')
 def dot(x,y=None):
  node=new('ShaderNodeVectorMath');node.operation='DOT_PRODUCT';plug(geo.outputs['Normal'],node.inputs[0])
  if y is None:plug(x,node.inputs[1])
  else:node.inputs[1].default_value=y
  return node.outputs[1]
 def scale(x,a,b,c,d):
  node=new('ShaderNodeMapRange');node.interpolation_type='SMOOTHERSTEP';plug(x,node.inputs[0])
  for k,v in enumerate([a,b,c,d],1):node.inputs[k].default_value=v
  return node.outputs[0]
 def product(x,y):
  f=new('ShaderNodeMath');f.operation='MULTIPLY';plug(x,f.inputs[0]);plug(y,f.inputs[1]);return f.outputs[0]
 cos0=dot(geo.outputs['Incoming'])
 rim=scale(cos0,.091,.274,1.,.012);soft=scale(cos0,.0,.132,0.,1.)
 sunlit=scale(dot(None,(.222,.877,.43)),-.037,.68,.054,1.178)
 facing=scale(geo.outputs['Backfacing'],0.,1.,1.,0.)
 plug(product(product(soft,rim),product(sunlit,facing)),emit.inputs[1])
 emit.inputs[0].default_value=(.059,.139,.262,1)
 plug(trans.outputs[0],out.inputs[0]);plug(emit.outputs[0],out.inputs[1]);plug(out.outputs[0],tree.nodes['Material Output'].inputs[0])
 layer=ball((-16.3e6,4.5e6,-21.25e6),16111000,haze);layer.name='高层大气';layer.visible_shadow=False
upper_air()
planet.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.51
planet.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.227
armor=mat('Oxidised tungsten',(.155,.164,.17),.72)
slate=mat('Gunmetal',(.066,.08,.096),.56)
drive=mat('Ion ribbons',(.19,.59,1),0,11.3)
shade=mat('Radiator',(.006,.007,.008),.26)
texture(armor,(.148,.167,.187),(.181,.194,.207),4.3)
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
ceramic=mat('Cargo enamel',(.104,.126,.146),.665)
texture(ceramic,(.096,.118,.133),(.121,.139,.154),2.9)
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
for smat in [sheath,armor,ceramic]:
 group=smat.node_tree.nodes;ln=smat.node_tree.links.new;inputs=group['Principled BSDF'].inputs
 tex=group.new('ShaderNodeTexCoord')
 space=group.new('ShaderNodeVectorMath');space.operation='MULTIPLY';space.inputs[1].default_value=(.149,.081,.194)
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
cover=mat('三体舰队 · 磷灰色缎光钛板',(.121,.138,.151),.62)
texture(cover,(.114,.131,.146),(.134,.148,.159),1.42)
# Anisotropic, low-amplitude roughness variation stays local to rolled surfaces.
for alloy in (cover,armor,steel,slate):
 ns=alloy.node_tree.nodes;link=alloy.node_tree.links.new;socket=ns['Principled BSDF'].inputs['Roughness']
 orient=ns.new('ShaderNodeVectorMath');orient.operation='MULTIPLY';orient.inputs[1].default_value=(1.08,.127,1.57)
 link(ns.new('ShaderNodeTexCoord').outputs['Object'],orient.inputs[0])
 patch=ns.new('ShaderNodeTexNoise');patch.inputs['Scale'].default_value=.57;patch.inputs['Detail'].default_value=4;link(orient.outputs[0],patch.inputs[0])
 variation=ns.new('ShaderNodeMapRange');variation.inputs[1].default_value=.32;variation.inputs[2].default_value=.68;variation.inputs[3].default_value=-.028;variation.inputs[4].default_value=.052
 link(patch.outputs[0],variation.inputs[0]);add=ns.new('ShaderNodeMath');add.operation='ADD'
 link(variation.outputs[0],add.inputs[1]);link(socket.links[0].from_socket,add.inputs[0]);link(add.outputs[0],socket)
for alloy in (armor,slate,ceramic,dark,sill,cover):
 ns=alloy.node_tree.nodes;link=alloy.node_tree.links.new;socket=ns['Principled BSDF'].inputs['Base Color']
 ao=ns.new('ShaderNodeAmbientOcclusion');ao.samples=6;ao.only_local=True;ao.inputs['Distance'].default_value=25500
 mask=ns.new('ShaderNodeMath');mask.operation='POWER';mask.inputs[1].default_value=1.39;link(ao.outputs['AO'],mask.inputs[0])
 shade0=ns.new('ShaderNodeMixRGB');shade0.inputs[1].default_value=(.004,.005,.008,1)
 link(mask.outputs[0],shade0.inputs[0]);link(socket.links[0].from_socket,shade0.inputs[2]);link(shade0.outputs[0],socket)
aura=mat('三体舰队 · 霜蓝弧光',(.21,.71,1),0,2.1)
aur=aura.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for frame0,value in [(1,1.8),(300,3.25),(710,2.36),(1170,3.8),(1590,2.4),(1800,1.9)]:
 aur.default_value=value*.52
 aur.keyframe_insert('default_value',frame=frame0)
# Dedicated satin jacket. The broad chamfer takes a soft highlight without washing out.
jacket=mat('甲板 · 烟灰钛包边',(.091,.108,.13),.39)
texture(jacket,(.049,.056,.067),(.081,.091,.107),.583)
jb=jacket.node_tree.nodes['Principled BSDF'].inputs
jb['Specular IOR Level'].default_value=.168
def satin_finish(nt):
 for k in ['Roughness','Normal']:
  for connection in list(jb[k].links):nt.links.remove(connection)
 add=nt.nodes.new;connect=nt.links.new
 uv=add('ShaderNodeTexCoord');vec=add('ShaderNodeVectorMath');vec.operation='MULTIPLY'
 vec.inputs[1].default_value=(1.61,.19,1.72)
 tex=add('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=.461;tex.inputs['Detail'].default_value=3.
 remap=add('ShaderNodeMapRange');remap.inputs[1].default_value=.235;remap.inputs[2].default_value=.773;remap.inputs[3].default_value=.538;remap.inputs[4].default_value=.712
 connect(uv.outputs['Object'],vec.inputs[0]);connect(vec.outputs[0],tex.inputs[0])
 connect(tex.outputs[0],remap.inputs[0]);connect(remap.outputs[0],jb['Roughness'])
 relief=add('ShaderNodeBump');relief.location=(-280,-890);relief.inputs['Strength'].default_value=.054;relief.inputs['Distance'].default_value=460.
 connect(tex.outputs[0],relief.inputs['Height']);connect(relief.outputs['Normal'],jb['Normal'])
 grainVec=add('ShaderNodeVectorMath');grainVec.operation='MULTIPLY';grainVec.inputs[1].default_value=(12.4,1.39,12.71)
 connect(uv.outputs['Object'],grainVec.inputs[0])
 brushed=add('ShaderNodeTexNoise');brushed.inputs['Scale'].default_value=1.14;brushed.inputs['Detail'].default_value=2
 connect(grainVec.outputs[0],brushed.inputs[0])
 satin=add('ShaderNodeMixRGB');satin.inputs[0].default_value=.202
 connect(remap.outputs[0],satin.inputs[1]);connect(brushed.outputs[0],satin.inputs[2]);connect(satin.outputs[0],jb['Roughness'])
 jb['Anisotropic IOR Level' if 'Anisotropic IOR Level' in jb else 'Anisotropic'].default_value=.117
 for i,node in enumerate([uv,vec,tex,remap]):node.location=(-1050+240*i,-460)
satin_finish(jacket.node_tree)
deckcoat=mat('甲板 · 玄武岩防滑层',(.067,.082,.102),.245)
texture(deckcoat,(.055,.068,.079),(.087,.103,.125),.48)
glass=mat('舰桥 · 夹层深蓝玻璃',(.014,.039,.064),.33,.055)
j=glass.node_tree.nodes['Principled BSDF'].inputs;j['Roughness'].default_value=.167;j['Coat Weight'].default_value=.56
litpane=mat('舰桥 · 低照明窗',(.64,.44,.243),.16,.83)
bone=mat('三体舰队 · 乳白陶瓷外壳',(.462,.466,.452),.283)
pale=mat('三体舰队 · 珍珠灰',(.304,.334,.354),.42)
faded=mat('三体舰队 · 冷白嵌板',(.377,.41,.439),.36)
oxide=mat('三体舰队 · 舰艏识别红',(.285,.043,.028),.36)
chestnut=mat('三体舰队 · 识别带覆漆',(.204,.028,.024),.32)
for material in [bone,pale,faded,oxide,chestnut]:
 q=material.node_tree.nodes['Principled BSDF'].inputs
 C0=q['Base Color'].default_value[:3]
 texture(material,tuple(c*.871 for c in C0),tuple(c*1.035 for c in C0),.092)
 q['Specular IOR Level'].default_value=.33
 # Paint is chalkier on the exposed field. Accumulate dust close to physical seams.
 tree=material.node_tree;nodes=tree.nodes;plug=tree.links.new
 ao=nodes.new('ShaderNodeAmbientOcclusion');ao.only_local=True;ao.samples=4;ao.inputs['Distance'].default_value=28600
 tint0=nodes.new('ShaderNodeMixRGB');tint0.inputs[1].default_value=(.036,.028,.024,1)
 plug(ao.outputs['AO'],tint0.inputs[0]);plug(q['Base Color'].links[0].from_socket,tint0.inputs[2])
 plug(tint0.outputs[0],q['Base Color'])
 var=nodes.new('ShaderNodeTexNoise');var.inputs['Scale'].default_value=.039;var.inputs['Detail'].default_value=4.3
 plug(nodes.new('ShaderNodeTexCoord').outputs['Object'],var.inputs[0])
 finishA=nodes.new('ShaderNodeMapRange');finishA.inputs[1].default_value=.31;finishA.inputs[2].default_value=.66
 finishA.inputs[3].default_value=.31 if material in [oxide,chestnut] else .375
 finishA.inputs[4].default_value=.664
 plug(var.outputs[0],finishA.inputs[0]);plug(finishA.outputs[0],q['Roughness'])
zones={}
# Different finishes for the shadow gasket and the brushed exterior.
gasket=mat('三体舰队 · 消光隔热衬层',(.018,.024,.032),.105)
gi=gasket.node_tree.nodes['Principled BSDF'].inputs
gi['Roughness'].default_value=.79;gi['Specular IOR Level'].default_value=.146
shuttlecoat=mat('甲板 · 运载艇陶瓷板',(.423,.456,.49),.41)
texture(shuttlecoat,(.232,.263,.291),(.388,.394,.405),.78)
tint=mat('三体舰队 · 尾部散射环',(.083,.224,.358),.32,.64)
# Local coordinates retain each wear mark when the fleet moves.
def handling_finish(source,title,c0,c1,rough,streak):
 m=source.copy();m.name=title;tree=m.node_tree;add=tree.nodes.new;plug=tree.links.new;inp=tree.nodes['Principled BSDF'].inputs
 uv=add('ShaderNodeTexCoord');v=add('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=streak;plug(uv.outputs['Object'],v.inputs[0])
 grime=add('ShaderNodeTexNoise');grime.inputs['Scale'].default_value=.54;grime.inputs['Roughness'].default_value=.665;grime.inputs['Detail'].default_value=6;plug(v.outputs[0],grime.inputs[0])
 rng=add('ShaderNodeValToRGB');plug(grime.outputs[0],rng.inputs[0])
 for elt,co,val in zip(rng.color_ramp.elements,[c0,c1],[.349,.622]):elt.position=val;elt.color=(*co,1)
 plug(rng.outputs[0],inp['Base Color']);inp['Metallic'].default_value=.315
 transfer=add('ShaderNodeMapRange');transfer.inputs[3].default_value=rough-.183;transfer.inputs[4].default_value=rough+.126
 plug(grime.outputs[0],transfer.inputs[0]);plug(transfer.outputs[0],inp['Roughness'])
 return m
runway=handling_finish(ceramic,'着舰区 · 防滑层',(.025,.031,.038),(.106,.114,.112),.594,(.55,.072,.61))
rubbed=handling_finish(ceramic,'着舰区 · 牵引摩擦',(.014,.018,.021),(.073,.079,.085),.474,(2.83,.076,.95))
stencil=handling_finish(ivory,'着舰区 · 磨退标漆',(.076,.081,.077),(.577,.544,.403),.614,(1.28,.81,1.51))
mottle=handling_finish(jacket,'包边 · 局部换板',(.041,.048,.057),(.089,.105,.116),.602,(2.48,.178,1.39))
# Non-reflective dark conversion layer on the interior of the inspection channel.
recess=handling_finish(jacket,'细砂面 · 检修凹槽',(.024,.033,.043),(.062,.072,.089),.778,(2.73,.75,1.72))
inlayCoat=handling_finish(jacket,'细砂面 · 拉制端盖',(.067,.079,.091),(.118,.138,.162),.676,(1.49,.217,.96))
for mt,metalness in ((recess,.083),(inlayCoat,.227),(mottle,.24)):
 inputs=mt.node_tree.nodes['Principled BSDF'].inputs;inputs['Metallic'].default_value=metalness;inputs['Specular IOR Level'].default_value=.125
amberTrim=mat('作业区 · 磨砂黄漆',(.508,.232,.033),.15)
texture(amberTrim,(.253,.101,.015),(.603,.32,.065),.75)
# Independent directional grain, broad rolling and local variation in the gloss.
def finish_sheet(mt,orientation,delta,frequency):
 nt=mt.node_tree;new=nt.nodes.new;ln=nt.links.new
 sock=nt.nodes['Principled BSDF'].inputs
 uv=new('ShaderNodeTexCoord');vec=new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=orientation
 ln(uv.outputs['Object'],vec.inputs[0])
 def field(scale,src,detail):
  node=new('ShaderNodeTexNoise');node.inputs['Scale'].default_value=scale;node.inputs['Detail'].default_value=detail;node.inputs['Roughness'].default_value=.537
  ln(src,node.inputs[0]);return node
 grain=field(frequency,vec.outputs[0],2.75);broad=field(.277,uv.outputs['Object'],3.6)
 def weight(src,v0,v1):
  mp0=new('ShaderNodeMapRange');mp0.inputs[1].default_value=.269;mp0.inputs[2].default_value=.735
  mp0.inputs[3].default_value=v0;mp0.inputs[4].default_value=v1;ln(src,mp0.inputs[0]);return mp0.outputs[0]
 def blend_in(channel,src,method):
  y=new('ShaderNodeMath');y.operation=method;ln(sock[channel].links[0].from_socket,y.inputs[0]);ln(src,y.inputs[1]);ln(y.outputs[0],sock[channel])
 blend_in('Roughness',weight(grain.outputs[0],-delta,delta),'ADD')
 blend_in('Roughness',weight(broad.outputs[0],-.041,.06),'ADD')
 clouded=new('ShaderNodeMixRGB');clouded.blend_type='MULTIPLY';clouded.inputs[0].default_value=.72
 ln(sock['Base Color'].links[0].from_socket,clouded.inputs[1]);ln(weight(broad.outputs[0],.73,1.12),clouded.inputs[2]);ln(clouded.outputs[0],sock['Base Color'])
 for tex0,power,dep in [(broad,.155,425.),(grain,.072,98.)]:
  wave=new('ShaderNodeBump');wave.inputs['Strength'].default_value=power;wave.inputs['Distance'].default_value=dep
  if sock['Normal'].is_linked:ln(sock['Normal'].links[0].from_socket,wave.inputs['Normal'])
  ln(tex0.outputs[0],wave.inputs['Height']);ln(wave.outputs[0],sock['Normal'])
for mm,axis,d0,freq in [(ceramic,(2.56,.392,3.65),.071,.739),(cover,(3.28,.542,4.77),.094,.77),(jacket,(5.4,.49,4.67),.081,.664),(inlayCoat,(3.48,.313,4.93),.073,.858)]:
 finish_sheet(mm,axis,d0,freq)
sources={}
def hull(i):
 V=[];F=[];I=[]
 M=[steel,dark,fire,bronze,ice,ember,port,scar,armor,slate,drive,shade,vessel,ceramic,yellow,rubber,red,ivory,cap,rub,spun,sill,sheath,aura,cover,jacket,deckcoat,glass,litpane,bone,pale,faded,oxide,chestnut,gasket,shuttlecoat,tint,runway,rubbed,stencil,mottle,recess,inlayCoat,amberTrim]
 rng=r.Random(861+i);U=rng.uniform;C=rng.choice
 hero=i==0;big=i<=0
 smooth_faces=[]
 def beam(profile,a,bevel=.28):
  # Round only the shoulders of large chamfers, preserving planar centre faces.
  k=len(V)
  fillet=max(min(p[3],p[4]) for p in profile)>2.9 and profile[-1][0]-profile[0][0]>5
  # Rounded joins on the larger escort shells. Preserve the original panel boundaries.
  fairHull=role=='Escort' and fillet and max(p[4] for p in profile)>=4.5 and len(profile)>2
  if fairHull:
   expanded=[profile[0]]
   for prev,bend,following in zip(profile,profile[1:],profile[2:]):
    radius=min(5.4,(bend[0]-prev[0])*.265,(following[0]-bend[0])*.265)
    src=[b0+(a0-b0)*radius/(bend[0]-prev[0]) for a0,b0 in zip(prev,bend)]
    dst=[b0+(c0-b0)*radius/(following[0]-bend[0]) for c0,b0 in zip(following,bend)]
    for u0 in (0,.07,.23,.41,.60,.79,.93,1):
     expanded.append(tuple((1-u0)**2*l0+2*u0*(1-u0)*b0+u0*u0*r0 for l0,b0,r0 in zip(src,bend,dst)))
   profile=expanded+[profile[-1]]
  n=48 if fillet else 8
  for y,x,z,w,h in profile:
   d=min(w,h)*bevel
   outline=[(w,h-d),(w-d,h),(-w+d,h),(-w,h-d),(-w,-h+d),(-w+d,-h),(w-d,-h),(w,-h+d)]
   for idx,(u,v) in enumerate(outline):
    if not fillet:V.append((x+u,y,z+v));continue
    left=Vector(outline[idx-1])-Vector((u,v));right=Vector(outline[(idx+1)%8])-Vector((u,v))
    distance=min((.416 if fairHull else .31)*min(left.length,right.length),2.24 if fairHull else 1.15 if hero else .58)
    left.normalize();right.normalize()
    for t in [0,.075,.326,.674,.925,1]:
     offset=distance*((1-t)**2*left+t*t*right)
     V.append((x+u+offset.x,y,z+v+offset.y))
  j=k+n*(len(profile)-1)
  F.extend([tuple(range(k,k+n)),tuple(reversed(range(j,j+n)))]);I.extend([M.index(a)]*2)
  for u in range(k,j,n):
   for v in range(n):
    if fillet and (fairHull or v%6!=5):smooth_faces.append(len(F))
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
  # Recessed luminous discs with separate dim radial zones. The spill moves with the vessel.
  shell([(-.514,.746),(-.475,.716),(-.193,.529)],steel)
  shell([(-.224,0),(-.224,.353)],drive)
  shell([(-.229,.353),(-.229,.427)],ice if hero else tint)
  shell([(-.24,.427),(-.24,.498)],drive)
  shell([(-.249,.498),(-.249,.585)],tint)
  shell([(-.455,.681),(-.464,.702)],dark)
  if i and R>3:sources.setdefault(i,[]).append((x,y-R*1.11,z,R))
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
 def build_mantle(x,t,z,k):
  # Sculpted screen prop. Shared rings on a shape-preserving interpolation.
  main=hero and k>1.3
  high=main or i==2
  def outline(w,h,c=.54):
   d=min(w,h)*c
   row=[(w,h-d),(w-d,h),(-w+d,h),(-w,h-d),(-w,-h+d),(-w+d,-h),(w-d,-h),(w,-h+d)]
   for j,(a,b) in enumerate(row):
    u,v=row[j-1];m,n=row[(j+1)%8]
    R=min(.227*hypot(u-a,v-b),.227*hypot(m-a,n-b),.164*min(h,w)) if main else min(.105*hypot(u-a,v-b),.105*hypot(m-a,n-b),.081*min(h,w))
    p=R/hypot(u-a,v-b);q=R/hypot(m-a,n-b)
    for ix in range(7 if high else 4):
     s=ix/(6 if high else 3)
     yield (a+(u-a)*p*(1-s)**2+(m-a)*q*s*s,b+(v-b)*p*(1-s)**2+(n-b)*q*s*s)
  def sweep(rows,reverse=False):
   prev=None
   for idx,(pts,m) in enumerate(rows):
    head=len(V);V.extend((x+u*k,t+v*k,z+w*k) for u,v,w in pts)
    n=len(V)-head
    def face(f,ma,smooth=False):
     if smooth:smooth_faces.append(len(F))
     F.append(f[::-1] if reverse else f);I.append(M.index(ma))
    if idx==0:face(tuple(range(head,head+n)),m)
    else:
     for j in range(n):
      l=(j+1)%n;face((prev+j,head+j,head+l,prev+l),m,True)
    prev=head
   face(tuple(reversed(range(head,head+n))),m)
  def loft(path,m,sg=1,bevel=.54,marks=(),stride=1.16):
   # PCHIP avoids width overshoot at the ends of the skin.
   def slope(j,d):
    def vel(a,b):return (path[b][d]-path[a][d])/(path[b][0]-path[a][0])
    if j==0:return vel(0,1)
    if j==len(path)-1:return vel(j-1,j)
    a=vel(j-1,j);b=vel(j,j+1)
    return 2*a*b/(a+b) if a*b>0 else 0
   ds=[[slope(j,d) for d in range(1,5)] for j in range(len(path))]
   def surface(y):
    l=next((j for j in range(len(path)-1) if y<=path[j+1][0]),len(path)-2)
    A=path[l];B=path[l+1];h=B[0]-A[0];u=(y-A[0])/h;a=u*u*(3-2*u)
    result=[]
    for d in range(4):
     da=(B[d+1]-A[d+1])/h
     soft=min(1.55,h*.24)
     v=A[d+1]+(y-A[0])*da
     if y-A[0]<soft:v+=(ds[l][d]-da)*(y-A[0])*(1-(y-A[0])/soft)**2
     if B[0]-y<soft:v-=(ds[l+1][d]-da)*(B[0]-y)*(1-(B[0]-y)/soft)**2
     if main:
      # Hermite interpolation with a monotone slope through every station.
      v=A[d+1]*(1-a)+B[d+1]*a+h*u*(1-u)*((1-u)*ds[l][d]-u*ds[l+1][d])
     result.append(v)
    return result
   ys=set()
   for A,B in zip(path,path[1:]):
    N=max(2,ceil((B[0]-A[0])/(.465 if main else stride if high else 4)))
    if high:
     for d in [.08,.19,.38,.62,.92,1.35]:
      if d<(B[0]-A[0])*.48:ys.update([A[0]+d,B[0]-d])
    ys.update(A[0]+(B[0]-A[0])*j/N for j in range(N))
   ys.add(path[-1][0]);start=path[0][0];end=path[-1][0]
   def mapping(v):
    a,b,w,h=surface(v)
    return a,b,w,h
   grooves=[]
   for lo,hi,ma in marks:
    ys.update([lo,hi])
    if main and ma in (dark,slate,gasket) and hi-lo<.8:
     grooves.append((lo,hi))
     d0=min(.066,.32*(hi-lo));ys.update([lo-d0,lo+d0*.57,lo+d0,hi-d0,hi-.57*d0,hi+d0])
   R=min(*path[0][3:],*path[-1][3:],(end-start)*.15)*.16
   for dv in [0,.05,.22,.49,.8,1]:
    ys.update([start+dv*R,end-dv*R])
   def sections():
    last=start
    for y in sorted(ys):
     if y<start or y>end:continue
     a,b,w,h=surface(y);off=max(0,R-min(y-start,end-y))
     tr=R-sqrt(max(0,R*R-off*off))
     for lo,hi in grooves:
      if lo<=y<=hi:tr+=min(.079,.395*(hi-lo),max(0,min(y-lo,hi-y)*1.09))
     ma=next((ma for l,r,ma in marks if l<=(last+y)/2<r),m)
     yield ([(a*sg+u,y,b+v) for u,v in outline(w-tr,h-tr,bevel)],ma)
     last=y
   sweep(sections())
   return mapping
  # Surface-following enamel, seals and fine witness marks. No stacked boxes.
  def ribbon(path,sg,y0,y1,r0,r1,mat,top=False,offset=.016):
   N=max(2,ceil((y1-y0)/.45))
   for j in range(N+1):
    Y=y0+(y1-y0)*j/N;a,b,w,h=path(Y);p=len(V)
    for r0x in (r0,r1):
     u,H=(a+r0x*w,b+h+offset) if top else (a+w+offset,b+r0x*h)
     V.append((x+k*sg*u,t+k*Y,z+k*H))
    if j:
     f=(p-2,p,p+1,p-1)
     F.append(f if (sg==1)!=top else f[::-1]);I.append(M.index(mat))
  # Lower dark rebate is wider than the casting, and sinks into the deck.
  if not main:
   broad=k>.94 or role=='Escort'
   loft([(-25,0,-3,5,1),(-12,0,-1,14,4),(10,0,-1,14,4),(29,0,-3,4,1)],slate)
   loft([(-20,0,-1,4,2),(-4,0,5,10,6),(10,0,7,8,5),(29 if broad else 20,0,6,3,1.35)],ceramic,marks=[(-4,-3.65,dark),(4,5.3,red),(7,7.44,dark)])
   for sg in [-1,1]:
    skin=loft([(-21,6,-1,1.4,1),(-8,10,3,4.6,4.2),(4,10,5,4.8,3.5),(18,8,6,3.1,2.58),(36 if broad else 24,6,6,1.88,1.24)],armor,sg,marks=[(-7,-6.45,dark),(4,4.6,slate),(16,16.5,dark)])
    ribbon(skin,sg,-5,3,-.2,.18,slate)
    ribbon(skin,sg,-3,1,-.08,.05,aura,offset=.04)
    if broad:
     loft([(-14,7,3,2,1),(-3,8,10,3,3),(9,7,12,2.4,2.4),(27,6,12,1.96,1.1)],slate,sg,marks=[(4,5.5,steel)])
   return
  loft([(-54,0,-6,8,2),(-29,0,-3,23,4),(-10,0,-3,27,5),(11,0,-3,26,5),(45,0,-6,12,3),(60,0,-8,5,2)],gasket)
  loft([(-49,0,-4,8,2),(-23,0,0,22,4),(-6,0,1,24,5),(12,0,1,23,5),(43,0,-3,11,3),(54,0,-6,4,2)],slate)
  loft([(-43,0,-4,2,1.3),(-21,0,1,5,3),(-2,0,5,4,4),(17,0,9,3,3),(37,0,9,3.2,2.1),(52,0,8,3,1.3)],dark)
  belt=[(-21,-20.879,slate),(-9.2,-9.137,recess),(7,7.084,recess),(19,19.111,slate),(34,34.095,slate)]
  for sg in [-1,1]:
   # A single low continuous cheek with a recessed-looking dark service band.
   side=loft([(-46,9,-3,2.2,1.6),(-27,16,1,5,3.1),(-10,19,3.4,6.4,4.56),(6,19,3.4,6.4,4.56),(23,16,1,5,3.1),(44,10,-4,1.9,1.3)],jacket,sg,.51,belt)
   # Inset service cover on the bevel, following the actual changing section.
   def inset(ya,yb,lo,hi,material,stand):
    cnt=max(1,ceil((yb-ya)/.198))
    for jx in range(cnt+1):
     yy=ya+(yb-ya)*jx/cnt;xc,zc,ww,hh=side(yy);cut0=min(ww,hh)*.51
     n0=len(V)
     for t0 in [lo,hi]:
      V.append((x+sg*k*(xc+ww-cut0*t0+stand),t+k*yy,z+k*(zc+hh-cut0*(1-t0)+stand)))
     if jx:F.append(tuple([n0-2,n0,n0+1,n0-1][::sg]));I.append(M.index(material))
   # Closed chamfered coamings. Each ring of vertices is evaluated on the local cheek.
   def hatch(ya,yb,ua,ub,bottom,top,mat0,trim):
    seg=max(2,ceil((yb-ya)/.313))
    rings=[]
    for z0,inset0 in [(bottom,.018),(top-.029,0.),(top,.028)]:
     l0=ya+inset0;r0=yb-inset0;us=ua+inset0*.41;ue=ub-inset0*.41
     corner=min((ue-us)*.175,(r0-l0)*.112,.065)
     coords=[(l0+corner*2.8+(r0-l0-5.6*corner)*j0/seg,us) for j0 in range(seg+1)]
     coords.extend([(r0,us+corner),(r0,ue-corner)])
     coords.extend([(r0-corner*2.8-(r0-l0-5.6*corner)*j0/seg,ue) for j0 in range(seg+1)])
     coords.extend([(l0,ue-corner),(l0,us+corner)])
     ring0=[]
     for yy,p0 in coords:
      xc,zc,ww,hh=side(yy);d0=min(ww,hh)*.51
      ring0.append(len(V));V.append((x+sg*k*(xc+ww-d0*p0+z0),t+k*yy,z+k*(zc+hh-d0*(1-p0)+z0)))
     rings.append(ring0)
    for q0,r0 in enumerate(rings):
     if q0==0:
      F.append(tuple(r0[::-sg]));I.append(M.index(gasket));continue
     old=rings[q0-1]
     for jx in range(len(r0)):
      F.append(tuple([old[jx-1],old[jx],r0[jx],r0[jx-1]][::sg]));I.append(M.index(trim))
    ids0=rings[-1]
    for jx in range(seg):
     F.append(tuple([ids0[jx],ids0[jx+1],ids0[-4-jx],ids0[-3-jx]][::sg]));I.append(M.index(mat0))
    for cap0 in [[ids0[seg],*ids0[seg+1:seg+4]],[ids0[-3],ids0[-2],ids0[-1],ids0[0]]]:
     F.append(tuple(cap0[::sg]));I.append(M.index(mat0))
   # Low-profile flush access spine with grouped fittings and unpainted repair leaves.
   for row0,(ya,yb) in enumerate([(-18.63,-9.43),(-8.94,6.74),(7.42,15.8)]):
    inset(ya,yb,.217,.746,gasket,.012)
    hatch(ya+.063,yb-.078,.238,.728,-.036,.052,recess,gasket)
    inset(ya+.13,yb-.155,.618,.676,inlayCoat,.062)
    inset(ya+.13,yb-.155,.287,.304,inlayCoat,.061)
    if row0==1:
     for q0,(la,lb,ma) in enumerate([(-8.68,-6.66,inlayCoat),(-6.58,-3.66,mottle),(-3.56,2.83,gasket),(2.94,6.53,mottle)]):
      hatch(la,lb,.335,.588,.042,.097,ma,recess)
      if q0!=2:
       for j0 in (la+.17,lb-.28):inset(j0,j0+.078,.416,.533,gasket,.108)
      else:
       for j0 in range(12):
        v0=la+.223+j0*.506
        inset(v0,v0+.286,.339,.58,recess if j0%5 else inlayCoat,.109)
       inset(la+.13,lb-.18,.545,.564,mottle,.12)
    else:
     for j0 in range(3):
      u0=(yb-ya-.58)/3;v0=ya+.29+j0*u0
      hatch(v0,v0+u0-.083,.338,.583,.042,.086,inlayCoat if j0==row0 else mottle,recess)
      for dy0 in [.15,u0-.35]:
       inset(v0+dy0,v0+dy0+.086,.37,.49,gasket,.102)
     inset(ya+.57,ya+1.82,.387,.47,chestnut,.097)
    for j0 in range(4):
     v0=yb-1.27+.226*j0;inset(v0,v0+.107,.704,.773,mottle,.084)
   ribbon(side,sg,-31,25,-.32,-.21,slate)
   for a,b0,m in [(-26,-21.2,ivory),(-20.6,-10,red),(-8.8,5.7,red),(8,10,red)]:
    ribbon(side,sg,a,b0,-.295,-.223,m,offset=.038)
   ribbon(side,sg,-16,15,-.125,.26,dark)
   for j in range(4):
    a=-15.6+j*7.46
    ribbon(side,sg,a,a+7.21,-.078,.214,slate if j!=1 else steel,offset=.041)
    for v in [a+.27,a+6.8]:
     ribbon(side,sg,v,v+.108,-.038,.155,dark,offset=.057)
    if j in (0,2):
     for ii in range(8):
      lo=a+.7+.74*ii
      ribbon(side,sg,lo,lo+.44,-.01,.146,dark,offset=.058)
    else:
     ribbon(side,sg,a+.7,a+5.8,.093,.127,bronze if j==1 else rub,offset=.062)
     for lo in [a+.7,a+1.27,a+2.14]:
      ribbon(side,sg,lo,lo+.36,-.022,.046,ivory,offset=.066)
   for la,lb in [(-30,-22),(-18,-10),(-7,5),(9,16)]:
    ribbon(side,sg,la,lb,-.35,.31,slate,True)
    ribbon(side,sg,la+.18,lb-.18,-.309,.272,armor,True,.049)
    ribbon(side,sg,la+.38,lb-.36,.143,.175,dark,True,.069)
    for l0 in (la+.35,lb-.5):ribbon(side,sg,l0,l0+.16,-.19,.08,bronze,True,.071)
   for a in [-23,-18,18,21]:
    ribbon(side,sg,a,a+.43,-.06,.23,ivory)
   # Lapped panel edges on the outer skin with localized handling marks.
   patina=r.Random(974+sg)
   for seam in [-20.8,-9.16,7.1,19.08]:
    for jx in range(9):
     v0=seam+patina.uniform(-.46,.5);d=patina.uniform(.258,.634)
     inset(v0,v0+patina.uniform(.025,.13),d,d+patina.uniform(.009,.041),patina.choice((slate,mottle,cover)),.044+jx*.0004)
   for edge0 in [-20.1,17.16]:
    inset(edge0,edge0+.063,.264,.689,slate,.022)
    inset(edge0+.071,edge0+.162,.316,.58,rub,.023)
   # Paired sculpted high shoulders with uninterrupted broad faces.
   ridge=loft([(-41,6,-1,2.4,1.4),(-23,8,5,4.7,3.1),(-6,7,11,5.9,4.45),(10,7,13,5.1,4.1),(28,6,13,4.6,2.75),(51,5,12,2.8,1.59),(57,5,12,2.78,1.59)],ceramic,sg,.33,[(-24,-23.7,dark),(-12,-11.6,dark),(3,3.28,dark),(15,15.4,slate),(26,26.4,dark),(45,45.33,dark),(53,57,slate)])
   ribbon(ridge,sg,-29,51,-.18,.15,dark,True)
   for yy0,yy1 in [(-30,-25),(-22,-13.2),(-11,-4),(-3.7,1.9),(5,14),(16,22)]:
    ribbon(ridge,sg,yy0,yy1,.238,.526,dark,True)
    ribbon(ridge,sg,yy0+.15,yy1-.15,.274,.498,cover,True,.052)
    if yy0 in [-22,5]:
     for j0 in range(11):
      v0=yy0+.5+j0*.67
      ribbon(ridge,sg,v0,v0+.371,.29,.47,slate if j0%5 else bronze,True,.073)
    else:
     ribbon(ridge,sg,yy0+.39,yy0+1.05,.321,.382,rub,True,.079)
   ribbon(ridge,sg,-24,-13,-.11,-.035,sill,True,.042)
   for j in range(9):
    a=-10+j*1.29;ribbon(ridge,sg,a,a+.78,-.137,.12,steel,True,.048)
   ribbon(ridge,sg,18,31,-.06,.07,bronze,True,.045)
   ribbon(ridge,sg,17,42,-.22,.07,slate)
   ribbon(ridge,sg,28,39,-.12,-.02,aura,False,.044)
   # Armour is a chamfered extrusion of an industrial silhouette, inclined inward.
   # All surface details stay beneath the continuous perimeter of the shield.
   def plate(path,depth,thick,ma,bev=.11,edge=None):
    n=len(path)
    if sum(A[0]*B[1]-B[0]*A[1] for A,B in zip(path,path[1:]+path[:1]))<0:path=path[::-1]
    offsets=[]
    for ix,A in enumerate(path):
     B=path[ix-1];C=path[(ix+1)%n]
     v1=Vector((B[1]-A[1],A[0]-B[0])).normalized()
     v2=Vector((A[1]-C[1],C[0]-A[0])).normalized()
     offsets.append((v1+v2)/max(.1,1+v1.dot(v2)))
    def face(idx,material):
     F.append(tuple(idx[::sg]));I.append(M.index(material))
    for j,(d,h) in enumerate([(depth,bev),(depth+bev*.09,bev*.68),(depth+bev*.68,bev*.09),(depth+bev,0),(depth+thick-bev,0),(depth+thick-bev*.68,bev*.09),(depth+thick-bev*.09,bev*.68),(depth+thick,bev)]):
     base=len(V)
     for m,(a,b) in enumerate(path):
      v=a+h*offsets[m].x;u=b+h*offsets[m].y
      V.append((x+k*sg*(d-.065*(u-8)),t+k*v,z+k*u))
     if j==0:face(list(reversed(range(base,base+n))),ma)
     else:
      for l0 in range(n):
       p=base+l0;q=base+(l0+1)%n
       if j!=4:smooth_faces.append(len(F))
       face([p-n,q-n,q,p],ma if j==4 else edge or ma)
    face(list(range(base,base+n)),ma)
   # Irregular panel changes stay within the bearing surface.
   plate([(-26,1),(-17,7),(-9,9.6),(18,9.6),(25,3),(25,-1),(-22,-1)],10.7,10.12,slate,.48,armor)
   plate([(-21,5.5),(-14,9.63),(-10,10.03),(16,10.03),(20,7.5),(21,5.5)],11.37,10.01,dark,.14)
   # Narrow recessed joint and inset inner layer straddle the foot.
   plate([(-18.6,8.7),(-15.88,11),(-13.91,11.52),(14.85,11.52),(16.36,10.82),(18.1,8.7)],11.2,9.54,rubber,.24,slate)
   plate([(-15.48,10.55),(-14.13,11.68),(13.73,11.68),(14.95,10.55)],11.81,8.69,shade,.168)
   plate([(-19.8,6.9),(-15.36,10.11),(-12.7,10.79),(13.05,10.8),(17.77,9.39),(18.9,6.46)],20.48,1.74,ceramic,.09,slate)
   plate([(-15.99,9.29),(-13.16,10.59),(12.81,10.59),(16.42,9.3),(15.62,8.39),(-15.58,8.39)],22.207,.112,shade,.04)
   plate([(-8.9,8.78),(-8.37,10.23),(8.12,10.23),(8.95,8.78)],22.31,.16,slate,.037,cover)
   plate([(-7.64,9.09),(-7.42,9.89),(7.12,9.89),(7.44,9.09)],22.463,.05,dark,.02)
   for v0 in [-11.44,11.44]:
    plate([(v0-2.12,8.32),(v0-2.12,10.97),(v0-1.23,11.72),(v0+1.23,11.72),(v0+2.12,10.97),(v0+2.12,8.32)],19.59,2.87,dark,.066,armor)
    plate([(v0-1.74,8.51),(v0-1.74,10.52),(v0-1.22,11.02),(v0+1.22,11.02),(v0+1.74,10.52),(v0+1.74,8.51)],22.44,.172,slate,.035,armor)
    for dy in [-1.056,0,1.056]:
     for R0,M0,D0 in [(.158,recess,22.599),(.124,sill,22.638),(.084,slate,22.667)]:
      plate([(v0+dy+R0*cos(q*tau/16),9.74+R0*sin(q*tau/16)) for q in range(16)],D0,.064,M0,.012)
   for v0 in [-6.74,-6.11,-5.48,-4.85,4.23,4.86,5.49,6.12]:
    plate([(v0,9.18),(v0+.39,9.18),(v0+.39,9.82),(v0,9.82)],22.51,.115,sill,.021)
   plate([(-3.96,9.23),(3.55,9.23),(3.55,9.75),(-3.96,9.75)],22.51,.086,bronze,.027)
   # Connected core and two opposing faces separated by a deep rebate.
   body=[(-16,8),(-15,12),(-5,19),(2,22.6),(23,22.6),(32,20.1),(32,17.7),(12,11),(7,7)]
   plate(body,13.4,5.3,dark,.058,slate)
   # Recessed access band on the inclined plane facing aft.
   def slopingFace(v0,v1,lo,hi,lift,material):
    k0=len(V)
    for a0,b0 in [(v0,lo),(v0,hi),(v1,hi),(v1,lo)]:
     hh=12+7*a0
     V.append((x+sg*k*(b0-.065*(hh-8)),t+k*(-15+10*a0-lift*.574),z+k*(hh+lift*.819)))
    F.append(tuple(range(k0,k0+4))[::sg]);I.append(M.index(material))
   slopingFace(.079,.949,13.72,18.35,.024,shade)
   slopingFace(.099,.928,13.84,18.21,.061,armor)
   slopingFace(.131,.881,14.04,17.92,.082,dark)
   for n0 in range(9):
    v0=.143+.052*n0
    slopingFace(v0,v0+.027,14.25,17.72,.113,cover if n0%5 else bronze)
   slopingFace(.621,.865,14.18,17.74,.12,slate)
   slopingFace(.679,.692,14.38,16.41,.14,rub)
   slopingFace(.715,.726,14.38,15.54,.14,sill)
   slopingFace(.743,.801,17.2,17.47,.15,red)
   for depth in (12.62,18.67):
    plate([(-14.2,11),(-14.4,12),(-4.6,18.74),(2.32,22.21),(21.75,22.21),(27.1,20.43),(6.1,18.57),(-1.3,13.26)],depth,.84,cover,.059,slate)
    plate([(-10,10.1),(-1.26,13.18),(6.18,18.526),(30.97,20.365),(30.97,18.32),(11.55,11.85),(6,10.1)],depth,.84,ceramic,.048,slate)
   plate([(2.1,21.41),(3.2,21.86),(19.7,21.86),(21.07,21.41)],19.507,.047,sill,.015)
   plate([(-4.4,18.48),(2.43,21.92),(3.6,21.92),(-3.4,18.48)],19.504,.041,red,.012)
   plate([(1.5,18.98),(3.53,20.73),(19.5,20.73),(21,20.35),(5.86,19.22)],19.5,.06,slate,.016)
   plate([(4.1,19.95),(4.45,20.27),(13.28,20.27),(12.91,19.95)],19.557,.047,aura,.014)
   plate([(2.98,14.92),(7.13,17.98),(25.4,19.19),(19.1,17.18)],19.5,.067,dark,.024)
   for j in range(16):
    y0=7.57+j*.635;zz=16.21+j*.0635
    plate([(y0,zz),(y0+.253,zz+.03),(y0+.93,zz+1.08),(y0+.67,zz+1.08)],19.55,.071,inlayCoat if j in (0,6,12) else sill,.016)
   for j in range(3):
    y0=-12+j*1.05
    plate([(y0,12.26),(y0+.44,12.26),(y0+1.68,13.87),(y0+1.24,13.87)],19.505,.05,ivory,.012)
   # Inset service patch, compressed kerf marks and a fine anti-glare strip.
   def scribe(u,v,end,top,wid,ma,depth=19.51):
    du=end-u;dv=top-v;A=wid*dv/hypot(du,dv);B=-wid*du/hypot(du,dv)
    plate([(u+A,v+B),(end+A,top+B),(end-A,top-B),(u-A,v-B)],depth,.021,ma,min(.006,wid*.28))
   # Raking light catches touch-up paint along recessed fasteners and panel joins.
   rand0=r.Random(2958+sg)
   for xa,za,xb,zb in [(-10.31,11.19,-5.73,12.83),(8.2,12.34,11.37,12.99),(14.81,13.33,16.84,13.96),(3.11,21.26,12.63,21.26),(22.66,19.26,28.66,19.75)]:
    for j2 in range(18):
     t0=rand0.random()
     yy0=xa+(xb-xa)*t0;zz0=za+(zb-za)*t0+rand0.uniform(-.072,.095)
     scribe(yy0,zz0,yy0+rand0.uniform(.046,.29),zz0+rand0.uniform(-.04,.072),rand0.uniform(.007,.019),rand0.choice([mottle,recess,armor,inlayCoat]),19.518+.0001*j2)
   # Fine changes in the surface finish interrupt the specular line.
   for y0,z0,y1,z1 in [(-12.02,13.88,-10.8,14.69),(-7.13,17.26,-6.94,17.39),(2.61,22.09,4.31,22.09),(6.4,22.09,7.49,22.09),(17.39,22.09,20.84,22.09)]:
    scribe(y0,z0,y1,z1,.053,slate)
   for aa,bb in [((-10,14.91),(-7.16,12.05)),((-1.37,19.69),(1.93,18.04)),((15,13.44),(17.21,16.44)),((26.83,18.23),(27.44,18.88))]:
    scribe(*aa,*bb,.041,dark)
   for aa,bb in [((-9.76,14.82),(-8.62,13.64)),((-1,19.72),(.062,19.2)),((15.3,13.54),(16.23,14.81))]:
    scribe(*aa,*bb,.027,sill)
   for depth in (12.59,19.506):
    scribe(-13.32,12.37,-5.11,18.1,.042,slate,depth)
    scribe(-7.39,15.89,-4.5,17.91,.038,sill,depth)
    scribe(-3.9,18.21,2.2,21.29,.055,dark,depth)
    scribe(3,21.14,18.3,21.14,.032,slate,depth)
   for dy in [0,1,1.74]:
    scribe(9.25+dy,21.49,9.57+dy,21.81,.076,ceramic,19.552)
   for yy,zz,w0 in [(-8.9,14.95,.46),(-7.4,14.41,.57),(-6.94,14.1,.52)]:
    scribe(yy,zz,yy+w0,zz+.11,.053,sill)
   for l0 in range(13):
    b0=7.03+l0*.78
    scribe(b0,14.02+l0*.209,b0+.242,14.06+l0*.209,.034,bronze)
   # Interrupted panel rebates, with an insert on the inside face.
   for d0 in [12.58,19.503]:
    scribe(-13.06,12.33,-10.91,13.84,.113,dark,d0)
    scribe(-9.48,14.77,-6.0,17.06,.085,dark,d0)
    scribe(-4.31,18.27,-1.84,19.52,.088,bronze,d0)
    scribe(7.26,21.97,8.19,20.22,.043,slate,d0)
    scribe(21.2,21.98,21.76,20.39,.057,slate,d0)
   plate([(-5.02,14.93),(-3.02,16.67),(-.42,17.82),(-2.16,15.22)],19.51,.082,slate,.025)
   plate([(-4.54,15.13),(-2.77,16.62),(-1.04,17.42),(-2.33,15.39)],19.582,.061,armor,.019)
   for v0 in [1.3,1.79,3.22]:
    scribe(v0,13.07+.215*v0,v0+.5,13.72+.215*v0,.081,dark)
   # Flush seam, inspection hatch, and a restrained boundary of worn bare metal.
   for yy,zz,diam in [(-5.94,16.48,.177),(-3.94,14.96,.19),(.88,18.77,.158),(6.5,14.68,.18),(9,15.31,.17),(21.37,18.26,.084)]:
    for R0,M0,D0 in [(diam*1.01,slate,19.504),(diam*.64,sill,19.54)]:
     plate([(yy+R0*cos(q*tau/12),zz+R0*sin(q*tau/12)) for q in range(12)],D0,.049,M0,.014)
   for v0,z0 in [(-7.23,15.28),(-6.6,15.67),(-6,16.05)]:
    plate([(v0,z0),(v0+.15,z0+.08),(v0+.68,z0-.63),(v0+.51,z0-.71)],19.508,.045,slate,.012)
   plate([(10,14.7),(10.84,15.51),(15.26,16.16),(14.51,15.42)],19.507,.043,slate,.015)
   for v0 in [10.78,11.28,11.78,12.28]:
    u0=14.97+.151*(v0-10.78)
    plate([(v0,u0),(v0+.25,u0+.024),(v0+.48,u0+.34),(v0+.23,u0+.32)],19.545,.05,ivory,.016)
  # Long, shadowed break between the two shells.
  loft([(-37,0,-2,2,1.1),(-23,0,2.4,2.12,1.85),(-15,0,5.38,1.87,2.1),(-1,0,10.42,1.69,1.86),(17,0,12.11,1.4,1.63),(43,0,10,1,1)],jacket,marks=[(-28,-27.72,steel),(-22,-21.79,dark),(-8,-7.77,dark),(9,9.33,sill)])
 def crown(x,t,z,k):
  head=len(V)
  build_mantle(x,t,z,k)
  name='舰背主造型' if hero and k>1.3 else '侧舷造型' if hero and abs(x)>1 else '舰背次级造型'
  zones.setdefault(i,[]).append((head,len(V),name+' · '+str(round(t))+(' L' if x<0 else ' R' if x>0 else ''),[]))
 def finish():
  # Deliberate panel layout is generated on the surface of each shell.
  mesh=__import__('bpy').data.meshes.new(role);mesh.from_pydata(V,[],F)
  for a in M:mesh.materials.append(a)
  mesh.polygons.foreach_set('material_index',I);mesh.update()
  flags=[False]*len(F)
  for ix in smooth_faces:flags[ix]=True
  mesh.polygons.foreach_set('use_smooth',flags)
  return mesh
 def carrier(block=False):
  # Closed chamfered lofts in horizontal slices, in the local coordinates of the mother ship.
  def level(cx,cy,rx,ry,z,c):
   c=min(c,rx*.83,ry*.83)
   return [(cx+dx,cy+dy,z) for dx,dy in [(rx,-ry+c),(rx,ry-c),(rx-c,ry),(-rx+c,ry),(-rx,ry-c),(-rx,-ry+c),(-rx+c,-ry),(rx-c,-ry)]]
  def bridge(rows,m,edge=None):
   n=len(rows[0])
   for j,row in enumerate(rows):
    p=len(V);V.extend(row)
    if j==0:F.append(tuple(reversed(range(p,p+n))));I.append(M.index(m))
    else:
     for h in range(n):
      a,b=p+h,p+(h+1)%n
      F.append((a-n,b-n,b,a));I.append(M.index(edge if edge and j in (1,len(rows)-1) else m))
   F.append(tuple(range(p,p+n)));I.append(M.index(m))
  def deck(cx,cy,z,wx,wy,h,c,ma,d=.42,edge=None):
   d=min(h*.38,wx*.2,wy*.2,d)
   bridge([level(cx,cy,wx-l,wy-l,k0,c-l*.43) for k0,l in [(z,d),(z+d,0),(z+h-d,0),(z+h,d)]],ma,edge)
  def tier(track,ma):
   bridge([level(*args) for args in track],ma)
  def named(label):
   nonlocal start
   zones.setdefault(0,[]).append((start,len(V),label,[]));start=len(V)
  start=len(V)
  if block:
   beam([(-148,0,0,181,32),(65,0,0,220,43),(252,0,0,188,52),(555,0,0,111,42),(622,0,0,72,27)],slate,.65)
   beam([(100,0,64,18,8),(170,0,82,40,22),(260,0,82,28,14)],armor)
  # Broad decks. Inner and outer edges follow separate profiles.
  stations0=[(196,187),(262,241),(346,307),(523,307),(616,257),(662,232),(735,202),(795,198),(870,196),(901,196)]
  def width(y):
   for (v,w),(e,h0) in zip(stations0,stations0[1:]):
    if y<=e:return w+(h0-w)*(y-v)/(e-v)
   return 126
  def shelf(sg,start,end,z,h,inset,inner,ma,bv=.5):
   rows=[start]+[y for y,d in stations0 if start<y<end]+[end]
   beam([(y,sg*(width(y)-inset+max(inner,52 if y>=616 else 0))*.5,z,(width(y)-inset-max(inner,52 if y>=616 else 0))*.5,h) for y in rows],ma,bv)
  for sg in (-1,1):
   # A raked lower body, open-sided galleries and a broad flight deck.
   beam([(145,sg*120,-12,83,23),(280,sg*127,-18,87,30),(380,sg*127,-24,99,34),(595,sg*144,-22,103,32),(687,sg*145,-14,82,29),(810,sg*128,-4,69,26),(971,sg*111,9,52,17)],slate,.7)
   shelf(sg,227,875,-37,6.4,26,17,armor,.77)
   shelf(sg,218,880,-24,7.3,14,15,ceramic,.55)
   shelf(sg,207,885,4,20,54,32,dark)
   shelf(sg,220,894,28,6.5,7,46,armor)
   shelf(sg,210,896,42.3,14,43,62,slate)
   if sg>0:
    # Preserve the working surface. Step the primary load path back from the cut end.
    shelf(sg,200.6,901,59,5.5,6,59,dark,.46)
    shelf(sg,201.25,901,66.05,3.65,1.5,56.4,slate,.43)
    shelf(sg,196,901,70.76,1.24,0,55,pale,.42)
    shelf(sg,196.74,212,69.15,.45,1.3,55.46,armor,.36)
    shelf(sg,197.6,213,63.35,.95,3.6,56.9,cover,.47)
    # Continuous recessed chase, local framing and a half-open connection bay.
    bar(199.31,201.5,121,66.45,64,2.41,recess)
    bar(198.23,199.85,121,68.42,64,.28,sill)
    bar(198.14,200.39,121,64.85,64,.287,slate)
    for offset,paint in [(0,bronze),(.64,recess)]:
     bar(198.53,199.59,120,65.29+offset,63,.158,paint)
    for jx,xx in enumerate([57.8,63.6,76.1,85.4,100.8,116.2,125.4,137.2,156.5,169.5,183.6]):
     beam([(196.94,xx,66.8,.49,2.07),(197.89,xx,66.57,.78,2.82),(201.64,xx,66.43,.83,3.4)],inlayCoat,.36)
     bar(196.75,197.05,xx,66.84,.34,1.7,recess)
     for zbolt in (65.65,68.07):
      lathe(xx,196.92,zbolt,[(-.24,.01),(-.24,.114),(-.18,.14),(.11,.14)],steel,False,12)
     beam([(198.63,xx,61.99,.78,.63),(200.54,xx,58.95,.88,.92),(203.2,xx,57.02,.97,.77)],slate,.31)
    for ya,yb in [(56.1,63.44),(64.06,78.7),(79.3,96.1),(96.74,121.77),(122.31,146.13),(146.63,168.11),(168.67,185.8)]:
     bar(195.55,196.31,(ya+yb)*.5,70.89,(yb-ya)*.5,.87,faded if ya<79 else pale)
     bar(195.44,196.47,(ya+yb)*.5,70.13,(yb-ya)*.487,.098,sill)
     for xx in (ya+.64,yb-.64):
      lathe(xx,195.61,70.84,[(-.16,.01),(-.16,.122),(-.05,.155),(.1,.155)],slate,False,16)
    for jx,xx in enumerate([68.56,93.41,109.42,143.55,174.93]):
     bar(197.18,200.12,xx,67.17,4.46,1.12,gasket)
     bar(196.92,197.67,xx,67.36,4.01,.79,glass)
     for q0 in range(4):
      cx=xx-2.91+q0*1.94
      bar(196.836,197.05,cx,67.38,.838,.291,port if jx in (0,4) else litpane if q0 in (0,1) else cover)
     for zrail in (66.41,68.26):bar(196.45,199.1,xx,zrail,4.51,.147,armor)
     for sign in [-1,1]:
      bar(196.64,197.85,xx+4.18*sign,67.34,.16,.81,slate)
    for xx in (57.12,80.12,126.8,152.46):
     bar(197.85,199.52,xx+1.4,67.21,1.94,.9,dark)
     for q0 in range(5):bar(197.59,197.96,xx+q0*.67,67.24,.113,.65,inlayCoat)
    # Short access leaves just above the outer stringer.
    for xa,xb,tail,coat in [(57,62,217,armor),(62.34,72.4,209.1,pale),(72.69,86.2,213.28,faded),(86.42,92,218.16,pale)]:
     mid=(xa+xb)*.5
     deck(mid,(tail+197)*.5,71.975,(xb-xa)*.5,(tail-197)*.5,.129,.47,slate,.037)
     deck(mid,(tail+197)*.5,72.097,(xb-xa)*.5-.14,(tail-197)*.5-.16,.085,.39,coat,.022)
     for cx in [xa+.57,xb-.57]:
      bar(197.59,199.11,cx,72.216,.117,.06,inlayCoat)
    for yy in [200.1,209.85,221.47,234.62]:
     bar(yy,yy+.43,55.11,70.56,.46,1.06,slate)
    bar(196.7,237,55.64,69.35,.27,.183,bronze)
   else:
    shelf(sg,197,901,59,5.5,6,59,dark,.46)
    shelf(sg,196,901,67.2,4.8,0,55,pale,.57)
   if sg<0:
    beam([(-107,-138,65,61,7),(-62,-142,65,69,7),(110,-144,65,69,7),(195,-128,65,58,7),(224,-121,65,65,7)],armor,.48)
    beam([(-96,-151,49,31,14),(2,-143,48,52,15),(207,-134,46,49,18)],slate,.67)
   for j,(ya,yb) in enumerate([(202,262),(262,346),(346,436),(436,527),(527,616),(616,662),(662,735),(735,795),(795,870)]):
    for v in (ya+2,yb-3):
     beam([(q,sg*(width(q)-28),3.1,18,23) for q in (v,v+2.32)],steel,.49)
     beam([(q,sg*(width(q)-24),45,19,11.5) for q in (v,v+3.1)],ceramic,.55)
  # Protect the two cut ends with a continuous brow, inset frame and utility band.
  for yc,x0,x1 in [(-107,-197,-79)]:
   xmid=(x0+x1)*.5
   for h0 in [66,69.5]:
    bar(yc-.47,yc+.33,xmid,h0,(x1-x0)*.49,.47,slate)
   bar(yc-.43,yc+.22,xmid,67.75,(x1-x0)*.477,1.49,dark)
   for n0 in range(10):
    x2=x0+9+n0*(x1-x0-16)/9
    bar(yc-.65,yc-.35,x2,67.88,4.1,1.31,cover if n0%3 else slate)
    if n0%3==0:bar(yc-.81,yc-.56,x2,67.83,2.71,.31,port if n0 in (0,9) else bronze)
    if n0 in [0,4,8]:
     bar(yc-.83,yc+.56,x2+5.05,67.91,.69,3.48,sill)
  # Deep sponsons below the open galleries carry the overhanging armour.
  for sg in [-1,1]:
   for start0,stop0,depth0 in [(267,319,9),(354,415,0),(537,605,6),(670,723,7),(805,836,5)]:
    def outlay(a0,b0,offset,ht,rad,half,m):
     beam([(q,sg*(width(q)-offset),ht,rad,half) for q in (a0,b0)],m,.55)
    beam([(q,sg*(width(q)-d),h0,w0,hh) for q,d,h0,w0,hh in [(start0,32,4,9,11),(start0+8,19+depth0,2,15,22),(stop0-7,19+depth0,2,15,20),(stop0,35,5,10,12)]],ceramic,.61)
    outlay(start0+8,stop0-7,4.5+depth0,1,1.34,11.3,slate)
    for h2 in (-7.4,9.2):
     outlay(start0+10,stop0-9,3.19+depth0,h2,.32,.42,sill)
    for n0 in range(6):
     q=start0+11+n0*(stop0-start0-21)/6
     outlay(q,q+1.7,3.04+depth0,1,.57,6.65,steel if n0%4 else bronze)
    outlay(start0+9,stop0-9,13+depth0,46,9.1,11,slate)
    outlay(start0+10,stop0-10,4.3+depth0,46,.64,8.1,cover)
    outlay(start0+12,stop0-12,3.54+depth0,48,.32,.82,bronze)
   for t0 in [350,391,424,475,511]:
    bar(t0,t0+5.8,sg*300,65,7.9,4.6,ceramic)
    bar(t0+.69,t0+5.16,sg*308.1,65,.36,3.95,sill)
    for h0 in (63,67):hub(sg,308.52,t0+2.8,h0,.61,steel)
  named('01 · 三层舷廊和底舱')
  # Uninterrupted offset deck and the apron at the bow.
  deck(0,454,54,64,186,18,13,slate,1.3)
  deck(0,549,-48,126,96,119,11,slate,2.3)
  for sx in [-132,132]:
   deck(sx,405,72,52,205,.46,11,pale,.16)
  deck(-132,52,72,51,147.9,.46,13,faded,.15)
  named('02 · 贯通甲板')
  # Two separated superstructures with broad cantilevered control decks.
  for idx,(cx,cy,sc) in enumerate([(-33,435,1.),(-40,569,.65)]):
   def box(dx,dy,z,rx,ry,H,C,m,b=.55,e=None):
    deck(cx+dx*sc,cy+dy*sc,72+z*sc,rx*sc,ry*sc,H*sc,C*sc,m,b*sc,e)
   def base(seq,ma):
    tier([(cx+x*sc,cy+v*sc,r*sc,w*sc,72+z*sc,c*sc) for x,v,z,r,w,c in seq],ma)
   def line(dx,dy,z,dx1,dy1,z1,rad,m):
    tube([(cx+dx*sc,cy+dy*sc,72+z*sc),(cx+dx1*sc,cy+dy1*sc,72+z1*sc)],rad*sc,m,10)
   def post(x,y,z,h,r,m):
    lathe(cx+x*sc,cy+y*sc,72+z*sc,[(0,0),(0,sc*r),(h*sc,sc*r*.79),(h*sc,0)],m,True,20)
   if idx:
    # Low machinery island, aft-facing galleries, twin offset service fins.
    box(0,0,-2,47,91,11,12,slate)
    base([(0,0,8,44,84,13),(0,1,28,38,76,14),(0,1,35,38,76,14)],ceramic)
    box(0,1,35,40,78,4,12,steel)
    box(-2,-10,39,32,55,7,12,glass)
    box(-2,-10,46,36,58,2.7,10,cover)
    for n0 in range(16):
     box(30,-53+5.3*n0,40,.15,1.76,2.62,.09,litpane if n0 in [3,7,8,12] else slate)
    for side in [-1,1]:
     base([(side*18,15,48,10,32,5),(side*18,21,73,9,21,4),(side*18,30,87,6,11,3)],slate)
     box(side*18,29,86,6.8,11.7,2.8,3,armor)
     box(side*18,29,88,4.8,9,.7,2,dark)
     for a0 in range(7):
      box(side*18,22+2.36*a0,88.7,4,.51,.68,.18,sill)
     for a0 in range(4):
      box(side*38.75,-50+23*a0,16,1.4,8.1,15,1,slate)
      for v0 in range(4):box(side*40.18,-50+23*a0,17+v0*3.13,.21,7,1.17,.15,steel)
     post(side*29,-41,47,18,1.1,sill)
     post(side*29,-41,63,10,.54,bronze)
     box(side*29,-41,73,.69,.69,1,.3,ember)
    box(0,-28,48,15,22,6,5,armor)
    post(0,-28,54,4,10,slate)
    lathe(cx,cy-28*sc,72+58*sc,[(sc*h,sc*r) for h,r in [(0,10),(4,9.7),(8,7.5),(10,3.5),(10.4,0)]],sheath,True)
    named('04 · 辅助塔楼')
    continue
   box(0,0,-3,47,82,12,19,slate,2.3)
   base([(0,0,7,44,80,19),(0,-2,26,37,62,14),(0,1,29,35,60,13)],jacket)
   box(0,1,29,37,63,3.2,15,jacket)
   box(0,1,32,32,59,6,12,glass)
   base([(0,1,38,34,60,12),(-3,4,54,27,47,11),(-5,5,67,26,39,9)],jacket)
   box(-2,4,56,31,49,4,12,armor)
   base([(-4,4,66,29,42,9),(-2,8,75,38,53,12)],slate)
   box(-2,8,75,39,54,3.6,13,jacket)
   base([(-2,8,78.6,35,52,12),(-2,8,86,38.8,55,12)],glass)
   box(-2,8,86,41,57,4,14,jacket,1.05)
   box(-5,4,90,26,39,3,8,slate)
   for sign in [-1,1]:
    for j0 in range(9):
     v=-29+7.5*j0
     box(sign*29-2,v,90,1.35,2.9,.81,.64,sill if j0%4 else faded)
    box(sign*36-2,8,90,1.15,37,.56,.71,bone)
    for dy in [-30,32]:line(sign*32,dy,88,sign*23,dy,97,.66,steel)
   base([(-8,-2,92,15,20,5),(-10,5,119,7,11,2.6)],slate)
   box(-10,5,117,11,15,4,3,steel)
   # Glazing with metal mullions on all four faces.
   rt=r.Random(1315)
   for sign in [-1,1]:
    for j in range(34):
     v0=-31+j*2.35
     line(-2+sign*35.12,v0,78.55,-2+sign*38.89,v0,86,.28 if j%5 else .56,sill)
     if j<33 and rt.random()<.56:
      v=cy+v0+1.17
      beam([(v-.86,cx-2+sign*36.68,81.34,.21,.73),(v+.86,cx-2+sign*36.68,81.34,.21,.73)],litpane if j not in [2,3,19] else port)
     box(sign*32.12,v0,33,.19,.86,1.76,.16,litpane if j%7 in [0,1,2,5] else glass)
    for j in range(13):
     u=-24+j*3.67
     line(u,8+sign*52.13,78.41,u,8+sign*55.11,86,.32,steel)
     if j in [0,1,3,5,6,7,9,10]:
      line(u+.51,8+sign*53.21,81,u+3.21,8+sign*53.21,81,.62,litpane)
    # Solid projecting transom and recessed intervals between glazing ribs.
    box(-2,8+sign*54.6,84.52,23,1.01,.81,.54,steel)
    box(-2,8+sign*53.48,79.23,23,1.11,.64,.51,cover)
    box(-2+sign*37.95,8,84.62,1,41,.72,.58,jacket)
    box(-2+sign*35.95,8,79.24,.96,41,.55,.39,cover)
    for n2 in range(12):
     v=-28+n2*6.42
     if n2 in (1,3,4,6,9):
      box(-2+sign*36.54,v,81.14,.14,1.83,1.16,.095,litpane if n2!=3 else port)
    box(0,sign*63,31,19,1.28,2.1,.69,slate)
    for v0 in [-39,-25,16,29,45]:
     box(sign*32,v0,34,3.83,1.56,5.41,.8,slate)
    for dx,dy,ht in [(24,35,29),(26,-28,18),(-1,-37,24)]:
     post(sign*dx-2,dy,89,ht*.6,1.18,steel)
     post(sign*dx-2,dy,89+ht*.6,ht*.4,.49,armor)
     if ht==29:box(sign*dx-2,dy,89+ht,.52,.52,.85,.19,ember)
    for j0 in range(6):
     v=-44+16*j0
     if j0 in (2,3,4):continue
     box(sign*38.7,v,13,2.48,5.5,11.6,1.4,slate)
     box(sign*41.3,v,14,.34,4.41,9.47,.29,dark)
     for nq in range(5):
      box(sign*41.72,v,14.66+1.88*nq,.29,4.42,.53,.21,armor if j0!=4 else bronze)
    for q in range(5):
     v=-24+13.05*q
     box(sign*26-4.25,v,60,1.01,5.8,5,.67,slate)
     box(sign*27-4.13,v,61,.35,4.6,1.5,.16,litpane if q!=1 else glass)
    for j in range(11):
     v=cy-36+j*8.3
     bar(v,v+4.85,cx+sign*37-2,72+88,.45,.25,bronze if j==9 else dark)
    box(-2+sign*39,0,90,1,1,.72,.39,ember)
    box(-10+sign*12,5,102,2.2,16,2.5,1.21,cover)
    line(-10+sign*11,4,92,-10+sign*22,6,106,1.03,sill)
    post(-10+sign*21,6,105,13.6,.7,steel)
   post(-10,5,120,12,2.08,slate)
   post(-10,5,132,15,.71,steel)
   post(-10,5,147,1.12,.91,ember)
   box(-10,4,125,17,3,1.56,1,steel)
   box(-10,4,126.5,16.1,2,2.8,.63,slate)
   for q in range(4):box(-10,-12,99+3.68*q,7.81,.56,1.22,.41,slate)
   for sign in (-1,1):
    # Integral side gallery. Cast a cap shadow on the window belt.
    box(sign*40,3,16.7,4.22,23.7,5.1,1.35,glass)
    box(sign*40,3,21.83,4.49,24.5,1.05,1.28,slate)
    box(sign*40,3,16,4.28,24.1,1.11,1.29,armor)
    for j0 in range(14):
     box(sign*44.16,-18+j0*3.14,18,.16,1.22,1.36,.107,litpane if (j0+sign)%4 else dark)
    box(sign*40,4,10.5,4.32,24,5.4,1.6,jacket)
    for n0 in [-18,-15,21]:
     box(sign*44.28,n0,11,.19,.57,4.42,.11,sill)
    for dy in (-45,42):
     box(sign*28,dy,68,4,3,6,1.4,slate)
     line(sign*19,dy,60,sign*31,dy,74,.81,steel)
    for row in [82.03,84.31]:
     for q in range(7):
      u=-24+q*7.5
      line(u,8+sign*(52+(row-78.6)*.405+.13),row,u+5.18,8+sign*(52+(row-78.6)*.405+.13),row,.28,litpane if q%3 else bronze)
   # Rear terrace and its set-back service housing.
   box(-2,-47,40,18,14,7,4,slate)
   box(-2,-57,42,13,6,3,1.4,cover)
   for q in range(8):box(-12+q*3,-63,43.2,1.14,.11,1.21,.06,glass if q%3 else litpane)
   post(13,21,92,4.4,6.9,slate)
   lathe(cx+13,cy+21,168,[(0,6.1),(2.6,5.7),(4.76,4.4),(6.21,2.36),(6.7,0)],sheath,True)
   for sign in [-1,1]:
    for y0 in [sign*53]:
     for x0 in [-15,0,15]:
      box(x0,y0,44,6.57,2.3,6,1.4,slate)
      for q in range(6):
       box(x0,y0+copysign(2.37,y0),44.52+.82*q,5.62,.29,.39,.17,steel)
    for r1 in (-29,0,29):
     box(sign*31-1,r1,42,1.89,10,9,1.8,cover)
     box(sign*33-1,r1,43.5,.47,9,5,.61,slate)
     for n0 in range(5):box(sign*33.56-1,r1-7.5+3.57*n0,45,.18,1,1.54,.16,glass if n0 in (0,2) else litpane)
   for v0 in (-12,14):
    box(-2,v0,95,16,1,.85,.48,steel)
   # External structural frames, recessed trunks and transverse cantilever.
   for sign in (-1,1):
    for face0 in (-1,1):
     beam([(cy+v*face0,cx+sign*x,72+h,w,hh) for v,x,h,w,hh in ([(39,28,72,3.21,1.83),(49,36,60,3.45,2.67),(71,52,22,3.64,3.47),(84,58,4,4.44,2.83)] if face0==1 else [(84,58,4,4.44,2.83),(71,52,22,3.64,3.47),(49,36,60,3.45,2.67),(39,28,72,3.21,1.83)])],slate,.44)
     box(sign*58,face0*83,.2,7.21,9.76,5,2.5,cover)
     line(sign*57,face0*82,8,sign*34,face0*39,40,.77,sill)
     line(sign*55,face0*79,10,sign*39,face0*28,12,1.03,jacket)
     line(sign*37,face0*51,61,sign*52,face0*70,23,1.17,bone)
     for off in [-1,1]:
      line(sign*(58+off*3.6),face0*83,6,sign*(35.9+off*3.6),face0*49.25,60,.52,steel)
     for u in [.17,.42,.78]:
      box(sign*(58-22*u),face0*(83-34*u),6+54*u,3.94,3.93,.83,.81,cover)
     for j0 in range(4):
      box(sign*(26+j0*1.7),face0*41,63,.46,3.46,6,.26,sill)
    for v in [-38,-24,-15,11,25,34]:
     line(sign*31-3,v,42,sign*24-4,v,56,.51,steel)
    box(sign*40,6,73,8,21,3,2,slate)
    box(sign*43,6,76,5,20,2.1,2,cover)
    for q in range(9):
     box(sign*47.97,-11+q*4.16,76.04,.31,1.17,1.45,.2,litpane if q%3 else glass)
    for q in [-17,-11,12,19]:
     line(sign*28,4+q,62,sign*45,4+q,73,.82,sill)
    for h0 in [19.8,24,43,49,64.4,76.7,88.3]:
     d0=38 if h0<27 else 27 if h0<53 else 23 if h0<71 else 39
     box(sign*(d0-2),1,h0,1.4,34,.52,.39,steel)
   for q in [-1,1]:
    box(q*8-8,4,107,2.3,13,8,1.42,slate)
    for j0 in range(5):box(q*10-8,4,107.7+j0*1.32,.53,11,.44,.31,sill)
    post(q*9-10,13,118,11,1.41,dark)
    post(q*9-10,13,129,9,.52,steel)
   # Contract the trunk while keeping the upper deck overhang.
   for vi in range(start,len(V)):
    u,v,w=V[vi]
    f0=min(1,max(0,(w-130)/18))
    V[vi]=(cx+(u-cx)*(.791+.165*f0),cy+(v-cy)*(.855+.113*f0),w)
   named('03 · 主舰岛')
  # A broad, armoured shoulder sweeps into two independent bow decks.
  # The slot remains open below the keel. Each cross section is closed.
  def flank(sg,values,m,bv=.51):
   beam([(q,sg*(u+v)*.5,h,(v-u)*.5,d) for q,u,v,h,d in values],m,bv)
  def piece(sg,a,b,x1,x2,z0,z1,m,bev=.42):
   deck(sg*(x1+x2)*.5,(a+b)*.5,z0,(x2-x1)*.5,(b-a)*.5,z1-z0,bev*2,m,bev)
  # The cross member closes the end of the hangar. It does not span the slot.
  deck(0,632,10,66,15,60,6,ceramic,1.25)
  deck(0,637,47,62,12,25,4,pale,.73)
  for sg in [-1,1]:
   flank(sg,[(600,47,230,5,42),(661,41,222,9,41),(714,42,194,13,38),(869,50,183,21,28),(1003,57,170,29,21),(1044,68,158,32,12)],ceramic,.72)
   flank(sg,[(597,43,213,47,14),(657,40,206,47,16),(883,40,194,48,14),(1035,40,189,51,11),(1067,49,179,53,7)],slate,.49)
   flank(sg,[(604,42,224,62,7),(660,34,219,62,7),(724,34,197,62,7),(1046,34,195,63,7),(1067,41,185,64,6)],dark,.72)
   flank(sg,[(615,38,217,69,5),(675,30,209,69,5),(736,30,201,69,5),(1050,30,201,69,5),(1071,37,194,69,5)],pale,.46)
   flank(sg,[(656,39,53,40,8),(702,30,52,42,12),(1010,31,50,46,9),(1054,45,53,48,4)],cover,.62)
   # A recessed structural channel is exposed on the underside of each tip.
   for x0 in (78,148):
    beam([(693,x0*sg,-12,5,11),(760,x0*sg,-22,9,8),(914,x0*sg,-3,8,7),(1013,x0*sg,9,6,3),(1037,x0*sg,23,4,3)],armor,.6)
   for y0 in range(672,1028,36):
    piece(sg,y0,y0+34,33,40,42,58,jacket,.45)
    piece(sg,y0+1,y0+32,32.28,33.3,48,54,shade,.34)
    for f0 in (5,10,16,25):piece(sg,y0+f0,y0+f0+2.6,31.93,32.35,49.8,51,litpane if f0==16 else steel,.08)
   for y0 in range(741,1042,28):
    piece(sg,y0,y0+26.9,181,193.4,40,58,cover,.79)
    piece(sg,y0+2,y0+25,193.2,194.1,45.4,53.4,slate,.33)
    for f0 in (3,9,17):
     piece(sg,y0+f0,y0+f0+4,194,194.47,47.36,49.3,litpane if f0==3 else sill,.16)
   # Follow the inclined side of the lower bow. Three long bays, gasketed doors and a recessed conduit.
   def lower_section(v0):
    if v0<=810:
     t0=(v0-687)/123
     return 227-30*t0,-14+10*t0,29-3*t0
    t0=(v0-810)/161
    return 197-34*t0,-4+13*t0,26-9*t0
   def fitting(ya,yb,h,w,d,dep,ma):
    base0=len(V)
    length=yb-ya
    deck(0,(ya+yb)*.5,d,w,length*.5,dep,min(w*.41,1.36),ma,min(.24,dep*.29))
    for k0 in range(base0,len(V)):
     q0,v0,z0=V[k0];x0,zc,hh=lower_section(v0)
     u0=(h-sg*q0)/sqrt(2)
     V[k0]=(sg*(x0-u0+z0*.7071),v0,zc+.3*hh+u0+z0*.7071)
   for bay0,(v0,v1) in enumerate([(687.7,722.9),(724.2,767.1),(768.4,809.3),(810.8,838.9)]):
    fitting(v0,v1,11.2,10.2,-1.5,2.02,slate)
    fitting(v0+.54,v1-.54,11.2,9.54,.4,.79,gasket)
    fitting(v0+1.39,v1-1.39,13.81,6.07,1.11,1.41,mottle if bay0 in (0,2) else armor)
    fitting(v0+2,v1-2,4.53,2.14,1.16,.56,cover)
    for k1 in range(5 if bay0!=2 else 3):
     yy=v0+3.5+4.4*k1
     fitting(yy,yy+2.7,4.4,.63,1.61,.38,litpane if (k1+bay0)%4==0 else steel)
    for yy in [v0+3,v1-4.7]:
     fitting(yy,yy+1.12,13.84,4.72,2.36,.88,slate)
    if bay0==1:
     for j in range(7):fitting(v0+8.2+3.4*j,v0+10.19+3.4*j,14,3.31,2.37,.79,cover)
    elif bay0==2:
     fitting(v0+8,v0+31,14,1.65,2.33,.56,chestnut)
     fitting(v0+10,v0+13,14,1.64,2.85,.28,bone)
    else:
     fitting(v0+6,v1-6,13.9,.4,2.35,.31,slate)
   for y0,y1 in [(693,734),(740,775),(779,807),(814,853),(857,891),(896,930)]:
    for d,h,m0 in [(0,4.8,dark),(1.07,2.74,slate),(1.82,.43,bronze)]:
     beam([(yy,sg*(lower_section(yy)[0]+d),lower_section(yy)[1]-.55,1.24 if d==0 else .55,h) for yy in [y0,y1]],m0,.36)
   # Glazed logistics gallery behind shallow horizontal fins below the deck edge.
   rr0=r.Random(9333+sg)
   for k0,(ya,yb) in enumerate([(740,770),(772,817),(818,852),(855,902),(904,927),(929,971),(973,1008),(1010,1041)]):
    piece(sg,ya,yb,194.62,199.75,51.8,61.63,cover,.513)
    piece(sg,ya+.92,yb-1.45,199.34,200.15,54.28,59.97,glass,.144)
    for z0 in [53.84,59.77]:
     piece(sg,ya+.64,yb-.59,198.12,201.41,z0,z0+.64,steel if z0<56 else armor,.11)
    j1=0
    while j1<15:
     v0=ya+1.3+j1*3.35
     if v0+2.81>yb-.81:break
     piece(sg,v0,v0+.42,199.78,200.75,54.45,59.84,slate,.085)
     if rr0.random()<.51:
      piece(sg,v0+.54,v0+2.83,200.13,200.36,55.84,57.22,litpane if rr0.random()>.25 else port,.057)
     j1+=1
    if k0 in (0,2,6):
     piece(sg,ya+6,ya+16.5,198,201.8,51.75,60.42,ceramic,.39)
     piece(sg,ya+7.46,ya+15.02,201.52,202.06,53.58,58.81,slate,.12)
     for z1 in [54.7,56.3,57.81]:piece(sg,ya+8.1,ya+14.45,202,202.32,z1,z1+.49,sill,.075)
   # Continuous white crown, ceramic sectors and paint bands wrapping down both flanks.
   runs=[615,644,678,716,749,785,842,883,912,959,976,1013,1036,1050,1067]
   for j0,(a0,b0) in enumerate(zip(runs,runs[1:])):
    col=oxide if j0 in (8,10) else pale if j0 in (0,3,12) else bone
    left=33 if j0<13 else 41
    right=198 if j0<13 else 190
    for x0,x1 in [(left,60),(60.77,163),(163.76,right)]:
     piece(sg,a0+.28,b0-.28,x0,x1,73.83,75.62,chestnut if col==oxide and (x0>150 or (x0<55 and j0==8)) else faded if col==bone and x0<55 and j0%3 else col,.22)
    if j0 in (8,10):
     for xx in [80,130]:
      piece(sg,a0+.68,b0-.6,xx,xx+.42,75.605,75.748,chestnut,.05)
     if j0==8:
      piece(sg,a0+3.1,a0+5.4,92,127,75.602,75.71,chestnut,.05)
      for ex in [92,95,99]:piece(sg,a0+3.36,a0+4.81,ex,ex+1.44,75.71,75.92,ivory,.075)
     piece(sg,a0+.28,b0-.28,29.65,33.2,64.4,75.53,oxide,.36)
     piece(sg,a0+.28,b0-.28,197.8,201.46,64.31,75.53,oxide,.36)
     piece(sg,a0+1,b0-1,193.86,195.21,41,57.88,chestnut,.34)
     piece(sg,a0+1,b0-1,68,147,31,32,oxide,.3)
    elif j0>3:
     for x0 in (50,175):
      piece(sg,a0+1.82,b0-2,x0,x0+.75,75.59,75.79,cover,.07)
    if j0 not in [8,10]:
     for x1 in [43,184]:
      piece(sg,a0+2.5,a0+3.63,x1-3,x1+3,75.62,75.81,sill,.07)
   for x0 in [58,164]:
    piece(sg,664,1048,x0-.16,x0+1.17,75.63,75.79,slate,.077)
    for q in range(14):
     y0=676+q*27
     piece(sg,y0,y0+9,x0+1.26,x0+2.01,75.73,75.93,bronze,.062)
   # Fine ceramic tile courses around the identification bands.
   for id0 in range(5,14):
    ya=runs[id0]+.62;yb=runs[id0+1]-.62
    rr0=r.Random(2943+id0+109*sg)
    red0=id0 in (8,10)
    xs=[61.4,79.55,101.8,132.4,162.52] if id0%2 else [61.4,88.8,118.39,141.1,162.52]
    for j1,(xl,xr) in enumerate(zip(xs,xs[1:])):
     split=rr0.uniform(.34,.73)
     for u0,u1 in [(ya,ya+split*(yb-ya)),(ya+split*(yb-ya),yb)]:
      if u1-u0<3.16:continue
      mm=chestnut if red0 and (rr0.random()<(.19 if sg<0 else .32)) else oxide if red0 else rr0.choice([bone,bone,faded,bone])
      piece(sg,u0+.076,u1-.076,xl+.103,xr-.103,75.598,75.69,mm,.031)
      piece(sg,u0,u0+.17,xl+.14,xr-.14,75.651,75.704,chestnut if red0 else sill,.016)
      if id0 in (8,9,10,11,12):
       for rx in [xl+1.12,xr-1.55]:
        piece(sg,u0+1.3,u0+2.52,rx,rx+.618,75.682,75.766,cover if not red0 else chestnut,.023)
   # Local repairs follow joints and avoid the painted fleet number.
   if sg==1:
    for v0,v1,u0,u1,finish0 in [(917,933,149,162,chestnut),(933.5,957,149,162,oxide),(976.7,986.3,61,86,faded),(986.7,1011,61,86,chestnut),(1014,1034.5,89,116,pale)]:
     piece(sg,v0,v1,u0,u1,75.645,75.829,finish0,.054)
    for v0 in (912,929,979,1005):
     piece(sg,v0,v0+5.1,172,189,75.63,75.89,slate,.068)
     piece(sg,v0+.56,v0+4.43,173,188,75.87,76.16,chestnut,.077)
   else:
    for v0,v1 in [(920,951),(989,1009)]:
     piece(sg,v0,v1,63,69,75.645,75.873,chestnut,.071)
     for u1 in [v0+1,v1-3]:
      piece(sg,u1,u1+.95,63,69,75.852,76.02,bronze,.058)
    piece(sg,971,1007,138,147,75.61,75.887,oxide,.074)
    piece(sg,973,1005,139,146,75.86,76.01,chestnut,.042)
   # Shallow service hatches and segmented trim under the paint bands.
   for panel,(t0,t1) in enumerate([(653,719),(720,784),(785,847),(848,900),(915,955),(977,1010),(1019,1043)]):
    for direction in [-1,1]:
     x0=50 if direction<0 else 180
     for v in [t0+4,t1-5.7]:
      piece(sg,v,v+1.12,x0-5.8,x0+5.8,75.66,75.89,cover,.088)
      for f0 in [-4,4]:
       piece(sg,v+.2,v+.91,x0+f0-.42,x0+f0+.42,75.89,75.98,steel,.031)
     if panel in (1,2,3,6):
      piece(sg,t0+7,t1-7,x0-5.1,x0+5.1,75.62,75.79,jacket,.044)
      piece(sg,t0+7.62,t1-7.63,x0-4.21,x0+4.21,75.774,75.96,pale,.07)
      piece(sg,t0+9,t0+11.62,x0-3.33,x0+1,75.94,76.07,sill,.055)
     if panel in (4,5):
      for w0 in [-9,8]:piece(sg,t0+2,t1-3,x0+w0,x0+w0+.51,75.66,75.81,chestnut,.047)
    if panel in (4,5):
     for dx in [65,150]:
      piece(sg,t0+8,t0+9,dx,dx+8.6,75.62,75.76,ivory,.059)
   for j0 in range(6):
    y0=644+j0*26
    piece(sg,y0,y0+21.7,66,161,75.61,76.02,faded if j0%3 else pale,.125)
    if j0 in ((1,4) if sg<0 else (5,)):
     for u0 in (79,114):
      piece(sg,y0+2,y0+19,u0,u0+33,76.01,76.31,cover,.082)
      piece(sg,y0+2.56,y0+18.39,u0+.85,u0+32.15,76.29,76.67,bone,.14)
      for w in [u0+3,u0+28]:piece(sg,y0+6,y0+15,w,w+1.1,76.66,76.85,slate,.044)
     continue
    piece(sg,y0+1.88,y0+19,77,150,76.01,76.16,slate,.036)
    for v0 in range(8):
     x1=78+9*v0
     piece(sg,y0+3,y0+18,x1,x1+6.4,76.11,76.56,cover if v0%5 else steel,.138)
   # Recesses at the tips terminate the raised trim and keep the ends hollow.
   for x0 in (64,113,162):
    piece(sg,1066,1069,x0-18,x0+18,54,64,shade,.27)
    for h0 in (56,59,62):piece(sg,1069,1069.47,x0-16,x0+16,h0,h0+.92,steel,.12)
   # Faceted port and starboard shoulder plates.
   def sheet(ya,yb,xi,xo,outer0,outer1,z,m):
    f=len(V)
    V.extend([(sg*xi,ya,z),(sg*(outer0-xo),ya,z),(sg*(outer1-xo),yb,z),(sg*xi,yb,z)])
    F.append(tuple(range(f,f+4))[::sg]);I.append(M.index(m))
   for j0,(ya,yb) in enumerate([(206,262),(262,346),(346,395),(395,445),(445,489),(489,523),(523,562),(562,616),(616,662),(662,708)]):
    x0=186 if ya<616 else 202
    if width(ya)-x0<11 or width(yb)-x0<10:continue
    sheet(ya+.38,yb-.38,x0,3.4,width(ya+.38),width(yb-.38),72.049,bone if j0%4!=1 else faded)
    sheet(ya+1,yb-1,x0+3,6,width(ya+1),width(yb-1),72.084,faded if j0%3==2 else bone)
   # Service paths with large, faded identification numbers, legible from above the bow.
   def st(a,b,c,d,w,mm,ht=75.937):
    dx=c-a;dy=d-b;L0=hypot(dx,dy);u=-dy*w/L0;v=dx*w/L0
    n=len(V)
    for ex,ey in [(a-u,b-v),(c-u,d-v),(c+u,d+v),(a+u,b+v)]:V.append((sg*ex,ey,ht))
    F.append(tuple(range(n,n+4))[::sg]);I.append(M.index(mm))
   # Port carries the fleet emblem. Starboard carries the hull number.
   for aa,bb in [((129,810),(154,810)),((154,810),(154,868)),((154,868),(129,868)),((129,868),(129,810)),((96,810),(96,868)),((96,810),(106,820)),((87,868),(105,868))]:
    if sg<0:break
    def orient(u):return (112+(u[0]-112)*.76,839+(u[1]-839)*.76)
    st(*orient(aa),*orient(bb),2.43,slate)
   if sg<0:
    def mark(shape0,theta,paint):
     off=len(V)
     for u,v in shape0:
      V.append((-112-.067*(u*cos(theta)-v*sin(theta)),840+.067*(u*sin(theta)+v*cos(theta)),75.922))
     F.append(tuple(reversed(range(off,len(V)))));I.append(M.index(paint))
    for k0 in range(3):
     mark([(-182,-176),(0,-535),(182,-176),(62,-176),(0,-296),(-62,-176)],k0*2*pi/3,slate)
    mark([(77*cos(k0*pi/4),77*sin(k0*pi/4)) for k0 in range(8)],0,oxide)
   for ux in [77,149]:
    for jx in range(15):
     yy=805+5*jx
     st(ux,yy,ux+(5 if jx%5==0 else 2),yy,.43,slate)
    st(ux-1,805,ux-1,875,.28,sill)
   for j0 in range(3):
    x0=67+6*j0
    st(x0,887,x0+9,902,1.87,oxide)
   for y0 in [893,1024]:
    piece(sg,y0,y0+7,84,153,75.61,75.76,pale,.05)
    for xx in range(88,150,8):piece(sg,y0+2.4,y0+4.9,xx,xx+4.9,75.76,75.93,sill,.052)
   for side0 in [-1,1]:
    u=112+side0*46
    for a0 in [821,857,931,999]:
     piece(sg,a0,a0+11,u,u+4.8,75.591,75.88,slate,.134)
     piece(sg,a0+1.2,a0+10,u+.58,u+4.29,75.87,76.01,sill,.057)
   # Paint scuffs accumulate at transverse joints, not uniformly across the light armour.
   rs=r.Random(388+sg)
   for q in range(101):
    yy=rs.choice([786,883,913,957,978,1011,1036])+rs.uniform(-1.3,1.4)
    xx=rs.uniform(47,182)
    st(xx,yy,xx+rs.uniform(.3,3.6),yy+rs.uniform(-.25,.25),rs.uniform(.037,.17),rs.choice([sill,ivory,steel,pale]),75.979+.0008*q)
   # Scuffs terminate at hatch covers. Colour variation follows the exposed edges.
   for idx0,yy0 in enumerate((785,842,883,912,959,976,1013,1036)):
    for k0 in range(9):
     xx=rs.uniform(65,148)
     wid=rs.uniform(3,13)
     col0=chestnut if idx0 in (3,4,5,6) else pale
     off0=rs.uniform(.42,1.24)
     st(xx,yy0+off0,xx+wid,yy0+off0+.12,rs.uniform(.13,.54),col0,75.81+k0*.002)
     for chip in range(rs.randint(4,13)):
      xp=xx+rs.uniform(0,wid);yp=yy0+rs.uniform(-1.36,1.46)
      st(xp,yp,xp+rs.uniform(.22,2.92),yp+rs.uniform(-.08,.53),rs.uniform(.045,.265),rs.choice([pale,steel,cover,faded]),76.09+.001*chip+.017*k0)
   for yy0 in ((917,981) if sg<0 else (947,1002)):
    for xx in (67,144):
     for u0 in range(3):
      st(xx,yy0+u0*1.42,xx+(8 if u0==0 else 5),yy0+u0*1.42,.334,ivory,75.91)
   for ybase,xbase in ([(957,133),(985,89),(972,171)] if sg==1 else [(917,82),(1011,142),(953,54)]):
    for chip0 in range(47):
     xchip=xbase+rs.uniform(-8.2,8.2);ychip=ybase+rs.uniform(-3.11,3.11)
     st(xchip,ychip,xchip+rs.uniform(-.51,1.28),ychip+rs.uniform(.43,3.68),rs.uniform(.061,.274),rs.choice([sill,chestnut,steel,oxide]),76.272+chip0*.00056)
   # Diagonal transverse ribs, each terminating inside a recessed seat at the throat.
   for j0 in range(5):
    v0=653+j0*23.3
    flank(sg,[(v0,36,102,74.9,1.73),(v0+5,36,101,79.17,3.81),(v0+13.72,33,96,78.5,3.67),(v0+18,37,95,75.49,1.05)],jacket,.48)
    piece(sg,v0+6,v0+13,41,89,82.13,83.24,armor,.23)
    piece(sg,v0+6.61,v0+11.83,44,87,83.2,83.64,slate,.096)
    for e in (51,67,81):
     piece(sg,v0+6.92,v0+11.54,e,e+1.72,83.61,83.99,sill if e!=67 else bronze,.084)
    for xh in [41,89]:
     piece(sg,v0+5.8,v0+12.7,xh,xh+2,83,83.6,pale,.12)
   for v in [768,822,871,917,960,1008]:
    piece(sg,v,v+6,190,199,48,65,armor,.8)
    piece(sg,v+.76,v+5.19,198.98,199.66,51,62,slate,.24)
   piece(sg,740,1044,194.42,196,53.4,54.44,steel,.23)
   piece(sg,740,1044,194.42,196,43,44,bronze,.23)
  named('07 · 双叉舰艏与识别涂装')
  if block:return
  # Deck striping is part of the geometry and follows the direction of the ship.
  def stripe(xa,ya,xb,yb,half,m,z=72.5):
   u=xb-xa;v=yb-ya;l=hypot(u,v);u,v=-v*half/l,u*half/l
   n=len(V);V.extend([(xa-u,ya-v,z),(xb-u,yb-v,z),(xb+u,yb+v,z),(xa+u,ya+v,z)])
   F.append(tuple(range(n,n+4)));I.append(M.index(m))
  for sg in [-1,1]:
   x=sg*132;lo=-77 if sg<0 else 226;hi=603
   stripe(x,lo,x,hi,29.4,slate)
   stripe(x,lo,x,hi,26.3,runway,72.552)
   for dx in [-1,1]:
    for off,rad,m in [(32,.77,ivory),(34,.51,dark),(39,.43,yellow)]:
     stripe(x+dx*off,lo,x+dx*off,hi,rad,m,72.582)
    for j0 in range(int((hi-lo)/18)):
     y=lo+j0*18
     stripe(x+dx*30.1,y,x+dx*30.1,y+4.6,.49,sill,72.6)
     if j0%2==1:bar(y,y+1.2,x+dx*41.6,72.82,.53,.24,port if j0%6!=1 else yellow)
    for n0 in range(6):
     xx=x+dx*(5+n0*4)
     stripe(xx,lo+5,xx,lo+26,.98,stencil,72.597)
   for j0 in range(int((hi-lo-30)/21)):
    y=lo+31+j0*21
    stripe(x,y,x,y+11.7,.72,stencil if j0%7 else yellow,72.609)
    if j0%4==0:
     for dx in [-1,1]:stripe(x+dx*6,y,x+dx*21,y-4,.84,stencil,72.615)
   for y in range(lo+30,hi-1,42):
    stripe(x-45,y,x+45,y,.187,dark,72.573)
   for j0 in range(4):
    x0=x+(-1)**j0*(9+j0*2.73)
    stripe(x0,lo+38,x0+.93,lo+129+j0*37,.29,slate,72.595)
   for dx in [-1,1]:
    stripe(x+dx*23,hi-51,x+dx*23,hi-24,2.35,red,72.6)
   # Rolling wear paths bend off the centreline and terminate on the apron.
   surfRand=r.Random(103+sg)
   for idx0,yy in enumerate([317,387,482,576] if sg>0 else [330,414,496,564]):
    if idx0==(1 if sg<0 else 2):continue
    for rail in (-1,1):
     shift0=rail*4.6
     for sweep0 in range(3):
      w0=[.92,.31,.262][sweep0];jit=[0,-1.26,1.51][sweep0]
      prev=None
      for seg in range(23):
       a0=seg/22
       theta=a0*pi*.5
       r0=34+shift0+jit
       pt=(x+sg*(36-r0*cos(theta)),yy-34+r0*sin(theta))
       if prev and surfRand.random()>.126:
        stripe(*prev,*pt,w0*surfRand.uniform(.54,1.16),rubbed if sweep0==0 else runway,72.657+.002*sweep0+.00006*seg)
       prev=pt
   for jx in range(24):
    v0=lo+surfRand.uniform(8,hi-lo-72);xc=x+surfRand.choice([-10,10,-4,4])+surfRand.uniform(-1.08,1.26)
    stripe(xc,v0,xc+surfRand.uniform(-.49,.55),v0+surfRand.uniform(7,62),surfRand.uniform(.134,.531),rubbed,72.562+jx*.00031)
   # Landing threshold paint is eroded mainly in the direction of travel.
   for n0 in range(82):
    v0=lo+surfRand.uniform(5,24)
    xx=x+surfRand.uniform(-25.4,25.4)
    stripe(xx,v0,xx+.12,v0+surfRand.uniform(.51,4.1),surfRand.uniform(.095,.49),runway,72.631+n0*.0002)
   # Parking pads, service cranes and distinct parked transfer craft.
   for n0,y0 in enumerate([317,387,482,576] if sg==1 else [330,414,496,564]):
    xo=sg*(202 if n0!=3 else 207)
    deck(xo,y0,72,21,26,.41,5,slate,.117)
    deck(xo,y0,72.41,19.4,24.5,.32,4,cover,.085)
    for dx in [-16,16]:
     stripe(xo+dx,y0-20,xo+dx,y0+20,.59,bronze,72.781)
     for q in range(6):
      v=y0-18+q*6
      stripe(xo+dx,v,xo+dx,v+2.43,.58,ivory,72.81)
    if n0==0:
     # Beside the occupied berth, a low service trolley and its umbilical.
     svc=xo-sg*16.5
     deck(svc,y0+9,72.73,2.28,4.92,1.76,.83,gasket)
     deck(svc,y0+9,74.43,2.51,5.17,1.92,.68,amberTrim)
     deck(svc,y0+7.81,76.3,2.12,2.38,.57,.48,slate)
     for xx in (-2.17,2.17):bar(y0+5.73,y0+9.06,svc+xx,76.64,.25,.48,steel)
     bar(y0+13.71,y0+14.31,svc,75.66,1.1,.24,port)
     tube([(svc,y0+4.1,75.2),(svc+sg*.45,y0+1,73.26),(svc+sg*2,y0-.46,73.07),(svc+sg*4.5,y0+.31,73.06),(xo-sg*7.42,y0+2.45,73.39),(xo-sg*5.5,y0+.66,75.2)],.244,dark)
    if n0==(1 if sg<0 else 2):
     # Park a short utility tractor with a flatbed at the opposite end of the vacant stand.
     if sg>0:
      deck(xo-6,y0-11,72.73,4.6,7.4,1.78,1.2,slate)
      deck(xo-6,y0-7,74.48,4,2.8,1.98,.97,bronze)
      deck(xo-6,y0-6,75.86,4.06,1.79,.51,.78,glass)
      for side0 in [-1,1]:
       bar(y0-18,y0-10,xo-6+side0*3.7,74.68,.38,.35,ivory)
      for i0 in range(5):stripe(xo+2,y0+4*i0-3,xo+9,y0+4*i0,.87,bronze,72.82)
     continue
    craftStart=len(V)
    # Low orbital tenders with paired skids, modular freight bays and framed windscreens.
    baseX=xo+.8*sg
    cargo=(n0==0 or (n0==2 and sg<0))
    coat=shuttlecoat if cargo or n0==1 else pale
    def cabin(sections,ma,bevel=.41):
     beam([(y0+y,baseX+x,72.74+z,w,h) for y,x,z,w,h in sections],ma,bevel)
    cabin([(-14,0,3,3.4,1.14),(-11,0,3.65,4.77,2.01),(-2,0,3.7,4.52,2.26),(7,0,3.41,3.48,1.8),(12.6,0,2.98,2.17,1.15),(14.5,0,2.85,1.16,.55)],coat,.58)
    cabin([(-.4,0,5.68,2.12,.52),(3,0,6.02,2.65,1.03),(7.8,0,5.35,2.37,.95),(11.63,0,4.13,1.33,.31)],glass)
    cabin([(-2,0,5.39,2,.64),(2,0,6.39,2.56,.66),(4.17,0,6.73,2.55,.32)],coat)
    for fy,wid,ht in [(5.24,2.59,6.81),(8.08,2.23,6.22)]:
     cabin([(fy,0,ht,wid,.165),(fy+.34,0,ht-.09,wid,.165)],slate)
    cabin([(4,0,6.92,.142,.18),(7.9,0,6.31,.142,.14),(11.3,0,4.54,.08,.1)],sill)
    for sign in (-1,1):
     p0=baseX+sign*3.1
     bar(y0-9,y0+4,p0,73.04,.61,.317,gasket)
     for pos in [-7,2]:bar(y0+pos,y0+pos+1.08,p0,73.92,.49,.86,steel)
     cabin([(-11,sign*7,3.06,3.09,.69),(-7,sign*8.8,3.57,5.9,.7),(-4.6,sign*8.9,3.8,6.17,.56),(7,sign*4.09,3.25,1,.27)],coat if not cargo else slate)
     px=baseX+sign*6.35
     lathe(px,y0,76.63,[(-13.4,1.59),(-12,2.1),(-8,2.38),(-2,2.26),(2,1.93),(4.6,.78),(4.98,.03)],armor)
     for t,r0,col in [(-12,2.16,steel),(-9.47,2.36,oxide),(-7.86,2.46,coat),(-2.5,2.34,slate)]:
      lathe(px,y0,76.63,[(t,r0),(t+.54,r0+.02)],col)
     lathe(px,y0,76.63,[(-13.45,.02),(-13.45,1.57)],gasket)
     if cargo:
      cabin([(-12,sign*9.71,5.54,.6,2.55),(-9,sign*9.69,5.81,.62,3.43),(-6,sign*9.54,4.76,.48,2.22),(-2,sign*9.08,3.97,.46,.64)],coat)
      cabin([(-11.76,sign*9.71,7.86,.61,.25),(-9,sign*9.69,8.58,.65,.38),(-6.4,sign*9.54,6.8,.54,.18)],oxide)
     else:
      cabin([(-12,sign*7.6,6,.53,1.97),(-10,sign*7,6.32,.54,2.07),(-4,sign*6.6,5.8,.34,.5)],slate)
      cabin([(-7.6,sign*13.7,3.65,.88,.76),(-4.6,sign*13.91,4.17,1.06,.53),(-3.8,sign*13.04,4.1,.65,.23)],oxide)
     bar(y0-6.9,y0-5.6,baseX+sign*14.34,77.11,.29,.14,port if sign>0 else ember)
    if cargo:
     deck(baseX,y0-7,78.4,3.28,5.2,1.75,.9,bronze)
     for dy in [-11.1,-8.22,-5.4,-2.7]:
      bar(y0+dy,y0+dy+.34,baseX,79.37,3.38,.952,slate)
    else:
     for dy in [-9,-7.6,-6.2,-4.8,-3.4]:bar(y0+dy,y0+dy+.77,baseX,78.7,2.6,.24,dark)
    # Load the outboard skids onto individual tie-down shoes. The hardware rotates with each tender.
    for sign in (-1,1):
     for fore in [False,True]:
      py=y0+(6.7 if fore else -10.65);px=baseX+sign*(5.85 if fore else 9.84)
      deck(px,py,72.677,1.95,2.47,.55,.62,gasket,.084)
      deck(px,py,73.199,1.67,1.89,.54,.48,amberTrim if cargo else steel,.096)
      for aft in [-1,1]:
       tube([(px,py+aft*1.09,73.62),(px-sign*.22,py+aft*1.05,74.01),(px-sign*(3.49 if fore else 3.04),py+aft*.38,75.34)],.426,steel,9)
      bar(py-1.67,py+1.67,px+sign*1.11,73.91,.5,.584,amberTrim)
      if not fore:
       # Outer over-centre lock at the folded wing.
       beam([(py-1.27,px+sign*1.55,74.2,.58,.73),(py+.39,px+sign*1.27,75.09,.84,1.26),(py+2.13,px+sign*.83,75.48,.41,.61)],slate)
       bar(py-1.36,py-.84,px+sign*1.64,74.59,.55,.56,amberTrim)
    if cargo:
     # Lowered loading ramp and tread plates.
     beam([(y0-20.14,baseX,72.99,2.6,.27),(y0-13.71,baseX,75.02,2.7,.29)],steel)
     for jx in range(6):
      yy=y0-19.84+jx*.95
      bar(yy,yy+.52,baseX,73.48+.3*jx,2.28,.115,cover)
     for sign in (-1,1):
      beam([(y0-20,baseX+sign*2.59,73.16,.16,.32),(y0-14,baseX+sign*2.59,75.18,.16,.41)],amberTrim)
    heading=radians(([6,-22,0,72] if sg>0 else [-17,0,32,-5])[n0])
    span=([1,.91,1,.84] if sg>0 else [.91,1,.84,1.01])[n0]
    for vert in range(craftStart,len(V)):
     vx,vy,vz=V[vert];dx=(vx-baseX)*span;dy=(vy-y0)*span
     V[vert]=(baseX+dx*cos(heading)-dy*sin(heading),y0+dy*cos(heading)+dx*sin(heading),max(72.73,72.74+(vz-72.74)*span))
   for j0 in range(8):
    v=361+j0*30.2
    if j0 in ((2,5,6) if sg>0 else (1,2,5,6)):continue
    if j0 in (3,7):
     mx=(width(v)-24)*sg
     deck(mx,v,72,13,12,.35,3,slate,.11)
     deck(mx,v,72.34,12.4,11.4,.21,2.7,pale,.054)
     for dx in (-9,9):bar(v-5,v+5,mx+dx,72.6,.54,.11,dark)
     continue
    deck((width(v)-24)*sg,v,72,14,13,.52,3.2,dark,.12)
    for u in range(7):bar(v-10+3.1*u,v-8.8+3.1*u,sg*(width(v)-24),72.76,12,.27,steel if u!=1 else bronze)
  # Surface service lanes, interrupted apron panels and wear limited to the handling strips.
  for sg in [-1,1]:
   withering=r.Random(1395+sg)
   for count0 in range(195):
    a0=withering.uniform(235,738);l=withering.uniform(.35,19.3)
    q=sg*132+withering.choice([-23,23,-11,11,4])+withering.uniform(-2.5,2.5)
    stripe(q,a0,q+withering.uniform(-.18,.18),a0+l,withering.uniform(.024,.163),withering.choice([slate,slate,ceramic,dark]),72.63+count0*.00011)
   for n0 in range(12):
    yy=278+n0*27
    stripe(sg*64,yy,sg*78,yy,.24,dark,72.17)
    stripe(sg*69,yy+2,sg*69,yy+13,.13,sill,72.22)
    if n0%6 in (1,2,3):bar(yy+6,yy+14,sg*73,72.37,2.31,.41,cover)
   for yy in (408,510):
    xx=sg*239
    deck(xx,yy,72.01,16,31,.41,3,slate,.15)
    for dx in [-12,12]:
     bar(yy-25,yy+25,xx+dx,72.62,.46,.22,bronze)
    for dy in [-23,-13,12,22]:
     bar(yy+dy,yy+dy+1.3,xx,72.57,10,.21,sill)
    for j0 in range(2 if yy==408 and sg<0 else 1):
     y1=yy-17+12*j0
     deck(xx,y1,72.5,7.6,5.36,3,1.2,ceramic if j0 else bronze)
     deck(xx,y1,75.48,7.13,4.82,.45,.92,sill)
     for x1 in [-5.9,5.9]:bar(y1-5.43,y1+5.43,xx+x1,74.42,.48,1.91,slate)
  named('05 · 标线与作业艇')
  # Deck elevators, stowed winches and circular approach markings.
  for xo,y0 in [(24,336),(28,590)]:
   deck(xo,y0,72.02,39,44,.62,7,slate,.17)
   deck(xo,y0,72.63,36.8,41.1,.36,6.2,deckcoat,.13)
   ring(xo,y0,73.06,26.28,.83,.031,ivory,80)
   ring(xo,y0,73.08,21.63,.29,.044,bronze,80)
   for d in [-1,1]:
    stripe(xo+d*31,y0-10,xo+d*31,y0+10,.59,bronze,73.083)
    for q in range(7):bar(y0-33+q*10,y0-28+q*10,xo+d*35.32,73.1,.55,.14,yellow if q%3 else port)
   for j in range(3):
    theta=2*pi*j/3
    for turn in [-1,1]:
     def pt(r,q):return (xo+r*cos(theta)+q*sin(theta),y0+r*sin(theta)-q*cos(theta))
     stripe(*pt(14,0),*pt(6,turn*6),1.2,ivory,73.119)
   ring(xo,y0,73.12,2.87,1.64,.071,red,24)
   for v in [-22,22]:
    stripe(xo+v,y0+23,xo+v*.65,y0+32,.81,sill,73.1)
  for sg in [-1,1]:
   for y0,y1 in [(214,262),(262,346),(346,616),(616,662),(662,735),(735,795),(795,870)]:
    for ofs,h0,w0,m in [(4.6,72.1,.92,ivory),(9.5,72.11,.42,dark)]:
     stripe(sg*(width(y0)-ofs),y0,sg*(width(y1)-ofs),y1,w0,m,h0)
    count=max(1,round((y1-y0)/34))
    for j0 in range(count):
     v=y0+(y1-y0)*j0/count;e=y0+(y1-y0)*(j0+1)/count
     def rim(a,b,z,depth,w0,h0,m):
      beam([(p,sg*(width(p)-depth),z,w0,h0) for p in [a,b]],m,.4)
     rim(v+.24,e-.23,66.86,-.02,.69,2.73,slate if j0%4 else ceramic)
     rim(v+.42,e-.38,68.63,-.8,.163,.27,sill)
     rim(v+.58,e-.54,27.9,6.84,.62,2.72,cover if j0%3 else slate)
     rim(v+1,e-1,-24.2,13.73,.61,1.64,slate)
     for row in [0,1]:
      za=[9,44][row];dx=[44,35][row]
      rim(v+1,e-1,za,dx,4,8.2,shade)
      rim(v+1,e-1,za-7,dx-5,1.48,.71,armor)
      for q in range(4):
       yv=v+3.1+q*(e-v-5)/4
       rim(yv,yv+2.14,za+2,dx-4.3,.46,.61,litpane if (j0+q+row)%5 else port)
     if j0%3!=1:
      for h0 in [-10,17,35,53]:
       rim(v+2,v+4,h0,17,14,1.59,ceramic)
      beam([(v+3,sg*(width(v+3)-16),-16,1.73,2.31),(e-3,sg*(width(e-3)-16),21,1.73,2.31)],armor,.44)
      beam([(v+3,sg*(width(v+3)-16),54,1.19,1.73),(e-3,sg*(width(e-3)-16),35,1.19,1.73)],steel,.43)
     else:
      rim(v+2,e-2,7.4,20,7,9.73,ceramic)
      rim(v+4,e-4,7.5,12.9,.47,7.4,cover)
      for q in range(5):rim(v+6,e-6,3.4+q*1.96,12.24,.38,.39,dark)
     rim(v+1.86,v+4.51,66.72,-.93,.29,.68,ember if (j0+row)%5==0 else port)
     if y0==346 and j0 in [2,3]:
      rim(v+.61,e-.65,66.6,-1,.31,2.21,red)
     if j0%2==0:
      rim(v+5,e-5,32,9,.67,1.26,dark)
      for j1 in range(3):rim(v+7+2.91*j1,v+8.5+2.91*j1,32,8.27,.2,.58,litpane)
   # Ventral trim and stepped belly.
   for j0 in range(6):
    v0=318+j0*51
    bar(v0,v0+46,sg*146,-54,35,3.8,ceramic if j0!=2 else armor)
    bar(v0+2,v0+44,sg*156,-57.89,16,.31,dark)
    for n0 in range(6):bar(v0+3+6*n0,v0+6+6*n0,sg*156,-58.33,14,.27,steel)
   for n0 in range(3):
    beam([(203,sg*(135+15*n0),-30,5,10),(376,sg*(135+15*n0),-55,5,6),(650,sg*(135+15*n0),-50,5,6),(785,sg*(82+12*n0),-38,3.7,2)],slate)
  named('06 · 升降平台及舷侧细节')
 if pre:
  if hero:carrier(True)
  else:
   length={'Escort':186,'Strike':131,'Supply':207,'Watch':156}[role]
   w={'Escort':31,'Strike':26,'Supply':36,'Watch':33}[role]
   beam([(-length*.5,0,0,w,9),(0,0,0,w,12),(length*.5,0,0,w*.29,4)],armor,.49)
  return finish()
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
    if i in (14,15):
     level=-1 if i==14 else 1
     beam([(-53,side*19,0,5,2),(-18,side*14,level*13,6,5),(6,side*11,level*12,6,5),(46,side*7,0,3,1.7)],slate)
     beam([(-42,side*11,level*8,3,2),(-18,side*11,level*16,7,3),(7,side*11,level*15,6,2.5),(24,side*8,level*10,3.23,1)],cover)
    if i==6:
     beam([(-67,side*23,-3,4,2),(-41,side*27,-13,5,3),(-32,side*26,-14,5,4),(22,side*11,-4,3,2)],ceramic)
    variant=(i-5)%9
    if variant==0:
     beam([(-72,side*27,-8,4,3),(-47,side*23,-2,14,7),(12,side*16,0,9,5),(67,side*9,1,3,2)],armor,.57)
     beam([(-55,side*24,6,8,1),(-23,side*20,7,9,3),(33,side*13,5,5,1.4)],slate,.56)
     beam([(-65,side*39,-15,2,2),(-37,side*29,-4,8,6),(-3,side*17,1,6,3)],ceramic)
     engine(side*26,-70,-5,4.3)
    elif variant==1:
     beam([(-71,side*36,19,3,1),(-40,side*31,12,7,4),(21,side*12,2,7,4)],slate)
     beam([(-72,side*25,0,6,4),(-42,side*23,0,13,6),(21,side*17,-1,10,5),(48,side*12,-3,5,2)],armor,.46)
     beam([(-68,side*23,-10,4,2),(-27,side*21,-7,8,2),(21,side*15,-3,5,1)],ceramic)
     bar(-52,-45,side*31,15,3,.51,red)
     engine(side*24,-75,0,5.1)
    else:
     beam([(y-14,side*56,-5,2,1),(y+13,side*28,0,26,3),(16,side*11,1,6,5)],steel)
     bar(y-11,y+24,side*24,0,4.6,5,slate)
     engine(side*24,y-12,0,4)
     beam([(y-18,side*43,7,1,1),(y+14,side*26,4,17,2),(32,side*10,2,2,1)],armor)
     bar(y+12,y+17,side*38,.6,9,2.3,bronze)
    beam([(-22,side*10,9,6,3),(12,side*9,9,8,5),(58,side*6,3,2,2)],ceramic,.69)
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
     beam([(-57,side*6,4,5,3),(-28,side*8,11,9,6),(-8,side*7,13,8,6),(20,side*5,8,6,5),(58,side*4,5,3,2)],slate,.57)
     beam([(-44,side*8,10,3,1),(-24,side*8,16,7,1.35),(-8,side*7,18.55,6,1.17),(7,side*6,14.7,3,.48)],ceramic,.36)
    if variant==2:
     beam([(-11,side*19,3,9,7),(33,side*17,4,9,8),(95,side*9,1,4,4),(108,side*8,0,3,2)],armor,.55)
     bar(-6,39,side*17,11,3,2,bronze)
    if variant==3:
     beam([(-57,side*15,11,6,3),(-32,side*13,29,4,5),(-17,side*12,29,4,4),(9,side*12,9,5,3)],slate)
     bar(-36,-15,side*13,34,4,1.8,steel)
    # Tapered utility channel with overhanging brows, vent stacks and short runs of glazing.
    if i in (1,10,11,4):
     def rail(v0,z0,lift,w0,h0):
      u0=max(0,(v0+26)/102);outer=24-17*u0+8.75*(1-.52*u0)
      if i in (1,4):outer=max(outer,38-(v0+77)*.128 if v0<=-13 else 33-(v0+13)*.256)
      return (v0,side*(outer+lift),z0,w0,h0)
     for j3,(y30,y31) in enumerate([(-78,-53),(-52,-27),(-26,-14),(-13,17),(18,42),(43,68)]):
      loc0=1.5 if i in (1,4) and y30<0 else 0
      if i in (1,4) and y30<0:
       beam([rail(u0,loc0,-3,3.7,3.1) for u0 in [y30,y31]],slate)
      beam([rail(u0,loc0,.52,1.02,2.05) for u0 in [y30,y31]],recess,.43)
      for up0 in [-1,1]:
       beam([rail(u0,loc0+1.96*up0,1.03,.97,.486) for u0 in [y30+.25,y31-.22]],steel if up0==1 else cover)
      for jx in range(int((y31-y30-1.5)/3.24)):
       u0=y30+1.22+jx*3.24
       col0=litpane if j3==3 and jx%4!=1 else inlayCoat if (jx+i)%3 else bronze
       beam([rail(v0,loc0+.22,1.55,.33,.83 if j3!=3 else .52) for v0 in [u0,u0+1.94]],col0)
      if j3 in [0,3,4]:
       beam([rail(v0,loc0,1.7,.7,2.43) for v0 in [y30+1,y30+3]],chestnut if j3==0 else armor)
     for y3 in [-60,-52,-44,-36]:
      beam([(y3,side*19.7,15.7,4.6,.61),(y3+6.85,side*18.89,16.42,4.69,.61)],slate if i!=1 else armor) if i in (1,4) else None
    # Mission-specific dorsal fairings, flight surfaces and keel modules.
    if i in (1,4):
     beam([(-94,side*21,8,4,1),(-72,side*22,13,8,6),(-31,side*17,14,6,7),(6,side*12,9,3,1)],slate,.63)
     beam([(-89,side*21,12,3,1),(-71,side*21,18,5,1.7),(-38,side*18,21,4,1.28),(-15,side*15,17,1.42,.75)],armor,.58)
     for j0 in range(6):
      y3=-68+3.8*j0
      bar(y3,y3+2.1,side*(21-j0*.35),19.89+j0*.39,3.45,.18,cover if j0>0 else red)
     beam([(-53,side*13,-4,6,2),(-20,side*14,-12,7,6),(28,side*10,-9,4,4),(49,side*6,-4,3,1)],ceramic)
    if i in (10,11):
     height=1 if i==10 else -1
     beam([(-96,side*43,height*15,1.82,1.14),(-71,side*39,height*14,5.34,3.53),(-30,side*30,height*7,8.12,5.44),(14,side*19,height*2,4.1,1.23)],ceramic,.65)
     beam([(-88,side*38,height*13,1.4,.7),(-69,side*33,height*9,8.6,2.4),(-22,side*21,height*4,5,3.82),(40,side*14,0,3.8,1)],slate)
     beam([(-91,side*43,height*16.1,1,.63),(-76,side*40.4,height*17.06,3.4,.84),(-64,side*37,height*16.46,3.86,.58)],oxide if i==11 else pale)
    # Swept continuous hulls. Structure stays below the two long decks.
    beam([(y-21,side*24,1,6,5),(y+16,side*23,0,10,8),(-30,side*21,0,11,8),(33,side*14,0,8,6),(75,side*7,0,2,2)],slate,.51)
    engine(side*24,y-23,1,6.2)
    beam([(-90,side*16,0,7,5),(-74,side*16,0,14,6),(-13,side*14,0,13,7),(32,side*10,0,7,5)],dark)
    def fair(t,h,w):
     f=max(0,t+26)/102
     return (t,side*(24-17*f),0,w*(1-.52*f),h*(1-.53*f))
    beam([fair(t,7.4,8.3) for t in [-82,-26,7,44,74]],ceramic,.61)
    for start,end in [(-82,-54),(-53.6,-26),(-25.6,7),(7.5,44),(44.5,74)]:
     beam([fair(t,7.87,8.75) for t in [start,start+.48,end-.48,end]],slate if start==-53.6 else armor,.55)
     def seam(t):
      _,x0,z0,ww,hh=fair(t,7.87,8.75)
      return (t,x0+side*ww,.41,.175,hh*.22)
     beam([seam(start+.61),seam(end-.6)],shade)
     for j in range(3):
      v=start+2+2.92*j;_,x0,z0,ww,hh=seam(v)
      _,x1,_,_,_=seam(v+1.72)
      beam([(v,x0+side*.21,z0,.081,.28),(v+1.72,x1+side*.21,z0,.081,.28)],port if (i+j)%4 else bronze)
    h=[12,16,12,18][variant]
    beam([(-61,side*12,6,7,2),(-36,side*13,h-1,7,3),(-16,side*12,h,8,3),(9,side*11,8,5,2)],ceramic,.56)
    beam([(-51,side*14,9,2,1),(-36,side*17,h-1,4,1.6),(-16,side*17,h,4,1.6),(6,side*13,9,2,1)],dark,.44)
    for j in range(8):
     v=-35+j*2.29
     bar(v,v+1.41,side*21.05,h-1+j*.118,.155,.32,port if j in (1,2,4,6) else bronze)
    for j in range(3):
     t0=-79+8.45*j
     bar(t0,t0+8,side*17,7.76,9,.38,slate if j!=2 else steel)
    bar(-75,-57,side*25,8.2,.71,.08,red)
    # Docking deck service skins follow the outer shell; no scattered bars.
    for lo,hi in [(-78,-56),(-52,-28),(-23,5),(9,42)]:
     def onface(v,f,b,hh,rise):
      _,xx,_,wid,ht=fair(v,7.87,8.75)
      return (v,xx+side*wid*f,ht+rise,wid*b,hh)
     beam([onface(v,.063,.424,.102,.09) for v in (lo,hi)],dark)
     if lo in (-78,-23):
      for m0 in range(9):
       a0=lo+1.24+(hi-lo-2.1)*m0/9
       beam([onface(v,.063,.389,.109,.249) for v in (a0,a0+(hi-lo)/14.8)],sill if m0!=6 else bronze)
     else:
      beam([onface(v,.063,.38,.169,.195) for v in (lo+.6,hi-.6)],cover)
      for m0 in [-.208,.253]:
       beam([onface(v,m0,.022,.055,.394) for v in (lo+1,hi-1)],slate)
    for v in [-79,-71,-63]:
     bar(v,v+5.63,side*14.1,8.26,2.84,.15,dark)
     for q in (1,2.2,3.4,4.6):bar(v+q,v+q+.55,side*14.1,8.37,2.39,.145,steel)
    if i in (1,10,12,3):
     deck=14.6 if i in (1,3) else 12.4
     beam([(-66,side*9,6,3,1),(-46,side*11,deck,6,2.5),(-25,side*10,deck+1,6,2.8),(-11,side*8,10,2,1)],slate,.45)
     for j0 in range(7):
      v=-45+j0*2.6;bar(v,v+1.31,side*11,deck+2.71+.05*(v+45),4.71,.29,sill if j0%3 else bronze)
    if i in (2,11):
     beam([(-80,side*9,6,4,1),(-62,side*11,9,7,2.1),(-47,side*12,11,5,1.7),(-23,side*11,12,1,.8)],slate,.57)
     beam([(-67,side*9,9,2,.4),(-57,side*10,11.86,4,.32),(-44,side*11,12.78,3,.36)],steel,.67)
     for q0 in range(3):
      bar(-47+q0,-46.7+q0,side*8.6,12.92,1.23,.09,ivory if q0 else red)
   if role=='Watch':
    bar(-20,14,side*11,17,3,11,slate)
    bar(-5,3,side*25,25,23,2,steel)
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
    # Distinct silhouettes for the high-bay hauler, cryogenic tanker and recovery tender.
    if i==17:
     # Double row of large container beds with recessed end closures and a longitudinal lifting frame.
     beam([(-87,side*14,16,6,2),(-75,side*16,20,17.7,6),(8,side*16,20,17.5,6),(28,side*10,16,10,2)],slate)
     for j,(a0,b0) in enumerate([(-79,-40),(-38,2),(4,27)]):
      cx=side*15.4;h0=(11.4,13.6,7.7)[j]
      bar(a0,b0,cx,22+h0,13.9,h0,shuttlecoat if j!=2 else armor)
      bar(a0+2,b0-2,cx,22+h0*2,11,.68,slate)
      for dx in [-8.3,8.3]:bar(a0+3,b0-3,cx+dx,23+h0*2,.59,.65,bronze)
      for yy in [a0+1.4,b0-2.6]:
       bar(yy,yy+1.7,cx,22+h0,14.65,h0+1.2,slate)
      for yy in range(a0+6,b0-4,4):
       bar(yy,yy+1.15,side*29.26,22+h0,.55,h0*.78,armor)
      bar(a0+3,a0+6,cx,22+h0,14.23,h0+.79,oxide)
      # Exposed edge clamps and raking webs tie each outer corner to the hull rail.
      for pos in (a0+2.2,b0-2.3):
       bar(pos-1.38,pos+1.38,side*30.6,23+h0,1.61,h0+.6,slate)
       bar(pos-1.5,pos+1.5,side*29.3,22+2*h0,3.1,1.32,armor)
       bar(pos-2.6,pos+2.6,side*33.6,20.26,5.1,3.18,dark)
       beam([(pos-1.4,side*34.4,25.1,4.44,5.8),(pos+1.4,side*34.4,25.1,4.44,5.8)],armor,.78)
       hub(side,38.85,pos,23.7,1.48,bronze,12)
      beam([(a0+3,side*32.24,24,1.1,1.83),(b0-3,side*32.24,20+1.88*h0,1.1,1.83)],slate)
     bar(-81,29,side*36.6,19.9,2.45,2.54,slate)
     bar(-75,18,side*38.44,20.21,.86,.92,bronze)
    if i==9:
     # Insulated cylinders on shallow saddles and a red maintenance collar.
     cx=side*14.5
     for yy in [-66,-24,10]:
      bar(yy,yy+4,cx,20,11,8.3,slate)
     lathe(cx,0,29,[(-86,.01),(-85,4.8),(-81,9.28),(-77,11.6),(-73,12.47),(9,12.47),(15,11.43),(18,8.63),(21,4.3),(22,.01)],shuttlecoat,False,64)
     for yy in [-71,-65,-35,3,8]:
      lathe(cx,0,29,[(yy,12.38),(yy+.56,12.92),(yy+2.5,12.92),(yy+2.93,12.38)],oxide if yy==-65 else steel)
     bar(-65,2,cx,41.77,1.76,.51,armor)
     bar(-79,18,side*27.8,17.68,5.72,2.37,slate)
     for lock in [-67,-33,4]:
      lathe(cx,0,29,[(lock-2.3,12.47),(lock-1.99,13.71),(lock+2,13.71),(lock+2.4,12.47)],slate,False,64)
      lathe(cx,0,29,[(lock-.56,13.73),(lock+.56,13.73)],bronze,False,64)
      bar(lock-2.28,lock+2.28,side*27.61,26.21,1.52,6.38,armor)
      bar(lock-3.9,lock+3.9,side*31.9,19.8,5.83,2.53,dark)
      for tilt in [-1,1]:
       beam([(lock-1.38+tilt*3.92,side*32.74,20.6,3.4,1.65),(lock+1.38+tilt*3.92,side*32.74,20.6,3.4,1.65)],armor)
      beam([(lock-8,side*31.61,20.93,2.8,1.4),(lock-1.3,side*28.06,29.2,1.81,2.16),(lock+1.3,side*28.06,29.2,1.81,2.16),(lock+8,side*31.61,20.93,2.8,1.4)],slate,.48)
      hub(side,30.19,lock,29.1,1.56,steel)
     for lock in [-75,10]:
      lathe(cx,0,29,[(lock,12.34),(lock+1.14,12.44)],oxide,False,64)
    if i==18:
     beam([(-88,side*19,-16,6,2),(-67,side*23,-20,13,7),(13,side*24,-20,10,7),(29,side*19,-14,5,2)],slate)
     for jj in range(3):
      y2=-62+23*jj
      bar(y2,y2+20,side*22,-27,9,6.37,armor if jj==0 else ceramic)
      bar(y2+2,y2+18,side*22,-33.12,7,.51,gasket)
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
    count=max(1,int((b-a)*(27 if big else 11)))
    for j in range(count):
     pattern=[1.63,.58,.92,1.29,.68,1.71,.47,.85]
     spans=[pattern[(m+int(a*10)+int(up<0)*3)%len(pattern)] for m in range(count)]
     t=a+(b-a)*sum(spans[:j])/sum(spans);u=t+(b-a)*spans[j]*.978/sum(spans)
     q=.68;stagger=.66
     beam([edge(t),edge(t+.0006,q,.72),edge(u-.0006,q*.84,stagger),edge(u)],(lambda a:red if (.20<t<.245 or .628<t<.65) else ivory if .65<=t<.668 else sheath if a==armor and j%3 else a)(C([armor]*7+[slate,ceramic])),.64)
  for k in range(6 if big else 2):
   f=(k-2.5)*.035
   beam([(t*L,side*w*W*.87,f*h*H,1.55,.72) for t,w,h in stations[:-1]],bronze if k==1 else dark)
  for u0,v0 in [(.26,.32),(.4,.57),(.64,.725),(.79,.88)]:
   beam([(v*L,side*dims(v)[0]*.91,0,.045*dims(v)[0],.112*dims(v)[1]) for v in [u0,v0]],slate)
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
   beam([(-150,side*141,sign*29,22,.5),(-106,side*148,sign*34,31,1),(154,side*146,sign*34,28,1)],slate)
  # Twin deck bays with open lateral galleries
  for up in [-1,1]:
   beam([(-158,side*141,up*22,32,6),(-104,side*148,up*25,42,9),(180,side*144,up*25,41,9),(315,side*108,up*19,28,7),(416,side*85,up*15,9,4)],armor,.67)
   for v0,v1 in [(-116,-47),(-46,8),(9,76),(77,163)]:
    bar(v0,v1,side*149,up*33,32,1.65,armor)
    bar(v0,v1,side*184,up*23,2,5,slate)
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
   for j in range(18):
    y=-101+j*15
    # raised edge caps with narrow polished return
    bar(y,y+14.8,side*184.9,up*30.1,.94,.91,C([steel,slate,armor]))
    bar(y+.12,y+14.73,side*185.87,up*30.3,.09,.09,scar)
    for k in range(2):
     t=y+1.3+k*11
     bar(t,t+.46,side*185.94,up*29.9,.18,.25,dark)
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
    for u0 in [[4,41],[8,58],[32],[2,54]][j]:
     t=y+u0
     beam([(t,side*x,36.8,2.12,1.57),(t+1,side*x,36.93,2.38,2.04),(t+5.01,side*x,36.89,2.32,2.04)],cover,.63)
     bar(t+.7,t+3.48,side*x,38.948,1.83,.135,bronze)
    for low,high in [[(7,28),(32,48)],[(3,43)],[(6,25),(30,35),(40,64)],[(10,54)]][j]:
     bar(y+low,y+high,side*(x+2.132),36.79,.05,.64,dark)
     for h0 in (36.4,37.19):
      bar(y+low+1,y+high-.76,side*(x+2.197),h0,.065,.092,sill if j==0 else steel)
     if j in (1,3):
      for n0 in range(8):
       bar(y+low+3+n0*1.78,y+low+4+n0*1.78,side*(x+2.237),36.79,.065,.221,bronze if n0==4 else armor)
    edge_rng=r.Random(462+side+7*j+x)
    for ip in range(12):
     s0=y+edge_rng.choice([6,41,57])+edge_rng.uniform(-2,1.91)
     h1=edge_rng.choice([34.74,39.09])+edge_rng.uniform(-.14,.14)
     bar(s0,s0+edge_rng.uniform(.37,2.64),side*(x+2.14),h1,.042,edge_rng.uniform(.032,.098),edge_rng.choice([sill,scar,dark,slate]))
   bar(y+3,y+58,side*146,36,18,1.25,shade)
   if j in (0,2):
    for n0 in range(2 if j==0 else 3):
     t=y+4+n0*(52/(2 if j==0 else 3));l=52/(2 if j==0 else 3)
     beam([(t,side*146,37,14,.6),(t+3,side*146,38,16,1.6),(t+l-.8,side*146,38,16,1.5)],armor if n0!=1 else slate,.6)
     for m0 in [-1,1]:bar(t+4,t+l-1.2,side*(146+m0*11),39.6,.38,.23,dark)
    continue
   bar(y+4,y+57,side*146,37,17,2.6,slate)
   bar(y+6,y+55,side*146,39.62,12,.076,dark)
   if j==1:
    for k0 in range(10):
     t0=y+7+2.3*k0;bar(t0,t0+1.12,side*146,39.78,11.8,.145,sill)
    bar(y+31,y+54,side*146,39.87,11.62,.28,cover)
    for dx in [137,155]:bar(y+33,y+52,side*dx,40.18,.21,.11,bronze)
   else:
    for dx in [138,144,151]:
     bar(y+6,y+54,side*dx,39.91,2.41,.36,armor if dx==144 else ceramic)
     bar(y+8,y+52,side*dx,40.29,.28,.04,slate)
 for up in [-1,1]:
  beam([(t*L,0,up*h*H*.66,w*W*.47,h*H*.32) for t,w,h in stations],slate,.74)
  if hero:
   for side in [-1,1]:
    for a0,b0 in [(.035,.155),(.164,cut-.005),(cut+.005,.727),(.748,.904)]:
     def dorsal(t,k,offset,wid,hh):
      w,h=dims(t);return (t*L,side*w*k,up*(h+offset),wid,hh)
     beam([dorsal(t,.365,1,5,3) for t in [a0,b0]],dark)
     for k in [.325,.401]:
      beam([dorsal(t,k,4,1.15,1.26) for t in [a0,b0]],jacket if a0<.2 else steel)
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
   segments=[.034,.083,.14,.215,.289,.383,.434,.495,.568,.65,.74,.83,.91]
   for j,(t,u) in enumerate(zip(segments,segments[1:])):
    w,h=dims(t);u-=.001;X,Z=dims(u)
    d=1.8+4*sin(j*pi/13)**2
    if j in (3,4,5,7,8,10):
     def axisCover(v,D,f):
      t0=(v-t*L-2)/(u*L-t*L-2)
      return (v,0,up*(h+d+(Z-h-.09*d)*t0+D),(w*.23+(X*.22-w*.23)*t0)*f,.079)
     for lo,hi,m0,c0,f in [(4,3,dark,.04,.78),(4.7,3.6,slate,.161,.746),(6,4.8,cover,.254,.688)]:
      beam([axisCover(v,c0,f) for v in [t*L+lo,u*L-hi]],m0)
     if j in [3,5,8]:
      for qr in range(12):
       v=t*L+8+qr*1.16
       beam([axisCover(y0,.366,.561) for y0 in (v,v+.69)],sill if qr!=4 else bronze)
    for q in [-1,1]:
     beam([(t*L,q*w*.26,up*h,w*.024,d*.5),(u*L,q*X*.26,up*Z,X*.024,d*.5)],bronze)
    beam([(t*L,0,up*h,w*.24,1),(t*L+2,0,up*h,w*.23,d),(u*L,0,up*Z,X*.22,d*.91)],C([armor,slate,dark]))
   # Broad service panels seated on the dorsal flat and chamfered shoulder.
   def inlay(y0,y1,r0,r1,m,raise0,region=0):
    for sg in (-1,1):
     ps=[]
     for y0x,u in [(y0,r0),(y1,r0),(y1,r1),(y0,r1)]:
      w0,h0=dims(y0x/L)
      d=.32*.74*h0
      x0=.47*w0-d
      if region==0:xx=x0*u;zz=.98*h0
      else:xx=x0+d*u;zz=.98*h0-d*u
      ps.append(len(V));V.append((sg*(xx+raise0*(.707 if region else 0)),y0x,up*(zz+raise0*(.707 if region else 1))))
     F.append(tuple(ps[::-sg*up]));I.append(M.index(m))
   for part0,(lo,hi) in enumerate([(-42.9,-24),(-23.6,-6.3),(-6,11),(11.35,30.9),(31.44,69),(69.34,112),(112.36,173),(173.5,191.7)]):
    # Each station is linear on this interval so the inlay cannot cut into the skin.
    if part0<4:
     inlay(lo,hi,.042,.92,dark,.066)
     inlay(lo+.21,hi-.21,.052,.909,[ceramic,slate,cover,slate][part0],.134)
     inlay(lo+.31,hi-.3,.59,.61,dark,.174)
     inlay(lo+1,lo+1.46,.095,.385,sill,.202)
     if part0 in (0,2):
      inlay(lo+2.1,hi-.83,.12,.536,shade,.17)
      for a0 in range(9):
       yy=lo+2.53+(hi-lo-3.45)*a0/9
       inlay(yy,yy+.79,.134,.51,steel if a0%3 else armor,.264)
    inlay(lo,hi,.131,.88,dark,.058,1)
    inlay(lo+.21,hi-.24,.15,.861,[ceramic,slate,armor,slate,slate,cover,armor,slate][part0],.103,1)
    inlay(lo+.74,hi-.59,.676,.709,dark,.129,1)
    inlay(lo+1.3,lo+2.7,.31,.378,ivory if part0==2 else bronze,.154,1)
    scuff=r.Random(881+part0+3*up)
    for cnt in range(19 if part0 in [0,3,5] else 7):
     start=scuff.choice([lo+.62,hi-3.7])+scuff.uniform(-.12,1.27)
     h1=scuff.choice([.177,.834,.681])+scuff.uniform(-.024,.026)
     inlay(start,start+scuff.uniform(.14,1.42),h1,h1+scuff.uniform(.003,.014),scuff.choice([sill,scar,slate,dark]),.144+.001*cnt,1)
    if part0 in (0,5):
     inlay(lo+3.5,hi-2,.23,.588,shade,.153,1)
     slots0=7 if part0==0 else 16
     for a0 in range(slots0):
      yy=lo+4+(hi-lo-6)*a0/slots0
      inlay(yy,yy+(hi-lo-6)/(slots0*1.8),.25,.55,steel if part0==0 else cover,.192,1)
    if part0 in (2,3,6):
     inlay(lo+4,hi-2,.243,.592,slate,.141,1)
     inlay(lo+4.82,hi-2.7,.272,.532,cover if part0==2 else armor,.187,1)
     inlay(lo+5.36,lo+7,.31,.38,bronze if part0!=6 else red,.225,1)
  if i==-1:
   beam([(.09*L,0,up*H*.8,17,6),(.21*L,0,up*H*1.12,19,H*.29),(.48*L,0,up*H,10,H*.195),(.72*L,0,up*H*.48,3,4)],armor)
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
    crown(side*(199 if y0<760 else 222),(464 if y0<760 else 543),72.5,(1.08 if y0<760 else .57))
  crown(0,185,66,1.78)
  crown(205,390,74,.77)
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
 # Expand only the shoulders; leave the centreline and the service galleries at original scale.
 for n0,(xx,yy,zz) in enumerate(V):
  u=max(0,min(1,(abs(xx)-57)/64))
  blend=max(0,min(1,(972-yy)/295))
  y1=yy-.193*max(0,yy-328)
  if y1>562:y1=562+(y1-562)*.144
  V[n0]=(xx+copysign(44*u*u*(3-2*u)*blend,xx),y1,zz)
 carrier()
 return finish()
S=5000
fleet=obj('三体舰队 · Departure',None,(0,0,0));fleet.scale=(S,)*3
roster=[('Mothership',0,0,0)]
slots=[[347,7,420],[885,-159,279],[728,878,162],[742,847,-689],[145,1405,-258],[125,1575,-422],[510,751,-166],[209,-358,228],[320,-340,-256],[-347,7,420],[-885,-159,279],[-728,878,162],[-742,847,-689],[-145,1405,-258],[-125,1575,-422],[-380,1054,290],[-209,-358,228],[-320,-340,-256],[0,1140,382],[0,486,-508]]
for role,xyz in zip((['Escort']*4+['Strike']*3+['Supply']*2)*2+['Watch']*2,slots):
 roster.append((role,*xyz))
for i,(role,x,y,z) in enumerate(roster):
 o=obj(role,hull(i), (x,y,z));o.parent=fleet
 for a0,b0,name,extras in zones.get(i,[]):
  o.vertex_groups.new(name=name).add(list(range(a0,b0))+extras,1,'REPLACE')
 if i:
  hue={'Supply':(.29,.54,.85),'Watch':(.43,.68,.79),'Escort':(.29,.55,.93),'Strike':(.45,.73,.96)}[role]
  power=[12,5.4,9,4,3.6,3.5,1.9,7.2,6.8,6.3,4.3,2.5,4.4,2.2,3,3.9,2,5,6.7,3.2,1.95][i]
  hue={1:(.17,.53,.86),6:(.33,.565,.84),10:(.4,.64,.72),11:(.228,.38,.69),14:(.49,.672,.72),15:(.262,.436,.67),7:(.453,.631,.812)}.get(i,hue)
  power*={1:.82,5:.74,6:.48,10:.66,11:1.17,14:.59,15:1.45,16:.76}.get(i,1)
  o.data.materials[10]=mat('三体舰队 · 尾光 %02d'%(i+1),hue,0,power)
  lightFrame=__import__('mathutils').Matrix.Identity(4)
  if role in ('Escort','Strike'):
   from mathutils import Matrix
   sx,sy,sz=({1:(1.05,1.11,1.06),2:(.94,.92,.86),3:(1.24,1.03,1.27),4:(.82,1.19,.84),10:(.89,1.07,.94),11:(1,1,1.14),12:(.91,.83,.88),13:(1.16,1.12,1.27)}.get(i,[(1.15,.9,1),(.8,1.25,.83),(.94,.85,.82)][i%3]))
   # Small bank and heading differences remain fixed in the shared moving reference frame.
   bank,yaw,stretch={1:(-6,-1,1.08),2:(-3,1.6,1),3:(4,-2,1.03),4:(-2,-.7,1.1),5:(13,2,.83),6:(-9,1,.86),7:(-5,-1.8,1.09),10:(-11,2.8,.84),11:(9,-2.38,.91),12:(8,1,.84),13:(4,1.7,1.08),14:(-13,-2.2,1.11),15:(14,-1.4,1.18),16:(-10,3,1.03)}[i]
   lightFrame=Matrix.Rotation(radians(yaw),4,'Z') @ Matrix.Rotation(radians(bank),4,'Y') @ Matrix.Diagonal((sx*stretch,sy*stretch,sz*stretch,1))
   o.data.transform(lightFrame)
   o.data.update()
   # cooler ceramic finish for the outlying group
   if role=='Strike':
    for slot in (0,8,13):
     coat=o.data.materials[slot].copy();coat.name='三体舰队 · 哑光覆层 %02d.%d'%(i+1,slot)
     v=coat.node_tree.nodes['Principled BSDF'].inputs;ns=coat.node_tree.nodes
     old=v['Roughness'].links[0].from_socket
     add=ns.new('ShaderNodeMath');add.operation='ADD';add.inputs[1].default_value=.113 if i in (7,5,16) else .073
     coat.node_tree.links.new(old,add.inputs[0]);coat.node_tree.links.new(add.outputs[0],v['Roughness'])
     v['Metallic'].default_value*=.84;o.data.materials[slot]=coat
   if i in [2,10,11,12,13,14,15,16]:
    for slot in ([0,1,8,9,13] if i==2 else [0,8]):
     finish=o.data.materials[slot].copy();finish.name='三体舰队 · 外列 '+str(i+1)+' '+str(slot)
     ns=finish.node_tree.nodes;link=finish.node_tree.links.new
     base=ns['Principled BSDF'].inputs['Base Color']
     filt=ns.new('ShaderNodeMixRGB');filt.blend_type='MULTIPLY';filt.inputs[0].default_value=1;filt.inputs[2].default_value=(.38,.458,.554,1) if i==2 else (.47,.61,.78,1)
     link(base.links[0].from_socket,filt.inputs[1]);link(filt.outputs[0],base)
     o.data.materials[slot]=finish
  for ix,(xx,yy,zz,rad) in enumerate(sources.get(i,[])):
   rad*=lightFrame.to_scale().y
   lum=b.data.lights.new('尾缘漫射 %02d.%02d'%(i,ix),'POINT')
   lum.color=(hue[0]*.52,hue[1]*.82,hue[2]);lum.shadow_soft_size=.48*rad*S
   lum.energy=(27+power*27)*rad*rad*S*S
   beamlight=obj(lum.name,lum,lightFrame @ Vector((xx,yy,zz)));beamlight.parent=o
  if role=='Supply' and i!=8:
   from mathutils import Matrix
   sx,sy,sz={9:(1.04,1.08,1.07),17:(.94,.94,.95),18:(.92,.85,.97)}[i]
   shape=Matrix.Diagonal((sx,sy,sz,1.0))
   o.data.transform(shape);o.data.update()
   for node in o.children:
    if node.type=='LIGHT':node.location=shape@node.location
   for slot in [8,13,20]:
    mt=o.data.materials[slot].copy();mt.name='三体舰队 · 补给舱 %02d.%02d'%(i,slot)
    paint=mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    if paint.is_linked:
     filter0=mt.node_tree.nodes.new('ShaderNodeMixRGB');filter0.blend_type='MULTIPLY';filter0.inputs[0].default_value=1.
     filter0.inputs[2].default_value={9:(.48,.56,.71,1),17:(1.17,.98,.76,1),18:(.64,.78,.78,1)}[i]
     mt.node_tree.links.new(paint.links[0].from_socket,filter0.inputs[1]);mt.node_tree.links.new(filter0.outputs[0],paint)
    o.data.materials[slot]=mt
 if not i:
  o['舰名']='三体舰队 · 01'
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
 l=b.data.lights.new('Bay flood','POINT');l.color=(1,.61,.32);l.energy=7400*S*S;l.shadow_soft_size=1.5*S
 obj('Bay flood',l,(173,-99+56*j,11)).parent=fleet
for x in [-155,155]:
 l=b.data.lights.new('Exhaust spill','POINT');l.color=(.16,.54,1);l.energy=149000*S*S;l.shadow_soft_size=19*S
 obj('Exhaust spill',l,(x,-194,7)).parent=fleet
for x in [-49,49]:
 l=b.data.lights.new("Ion reflection","POINT");l.color=(.2,.56,1);l.energy=80000*S*S;l.shadow_soft_size=10*S
 obj("Ion reflection",l,(x,-68,0)).parent=fleet
lamp=b.data.lights.new('Maintenance flood','POINT');lamp.color=(1,.49,.19);lamp.energy=6800*S*S;lamp.shadow_soft_size=1.1*S
o=obj('Maintenance flood',lamp,(136,138,22));o.parent=fleet
for dockLight in list(s.objects):
 if dockLight.type=='LIGHT' and dockLight.parent==fleet and abs(dockLight.location.x)>120:dockLight.location.x+=copysign(44,dockLight.location.x)
if not pre:
 for sg in [-1,1]:
  for j0,yy in enumerate([323,374,517,571,683,758]):
   l=b.data.lights.new('Galerie','POINT');l.color=(1,.527,.253) if j0%2 else (.484,.721,1);l.energy=S*S*(5400 if j0!=2 else 7120);l.shadow_soft_size=S*1.75
   ww=[258,268,268,268,228,207][j0];obj('Gallery · '+str(j0),l,(sg*(ww-17),yy,15 if j0%2 else 44)).parent=fleet
cam=s.camera=obj('Dolly',b.data.cameras.new('Lens'),(0,0,0));cam.data.clip_end=6e7;cam.data.clip_start=150;cam.data.lens=33
s.render.use_motion_blur=True;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=2.8
for f in range(1,1802,10):
 t=(f-1)/1799
 fleet.location.y=S*175*t*t;fleet.keyframe_insert('location',frame=f)
 cam.location=Vector((389+2011*t+46*(1-t)**5,-242-816*t,54+1140*t+37*(1-t)**4))*S+fleet.location
 aim=Vector((41*(1-t)**5,121+462*t-78*t,19+10*(1-t)**3))*S+fleet.location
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
s.view_settings.exposure=-.168
s.view_settings.look='None'
import os
s.render.filepath='//Trisolaris_frames/'
s['作品']='三体舰队 · 启航'
s['修订']=mode+' · 分体舰艏航母'
s['美术说明']='双叉舰艏、红白识别带、后掠折面护板、深灰缎面金属、轻度风化。舰背主造型可在母舰顶点组中单独选择。'
s['镜头说明']='Dolly 为主镜头，Supply inspection 为补给舰独立检查机位。'
for obj0 in s.objects:
 if obj0.type=='MESH' and obj0.parent==fleet:
  obj0['编队']='三体舰队'
for fr,name in [(1,'机库 · 离泊'),(820,'编队 · 加速'),(1799,'舰群 · 远航')]:
 s.timeline_markers.new(name,frame=fr)
s.render.image_settings.file_format='PNG'
if not pre:
 s.render.resolution_x=1920;s.render.resolution_y=1080
 s.frame_set(820)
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
 low.data.clip_start=100;low.data.clip_end=6e7;low.data.lens=20
 cargo=obj('Supply inspection',b.data.cameras.new('Cargo optics'),(481,-522,300));cargo.parent=fleet
 cargo.rotation_euler=(Vector((209,-358,228))-cargo.location).to_track_quat('-Z','Y').to_euler()
 cargo.data.clip_start=100;cargo.data.clip_end=6e7;cargo.data.lens=39
 optic=obj('Crown inspection',b.data.cameras.new('Crown optics'),(136,61,139));optic.parent=fleet
 optic.rotation_euler=(Vector((0,191,83))-optic.location).to_track_quat('-Z','Y').to_euler()
 optic.data.clip_start=100;optic.data.clip_end=6e7;optic.data.lens=40
 deckcam=obj('Island inspection',b.data.cameras.new('Island details'),(318,110,275));deckcam.parent=fleet
 deckcam.rotation_euler=(Vector((-36,494,131))-deckcam.location).to_track_quat('-Z','Y').to_euler()
 deckcam.data.lens=59;deckcam.data.clip_start=100;deckcam.data.clip_end=6e7
 bowcam=obj('Bow inspection',b.data.cameras.new('Bow optics'),(1400,1220,1080));bowcam.parent=fleet
 bowcam.rotation_euler=(Vector((0,472,38))-bowcam.location).to_track_quat('-Z','Y').to_euler()
 bowcam.data.clip_start=100;bowcam.data.clip_end=6e7;bowcam.data.lens=39
 s['镜头说明']+=' Bow inspection 为舰艏俯视机位。 Island inspection 为舰岛检查机位。 Crown inspection 为舰背道具独立检查机位。'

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


# A grazing key, reflected planet light and warm service spaces.
sun(0,(1.92,5.85,2.95),10.32,(1,.791,.612),1.29)
sun(1,(-2,-1,-3),3.11,(.228,.51,1),29)
sun(2,(3,-4,1),1.23,(.487,.675,1),30)
sun(3,(.76,-5,3.5),.91,(.64,.784,1),36)
sun(4,(3,-1,-4),.73,(.37,.67,1),30)
for l in b.data.lights:
 if l.name.startswith(('Bay flood','Apron beam','Gallery bounce')):l.energy*=1.68
s.view_settings.exposure=-.115
s.view_settings.look='AgX - Medium High Contrast'
# Avoid crushing the information in the unlit panels.
def lift_dark_materials():
 for mat in (mats['Gunmetal'],mats['Carbon'],mats['Cargo enamel'],mats['三体舰队 · 磷灰色缎光钛板']):
  q=bs(mat);q['Emission Color'].default_value=(.009,.016,.026,1)
  q['Emission Strength'].default_value=.29
lift_dark_materials()
# end CB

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

def soften(mt,radius):
 tree=mt.node_tree;q=bs(mt);n=tree.nodes.new('ShaderNodeBevel');n.samples=4
 n.inputs['Radius'].default_value=radius*S
 if q['Normal'].is_linked:tree.links.new(q['Normal'].links[0].from_socket,n.inputs['Normal'])
 tree.links.new(n.outputs[0],q['Normal'])
for slot,scale0 in [(13,.099),(24,.154),(25,.194),(9,.082)]:
 soften(mother.data.materials[slot],scale0)
s.cycles.filter_width=1.73
for ob in s.objects:
 if ob.name.startswith('Strike') and ob.type=='MESH':
  for idx in (0,8,13):
   m=ob.data.materials[idx].copy();ob.data.materials[idx]=m
   q=bs(m);q['Metallic'].default_value*=.72;q['Specular IOR Level'].default_value=.27
   node=m.node_tree.nodes.new('ShaderNodeMath');node.operation='MAXIMUM';node.inputs[1].default_value=.438
   m.node_tree.links.new(q['Roughness'].links[0].from_socket,node.inputs[0]);m.node_tree.links.new(node.outputs[0],q['Roughness'])
def bow_sites():
 part=Panels(zone='07');P=part.panel
 # Servicing trenches, discontinuous covers, contrasting bare frames.
 for side,items in ((1,[(151,930,11,15),(52,1003,8,16),(110,1036,26,6)]),(-1,[(85,927,18,10),(178,966,9,22),(124,1029,22,7)])):
  for j,(u,y,w,h) in enumerate(items):
   x=side*u
   P(x,y,75.52,w,h,.59,9,1.8,.2)
   P(x,y,76.073,w-.59,h-.59,.25,34,1.53)
   if j==1:
    for r in range(6):P(x,y-h+3.7+r*(2*h-5)/6,76.27,w-2.2,1.04,.89,24 if r%3 else 3,.45,.14)
   else:
    for d in (-1,1):
     P(x+d*(w*.48),y,76.2,w*.448,h-1.39,.68,30 if j==2 else 33 if d<0 else 32,1.1,.17,8)
     for ry in (-1,1):P(x+d*(w-2.47),y+ry*(h-2.91),76.86,.57,.89,.17,41,.21)
  for y0 in ([911,966,1012] if side==1 else [925,975,1019]):
   for shift in [-2.3,0,2.3]:P(side*177,y0+shift,75.7,4.4,.442,.4,31,.25)
 part.finish()
bow_sites()
# end CC

# Curve the slopes of the two high shell panels in their local frame, preserving all surface-mounted trim.
def reform():
 import numpy as np
 m=mother.data
 pts=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',pts);verts=pts.reshape((-1,3))
 x,y,z=verts.T
 def smooth(a,b,q):
  v=np.clip((q-a)/(b-a),0,1);return v*v*(3-2*v)
 dy=(y-185)/1.78;dz=(z-66)/1.78
 mask=smooth(9.73,12.24,dz)*(1-smooth(22.65,24.2,dz))*smooth(-18,-12,dy)*(1-smooth(26,33,dy))
 mask*=smooth(10.6,12.2,abs(x)/1.78)*(1-smooth(20.7,22.8,abs(x)/1.78))
 x[:]+=np.sign(x)*mask*(.72*np.cos((dz-16.2)*.402)+.41*np.cos((dy-6)*.123))
 z[:]+=mask*(.37*np.sin((dy+9)*.185))
 m.vertices.foreach_set('co',pts);m.update()
reform()
def detail3():
 p=Panels(zone='02');P=p.panel
 # Replaceable access hatches at the deck cut.
 for x,y,w,h in [(59.63,204,1.8,4.67),(66.1,203.58,2.36,3.07),(77.4,209.1,4.9,1.93)]:
  P(x,y,72.12,w,h,.14,41,.32,.037)
  P(x,y,72.23,w-.144,h-.145,.13,40 if w<2 else 30,.3,.031,8)
  for px in (x-w+.38,x+w-.38):
   for py in (y-h+.48,y+h-.48):P(px,py,72.34,.071,.126,.067,9,.032,.015)
 for i in range(4):P(70.9,201+.73*i,72.174,.48,.166,.084,9,.08,.017)
 for u in range(9):P(57.93+u*.37,197.93,72.18,.102,.175,.045,16 if u<4 else 39,.04,.011)
 p.finish()
detail3()
s.cycles.filter_width=1.44
sun(2,(3,-4,2),1.54,(.48,.692,1),27)
for name in ('甲板 · 烟灰钛包边','三体舰队 · 磷灰色缎光钛板','Cargo enamel'):
 q=bs(name)
 q['Metallic'].default_value=.694 if name!='甲板 · 烟灰钛包边' else .523
# end CD

def level_trim():
 import numpy as np
 m=mother.data
 pts=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',pts);verts=pts.reshape((-1,3))
 x,y,z=verts.T
 def smooth(a,b,v):
  z0=np.clip((v-a)/(b-a),0,1);return z0*z0*(3-2*z0)
 dy=(y-185)/1.78;dz=(z-66)/1.78
 # Solve the small deformation in reverse, leave the top plates almost planar.
 xo=x.copy();zo=z.copy()
 for j in range(6):
  zz=(zo-66)/1.78
  mask=smooth(9.73,12.24,zz)*(1-smooth(22.65,24.2,zz))*smooth(-18,-12,dy)*(1-smooth(26,33,dy))
  mask*=smooth(10.6,12.2,abs(xo)/1.78)*(1-smooth(20.7,22.8,abs(xo)/1.78))
  xo=x-np.sign(x)*mask*(.72*np.cos((zz-16.2)*.402)+.41*np.cos((dy-6)*.123))
  zo=z-mask*(.37*np.sin((dy+9)*.185))
 x[:]=xo+.033*(x-xo);z[:]=zo+.033*(z-zo)
 m.vertices.foreach_set('co',pts);m.update()
level_trim()
def soften_peaks():
 for ob in [o for o in s.objects if o.type=='MESH' and o.name.startswith('Strike')]:
  for slot in (0,8,13,21,19,9,24):
   mat=ob.data.materials[slot].copy();ob.data.materials[slot]=mat
   q=bs(mat);q['Specular IOR Level'].default_value=.168
   q['Metallic'].default_value*=.78
   inp=q['Roughness'];nt=mat.node_tree
   if inp.is_linked:
    add=nt.nodes.new('ShaderNodeMath');add.operation='MAXIMUM';add.inputs[1].default_value=.517
    nt.links.new(inp.links[0].from_socket,add.inputs[0]);nt.links.new(add.outputs[0],inp)
   else:inp.default_value=.512
soften_peaks()
s.cycles.sample_clamp_indirect=4.75
s.cycles.sample_clamp_direct=8.5
s.cycles.use_adaptive_sampling=False
def inspection_samples(scene,*args):
 scene.cycles.samples=32

for mt in ('三体舰队 · 磷灰色缎光钛板','Cargo enamel','Gunmetal'):
 for nd in mats[mt].node_tree.nodes:
  if nd.bl_idname=='ShaderNodeAmbientOcclusion':
   nd.inputs['Distance'].default_value*=.48
sun(0,(2.23,5.68,3.14),9.73,(1,.836,.721),1.74)
# end CE

for ob in list(s.objects):
 if ob.type=='MESH' and ob.name.startswith('Strike'):
  for idx in (0,8,13,9):soften(ob.data.materials[idx],.119)
  mt=ob.data.materials[10].copy();ob.data.materials[10]=mt
  q=bs(mt);q['Emission Strength'].default_value*=.46
  q['Emission Color'].default_value=(.119,.422,.741,1)
 if ob.type=='LIGHT' and ob.data.name.startswith('尾缘漫射'):
  ob.data.energy*=.72;ob.data.shadow_soft_size*=1.28
s.cycles.filter_width=1.67
def crown_trim():
 p=Panels(zone='05');P=p.panel
 def face(u,v,d):return (1.78*(d-.065*(v-8)),185+1.78*u,66+1.78*v)
 for side in [-1,1]:
  for i in range(2):
   a=7.27+i*5.15+side*.42;v=16.75+.1*(a-7.27)+side*.78
   p.strut(face(a,v,19.61),face(a+5.06,v+.506,19.61),.119,25 if side==-1 else 19)
   for off in [.26,4.86]:P(a+off,v+off*.1,19.54,.13,.217,.25,9,.04,.023,8,axis=face)
 for j in (0,4,10,15):
  u=7.57+j*.635;v=16.21+j*.0635
  p.strut(face(u,v,19.604),face(u+.93,v+1.08,19.604),.084,24)
 p.finish()
crown_trim()
# end CF

objects['Strike.005'].location=(-225,1095,277)
def crown_normals():
 p=Panels()
 bm=p.bm;bm.normal_update()
 for ed in bm.edges:
  if not ed.is_manifold:continue
  x,y,z=ed.verts[0].co
  if abs(x)>19.4 or not 86<y<246 or z<73:continue
  if ed.calc_face_angle(0)<.44:
   ed.smooth=True
   for fa in ed.link_faces:fa.smooth=True
  else:ed.smooth=False
 p.finish()
crown_normals()
for ob in [o for o in s.objects if o.type=='MESH' and o.name.startswith('Strike')]:
 q=bs(ob.data.materials[10])
 q['Emission Strength'].default_value*=.81
 q['Emission Color'].default_value=(.116,.294,.436,1)
 for idx in (0,8,13,21,19,9,24):
  q=bs(ob.data.materials[idx]);q['Specular IOR Level'].default_value=.121
s.cycles.filter_width=1.88
# end CG

def soften_metal():
 import numpy as np
 m=mother.data
 idx=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',idx)
 c=np.empty((len(idx),3),np.float32);m.polygons.foreach_get('center',c.ravel())
 x,y,z=c.T
 for mask,region,limit in [((abs(x)>146)&(abs(x)<200)&(y<174)&(y>-174)&(abs(z)>13),'舷侧',.532),((abs(x)<18.3)&(y<237)&(y>98)&(z>78),'脊线',.456)]:
  for i in [0,1,7,8,9,13,18,19,21,22,24,25]:
   zone=mask&(idx==i)
   if not zone.any():continue
   mat=m.materials[i].copy();mat.name='三体舰队 · '+region+'磨砂 %02d'%i
   tree=mat.node_tree;ins=bs(mat)
   ins['Metallic'].default_value*=.81
   ins['Specular IOR Level'].default_value=.27
   slot=ins['Roughness']
   if slot.is_linked:
    add=tree.nodes.new('ShaderNodeMapRange')
    add.inputs[3].default_value=limit-.04;add.inputs[4].default_value=limit+.113
    tree.links.new(slot.links[0].from_socket,add.inputs[0]);tree.links.new(add.outputs[0],slot)
   else:slot.default_value=limit
   for node in tree.nodes:
    if node.bl_idname=='ShaderNodeBump':node.inputs['Strength'].default_value*=.33
   idx[zone]=len(m.materials);m.materials.append(mat)
 m.polygons.foreach_set('material_index',idx);m.update()
soften_metal()
def hangar_shift():
 p=Panels(zone='01');P=p.panel
 for y in (-88,-18,47,87):
  P(184.17,y,.04,1.09,2.8,1.53,9,.38,.185,24)
  for dy in [-1,1]:
   P(185.17,y+dy*1.85,.62,.24,.28,.44,28,.13,.086)
   P(184.18,y+dy*1.92,1.49,.65,.37,.132,14,.098,.043)
  P(185.24,y,.41,.13,.92,.57,34,.11,.062)
  P(185.33,y,.52,.11,.64,.33,21,.075,.041)
 for y in [-83,46]:
  light('三体舰队 · 登舰台',(187.2,y,4.72),1100,(1,.502,.228),1.2)
 p.finish()
hangar_shift()
s.cycles.filter_width=1.55
# end CH

def cargo_view():
 c=objects['Supply inspection'];c.location=(508,-440,226)
 c.rotation_euler=(Vector((209,-358,228))-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.lens=38
cargo_view()
sun(0,(3.48,5.51,3.49),9.3,(1,.855,.733),2.04)
sun(2,(3,-4,1.8),1.53,(.55,.699,1),29)
for name in ('Satin nickel pressure shell','Brushed replacement jacket'):
 inputs=bs(name)
 inputs['Metallic'].default_value=.68
 inputs['Specular IOR Level'].default_value=.426
def gallery():
 import numpy as np
 m=mother.data
 idx=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',idx)
 c=np.empty((len(idx),3),np.float32);m.polygons.foreach_get('center',c.ravel())
 x,y,z=c.T
 for k,mt in enumerate(m.materials):
  if '舷侧磨砂' in mt.name:
   mask=idx==k
   idx[mask&(abs(z)>37.4)]=int(mt.name.split('磨砂')[-1].strip()[:2])
   q=bs(mt);q['Metallic'].default_value*=.63
   q['Specular IOR Level'].default_value=.21
 m.polygons.foreach_set('material_index',idx);m.update()
gallery()
s['镜头说明']+=' 补给舰检查机位在 CI 版改为平视。'
# end CI

def refine_tanks():
 for ob in list(s.objects):
  if ob.type!='MESH' or not ob.name.startswith('Supply'):continue
  bm=bmesh.new();bm.from_mesh(ob.data)
  for f in bm.faces:
   if f.material_index in (12,18,20):f.smooth=True
  edges=[e for e in bm.edges if e.is_manifold and all(f.material_index in (12,18,20) for f in e.link_faces) and .33<e.calc_length()<2.48 and e.calc_face_angle(0)<.48]
  if edges:bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True,smooth=.32)
  bm.normal_update();bm.to_mesh(ob.data);bm.free();ob.data.update()
 for idx in (12,18,20):
  mat=mother.data.materials[idx];soften(mat,.067)
  for nd in mat.node_tree.nodes:
   if nd.bl_idname=='ShaderNodeBump':nd.inputs['Strength'].default_value*=.52
refine_tanks()
for ob in list(s.objects):
 if ob.type=='MESH' and ob.name.startswith('Watch'):
  q=ob.data.materials[8].copy();ob.data.materials[8]=q
  bs(q)['Metallic'].default_value=.482
  bs(q)['Specular IOR Level'].default_value=.28
sun(0,(3.44,5.46,3.69),9.19,(1,.845,.736),2.25)
# end CJ

def radial_glow(ob):
 import numpy as np
 m=ob.data
 vals=np.full(len(m.vertices),.35,dtype=np.float32)
 inds=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',inds)
 for i in np.nonzero(inds==10)[0].tolist():
  poly=m.polygons[i];ids=list(poly.vertices)
  pts=[m.vertices[k].co for k in ids]
  for j in range(len(ids)):
   if (pts[j]-pts[j-1]).length<.0001:
    vals[ids[j]]=vals[ids[j-1]]=1.12
    for k in range(len(ids)):
     if k!=j and k!=(j-1)%len(ids):vals[ids[k]]=.183
    break
 attr=m.attributes.new('flux_profile','FLOAT','POINT')
 attr.data.foreach_set('value',vals);m.update()
 mt=m.materials[10];tree=mt.node_tree
 q=bs(mt)
 a=tree.nodes.new('ShaderNodeAttribute');a.attribute_name='flux_profile'
 a.location=(-665,-462)
 mul=tree.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-438,-452)
 mul.inputs[1].default_value=q['Emission Strength'].default_value
 tree.links.new(a.outputs['Fac'],mul.inputs[0]);tree.links.new(mul.outputs[0],q['Emission Strength'])
 print('Emission centres',ob.name,int((vals>1).sum()),flush=True)
for ship in list(s.objects):
 if ship.type=='MESH' and ship.parent==fleet:
  if ship.name.startswith(('Mothership','Escort','Supply')):radial_glow(ship)
  if ship.name.startswith('Strike'):
   q=bs(ship.data.materials[10]);q['Emission Strength'].default_value*=.78
def tank_hoops():
 for i,ob in enumerate(sorted([o for o in s.objects if o.name.startswith('Supply') and o.type=='MESH'],key=lambda o:o.name)):
  m=ob.data
  for fa in m.polygons:
   x,y,z=fa.center
   if abs(x)<30 or abs(x)>47.2:continue
   r=math.hypot(abs(x)-32,z)
   if 14.67<r<15.24 and fa.material_index in (9,3):
    if (i==0 and -34<y<-12) or (i!=0 and 0<y<40):
     fa.material_index=0 if fa.material_index==9 else 14
    if len(fa.vertices)==4 and fa.area<3.72:fa.use_smooth=True
  m.update()
tank_hoops()
s.cycles.filter_width=1.63
s['美术说明']='三体舰队 · 双叉航母，舷侧分区磨砂、机库系泊座、分层尾光、储罐紧固环。'
# end CK



def rolled_shell():
 # Leave the broad hull panels alone. Suppress 3D tile cuts across the curved fairings.
 for mat in mother.data.materials:
  if '脊线磨砂' not in mat.name:continue
  nt=mat.node_tree; inp=bs(mat)
  for node in nt.nodes:
   if node.bl_idname=='ShaderNodeTexVoronoi':
    for out in node.outputs:
     for lnk in list(out.links):
      dest=lnk.to_node
      if dest.bl_idname=='ShaderNodeValToRGB':
       for elem in dest.color_ramp.elements:elem.color=(1,1,1,1)
      if dest.bl_idname=='ShaderNodeMixRGB':dest.inputs[0].default_value=0
  if not mat.name.endswith('13'):continue
  new=nt.nodes.new;ln=nt.links.new
  tex=new('ShaderNodeTexCoord');vec=new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
  vec.inputs[1].default_value=(1.38,.105,1.38);ln(tex.outputs['Object'],vec.inputs[0])
  noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.06;noise.inputs['Detail'].default_value=3.5;ln(vec.outputs[0],noise.inputs[0])
  micro=new('ShaderNodeMapRange');micro.inputs[1].default_value=.27;micro.inputs[2].default_value=.73
  micro.inputs[3].default_value=.413;micro.inputs[4].default_value=.522
  ln(noise.outputs[0],micro.inputs[0]);ln(micro.outputs[0],inp['Roughness'])
  inp['Metallic'].default_value=.661
  for j,node in enumerate([tex,vec,noise,micro]):node.location=(-1140+226*j,-945)
rolled_shell()
# end CL

def grain():
 for mt in mother.data.materials:
  if '脊线磨砂 13' not in mt.name:continue
  nt=mt.node_tree;q=bs(mt)
  rg=q['Roughness'].links[0].from_node
  rg.inputs[3].default_value=.344;rg.inputs[4].default_value=.433
  vec=rg.inputs[0].links[0].from_node.inputs[0].links[0].from_node
  vec.inputs[1].default_value=(3.415,.343,3.415)
  m=nt.nodes.new('ShaderNodeMixRGB');m.inputs[0].default_value=.38
  m.inputs[2].default_value=(.087,.105,.119,1)
  nt.links.new(q['Base Color'].links[0].from_socket,m.inputs[1]);nt.links.new(m.outputs[0],q['Base Color'])
  q['Metallic'].default_value=.71;q['Specular IOR Level'].default_value=.205
 for idx,ratio in [(37,(.445,.213,.594)),(38,(1.42,.28,.947))]:
  node=bs(mother.data.materials[idx])['Base Color'].links[0].from_node
  tx=node.inputs[0].links[0].from_node
  tx.inputs['Distortion'].default_value=.43
  tx.inputs[0].links[0].from_node.inputs[1].default_value=ratio
grain()
def boarding():
 p=Panels(zone='05');P=p.panel;T=p.strut
 for x,y,d in [(-202.8,330,1),(-202.8,496,-1),(202.8,317,-1),(207.8,576,1)]:
  # Walkway opens towards the cabin door. Leave free space beside the skids.
  a=x+d*11.25
  P(a,y+8.8,72.71,2.17,4.57,.77,9,.36,.15,19)
  for u in (-1.67,1.67):
   for v in (5.35,11.84):
    P(a+u,y+v,73.4,.23,.36,3.17,21,.15,.075)
   T((a+u,y+5.35,73.42),(a+u,y+11.84,76.63),.16,3)
  P(a,y+8.7,76.45,2.27,4.12,.48,14,.46,.103,8)
  P(a-d*4.71,y+7.35,76.45,2.68,1.61,.43,24,.26,.091,19)
  for i in range(7):
   P(a,y+13.01+i*.96,76.06-i*.55,1.78,.55,.39,25 if i%3 else 14,.17,.062)
  for u in [-1,1]:
   h=a+u*1.93
   for w in [4.98,12.41]:
    T((h,y+w,76.84),(h,y+w,78.76),.105,21)
   T((h,y+12.41,78.76),(h,y+19.33,74.55),.119,14)
   T((h,y+19.33,74.55),(h,y+19.33,72.73),.103,9)
  T((a+d*1.93,y+4.98,78.76),(a+d*1.93,y+12.41,78.76),.13,14)
  P(a+d*1.93,y+5,78.71,.21,.32,.36,28,.09,.05)
  light('三体舰队 · 登乘台作业灯',(a+d*1.72,y+5.3,78.53),486,(1,.558,.23),.84)
 p.finish()
boarding()
def service_covers():
 p=Panels(zone='07');P=p.panel;T=p.strut
 for x,y,w,h,paint in [(151,930,11,15,32),(52,1003,8,16,33),(110,1036,26,6,30),(-85,927,18,10,33),(-178,966,9,22,31),(-124,1029,22,7,29)]:
  for d in [-1,1]:
   u=x+d*(w-.34)
   P(u,y,75.69,1.18,h+1.72,1.66,41,.79,.29,9)
   P(u,y,77.28,.83,h+.99,1.41,paint,.61,.3,24)
   for v in [y-h+2,y+h-2]:
    P(u,v,78.5,1.14,1.33,.7,21,.31,.15)
    P(u,v,79.08,.52,.63,.27,34,.23,.073)
  if abs(x) not in [52,178]:
   P(x,y,76.78,w-2.37,h-1.16,.81,34,1.33,.21)
   for sign in (-1,1):
    P(x+sign*(w-2.37)*.486,y,77.51,(w-2.37)*.455,h-1.6,1.04,paint,1.2,.35,24)
    for dy in [-1,1]:
     P(x+sign*(w-4.32),y+dy*(h-2.89),78.47,.543,.811,.25,25,.25,.074)
   P(x,y,77.49,.25,h-2.57,.32,19,.22,.085)
 p.finish()
service_covers()
s.cycles.filter_width=1.86
# end CM

def cast_panels():
 import numpy as np
 m=mother.data;f=m.polygons
 c=np.empty((len(f),3),np.float32);f.foreach_get('center',c.ravel())
 idx=np.empty(len(f),np.int32);f.foreach_get('material_index',idx)
 mid=next(i for i,mt in enumerate(m.materials) if '脊线磨砂 13' in mt.name)
 x,y,z=c.T
 for j,(a,bb,lo,hi,metal) in enumerate([(70,163.9,.392,.47,.63),(163.9,190.34,.417,.499,.545),(190.34,207,.356,.433,.582),(207,254,.449,.536,.605)]):
  mask=(idx==mid)&(y>=a)&(y<bb)
  if not mask.any():continue
  mt=m.materials[mid].copy();mt.name='三体舰队 · 舰背分区抛光 '+str(j+1)
  q=bs(mt);q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.176
  rg=q['Roughness'].links[0].from_node
  rg.inputs[3].default_value=lo;rg.inputs[4].default_value=hi
  idx[mask]=len(m.materials);m.materials.append(mt)
 f.foreach_set('material_index',idx);m.update()
 for i,lo,hi,freq,dist in [(37,(.044,.049,.054),(.071,.074,.079),(.419,.148,.461),.143),(38,(.024,.029,.033),(.059,.06,.062),(1.91,.141,.74),.217)]:
  ramp=bs(m.materials[i])['Base Color'].links[0].from_node
  for e,rgb in zip(ramp.color_ramp.elements,(lo,hi)):e.color=(*rgb,1)
  noise=ramp.inputs[0].links[0].from_node
  noise.inputs['Distortion'].default_value=dist
  noise.inputs[0].links[0].from_node.inputs[1].default_value=freq
cast_panels()
for name,loc in [('Strike.001',(-370,2400,-791)),('Strike.004',(-650,2400,-791))]:
 ob=objects[name];ob.location=loc
 for i in [0,8,9,13,21,24]:
  q=bs(ob.data.materials[i]);q['Specular IOR Level'].default_value=.108
  nt=ob.data.materials[i].node_tree
  tone=nt.nodes.new('ShaderNodeMixRGB');tone.inputs[0].default_value=.32
  tone.inputs[2].default_value=(.058,.072,.097,1)
  base=q['Base Color']
  if base.is_linked:nt.links.new(base.links[0].from_socket,tone.inputs[1])
  else:tone.inputs[1].default_value=base.default_value
  nt.links.new(tone.outputs[0],base)
sun(0,(3.21,5.9,3.31),9.07,(1,.838,.702),1.93)
s.cycles.filter_width=1.79
s['美术说明']='三体舰队 · 舰背分区抛光、双叉舰艏检修口、登乘平台与纵深编队。'
# end CN

selection=["escort","strike","wide"]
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
def survey(name,i,offset,target,focal):
 c=b.data.cameras.new(name);ob=objects.new(name,c);s.collection.objects.link(ob);ob.parent=fleet
 ob.location=vessels[i].location+Vector(offset);ob.rotation_euler=(Vector(target)-Vector(offset)).to_track_quat('-Z','Y').to_euler()
 c.lens=focal;c.clip_start=125;c.clip_end=6e7
 c.dof.use_dof=True;c.dof.focus_distance=(Vector(offset)-Vector(target)).length*S;c.dof.aperture_fstop=4.2
survey('Escort inspection',2,(206,-172,107),(0,-5,3),48)
survey('Strike inspection',7,(196,-118,131),(0,-12,0),43)
survey('Watch inspection',20,(201,-147,126),(0,-3,14),47)
s['镜头说明']+=' Escort inspection、Strike inspection、Watch inspection 分别检查护卫、攻击和预警舰。'

def cruisers():
 for i in (1,2,3,4,10,11,12,13):
  p=Yard(i);B=p.spine;P=p.panel;T=p.strut
  v=(i-1)%4;shift=(i%3)*2
  coat_ship(i,8,(.116,.136,.154),.48,.582,.398)
  coat_ship(i,13,(.165,.175,.179),.26,.531,.417)
  coat_ship(i,0,(.259,.268,.274),.41,.651,.366)
  for sg in (-1,1):
   # Paired shoulder chines clad around the coolers with a dark band under each lip.
   def profile(stations,mat,k=.46,edge=None):
    B([(y,sg*x,z,w,h) for y,x,z,w,h in stations],mat,k,edge)
   ext=(4.9,0,1.1,5.8)[v]
   profile([(-93,23,2,2.9,1.7),(-78,26+ext,2,7.84,7.4),(-59,26+ext,2.9,8.51,7.41),(-30,24+ext,2.4,8.4,7.3),(-19,23+ext*.77,2.4,7.32,6.36),(13,17,2,4.22,4.1)],9,.64)
   profile([(-92+shift,23,4,3,1.2),(-78,26+ext,7.7,8.69,2.3),(-68,26+ext,9.24,8.37,2.7),(-54,26+ext,9.56,8.32,2.42),(-48,25+ext,9.3,7.8,2.12)],24,.66,8)
   profile([(-47,25+ext,9.2,7.74,2.01),(-33,24+ext,9.61,7.23,2.25),(-18,23+ext*.7,9.38,6.4,2.44),(10+shift,18.1,7.4,5.66,1.43),(42,12.8,5.31,2.42,.84)],0 if v in (0,2) else 24,.56,13)
   profile([(-81,26+ext,-2.4,6,2.81),(-76,26+ext,-3,8.6,2.67),(-56,26+ext,-4,8.92,2.51),(-30,24+ext,-4.6,8.2,2.16),(19,17,-4.6,4.92,1.9),(59,10,-2.6,2,.71)],13,.68)
   # Recessed radiator cassettes. Outboard glazing follows the taper.
   P(sg*(26+ext),-61.7,11.67,4.83,5.7,.52,34,.73,.142)
   for j in range(6):
    P(sg*(26+ext),-66.13+1.76*j,12.11,4.04,.53,.42,20 if j!=2 else 3,.34,.124)
   for j,y in enumerate([-73,-71.4,-69.6]):
    P(sg*(26+ext),y,11.29,5.5,.57,.5,32 if j!=1 else 17,.33,.111)
   for y in [-75,-55]:
    P(sg*(34.5+ext),y,1.8,.66,.89,4.22,21,.37,.29)
   P(sg*(34.38+ext),-64.5,2.95,.39,8.46,1.94,34,.31,.14)
   for j in range(5):
    P(sg*(34.74+ext),-70.67+j*3.04,3.48,.09,1.1,.43,28 if (i+j)%4 else 3,.065,.044)
   P(sg*(34.5+ext),-64.5,4.76,.93,9.13,.65,24,.65,.182)
   # Ventral bridge fairing under the forward spine
   profile([(-18,11,-6,4,2),(2,13,-8,6,3.4),(25,10,-8,5.12,3.61),(42+shift,7.38,-6.3,4.7,2.8),(77,4,-2,2.7,.94)],25,.67,8)
  p.finish()
cruisers()
def cutters():
 for i in (5,6,7,14,15,16):
  p=Yard(i);P=p.panel;B=p.spine
  v=(i-5)%9
  coat_ship(i,8,(.072,.088,.109),.67,.49,.437)
  coat_ship(i,0,(.177,.206,.229),.68,.54,.397)
  coat_ship(i,13,(.162,.169,.171),.36,.51,.452)
  for d in (-1,1):
   end=(27,36,52)[v]
   z=(-3,12,6)[v]
   def profile(rows,m,k=.55,edge=None):B([(y,d*x,h,w,t) for y,x,h,w,t in rows],m,k,edge)
   profile([(-78,end,z,2.41,1.13),(-68,end-4,z,4.8,2.69),(-51,end-9,z*.73+2,6.48,3.37),(-27,22,6.5,7.7,3.48),(3,14,6.9,6.15,3),(30,10,5.9,3.94,2.1),(53,6,4,2,.86)],25,.65,13)
   profile([(-65,end-5,z+2,2.48,1.14),(-51,end-9,z*.73+4.86,4.12,1.22),(-27,22,9.52,5.08,1.61),(-13,18.3,9.7,4.62,1.29),(5,14,9.68,3.7,.95),(35,9.1,7.28,1.9,.68)],30 if i in (6,7,14) else 0,.56,8)
   for u in range(3):
    y=-25+u*2.67
    profile([(t,22-(t+27)*.264,11.08,3.9,.147) for t in (y,y+1.86)],32 if u!=1 else 17)
   profile([(-50,17,-3,3.3,1.13),(-34,16,-5.5,4.73,2.11),(19,10,-5,4.39,3.36),(59,6,-2,1.7,.94)],24,.6)
   P(d*22.1,-53,3.42,3.34,6.64,2.22,9,.9,.48)
   P(d*22.1,-53,5.56,2.53,5.73,.72,41,.77,.16)
   for j in range(5):P(d*22.1,-57.4+j*2.18,6.21,2.17,.63,.61,0 if j!=1 else 3,.32,.18)
  p.finish()
cutters()
# end CO

selection=["escort","cargo","watch"]
def finish_skin(i,slot,amount):
 ob=vessels[i];mt=ob.data.materials[slot].copy();ob.data.materials[slot]=mt
 mt.name='三体舰队 · 检修蒙皮 %02d.%02d'%(i+1,slot)
 nt=mt.node_tree;nd=nt.nodes;ln=nt.links.new;q=bs(mt)
 def new(kind,x,y):
  n=nd.new('ShaderNode'+kind);n.location=(x,y);return n
 def mathnode(op,a,c,x,y):
  n=new('Math',x,y);n.operation=op;ln(a,n.inputs[0])
  if type(c) in (float,int):n.inputs[1].default_value=c
  else:ln(c,n.inputs[1])
  return n.outputs[0]
 tex=new('TexCoord',-2030,-1590)
 inv=axes(i).inverted()
 xyz=new('CombineXYZ',-1530,-1630)
 for axis in (0,1,2):
  dot=new('VectorMath',-1830,-1370-220*axis);dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=inv[axis][:3];ln(tex.outputs['Object'],dot.inputs[0]);ln(dot.outputs['Value'],xyz.inputs[axis])
 # Project local X and Y along the keel. No oblique cuts from the third axis.
 coord=new('VectorMath',-1300,-1650);coord.operation='MULTIPLY'
 coord.inputs[1].default_value=(.183,.083+i*.00082,0);ln(xyz.outputs[0],coord.inputs[0])
 shift=new('VectorMath',-1090,-1530);shift.operation='ADD';shift.inputs[1].default_value=(.47,.31,.5);ln(coord.outputs[0],shift.inputs[0])
 uv=shift.outputs[0]
 def voronoi(x,y,ft):
  n=new('TexVoronoi',x,y);n.voronoi_dimensions='2D';n.feature=ft;n.inputs['Scale'].default_value=1.;n.inputs['Randomness'].default_value=0;ln(uv,n.inputs[0]);return n
 edge=voronoi(-845,-1420,'DISTANCE_TO_EDGE');tile=voronoi(-825,-1710,'F1')
 ramp=new('MapRange',-572,-1440);ramp.inputs[1].default_value=.001;ramp.inputs[2].default_value=.013
 ramp.inputs[3].default_value=.54;ramp.inputs[4].default_value=1;ln(edge.outputs[0],ramp.inputs[0])
 patina=new('TexNoise',-796,-2030);patina.inputs['Scale'].default_value=1.64;patina.inputs['Roughness'].default_value=.61;patina.inputs['Detail'].default_value=5
 ln(xyz.outputs[0],patina.inputs[0])
 tone=mathnode('MULTIPLY',tile.outputs['Color'],.32,-564,-1730)
 v=mathnode('MULTIPLY',patina.outputs[0],.56,-560,-2030)
 v=mathnode('ADD',tone,v,-358,-1780)
 factor=mathnode('ADD',v,.58,-155,-1780)
 mult=new('MixRGB',85,-1480);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=amount
 base=q['Base Color']
 if base.is_linked:ln(base.links[0].from_socket,mult.inputs[1])
 else:mult.inputs[1].default_value=base.default_value
 ln(mathnode('MULTIPLY',factor,ramp.outputs[0],-155,-1490),mult.inputs[2]);ln(mult.outputs[0],base)
 rough=q['Roughness']
 if rough.is_linked:
  diff=mathnode('SUBTRACT',v,.4,-150,-2030)
  ln(mathnode('ADD',rough.links[0].from_socket,mathnode('MULTIPLY',diff,.54,22,-2025),241,-1930),rough)
 bevel=new('Bevel',-365,-2250);bevel.samples=4;bevel.inputs['Radius'].default_value=.154*S
 normal=q['Normal']
 if normal.is_linked:ln(normal.links[0].from_socket,bevel.inputs['Normal'])
 ln(bevel.outputs[0],normal)
def update_skin():
 for i in [1,2,3,4,5,6,7,10,11,12,13,14,15,16]:
  for slot in [0,8,9,13,24,25,30]:finish_skin(i,slot,.84)
  coat_ship(i,1,(.077,.097,.114),.47,.317,.451)
  mat=vessels[i].data.materials[10]
  assert mat not in list(mother.data.materials)
  q=bs(mat)
  if q['Emission Strength'].is_linked:
   mult=q['Emission Strength'].links[0].from_node
   mult.inputs[1].default_value*=.73
update_skin()
def collars():
 for i in (1,2,3,4,10,11,12,13):
  p=Yard(i);B=p.spine;P=p.panel;T=p.strut
  for d in (-1,1):
   for j,(y,r,z) in enumerate([(-112,6.61,1),(-103,7.68,.79),(-92,8.42,.46)]):
    x=d*(24-(y+114)*.031)
    # Visible collars are continuous truncated cylinders surrounding the outer shroud.
    def sleeve(profile,m):
     rows=[]
     for yy,rr in profile:rows.append([(x+rr*cos(tau*k/48),yy,z-rr*sin(tau*k/48)) for k in range(48)])
     p.shell(rows,m)
    sleeve([(y-.86,r-.41),(y-.69,r+.17),(y+.63,r+.17),(y+.89,r-.31)],9)
    sleeve([(y-.45,r+.14),(y-.38,r+.31),(y+.27,r+.31),(y+.32,r+.14)],3 if j==1 else 20)
   for angle in [.31,.99,1.57,2.08,-.56,-1.13]:
    def pos(y,r):return (d*(24-(y+114)*.031+r*cos(angle)),y,1-(y+114)*.024+r*sin(angle))
    T(pos(-111.5,6.48),pos(-103.71,7.59),.226,21)
    T(pos(-102.38,7.53),pos(-92.33,8.38),.227,24)
   B([(-38,d*32.83,1,1.21,3.8),(-27,d*32.84,.4,1.34,4.08),(6,d*26.12,.3,1.21,3.42),(25,d*22.13,.38,.87,2.34),(58,d*14.99,.31,.71,1.26)],9,.63,24)
   for y in (-21,-7,10,28,47):
    x=d*(32.83-(y+26)*.211)
    B([(u,x-d*(u-y)*.21,.61,1.49,h) for u,h in [(y-1.6,2.69),(y-1.17,3.33),(y+.88,3.33),(y+1.4,2.66)]],24,.53,21)
  p.finish()
collars()

def joints():
 for i in (5,6,7,14,15,16):
  p=Yard(i);B=p.spine;P=p.panel;T=p.strut
  for d in (-1,1):
   def line(t,u,v):
    return (d*(14-(t-3)*.153+u),t,10.47-(t-3)*.078+v)
   for a,b1 in [(4,18.7),(19.2,32)]:
    B([(t,*line(t,0,0)[::2],3.34-(t-4)*.044,.6) for t in [a,a+.54,b1-.47,b1]],25,.62,21)
    B([(t,*line(t,0,.58)[::2],2.54-(t-4)*.047,.26) for t in [a+1,b1-1]],41,.52)
    for u in [-1,1]:
     T(line(a+.74,u*1.03,.87),line(b1-.73,u*.75,.87),.159,19 if a==4 else 3)
    for t in (a+1.36,b1-1.36):
     T(line(t,-2.31,.83),line(t,2.31,.83),.287,24)
   x=d*20
   B([(-49,d*16,7,2,1.44),(-39,d*15,9,5.9,2.15),(-31,d*14.7,9.7,5.1,2.44),(-19,d*12,9.37,2.14,1.21)],24,.61,8)
   for j in range(3):
    y=-37+2.1*j
    P(d*15,y,11.67+j*.11,3.63,.604,.65,21 if j else 3,.33,.13)
   B([(-11,d*19,8.42,2.68,1.44),(-6,d*18,8.7,2.94,2.68),(6,d*15.3,8,2.48,2.07),(14,d*13.42,7.8,2.1,1.81)],9,.56,0)
   P(d*17.92,-5.37,11.31,1.42,2.54,.46,24,.51,.129)
   P(d*17.92,-5.37,11.72,.76,1.86,.21,34,.36,.06)
  p.finish()
joints()
def lookouts():
 for i in (19,20):
  p=Yard(i);P=p.panel;B=p.spine;T=p.strut
  coat_ship(i,8,(.112,.139,.165),.56,.566,.427)
  def arc(a,b,r,w,z,h,slot,bev=.24):
   # Closed radial cross-sections, bevelled on the inner and outer edges.
   n=max(4,math.ceil((b-a)*44))
   k=min(bev,w*.66,h*.61)
   rows=[]
   for j in range(n+1):
    t=a+(b-a)*j/n
    rows.append([((r+u)*cos(t),(r+u)*sin(t),z+v) for u,v in [(w,h-k),(w,-h+k),(w-k,-h),(-w+k,-h),(-w,-h+k),(-w,h-k),(-w+k,h),(w-k,h)]])
   p.shell(rows,slot)
  for j in range(8):
   a=(j-.5)*pi/4;b=a+pi/4
   arc(a+.005,b-.005,46,6.45,30.73,1.43,24 if j%3 else 0,.72)
   arc(a+.007,b-.007,46,6.28,23.41,1.07,25,.4)
   arc(a+.012,b-.012,52.05,.44,26.8,2.14,34)
   arc(a+.014,b-.014,52.48,.26,27.33,.31,21,.115)
   arc(a+.024,b-.024,40.24,.85,29.02,2.03,3,.37)
   arc(a+.033,b-.033,45.92,3.2,32.24,.37,9)
   for k in range(3 if j%2 else 2):
    dt=(b-a-.102)/(3 if j%2 else 2);u=a+.05+k*dt
    arc(u,u+dt-.013,45.93,2.88,32.68,.42,30 if j in (1,4) and i==19 else 13 if j%2 else 0,.21)
   arc(a+.054,a+.124,46,5.8,32.99,.47,32 if (j+i)%3 else 3)
   arc(a+.135,a+.157,46,5.8,32.99,.47,17)
   for k in (0,1):
    at=b-.082-k*.045
    arc(at,at+.03,52.53,.22,26.1,.48,6 if j%3 else 28,.11)
  for j in (1,3,5,7):
   t=j*pi/4
   def local(u,v,d):return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),d)
   P(30,0,23,12,3.1,4.5,9,1.31,.44,24,axis=local)
   P(30,0,27.34,11.72,2.66,1.21,0,1.28,.36,13,axis=local)
   P(30,0,28.41,7.42,1.15,.64,41,.47,.2,axis=local)
   for dx in [24.1,35.9]:P(dx,0,28.41,.7,2.7,1.28,21,.24,.18,axis=local)
   for side in (-1,1):T(local(20,side*2.77,29),local(40,side*2.77,29),.39,3,14)
  for j in range(6):
   a=j*tau/6
   arc(a+.017,a+tau/6-.017,18.47,1.68,34.44,1.04,24,.49)
   arc(a+.011,a+tau/6-.012,22.1,1.08,30.01,.64,21,.32)
   arc(a+.06,a+.78,13.2,.44,39.87,.37,9)
  for d in [-1,1]:
   B([(-71,d*9,4,2,1),(-48,d*13,6,7,4),(-27,d*14,7,7.3,4),(0,d*13,6,5,3),(49,d*7,4,3,1.66)],24,.58,8)
   B([(-40,d*13,6,3,2),(-31,d*12,9,4.2,4.31),(-17,d*11,18,5,6),(8,d*11,17,5,6),(26,d*9,7,2.9,2.4)],25,.62)
  p.finish()
lookouts()

def transport():
 for i in (8,9,17,18):
  p=Yard(i);P=p.panel;T=p.strut;B=p.spine
  for slot in [8,13,18,24]:finish_skin(i,slot,.52)
  for d in [-1,1]:
   t=-80
   for j,span in enumerate([(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]):
    end=t+span-3;cx=d*32;mid=(end+t)/2
    if (j+i+(d==1))%3!=0:
     for edge in [t+5.92,end-5.23]:
      P(cx,edge,13.42,3.67,1.72,2.26,9,.51,.3,20)
      P(cx,edge,15.53,2.47,.87,.48,14 if (j+i)%2 else 32,.28,.12)
     for x in [cx-1.7,cx+1.7]:T((x,t+6,15.2),(x,end-5,15.2),.37,21,16)
     for y in [mid-2.52,mid+.63]:
      P(cx,y,13.49,3.72,1.33,1.05,24,.41,.21)
     # Offset upper locking pads, separate the different tank lengths.
     for h in (1,-1):
      P(d*46.29,mid+h*4.6,1.14,.79,1.29,1.67,14 if j==1 else 24,.35,.19,9)
    else:
     P(d*44.14,mid,8.24,.91,span*.421,2.84,25,.48,.25,8)
     P(d*45.03,mid,8.64,.27,span*.334,1.73,14 if i in (8,18) else 32,.22,.13)
     for y in (t+4.36,end-4.36):P(d*45.12,y,8.42,.53,.68,2.61,20,.33,.15)
    t=end+3
   B([(-106,d*26,9,4,1.7),(-96,d*26.4,11,6,2.5),(-86,d*27,11,5,2.65),(-74,d*28,10,2,1.62)],24,.6,8)
   for y in [-98,-95,-92,-89]:P(d*26,y,13.41,3.97,.79,.73,9,.43,.16)
  p.finish()
transport()
objects['Escort inspection'].data.lens=39
objects['Strike inspection'].data.lens=35
# end CP

selection=["wide","strike","watch"]
def instrument_frames():
 for i in (19,20):
  p=Yard(i);T=p.strut;P=p.panel
  # Seat the upper frame into a bevelled annular plinth.
  def band(seq,mat):
   prev=None
   for r,z in seq:
    row=[p.vertex((r*cos(tau*k/128),r*sin(tau*k/128),z)) for k in range(128)]
    if prev:
     for k in range(128):p.face((prev[k-1],prev[k],row[k],row[k-1]),mat)
    prev=row
  band([(14.9,37.34),(14.9,38.12),(14.3,39.01),(13.86,39.65),(12.48,39.96),(12.1,39.75)],25)
  band([(13.94,39.4),(13.87,39.85),(13.49,40.06),(12.71,40.12),(12.29,39.89)],21)
  for j in range(8):
   t=(j-.5)*pi/4+.099
   def axis(u,v,h):return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),h)
   P(46,0,31.93,6.05,2.72,.75,9,.48,.165,24,axis=axis)
   for r in [42.62,49.3]:
    P(r,0,33.37,.46,2.46,.21,21,.21,.066,axis=axis)
   for u in [-.131,.171]:
    a=t+u
    T((40*cos(a),40*sin(a),24.82),(40*cos(a),40*sin(a),30.45),.35,24,12)
  for j in range(6):
   t=j*pi/3+.922
   P(13.15,0,39.35,1.19,1.27,1.22,24,.36,.19,0,axis=axis)
   P(13.15,0,40.49,.48,.74,.24,3 if j%3 else 21,.19,.052,axis=axis)
  p.finish()
  for k in (8,24,25):finish_skin(i,k,.49)
instrument_frames()
def saddle_bridge():
 for i in (8,9,17,18):
  p=Yard(i);P=p.panel;B=p.spine;T=p.strut
  for d in (-1,1):
   spans=[(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]
   for j in range(len(spans)-1):
    if not all((k+i+(d==1))%3!=0 for k in [j,j+1]):continue
    mid=-81.5+sum(spans[:j+1])
    for sign in (-1,1):
     B([(mid+y,d*x,sign*z,w,h) for y,x,z,w,h in [(-9.3,44,6,1.72,.56),(-7.6,44.62,6.72,2.63,1.52),(-4.4,44.18,5.51,2.53,1.39),(4.4,44.18,5.51,2.53,1.39),(7.6,44.62,6.72,2.63,1.52),(9.3,44,6,1.72,.56)]],24,.5,21)
     T((d*46.6,mid-5,sign*5.97),(d*46.6,mid+5,sign*5.97),.42,3,16)
     for off in [-7.07,7.07]:
      P(d*46.26,mid+off,sign*6.52-1.05,1.15,1.23,2.11,0,.35,.162)
      T((d*47,mid+off,sign*6.52),(d*47.72,mid+off,sign*6.52),.61,9,16)
    P(d*43.36,mid,-5.55,1.8,2.3,11.12,9,.72,.33)
    P(d*45.26,mid,-3.76,.54,1.77,7.5,21,.29,.13)
    P(d*45.8,mid,-1.4,.3,1.25,2.83,14,.28,.083)
    for off in [-2.86,2.86]:T((d*44.13,mid+off,-4.79),(d*44.13,mid+off,4.79),.48,20,16)
  p.finish()
saddle_bridge()
def hull_ids():
 # Lift the original insignia to the outboard face, retaining the existing outlines.
 for i in (1,2,3,4,10,11,12,13,19,20):
  p=Yard(i);P=p.panel
  m=p.ax;inv=m.inverted()
  loc=16.19 if i>18 else 33.19
  depth=20.84 if i>18 else (40.22 if i in (1,4,10,12,13) else 35.86)
  moved=set()
  for f in p.bm.faces:
   if f.material_index not in (16,17):continue
   vs=[inv@v.co for v in f.verts]
   if all(abs(abs(u.x)-loc)<.002 and -48<u.y<-29 and -2<u.z<6 for u in vs):
    for v in f.verts:moved.add(v)
  for v in moved:
   coord=inv@v.co;coord.x=math.copysign(depth,coord.x);v.co=m@coord
  print('ID',i,len(moved),flush=True)
  for d in (-1,1):
   def face(u,v,h):return(d*h,d*u,v)
   # Front and rear face extend to the existing side structure
   P(-38.48*d,2,loc-1.51,13.12,4.1,depth-loc+1.11,25,1.52,.33,9,axis=face)
   P(-38.48*d,2,depth-.46,12.54,3.73,.415,9,1.27,.136,24,axis=face)
   for du in [-1,1]:
    P(-38.48*d+du*10.68,2,depth-.054,.47,3.12,.112,32 if du*d<0 else 21,.21,.038,axis=face)
  p.finish()
hull_ids()
def stern():
 for i in (1,2,3,4,10,11,12,13):
  p=Yard(i)
  mt=vessels[i].data.materials[20].copy();vessels[i].data.materials.append(mt)
  which=len(vessels[i].data.materials)-1
  mt.name='三体舰队 · %02d 冷灰套环'%(i+1)
  q=bs(mt);q['Metallic'].default_value=.32;q['Specular IOR Level'].default_value=.315
  inp=q['Base Color']
  if inp.is_linked:mt.node_tree.links.remove(inp.links[0])
  inp.default_value=(.124,.211,.297,1)
  for d in [-1,1]:
   for x,y,z,r in [(d*24,-116,1,6.2),(d*9.36,-101,0,6.12)]:
    # Open annulus. The recessed blue light can reach the inward sloping surface.
    sections=[(-.443,.674),(-.549,.741),(-.606,.828),(-.571,.911),(-.469,.922)]
    prev=None
    for n,(yy,rr) in enumerate(sections):
     row=[p.vertex((x+r*rr*cos(tau*k/64),y+r*yy,z+r*rr*sin(tau*k/64))) for k in range(64)]
     if prev:
      for k in range(64):p.face((prev[k-1],prev[k],row[k],row[k-1]),which if n<=2 else 21 if n==3 else 9)
     prev=row
    for j in range(12):
     a=j*pi/6
     p.strut((x+r*.795*cos(a),y-.578*r,z+r*.795*sin(a)),(x+r*.963*cos(a),y-.473*r,z+r*.963*sin(a)),.116,9,8)
  p.finish()
stern()
s['美术说明']='三体舰队 · 保留 CN 母舰及原编队，精修 8 艘护卫舰、6 艘攻击舰、4 艘补给舰及 2 艘预警舰。'
# end CQ


selection=["wide","strike","escort"]
def hull_breaks():
 # Map each brushed skin in its local axes, stagger boundaries by material,
 # retain light grain and remove the continuous painted grid across chine lines.
 for i in (5,6,7,14,15,16):
  for idx in (0,8,9,13,24,25,30):
   mt=vessels[i].data.materials[idx];assert mt not in list(mother.data.materials)
   for n in mt.node_tree.nodes:
    if n.bl_idname=='ShaderNodeMapRange' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.bl_idname=='ShaderNodeTexVoronoi':
     n.inputs[3].default_value=.966
    if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='ADD' and abs(n.inputs[1].default_value[0]-.47)<.001:
     n.inputs[1].default_value=(.31+idx*.173,.37+idx*.257,.5)
    if n.bl_idname=='ShaderNodeMath' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.32)<.001:n.inputs[1].default_value=.162
   bs(mt)['Metallic'].default_value=.438 if idx in (0,8,30) else .531
  p=Yard(i);P=p.panel;T=p.strut;B=p.spine
  for d in (-1,1):
   # Close the wing root with a long tapered rebate. Fit panels to the actual slope.
   end=(27,36,52)[(i-5)%9];z=(-3,12,6)[(i-5)%9]
   def seat(t,du,dz):
    u=(t+51)/24;h=(1-u)*(z*.73+6.08)+u*11.13
    return (d*((1-u)*(end-9)+u*22)+du,t,h+dz)
   def face(u,t,h):return seat(t,u,h)
   P(0,-39,-.18,2.38,8.84,.48,9,.69,.09,21,axis=face)
   P(0,-39,.224,1.92,8.11,.162,41,.63,.052,axis=face)
   P(0,-42.81,.37,1.619,3.72,.29,24,.53,.08,8,axis=face)
   for j in range(5):
    P(0,-37.31+j*1.31,.291,1.698,.382,.44,0 if j!=3 else 3,.24,.083,axis=face)
   for u in (-1,1):T(seat(-46.31,u*2.16,.31),seat(-31.86,u*2.16,.31),.111,19,12)
   for y in (-45.5,-40.27):
    P(0,y,.62,.97,.129,.124,17 if y<-41 else 9,.083,.03,axis=face)
   # Short, split outer service rail along the delta wing
   if i in (7,16):
    def web(u,t,h):
     a=(t+52.5)/68.5
     return (d*(52-35*a-3.34)+u,t,3+3*a+h)
    for t0,t1 in [(-52,-42),(-41.65,-21.08),(-20.64,-8.31)]:
     v=(t0+t1)*.5;w=(t1-t0)*.5
     P(0,v,-.84,2.24,w,1.42,25,.85,.232,8,axis=web)
     P(0,v,.48,1.68,w-.82,.43,41,.56,.103,axis=web)
     P(0,v,.84,1.12,w-1.42,.31,0 if t0<-30 else 24,.33,.097,axis=web)
     for y in (t0+1.8,t1-1.8):
      P(0,y,1.14,.71,.286,.159,3,.18,.043,axis=web)
  p.finish()
hull_breaks()
def local_response():
 for i in (1,2,3,4,10,11,12,13):
  ob=vessels[i];q=bs(ob.data.materials[10])
  q['Emission Strength'].links[0].from_node.inputs[1].default_value*=.57
  # Cool glints confined to facet strips facing the existing local spill lights.
  mt=ob.data.materials[-1];assert '冷灰套环' in mt.name
  q=bs(mt);q['Base Color'].default_value=(.218,.367,.518,1)
  q['Metallic'].default_value=.216
  coat_ship(i,21,(.204,.291,.365),.56,.395,.357)
  coat_ship(i,1,(.113,.153,.189),.45,.242,.398)
 for i in (19,20):
  ob=vessels[i]
  coat_ship(i,9,(.138,.17,.207),.53,.336,.423)
  coat_ship(i,1,(.092,.117,.156),.57,.322,.461)
  coat_ship(i,24,(.193,.218,.235),.48,.52,.424)
  coat_ship(i,32,(.126,.062,.051),.62,.38,.496)
  # Narrow the bright painted area by following it with a dark mounting strip.
  p=Yard(i);P=p.panel
  for j in range(8):
   t=(j-.5)*pi/4+.072
   def axis(u,v,h):return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),h)
   P(46,0,33.35,2.93,.838,.224,25,.38,.067,21,axis=axis)
   P(46,0,33.56,2.08,.325,.141,9,.106,.042,axis=axis)
  p.finish()
local_response()
# end CR


selection=["escort","aft","wide"]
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
def escorts_shaped():
 for i in (1,2,3,4,10,11,12,13):
  p=Fold(i);P=p.panel;B=p.spine
  typ=(i-1)%4;offset=(0,1.2,-.6,.48)[typ]
  # Gather the former longitudinal rails into the raked prow and underbody.
  inv=p.ax.inverted()
  for vert in p.bm.verts:
   q=inv@vert.co
   if q.y>15:
    f=min(1.,(q.y-15)/64);f=f*f*(3-2*f)
    q.x*=1-.37*f;q.z*=1-.245*f
    vert.co=p.ax@q
  p.hull([(-99,29,8.87,-7.54),(-96,32.37,9.62,-8.16),(-81,34.1,10.43,-9.21),(-63,34.18,10.51,-10.14),(-29,32.44,9.69,-10.53),(-9,30.56,9.58,-11.5),(12,27.44,9.36,-11.71),(39,21.27,8.85,-10.64),(66,14.2,6.73,-7.81),(89,8.46,4.74,-5.44),(96+offset,6.18,3.62,-4.22),(98+offset,5.7,3.25,-3.9)],24,13)
  # Bridge the inner and outer bays with a stepped continuous upper and lower apron.
  for sgn in (-1,1):
   p.cuff(sgn*24,-116,1,6.2,sgn,3.37)
   p.cuff(sgn*9.36,-101,0,6.12,sgn,1.68)
   if typ in (0,3):p.cuff(sgn*31,-122,2,4.3,sgn,6.91,8)
   B([(y,sgn*x,z,w,h) for y,x,z,w,h in [(-116.86,24,1,6.91,7.31),(-115.64,24.12,1.03,7.62,7.82),(-106,24.18,.88,8.58,8.89),(-98,23.31,.58,10.33,9.7),(-83,21.1,.26,12.51,10.52),(-70,19,0,12,10)]],24,.62,9)
   # Cowl terminates before the recessed luminous plane.
   xy=[(sgn*x,y) for x,y in [(2,-104.72),(14.62,-104.72),(20.75,-117.42),(27.82,-117.42),(31.41,-104),(32.41,-87.6),(26.7,-80.4),(13.6,-75.4),(1.78,-83)]]
   p.lid(xy,lambda x,y:6.36+(y+117.42)*.066,3.73,24 if i%3 else 8,25,.43)
   lower=[(sgn*x,y) for x,y in [(1.62,-104.1),(15.4,-104.1),(20.85,-116.21),(28.5,-116.21),(32.37,-97.11),(29.92,-78.28),(3.21,-74.19)]]
   p.lid(lower,lambda x,y:-7.59-(y+116)*.107,3.14,25,8,.34)
   # Dorsal service deck with continuous folded shoulders.
   seat=lambda x,y:10.09+(y+117.42)*.066
   p.lid([(sgn*x,y) for x,y in [(18.86,-108.6),(26.88,-108.6),(30.26,-95.5),(29.1,-85.45),(20.94,-85.45),(15.48,-92.71)]],lambda x,y:seat(x,y)-.14,.58,41,9,.113)
   for j in range(5):
    yy=-102.19+j*2.34;half=3.65+j*.35
    p.lid([(sgn*x,y) for x,y in [(23-half,yy),(23+half,yy),(23+half+.21,yy+1.49),(23-half-.23,yy+1.49)]],lambda x,y:seat(x,y)+.37,.59,21 if j==0 else 24,8,.107)
   # Wrap a split upper and lower chine around the single bow.
   for a,bb in [(10,36.42),(37,64.7),(65.29,88.27)]:
    def pos(t):return 27.82-(t-10)*.247
    B([(t,sgn*(pos(t)-1.44),1.81-(t-10)*.009,2.48 if t not in (a,bb) else 2.13,2.09 if t not in (a,bb) else 1.9) for t in [a,a+.67,bb-.51,bb]],25,.55,21)
    B([(t,sgn*(pos(t)+.93),1.61,.25,.92) for t in (a+1.1,bb-1.26)],34,.37)
    for j in range(4 if a<50 else 2):
     t=a+3.28+j*3.16
     B([(u,sgn*(pos(u)+1.177),1.57,.127,.29) for u in [t,t+1.55]],28 if j!=1 else 3,.51)
  p.finish()
escorts_shaped()

def stern_view():
 c=b.data.cameras.new('Stern detail');ob=objects.new('Stern detail',c);s.collection.objects.link(ob);ob.parent=fleet
 off=Vector((103,-268,57));target=Vector((0,-50,0))
 ob.location=vessels[2].location+off;ob.rotation_euler=(target-off).to_track_quat('-Z','Y').to_euler()
 c.lens=49;c.clip_start=125;c.clip_end=6e7;c.dof.use_dof=True;c.dof.focus_distance=(target-off).length*S;c.dof.aperture_fstop=4
stern_view()
# end CS

selection=["aft","escort","cargo"]
def rear_refit():
 for i in (1,2,3,4,10,11,12,13):
  p=Fold(i);P=p.panel;T=p.strut;B=p.spine;bm=p.bm
  ax=p.ax;inv=ax.inverted()
  # Remove the entire former four-pod termination. Cuts are buried inside the sealed forward bulkhead.
  bm.transform(inv)
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00002,plane_co=(0,-94,0),plane_no=(0,1,0),clear_inner=True)
  bm.transform(ax)
  m=vessels[i].data.materials
  def phosphor(slot,c,w):
   mt=m[slot].copy();m.append(mt)
   mt.name='三体舰队 · 光栅 %02d.%02d'%(i,len(m))
   q=bs(mt);q['Emission Color'].default_value=(*c,1);q['Emission Strength'].default_value=w
   q['Base Color'].default_value=(*c,1);return len(m)-1
  blue=phosphor(4,(.122,.476,.945),2.71)
  core=phosphor(4,(.416,.771,1),4.61)
  # Closed transom. Two apertures share a keel web, roof, and ventral armour.
  y0=-124.6-(i%3)*1.55
  flare=(0,1.46,-.1,1.18)[(i-1)%4]
  def contour(xmin,xmax,bottom,top,r1,r2):
   return [(xmin+r1,bottom),(xmax-r2,bottom),(xmax,bottom+r2),(xmax,top-r2),(xmax-r2,top),(xmin+r1,top),(xmin,top-r1),(xmin,bottom+r1)]
  for d in (-1,1):
   def ring(y,pts):
    return [p.vertex((d*x,y,z)) for x,z in (pts if d>0 else pts[::-1])]
   def link(a,b,mat,rev=False):
    for j in range(8):
     poly=[a[j-1],a[j],b[j],b[j-1]]
     p.face(poly[::-1] if rev else poly,mat)
   outer=ring(y0+.52,contour(.08,32.5+flare,-9.9,10.74,1.44,5.84))
   last=outer
   for y,w,bot,top,rad,ma in [(y0+1.31,33.42+flare,-10.47,11.52,6.14,21),(y0+4.42,33.91+flare,-10.83,11.94,6.2,25),(-105,35.48+flare,-11.3,12.64,6.23,24),(-93,35.12+flare,-10.78,12.27,6.16,24),(-84,33.95,-10.32,11.91,5.81,8),(-76,30.91,-9.58,10.66,5.45,13)]:
    new=ring(y,contour(.08,w,bot,top,1.41,rad))
    link(last,new,ma,True);last=new
   p.face(last[::-1],9)
   # A sloping thick lip, recessed reveal, ribbed luminous core.
   last=outer
   for dep,xl,xr,bt,tp,r1,r2,ma in [(.51,3.12,30.54+flare,-6.81,7.41,1.75,4.38,24),(.04,3.73,30.07+flare,-6.38,6.91,1.52,4.12,0),(.04,4.49,29.13+flare,-5.68,6.23,1.21,3.5,9),(.62,4.92,28.64+flare,-5.39,5.91,1.14,3.2,21),(2.9,5.28,28.23+flare,-5.23,5.75,1.1,3.06,25),(3.06,5.38,28.04+flare,-5.02,5.53,1,2.92,3),(6.2,6.48,26.81+flare,-3.95,4.73,.81,2.43,9),(6.32,6.94,26.27+flare,-3.5,4.18,.81,2.28,21)]:
    new=ring(y0+dep,contour(xl,xr,bt,tp,r1,r2))
    link(last,new,ma);last=new
   p.face(last,blue)
   for j in (-1,0,1):
    B([(t,d*(16.53+flare*.5),.34+2.03*j,w+flare*.5,.33) for t,w in [(y0+5.88,8.18-abs(j)),(y0+6.34,8.41-abs(j))]],core,.45)
   for j in (0,1,2,3,4):
    x=8.24+j*(4.14+flare*.22)
    B([(y0+.9,d*x,.32,.166,5.44 if j!=4 else 4.84),(y0+2.3,d*x,.32,.34,5.54 if j!=4 else 4.91),(y0+6.31,d*(x+.38),.31,.21,4.52)],25,.47,0)
   # Cheek armour wraps past the cylinder cut line into the old ship, with inset tracks.
   B([(y0+3,d*(31.47+flare),.33,2.71,4.67),(-106,d*(33.6+flare),.47,3.34,6.48),(-91,d*(33.28+flare),.49,3.5,6.37),(-80,d*(31.51+flare),.51,3.27,5.64),(-71,d*30.92,.47,2.49,3.91)],25,.72,0)
   for j,(a,c) in enumerate([(y0+7.8,-106.7),(-105.9,-89.1)]):
    def sidepos(y):return 36.98+flare-max(0,-106-y)*.153
    B([(u,d*sidepos(u),.57,.56,3.75) for u in [a,a+.8,c-.8,c]],24,.49,8)
    B([(u,d*(sidepos(u)+.52),.38,.22,1.32) for u in [a+1.03,c-1.03]],41,.48)
    for k in range(3):
     h=a+1.68+k*2.97
     B([(u,d*(sidepos(u)+.72),.42,.1,.34) for u in [h,h+1.68]],28 if j==1 else 3,.39)
   def plane(u,t,h):return (u,t,11.96+(t-y0-4)*.037+h)
   P(d*17,-107.91,-.74,10.14,10.84,1.34,9,2.4,.28,8,axis=plane)
   P(d*17,-107.91,.53,9.41,10.12,.72,24,2.33,.17,25,axis=plane)
   P(d*19,-108.21,1.18,5.46,7.61,.47,34,.81,.127,axis=plane)
   for n in range(7):
    P(d*19,-114.14+1.96*n,1.58,4.76,.58,.49,21 if n==0 else 25,.34,.107,axis=plane)
   for h in [-116.38,-113.81]:
    P(d*10.39,h,1.23,1.34,.94,.134,32 if h<-116 else 17,.31,.041,axis=plane)
   # Lock the seam between the upper shoulder plates.
   B([(-54.9,d*26,8.84,5.69,1.98),(-50,d*25.7,9.76,7.64,1.76),(-47.6,d*25.6,9.78,7.81,1.93),(-45.52,d*25.4,9.68,7.61,1.74),(-42,d*25,8.84,6.42,1.88)],25,.5,8)
   P(d*26.2,-47.58,11.62,4.98,.94,.44,24,.47,.094,0)
  B([(y0-.42,0,.17,1.92,8.47),(y0+.55,0,.24,2.67,10.84),(-104,0,.48,3.11,11.87),(-76,0,.54,4.15,9.87)],25,.41,21)
  B([(y0+.33,0,9.82,19.04,.92),(y0+2.4,0,10.78,22.36,1.35),(-111,0,11.18,23.46,1.32),(-96,0,11.38,13.2,1.55),(-79,0,9.61,11.71,1.31)],8,.68,25)
  B([(y0+.06,0,-9.29,21.83,.97),(y0+2.24,0,-10.03,24.73,1.37),(-97,0,-10.48,24.79,1.44),(-78,0,-9.75,17.74,1.28)],9,.62,24)
  p.finish()
  for slot,c,f in [(24,(.124,.138,.153),.63),(0,(.151,.175,.198),.49),(8,(.11,.122,.138),.51)]:
   coat_ship(i,slot,c,f,.47,.43)
rear_refit()

def tenders():
 for i in (8,9,17,18):
  p=Fold(i);B=p.spine;P=p.panel
  # The side rails carry past the tank ends and return into the angular bow.
  p.hull([(-96,31,11.1,-10.42),(-87,36.81,12.53,-12.81),(-72,37.83,12.88,-13.17),(-7,36.18,11.73,-13.44),(39,34.67,11.45,-12.14),(59,29.41,10.36,-10.21),(87,18.4,7.78,-7.1),(99,13.72,5.64,-4.9)],25,8)
  for d in (-1,1):
   p.cuff(d*27,-110.5,0,12,d,1.37,8)

   # Lower keel is uninterrupted. Two tapered sill plates hold the cargo row clear of it.
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-106,27,-9.72,8.88,2.81),(-92,31.19,-10.4,10,4.37),(-76,34,-13.24,11.32,4.21),(14,34.6,-14.22,11.13,3.21),(53,33.16,-11.48,9.15,3.51),(84,16.9,-7.52,4.73,2.48)]],24,.66,9)
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-105,26,9.82,9.27,2.43),(-89,32,11.48,10.51,4.31),(-71,34.53,13.29,10.72,3.57),(-22,35.62,13.73,10.01,3.61),(31,35.33,13.42,9.87,3.74),(48,32.18,11.81,8.62,3.22),(69,21,9.31,6.31,1.91)]],24 if i in [8,17] else 0,.52,8)
   # Restrain the exposed ends of each tank, leave the brushed cylinder visible.
   y=-80
   for j,span in enumerate([(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]):
    end=y+span-3
    if (j+i+(d==1))%3:
     ox=d*45.5
     for sign in [-1,1]:
      for a0,b0 in [(y+.82,y+7.72),(end-7.8,end-.81)]:
       B([(a0,d*43,sign*10.83,3.27,3.98),(a0+1.22,ox,sign*10.68,2.53,4.83),(b0-1.26,ox,sign*10.31,2.62,4.76),(b0,d*43,sign*10.13,3.9,3.87)],8,.52,25)
       P(d*48.06,(a0+b0)*.5,sign*10.71-1.32,.22,1.03,2.64,14 if sign>0 else 21,.12,.081)
    q=(y+end)*.5
    if end<52:
     P(d*35,q,16.61,6.32,(end-y)*.416,1.02,25,.96,.221,21)
     P(d*35,q,17.53,5.4,(end-y)*.37,.51,0 if j%2 else 24,.93,.16,8)
     for g in [-1,1]:P(d*35+g*3.82,q,18.01,.39,(end-y)*.305,.24,9,.16,.062)
    y=end+3
  # Transfer the original lettering to the vertical face of the new cap rail.
  ax=p.ax.inverted()
  for f in p.bm.faces:
   if f.material_index not in (16,17):continue
   if all(abs(abs((ax@v.co).x)-41.045)<.001 for v in f.verts):
    for v in f.verts:
     co=ax@v.co;co.x=math.copysign(46.63,co.x);v.co=p.ax@co
  for d in [-1,1]:
   B([(y,d*x,16,w,h) for y,x,w,h in [(-83,40.43,1.1,1.25),(-76,43.28,3.32,3.1),(-49,43.28,3.32,3.1),(-41,41.35,1.53,1.2)]],25,.41,9)
   for y in (-74.2,-54.9):P(d*46.58,y,13.99,.118,.76,3.98,32,.11,.061)
  p.finish()
tenders()
# end CT

selection=["wide","escort","cargo"]
def campaign(i):
 # Hull-space livery. Each ship has one shared paint mask for selected metal finishes.
 g=b.data.node_groups.new('三体舰队 · 干船坞涂装 %02d'%(i+1),'ShaderNodeTree')
 g.interface.new_socket(name='Color',in_out='OUTPUT',socket_type='NodeSocketColor')
 g.interface.new_socket(name='Mask',in_out='OUTPUT',socket_type='NodeSocketFloat')
 def new(kind,x,y):
  n=g.nodes.new(kind);n.location=x,y;return n
 wire=g.links.new
 uv=new('ShaderNodeTexCoord',-1500,180).outputs['Object']
 ax=axes(i).inverted()
 x=new('ShaderNodeVectorMath',-1280,550);x.operation='DOT_PRODUCT';x.inputs[1].default_value=ax[0][:3];wire(uv,x.inputs[0])
 y=new('ShaderNodeVectorMath',-1280,250);y.operation='DOT_PRODUCT';y.inputs[1].default_value=ax[1][:3];wire(uv,y.inputs[0])
 def op(kind,a,c,h,v):
  q=new('ShaderNodeMath',h,v);q.operation=kind;wire(a,q.inputs[0])
  if type(c) in (float,int):q.inputs[1].default_value=c
  else:wire(c,q.inputs[1])
  return q.outputs[0]
 n=new('ShaderNodeTexNoise',-1270,-30);n.inputs['Scale'].default_value=3.43;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.656;wire(uv,n.inputs[0])
 err=op('MULTIPLY',n.outputs[0],.41,-1000,-70)
 strike=i in (5,6,7,14,15,16);truck=i in (8,9,17,18);ring=i>=19
 rake=-.46 if strike else .069 if truck else .03 if ring else .16
 dist=op('ABSOLUTE',x.outputs['Value'],0,-1050,550)
 abscissa=op('ADD',y.outputs['Value'],op('MULTIPLY',dist,rake,-840,540),-648,346)
 f=op('ADD',abscissa,err,-446,287)
 m=new('ShaderNodeMapRange',-249,285);m.inputs[1].default_value=-145;m.inputs[2].default_value=125;wire(f,m.inputs[0])
 base=(.065,.072,.081,0);milk=(.435,.415,.373,.94);slate=(.207,.226,.245,.87);red=(.298,.033,.018,.987);rust=(.213,.023,.014,.96)
 if strike:
  center=17+(i%3)*3
  bands=[(-66,slate),(-50,base),(-29,milk),(-23,base),(center-15,slate),(center-5,milk),(center,red),(center+6.9,milk),(center+9,rust),(center+12.31,milk),(center+24,base),(51,slate)]
 elif truck:
  bands=[(-113,slate),(-110,milk),(-102,red),(-99,milk),(-94,base),(-81,slate),(-78,base),(40,slate),(55,milk),(64,rust),(70,milk),(72,red),(78,milk),(89,slate),(98,base)]
 elif ring:
  bands=[(-81,slate),(-64,milk),(-58,red),(-50,slate),(-42,base),(-22,slate),(-17,base),(22,milk),(28,red),(32,milk),(48,base),(59,slate)]
 else:
  center=58+(i%3)*2.27
  bands=[(-123,slate),(-117,milk),(-111.52,red),(-106,milk),(-103,rust),(-100.52,milk),(-91,slate),(-86,base),(-36,slate),(-29,base),(21,milk),(29,slate),(35,milk),(center,red),(center+10.37,milk),(center+14.05,rust),(center+20.39,milk),(92,slate)]
 ramp=new('ShaderNodeValToRGB',-22,356);ramp.color_ramp.interpolation='CONSTANT'
 elements=ramp.color_ramp.elements;elements.remove(elements[-1]);elements[0].color=base
 for yy,co in bands:elements.new((yy+145)/270).color=co
 wire(m.outputs[0],ramp.inputs[0])
 wear=new('ShaderNodeMapRange',-27,-91);wire(n.outputs[0],wear.inputs[0])
 wear.inputs[1].default_value=.249;wear.inputs[2].default_value=.389;wear.inputs[3].default_value=.43;wear.inputs[4].default_value=1
 paint=new('ShaderNodeMixRGB',290,311);paint.blend_type='MULTIPLY';paint.inputs[0].default_value=.219
 wire(ramp.outputs[0],paint.inputs[1]);wire(n.outputs[0],paint.inputs[2]);out=new('NodeGroupOutput',550,260)
 wire(paint.outputs[0],out.inputs[0]);wire(op('MULTIPLY',ramp.outputs[1],wear.outputs[0],299,14),out.inputs[1])
 for idx in [0,8,13,24,25,30]:
  ob=vessels[i];mat=ob.data.materials[idx].copy();ob.data.materials[idx]=mat;nt=mat.node_tree;ln=nt.links.new
  q=bs(mat)
  group=nt.nodes.new('ShaderNodeGroup');group.node_tree=g;group.location=(-403,835)
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-137,927)
  base=q['Base Color']
  if base.is_linked:ln(base.links[0].from_socket,mix.inputs[1])
  else:mix.inputs[1].default_value=base.default_value
  ln(group.outputs[1],mix.inputs[0]);ln(group.outputs[0],mix.inputs[2]);ln(mix.outputs[0],base)
  met=nt.nodes.new('ShaderNodeMapRange');met.location=(-142,679)
  met.inputs[3].default_value=q['Metallic'].default_value;met.inputs[4].default_value=.294
  ln(group.outputs[1],met.inputs[0]);ln(met.outputs[0],q['Metallic'])
for ci in range(1,21):campaign(ci)
def serial(p,n,x0,y0,h,plane,idx):
 for j,ch in enumerate('%02d'%n):
  for c in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(ch)]:
   u,v,w,d=dict(a=(.21,.37,.38,.085),b=(.41,.19,.088,.31),c=(.41,-.19,.088,.31),d=(.21,-.37,.38,.085),e=(.01,-.19,.088,.31),f=(.01,.19,.088,.31),g=(.21,0,.38,.08))[c]
   if ch=='1':u=.21
   p.panel(x0+(u+j*.63-.526)*h,y0+v*h,0,w*h*.5,d*h*.5,.031,idx,.028,.009,axis=plane)
def polish_fleet():
 for i in (1,2,3,4,10,11,12,13):
  p=Fold(i);P=p.panel;B=p.spine;T=p.strut
  y0=-124.6-(i%3)*1.55
  # Recess the former deck intersection beneath one shaped hatch and a gasket.
  outline=[(-9.77,-109.21),(-6.66,-114.21),(6.66,-114.21),(9.77,-109.21),(9.77,-91.15),(14.76,-85.68),(14.76,-75.53),(9.71,-69.56),(-9.71,-69.56),(-14.76,-75.53),(-14.76,-85.68),(-9.77,-91.15)]
  p.lid(outline,lambda x,y:11.14,2.81,25,9,.24)
  P(0,-91.77,13.86,8.76,19.48,.46,41,2.44,.14)
  P(0,-92,14.24,8.12,18.82,.56,30,2.06,.136,19)
  P(0,-91.28,14.73,6.47,1.05,.194,32,.33,.052)
  P(0,-94.51,14.73,6.47,.442,.183,33,.28,.05)
  serial(p,i+1,0,-101,9.86,lambda u,v,h:(u,v,h+14.807),9)
  for sg in (-1,1):
   P(sg*5.92,-82.13,14.79,.57,4,.167,34,.29,.044)
   for yy in [-109,-96,-89,-76]:P(sg*7.12,yy,14.76,.28,.59,.29,21,.13,.072)
   # Brow and lower baffle break the full-height rectangular silhouette.
   for sign in [-1,1]:
    zz=sign*6.86+.29
    B([(y0-1.05,sg*16.41,zz,10.43,1.34),(y0-.65,sg*16.41,zz,11.87,1.74),(y0+1.57,sg*16.39,zz,12.62,1.91),(y0+3.65,sg*16.12,zz,10.39,1.45)],25,.65,21)
    B([(y0-1.39,sg*16.32,zz,7.3,.53),(y0-1.02,sg*16.32,zz,7.61,.69)],9,.6)
    for x1 in [11,13.45,15.9,18.36,20.81]:
     B([(t,sg*x1,zz,.65,.17) for t in (y0-1.46,y0-1.26)],21 if sign<0 else 3,.43)
   for x in (5.33,27.91):
    B([(y0-1.25,sg*x,.37,1.46,4.42),(y0+.3,sg*x,.37,1.73,6.48),(y0+4,sg*x,.37,1.84,5.33)],24,.52,8)
   # Two articulated plates around the shoulder seam.
   P(sg*26,-48.18,11.89,4.54,1.43,.42,9,.51,.113)
   for rr in range(3):P(sg*(23.05+rr*2.8),-48.18,12.24,1.03,.83,.49,21 if rr!=1 else 3,.248,.137)
   # Weathered guide marks and service doors on the ceramic prow.
   def nose(u,t,h):
    top=8.85-(t-39)*.0785
    return (u,t,top+.84-abs(u)*.089+h)
   for t in (48.51,56.87):
    P(sg*7.12,t,-.69,2.17,3.8,1.11,25,.53,.134,21,axis=nose)
    P(sg*7.12,t,.34,1.81,3.29,.36,30,.38,.11,8,axis=nose)
    P(sg*7.12,t-1.92,.681,1.16,.41,.157,9,.127,.04,axis=nose)
    for k in (1,-1):P(sg*7.12+k*1.31,t+2.16,.67,.148,.43,.21,19,.101,.05,axis=nose)
   P(sg*2.36,51.66,-.121,.33,8.32,.31,9,.22,.071,axis=nose)
   for t in (46,50,54):P(sg*2.36,t,.112,.3,.72,.14,14,.134,.031,axis=nose)
   # Lower edge wear on the dockside service plate
   for j in range(7):
    yy=-101.2+j*1.48
    P(sg*(37.56+(0,1.46,-.1,1.18)[(i-1)%4]),yy,-2.91,.17,.46,.69,19 if j%3 else 14,.097,.052)
  p.finish()
 for i in (8,9,17,18):
  p=Fold(i);B=p.spine;P=p.panel
  for d in [-1,1]:
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-115,34,0,5.94,10),(-108,36.41,0,6.81,13.39),(-95,38.72,0,7.96,16.91),(-84,38.74,0,7.88,16.93),(-75,37.54,0,6.78,12.66)]],24,.62,25)
   P(d*46.21,-89.31,-8.83,1.18,8.86,17.66,25,1,.37,9)
   P(d*47.21,-89.31,-7.59,.43,7.57,15.18,41,.38,.118)
   for k in range(6):
    P(d*47.68,-89.33,-6.84+2.34*k,.44,6.32,1.12,21 if k!=4 else 3,.37,.17,8)
   for z in (-9.4,9.4):
    P(d*46.9,-90,z-.64,.63,7.88,1.28,20,.38,.124)
    P(d*47.5,-91,z-.44,.161,3.88,.88,14,.12,.053)
  p.finish()
polish_fleet()

s['美术说明']='三体舰队 · 护卫舰整体折面尾段，补给舰贯通式货舱梁。四类僚舰采用分舰种的陶瓷白、氧化红及深灰钛涂装。'
# end CU

selection=["escort","wide","cargo"]
def dock_mask(i):
 ob=vessels[i];ax=axes(i);back=ax.inverted()
 m=ob.data.materials
 copies={}
 g=None
 for idx in [0,8,13,24,25,30]:
  plain=m[idx].copy();plain.name='三体舰队 · %02d 未涂装配件 %02d'%(i,idx)
  q=bs(plain);tr=plain.node_tree;mix=q['Base Color'].links[0].from_node
  g=mix.inputs[0].links[0].from_node.node_tree
  if mix.inputs[1].is_linked:tr.links.new(mix.inputs[1].links[0].from_socket,q['Base Color'])
  else:
   tr.links.remove(q['Base Color'].links[0]);q['Base Color'].default_value=mix.inputs[1].default_value
  met=q['Metallic'];old=met.links[0].from_node.inputs[3].default_value;tr.links.remove(met.links[0]);met.default_value=old
  copies[idx]=len(m);m.append(plain)
 # Separate trim, valves, narrow strips, raised louvres and covers by connected shell.
 bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(back)
 for v in bm.verts:v.tag=False
 cargo=i in (8,9,17,18);strike=i in (5,6,7,14,15,16);escort=i in (1,2,3,4,10,11,12,13)
 for face in bm.faces:
  if face.material_index not in copies or face.verts[0].tag:continue
  todo=[face.verts[0]];verts=[];faces=set()
  while todo:
   v=todo.pop()
   if v.tag:continue
   v.tag=True;verts.append(v);faces.update(v.link_faces)
   for e in v.link_edges:
    w=e.other_vert(v)
    if not w.tag:todo.append(w)
  lo=[min(v.co[k] for v in verts) for k in range(3)];hi=[max(v.co[k] for v in verts) for k in range(3)]
  w,l,h=[z-a for a,z in zip(lo,hi)]
  small=(w<3.61 or h<2.36 or l<9.05 or w*l*h<316)
  if escort and lo[1]<-90 and hi[2]>13.89:small=True
  if small:
   for f in faces:
    if f.material_index in copies:
     f.material_index=29 if escort and lo[2]>14.1 and 15<w<17 and 36<l<39 else copies[f.material_index]
 if escort:
  for v in bm.verts:
   y=v.co.y
   if y<-72:
    t=max(0,min(1,(-y-72)/54));t=t*t*(3-2*t)
    v.co.z*=1-.213*t
    v.co.x*=1-.092*t
    v.co.y+=t*(3.68+max(0,abs(v.co.x)-17)*.228)
 if cargo:
  for v in bm.verts:
   t=min(1,max(0,(-v.co.y-77)/19));v.co.z*=1-.114*t
 bm.transform(ax);bm.normal_update();bm.to_mesh(ob.data);bm.free();ob.data.update()
 # Break up large fields with localized dry paint variation. Keep service markings readable.
 nd=g.nodes;ln=g.links.new
 ramp=next(n for n in nd if n.bl_idname=='ShaderNodeValToRGB')
 for el in list(ramp.color_ramp.elements):
  x=el.position*270-145
  if el.color[3]<.1:continue
  isred=el.color[1]<.08
  if escort and x<-85:
   if i in (1,4,10,12):el.color=(.226,.246,.259,.83) if not isred else (.116,.132,.143,.76)
   elif isred and x<-106:el.color=(.33,.346,.345,.91)
   elif isred:el.color=(.177,.209,.215,.94)
  if escort and x>19 and i in (3,11,13) and x<48:el.color=(.077,.086,.105,.54)
  if cargo and x>0:
   el.color=(.255,.24,.219,.78) if not isred else (.137,.157,.166,.73)
  if strike:
   if x<-20:el.color=(.134,.15,.163,.74)
   if isred and i%2==0 and x>23:el.color=(.166,.17,.18,.93)
  if i>=19 and x<0:el.color=(.13,.16,.175,.66)
 paint=next(n for n in nd if n.bl_idname=='ShaderNodeMixRGB')
 paint.inputs[0].default_value=.315
 out=next(n for n in nd if n.bl_idname=='NodeGroupOutput')
 diffuse=nd.new('ShaderNodeMixRGB');diffuse.blend_type='MULTIPLY';diffuse.inputs[0].default_value=.22
 tx=nd.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=.63;tx.inputs['Detail'].default_value=4.6
 uv=next(n for n in nd if n.bl_idname=='ShaderNodeTexCoord')
 ln(uv.outputs['Object'],tx.inputs[0]);ln(tx.outputs[0],diffuse.inputs[2]);ln(paint.outputs[0],diffuse.inputs[1]);ln(diffuse.outputs[0],out.inputs[0])
for ci in range(1,21):dock_mask(ci)

def yard_finish():
 for i in (8,9,17,18):
  p=Fold(i);B=p.spine;P=p.panel
  for d in (-1,1):
   # Cross the open tank recess with a load-bearing sill.
   for sg in (-1,1):
    z=sg*11.6
    B([(y,d*x,z,w,h) for y,x,w,h in [(-87,42.37,2.36,1.61),(-76,44.76,2.72,2.12),(-51,45.16,2.55,2.03),(-37,46.72,2.37,2.62),(27,46.68,2.37,2.5),(43,43.42,2.62,1.95),(58,36.17,2.22,1.24)]],25,.51,21)
    for y1,y2,mat in [(-37.82,-20.36,30),(-19.92,6.86,29),(7.3,23.86,30),(24.18,33.74,32)]:
     B([(v,d*49.08,z,.53,1.39) for v in [y1,y1+.6,y2-.67,y2]],mat if mat!=30 else 29,.54,8)
     for v in [y1+1.13,y2-1.13]:
      P(d*49.6,v,z-.78,.14,.32,1.56,9,.103,.058)
    for t in (-30.3,-27.6,-24.9):
     B([(v,d*49.62,z,.132,1.38) for v in (t,t+1.74)],32,.38)
   # Soft return between the stern housing and the bay frame.
   B([(-115,d*39.41,0,1.03,7.13),(-107,d*42.8,0,2.03,9.9),(-99,d*44.06,0,2.09,10.64),(-86,d*44.11,0,1.54,11.75)],25,.64,21)
   for v in [-106,-103.4,-100.8]:
    P(d*45.69,v,-6.9,.64,.68,13.8,21 if v!=-103.4 else 3,.34,.18)
  p.finish()
 for i in (5,6,7,14,15,16):
  p=Fold(i);P=p.panel
  end=(27,36,52)[(i-5)%9];z=(-3,12,6)[(i-5)%9]
  for d in (-1,1):
   # Outboard wing identifiers follow the slope and sweep of each variant.
   def local(u,t,h):
    s0=(t+51)/24;ht=(1-s0)*(z*.73+6.08)+s0*11.13
    return (d*((1-s0)*(end-9)+s0*22)+u,t,ht+h)
   for j,(v,sz,mat) in enumerate([(-29.37,.71,32),(-27.94,.53,17),(-48.78,1.17,33)]):
    P(0,v,-.127,3.12,sz,.31,mat,.163,.052,axis=local)
  p.finish()
yard_finish()
s['修订说明']='保留 CR 母舰与原编队。护卫舰采用横贯式尾舱。作业件与编号避开大面积识别色，补给舰使用跨舱侧梁。'
# end CV


picks=[4,7,6]
ATTACK_W=(5,6,7,14,15,16)
ESCORT_W=(1,2,3,4,10,11,12,13)
class Plating(Fold):
 def __init__(self,i):
  super().__init__(i);self.zone=0
 def trim(self,i):
  bm=self.bm;bm.transform(self.ax.inverted())
  old=[v for v in bm.verts if 0 in v[self.layer]]
  assert old
  bmesh.ops.delete(bm,geom=old,context='VERTS')
  if i in ATTACK_W:
   # Discard the parallel tips and taper the old shoulder ends under the new skin.
   cut=14.
   bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00002,plane_co=(0,cut,0),plane_no=(0,1,0),clear_outer=True)
   for v in bm.verts:
    if v.co.y>-3.0:
     u=(v.co.y+3)/17
     v.co.x*=1-.177*u*u;v.co.z*=1-.267*u*u
  elif i in (3,12):
   # Remove the old pair of ridges that extend outside the deck and the fork at the bow.
   for v in bm.verts:v.tag=False
   discard=[]
   for v in bm.verts:
    if v.tag:continue
    todo=[v];vv=[]
    while todo:
     k=todo.pop()
     if k.tag:continue
     vv.append(k);k.tag=True
     for e in k.link_edges:
      u=e.other_vert(k)
      if not u.tag:todo.append(u)
    ya=min(k.co.y for k in vv);yb=max(k.co.y for k in vv)
    if (yb>106 and ya>-14) or (-6.01<ya<-5.99 and 38.99<yb<39.01 and min(k.co.z for k in vv)>8.8):discard.extend(vv)
   print('relief trim',i,len(discard),flush=True)
   bmesh.ops.delete(bm,geom=discard,context='VERTS')
  bm.transform(self.ax)
 def prow(self,stations,mm):
  # Clockwise sections in XZ with a flat continuous top, recessed waist and broken lower chine.
  rows=[]
  for y,w,h,l in stations:
   t=h-l
   half=[(.57*w,h),(.61*w,h-.013*t),(.926*w,h-.23*t),(.978*w,h-.29*t),(w,h-.33*t),(w,h-.43*t),(.95*w,h-.46*t),(.943*w,h-.58*t),(.981*w,h-.61*t),(.957*w,h-.696*t),(.681*w,l+.062*t),(.573*w,l)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[::-1]])
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for j in range(24):
     l=(j+1)%24
     col=mm[min(j,22-j)] if j!=23 else mm[-1]
     if k==len(rows)-1:col=21
     self.face([last[j],last[l],vs[l],vs[j]],col)
   else:self.face(vs[::-1],25)
   last=vs
  self.face(last,25)
 def tier(self,rows,mat,bezel=0):
  rr=[]
  for z,y0,y1,w0,w1,d in rows:
   side=[(w0-d,y0),(w0,y0+d),(w0,y0+(y1-y0)*.36),(w1,y1-d),(w1-d,y1)]
   rr.append([(x,y,z) for x,y in side]+[(-x,y,z) for x,y in side[::-1]])
  self.shell(rr,mat,bezel)
def wedge(i):
 p=Plating(i);p.trim(i);P=p.panel;B=p.spine
 v=(i-5)%9;wt=[26.84,28.8,21.17][v]
 tip=[67.,65.5,66.1][v]+(.51 if i>10 else 0)
 def top(y):return 16.46-.199*y
 def lo(y):return -11.07+.124*y
 w1=wt*.852;w2=wt*.587;nw=[6.86,8.11,5.8][v]
 seq=[(-17,9.1,11.7,-5.76),(-9,16.7,13.04,-7.5),(-1,wt*.846,14.68,-8.42),(8,wt,top(8),lo(8)),(13.72,wt*.978,top(13.72),lo(13.72)),(26,w1,top(26),lo(26)),(46,w2,top(46),lo(46)),(tip-3.5,nw+1.33,top(tip-3.5),lo(tip-3.5)),(tip-.47,nw,top(tip-.47),lo(tip-.47)),(tip,nw-.39,top(tip)-.27,lo(tip)+.28)]
 p.prow(seq,[0,13,0,25,8,9,34,9,25,13,8,9,24])
 # Sloped upper insets and a forward recessed dark lip.
 def roof(u,t,z):return(u,t,top(t)+z)
 P(0,tip-.05,.31,nw*.664,.34,1.15,34,.22,.108,8)
 P(0,tip+.25,.69,nw*.478,.12,.38,6,.09,.044)
 p.lid([(-4.1,14.8),(4.1,14.8),(5.87,20.3),(3.21,46.3),(2.21,49),(-2.21,49),(-3.21,46.3),(-5.87,20.3)],lambda x,y:top(y)-.28,.595,25,9,.12)
 p.lid([(-3.67,16.6),(3.67,16.6),(5.07,20.56),(2.57,45.8),(1.86,47.5),(-1.86,47.5),(-2.57,45.8),(-5.07,20.56)],lambda x,y:top(y)+.28,.43,30,21,.112)
 for d in [-1,1]:
  # Armoured cheek seams change direction at the deck fold.
  def pt(y,k):return(d*(wt*(.852-(y-26)*.01325)*k),y,top(y))
  for a,e in [(13.75,24.93),(25.31,36.41),(36.76,45.55)]:
   poly=[pt(a,.41)[:2],pt(a,.55)[:2],pt(e,.55)[:2],pt(e,.41)[:2]]
   p.lid(poly,lambda x,y:top(y)-.07,.245,13 if a<20 else 24,9,.057)
   for j in (a+.86,e-.86):
    u=pt(j,.48)[0];P(u,j,.142,.33,.37,.138,41,.1,.04,axis=roof)
  for a,b1 in [(14,19.71),(20.06,25.24)]:
   B([(q,d*((wt*.978)+(w1-wt*.978)*(q-13.72)/12.28)*.952,top(q)-(top(q)-lo(q))*.53,.39,.55) for q in (a,b1)],27,.36,9)
  for j in range(4):
   y=51.33+j*1.66;P(d*1.99,y,-.05,.92,.514,.179,9 if j!=1 else 3,.17,.05,axis=roof)
 # One stepped spine returns into the deck behind the prow.
 p.tier([(8.54,-26,16,8.32,6.11,2.2),(12.93,-21,15.22,10.24,7.99,2.34),(15.7,-15,13.4,9.41,7.24,2.26),(16.1,-14,12.8,8.99,6.97,2.16)],25,8)
 p.tier([(15.93,-13.4,12.1,8.43,6.82,1.96),(16.32,-12.89,11.71,8.22,6.72,1.92),(18.49,-8.1,7.81,6.41,5.91,1.72),(18.86,-7.61,7.19,6.17,5.66,1.43)],24,0)
 P(0,-.4,18.72,4.34,5.33,.49,9,1.48,.11,21)
 P(0,-.4,19.15,3.77,4.78,.25,0,1.12,.07)
 P(0,-3.2,19.37,3.58,.54,.075,32,.13,.025)
 p.finish()
def shellhouse(i):
 p=Plating(i);p.trim(i);P=p.panel;B=p.spine
 # Enclosed sculpted dorsal silhouette. Offsets compensate the older CV shoulders.
 y=17.3 if i in (2,11) else 14.7
 scale=[1,.94,.91,1.025][(i-1)%4]
 def tier(rows,m,e):p.tier([(z,y+t,y+u,w*scale,v*scale,d) for z,t,u,w,v,d in rows],m,e)
 tier([(7.4,-21,24,12.38,10.78,3.61),(10.96,-20.8,23,15.44,11.8,3.45),(12.34,-19.62,22.7,15.43,11.64,3.42),(13.05,-18.92,22.12,14.87,11.21,3.21)],25,8)
 tier([(12.91,-18,21.16,13.83,10.42,2.83),(13.21,-17.6,21.03,13.72,10.23,2.78),(14.66,-17.19,20.71,13.72,10.23,2.72),(14.96,-17,20.57,13.5,10.08,2.64)],34,21)
 tier([(14.64,-18.44,20.49,14.07,10.91,3.06),(15.54,-18.46,21.76,14.86,11.53,3.26),(17.71,-18.22,21.43,14.76,11.42,3.21),(21.93,-15.51,14.8,11.61,9.82,3.25),(22.37,-14.76,14.43,11.13,9.33,2.97)],24,0)
 tier([(22.26,-14.3,13.81,10.76,8.82,2.76),(22.57,-13.92,13.44,10.49,8.51,2.48),(22.85,-13.74,13.11,10.36,8.43,2.45),(23.24,-13.11,12.48,9.97,8.09,2.21)],9,25)
 tier([(23.14,-12.98,12.22,9.79,7.94,2.13),(23.49,-12.52,11.76,9.43,7.61,2.03),(24.74,-10.73,8.34,8.12,6.63,1.88),(24.97,-10.34,8.02,7.82,6.38,1.87)],24,8)
 # One recessed transverse band and offset ceramic inlays.
 P(0,y+21.42,15.53,7.8*scale,.54,1.98,34,.49,.126,21)
 P(0,y+21.97,16.02,6.68*scale,.16,.87,27,.118,.056)
 for d in (-1,1):
  P(d*4.61*scale,y+22.12,16.21,1.82*scale,.097,.36,6,.076,.022)
  P(d*10.6*scale,y+12,12.98,.362,2.64,1.64,19,.24,.14,8)
  P(d*12.92*scale,y-5.4,13.03,.84,5.47,1.62,3,.39,.14,21)
 P(0,y-6.24,24.91,6.49*scale,.99,.141,32,.29,.043)
 P(0,y-4.57,24.91,6.32*scale,.34,.141,17,.17,.042)
 P(0,y+1.89,24.89,4.26*scale,3.46,.35,9,.92,.103,21)
 P(0,y+1.89,25.18,3.81*scale,3.03,.24,0,.73,.076)
 p.finish()
for wi in ATTACK_W:wedge(wi)
for wi in ESCORT_W:shellhouse(wi)
s['修订说明']='三体舰队 · 攻击舰一体舰艏与护卫舰封闭式舰背外罩。保留母舰、补给舰、预警舰。'
# end CW

picks=[12,8,3]
def clear_last_fork(wi):
 p=Plating(wi);bm=p.bm;bm.transform(p.ax.inverted())
 if True:
   # Remove the old pair of ridges that extend outside the deck and the fork at the bow.
   for v in bm.verts:v.tag=False
   discard=[]
   for v in bm.verts:
    if v.tag:continue
    todo=[v];vv=[]
    while todo:
     k=todo.pop()
     if k.tag:continue
     vv.append(k);k.tag=True
     for e in k.link_edges:
      u=e.other_vert(k)
      if not u.tag:todo.append(u)
    ya=min(k.co.y for k in vv);yb=max(k.co.y for k in vv)
    if (yb>106 and ya>-14) or (-6.01<ya<-5.99 and 38.99<yb<39.01 and min(k.co.z for k in vv)>8.1 and len(vv)==16):discard.extend(vv)
   print('relief trim',wi,len(discard),flush=True)
   bmesh.ops.delete(bm,geom=discard,context='VERTS')
 bm.transform(p.ax);p.finish()
for wi in [3,11]:clear_last_fork(wi)

def swept_plates(i):
 p=Plating(i);P=p.panel;v=(i-5)%9;wt=[26.84,28.8,21.17][v];tip=[67.,65.5,66.1][v]+(.51 if i>10 else 0)
 rows=[(8,wt),(13.72,wt*.978),(26,wt*.852),(46,wt*.587),(tip-3.5,[6.86,8.11,5.8][v]+1.33)]
 def width(t):
  for (a,x),(b,w) in zip(rows,rows[1:]):
   if t<=b:return x+(w-x)*(t-a)/(b-a)
  return rows[-1][1]
 for d in (-1,1):
  # Use the varying section width of the bow for fitted plate returns.
  def seat(f,t,h):
   w=width(t);top=16.46-.199*t;deep=top+11.07-.124*t
   return (d*(w*(.61+.316*f)+h*.56),t,top-(.013+.217*f)*deep+h*.84)
  def patch(t0,t1,l,r,h,depth,mat):
   # All layers follow the four local folds. No screen-space projection.
   yy=[t0,t0+.154]+[z for z in (13.72,26,46) if t0+.2<z<t1-.2]+[t1-.154,t1]
   rs=[]
   for j,t in enumerate(yy):
    f=.043 if j in (0,len(yy)-1) else 0
    row=[seat(u,t,g) for u,g in [(l+f,h),(r-f,h),(r-f,h+depth*.64),(r-f-.021,h+depth),(l+f+.021,h+depth),(l+f,h+depth*.64)]]
    rs.append(row[::-1] if d==1 else row)
   p.shell(rs,mat,9)
  for j,(a,b0) in enumerate([(10.91,18.85),(19.17,27.4),(27.65,37.1),(37.38,49.52),(49.83,58.72)]):
   patch(a,b0,.05,.957,-.166,.28,24 if j in (1,3) else 13)
   patch(a+.34,b0-.43,.118,.166,.098,.045,25)
   if j in (0,3):
    patch(a+1.38,b0-1.56,.28,.792,.08,.149,41)
    patch(a+1.82,b0-2.05,.341,.729,.203,.127,0)
    for k in (0,1):patch(a+2.21+k*.69,a+2.63+k*.69,.39,.691,.316,.087,9 if k else 3)
   if j==4:patch(a+.92,a+1.58,.36,.848,.074,.114,17)
   for yy in (a+.52,b0-.96):patch(yy,yy+.36,.72,.843,.071,.106,9)
  # Step around the smooth shoulder of the earlier airframe and return into the body.
  p.spine([(y,d*x,z,w,h) for y,x,z,w,h in [(-11.8,wt*.6,4.61,3.6,2.1),(-4,wt*.75,5.71,5.31,4.68),(5.5,wt*.842,5.34,wt*.183,5.67),(10.35,wt*.851,4.92,wt*.183,5.23),(17.3,wt*.772,4.54,wt*.142,3.26)]],25,.68,8)
  # Metallic edge caps are separated by narrow dark insets.
  for j,(a,b0) in enumerate([(28,32.67),(33.19,40.71),(41.26,45.14),(46.83,54.26)]):
   p.spine([(t,d*width(t)*.948,2.14-.035*t,.413,.513) for t in (a,a+.43,b0-.42,b0)],21 if j==1 else 9,.54,8)
 # Small three-part crest on the central access cover.
 for m in range(3):
  th=m*tau/3
  row=[]
  for u,v0 in [(-.182,.176),(0,.535),(.182,.176),(.062,.176),(0,.296),(-.062,.176)]:
   x=(u*cos(th)-v0*sin(th))*6.92;y=36.39+(u*sin(th)+v0*cos(th))*6.92
   row.append(p.vertex((x,y,16.46-.199*y+.748)))
  p.face(row[::-1],9)
 P(0,36.39,-.037,.38,.38,.12,32,.29,.036,axis=lambda x,y,h:(x,y,16.46-.199*y+.717+h))
 p.finish()
for wi in ATTACK_W:swept_plates(wi)

def housing_finish(i):
 p=Plating(i);B=p.spine;P=p.panel
 y=17.3 if i in (2,11) else 14.7
 w=[1,.94,.91,1.025][(i-1)%4]
 # Connect the upper and lower courses, interrupted by sloping inlays.
 p.tier([(12.48,y-18.86,y+21.8,14.53*w,10.98*w,3.01),(12.97,y-18.49,y+21.67,14.48*w,10.93*w,3.01),(13.76,y-18.22,y+21.45,14.37*w,10.81*w,2.99),(13.99,y-18.1,y+21.34,14.13*w,10.62*w,2.89)],8,21)
 for d in (-1,1):
  # A single cranked saddle on each side folds over the deck seam.
  B([(y+t,d*w*x,z,ww,h) for t,x,z,ww,h in [(-22.1,10.37,10.62,2.87,1.44),(-14.92,14.37,11.74,3.35,3.76),(-9.8,14.78,12.51,3.26,4.17),(1.92,14.13,12.21,3.12,4.01),(10.72,12.76,11.4,2.44,2.47),(17.31,11.19,10.42,1.87,1.13)]],25,.64,13)
  # Split the side cheek on its own raked plane.
  def cheek(u,t,h):
   return (d*((14.71-3.07*t-.141*(u+4))*w+.77*h),y+u,17.62+4.39*t+h*.62)
  def tile(a,b0,top,bt,offset,h,slot):
   ls=[]
   for j,t in enumerate([bt,bt+.037,top-.037,top]):
    k=.24 if j in (0,3) else 0
    r=[cheek(v,t,f) for v,f in [(a+k,offset),(a+k,offset+h),(b0-k,offset+h),(b0-k,offset)]]
    ls.append(r if d>0 else r[::-1])
   p.shell(ls,slot,8)
  tile(-9,11.61,.92,.035,-.094,.371,9)
  tile(-8.47,-3.5,.835,.136,.258,.221,0)
  tile(-3.17,10.96,.835,.14,.246,.246,24)
  tile(-1.84,7.82,.665,.276,.471,.144,34)
  for j in range(7):tile(-1.31+j*1.222,-.57+j*1.222,.641,.301,.59,.13,21 if j not in (0,6) else 3)
  for tt in [8.47,9.34]:tile(tt,tt+.49,.68,.291,.461,.171,17 if tt<9 else 32)
  # Thin bright returns stop short of the corners.
  def mask(u,v,h):
   return (u,y+21.32-v*6.48+h*.6,17.68+v*4.21+h*.84)
  P(d*3.82,y*0+.485,-.052,2.93*w,.273,.167,25,.146,.051,8,axis=mask)
  P(d*3.68,.478,.097,2.24*w,.126,.088,41,.084,.025,axis=mask)
  for j in range(3):P(d*(2.4+1.27*j),.48,.169,.423,.068,.042,21 if j!=1 else 3,.04,.012,axis=mask)
  # Side running lights in segmented sills
  for j in range(3):
   yy=y-8.63+3.36*j;xx=d*(w*(14.78-(yy-y+9.8)*.056)+3.19)
   P(xx,yy,11.92,.24,1.41,1.37,9,.194,.079,8)
   P(xx+d*.237,yy,12.29,.077,.87,.411,28 if j==1 else 21,.061,.023)
  P(d*5.52*w,y+.91,24.82,.48,3.17,.24,34,.22,.043)
  for dt in [-1.41,2.82]:P(d*5.52*w,y+dt,25.01,.34,.58,.216,21,.14,.057)
 P(0,y+1.89,25.37,3.01,2.16,.253,24,.49,.074,21)
 for k in [-1,1]:P(k*1.94,y+1.89,25.56,.22,1.32,.116,9,.15,.04)
 p.finish()
for wi in ESCORT_W:housing_finish(wi)
# end CX

picks=[4,7,6]
def finish_casing(i):
 p=Plating(i);B=p.spine;P=p.panel
 if i in ESCORT_W:
  center=17.3 if i in (2,11) else 14.7
  scale=[1,.94,.91,1.025][(i-1)%4]
  for d in [-1,1]:
   # The outboard shell intersects the deck along the full length of the skirt.
   B([(center+t,d*x*scale,z,w,h) for t,x,z,w,h in [(-25,10.6,9,3.86,1.02),(-20,12.46,10.16,4.49,1.87),(-12,13.21,10.27,4.83,2.18),(-6,13.36,10.1,4.76,2.23),(5,12.54,9.51,4.38,2.36),(13.71,11.43,9.36,4.19,2.03),(18.61,10.35,9.34,3.38,1.54),(22.17,8.7,9.1,2.28,.78)]],8,.64,25)
   # Visually key the sloping edge to the cladding.
   B([(center+t,d*x*scale,z,w,h) for t,x,z,w,h in [(-13.8,15.11,11.22,2.74,.52),(-8.52,15.19,11.31,3.25,.67),(3.41,14.21,11.08,2.98,.78),(9.24,13.62,10.94,2.16,.57),(16.4,12.41,10.56,1.31,.39)]],25,.42,9)
   for j in [0,1,2]:
    x=d*(15.12*scale+3.11-.27*j)
    P(x,center-8+j*3.27,10.37,.38,.53,1.37,21 if j==1 else 24,.24,.119)
   # Irregular maintenance recess on the rear facet
   def rear(u,v,h):return (-u,center-18.2+v*.645-h,17.91+v+h*.62)
   P(d*5.22,1.81,-.03,3.08,1.11,.37,9,.46,.09,0,axis=rear)
   P(d*5.22,1.81,.298,2.69,.84,.173,24,.31,.046,axis=rear)
  # Wrist of the deck cover is panelled in the same ivory as the hull.
  def front(u,t,h):return (u,center+21.34-t*6.57+h*.62,17.69+t*4.18+h*.8)
  P(0,.51,.09,.79,.322,.13,9,.139,.052,axis=front)
  P(0,.52,.21,.39,.159,.051,32,.07,.017,axis=front)
 else:
  # Continuous raked transition from the dorsal cover to the unbroken wedge.
  def slope(x,t):return 18.34-.326*(t-8)
  def ramp(x,t,h):return (x,t,slope(x,t)+h)
  p.lid([(-7.4,5.83),(7.4,5.83),(9.22,10.08),(7.62,15.93),(5.25,19.73),(-5.25,19.73),(-7.62,15.93),(-9.22,10.08)],lambda x,y:slope(x,y)-1.85,1.94,25,9,.164)
  p.lid([(-5.78,7.28),(5.78,7.28),(6.45,11.24),(5.39,15.71),(3.85,17.76),(-3.85,17.76),(-5.39,15.71),(-6.45,11.24)],lambda x,y:slope(x,y)+.033,.335,0,21,.081)
  P(0,11.9,.31,3.51,2.41,.197,9,.71,.062,axis=ramp)
  for n in range(4):P(0,10.34+n*1.036,.473,2.74,.27,.133,21 if n!=2 else 3,.16,.037,axis=ramp)
  for d in (-1,1):
   P(d*4.58,11.65,.325,.316,2.52,.184,34,.17,.043,axis=ramp)
   for u in [-1,1]:P(d*4.58,11.65+u*1.76,.486,.24,.27,.126,21,.118,.029,axis=ramp)
  # Chamfered inserts at both roots, fitted to the external fold.
  wt=[26.84,28.8,21.17][(i-5)%9]
  for d in (-1,1):
   B([(t,d*x*wt,z,w,h) for t,x,z,w,h in [(-11,.65,6.15,3.72,.67),(-4,.755,8.01,4.62,2.02),(4.51,.797,9.58,4.38,1.87),(8,.797,9.31,3.95,1.47),(13,.791,8.62,2.84,.69)]],8,.63,25)
   for j in range(3):
    P(d*wt*.794,2.92+j*1.3,11.21,2.07,.37,.51,25 if j!=0 else 3,.25,.11)
 p.finish()
 # Restrict wide silver peaks, retain the original ID livery.
 for slot in (0,13,24,8,21):
  ob=vessels[i];mt=ob.data.materials[slot].copy();ob.data.materials[slot]=mt;nt=mt.node_tree;ln=nt.links.new
  q=bs(mt);q['Specular IOR Level'].default_value=.224
  r=q['Roughness']
  if r.is_linked:
   a=nt.nodes.new('ShaderNodeMapRange');a.inputs[1].default_value=.21;a.inputs[2].default_value=.79;a.inputs[3].default_value=.397 if slot!=21 else .35;a.inputs[4].default_value=.547
   ln(r.links[0].from_socket,a.inputs[0]);ln(a.outputs[0],r)
  else:r.default_value=.456
  for node in nt.nodes:
   if node.bl_idname=='ShaderNodeBump':node.inputs['Strength'].default_value*=.56
  ramp=nt.nodes.new('ShaderNodeMixRGB');ramp.inputs[0].default_value=.122 if slot!=13 else .228;ramp.inputs[2].default_value=(.12,.141,.154,1)
  base=q['Base Color']
  if base.is_linked:ln(base.links[0].from_socket,ramp.inputs[1])
  else:ramp.inputs[1].default_value=base.default_value
  ln(ramp.outputs[0],base)
for wi in ATTACK_W+ESCORT_W:finish_casing(wi)
s['美术说明']='三体舰队 · 整体楔形舰艏、带斜面嵌板的封闭舰背外罩。原有舰号、编队和摄影机保持不变。'
# end CY


picks=[4,7,6]
def seated_caps(i):
 p=Plating(i);bm=p.bm;B=p.spine;P=p.panel
 if i in ATTACK_W:
  inv=p.ax.inverted()
  # Lower the two bottom edge loops of the cover into the actual plane of the deck.
  rim=0;depth=[]
  for v in bm.verts:
   co=inv@v.co
   if abs(co.x)>9.24 or not 5.819<co.y<19.74:continue
   val=co.z-(18.34-.326*(co.y-8))
   if min(abs(val+1.85),abs(val+1.686))<.00025:
    a=val<-1.76
    seat=16.46-.199*co.y
    co.z=seat-(.57 if a else .31)
    v.co=p.ax@co;rim+=1;depth.append(seat-co.z)
  print('Seat check',i+1,rim,round(min(depth),3),flush=True)
  assert rim==16
  # Follow both creases into a wider collar. Its edges run underneath the raised detail.
  for d in [-1,1]:
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(4.63,7.13,14.46,1.39,.77),(7.14,7.09,15.81,2.24,1.87),(10.26,7.28,15.23,2.76,1.84),(15.95,6.86,13.88,2.33,1.57),(20.35,5.54,12.36,1.39,.64)]],25,.62,24)
  if i in (5,14):
   for d in (-1,1):
    B([(t,d*x,z,w,h) for t,x,z,w,h in [(-45,32.61,-.3,2.38,1.81),(-36,30.96,1.01,3.42,2.29),(-25,28.62,1.82,4.16,2.63),(-12,26.74,2.19,3.37,2.84),(3.55,24.67,1.72,2.66,2.57),(7.98,23.77,1,1.87,1.77)]],25,.68,9)
    for a1,a2 in [(-32,-22.4),(-21.7,-11.8)]:
     B([(t,d*(29.37-(t+28)*.154),4.39+.043*(t+25),1.93,.43) for t in (a1,a1+.31,a2-.31,a2)],9,.48,8)
     for k in range(3):
      t=a1+2.3+2.1*k
      P(d*(29.37-(t+28)*.154),t,4.69+.043*(t+25),1.36,.51,.311,0 if k!=0 else 3,.21,.076)
 else:
  # Keep the original silhouette at the base. Flatten and rake just the upper canopy.
  inv=p.ax.inverted();layer=p.layer
  for v in bm.verts:
   if 0 not in v[layer]:continue
   co=inv@v.co;fac=max(0,min(1,(co.z-10.35)/4.))
   co.z-=.78*fac+.123*max(0,co.z-15.)
   co.y+=max(0,co.z-14)*.126
   v.co=p.ax@co
  # The small side returns fill the reveal under the cap without covering the inset band.
  center=17.3 if i in (2,11) else 14.7
  w=[1,.94,.91,1.025][(i-1)%4]
  for d in (-1,1):
   B([(center+t,d*x*w,z,wx,h) for t,x,z,wx,h in [(-17,11.74,12.3,1.94,.82),(-14,13.98,13.26,1.66,.89),(-6.15,14,13.31,1.72,.97),(5.31,12.37,13.37,1.71,.81),(13.43,11.02,13.33,1.41,.73),(17.97,9.4,12.92,.83,.48)]],25,.53,8)
 p.finish()
for wi in ATTACK_W+ESCORT_W:seated_caps(wi)
s['修订说明']='三体舰队 · CZ · 连续楔形舰艏与低矮舰背外罩，保留原有色带与三角标识。'
# end CZ


picks=[6,8,16]
D_SQUAD=(5,6,7,14,15,16)
class Delta(Fold):
 def __init__(self,i):
  assert i in D_SQUAD
  super().__init__(i)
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
 def hullring(self,t):
  w,z,bt=self.section(t);v=self.up*min(1.,max(0.,(-t-7)/39))
  half=[self.pt(f,t) for f in (0,.39,.64,.902,.976,1)]
  for f,k in [(.997,.21+v),(.957,-.15+v),(.932,-1.32+v),(.966,-1.91+v),(.927,-3.21+v),(.631,bt+1.7),(.393,bt),(0,bt-.47)]:
   half.append((w*f,self.along(f,t),k))
  return half+[(-x,y,h) for x,y,h in half[-2:0:-1]]
 def cut(self):
  # The CZ forward shell is in its own deform group. Discard the old aft mesh islands.
  bm=self.bm;ax=self.ax.inverted()
  vdrop=[v for v in bm.verts if 0 not in v[self.layer]]
  assert len(vdrop)>2000
  bmesh.ops.delete(bm,geom=vdrop,context='VERTS')
  for v in bm.verts:v.tag=False
  trash=[]
  for v in bm.verts:
   if v.tag:continue
   vv=[];todo=[v]
   while todo:
    u=todo.pop()
    if u.tag:continue
    u.tag=True;vv.append(u)
    todo.extend(e.other_vert(u) for e in u.link_edges)
   if max((ax@u.co).y for u in vv)<-10:trash.extend(vv)
  if trash:bmesh.ops.delete(bm,geom=trash,context='VERTS')
  self.zone=self.o.vertex_groups.new(name='尾段 · 后掠船壳').index
 def lightskin(self,color,energy,label):
  m=self.o.data.materials[4].copy();m.name='三体舰队 · %02d %s'%(self.i+1,label);q=bs(m)
  q['Emission Color'].default_value=(*color,1);q['Emission Strength'].default_value=energy
  q['Base Color'].default_value=(*color,1)
  self.o.data.materials.append(m);return len(self.o.data.materials)-1
 def body(self):
  cold=self.lightskin((.058,.325,.721),2.54,'尾缘内壁')
  hot=self.lightskin((.294,.696,1),4.71,'尾缘光带')
  def ring(pts):return [self.vertex(p) for p in pts]
  def join(near,far,ma):
   for j in range(26):
    k=min(j,25-j)
    self.face([near[j],near[(j+1)%26],far[(j+1)%26],far[j]],ma if isinstance(ma,int) else ma[k])
  first=last=ring(self.hullring(self.start))
  for t,w,z,bottom in self.stations[1:]:
   now=ring(self.hullring(t));join(last,now,21 if t==self.start+.61 else [24,8,13,0,8,25,9,34,21,9,24,25,9]);last=now
  self.face(last,9)
  # A continuous, swept, recessed light well between two broad chined skins.
  def outline(dep,fw,ht,crank=1.):
   half=[]
   for u,r in [(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]:
    half.append((self.w*u*fw,self.start+dep-crank*abs(u)*2.13,r*ht+.11))
   return half+[(-x,y,z) for x,y,z in half[-2:0:-1]]
  last=first
  for dep,fw,h,k,slot in [(-.07,.782,5.23,1,25),(-.38,.761,5.01,1,0),(-.36,.734,4.61,1,9),(.12,.708,4.34,1,21),(.53,.692,4.16,1,1),(2.31,.666,3.86,.9,25),(2.45,.648,3.68,.9,3),(4.79,.604,2.87,.72,9),(5.11,.59,2.72,.7,cold),(5.29,.571,2.18,.7,9),(6.6,.548,1.78,.64,cold)]:
   cur=ring(outline(dep,fw,h,k));join(cur,last,slot);last=cur
  self.face(last[::-1],hot)
  for d in (-1,1):
   for j,x in enumerate((.09,.41,.635)):
    self.spine([(self.start+dep,d*self.w*(x-.012*dep),.12,w,h) for dep,w,h in [(-x*2,.38,3.58),(.58,.69,3.91),(4.5,.51,3.09),(6.67,.29,2.21)]],25,.49,21)
   # Primary swept wing shields, separated by a dark return.
   for f0,f1 in ((.416,.626),(.656,.881)):
    for j,(a,c) in enumerate([(self.start+2.11,-55.34),(-54.92,-35.01),(-34.69,-14.22),(-13.87,-3.01)]):
     self.band(d,f0,f1,a,c,-.23,.57,24 if j!=1 else 13,9,-3.22)
   self.band(d,.681,.851,-51.6,-47.01,.28,.263,32,33,-3.22)
   self.band(d,.681,.851,-46.74,-45.72,.27,.27,17,25,-3.22)
   for t in [-63.42,-59.33,-55.23,-49.64,-45.57]:
    w,z,bt=self.section(t)
    self.panel(d*(w-.024),self.along(1,t),.52+self.up,.168,1.02,.496,28 if int(abs(t))%3 else 3,.14,.064)
  return self
for di in D_SQUAD:
 yard=Delta(di);yard.cut();yard.body();yard.finish()
s['修订说明']='三体舰队 · 攻击舰后掠尾段与内收光带。保留 CZ 舰首、编队位置及镜头。'
# end DA

picks=[108,15,17]
def serial(p,n,x0,y0,h,plane,idx):
 for j,ch in enumerate('%02d'%n):
  for c in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(ch)]:
   u,v,w,d=dict(a=(.21,.37,.38,.085),b=(.41,.19,.088,.31),c=(.41,-.19,.088,.31),d=(.21,-.37,.38,.085),e=(.01,-.19,.088,.31),f=(.01,.19,.088,.31),g=(.21,0,.38,.08))[c]
   if ch=='1':u=.21
   p.panel(x0+(u+j*.63-.526)*h,y0+v*h,0,w*h*.5,d*h*.5,.031,idx,.028,.009,axis=plane)

class DeltaPanel(Delta):
 def __init__(self,i):
  super().__init__(i)
  self.zone=self.o.vertex_groups['尾段 · 后掠船壳'].index
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  mt=mats[24].copy();mats.append(mt);mt.name='三体舰队 · %02d 尾壳%s'%(self.i+1,name)
  nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
  for k in ['Base Color','Roughness','Metallic','Normal']:
   for l in list(q[k].links):nt.links.remove(l)
  q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.295
  co=new('ShaderNodeTexCoord');scale=new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.83,.365,2.53)
  ln(co.outputs['Object'],scale.inputs[0]);noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.58;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.62
  ln(scale.outputs[0],noise.inputs[0])
  ramp=new('ShaderNodeValToRGB');ln(noise.outputs[0],ramp.inputs[0])
  for e,m,f in zip(ramp.color_ramp.elements,[.792,1.06],[.241,.74]):e.position=f;e.color=(*(z*m for z in c),1)
  ln(ramp.outputs[0],q['Base Color'])
  remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.26;remap.inputs[2].default_value=.73;remap.inputs[3].default_value=rough-.078;remap.inputs[4].default_value=rough+.103
  ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
  bevel=new('ShaderNodeBevel');bevel.samples=4;bevel.inputs['Radius'].default_value=.146*S;ln(bevel.outputs[0],q['Normal'])
  for n,x,y in [(co,-1440,910),(scale,-1220,910),(noise,-987,910),(ramp,-711,1050),(remap,-680,774),(bevel,-420,562)]:n.location=(x,y)
  return len(mats)-1
 def body(self):
  cold=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘内壁'))
  hot=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘光带'))
  def ring(pts):return [self.vertex(p) for p in pts]
  def join(near,far,ma):
   for j in range(26):
    k=min(j,25-j)
    self.face([near[j],near[(j+1)%26],far[(j+1)%26],far[j]],ma if isinstance(ma,int) else ma[k])
  first=last=ring(self.hullring(self.start))
  for t,w,z,bottom in self.stations[1:]:
   now=ring(self.hullring(t));join(last,now,21 if t==self.start+.61 else [self.titan,8,self.titan,0,8,25,9,34,21,9,24,25,9]);last=now
  self.face(last,9)
  # A continuous, swept, recessed light well between two broad chined skins.
  def outline(dep,fw,ht,crank=1.):
   half=[]
   for u,r in [(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]:
    half.append((self.w*u*fw,self.start+dep-crank*abs(u)*1.82,r*ht+.11))
   return half+[(-x,y,z) for x,y,z in half[-2:0:-1]]
  last=first
  for dep,fw,h,k,slot in [(-.07,.782,5.23,1,25),(-.38,.761,5.01,1,0),(-.36,.734,4.61,1,9),(.12,.708,4.34,1,21),(.53,.692,4.16,1,1),(2.31,.666,3.86,.9,25),(2.45,.648,3.68,.9,3),(3.08,.641,3.38,.85,21),(3.2,.634,3.29,.84,cold),(3.42,.626,3.14,.81,9),(5.75,.608,3.03,.77,34),(6.17,.583,2.86,.71,3),(6.38,.579,2.72,.7,cold),(6.57,.571,2.18,.7,9),(9.21,.539,1.69,.64,cold)]:
   cur=ring(outline(dep,fw,h,k));join(cur,last,slot);last=cur
  self.face(last[::-1],hot)
  # Recessed bay, more open toward its narrow ends.
  for d in (-1,1):
   for j,x in enumerate([.154,.491]):
    self.spine([(self.start+dep,d*self.w*(x-.005*dep),.12,w,h) for dep,w,h in [(-x*1.5,.17,3.46),(.73,.31,3.67),(6.3,.31,2.54),(9.42,.17,1.91)]],25,.49,self.lip)
   for row in (0,1):
    lo,hi=(.424,.633) if row==0 else (.649,.889)
    gap=.128
    if row==0:blocks=[(self.start+1.96,-58.31,24),(-58.15,-48.67,self.lip),(-48.53,-32.52,self.titan),(-32.37,-9.28,13)]
    else:blocks=[(self.start+2.11,-53.81,13),(-53.67,-49.64,self.ox),(-49.57,-47.91,self.porcelain),(-47.82,-44.74,self.ox),(-44.6,-25.74,self.titan),(-25.62,-11.32,24)]
    for k,(a,c,slot) in enumerate(blocks):
     self.band(d,lo,hi,a,c,-.27,.499,slot,9,-2.8)
     if c-a>8:
      for t in [a+.84,c-.96]:
       self.band(d,lo+.031,lo+.066,t,t+.33,.211,.141,9,3,-2.8)
   # Angled rectangular vents with machined inserts in the aft shoulders.
   side=(self.i+d)%3
   t=-42.53 if self.v!=1 else -41.48
   self.band(d,.695,.85,t,t+9.81,.049,.359,41,25,-2.8)
   for k in range(6):
    ty=t+.96+1.429*k
    self.band(d,.712,.83,ty,ty+.754,.324,.326,self.lip if k!=side else 3,9,-2.8)
   self.band(d,.447,.598,-28.93,-15.85,.116,.314,25,8,-2.8)
   self.band(d,.461,.586,-28.59,-16.33,.371,.271,0,9,-2.8)
   for k in (0,1):
    self.band(d,.481,.563,-27.7+k*1.43,-27+k*1.43,.601,.167,9,25,-2.8)
   # Edge-mounted recessed windows, fixed to the local side of the outer fold.
   for t0,t1 in [(-64.1,-55.31),(-53.76,-39.24),(-37.66,-27.38)]:
    def outer(t,delta,z):
     w,top,bt=self.section(t)
     vv=self.up*min(1.,max(0.,(-t-7)/39))
     return (self.along(1,t),d*(w+delta),vv+1.3+z)
    self.spine([(*outer(t,-.07,0),.41,.92) for t in [t0,t0+.43,t1-.42,t1]],9,.54,self.lip)
    for j in range(int((t1-t0-1)/2.25)):
     a=t0+.64+2.25*j
     self.spine([(*outer(t,.37,0),.1,.261) for t in (a,a+1.26)],28 if (j+self.i)%5 else 3,.5)
  self.deck()
 def deck(self):
  P=self.panel
  def surface(x,y,h):
   return (x,y,12.39+(y+45)*.053+h)
  # Wide transverse deck cap, dark seal and a debossed maintenance number.
  yc=-45.59+2.21*self.v
  P(0,yc,-.74,10.9,13.43,1.33,25,2.87,.18,self.lip,axis=surface)
  P(0,yc,.54,10.36,12.84,.263,34,2.55,.081,axis=surface)
  P(0,yc,.72,9.87,12.31,.513,self.titan,2.19,.104,9,axis=surface)
  P(0,yc-3.06,1.12,8.03,6.36,.36,self.porcelain,1.61,.114,self.lip,axis=surface)
  serial(self,self.i+1,0,yc-3.06,10.16,lambda x,y,h:surface(x,y,h+1.471),9)
  P(0,yc+5.61,1.11,8.02,1.24,.279,self.ox,.68,.081,axis=surface)
  P(0,yc+7.83,1.11,8.02,.44,.29,self.porcelain,.34,.084,axis=surface)
  for d in (-1,1):
   for t in [yc-8.87,yc+.422,yc+7.74]:
    P(d*9.04,t,1.156,.34,.91,.25,9,.21,.069,axis=surface)
   for j in range(2):
    a=yc+14.81+4.21*j
    P(d*5.87,a,-.42,4.64,1.49,.97,9,.51,.14,21,axis=surface)
    P(d*5.87,a,.48,3.96,.97,.182,0,.43,.057,axis=surface)
   self.band(d,.141,.37,self.start+1.77,yc-14.51,-.31,.78,self.titan,9)
   self.band(d,.211,.318,self.start+2.62,yc-15.37,.35,.283,34,8)
  self.finish()
for di in D_SQUAD:DeltaPanel(di).body()
# end DB

picks=[6,7,108]
class DeltaFinal(Delta):
 def __init__(self,i):
  super().__init__(i)
  self.zone=self.o.vertex_groups['尾段 · 后掠船壳'].index
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  slot=next(j for j,m in enumerate(mats) if m.name=='三体舰队 · %02d 尾壳%s'%(self.i+1,name))
  nt=mats[slot].node_tree;q=bs(mats[slot])
  ramp=q['Base Color'].links[0].from_node
  for e,m in zip(ramp.color_ramp.elements,[.936,1.013]):e.color=(*(z*m for z in c),1)
  roughness=q['Roughness'].links[0].from_node
  roughness.inputs[3].default_value=rough-.024;roughness.inputs[4].default_value=rough+.035
  ramp.inputs[0].links[0].from_node.inputs['Scale'].default_value=1.63
  q['Normal'].links[0].from_node.inputs['Radius'].default_value=.074*S
  return slot
 def body(self):
  cold=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘内壁'))
  hot=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘光带'))
  light=self.o.data.materials[hot];nt=light.node_tree
  bs(self.o.data.materials[cold])['Emission Strength'].default_value=.61
  tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-1250,550)
  factors=[]
  for j,axis,f in [(0,0,1/(self.w*.58)),(1,2,.46)]:
   dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.location=(-986,620-j*265)
   dot.inputs[1].default_value=Vector(self.ax.to_3x3().inverted()[axis])*f
   nt.links.new(tex.outputs['Object'],dot.inputs[0])
   sq=nt.nodes.new('ShaderNodeMath');sq.operation='MULTIPLY';sq.location=(-763,620-j*265)
   for i in range(2):nt.links.new(dot.outputs['Value'],sq.inputs[i])
   factors.append(sq)
  add=nt.nodes.new('ShaderNodeMath');add.operation='ADD';add.location=(-540,530)
  for i in range(2):nt.links.new(factors[i].outputs[0],add.inputs[i])
  grad=nt.nodes.new('ShaderNodeValToRGB');grad.location=(-345,590);nt.links.new(add.outputs[0],grad.inputs[0])
  cr=grad.color_ramp;cr.interpolation='EASE'
  cr.elements[0].color=(.81,1.,1.,1);cr.elements[1].color=(.001,.013,.039,1)
  cr.elements.new(.28).color=(.055,.286,.68,1);cr.elements.new(.69).color=(.008,.068,.23,1)
  nt.links.new(grad.outputs[0],bs(light)['Emission Color']);bs(light)['Emission Strength'].default_value=6.8
  bs(light)['Base Color'].default_value=(.01,.025,.06,1)
  def ring(pts):return [self.vertex(p) for p in pts]
  def join(near,far,ma):
   for j in range(26):
    k=min(j,25-j)
    self.face([near[j],near[(j+1)%26],far[(j+1)%26],far[j]],ma if isinstance(ma,int) else ma[k])
  first=last=ring(self.hullring(self.start))
  for t,w,z,bottom in self.stations[1:]:
   now=ring(self.hullring(t));join(last,now,21 if t==self.start+.61 else [self.titan,8,self.titan,0,8,25,9,34,21,9,24,25,9]);last=now
  self.face(last,9)
  # A continuous, swept, recessed light well between two broad chined skins.
  def outline(dep,fw,ht,crank=1.):
   half=[]
   for u,r in [(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]:
    half.append((self.w*u*fw,self.start+dep-crank*abs(u)*1.82,r*ht+.11))
   return half+[(-x,y,z) for x,y,z in half[-2:0:-1]]
  last=first
  for dep,fw,h,k,slot in [(-.07,.782,5.23,1,25),(-.38,.761,5.01,1,0),(-.36,.734,4.61,1,9),(.12,.708,4.34,1,21),(.53,.692,4.16,1,1),(2.31,.666,3.86,.9,25),(2.45,.648,3.68,.9,3),(3.08,.641,3.38,.85,21),(3.2,.634,3.29,.84,9),(3.42,.626,3.14,.81,9),(5.75,.608,3.03,.77,34),(6.17,.583,2.86,.71,3),(6.38,.579,2.72,.7,cold),(6.57,.571,2.18,.7,9),(9.21,.539,1.69,.64,cold)]:
   cur=ring(outline(dep,fw,h,k));join(cur,last,slot);last=cur
  self.face(last[::-1],hot)
  # Recessed bay, more open toward its narrow ends.
  for d in (-1,1):
   for row in (0,1):
    lo,hi=(.424,.633) if row==0 else (.649,.889)
    gap=.128
    if row==0:blocks=[(self.start+1.96,-58.31,24),(-58.15,-48.67,self.lip),(-48.53,-32.52,self.titan),(-32.37,-9.28,self.lip)]
    else:blocks=[(self.start+2.11,-53.81,self.lip),(-53.67,-49.64,self.ox),(-49.57,-47.91,self.porcelain),(-47.82,-44.74,self.ox),(-44.6,-25.74,self.titan),(-25.62,-11.32,24)]
    for k,(a,c,slot) in enumerate(blocks):
     self.band(d,lo,hi,a,c,-.27,.499,slot,9,-2.8)
     if c-a>8:
      for t in [a+.84,c-.96]:
       self.band(d,lo+.031,lo+.066,t,t+.33,.211,.141,9,3,-2.8)
   # Angled rectangular vents with machined inserts in the aft shoulders.
   side=(self.i+d)%3
   t=-42.53 if self.v!=1 else -41.48
   self.band(d,.695,.85,t,t+9.81,.049,.359,41,25,-2.8)
   for k in range(6):
    ty=t+.96+1.429*k
    self.band(d,.712,.83,ty,ty+.754,.324,.326,self.lip if k!=side else 3,9,-2.8)
   self.band(d,.447,.598,-28.93,-15.85,.116,.314,25,8,-2.8)
   self.band(d,.461,.586,-28.59,-16.33,.371,.271,0,9,-2.8)
   for k in (0,1):
    self.band(d,.481,.563,-27.7+k*1.43,-27+k*1.43,.601,.167,9,25,-2.8)
   # Edge-mounted recessed windows, fixed to the local side of the outer fold.
   for t0,t1 in [(-64.1,-55.31),(-53.76,-39.24),(-37.66,-27.38)]:
    def outer(t,delta,z):
     w,top,bt=self.section(t)
     vv=self.up*min(1.,max(0.,(-t-7)/39))
     return (self.along(1,t),d*(w+delta),vv+1.3+z)
    self.spine([(*outer(t,-.07,0),.41,.92) for t in [t0,t0+.43,t1-.42,t1]],9,.54,self.lip)
    for j in range(int((t1-t0-1)/2.25)):
     a=t0+.64+2.25*j
     self.spine([(*outer(t,.37,0),.1,.261) for t in (a,a+1.26)],28 if (j+self.i)%5 else 3,.5)
  self.deck()
 def deck(self):
  # Low-profile flush marking follows both planes of the dorsal skin.
  yc=-47.1+1.38*self.v
  for d in (-1,1):
   for t0,t1,m in [(self.start+1.42,yc-7.97,self.titan),(yc-7.81,yc+6.46,self.porcelain),(yc+6.57,yc+8.06,self.ox),(yc+8.14,yc+10.44,self.titan),(yc+10.58,-23.33,self.titan)]:
    self.band(d,.002,.315,t0,t1,-.18,.386,m,9)
   self.band(d,.32,.396,self.start+1.63,-23.48,-.184,.509,self.lip,9)
   for h0,h1 in [(self.start+2.54,yc-9.06),(yc-6.88,yc+2.48),(yc+5.2,-25.12)]:
    self.band(d,.34,.373,h0,h1,.305,.119,9,25)
   self.band(d,.046,.272,self.start+2.11,yc-8.85,.18,.15,25,9)
   for j in range(3):
    a=self.start+3.18+j*1.96
    self.band(d,.066,.254,a,a+1.18,.282,.164,self.titan,9,-.97)
   self.band(d,.05,.267,yc+12.33,-25.11,.189,.186,9,25)
   self.band(d,.064,.25,yc+12.92,-25.64,.329,.173,self.lip,9)
  def facepoint(x,y,h):
   return self.pt(x/self.section(y)[0],y,.197+h)
  serial(self,self.i+1,0,yc-.53,9.8,facepoint,9)
  self.finish()
for di in D_SQUAD:DeltaFinal(di).body()
# end DC


picks=[5,11,13]
E_CHOICES=(1,4,10,12)
class Breakwater(Fold):
 def __init__(self,i):
  assert i in E_CHOICES
  super().__init__(i)
  self.i=i;self.n=i+1;self.v=E_CHOICES.index(i)
  self.zone=self.o.vertex_groups.new(name='背部 · 后甲板').index
  assert self.zone==1
  self.cut()
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  mt=mats[24].copy();mats.append(mt);mt.name='三体舰队 · %02d 后甲板%s'%(self.i+1,name)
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
  inv=self.ax.inverted();bm=self.bm
  for v in bm.verts:v.tag=False
  drop=[]
  for v in bm.verts:
   if v.tag:continue
   todo=[v];vv=[]
   while todo:
    u=todo.pop()
    if u.tag:continue
    u.tag=True;vv.append(u)
    todo.extend(e.other_vert(u) for e in u.link_edges)
   if 0 in v[self.layer]:continue
   xy=[inv@u.co for u in vv]
   lo=min(q.y for q in xy);hi=max(q.y for q in xy)
   h=max(q.z for q in xy);base=min(q.z for q in xy);radius=max(abs(q.x) for q in xy)
   dorsal=hi<9.1 and hi>-69 and lo<0 and h>12.95 and base>2. and radius<31
   ridge=20.85<radius<21.34 and -36<lo<-17 and base>10.0
   flank=self.n==11 and radius>40 and lo<-80 and h>12.91
   if dorsal or ridge or flank:drop.extend(vv);continue
   if self.n==11 and len(vv)==1248 and 18<h<19 and lo<-54:
    for u,q in zip(vv,xy):
     if q.y<.3:
      q.z-=max(0.,q.z-10.32)*min(1.,(.3-q.y)/9)
      u.co=self.ax@q
   if self.n!=11 and len(vv)==864 and 37<radius<37.5 and lo<-89:
    for u,q in zip(vv,xy):
     if q.y<12:
      a=min(1.,(12-q.y)/18)
      q.x*=1-.114*a;q.z-=a*max(0.,q.z-7.2)*.67
      u.co=self.ax@q
  print('Removed',self.n,len(drop),flush=True)
  assert len(drop)>1350
  bmesh.ops.delete(bm,geom=drop,context='VERTS')
 def build(self):
  V=self.v
  self.z=z=[18.41,20.62,17.32,21.04][V]
  self.w=w=[24.6,25.84,22.39,23.78][V]
  self.a=a=[-54.,-51.,-57.,-47.][V]
  self.c=c=[-24.,-21.,-27.,-22.][V]
  self.stations=[(-76.81,12.0,10.7),(-71.34,17.4,12.32),(a-2.8,w-.78,z-.89),(a,w,z),(c,w,z),(c+3.3,w-1.44,z-.81),(-8.2,16.21,14.27),(-3.26,13.58,12.11),(-.66,11.19,10.18)]
  rows=[]
  for y,width,top in self.stations:
   # The double return underneath the machined rim forms a real shadow line.
   f=min(1.,(top-6)/9)
   side=[(0,top),(.541,top),(.567,top-.157),(.796,top-2.54*f),(.934,top-2.84*f),(.949,top-3.22*f),(.947,top-3.64*f),(.892,top-3.89*f),(.892,top-5.01*f),(.956,top-5.19*f),(1,top-5.77*f),(.972,5.77),(.736,5.15),(0,5.12)]
   rows.append([(width*x,y,h) for x,h in side]+[(-width*x,y,h) for x,h in side[-2:0:-1]])
  m=[self.titan,self.lip,self.titan,8,0,9,25,34,25,9,24,9,25]
  self.skin(rows,m+m[::-1])
  for d in (-1,1):
   # Bridge cheeks seat into the top edge of the existing hull.
   width=[34.13,34.65,35.37,33.84][V]
   B=self.spine
   B([(t,d*x,h,r,q) for t,x,h,r,q in [(-90,24.7,5.4,4.1,2.34),(-80,26.5,6.2,6.91,3.23),(-60,27.15,6.81,width-27.15,3.78),(-37,26.18,6.24,width-25.87,4.65),(-19,23.77,6.38,width-25.9,4.43),(-4,20.8,6.71,9.,3.65),(9,17.8,6.4,7.6,3.9)]],25,.57,9)
   B([(t,d*x,h,r,q) for t,x,h,r,q in [(-70,17.8,9.37,1.55,1.71),(a-2.4,w-1.6,z-7.91,4.05,2.11),(a,w-1.34,z-7.33,4.4,2.41),(c,w-1.34,z-7.33,4.4,2.41),(-10,17.24,10.,4.11,1.83),(.21,14,9.42,2.66,1.91)]],self.titan,.73,9)
   for j in range(8):
    t=a+3.21+(c-a-7)*j/7
    B([(y,d*w*.894,z-4.44,.186,.266) for y in (t,t+1.41)],28 if (j+V)%4 else 3,.55)
  self.clad()
 def clad(self):
  z,w,a,c=self.z,self.w,self.a,self.c
  x=w*.506
  def sheet(t0,t1,m):
   self.panel(0,(t0+t1)/2,z-.17,x,(t1-t0)/2,.39,m,1.18,.086,9)
  sheet(a+.58,a+6.13,self.ox)
  sheet(a+6.27,a+8.26,self.porcelain)
  sheet(a+8.4,c-.48,self.lip)
  P=self.panel
  P(0,c-10.17,z+.16,7.25,6.26,.26,9,1.88,.081,25)
  P(0,c-10.17,z+.38,6.83,5.81,.3,self.titan,1.67,.082,25)
  for d in (-1,1):
   P(d*5.1,c-10.17,z+.629,.31,3.6,.212,25,.17,.057,9)
   def plane(x,y,h):
    return (x,y,z-.157-(abs(x)-w*.567)*2.383/(w*.229)+h)
   for u,v,m in [(a+.47,a+6.13,self.ox),(a+6.27,a+8.26,self.porcelain),(a+8.4,c-.51,self.titan)]:
    P(d*w*.681,(u+v)/2,-.14,w*.108,(v-u)/2,.353,m,.41,.082,9,axis=plane)
   P(d*w*.682,c-8.3,.137,w*.079,5.74,.29,34,.722,.081,9,axis=plane)
   for j in range(5):
    P(d*w*.682,c-12.32+2.04*j,.329,w*.06,.53,.315,self.lip if j!=1 else 3,.2,.08,9,axis=plane)
  # The broad plate runs down the aft slope into the number panel.
  def roof(x,y,h):return (x,y,z-.89+(y-a+2.8)*(z-.89-12.32)/(a-2.8+71.34)+h)
  pts=[(-7.,-69.21),(7.,-69.21),(w*.497,a-6.43),(w*.44,a-3.76),(-w*.44,a-3.76),(-w*.497,a-6.43)]
  self.lid(pts,lambda x,y:roof(x,y,-.103)[2],.42,self.titan,9,.094)
  self.finish()
for ei in E_CHOICES:Breakwater(ei).build()
s['修订说明']='三体舰队 · 02、05、11、13 号护卫舰的后甲板与侧肩整形。'
# end EA

picks=[2,11,13]
class Landing(Breakwater):
 def __init__(self,i):
  Fold.__init__(self,i)
  self.i=i;self.n=i+1;self.v=E_CHOICES.index(i);self.zone=1
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('后甲板'+suffix)))
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
 def build(self):
  V=self.v
  self.z=z=[18.41,20.62,17.32,21.04][V]
  self.w=w=[24.6,25.84,22.39,23.78][V]
  self.a=a=[-54.,-51.,-57.,-47.][V]
  self.c=c=[-24.,-21.,-27.,-22.][V]
  self.stations=[(-76.81,12.0,10.7),(-71.34,17.4,12.32),(a-2.8,w-.78,z-.89),(a,w,z),(c,w,z),(c+3.3,w-1.44,z-.81),(-8.2,16.21,14.27),(-3.26,13.58,12.11),(-.66,11.19,10.18)]
  mark=a+[4.23,6.01,9.17,2.17][V]
  self.stations[4:4]=[(u,w,z) for u in [mark,mark+4.76,mark+6.09]]
  rows=[]
  for y,width,top in self.stations:
   # The double return underneath the machined rim forms a real shadow line.
   f=min(1.,(top-6)/9)
   side=[(0,top),(.541,top),(.567,top-.157),(.796,top-2.54*f),(.934,top-2.84*f),(.949,top-3.22*f),(.947,top-3.64*f),(.927,top-3.86*f),(.927,top-4.89*f),(.984,top-5.12*f),(1.16,11.34 if top>16 else top-4.76*f),(1.134,5.77),(.736,5.15),(0,5.12)]
   rows.append([(width*x,y,h) for x,h in side]+[(-width*x,y,h) for x,h in side[-2:0:-1]])
  m=[self.titan,self.lip,self.titan,8,0,9,25,34,25,9,24,9,25]
  self.skin(rows,m+m[::-1])
  # Material boundaries on the actual surface, including the folded shoulders.
  inv=self.ax.inverted()
  for f in self.bm.faces:
   if self.zone not in f.verts[0][self.layer]:continue
   y=(inv@f.calc_center_median()).y
   if mark<y<mark+6.09 and f.material_index in [self.lip,self.titan,8,0]:
    f.material_index=self.ox if y<mark+4.76 else self.porcelain
  self.mark=mark
  for d in (-1,1):
   B=self.spine
   width=[39.55,40.51,34.8,40.6][V]
   # A continuous transition between the narrower aft compartment and upper hull.
   B([(y,d*(outer-r),zt-h,r,h) for y,outer,zt,r,h in [
    (-101.4,31.85,6.46,6.48,5.55),(-94,33.07,8.16,8.11,6.68),
    (-87.94,34.97,9.17,8.91,7.45),(-78.23,width-2.23,10.17,11.75,7.65),
    (-67,width-.33,10.56,12.,7.88),(-53,width-.79,10.64,12.1,7.76),
    (-38,width-1.43,10.21,11.5,6.46),(-23,width-3.24,9.98,12.39,5.39),
    (-9,width-6.67,9.86,11.37,4.26),(3,27,9.43,10.03,3.5),(13.,22.7,8.14,7.,2.9)]],self.titan,.573,9)
   # Local stepped cheek under the dorsal skin, tapered to the existing deck at both ends.
   for k,(y,r,zt,zh) in enumerate([(-71,17.44,12.18,10.37),(a-2.8,w-.78,z-.89,11.91),(a,w,z,12.14),(c,w,z,12.14),(c+3.3,w-1.44,z-.81,11.94),(-8.2,16.21,14.27,10.71),(-2.6,13.58,12.11,10.11)]):
    if not k:cheeks=[]
    t=min(1.,(zt-6)/9)
    width2=min(width-4.45,r+(6.47 if k in (1,2,3,4) else 3.9))
    row=[(r*.845,zt-5.04*t),(r*.974,zt-5.04*t),(width2-.43,zh),(width2,zh-.45),(width2-.28,6.72),(r*.832,6.14)]
    cheeks.append([(d*x,y,h) for x,h in (row if d==1 else row[::-1])])
   self.skin(cheeks,[9,self.titan,self.lip,25,9,25] if d==1 else [9,25,self.lip,self.titan,9,25])
   for j in range(10):
    t=a+2.12+(c-a-6)*j/9
    B([(y,d*w*.93,z-4.39,.118,.19) for y in (t,t+1.19)],28 if (j+V)%4 else 3,.5)
   # Fairings flanking the rear ID panel.
   B([(y,d*x,h,hw,hh) for y,x,h,hw,hh in [(-95.1,22.7,7.61,5.31,2.17),(-89.4,24.8,7.72,7.41,2.99),(-81.3,26.43,7.73,8.26,3.74),(-71,25.,7.27,8.82,4.41),(-62.,22.3,6.6,6.3,3.13)]],8,.68,9)
  self.clad()
  self.finish()
 def clad(self):
  w,z,a,c,m=self.w,self.z,self.a,self.c,self.mark
  P=self.panel;v=self.v
  T=m+6.31
  # A dark rubber reveal, covered almost flush by two low cut aluminium access leaves.
  ca=(c-.72+T)*.5;H=(c-.72-T)*.5
  P(0,ca,z-.255,w*.49,H,.33,34,1.57,.056,9)
  x=w*.48
  mid=[-2.2,2.43,-4.15,.07][v]
  for d in (-1,1):
   hw=(x-d*mid)*.5
   P(mid+d*hw,ca,z+.028,hw-.098,H-.27,.176,self.lip if d==1 else self.titan,1.27,.06,25)
   for t in (ca-H+1.54,ca+H-1.54):
    P(d*(x-1.83),t,z+.166,.871,.24,.123,25,.121,.033,9)
   def plane(x,y,h):
    return (x,y,z-.157-(abs(x)-w*.567)*2.383/(w*.229)+h)
   ht=min(5.41,H-.61)
   P(d*w*.686,ca,-.213,w*.082,ht,.291,34,.67,.061,9,axis=plane)
   for j in range(7):
    P(d*w*.686,ca+(j-3)*ht*.272,.033,w*.071,ht*.069,.153,self.titan if j!=v else 3,.14,.046,9,axis=plane)
  # Broad rear ramp with small clamped tabs.
  def roof(x,y,h):return (x,y,z-.89+(y-a+2.8)*(z-.89-12.32)/(a-2.8+71.34)+h)
  pts=[(-7.,-69.21),(7.,-69.21),(w*.497,a-6.43),(w*.44,a-3.76),(-w*.44,a-3.76),(-w*.497,a-6.43)]
  self.lid(pts,lambda x,y:roof(x,y,-.109)[2],.365,25,9,.084)
  for d in (-1,1):
   pts=[(.124,-68.54),(6.81,-68.54),(w*.478,a-6.46),(w*.424,a-4.08),(.124,a-4.08)]
   self.lid([(x*d,y) for x,y in pts],lambda x,y:roof(x,y,.211)[2],.176,self.titan if v!=2 else self.lip,9,.048)
   for y in (-66.7,a-5.65):
    P(d*5.36,y,.331,.82,.29,.172,9,.16,.051,axis=roof)
for ei in E_CHOICES:Landing(ei).build()
# end EB

picks=[2,5,13]
class Dovetail(Landing):
 def __init__(self,i):
  Fold.__init__(self,i)
  self.i=i;self.n=i+1;self.v=E_CHOICES.index(i);self.zone=1
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('后甲板'+suffix)))
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
 def build(self):
  V=self.v
  self.z=z=[18.41,20.62,17.32,21.04][V]
  self.w=w=[24.6,25.84,22.39,23.78][V]
  self.a=a=[-54.,-51.,-57.,-47.][V]
  self.c=c=[-24.,-21.,-27.,-22.][V]
  self.stations=[(-76.81,12.0,10.7),(-71.34,17.4,12.32),(a-2.8,w-.78,z-.89),(a,w,z),(c,w,z),(c+3.3,w-1.44,z-.81),(-8.2,16.21,14.27),(-3.26,13.58,12.11),(-.66,11.19,10.18)]
  mark=a+[4.23,6.01,9.17,2.17][V]
  self.stations[4:4]=[(u,w,z) for u in [mark,mark+4.76,mark+6.09]]
  rows=[]
  for y,width,top in self.stations:
   # The double return underneath the machined rim forms a real shadow line.
   f=min(1.,(top-6)/9)
   side=[(0,top),(.541,top),(.567,top-.157),(.796,top-2.54*f),(.934,top-2.84*f),(.949,top-3.22*f),(.947,top-3.64*f),(.927,top-3.86*f),(.927,top-4.89*f),(.984,top-5.12*f),(1.16,11.34 if top>16 else top-4.76*f),(1.134,5.77),(.736,5.15),(0,5.12)]
   rows.append([(width*x,y,h) for x,h in side]+[(-width*x,y,h) for x,h in side[-2:0:-1]])
  m=[self.titan,self.lip,self.titan,8,0,9,25,34,25,9,24,9,25]
  self.skin(rows,m+m[::-1])
  # Material boundaries on the actual surface, including the folded shoulders.
  inv=self.ax.inverted()
  for f in self.bm.faces:
   if self.zone not in f.verts[0][self.layer]:continue
   y=(inv@f.calc_center_median()).y
   if mark<y<mark+6.09 and f.material_index in [self.lip,self.titan,8,0]:
    f.material_index=self.ox if y<mark+4.76 else self.porcelain
  self.mark=mark
  for d in (-1,1):
   B=self.spine
   width=[39.55,40.51,34.8,40.6][V]
   # A continuous transition between the narrower aft compartment and upper hull.
   B([(y,d*(outer-r),zt-h,r,h) for y,outer,zt,r,h in [
    (-101.4,31.85,6.46,6.48,5.55),(-94,33.07,8.16,8.11,6.68),
    (-88.5,35.02,8.2,9.24,8.21),(-78.23,width-2.13,8.9,11.75,8.65),
    (-67,width-.54,8.46,12.,7.97),(-53,width-1.25,8.31,12.1,7.17),
    (-38,width-3.92,7.42,11.5,6.46),(-23,width-7.44,6.76,12.39,5.39),
    (-9,28.,7.91,11.37,4.26),(3,23,7.63,10.03,3.5),(13.,22.7,8.14,7.,2.9)]],self.titan,.573,9)
   # Local stepped cheek under the dorsal skin, tapered to the existing deck at both ends.
   for k,(y,r,zt,zh) in enumerate([(-71,17.44,12.18,10.37),(a-2.8,w-.78,z-.89,11.91),(a,w,z,12.14),(c,w,z,12.14),(c+3.3,w-1.44,z-.81,11.94),(-8.2,16.21,14.27,10.71),(-2.6,13.58,12.11,10.11)]):
    if not k:cheeks=[]
    t=min(1.,(zt-6)/9)
    width2=min(width-4.45,r+(6.47 if k in (1,2,3,4) else 3.9))
    row=[(r*.845,zt-5.04*t),(r*.974,zt-5.04*t),(width2-.43,zh),(width2,zh-.45),(width2-.28,6.72),(r*.832,6.14)]
    cheeks.append([(d*x,y,h) for x,h in (row if d==1 else row[::-1])])
   self.skin(cheeks,[9,self.titan,self.lip,25,9,25] if d==1 else [9,25,self.lip,self.titan,9,25])
   for j in range(10):
    t=a+2.12+(c-a-6)*j/9
    B([(y,d*w*.93,z-4.39,.118,.19) for y in (t,t+1.19)],28 if (j+V)%4 else 3,.5)
   # Fairings flanking the rear ID panel.
   B([(y,d*x,h,hw,hh) for y,x,h,hw,hh in [(-95.1,22.7,7.61,5.31,2.17),(-89.4,24.8,7.72,7.41,2.99),(-81.3,26.43,7.73,8.26,3.74),(-71,25.,7.27,8.82,4.41),(-62.,22.3,6.6,6.3,3.13)]],8,.68,9)
   # A short sloping return closes the exposed rebate under the shoulder.
   def sx(y):return 35.81+(y+89.)*.255
   B([(y,d*(u-h),z0,h,g) for y,u,z0,h,g in [
    (-98,32.2,.41,6.28,6.27),(-93,34.79,.89,7.51,7.41),
    (-90.87,sx(-90.87),.98,7.74,8.91),(-88.2,sx(-88.2),1.16,8.55,9.0),
    (-77.2,sx(-77.2),1.15,8.95,9.15),(-73.1,39.05,1.24,8.21,8.89),
    (-69.18,38.24,1.14,8.36,8.14),(-66.1,37.31,.89,8.91,7.45)]],self.titan,.49,9)
   def flank(u,y,h):return (d*(sx(y)+h),y,-d*u+.73)
   P=self.panel
   P(0,-83.17,-.31,5.03,5.89,.47,9,1.72,.102,25,axis=flank)
   P(0,-83.17,.093,4.74,5.54,.261,self.lip,1.43,.071,9,axis=flank)
   P(0,-85.71,.29,4.41,.41,.108,self.ox,.27,.031,9,axis=flank)
   for k in (-1,1):
    P(k*3.28,-79.84,.29,.52,.54,.166,25,.33,.051,9,axis=flank)
  self.recess()
  self.clad()
  self.finish()
 def recess(self):
  inv=self.ax.inverted();drop=[]
  # Remove only complete islands on the old ledge. Keep the ID badge intact.
  bm=self.bm
  for u in bm.verts:u.tag=False
  for u in bm.verts:
   if u.tag or self.zone in u[self.layer] or 0 in u[self.layer]:continue
   q=inv@u.co
   if q.z<11 or q.y>-44 or q.y<-74 or abs(q.x)<20:continue
   todo=[u];vv=[]
   while todo:
    v=todo.pop()
    if v.tag:continue
    v.tag=True;vv.append(v)
    todo.extend(e.other_vert(v) for e in v.link_edges)
   xyz=[inv@v.co for v in vv]
   if len(vv)==32 and min(q.z for q in xyz)>11 and min(q.y for q in xyz)>-74 and max(q.y for q in xyz)<-45:drop.extend(vv)
  if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
  P=self.panel
  for d in (-1,1):
   x=d*(30.9 if self.n==2 else 31.8)
   P(x,-61.85,11.48,4.76,6.63,.615,25,1.2,.113,9)
   P(x,-61.85,12.05,4.51,6.33,.127,34,.96,.031,25)
   for j in range(9):
    P(x,-67.02+j*1.292,12.14,3.87,.386,.15,self.titan if j!=self.v else 9,.17,.048,9)
   for offset,slot in [(-1,self.ox),(0,self.porcelain),(1,self.ox)]:
    P(x,-71.2+offset*1.34,11.07,5.26,.619,.532,slot,.23,.076,8)
 def clad(self):
  w,z,a,c,m=self.w,self.z,self.a,self.c,self.mark
  P=self.panel;v=self.v
  T=m+6.31
  # A dark rubber reveal, covered almost flush by two low cut aluminium access leaves.
  ca=(c-.72+T)*.5;H=(c-.72-T)*.5
  P(0,ca,z-.255,w*.49,H,.33,34,1.57,.056,9)
  x=w*.48
  mid=[-2.2,2.43,-4.15,.07][v]
  for d in (-1,1):
   hw=(x-d*mid)*.5
   P(mid+d*hw,ca,z+.028,hw-.098,H-.27,.176,self.lip if d==1 else self.titan,1.27,.06,25)
   for t in (ca-H+1.54,ca+H-1.54):
    P(d*(x-1.83),t,z+.166,.871,.24,.123,25,.121,.033,9)
   def plane(x,y,h):
    return (x,y,z-.157-(abs(x)-w*.567)*2.383/(w*.229)+h)
   ht=min(5.41,H-.61)
   P(d*w*.686,ca,-.213,w*.082,ht,.291,34,.67,.061,9,axis=plane)
   for j in range(7):
    P(d*w*.686,ca+(j-3)*ht*.272,.033,w*.071,ht*.064,.119,self.titan if j!=v else 9,.14,.046,9,axis=plane)
  # Broad rear ramp with small clamped tabs.
  def roof(x,y,h):return (x,y,z-.89+(y-a+2.8)*(z-.89-12.32)/(a-2.8+71.34)+h)
  pts=[(-7.,-69.21),(7.,-69.21),(w*.497,a-6.43),(w*.44,a-3.76),(-w*.44,a-3.76),(-w*.497,a-6.43)]
  self.lid(pts,lambda x,y:roof(x,y,-.109)[2],.365,25,9,.084)
  for d in (-1,1):
   pts=[(.124,-68.54),(6.81,-68.54),(w*.478,a-6.46),(w*.424,a-4.08),(.124,a-4.08)]
   self.lid([(x*d,y) for x,y in pts],lambda x,y:roof(x,y,.211)[2],.176,self.titan if v!=2 else self.lip,9,.048)
   for y in (-66.7,a-5.65):
    P(d*5.36,y,.331,.82,.29,.172,9,.16,.051,axis=roof)
for ei in (1,4,12):Dovetail(ei).build()
# end EC


picks=[10,20,18]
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
for fi in F_FLEET:BridgeFore(fi).build()
s['修订说明']='三体舰队 · 补给舰与预警舰舰首重构，保留货舱与环形结构。'
# end FA

picks=[9,19,21]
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
for fi in F_FLEET:Raked(fi).build()
# end FB

picks=[10,18,21]
class Foredeck(Raked):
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
  P(0,.09,-.17,.83*w,.591*h,.281,9,.951,.061,25,axis=front)
  P(0,.09,.067,.785*w,.479*h,.109,27,.767,.035,9,axis=front)
  for d in (-1,1):
   P(.68*w*d,.09,.142,.055*w,.146,.091,28,.09,.021,axis=front)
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
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   x,y,z=v.co
   t=max(0.,min(1.,(y-42.)/33.))
   v.co.y-=t*(.68*z+.24*abs(x))
 def shoulder(self):
  P=self.panel
  for d in (-1,1):
   # Recessed interface at the cargo bulkhead, with a separate maintenance cover.
   def axis(u,v,h):
    return (d*(43.31-(v-54.02)*.17/6.72+h),v,-d*u+.26)
   P(.0,57.51,-.219,10.37,3.02,.474,9,.83,.089,25,axis=axis)
   for u,hw,m in [(-6.18,3.76,self.titan),(1.11,3.33,self.lip),(7.11,2.34,self.titan)]:
    P(u,57.51,.186,hw,2.72,.251,m,.67,.059,25,axis=axis)
   for k in (-1,1):
    P(k*5.,57.49,.384,.323,1.96,.137,3,.16,.038,9,axis=axis)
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
for fi in (9,17,20):Foredeck(fi).build()
# end FC

picks=[19,20,21]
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
for fi in (18,19,20):FinishingFore(fi).build()
s['修订说明']='三体舰队 · 09、10、18、19 号补给舰与 20、21 号预警舰前舱改造。'
# end FD


picks=[10,20,21]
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
for gi in G_GROUP:GFore(gi).build()
s['修订说明']='三体舰队 · 预警舰前部体量与补给舰舰桥重构。'
# end GA

picks=[9,18,19]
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

for gi in (8,9,17,18):CargoLoft(gi).build()
# end GB

picks=[10,20,21]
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
for gi in (19,20):ring_seat(gi)
tanker_deck(9)
s['修订说明']='三体舰队 · 预警舰收短舰首并加宽环座，补给舰采用横向舰桥。'
# end GC

picks=[9,18,19]
class UnifiedBridge(CargoLoft):
 def finish(self):
  match_livery(self)
  inv=self.ax.inverted()
  for f in self.bm.faces:
   if not f.verts[0][self.layer].keys():continue
   x,y,z=inv@f.calc_center_median()
   # Keep seam covers unpainted, allow the hull paint to continue only on the large skins.
   if 1 in f.verts[0][self.layer] and f.material_index in (0,8,25,24) and z>18 and abs(x)>17.8:
    f.material_index=45 if z<21.21 else 47
   if f.material_index in (8,24) and y>60 and z>3 and abs(x)<14:f.material_index=45
   if f.material_index in (25,24) and y>51 and abs(x)>31 and z<10:f.material_index=48
   if f.material_index in (44,0) and y>65 and f.normal.z<.22:f.material_index=47
   if self.i==18 and f.material_index==9 and z>22.1 and abs(x)<20 and y>35:f.material_index=44
  super().finish()
 def cargo(self):
  v=self.v;P=self.panel
  yc=[48.1,49.92,54.18,48.94][v];W=[23.31,23.64,21.71,24.9][v]
  H=[25.98,26.24,27.83,26.32][v]
  # A single transverse bridge. Shoulder surfaces blend the cargo coaming into the foredeck.
  floor=[(19.8,16.5,13.04),(24.9,21.64,16.94),(32.61,22.76,18.91),(yc-10.34,W+.46,20.16),(yc-5,W+4.68,20.78),(yc+9.3,W+3.12,20.95),(yc+13.2,W+1.41,20.23),(70.,20.94,18.83),(76.,17.13,16.14)]
  rows=[]
  for y,w,t in floor:
   half=[(0,t),(.65*w,t),(.89*w,t-1.41),(w,t-4.01),(.913*w,10.47),(0,9.21)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[-2:0:-1]])
  self.skin(rows,[self.titan,self.titan,8,25,9,9,25,8,self.titan,self.titan])
  # Forward service deck closes the opening towards the cargo bay.
  self.spine([(12,0,12.5,14.38,1.75),(19.65,0,14.1,20.15,2.36),(27.3,0,15.56,22.6,2.84),(35.4,0,16.,22.96,3.51),(41.3,0,15.08,19.23,2.54)],25,.56,9)
  for d in (-1,1):
   rows=[]
   for y,r,top,f in [(23.3,24.4,15.83,13.),(31.,27.4,18.24,15.),(yc-6,30.12,19.34,16.71),(yc+7.4,31.03,19.04,16.8),(67.21,27.85,17.77,15.47),(72.,22.25,16.11,14.71)]:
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


for gi in (8,17,18):UnifiedBridge(gi).build()
# end GD

picks=[10,20,21]
def seat_refine(i):
 p=GFore(i)
 for vv,lo,hi in gparts(p):
  if 0 not in vv[0][p.layer]:continue
  fs={f for v in vv for f in v.link_faces}
  is_root=hi[2]>21. and hi[1]<55
  is_shoulder=lo[1]<-16 and hi[1]>40
  if is_root:
   # Flare the foot into the deck. Keep the upper ring bearing at the measured height.
   d=1 if lo[0]>0 else -1
   for v in vv:
    x,y,z=v.co
    h=max(0,min(1,(22.4-z)/9.6))
    a=max(0,min(1,(y-39.3)/11.))
    v.co.x=d*(10.4+(abs(x)-11.35)*.79)
    v.co.y=y-2.15*a*h
    v.co.z=z-h*(1.37+3.56*a)
   for f in fs:
    if f.material_index==24:f.material_index=48
    if f.material_index==25:f.material_index=9
  elif is_shoulder:
   for f in fs:
    if f.material_index==24:f.material_index=48
    if f.material_index==25:f.material_index=9
   for v in vv:
    x,y,z=v.co;u=max(0,min(1,(y-40.)/13.))
    v.co.x=x*(1-.113*u)
    v.co.z=z*(1-.24*u)
  else:
   for v in vv:
    x,y,z=v.co
    t=max(0,min(1,(y-44.)/25.5))
    v.co.y+=t*(3.29 if i==19 else 3.33)
    v.co.z*=1-.041*t
   for f in fs:
    q=f.calc_center_median()
    if q.y>37 and f.material_index==24:f.material_index=47
    if f.material_index==32 and q.y>53:f.material_index=16
 p.finish()
for gi in (19,20):seat_refine(gi)
UnifiedBridge(9).build()
s['修订说明']='三体舰队 · 舰身同材质精修。低矮横向舰桥，收窄预警舰环座并将支座嵌入前甲板。'
# end GE


picks=[120,21,20]
class Meridian(Fold):
 def __init__(self,i):
  super().__init__(i);self.i=i;self.n=i+1;self.alt=i==20
  assert i in (19,20)
  self.zone=0
  self.o.vertex_groups[0].name='宽体船腹 · 分层主甲板'
  self.arm=45;self.edge=51;self.dark=9;self.trim=48;self.grey=50;self.red=53
  self.bay=-46.2 if self.alt else -43.5
  self.beam=39.8 if self.alt else 41.3
  self.nose=74.9 if self.alt else 76.5
 def cut(self):
  drop=[]
  for vv,a,c in gparts(self):
   # Retain all original ring assemblies and the two aft exhaust sockets.
   keep=0 not in vv[0][self.layer] and (c[2]>=20 or (a[1]<-80 and c[1]<-53 and a[2]>-7.4))
   if not keep:drop.extend(vv)
  print('Clearing lower body',self.n,len(drop),flush=True)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
 def side(self,d):
  return lambda u,y,h:(d*h,y,-d*u)
 def deck(self,stations,shape,layout):
  rows=[]
  for y,w,z,h in stations:
   side=[(w*x,y,z+h*k) for x,k in shape]
   rows.append(side+[(-x,t,k) for x,t,k in side[-2:0:-1]])
  self.skin(rows,layout+layout[::-1])
 def body(self):
  W=self.beam;N=self.nose
  # Structural box with inward chines and a deep recessed waist.
  self.deck([(-82.8,16.81,0,7.42),(-78.4,20.11,-.5,9.5),(-65.,30.,-1.1,12.66),(-53.,W-8.6,-2.83,13.8),(-32.,W-8.6,-2.83,13.8),(36,W-8.6,-2.83,13.8),(52.41,W-9.8,-2.9,13.47),(N-5.4,24.1,-1.41,10.46),(N,17.8,-.32,8.07)],
   [(0,1),(.76,1),(.94,.86),(1,.58),(1,-.62),(.89,-.91),(.68,-1),(0,-1)],[9,48,9,34,9,25,9])
  # Cantilevered promenade and cap plate.
  self.deck([(-78.4,18,6,2.76),(-68.24,29.6,6.91,3.2),(-51.6,W-1,8.94,4.19),(-39,W,9.21,4.42),(35,W,9.21,4.42),(49.92,W-1,8.94,4.19),(N-6,30.44,7.46,3.29),(N-1.37,24.9,6.94,2.94)],
   [(0,1),(.72,1),(.89,.87),(.977,.56),(1,.33),(1,-.31),(.973,-.49),(.93,-.51),(.89,-1),(0,-1)],[24,45,48,51,9,45,47,25,9])
  # Continuous projecting belt above the inset service run.
  self.deck([(-77.,20.,1.36,1.74),(-65,32,2.16,1.69),(-51,W+.29,2.47,1.67),(-34,W+1.11,2.64,1.52),(43.,W+1.11,2.64,1.52),(58.,W-.7,2.12,1.53),(N-4.,32.,1.21,1.42),(N+.76,25.,.94,1.38)],
   [(0,1),(.905,1),(.993,.837),(1,.57),(1,-.52),(.992,-.74),(.933,-.96),(0,-1)],[9,50,51,45,51,48,9])
  # Stepped rearward mounting plinth under the original ring.
  self.deck([(-53,14.33,11.4,1.55),(-40,23.3,13.62,3.95),(-23,28.91,14.12,5.63),(17.,28.91,14.12,5.63),(43,25.02,13.83,4.48),(56,18.,12.6,3.33),(66,14.,8.61,1.87)],
   [(0,1),(.83,1),(.96,.67),(1,.46),(.977,.25),(.922,.21),(.925,-.46),(.78,-1),(0,-1)],[25,45,50,48,9,34,9,25])
  for d in (-1,1):
   B=self.spine;P=self.panel
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-43,16.9,16.34,4.6,2.93),(-37,17.,18.5,7.4,4.8),(33,17.,18.5,7.4,4.8),(42.31,16.81,17.91,6.18,5.4),(48,15.3,15.11,4.7,2.12)]],9,.68,48)
   self.promenade(d);self.cassette(d);self.rotor(d);self.pontoon(d)
  self.bow()
 def promenade(self,d):
  W=self.beam;S=self.side(d);P=self.panel
  # Shadow box set behind the deck overhang.
  P(-5.17,-.9,W-10,2.76,48.91,8.65,9,1.41,.222,48,axis=S)
  for a,c in [(-45.88,-27.32),(-26.52,-1.23),(-.41,18.2),(18.96,40.41)]:
   P(-5.24,(a+c)/2,W-1.63,1.27,(c-a)/2,.46,34,.45,.092,9,axis=S)
   P(-5.98,(a+c)/2,W-1.22,.165,(c-a)/2-.81,.15,17,.14,.039,axis=S)
   n=int((c-a)/1.47)
   for j in range(n):
    y=a+1.11+j*(c-a-2.22)/(n-1)
    P(-4.94,y,W-1.22,.339,.497,.216,28 if (j+self.n)%7 not in (0,1) else 3,.17,.056,9,axis=S)
  for y in (-34.,-10.,14.,37.):
   P(-2.65,y,W+1.03,.75,.18,.142,9,.139,.036,axis=S)
  # The upper inset observation deck.
  P(-13.56,-2.5,25.1,1.49,20.6,1.99,34,.611,.16,9,axis=S)
  for j in range(10):
   y=-20.46+3.794*j
   P(-13.56,y,26.98,.811,1.47,.249,27,.261,.072,48,axis=S)
   if j%3:P(-13.46,y,27.2,.145,.784,.147,6,.083,.03,axis=S)
  for a,c in [(-38,-28.08),(-26.81,-6.1),(-5.93,6.9),(7.11,21.37),(21.56,34.42)]:
   P(d*(W-7.97),(a+c)/2,12.04,3.86,(c-a)/2,1.92,50 if a<0 else 45,.72,.132,9)
  P(d*(W-7.97),-31.61,13.9,3.61,1.84,.191,53,.433,.061,9)
 def cassette(self,d):
  W=self.beam;S=self.side(d);P=self.panel
  # Inset racks in a deep reveal between the upper belt and the lower sill.
  P(6.57,9.62,W-11,7.66,42.7,4.43,9,1.47,.29,25,axis=S)
  P(13.04,8.2,W-9,1.67,43.71,7.53,48,1.07,.23,9,axis=S)
  P(6.43,6.13,W-7.47,5.32,17.71,2.3,34,1.14,.244,9,axis=S)
  for k in (-1,1):
   P(6.37+k*2.22,6.54,W-5.41,1.27,15.33,1.07,27,.727,.187,9,axis=S)
   for j in range(5):
    P(6.37+k*2.22,-5.51+5.94*j,W-4.47,.71,2.71,.23,6 if j not in (0,4) else 44,.35,.066,21,axis=S)
  for a,c in [(-31.87,-13.11),(25.,47.81)]:
   P(6.02,(a+c)/2,W-7.21,5.97,(c-a)/2,5.07,25,1.33,.316,9,axis=S)
   P(6.02,(a+c)/2,W-2.25,5.32,(c-a)/2-.71,.389,34,.93,.129,47,axis=S)
   n=3 if a>0 else 2
   for j in range(n):
    w=(c-a-2.37)/n;y=a+1.19+w*(j+.5)
    P(6.17,y,W-1.92,4.74,w*.453,.441,48 if a>0 else 50,.55,.106,9,axis=S)
    P(6.11,y,W-1.56,3.63,w*.334,.221,9,.48,.073,axis=S)
    for h in range(6):
     P(3.26+1.13*h,y,W-1.39,.276,w*.282,.189,45 if a<0 else 47,.174,.055,9,axis=S)
  P(1.27,-21.51,W-1.89,.461,6.86,.53,53,.19,.081,9,axis=S)
 def rotor(self,d):
  W=self.beam;cy=self.bay;cz=-7.79;R=11.42 if self.alt else 10.71
  def xyz(x,r,t):return (d*x,cy+cos(t)*r,cz+sin(t)*r*d)
  def drum(profile,slots,n=88):
   for j,(x,r) in enumerate(profile):
    now=[self.vertex(xyz(x,r,tau*k/n)) for k in range(n)]
    if j:
     for k in range(n):self.face([last[k-1],last[k],now[k],now[k-1]],slots[j-1])
    else:first=now
    last=now
   self.face(first[::-1],9);self.face(last,slots[-1])
  drum([(W-15,R*.77),(W-7,R*.84),(W-6,R*.968),(W+1,R),(W+2.47,R*.934),(W+2.54,R*.84),(W+2.21,R*.807),(W-.93,R*.752),(W-1,R*.1)],[9,25,45,51,47,9,25,34,9])
  drum([(W-2.4,R*.227),(W+1.16,R*.292),(W+1.77,R*.24),(W+1.9,R*.169)],[9,3,53,25])
  for k in range(32):
   t=k*tau/32
   self.shell([[xyz(x,r*R,a+t) for r,a in [(.19,0),(.785,.137),(.786,.23),(.19,.083)]] for x in (W-1.7,W+.38)],47 if k%4 else 44,9)
 def pontoon(self,d):
  W=self.beam;B=self.spine;P=self.panel
  B([(t,d*x,z,w,h) for t,x,z,w,h in [(-69,17,-9.31,6.41,2.92),(-55,18.1,-13.1,10.6,5.71),(-34,19.8,-15.21,12.6,6.38),(24,19.8,-15.21,12.6,6.38),(44.,18.,-13.64,11.61,5.06),(62,14.7,-10.49,7.8,3.75)]],45,.72,48)
  S=self.side(d)
  P(16.79,-4.52,30.52,2.03,28.95,1.83,34,.88,.167,25,axis=S)
  for j in range(33):
   t=-31.42+1.67*j
   P(16.74,t,32.19,1.591,.472,.42,3 if j%11<10 else 9,.18,.084,9,axis=S)
 def bow(self):
  N=self.nose;P=self.panel;B=self.spine
  for d in (-1,1):
   # A pair of angular bow cheeks with an inward-stepped lower edge.
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(40,26.31,-5.13,9.4,6.41),(51,29.13,-5.32,10.44,8.36),(64.81,26.69,-4.52,10.24,8.31),(N-3.5,22.31,-4.12,9.37,7.87),(N+1.21,20.64,-3.28,7.49,6.28)]],45,.71,48)
   def fore(x,z,h):return (x,N+h,-z)
   P(d*20.61,3.42,.935,6.37,4.95,.581,9,2.32,.139,47,axis=fore)
   P(d*20.61,3.42,1.36,5.91,4.45,.42,25,2.1,.103,9,axis=fore)
   for k in range(4):
    P(d*20.64,1.07+1.54*k,1.669,4.18,.429,.25,53,.297,.06,9,axis=fore)
  P(0,2.47,-.41,12.81,4.93,.73,9,1.78,.18,47,axis=fore)
  P(0,2.47,.139,12.11,4.35,.39,34,1.27,.117,9,axis=fore)
  for i in range(13):
   P(-10.81+i*1.81,2.57,.42,.463,3.62,.38,45,.297,.086,9,axis=fore)
 def build(self):
  self.cut();self.body();self.finish()
for hi in (19,20):Meridian(hi).build()
s['修订说明']='三体舰队 · 预警舰分层底盘与舷侧机组。'
# end HA

picks=[121,220,21]
class Harbour(Meridian):
 def cut(self):
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
 def stencil(self,d):
  S=self.side(d);W=self.beam
  def ink(y,z,wy,wz,mat):
   self.panel(-d*z,y,W-1.37,wz,wy,.158,mat,.051,.031,axis=S)
  for j,ch in enumerate(str(self.n)):
   for part in ('abdeg' if ch=='2' else 'abcdef' if ch=='0' else 'bc'):
    y,z,wy,wz=dict(a=(0,2.41,1.47,.241),b=(1.43,1.23,.255,1.08),c=(1.43,-1.23,.255,1.08),d=(0,-2.41,1.47,.241),e=(-1.43,-1.23,.255,1.08),f=(-1.43,1.23,.255,1.08),g=(0,0,1.47,.217))[part]
    ink(-22.55+d*((y if ch!='1' else -.4)+j*4.53+.57),z-6.42,wy,wz,17)
  for k in range(3):
   a=k*tau/3;pts=[]
   for u,v in [(0,2.82),(-1.37,.88),(-.51,.88),(0,1.46),(.51,.88),(1.37,.88)]:
    y=-22.55+d*(-4.45+u*cos(a)-v*sin(a));z=-6.42+u*sin(a)+v*cos(a)
    pts.append((y,z))
   self.shell([[(d*x,y,z) for y,z in pts] for x in (W-1.37,W-1.21)],17)
  self.strut((d*(W-1.37),-22.55-d*4.45,-6.42),(d*(W-1.2),-22.55-d*4.45,-6.42),.54,16,12)
 def promenade(self,d):
  W=self.beam;S=self.side(d)
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  # Shadow box set behind the deck overhang.
  P(-5.17,-.9,W-10,2.76,48.91,8.65,9,1.41,.222,48,axis=S)
  for a,c in [(-45.88,-27.32),(-26.52,-1.23),(-.41,18.2),(18.96,40.41)]:
   P(-5.24,(a+c)/2,W-1.63,1.27,(c-a)/2,.46,34,.45,.092,9,axis=S)
   P(-5.98,(a+c)/2,W-1.22,.165,(c-a)/2-.81,.15,17,.14,.039,axis=S)
   n=int((c-a)/1.47)
   for j in range(n):
    y=a+1.11+j*(c-a-2.22)/(n-1)
    P(-5.25,y,W-1.22,.222,.423,.164,28 if (j+self.n)%7 not in (0,1) else 3,.17,.056,9,axis=S)
  for y in (-34.,-10.,14.,37.):
   P(-2.65,y,W+1.03,.75,.18,.142,9,.139,.036,axis=S)
  # The upper inset observation deck.
  P(-13.56,-2.5,25.1,1.49,20.6,1.99,34,.611,.16,9,axis=S)
  for j in range(10):
   y=-20.46+3.794*j
   P(-13.56,y,26.98,.811,1.47,.249,27,.261,.072,48,axis=S)
   if j%3:P(-13.46,y,27.2,.145,.784,.147,6,.083,.03,axis=S)
  for a,c in [(-38,-28.08),(-26.81,-6.1),(-5.93,6.9),(7.11,21.37),(21.56,34.42)]:
   P(d*(W-7.97),(a+c)/2,12.04,3.86,(c-a)/2,1.92,50 if a<0 else 45,.72,.132,9)
  P(d*(W-7.97),-31.61,13.9,3.61,1.84,.191,53,.433,.061,9)
 def cassette(self,d):
  W=self.beam;S=self.side(d)
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  # Inset racks in a deep reveal between the upper belt and the lower sill.
  P(6.57,9.62,W-11,7.66,42.7,4.43,9,1.47,.29,25,axis=S)
  P(13.04,8.2,W-9,1.67,43.71,7.53,48,1.07,.23,9,axis=S)
  P(6.43,6.13,W-7.47,5.32,17.71,2.3,34,1.14,.244,9,axis=S)
  for k in (-1,1):
   P(6.37+k*2.22,6.54,W-5.41,1.27,15.33,1.07,27,.727,.187,9,axis=S)
   for j in range(5):
    P(6.37+k*2.22,-5.51+5.94*j,W-4.47,.43,2.71,.23,27 if j not in (0,4) else 48,.35,.066,21,axis=S)
    if j in (1,2,3):
     for l in range(3):
      P(6.32+k*2.22,-7.23+5.94*j+1.71*l,W-4.286,.219,.654,.138,6 if (j+l+k)%3 else 28,.08,.032,9,axis=S)
  for t in (-10.8,23.1):
   P(6.62,t,W-6.73,5.9,.74,4.6,25,.393,.105,9,axis=S)
   P(6.67,t,W-2.26,4.84,.432,.32,3,.24,.06,9,axis=S)
  for a,c in [(-31.87,-13.11),(25.,47.81)]:
   P(6.02,(a+c)/2,W-7.21,5.97,(c-a)/2,5.07,25,1.33,.316,9,axis=S)
   P(6.02,(a+c)/2,W-2.25,5.32,(c-a)/2-.71,.389,34,.93,.129,47,axis=S)
   if a<0:
    P(6.42,-22.55,W-1.946,4.23,8.64,.614,47,.77,.087,9,axis=S)
    self.stencil(d)
    continue
   n=3
   for j in range(n):
    w=(c-a-2.37)/n;y=a+1.19+w*(j+.5)
    P(6.17,y,W-1.92,4.74,w*.453,.441,48 if a>0 else 50,.55,.106,9,axis=S)
    P(6.11,y,W-1.56,3.63,w*.334,.221,9,.48,.073,axis=S)
    for h in range(10 if j!=1 else 2):
     P(2.87+.727*h,y,W-1.39,.156,w*.28,.142,47 if j!=1 else 3,.174,.055,9,axis=S)
  P(1.27,-21.51,W-2.43,.461,6.86,.77,53,.19,.081,9,axis=S)
 def rotor(self,d):
  W=self.beam;cy=self.bay;cz=-7.79;R=9.89 if self.alt else 9.42
  def xyz(x,r,t):return (d*x,cy+cos(t)*r,cz+sin(t)*r*d)
  def drum(profile,slots,n=88):
   for j,(x,r) in enumerate(profile):
    now=[self.vertex(xyz(x,r,tau*k/n)) for k in range(n)]
    if j:
     for k in range(n):self.face([last[k-1],last[k],now[k],now[k-1]],slots[j-1])
    else:first=now
    last=now
   self.face(first[::-1],9);self.face(last,slots[-1])
  drum([(W-15,R*.77),(W-7,R*.84),(W-6,R*.968),(W+1,R),(W+2.47,R*.934),(W+2.54,R*.84),(W+2.21,R*.807),(W-.93,R*.752),(W-1,R*.1)],[9,25,48,50,9,21,25,34,9])
  drum([(W-2.4,R*.227),(W+1.16,R*.292),(W+1.77,R*.24),(W+1.9,R*.169)],[9,3,53,25])
  for k in range(32):
   t=k*tau/32
   self.shell([[xyz(x,r*R,a+t) for r,a in [(.19,0),(.785,.137),(.786,.23),(.19,.083)]] for x in (W-1.7,W+.38)],25 if k%4 else 47,9)
 def pontoon(self,d):
  W=self.beam;B=self.spine
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  B([(t,d*x,z,w,h) for t,x,z,w,h in [(-69,17,-9.31,6.41,2.92),(-55,18.1,-13.1,10.6,5.71),(-34,19.8,-15.21,12.6,6.38),(24,19.8,-15.21,12.6,6.38),(44.,18.,-13.64,11.61,5.06),(62,14.7,-10.49,7.8,3.75)]],45,.72,48)
  S=self.side(d)
  P(16.79,-4.52,30.52,2.03,28.95,1.83,34,.88,.167,25,axis=S)
  for j in range(33):
   t=-31.42+1.67*j
   P(16.74,t,32.19,1.591,.472,.42,14 if j%11<10 else 9,.18,.084,9,axis=S)
  # Segmented inspection doors and inset longitudinal cavity, underside.
  def belly(x,y,h):return (-x,y,-h)
  for j,(a,c) in enumerate([(-33.48,-24.51),(-24.17,-5.77),(-5.47,8.14),(8.51,23.43)]):
   mid=(a+c)*.5;half=(c-a)*.5
   P(-d*19.8,mid,21.18,7.71,half,.62,9,1.19,.136,25,axis=belly)
   P(-d*19.8,mid,21.73,7.43,half-.24,.249,45 if j not in (0,3) else 48,1.11,.079,9,axis=belly)
   P(-d*15.66,mid,21.917,.52,half-1.32,.164,25,.24,.055,9,axis=belly)
   for k in (-1,1):
    P(-d*25.4,mid+k*(half-1.56),21.91,.77,.33,.15,9,.19,.051,axis=belly)
  P(-d*19.8,15.12,21.917,5.32,1.43,.148,53,.432,.046,9,axis=belly)
 def bow(self):
  N=self.nose;P=self.panel
  # The forward cheeks return into a recessed central face.
  for d in (-1,1):
   rows=[]
   for t,x,z,w,h in [(40,26.31,-5.13,9.4,6.41),(51,29.13,-5.32,10.44,8.36),(58.46,28.5,-4.9,10.5,8.55),(64.81,26.69,-4.52,10.24,8.31),(N-3.5,22.31,-4.12,9.37,7.87),(N+.84,20.78,-3.33,7.55,6.46),(N+1.21,20.64,-3.28,7.49,6.28)]:
    q=[(0,1),(.51,1),(.81,.84),(.954,.61),(1,.48),(1,-.53),(.936,-.72),(.718,-.952),(.54,-1),(-.62,-1),(-.99,-.66),(-.99,.49),(-.71,1)]
    row=[(d*(x+u*w),t,z+h*v) for u,v in q]
    rows.append(row if d==1 else row[::-1])
   slots=[9,48,45,9,47,9,45,48,9,25,9,25,9]
   self.skin(rows,slots if d==1 else slots[:-1][::-1]+slots[-1:],25)
   def fore(x,z,h):return (x,N+h,-z)
   P(d*20.61,3.42,.935,6.37,4.95,.581,9,2.32,.139,47,axis=fore)
   P(d*20.61,3.42,1.36,5.91,4.45,.42,48,2.1,.103,9,axis=fore)
   for k in range(7):
    P(d*20.64,.66+.926*k,1.669,4.18,.218,.187,53 if k in (1,2,3,4,5) else 9,.117,.059,9,axis=fore)
   # Side access panels inset into the sloped forward quarter.
   for ya,yb,xa,xb in [(51.11,58.34,39.57,39.01),(58.69,64.56,38.99,36.98),(65.11,N-3.63,36.75,31.78)]:
    def cheek(a,y,h):return (d*(xa+(y-ya)*(xb-xa)/(yb-ya)+h),y,-d*a)
    P(d*4.55,(ya+yb)/2,-.462,3.47,(yb-ya)/2,.621,9,.715,.128,25,axis=cheek)
    P(d*4.55,(ya+yb)/2,.071,3.18,(yb-ya)/2-.241,.257,45 if ya<65 else 48,.617,.088,9,axis=cheek)
    for k in (-1,1):
     P(d*6.83,(ya+yb)/2+k*1.41,.26,.221,.538,.131,25,.147,.037,9,axis=cheek)
  P(0,2.47,-.41,12.81,4.93,.73,9,1.78,.18,47,axis=fore)
  P(0,2.47,.139,12.11,4.35,.39,34,1.27,.117,9,axis=fore)
  for i in range(21):
   P(-10.81+i*1.081,2.57,.42,.257,3.62,.38,48,.169,.066,9,axis=fore)
  P(0,-4.65,-.623,14.91,1.62,.83,9,.64,.17,25,axis=fore)
  for d in (-1,1):
   P(d*7.11,-4.56,.117,6.79,1.082,.26,27,.473,.091,9,axis=fore)
   for j in range(7):
    P(d*(1.74+1.73*j),-4.32,.32,.56,.196,.167,28 if j%4 else 3,.121,.046,9,axis=fore)
 def body(self):
  super().body()
  P=self.panel;B=self.spine;W=self.beam
  # A lower dorsal silhouette leaves room for four actual load-bearing pylons.
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   x,y,z=v.co
   if z>0:
    v.co.z=z*(.785+.215*max(0,min(1,(-y-65)/16)))
  for d in (-1,1):
   for k in (-1,1):
    y=33.72*k
    P(d*21.13,y,10.71,7.33,9.8,3.63,9,2.11,.27,48)
    B([(y+t,d*x,z,w,h) for t,x,z,w,h in [(-8.9,20.,14.13,5.91,1.34),(-5.28,20.62,16.62,6.49,4.24),(-2.3,21.91,17.8,5.97,5.36),(5.43,22.11,17.84,5.78,5.31),(8.91,21.61,15.19,5.67,3.32)]],48,.42,9)
    P(d*22.01,y+1.22,21.53,5.46,5.42,1.48,25,1.01,.211,9)
    S=self.side(d)
    P(-d*17.85,y+1.1,27.29,2.21,3.34,1.0,53,.62,.119,9,axis=S)
   # Deck-to-waist infill and joint covers.
   S=self.side(d)
   for k in range(12):
    y=-35.14+6.21*k
    P(-d*7.22,y,W-.15,.654,2.99,.239,48 if k%3 else 47,.264,.067,9,axis=S)
   for k in (-1,1):
    P(d*25.21,55.8,8.5,3.96,5.48,1.344,9,.88,.113,47)
    P(d*25.21,55.8,9.77,3.68,5.21,.253,45,.763,.079,9)
   # Break up the smooth front shelf.
   P(d*12.46,64.61,7.7,11.67,4.92,1.32,25,1.44,.208,9)
   P(d*12.46,64.61,8.91,11.28,4.55,.294,50,1.31,.081,9)
   P(d*19.64,65.12,9.12,2.31,3.66,.168,53,.531,.038,9)
for hi in (19,20):Harbour(hi).build()
# end HB

picks=[20,121,220]
class ArrayHull(Harbour):
 def cut(self):
  super().cut()
  # Remove both original tubular drive assemblies. Keep the mast and dish.
  drop=[]
  for vv,a,c in gparts(self):
   if c[1]<-53:drop.extend(vv);continue
   for v in vv:
    x,y,z=v.co
    if a[2]<20:
     v.co=(x*1.14,y-4,z+max(0,min(1,(z-10)/12))*10.9)
    else:v.co=(1.87*x,1.87*y-6.4,33.1+(z-23)*1.14)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  self.o.vertex_groups[0].name='双扁口尾舱 · 主船体与雷达座'
  self.slots=[]
  for suf in ('尾缘内壁','尾缘光带'):
   mat=next(m for m in vessels[7].data.materials if m.name.endswith(suf))
   if suf=='尾缘光带':
    mat=mat.copy();mat.name='三体舰队 · %02d 双推进辉光'%self.n
    nt=mat.node_tree
    ramp=bs(mat)['Emission Color'].links[0].from_node
    tx=nt.nodes.new('ShaderNodeTexCoord');tx.location=(-1220,100)
    dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(0,0,.421);dot.location=(-974,100)
    add=nt.nodes.new('ShaderNodeMath');add.operation='ADD';add.inputs[1].default_value=3.44*.421;add.location=(-768,100)
    sq=nt.nodes.new('ShaderNodeMath');sq.operation='MULTIPLY';sq.location=(-562,100)
    ln=nt.links.new;ln(tx.outputs['Object'],dot.inputs[0]);ln(dot.outputs['Value'],add.inputs[0])
    for k in (0,1):ln(add.outputs[0],sq.inputs[k])
    ln(sq.outputs[0],ramp.inputs[0])
   self.slots.append(len(self.o.data.materials));self.o.data.materials.append(mat)
 def stencil(self,d):
  S=self.side(d);W=self.beam
  def ink(y,z,wy,wz,mat):
   self.panel(-d*z,y,W-1.68,wz,wy,.158,mat,.051,.031,axis=S)
  for j,ch in enumerate(str(self.n)):
   for part in ('abdeg' if ch=='2' else 'abcdef' if ch=='0' else 'bc'):
    y,z,wy,wz=dict(a=(0,2.41,1.47,.241),b=(1.43,1.23,.255,1.08),c=(1.43,-1.23,.255,1.08),d=(0,-2.41,1.47,.241),e=(-1.43,-1.23,.255,1.08),f=(-1.43,1.23,.255,1.08),g=(0,0,1.47,.217))[part]
    ink(-22.55+d*((y if ch!='1' else -.4)+j*4.53+.57),z-6.42,wy,wz,17)
  for k in range(3):
   a=k*tau/3;pts=[]
   for u,v in [(0,2.82),(-1.37,.88),(-.51,.88),(0,1.46),(.51,.88),(1.37,.88)]:
    y=-22.55+d*(-4.45+u*cos(a)-v*sin(a));z=-6.42+u*sin(a)+v*cos(a)
    pts.append((y,z))
   self.shell([[(d*x,y,z) for y,z in pts] for x in (W-1.68,W-1.52)],17)
  self.strut((d*(W-1.68),-22.55-d*4.45,-6.42),(d*(W-1.2),-22.55-d*4.45,-6.42),.54,16,12)
 def promenade(self,d):
  W=self.beam;S=self.side(d)
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  # Shadow box set behind the deck overhang.
  P(-5.17,-.9,W-10,2.76,48.91,8.65,9,1.41,.222,48,axis=S)
  for a,c in [(-45.88,-27.32),(-26.52,-1.23),(-.41,18.2),(18.96,40.41)]:
   P(-5.24,(a+c)/2,W-1.63,1.27,(c-a)/2,.46,34,.45,.092,9,axis=S)
   P(-5.98,(a+c)/2,W-1.22,.165,(c-a)/2-.81,.15,17,.14,.039,axis=S)
   n=int((c-a)/1.47)
   for j in range(n):
    y=a+1.11+j*(c-a-2.22)/(n-1)
    P(-5.25,y,W-1.22,.222,.423,.164,28 if (j+self.n)%7 not in (0,1) else 3,.17,.056,9,axis=S)
  for y in (-34.,-10.,14.,37.):
   P(-2.65,y,W+1.03,.75,.18,.142,9,.139,.036,axis=S)
  # The upper inset observation deck.
  P(-13.56,-2.5,25.1,1.49,20.6,1.99,34,.611,.16,9,axis=S)
  for j in range(10):
   y=-20.46+3.794*j
   P(-13.56,y,26.98,.811,1.47,.249,27,.261,.072,48,axis=S)
   if j%3:P(-13.46,y,27.2,.145,.784,.147,6,.083,.03,axis=S)
  for a,c in [(-38,-28.08),(-26.81,-6.1),(-5.93,6.9),(7.11,21.37),(21.56,34.42)]:
   P(d*(W-7.97),(a+c)/2,12.04,3.86,(c-a)/2,1.92,50 if a<0 else 45,.72,.132,9)
  P(d*(W-7.97),-31.61,13.9,3.61,1.84,.191,53,.433,.061,9)
 def cassette(self,d):
  W=self.beam;S=self.side(d)
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  # Inset racks in a deep reveal between the upper belt and the lower sill.
  P(6.57,9.62,W-11,7.66,42.7,4.43,9,1.47,.29,25,axis=S)
  P(13.04,8.2,W-9,1.67,43.71,7.53,48,1.07,.23,9,axis=S)
  P(6.43,6.13,W-7.47,5.32,17.71,2.3,34,1.14,.244,9,axis=S)
  for k in (-1,1):
   P(6.37+k*2.22,6.54,W-5.41,1.27,15.33,1.07,27,.727,.187,9,axis=S)
   for j in range(5):
    P(6.37+k*2.22,-5.51+5.94*j,W-4.47,.43,2.71,.23,27 if j not in (0,4) else 48,.35,.066,21,axis=S)
    if j in (1,2,3):
     for l in range(3):
      P(6.32+k*2.22,-7.23+5.94*j+1.71*l,W-4.286,.219,.654,.138,6 if (j+l+k)%3 else 28,.08,.032,9,axis=S)
  for t in (-10.8,23.1):
   P(6.62,t,W-6.73,5.9,.74,4.6,25,.393,.105,9,axis=S)
   P(6.67,t,W-2.26,4.84,.432,.32,3,.24,.06,9,axis=S)
  for a,c in [(-31.87,-13.11),(25.,47.81)]:
   P(6.02,(a+c)/2,W-7.21,5.97,(c-a)/2,5.07,25,1.33,.316,9,axis=S)
   P(6.02,(a+c)/2,W-2.25,5.32,(c-a)/2-.71,.389,34,.93,.129,47,axis=S)
   if a<0:
    P(6.42,-22.55,W-1.946,4.23,8.64,.302,48,.77,.087,9,axis=S)
    self.stencil(d)
    continue
   n=3
   for j in range(n):
    w=(c-a-2.37)/n;y=a+1.19+w*(j+.5)
    P(6.17,y,W-1.92,4.74,w*.453,.441,48 if a>0 else 50,.55,.106,9,axis=S)
    P(6.11,y,W-1.56,3.63,w*.334,.221,9,.48,.073,axis=S)
    for h in range(10 if j!=1 else 2):
     P(2.87+.727*h,y,W-1.39,.156,w*.28,.142,47 if j!=1 else 3,.174,.055,9,axis=S)
  P(1.27,-21.51,W-2.43,.461,6.86,.77,53,.19,.081,9,axis=S)
 def rotor(self,d):
  # Paired recessed exhausts. Project the 08 stern's swept profile onto two independent housings.
  W=self.beam;P=self.panel;S=self.side(d);cold,hot=self.slots
  x0=16.45;z0=-3.44
  half=[(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]
  curve=half+[(-x,z) for x,z in half[-2:0:-1]]
  def loop(y,w,h,k,cx=x0,cz=z0):
   return [self.vertex((d*cx+u*w,y-k*abs(u),cz+v*h)) for u,v in curve]
  last=loop(-85.15,10.11,1.78,.0)
  self.face(last[::-1],hot)
  for y,w,h,k,slot in [(-86.83,10.69,2.21,.49,cold),(-86.94,10.78,2.73,.55,9),(-87.16,10.98,2.94,.6,cold),(-87.37,11.06,3.14,.64,3),(-89.41,11.4,3.64,.84,34),(-89.7,11.69,3.89,.87,9),(-89.91,11.85,4.17,.88,21),(-90.11,12.18,4.4,.89,25),(-91.14,12.51,4.71,1.04,48),(-91.41,12.8,4.99,1.12,51),(-91.6,13.11,5.32,1.19,9),(-91.51,13.58,5.71,1.23,25),(-91.31,14.82,7.27,1.31,48),(-90.97,15.14,7.76,1.35,51),(-88.18,15.28,8.12,1.39,47),(-87.99,15.05,7.94,1.38,9),(-87.56,15.09,7.99,1.38,9),(-87.22,15.39,8.22,1.39,51),(-78,15.85,9.11,1.,50),(-64,16.,10.46,.32,48),(-50,15.73,9.55,.0,25)]:
   cur=loop(y,w,h,k,x0+max(0,y+78)*.19)
   for i in range(len(cur)):self.face((last[i-1],last[i],cur[i],cur[i-1]),slot)
   last=cur
  self.face(last,9)
  # Swept fairing covers the join into the flank.
  self.spine([(y,d*x,z,w,h) for y,x,z,w,h in [(-87.4,27.71,-4.12,3.81,5.28),(-78,28.35,-4.18,4.22,6.1),(-62,30.77,-5.41,6.47,7.62),(-49.31,W-8.21,-6.21,6.66,7.52),(-34.1,W-8.07,-6.5,6.71,7.65),(-29,W-9.2,-6.5,4.,5.93)]],48,.67,9)
  for a,b,x0,x1,m in [(-85.9,-78.33,31.7,32.54,50),(-78.12,-62.34,32.56,37.14,45),(-62.09,-49.6,37.21,W-1.61,50),(-49.29,-45.2,W-1.56,W-1.5,53),(-44.97,-43.28,W-1.5,W-1.46,52),(-43.07,-33.81,W-1.46,W-1.39,50)]:
   def tilt(u,t,h):return (d*(x0+(x1-x0)*(t-a)/(b-a)+h),t,-d*u+(-4.55-.026*(t+86)))
   P(0,(a+b)/2,-.68,3.21,(b-a)/2,.92,m,.52,.109,9,axis=tilt)
   if b-a>10:
    P(d*.61,(a+b)/2,.167,1.34,(b-a)/2-1.14,.217,9,.45,.064,47,axis=tilt)
    for j in range(5):
     P(d*.62,a+2.3+(b-a-4.6)*j/4,.33,.89,.33,.19,47,.2,.06,9,axis=tilt)
 def body(self):
  Meridian.body(self)
  P=self.panel;B=self.spine;W=self.beam
  # A lower dorsal silhouette leaves room for four actual load-bearing pylons.
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   x,y,z=v.co
   if z>0:
    v.co.z=z*(.785+.215*max(0,min(1,(-y-65)/16)))
  for d in (-1,1):
   for k in (-1,1):
    y=33.72*k
    P(d*21.13,y,10.71,7.33,9.8,3.63,9,2.11,.27,48)
    B([(y+t,d*x,z,w,h) for t,x,z,w,h in [(-8.9,20.,14.13,5.91,1.34),(-5.28,20.62,16.62,6.49,4.24),(-2.3,21.91,17.8,5.97,5.36),(5.43,22.11,17.84,5.78,5.31),(8.91,21.61,15.19,5.67,3.32)]],48,.42,9)
    P(d*22.01,y+1.22,21.53,5.46,5.42,1.48,25,1.01,.211,9)
    S=self.side(d)
    P(-d*17.85,y+1.1,27.29,1.31,2.74,.78,47,.62,.119,9,axis=S)
   # Deck-to-waist infill and joint covers.
   S=self.side(d)
   for k in range(12):
    y=-35.14+6.21*k
    P(-d*7.22,y,W-.15,.654,2.99,.239,48 if k%3 else 47,.264,.067,9,axis=S)
   P(d*25.21,55.8,8.5,3.96,5.48,1.344,9,.88,.113,47)
   P(d*25.21,55.8,9.77,3.68,5.21,.253,45,.763,.079,9)
   # Break up the smooth front shelf.
   P(d*12.46,64.61,7.7,11.67,4.92,1.32,25,1.44,.208,9)
   P(d*12.46,64.61,8.91,11.28,4.55,.294,50,1.31,.081,9)
   P(d*19.64,65.12,9.12,2.31,3.66,.168,53,.531,.038,9)
  P=self.panel;B=self.spine
  # Bridge the hub and deck with splayed structural knees.
  B([(-39,0,17,8,3),(-28,0,22,16,9),(-22,0,24,20,10.78),(14,0,24,20,10.78),(24,0,22,16,9),(31,0,17,8,3)],9,.72,48)
  for d in (-1,1):
   for k in (-1,1):
    y=33.72*k
    seq=[(y+t*k,d*x,z,w,h) for t,x,z,w,h in [(-17,17.67,25.57,7.51,9.63),(-11,18.45,25.23,8.11,10.17),(-5,20.66,24.13,7.34,10.78),(1.,21.11,21.45,6.76,7.12),(7.5,21.46,17.66,6.11,4.55)]]
    B(sorted(seq),48,.58,9)
    for t in (-12,-9,-6):
     P(-d*27.1,y+t*k,25.24,2.47,.814,2.27,47,.543,.156,9,axis=self.side(d))
   def underside(a,t,h):return (-a,t,-h)
   P(d*4.77,-1,16.32,3.25,32.41,1.32,48,1.24,.22,9,axis=underside)
   for j in range(6):
    P(d*4.77,-27.32+10.38*j,17.4,2.74,4.96,.54,47 if j%3 else 25,.78,.141,9,axis=underside)
    P(d*4.77,-28.16+10.38*j,17.89,.52,3.17,.18,51,.217,.053,9,axis=underside)
for hi in (19,20):ArrayHull(hi).build()
s['修订说明']='三体舰队 · 预警舰超宽雷达与后向双扁口推进舱。'
# end HC

picks=[120,20,21]
class SurveyRefit(Fold):
 def __init__(self,i):
  super().__init__(i);self.zone=0
 def refit(self):
  P=self.panel
  for vv,a,c in gparts(self):
   if self.zone not in vv[0][self.layer]:continue
   cx,cy,cz=[(x+y)/2 for x,y in zip(a,c)]
   # Seat the four buried cover plates on the actual sloping shoulder.
   if abs(abs(cy)-27.72)<.06 and abs(cz-27.1)<.03 and abs(abs(cx)-26.375)<.05:
    for v in vv:v.co.x+=.83 if cx>0 else -.83
   # Vary satin returns on the keel and inset bay doors.
   if cz<-20.8 and abs(abs(cx)-19.8)<.12:
    for f in {f for v in vv for f in v.link_faces}:
     if f.normal.z<-.94 and f.material_index in (45,48):f.material_index=51 if cy>0 else 50
  # Annular bus retains its full diameter. Bevel the underside with two stepped concentric lips.
  for j in range(8):
   a=j*pi/4
   def radial(x,y,h):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)-6.4,h)
   def back(x,y,h):return radial(x,-y,-h)
   for r,w,m in [(76.41,1.31,50),(92.5,1.16,47)]:
    for k in range(2):
     theta=a-.378+k*.389
     self.shell([[(rr*cos(t),rr*sin(t)-6.4,h) for rr,h in [(r-w+.31,31.19),(r+w-.31,31.19),(r+w,31.5),(r+w,32.64),(r-w,32.64),(r-w,31.51)]][::-1] for t in [theta+.368*i/14 for i in range(15)]],m,9)
   # Underside of the main radial web.
   P(58,0,-33.36,16.73,4.72,1.18,48,1.1,.21,9,axis=back)
   P(58,0,-32.41,15.91,3.82,.53,9,1.,.148,47,axis=back)
   for k in (-1,1):
    P(58,2.98*k,-31.98,15.31,.48,.422,51,.22,.101,25,axis=back)
   for h in range(4):
    P(46.96+7.32*h,0,-31.97,3.46,2.04,.414,50 if h!=2 else 47,.57,.116,9,axis=back)
   # Alternate plain radial spars receive mounting plates on their upper surfaces.
   if not j%2:
    for n in range(3):
     P(47.8+10*n,0,37.29,4.78,4.52,.84,48,.82,.16,9,axis=radial)
     P(47.8+10*n,0,38.04,4.39,3.97,.32,50 if n!=1 else 47,.67,.091,9,axis=radial)
  # Thin longitudinal plates and connector strips below the engine housings.
  for d in (-1,1):
   def aft(u,t,h):return (-u,t,-h+.074*(-t-82))
   for x,w in [(7.58,3.13),(18.62,6.43),(27.79,2.21)]:
    P(d*x,-79.8,8.34,w,9.89,4.07,48,.91,.161,9,axis=aft)
    P(d*x,-79.8,12.26,w-.19,9.47,.42,50 if x<20 else 47,.82,.12,9,axis=aft)
    for h in [0,1]:
     P(d*x,-87.12+h*1.18,12.56,w-.88,.34,.39,9,.24,.071,47,axis=aft)
  self.finish()
for hi in (19,20):SurveyRefit(hi).refit()
s['修订说明']='三体舰队 · 预警舰超宽环阵，后掠双喷口与径向检修甲。'
# end HD

picks=[20,21,120]
class MeridianGate(Fold):
 def __init__(self,i):
  super().__init__(i);self.zone=0;self.index=i;self.mid=-7 if i==19 else -9
 def stand(self):
  drop=[]
  for vv,a,c in gparts(self):
   low=min(math.hypot(v.co.x,v.co.y+6.4) for v in vv)
   if self.zone not in vv[0][self.layer] or (a[2]>30):
    if low>=70.0:
     # Rotate the circumferential course around the longitudinal axis of the local gantry.
     for v in vv:
      x,y,z=v.co;v.co=(x,self.mid+(z-38.62)*1.16,-y-6.4)
    else:drop.extend(vv)
   elif c[2]>15.6 or abs(c[2]-14.34)<.04:
    drop.extend(vv)
   elif a[1]<-87.3 and c[1]>-35 and len(vv)==48:
    # Clear the complete width of both recessed light wells.
    for v in vv:
     if v.co.y<-87 and abs(v.co.x)<28:v.co.x=math.copysign(28.82,v.co.x)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  mat=self.o.data.materials[-1]
  assert '双推进' in mat.name
  q=bs(mat);r=q['Emission Color'].links[0].from_node;nt=mat.node_tree
  ramp=r.color_ramp
  for e,col in zip(ramp.elements,[(.51,.86,1,1),(.036,.207,.53,1),(.006,.05,.13,1),(.002,.009,.03,1)]):e.color=col
  q['Emission Strength'].default_value=4.86
  # Taper the gradient at both ends in each engine's own coordinates.
  def op(name,arg,val):
   n=nt.nodes.new('ShaderNodeMath');n.operation=name;nt.links.new(arg,n.inputs[0])
   if isinstance(val,float):n.inputs[1].default_value=val
   elif val!=None:nt.links.new(val,n.inputs[1])
   return n.outputs[0]
  old=r.inputs[0].links[0].from_socket;tx=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ')
  nt.links.new(tx.outputs['Object'],sep.inputs[0])
  x=op('SUBTRACT',op('ABSOLUTE',sep.outputs['X'],None),16.45)
  xx=op('MULTIPLY',op('MULTIPLY',x,x),.0031)
  nt.links.new(op('ADD',op('MULTIPLY',old,2.86),xx),r.inputs[0])
  self.o.vertex_groups[0].name='穿环舰身 · 双喷口与斜撑'
 def body(self):
  P=self.panel;B=self.spine
  self.stand()
  for d in (-1,1):
   # Forward shoulders merge into the central dorsal housing.
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-49,15,10.5,4.6,2.11),(-39,16.3,13.91,7.45,3.57),(-21,17,14.37,7.11,4.04),(11,17,14.37,7.11,4.04),(24,15.22,13.85,6.32,3.76),(42,13.18,12.36,4.86,2.96)]],50,.58,9)
   for a,b,m in [(-36,-22,47),(-21.7,-17.53,53),(-17.29,11,48),(11.28,19.31,50)]:
    P(d*17,(a+b)*.5,16.52,4.56,(b-a)/2,2.18,m,.69,.121,9)
   P(d*17,-4,18.43,3.52,10.57,.66,9,.71,.11,47)
   for j in range(6):P(d*17,3.77-j*3.16,18.97,2.56,.93,.47,47,.33,.071,9)
   # Thermal break along the outside shoulder of the two stern apertures.
   for k in (-1,1):
    def lip(a,t,h):return (d*16.45+k*a,t,k*(3.98+.132*abs(a)+h)-3.44)
    for j in (-1,1):
     for u in (3.8,8.8):
      P(j*u,-88.45,1.31,2.22,2.16,1.16,50 if u<8 else 47,.321,.098,9,axis=lip)
  B([(-42,0,12.81,8.46,2.76),(-33,0,15.6,11.2,4.5),(-20,0,17.1,12.66,5.94),(18,0,17.1,12.66,5.94),(25,0,16.8,12.21,5.73),(32,0,13.96,11.81,4.61),(47,0,12.81,7.87,2.71)],48,.69,9)
  P(0,0,22.71,10.51,19.17,1.66,9,2.15,.21,47)
  for d in (-1,1):
   P(d*5.07,-.1,24.2,4.87,18.6,.63,50,1.57,.148,9)
   P(d*5.07,10.11,24.72,4.67,1.72,.26,53,.38,.061,48)
   P(d*5.07,7.74,24.72,4.67,.52,.26,52,.26,.051,48)
   P(d*5.07,-6.82,24.72,3.52,7.21,.34,47,.61,.077,9)
  self.finish()
for hi in (19,20):MeridianGate(hi).body()
class ArrayTrim(Fold):
 def trim(self,i):
  self.zone=0;P=self.panel;mid=-7 if i==19 else -9
  # The bar across the former circular tower is no longer required.
  drop=[]
  for vv,a,c in gparts(self):
   if len(vv)==16 and a[2]<-90 and c[2]>90:drop.extend(vv)
  assert len(drop)==16,len(drop)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  # Shallow segmented receiver trays between rear circumferential rails.
  for k in range(8):
   a=k*pi/4
   def strip(t0,t1,r0,r1,lo,hi,slot):
    rows=[]
    for ix in range(11):
     t=a+t0+(t1-t0)*ix/10
     rows.append([(r*cos(t),mid-y,r*sin(t)) for r,y in [(r0,lo),(r0,hi-.21),(r0+.21,hi),(r1-.21,hi),(r1,hi-.21),(r1,lo)]])
    self.shell(rows,slot,9)
   for j,(x,z) in enumerate([(-.361,-.193),(-.185,.052),(.061,.196),(.206,.357)]):
    strip(x,z,78.71,90.38,6.65,7.87,47 if (j+k)%3 else 50)
    strip(x+.008,z-.008,79.32,89.73,7.73,8.16,9)
    strip(x+.014,z-.014,79.94,89.15,8.06,8.47,50 if j!=2 else (53 if k%2==0 else 48))
    if j in (1,2):
     for q in range(3):
      strip(x+.025+q*.026,x+.039+q*.026,81.33,87.87,8.32,8.73,47 if j==1 else 51)
   for j in (-1,1):
    strip(.355*j-.008,.355*j+.008,79.24,90.34,7.07,8.67,51)
  mat=self.o.data.materials[-1];q=bs(mat);nt=mat.node_tree
  ramp=q['Emission Color'].links[0].from_node
  old=ramp.inputs[0].links[0].from_socket
  tex=nt.nodes.new('ShaderNodeTexCoord')
  grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=.88;grain.inputs['Detail'].default_value=3.5
  nt.links.new(tex.outputs['Object'],grain.inputs[0])
  remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs[3].default_value=-.104;remap.inputs[4].default_value=.27
  nt.links.new(grain.outputs[0],remap.inputs[0])
  add=nt.nodes.new('ShaderNodeMath');add.operation='ADD'
  nt.links.new(old,add.inputs[0]);nt.links.new(remap.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],ramp.inputs[0])
  self.finish()
for hi in (19,20):ArrayTrim(hi).trim(hi)

# Ring sector movement lives in the local coordinate system of the radar.
# Y is the free spin axis, X is the inclination of the plane.
TILT_DEGREES=14.0
TURN_SECONDS=(30.,36.)
def scanner_material(n,lane):
 mat=b.data.materials.new('环阵 %02d · '%n+('扫描主线','交错副线','内径航标')[lane]);mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 def new(typ,x,y):
  nd=nt.nodes.new('ShaderNode'+typ);nd.location=(x,y);return nd
 def connect(v,socket):
  if isinstance(v,(float,int)):socket.default_value=v
  else:nt.links.new(v,socket)
 def op(name,a,v,x,y):
  node=new('Math',x,y);node.operation=name;connect(a,node.inputs[0]);connect(v,node.inputs[1]);return node.outputs[0]
 tx=new('TexCoord',-1660,150);sep=new('SeparateXYZ',-1470,150);connect(tx.outputs['Object'],sep.inputs[0])
 theta=op('ARCTAN2',sep.outputs['Z'],sep.outputs['X'],-1280,150)
 u=op('MULTIPLY',theta,[3,5,8][lane]/tau,-1090,150)
 phase=new('Value',-1090,-125);phase.label='扫描相位 · 帧同步'
 # A simple expression driver gives a continuous sweep, including between frames.
 phase.outputs[0].driver_add('default_value').driver.expression='(frame-820)*%.10f+%.6f'%((.0069,-.0098,.0135)[lane],(.14,.39,.77)[lane]+(n-20)*.29)
 t=op('FRACT',op('ADD',u,phase.outputs[0],-905,150),0.,-711,150)
 ramp=new('ValToRGB',-520,170);connect(t,ramp.inputs[0]);cr=ramp.color_ramp
 cr.interpolation='EASE'
 cr.elements[0].color=(.001,.014,.054,1);cr.elements[1].color=cr.elements[0].color
 for f,c in [(.12,(.001,.022,.078)),(.32,(.002,.105,.51)),(.44,(.008,.36,1.15)),(.481,(.10,.75,1.63)),(.49,(.26,.91,1.74)),(.508,(.001,.019,.071)),(.57,(.001,.014,.054)),(.576,(.008,.32,.92)),(.605,(.004,.165,.61)),(.62,(.001,.014,.054))]:
  cr.elements.new(f).color=(*c,1)
 em=new('Emission',-190,190);connect(ramp.outputs[0],em.inputs['Color']);em.inputs['Strength'].default_value=(4.7,3.2,2.6)[lane]
 dest=new('OutputMaterial',25,190);connect(em.outputs[0],dest.inputs['Surface'])
 return mat
def free_ring(i):
 mid=-7 if i==19 else -9
 ship=vessels[i];p=Fold(i);p.zone=0
 mesh=b.data.meshes.new('悬浮环阵 %02d'%(i+1));o=objects.new('Radar.%02d'%(i+1),mesh)
 ship.users_collection[0].objects.link(o);o.parent=ship;o.location=(0,mid,0)
 o.rotation_mode='YXZ';o.rotation_euler.x=radians(TILT_DEGREES)
 o['环阵后倾角度']=TILT_DEGREES;o['旋转周期秒']=TURN_SECONDS[i-19];o['原始相位']=.13 if i==19 else -.29
 spin=o.driver_add('rotation_euler',1).driver
 for key,prop in [('period','旋转周期秒'),('phase','原始相位')]:
  var=spin.variables.new();var.name=key;var.type='SINGLE_PROP';var.targets[0].id=o;var.targets[0].data_path='["'+prop+'"]'
 spin.expression='phase+(frame-820)*6.283185307179586/(60*period)'
 for mat in ship.data.materials:mesh.materials.append(mat)
 channels=[]
 for j in range(3):
  channels.append(len(mesh.materials));mesh.materials.append(scanner_material(i+1,j))
 # Pull the original shell out of the ship mesh. No support geometry is created.
 remove=[];ring=bmesh.new()
 for vv,a,c in gparts(p):
  if min(math.hypot(v.co.x,v.co.z) for v in vv)<65:continue
  vmap={v:ring.verts.new(v.co-Vector((0,mid,0))) for v in vv}
  for f in sorted({f for v in vv for f in v.link_faces},key=lambda f:f.index):
   nf=ring.faces.new([vmap[v] for v in f.verts]);nf.material_index=f.material_index;nf.smooth=f.smooth
  remove.extend(vv)
 bmesh.ops.delete(p.bm,geom=remove,context='VERTS');p.finish()
 ship.vertex_groups[0].name='预警舰身 · 双扁口与背部检修舱'
 # Faceted metallic pockets contain the moving light guides. Their arcs are real swept solids.
 def rail(start,end,r,h,w,d,mat,bevel=.14):
  count=max(6,int((end-start)*121))
  bevel=min(w*.42,d*.43,bevel)
  pairs=[(-w,0),(-w,d-bevel),(-w+bevel,d),(w-bevel,d),(w,d-bevel),(w,0)]
  last=None
  for k in range(count+1):
   t=start+(end-start)*k/count
   row=[ring.verts.new(((r+u)*cos(t),h+v*(1 if h>0 else -1),(r+u)*sin(t))) for u,v in pairs]
   if last:
    for j in range(len(row)):
     f=ring.faces.new([last[j-1],last[j],row[j],row[j-1]])
     f.material_index=mat if j in (2,3,4) or (j==1 and mat==channels[2]) else 9
   else:ring.faces.new(row[::-1]).material_index=9
   last=row
  ring.faces.new(row).material_index=9
 for k in range(8):
  t=k*pi/4
  for face,r,base,depth,w,lane in [(1,79.18,4.05,2.91,1.39,0),(1,94.14,4.01,2.4,.87,1),(-1,78.13,6.76,2.2,.93,1),(-1,91.42,6.76,2.15,1.37,0)]:
   a=t-.355;bend=t+.355
   rail(a,bend,r,face*base,w,depth,9)
   for a0,b0 in [(a+.009,t+.063),(t+.075,bend-.009)]:
    rail(a0,b0,r,face*(base+depth-.21),w*.60,.42,channels[lane])
  # Slim inner-diameter tracks are visible even when the ring is seen edge-on.
  for j in range(3):
   a=t-.354+j*.24
   rail(a,a+.225,74.05,.41,1.49,2.66,9)
   rail(a+.009,a+.216,72.78,.66,.68,2.1,channels[2])
 bmesh.ops.recalc_face_normals(ring,faces=list(ring.faces));ring.normal_update();ring.to_mesh(mesh);ring.free();mesh.update()
 assert max(math.hypot(v.co.x,v.co.z) for v in ship.data.vertices)<44
 assert min(math.hypot(v.co.x,v.co.z) for v in mesh.vertices)>71
for hi in (19,20):free_ring(hi)
s.frame_set(820)
s['修订说明']='三体舰队 · 无接触悬浮环，14° 后倾，周向扫描。'
# end HI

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


jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# Three-body fleet. Local X across, Y forward. Ship poses are inherited unchanged.
J_ESC=(1,2,3,4,10,11,12,13)
class Mantle(Fold):
 def __init__(self,i):
  super().__init__(i)
  self.i=i;self.n=i+1;self.variant=j=J_ESC.index(i)
  self.zone=self.o.vertex_groups.new(name='下壳 · 折面龙骨').index
  self.stern=(39.9,34.8,35.8,40.6,35.1,36.2,40.7,39.8)[j]
  self.width=(81,77,71,94,88,75,74,79)[j]
  self.rise=(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)[j]
  self.sweep=(68,63,69,74,64,72,66,71)[j]
  self.stop=(120,118,121,119,117,122,119,120)[j]
  self.stripe=(.461,.487,.413,.503,.473,.444,.515,.432)[j]
  self.paint=[]
  for m in Jpaint:self.o.data.materials.append(m);self.paint.append(len(self.o.data.materials)-1)
  self.shellgrey,self.white,self.red,self.slate,self.silver,self.crease,self.mark,self.ceramic=self.paint
 def vertex(self,xyz):
  vert=super().vertex(xyz)
  if getattr(self,'rigid',False):self.keep.add(vert)
  return vert
 def shorten(self):
  inv=self.ax.inverted()
  for vert in self.bm.verts:
   q=inv@vert.co
   if vert in self.keep:
    q.y-=20.
   elif q.y>0.:
    q.y-=min(q.y,100.)*.2
   else:continue
   vert.co=self.ax@q
 def clear(self):
  gone=[];inv=self.ax.inverted()
  for vv,a,c in gparts(self):
   if len(vv)==32 and (c[0]-a[0])>6.7 and .64<c[1]-a[1]<1.12 and -68<a[1]<-56 and a[2]>11.6:
     for u in vv:
      q=inv@u.co;q.y=(a[1]+c[1])*.5+(q.y-(a[1]+c[1])*.5)*.64;u.co=self.ax@q
   if vv[0][self.layer].keys():continue
   width=max(abs(a[0]),abs(c[0]));z=a[2];b=c[2]
   # Retire the paired bulges and the outboard covers unique to 12.
   if (z<-12.54 and c[1]<53 and len(vv) in (864,192,24)) or (len(vv)==16 and abs(a[1]+92.67)<.07 and b<-6.1 and z<-11.9):
    gone.extend(vv);continue
   # Tuck low, round legacy surfaces back beneath the new chine. Keep their upper faces.
   if len(vv) in (864,1248) and c[1]>-85 and z<-4. and b>0:
    for u in vv:
     q=inv@u.co
     if q.z<-2.6:
      q.z=-2.6+(q.z+2.6)*.61
      u.co=self.ax@q
  bmesh.ops.delete(self.bm,geom=gone,context='VERTS')
  print('Ventral cleanup',self.n,len(gone),flush=True)
 def keel(self):
  W=self.stern;K=self.crease;A=self.slate;M=self.shellgrey;L=self.silver
  # One continuous pressure shell and shadow rebate below the old side gallery.
  st=[(-119,24.1,9.68),(-115,28.42,11.18),(-101,32.91,13.51),(-89,35.61,15.62),(-73,W,16.91),(-52,W,17.42),(-27,W-.51,17.42),(-14,34.46,16.84),(8,30.62,15.22),(32,24.81,13.87),(54,18.24,11.72),(74,12.96,9.22),(88,8.82,6.81)]
  rows=[]
  for y,w,h in st:
   side=[(0,-1.11),(.86*w,-1.11),(.955*w,-2.19),(.994*w,-.293*h),(w,-.345*h),(w,-.39*h),(.98*w,-.415*h),(.966*w,-.425*h),(.965*w,-.53*h),(.983*w,-.54*h),(.973*w,-.605*h),(.77*w,-.889*h),(.69*w,-.953*h),(.51*w,-h),(0,-h)]
   rows.append([(x,y,z) for x,z in side]+[(-x,y,z) for x,z in side[-2:0:-1]])
  slots=[K,A,A,L,A,K,K,K,47,L,M,47,A,A]
  self.skin(rows,slots+slots[::-1],A)
  def slab(u,v,h):return (-u,v,-h)
  # Vented keel doors and a broad flush service band.
  P=self.panel
  def depth(y):
   for (a,x,f),(c,z,g) in zip(st,st[1:]):
    if a-.001<=y<=c+.001:return f+(g-f)*(y-a)/(c-a)
   return 10.
  for idx,(a,b,w) in enumerate([(-112.61,-101.2,12.25),(-100.84,-89.18,14.4),(-88.84,-73.22,15.37),(-72.72,-52.22,16.51),(-51.74,-27.22,16.84),(-26.78,-14.27,15.68),(-13.67,7.6,13.7),(8.12,31.54,10.8),(32.3,53.42,8.1)]):
   def at(x,y,z):return (-x,y,-depth(y)-z)
   mid=(a+b)/2;ll=(b-a)/2
   P(0,mid,-.52,w,ll,.94,K,1.4,.129,A,axis=at)
   P(0,mid,.267,w-.46,ll-.34,.471,A if idx not in (1,4,8) else 47,1.2,.096,K,axis=at)
   if idx in (1,3,5,7):
    for d in (-1,1):
     P(d*w*.774,mid-ll*.45,.64,1.12,1.45,.221,K,.31,.03,L,axis=at)
     for j in range(3):P(d*w*.774,mid-ll*.45+.59*(j-1),.802,.771,.136,.14,L if j!=1 else self.red,.083,.019,K,axis=at)
   if idx==2:
    P(0,mid-.71,.623,w-.74,2.6,.23,self.red,.47,.063,K,axis=at)
    P(0,mid+2.86,.631,w-.74,.57,.23,self.white,.32,.064,K,axis=at)
   if idx in (1,5,7):
    r=(.19 if idx==1 else .29 if idx==5 else .36)
    P(w*.19,mid,.669,w*r,ll*.66,.215,K,.62,.049,L,axis=at)
    P(w*.19,mid,.822,w*r-.37,ll*.66-.37,.165,M,.45,.046,A,axis=at)
    for k in range(4):
     P(-w*.44,mid+ll*.24*(k-1.5),.657,w*.069,ll*.058,.182,L if k!=3 else self.white,.129,.027,K,axis=at)
   if idx in (0,3,4,6):
    P(0,mid,.641,w*.542,ll*.70,.396,K,.9,.088,47,axis=at)
    if idx in (0,4):
     for m in range(9):
      P(0,mid+ll*.126*(m-4),.946,w*.481,ll*.030,.281,L if m==1 else A,.26,.064,K,axis=at)
    else:
     P(0,mid,1.,w*.482,ll*.63,.27,M,.76,.059,A,axis=at)
  # Flush panels follow the actual tapered chine, not a row of cylinders.
  for d in (-1,1):
   for k,((a,wa,ha),(b,wb,hb)) in enumerate(zip(st,st[1:])):
    if a<-116 or a>=54:continue
    mid=(a+b)/2;ll=(b-a)/2-.24
    def chine(u,y,z):
     f=(y-a)/(b-a);w=wa+(wb-wa)*f;h=ha+(hb-ha)*f
     ang=math.atan2(.284*h,.203*w)
     return (d*.8715*w-cos(ang)*u+d*sin(ang)*z,y,-.747*h-d*sin(ang)*u-cos(ang)*z)
    hw=min(4.21,math.hypot(.203*min(wa,wb),.284*min(ha,hb))*.418)
    P(0,mid,-.47,hw,ll,.639,K,.7,.116,A,axis=chine)
    P(0,mid,.058,hw-.256,ll-.26,.344, self.red if k==3 else A if k%3==0 else M,.58,.092,K,axis=chine)
    if k in (3,5,7):
     P(0,mid+ll*.57,.30,hw-.38,.42,.204,self.white if k==3 else L,.21,.048,A,axis=chine)
    if k in (2,5,8):
     for u,v,c in [(0,0,K),(-.43,-.62,L),(.43,.62,self.white)]:
      P(u,mid-ll*.34+v,.31 if not u else .499,1.33 if not u else .6,1.57 if not u else .235,.215,A if not u else c,.14,.031,K,axis=chine)
    if k in (4,6):
     P(.12,mid,.31,hw*.438,ll*.68,.248,A,.41,.057,K,axis=chine)
     for m in (-1,1):P(.12,mid+ll*.45*m,.504,.61,.27,.142,L,.129,.035,K,axis=chine)
 def point(self,u,v,h=0):
  # Cambered crescent surface. u is signed span, v runs from shoulder to leading edge.
  f=abs(u);p=f*f
  sweep=self.sweep-68.
  lead=self.stop+17.-55.*f-51.*p-(18.+sweep)*f**5
  aft=self.stop-81.+21.*sin(pi*f/.91)-27.*p-(3.+sweep)*f**5
  # The aft lip bends towards the deck in the centre and hooks aft at the tips.
  y=aft+(lead-aft)*v
  z=self.rise+6.4-(self.rise+29.)*(.31*p+.55*p*p+.14*f)
  z-=(1.-.78*p)*(4.8*(1.-v)**3+18.9*max(v,0.)**2.36+4.6*v)
  z+=2.25*max(0.,1.-f/.166)
  # The last eighth of the span runs to a narrow, oblique tip.
  k=max(0.,(f-.865)/.135)
  y-=k*k*(7.+9.04*v)
  z-=k*k*(4.45-3.36*v)
  return (self.width*u+(1 if u>0 else -1)*k*k*8.5,y,z+h*(1.-.71*k*k))
 def bridge(self):
  B=self.spine;P=self.panel;S=self.slate;G=self.shellgrey;K=self.crease
  # Shield saddle and the two tapered returns below the arch.
  # Contoured support kept inside the grey root area, clear of the painted bands.
  B([(29,0,6.,9.,3.1),(42,0,8.,13.,4.4),(53,0,8.2,14.,5.4),(65,0,10.,16.,7.),(79,0,10.,16.,8.5),(92,0,6.,15.,8.4),(107,0,1.51,10.8,6.9)],S,.58,K)
  # A single tapered chin disappears under the raised front, with a slanted return.
  B([(47,0,-4.,18.,5.21),(64,0,-1.,19.,9.82),(79,0,2.1,18.8,11.6),(95,0,6.4,17.9,12.41),(105,0,8.18,15.1,10.2),(114,0,9.81,11.2,7.2),(121,0,9.1,7.8,4.4),(126,0,8.9,4.,2.3)],S,.77,K)
  for d in (-1,1):
   B([(y,d*x,z,w,h) for y,x,z,w,h in [(33,14,3.,5.1,3.8),(48,16,4.4,6.7,4.4),(62,18,5.,7.3,5.7),(77,19,6.,7.8,6.8),(94,17,3.,6.7,5.9),(104,14,1.1,5.,4.2)]],S,.61,K)
   # Recessed shoulders with nickel trims running back to the main deck.
   for u in (0.,1.):
    B([(y,d*x,z,w,h) for y,x,z,w,h in [(35+u,13,8.4,2.4-u,1.8+.2*u),(44,15,9.1,3.1-u,2.2+.35*u),(53,16,10.7,3.3-u,2.6+.46*u),(66,17,12.85,3.5-u,3.+.43*u),(78,17,13.,3.1-u,2.7+.36*u)]],G if u else K,.57,S)
   self.rigid=True
   # Tapered collar under the rear lip. Its two bevels follow the inside curvature.
   for m,t,v in [(S,1.,.255),(G,.52,.19)]:
    rows=[]
    for j in range(43):
     f=.093+.629*j/42
     height=(6.42 if t==1. else 7.21)*(1.-(j/42)**2*.86)
     w=(.167-.092*j/42)*t
     D=14.2-9.4*f**1.42
     row=[]
     for a,h in [(-1.,.57),(-.87,1.),(.86,1.),(1.,.61),(1.,-.38),(-1.,-.38)]:
      u=v+w*a
      row.append(self.point(d*f,u,-D*(.66+.375*u)-height*h))
     rows.append(row)
    self.skin(rows,[K if t==1 else S,m,m,K,K,K],K)
   self.rigid=False
 def bow(self):
  self.keep=set();self.bridge();self.rigid=True
  K,A,M,W,L,R=self.crease,self.slate,self.shellgrey,self.white,self.silver,self.red
  band=self.stripe
  # Cross-section runs from the rear lip to the foremost crest, undercut, and lower flange.
  vlist=sorted(set([round(i/40,5) for i in range(41)]+[.018,.04,.045,.244,.248,.579,.583,.872,.877,.951,.963,.981,.992]))
  cuts=[.0,.163,.167,.293,.297,band-.046,band-.031,band,band+.098,band+.12,band+.136,.704,.709,.829,.833,.902,.931,.966,.984,1.]
  span=(.165,.295,.7065,.831);ribs=(.246,.581,.8745)
  cuts.extend(t+r for t in span for r in (-.00096,.00096))
  vlist=sorted(set(vlist+[t+r for t in ribs for r in (-.001,.001)]))
  cuts=sorted(cuts+[-x for x in cuts if x>0])
  ul=[]
  for a,c in zip(cuts,cuts[1:]):
   N=math.ceil((c-a)*100)
   ul.extend([a+(c-a)*k/N for k in range(N)])
  ul.append(1.)
  last=None
  for i,u in enumerate(ul):
   f=abs(u);zdrop=max(0.,(f-.984)/.016)
   thick=14.2-9.4*f**1.42
   prof=[]
   for t in vlist:
    h=-(.74 if t==0 else 0)-zdrop*.33
    if t>.981:h-=min(1.42,.25*thick)*((t-.981)/.019)**1.6
    # Narrow V shoulders lead into real dark channels.
    groove=min(abs(f-x) for x in span)
    if f>=.163 or t<.55:groove=min(groove,min(abs(t-x) for x in ribs))
    h-=.042*max(0.,min(1.,(.00194-groove)/.00131))
    prof.append((t,h))
   edge=[(1.003,-min(2.13,thick*.34)), (1.002,-thick*.408),(.991,-thick*.463),(.975,-thick*.471),(.969,-thick*.636),(.989,-thick*.651),(.988,-thick*.814),(.973,-thick*.89),(.948,-thick*.97)]
   bottom=[(.91-.86*k/28,-thick*(1.01-.33*k/28)) for k in range(29)]
   prof+=edge+bottom+[(.026,-thick*.669),(.005,-thick*.581),(-.004,-min(3.01,.50*thick)),(-.004,-1.22)]
   row=[self.vertex(self.point(u,t,h)) for t,h in prof]
   if last:
    a=abs((ul[i-1]+u)*.5)
    for j,(v,h) in enumerate(prof):
     t=(prof[j-1][0]+v)/2
     mat=K;smooth=False
     if 0<j<len(vlist):
      smooth=(t>.018 and t<.981)
      mat=W if a<.165 else (M if a<.70 else W)
      if a<.294 and t<.246:mat=M
      if .829<a<.966:mat=M
      if t<.040:mat=A
      if t>.951:mat=L if t<.981 else A
      if band<a<band+.098 or .902<a<.931:mat=R
      if band-.046<a<band-.031 or band+.098<a<band+.12:mat=self.ceramic
      if min(abs(a-x) for x in span)<.0011 or (min(abs(t-x) for x in ribs)<.0011 and (a>.163 or t<.55)):mat=K
      if a>.984:mat=A
     elif j>=len(vlist):
      b0=j-len(vlist)
      if b0<9:mat=[L,M,A,K,K,K,A,L,A][b0]
      elif b0<38:
       mat=47 if .19<t<.74 else A;smooth=True
       if band<a<band+.098 and t>.66:mat=R
       if a>.96 or .704<a<.709:mat=K
      else:mat=[9,L,A,K][b0-38]
     face=self.bm.faces.new((last[j-1],last[j],row[j],row[j-1]))
     face.material_index=mat;face.smooth=smooth
   else:self.face(row[::-1],A)
   last=row
  self.face(last,A)
  # Small engraved hatches, dark pockets and service latches at the swept tips.
  for d in (-1,1):
   def fit(u,t,h):return self.point(d*u,t,h)
   def inset(u,t,hw,hl,base,thick,mat):
    self.panel(u,t,base,hw,hl,thick,mat,min(hw,hl)*.36,.0011,mat,axis=fit)
   for j in range(5):
    u=.734+j*.0162
    inset(u,.343,.0048,.040,-.15,.278,K)
    inset(u,.343,.0023,.035,.044,.12,L)
   for x in (.204,.264):
    inset(x,.165,.012,.029,-.083,.148,47)
   inset(.866,.645,.021,.035,-.11,.253,A)
   inset(.866,.645,.014,.016,.09,.121,28)
   for k in (0,1,2,4,5,6,7,10,11):
    u=.209+.0178*k
    def rim(x,r,h):
     f=abs(x);T=14.2-9.4*f**1.42
     return self.point(d*x,.972+h,-T*r)
    self.panel(u,.552,-.009,.0059,.021,.019,28 if k not in (2,5,10) else 3,.004,.001,9,axis=rim)
   for u,t in ((.225,.713),(.636,.36),(.799,.731)):
    inset(u,t,.020,.011,-.079,.178,A)
    for j in range(3):inset(u-.015+j*.012,t,.0031,.006,-.075,.246,self.ceramic if j!=2 else R)
    for j in (1,2):inset(u-.018+.004*j,t-.013*j-.005,.024-.004*j,.0025,-.075,.159,A)
   for u in (.313,.681,.816):
    for t in (.221,.56,.848):
     inset(u,t,.006,.008,-.09,.158,K)
     inset(u,t,.003,.004,.047,.063,L)
   # Radial seams terminate in paired black registration marks.
   for u in (.326,.679,.791):
    for v in (.27,.842):
     inset(u,v,.009,.004,-.084,.146,K)
  self.emblem()
 def emblem(self):
  # Low relief stencils, draped across the surface. Reading direction faces the bow.
  def stamp(x,y,h):
   return self.point(-x/self.width,.733-(y-.355*abs(x))/92,.075+h)
  def ink(x,y,w,l,mat):
   self.panel(x,y,-.169,w,l,.201,mat,.137,.027,mat,axis=stamp)
  M=self.mark
  for idx,num in enumerate('%02d'%self.n):
   x=(idx-.5)*8.64
   for s0 in {'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd'}[num]:
    dx,y,w,l={'a':(0,5.54,2.91,.63),'d':(0,-5.54,2.91,.63),'g':(0,0,2.81,.60),'f':(-3.16,2.86,.63,2.35),'e':(-3.16,-2.86,.63,2.35),'b':(3.16,2.86,.63,2.35),'c':(3.16,-2.86,.63,2.35)}[s0]
    ink(x+dx,y,w,l,M)
   if num=='1':ink(x+1.74,5.55,1.22,.62,M)
  def emblem(x,y,h):return self.point(-x/self.width,.397-y/94,.089+h)
  for k in range(3):
   a=tau*k/3
   pts=[(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)) for u,v in [(0,7.67),(-3.23,2.48),(-1.47,2.48),(0,4.24),(1.47,2.48),(3.23,2.48)]]
   self.shell([[emblem(x,y,h) for x,y in pts] for h in (-.31,.074)],M)
  # Split at the ridge to keep the red centre flush with both faces.
  rings=[]
  for h in (-.24,.082):
   row=[self.vertex(emblem(1.67*cos(tau*k/40),1.67*sin(tau*k/40),h)) for k in range(40)]
   center=self.vertex(emblem(0.,0.,h))
   for k in range(40):self.face((center,row[k-1],row[k]),self.red)
   rings.append(row)
  a,c=rings
  for k in range(40):self.face((a[k-1],a[k],c[k],c[k-1]),self.red)
 def build(self):
  self.clear()
  f0=len(self.bm.faces);self.keel()
  self.zone=self.o.vertex_groups.new(name='舰艏 · 后掠拱盾').index
  self.bow();self.shorten()
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces)[f0:])
  self.finish()
def new_finish(name,c,metal,rough):
 mt=b.data.materials.new('护卫舰 · '+name);mt.use_nodes=True;nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
 q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.342
 co=new('ShaderNodeTexCoord');co.location=(-1280,390)
 noise=new('ShaderNodeTexNoise');noise.location=(-1050,390);noise.inputs['Scale'].default_value=.83;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.61
 ln(co.outputs['Object'],noise.inputs[0])
 ramp=new('ShaderNodeValToRGB');ramp.location=(-768,423);ln(noise.outputs[0],ramp.inputs[0])
 for e,m,f in zip(ramp.color_ramp.elements,[.936,1.058],[.22,.81]):e.position=f;e.color=(*(z*m for z in c),1)
 ln(ramp.outputs[0],q['Base Color'])
 remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.275;remap.inputs[2].default_value=.704;remap.inputs[3].default_value=rough-.032;remap.inputs[4].default_value=rough+.041
 remap.location=(-490,92);ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
 bevel=new('ShaderNodeBevel');bevel.location=(-388,-206);bevel.samples=3;bevel.inputs['Radius'].default_value=.042*S;ln(bevel.outputs[0],q['Normal'])
 return mt
Jpaint=[new_finish(*arg) for arg in [
 ('烟灰钛',(.204,.224,.253),.64,.41),('灰白陶金',(.33,.353,.379),.58,.417),('舰队朱红',(.324,.03,.013),.34,.456),
 ('钢青',(.091,.119,.151),.596,.433),('拉丝镍边',(.324,.345,.383),.724,.34),('深槽',(.013,.022,.034),.392,.57),
 ('深色舷号',(.022,.034,.052),.241,.50),('陶瓷识别条',(.714,.702,.648),.225,.41)]]
for j_idx in J_ESC:Mantle(j_idx).build()
s['修订说明']='三体舰队 · 8 艘护卫舰，前段缩短两成、尖脊前盾整体后移、后腹甲收束'

def j_return():
 if objects.get('护卫舰 · 行星反照'):return
 g=b.data.collections.new('护卫舰 · 下壳受光')
 for i in J_ESC:g.objects.link(vessels[i])
 lamp=b.data.lights.new('护卫舰 · 行星反照','SUN')
 lamp.energy=2.37;lamp.angle=radians(58);lamp.color=(.82,.891,1.)
 ob=objects.new(lamp.name,lamp);s.collection.objects.link(ob)
 ob.rotation_euler=Vector((.24,-.70,-1)).to_track_quat('Z','Y').to_euler()
 ob.light_linking.receiver_collection=g
j_return()
# end JE


jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# JE to JF. Lift the outer ends, keeping the central shield and the shortened body fixed.
def shallow_arch(i,span,rise):
 p=Fold(i)
 zone=next(g.index for g in p.o.vertex_groups if '后掠拱盾' in g.name)
 inv=p.ax.inverted()
 count=0
 for v in p.bm.verts:
  if zone not in v[p.layer]:continue
  pt=inv@v.co
  x=abs(pt.x)
  if x<=span*.32:continue
  # Convert local width back to the curved surface parameter, including the swept tip.
  f=x/span
  if f>.865:
   off=x-.865*span
   f=.865+2.*off/(span+math.sqrt(span*span+34.*off/(.135*.135)))
  k=min(1.,(f-.32)/.68)
  dz=.26*(rise+29.)*k*k
  v.co+=p.ax@Vector((0.,0.,dz))
  count+=1
 assert count>10000
 print('JF',i+1,count,round((rise+29)*.26,3),flush=True)
 p.finish()
for idx,w,r in zip((1,2,3,4,10,11,12,13),(81,77,71,94,88,75,74,79),(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)):
 shallow_arch(idx,w,r)
s['修订说明']='三体舰队 · 保留收短的前段与中脊，减小 8 艘护卫舰前盾两侧的下垂幅度。'
# end JF


class KC_Optics(Panels):
 def add(self,outer,number,k):
  self.zone=self.o.vertex_groups[-1].index
  side=k%2==0
  channel=self.glass+1+k
  # Local XY follows the deck. On the flanks X points along the ship.
  sign=1 if k in (0,1) else -1
  if side:
   root=27.72
   X,Y,H=6.88,4.68,4.26
   def local(x,y,h):return (sign*(root+h),outer.location.y+x,sign*y)
  else:
   X,Y,H=(9.17,9.61,3.58) if k==1 else (9.73,9.41,4.92)
   root=27.72
   cy=outer.location.y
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

# KC. Dimensions in fleet space, positive Y points forward.
def kc_titanium(name,c,metal,rough,light=None):
 m=b.data.materials.new('预警舰 · '+name);m.use_nodes=True
 m.diffuse_color=(*c,1);q=bs(m);nt=m.node_tree;link=nt.links.new
 q['Metallic'].default_value=metal
 def node(kind,x,y):
  nd=nt.nodes.new('ShaderNode'+kind);nd.location=(x,y);return nd
 tc=node('TexCoord',-1330,200);noise=node('TexNoise',-1050,200)
 link(tc.outputs['Object'],noise.inputs[0]);noise.inputs['Scale'].default_value=.38;noise.inputs['Detail'].default_value=6
 noise.inputs['Roughness'].default_value=.67
 ramp=node('ValToRGB',-740,278);link(noise.outputs[0],ramp.inputs[0])
 for e,p,k in zip(ramp.color_ramp.elements,(.29,.71),(.81,1.167)):
  e.position=p;e.color=(*(v*k for v in c),1)
 link(ramp.outputs[0],q['Base Color'])
 rm=node('MapRange',-735,-38);link(noise.outputs[0],rm.inputs[0])
 rm.inputs[3].default_value=rough-.102;rm.inputs[4].default_value=rough+.098;link(rm.outputs[0],q['Roughness'])
 if light:
  q['Emission Color'].default_value=(*light[:3],1);q['Emission Strength'].default_value=light[3]
 else:
  bv=node('Bevel',-374,-200);bv.samples=3;bv.inputs['Radius'].default_value=.063*S;link(bv.outputs[0],q['Normal'])
 return m
kc_mats=[kc_titanium(*a) for a in [
 ('钛黑',(.018,.023,.034),.46,.47),('暗部结构钢',(.062,.076,.097),.71,.434),
 ('岩灰合金',(.112,.131,.162),.61,.414),('镍灰护板',(.203,.219,.249),.66,.395),
 ('雾银陶瓷',(.362,.378,.403),.46,.421),('磨光镍',(.408,.416,.44),.83,.285),
 ('旧铜',(.289,.154,.081),.69,.385),('舰队朱红',(.31,.037,.012),.37,.42),
 ('雾白丝印',(.634,.619,.584),.22,.48),('钴蓝镜面',(.021,.073,.174),.61,.221,(.005,.085,.62,2.8)),
 ('蓝白端灯',(.076,.336,.72),.22,.243,(.097,.42,1.,7.6)),('琥珀指示',(.35,.11,.034),.41,.31,(1.,.29,.055,2.4))]]
def kc_flow():
 mat=b.data.materials.new('预警舰 · 舰艏蓝色流光');mat.use_nodes=True
 mat.diffuse_color=(.01,.27,1,1)
 nt=mat.node_tree;nt.nodes.clear();link=nt.links.new
 def node(kind,x,y):
  o=nt.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
 tex=node('TexCoord',-1200,180);v=node('SeparateXYZ',-985,180);link(tex.outputs['Object'],v.inputs[0])
 phase=node('Value',-740,-125);phase.name='Blue Phase';phase.label='根部至尖端 · 90 帧'
 phase.outputs[0].driver_add('default_value').driver.expression='(frame-820)/90.0+210.0/76.0-0.5'
 scale=node('Math',-750,180);scale.operation='DIVIDE';scale.inputs[1].default_value=76.;link(v.outputs['Y'],scale.inputs[0])
 # Evaluate in the hull's local Y. The phase wraps continuously across every window.
 sub=node('Math',-536,180);sub.operation='SUBTRACT';link(scale.outputs[0],sub.inputs[0]);link(phase.outputs[0],sub.inputs[1])
 frac=node('Math',-346,180);frac.operation='FRACT';link(sub.outputs[0],frac.inputs[0])
 ramp=node('ValToRGB',-132,190);link(frac.outputs[0],ramp.inputs[0])
 cr=ramp.color_ramp;cr.interpolation='EASE'
 cr.elements[0].color=cr.elements[1].color=(.0009,.021,.132,1)
 for f,col in [(.056,(.0014,.036,.21)),(.19,(.002,.088,.48)),(.305,(.003,.205,.83)),(.387,(.013,.424,1.32)),(.465,(.187,.802,1.98)),(.5,(.42,1.02,2.33)),(.544,(.073,.558,1.74)),(.596,(.002,.097,.56)),(.64,(.0009,.021,.132))]:
  cr.elements.new(f).color=(*col,1)
 em=node('Emission',182,190);em.inputs[1].default_value=6.75;link(ramp.outputs[0],em.inputs[0])
 link(em.outputs[0],node('OutputMaterial',407,190).inputs[0]);return mat
kc_pulse=kc_flow()


class AxialHull(KC_Optics):
 def __init__(self,n):
  self.n=n;self.radar=objects['Radar.%d'%n];self.mid=self.radar.location.y
  self.radar['环阵后倾角度']=0.
  for ring in (self.radar,objects['Array.%d'%n]):
   assert ring.rotation_mode=='YXZ'
   ring.rotation_euler.x=0.
   ring.rotation_euler.z=0.
  ob=self.radar.parent
  super().__init__(ob)
  self.bm.clear();self.layer=self.bm.verts.layers.deform.verify()
  ob.vertex_groups[0].name='01 · 穿环中轴与桁架'
  self.zone=0
  m=ob.data.materials
  self.glass=len(m)-5
  assert '玻璃' in m[self.glass].name
  self.drive=next(i for i,mt in enumerate(m) if '双推进' in mt.name)
  self.pal=list(range(len(m),len(m)+len(kc_mats)))
  for mt in kc_mats:m.append(mt)
  self.glow=len(m);m.append(kc_pulse)
 def group(self,name):
  self.zone=self.o.vertex_groups.new(name=name).index
 def plate(self,fn,xy,z,h,m,lip=None,r=.19):
  # Chamfered plates on an arbitrary local plane. XY is a convex outline.
  if sum(u*w-v*t for (u,v),(t,w) in zip(xy,xy[1:]+xy[:1]))<0:xy=xy[::-1]
  r=min(h*.38,r);delta=[]
  for j,p in enumerate(xy):
   a=Vector(p)-Vector(xy[j-1]);c=Vector(xy[(j+1)%len(xy)])-Vector(p)
   u=Vector((-a.y,a.x)).normalized();v=Vector((-c.y,c.x)).normalized()
   delta.append((u+v)/max(.22,1+u.dot(v)))
  self.shell([[fn(x+w*d.x,y+w*d.y,z+t) for (x,y),d in zip(xy,delta)] for t,w in ((0,r),(r,0),(h-r,0),(h,r))],m,lip)
 def turning(self,rows,m,x=0,z=0,N=48,smooth=True):
  last=None
  for i,(y,r) in enumerate(rows):
   row=[self.vertex((x+r*cos(j*tau/N),y,z-r*sin(j*tau/N))) for j in range(N)]
   if last:
    for j in range(N):
     f=self.bm.faces.new((last[j-1],last[j],row[j],row[j-1]))
     f.material_index=m[i-1] if isinstance(m,list) else m
     f.smooth=smooth and abs(rows[i-1][0]-y)>abs(rows[i-1][1]-r)*1.6
   else:self.face(row[::-1],m[0] if isinstance(m,list) else m)
   last=row
  self.face(row,m[-1] if isinstance(m,list) else m)
 def collar(self,y,r,w,m,x=0,z=0,N=48,c=.42):
  c=min(c,w*.32,r*.23)
  self.turning([(y-w/2,r-c),(y-w/2+c,r),(y+w/2-c,r),(y+w/2,r-c)],m,x,z,N)
 def arc(self,y0,y1,r0,r1,a,span,m,edge,N=8,x=0,z=0,bev=.27):
  t=min(bev,(r1-r0)*.36,(y1-y0)*.33)
  self.shell([[(x+r*cos(ang),y,z+r*sin(ang)) for y,r in [(y0+t,r0),(y1-t,r0),(y1,r0+t),(y1,r1-t),(y1-t,r1),(y0+t,r1),(y0,r1-t),(y0,r0+t)]] for ang in [a+span*(j/N-.5) for j in range(N+1)]],m,edge)
 def belt(self,y0,y1,r0,r1,N,m,edge,offset=0,fill=.96):
  for j in range(N):self.arc(y0,y1,r0,r1,offset+j*tau/N,tau/N*fill,m[j%len(m)] if isinstance(m,list) else m,edge)
 def block(self,fn,x,y,z,w,l,h,m,c=.35,r=.11,e=None):
  self.panel(x,y,z,w,l,h,m,c,r,e,axis=fn)
 def core(self):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal;U=self.mid
  self.turning([(-70,22),(-41,24),(-31,22),(14,22),(24,26),(41,26)],A)
  for y,w,r,m in [(-43,7,29,G),(-37,3,27,L),(-34,2,26,A),(-29,6,26,G),(11,3,26,L),(16,6,29,A),(21,4.6,31,M)]:
   self.collar(y,r,w,m)
  self.belt(-44,-37.6,28.4,31.3,16,[M,G,G],A)
  self.belt(14,19,28,31.5,16,[G,M],K)
  # Open diamond truss between the two bearing flanges.
  for y0,y1 in [(-34,U-8.1),(U+8.1,15.3)]:
   for y in (y0,y1):self.collar(y,31,1.25,A)
   for j in range(24):
    def p(k,y,r=30.4):return (r*cos(tau*k/24),y,r*sin(tau*k/24))
    self.strut(p(j,y0),p(j+1,y1),.586,G)
    self.strut(p(j,y1),p(j+1,y0),.49,A)
    if j%2==0:self.strut(p(j,y0,25),p(j,y1,25),.97,C if j%6==0 else M)
  self.collar(U,27.87,16.51,G,N=64)
  self.belt(U-7.5,U+7.5,27.1,29.8,16,[G,A,G],K)
  for k in range(4):
   a=k*pi/2
   for d in (-1,1):
    self.arc(U-6.26,U+6.26,29.1,30.3,a+d*.47,.18,M,A)
    self.arc(U-4.11,U+4.11,30.1,30.45,a+d*.47,.045,C,K)
 def stamp(self,fn,cy,z,r,base,paint):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  # Small fleet mark, low-relief stencil and red centre.
  for k in range(3):
   t=tau*k/3
   vs=[(cy+r*(u*cos(t)-v*sin(t)),z+r*(u*sin(t)+v*cos(t))) for u,v in [(0,1),(-.445,.265),(-.213,.265),(0,.588),(.213,.265),(.445,.265)]]
   self.shell([[fn(u,v,base+h) for u,v in vs] for h in (-.064,.058)],paint)
  self.strut(fn(cy,z,base-.093),fn(cy,z,base+.097),r*.14,R,16)
 def digits(self,fn,x,z,r,h,mat):
  for k,ch in enumerate(str(self.n)):
   for part in {'2':'abged','0':'abcdef','1':'bc'}[ch]:
    u,v,w,l=dict(a=(0,2.41,1.46,.242),b=(1.43,1.21,.246,1.062),c=(1.43,-1.21,.246,1.062),d=(0,-2.41,1.46,.242),e=(-1.43,-1.21,.246,1.062),f=(-1.43,1.21,.246,1.062),g=(0,0,1.41,.219))[part]
    self.block(fn,x+(u+4.41*(k-.5))*r,z+v*r,h-.062,w*r,l*r,.117,mat,.033,.013)
 def cabin(self):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  P=self.block;Q=self.plate
  self.group('02 · 前舱与折面侧甲')
  self.turning([(19,24),(25,29.4),(31,31),(50,31),(72,28.7),(92,23.4),(106,17),(112,15)],A,N=16,smooth=False)
  self.belt(22.8,30.3,27.5,32.35,16,[G,M,G,A],A,pi/16)
  self.collar(31.6,32.25,1.44,L,N=32)
  for d in (-1,1):
   # Raised cheek plates with a machined perimeter over an undercut recess.
   def flank(y,z,h):return (d*(33.6-.185*(y-36)+h),y,z)
   def face(y,z,h):return flank(65+d*(y-65),z,h)
   Q(flank,[(29,-8),(37,-13.5),(69,-13.5),(98,-10),(104,-6),(104,6),(94,10),(48,13),(34,11),(29,8)],-9,9.2,A,K,.83)
   Q(flank,[(33,-8),(38,-10.6),(72,-10.6),(99,-7.85),(101,5),(95,8.4),(43,10.8),(33,8)],-.38,1.13,K,G,.235)
   Q(flank,[(34,-7.45),(38,-9.8),(47,-9.8),(47,9.73),(39,9.45),(34,7.46)],.45,1.62,M,L)
   for k in [-1,1]:
    P(flank,39,4.18*k,1.9,3.7,1.38,.56,A)
    P(flank,38.48,4.18*k,2.32,3.22,.82,.44,G)
    P(flank,57,k*9.88,.38,9,.26,.78,L)
   Q(flank,[(47.47,-9.51),(72,-9.51),(76,-6.75),(76,7.97),(47.47,9.68)],.38,1.65,G,M)
   Q(flank,[(76.42,-8.31),(89.7,-7.28),(92,-3.76),(92,6.96),(76.42,7.92)],.39,1.52,G,M)
   self.stamp(face,65-5*d,.49,4.43,2.03,I)
   self.digits(face,65+4.86*d,.49,.76,2.03,I)
   for j in range(3):
    P(flank,50.4,-4.88+j*4.96,1.91,1.34,2.02,.44,M)
    P(flank,82.1,-4.36+j*4.51,1.79,4.6,1.79,.51,A if j==1 else M)
    for k in range(4):P(flank,79.21+1.8*k,-4.36+j*4.51,2.17,.31,1.24,.31,G)
   for j,(u,w) in enumerate([(54.68,2.1),(60.93,3.81),(66.92,1.82),(71.3,2.11)]):
    P(flank,u,-6.76,1.93,w,1.06,.32,A,.27,.07)
    P(flank,u,-6.76,2.17,w-.25,.63,.28,M if j!=1 else G)
    if j==1:
     for l in range(5):P(flank,u-2.67+1.33*l,-6.76,2.37,.38,.36,.19,I if l in (1,2,3) else C)
   P(flank,65,4.71,1.89,.094,3.65,.22,A)
   P(flank,65,-5.96,1.89,.094,3.46,.22,A)
   for a,w in [(54,2.5),(62,4.4),(71,2.25)]:
    P(flank,a,7.04,1.92,w,.56,.28,A)
    for j in range(int(w)):P(flank,a-w+.84+1.54*j,7.06,2.16,.56,.153,.078,I)
   P(flank,94.74,.26,.54,4.36,6.32,1.57,A,1.43,.23,L)
   P(flank,95.3,.26,1.96,2.69,4.91,.61,K,1.24,.14,M)
   P(flank,95.3,.26,2.48,1.67,3.33,.39,B,.91)
   for k in [-1,1]:P(flank,95.3+.67*k,.26,2.77,.273,2.63,.27,F)
   for j in (36.87,45.3,74,88):
    for k in (-1,1):
     v=5.38 if j>72 else 7.55
     self.strut(flank(j,v*k,1.63),flank(j,v*k,2.19),.345,L,10)
   # Crown and keel carry recessed tracks, lit insets and tapered facets.
   def deck(y,x,h):return (x,y,d*(34.4-.112*(y-42)+h))
   Q(deck,[(29,-7.2),(43,-14.7),(76,-13),(100,-6.7),(104,6.2),(78,12.9),(43,14.7),(29,7.2)],-13.7,12.4,G,A,.52)
   Q(deck,[(36,-8),(46,-13.1),(71,-12.1),(90,-6),(90,6),(71,12.1),(46,13.1),(36,8)],-2.1,2.52,M if d>0 else G,A,.47)
   P(deck,62,0,.22,18.14,5.39,.78,A,1.24,.21,L)
   for j in range(8):P(deck,47+j*4.12,0,.91,1.36,4.82,.59,G if j!=5 else M)
   for k in (-1,1):
    P(deck,60,8.71*k,.24,12.83,.79,.68,L)
    def slope(y,u,h):
     r=32.84-.172*(y-38)+h
     return (k*(r+.707*u)*.707,y,d*(r-.707*u)*.707)
    Q(slope,[(28,-6.81),(39,-10.5),(76,-10.4),(98,-6.33),(99,5.67),(63,11.28),(36,10.4),(28,6.4)],-7.5,8.58,A,K,.52)
    Q(slope,[(30,-5),(38,-9.54),(50,-9.54),(44,9.11),(34,8.51),(30,4.45)],.71,1.96,M if d>0 else G,L)
    Q(slope,[(50.54,-9.45),(75,-9.45),(87,-6.32),(81,6.53),(45,9.15)],.57,2.69,W if d>0 else G,M,.36)
    Q(slope,[(87.59,-6.25),(96,-5.22),(97,4.39),(81.63,6.49)],.77,1.63,M,A)
    P(slope,63,0,3.13,13.57,3.08,.47,G if d>0 else A,.68)
    P(slope,62.81,0,3.51,12.64,2.52,.336,K,.55)
    for j in range(6):P(slope,53.51+3.42*j,0,3.76,1.32,1.91,.52,M if d>0 else G)
    P(slope,74.21,0,3.71,1.31,1.9,.42,R)
    self.strut(slope(37,9.16,1.8),slope(86,7.16,1.12),.61,L,12)
    # Secondary flanges. Fine lines follow the rake of the upper and lower armour.
    for lo,hi in [(33,38),(38.26,40),(40.24,45)]:
     P(slope,(lo+hi)/2,-.64,2.49,(hi-lo)/2,3.78,.51,G,.35,.088,A)
    for j in range(3):
     P(slope,35.48,-2.65+j*1.88,2.92,1.61,.4,.29,A)
    for u in (-1,1):
     P(slope,64,u*5.14,3.08,12.93,.177,.34,G)
     P(slope,55.41,u*6.14,3.14,2.38,.32,.21,L)
     P(slope,71.71,u*6.14,3.14,3.77,.32,.21,M)
     for j in range(3):
      P(slope,59.29+j*1.24,u*6.11,3.14,.351,.29,.21,C if j==2 else A)
     P(slope,89.14,u*3.39,2.31,2.47,.87,.37,A)
     for j in range(4):P(slope,87.81+.92*j,u*3.39,2.58,.19,.54,.25,L)
    # Small triangulated stringers in the unplated channel.
    for y0,y1 in ((36,46),(46,55),(55,66),(66,80)):

     def rail(y,v):
      return (k*(33.6-.185*(y-36)-4.21-v*3.4),y,d*(11.07-.046*(y-36)+7.85*v))
     self.strut(rail(y0,0),rail(y1,1),.43,G)
     self.strut(rail(y0,1),rail(y1,0),.34,M)
     self.strut(rail(y0,1),rail(y1,1),.61,A)
     if y0==36:self.strut(rail(y0,0),rail(y0,1),.81,A)
    P(deck,38,k*3.66,.22,1.54,1.11,.69,A)
    P(deck,38,k*3.66,.81,.84,.729,.26,C)

 def fork(self):
  self.group('03 · 双叉舰艏与探针')
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  P=self.block;Q=self.plate
  self.turning([(98,17),(105,18),(109,18),(112,14),(118,12.9),(124,13.7),(130,10.5),(138,10),(144,7),(155,6),(163,4.5)], [G,M,A,G,A,M,G,A,A,G])
  for y,r,w,m in [(104,20,3,A),(107.8,19.3,3.8,L),(111.4,17.9,2.5,G),(116,14.3,2,L),(123,14.7,2,M),(130,11.34,1.5,A),(136,11.46,3,L),(142,8.93,2,M),(155,6.3,2,L),(161,5.6,1.9,G)]:
   self.collar(y,r,w,m)
  self.belt(104,110,18.71,20.35,12,[M,W,M],G)
  self.belt(118,122,12.21,14.69,12,[G,A],L,0,.83)
  self.belt(146,152,5.8,7.82,8,[A,G],M)
  for d in (-1,1):
   def blade(y,z,h):return (h,y,d*z)
   # Open fork, with separate polished outer bevels, deep inner rails and tapered tips.
   Q(blade,[(128,13),(144,5.4),(167,5.4),(232,9.5),(239,12.5),(240,15),(236,16.7),(151,19.72),(137,17.5)],-5.21,10.42,A,G,.52)
   Q(blade,[(129,16.4),(142,12.5),(161,12.5),(235,13.16),(239,15.51),(235,18.94),(150,21.49),(134,20.12)],-6.54,13.08,M,L,.44)
   Q(blade,[(135,11.8),(143,4.6),(162,4.6),(178,6.93),(169,10.5),(141,11.8)],-6.85,13.7,G,A,.34)
   for k in (-1,1):
    def skin(y,z,h):return (k*h,y,d*z)
    Q(skin,[(130.4,16.55),(143,13.18),(158,13.21),(152.52,20.6),(134.62,19.37)],6.29,.92,W,M)
    Q(skin,[(158.83,13.21),(188,13.54),(194,19.57),(153.28,20.54)],6.29,.92,W,L)
    Q(skin,[(189,13.54),(232,13.93),(235,17.97),(194.79,19.52)],6.29,.92,M,L)
    for j in range(3):P(skin,197.9+j*2.32,16.62,7.11,.62,1.69,.23,R if j==0 else W)
    def number(u,v,h):return skin(214+u*k,v*d,h)
    self.digits(number,0,16.47*d,.647,7.21,I)
    for j in range(-3,11):
     y=180+j*4.83
     z0=9.86+.031*(y-180)
     P(skin,y,z0,4.94,2.09,1.278,.74,G,.29,.09,A)
     P(skin,y,z0,5.51,1.92,1.087,.341,K,.21,.065,L)
     P(skin,y,z0,5.79,1.739,.874,.219,self.glow,.18,.061,B)
    self.strut(skin(170,6.62,4.1),skin(233,10.2,4.1),.59,L,10)
    for j in range(7):
     y=185+j*7
     P(skin,y,6.37+.06*(y-185),2.45,.41,1.27,1.28,M)
   self.turning([(144,4.62),(151,4.62),(153,3.96),(174,3.51),(179,3.08)],G,0,d*5.43,28)
   for y,r,w,m in [(151,5,1.4,L),(156,4.64,2.3,A),(169,4.21,1.48,L),(176,3.92,2.61,M)]:
    self.collar(y,r,w,m,0,d*5.43,32)
   self.turning([(177,1.84),(188,1.41),(225,.87),(246,.58),(250,.23)],L,0,d*9.14,20)
   for k in (-1,1):
    def top(y,x,h):return (x,y,d*(21.49-.03*(y-150)+h))
    for left,right in [(145,162),(162.33,185),(185.33,189),(189.32,209),(209.3,229)]:
     P(top,(left+right)/2,k*3.01,-.57,(right-left)/2,2.66,.89,M if left<185 else G,.57,.155,A)
    for j in range(7):
     P(top,150+1.37*j,k*3.01,.19,.346,1.74,.34,A)
    def outside(y,z,h):return (k*h,y,d*z)
    P(outside,174,15.32,7.13,12.51,.184,.22,G)
    P(outside,177,16.81,7.14,6.72,.53,.19,M)
    for j in range(3):P(outside,161.94+1.63*j,16.86,7.12,.43,.59,.26,G)
    for u in (141,155,183,229):P(outside,u,15.5,7.06,.59,.59,.27,L)
   for j in range(7):self.collar(183+j*8,1.74-j*.106,1.02,A,0,d*9.14,20)
   self.collar(242,1.09,1.94,M,0,d*9.14,16)
 def stern(self):
  self.group('04 · 后舱与外露管组')
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  P=self.block;Q=self.plate
  self.turning([(-156,33),(-147,42),(-122,45),(-105,44),(-78,38),(-51,32),(-44,24)],A,N=20,smooth=False)
  for y,r,w,m in [(-146,43,6,G),(-132,45,3.3,M),(-119,46,5,G),(-105,44.5,2.71,L),(-87,41.2,6,G),(-70,38.32,4.45,M),(-50,32.5,5.23,G)]:
   self.collar(y,r,w,m,N=40)
  for a,c,r0,r1 in [(-142,-135,42,45),(-128,-121,44,47),(-113,-108,42,45.55),(-101,-90,39,43),(-81,-73,37,40.21),(-65,-54,32,36)]:
   self.belt(a,c,r0,r1,16,[G,A,M,G],A,pi/16,.91)
  for d in (-1,1):
   def fin(y,z,h):return (h,y,d*z)
   Q(fin,[(-180,58),(-147,31),(-112,32),(-85,41),(-99,51),(-166,64),(-180,64)],-13.8,27.6,G,A,.83)
   Q(fin,[(-181,62),(-147,53),(-90,45),(-95,51),(-173,66),(-181,66)],-15,30,M,L,.65)
   for k in (-1,1):
    def vane(y,z,h):return (k*h,y,d*z)
    Q(vane,[(-177,60),(-145,36),(-125,39),(-137,51),(-172,62)],13.3,1.16,W,M)
    Q(vane,[(-144,54),(-111,50),(-115,54),(-149,60)],14.71,.94,G,L)
    P(vane,-150,50,13.56,5.1,1.98,1.59,A)
    for j in range(4):P(vane,-153+j*1.94,50,14.96,.41,1.48,.41,M)
    # Four swept shoulders and armoured casing around each conduit.
    def rib(y,x,h):return (k*(35.25-.101*(y+109)+x*.685+h*.707),y,d*(32.41-.101*(y+109)-x*.685+h*.707))
    Q(rib,[(-151,-6),(-143,-13),(-92,-13),(-64,-5),(-69,10),(-132,14),(-148,8)],-14.2,15.27,A,G,.86)
    for j,(y0,y1) in enumerate([(-146,-131),(-130,-115),(-114,-110),(-109,-86),(-85,-72)]):
     ww=7 if j in (0,4) else 10.6
     P(rib,(y0+y1)/2,0,.67,(y1-y0)/2,ww,2.04,[G,G,R,M,G][j],.97,.24,M)
     if j==2:continue
     P(rib,(y0+y1)/2,0,2.57,(y1-y0)*.398,ww*.65,.58,A,.68)
     if j==3:
      for u in range(9):
       y=y0+3+2.07*u
       P(rib,y,0,3.03,.59,ww*.521,.54,G,.26,.1,M)
     else:
      for u in range(3):
       P(rib,(y0+y1)/2,(u-1)*ww*.396,3.02,(y1-y0)*.302,ww*.145,.41,G if j!=1 else M)
     for e in (-1,1):
      P(rib,(y0+y1)/2,e*ww*.826,2.54,(y1-y0)*.37,.33,.33,A)
      for l in (y0+2.43,y1-2.43):
       self.strut(rib(l,e*ww*.826,2.68),rib(l,e*ww*.826,3.09),.33,L,10)
    x,z=40.3*k,15*d
    self.turning([(-146,8.5),(-133,11),(-103,11),(-96,9),(-83,9),(-80,6),(-59,6),(-53,5.2)],G,x,z,32)
    for y,r,w,m in [(-136,11.5,4,L),(-128,12,6,A),(-118,11.53,2.1,M),(-102,11.41,2.53,L),(-92,9.68,3,A),(-84,10,2.4,M),(-78,6.42,2,L),(-65,6.5,2.5,M),(-59,6.71,2,A)]:
     self.collar(y,r,w,m,x,z,32)
    for i in range(7):
     t=pi*i/6
     self.arc(-124,-105,10.58,11.7,t if k>0 else t+pi,.41,M,G,4,x,z)
    self.strut((x,-60,z),(30*k,-44,11*d),4.98,A,16)
    self.strut((x+9*k,-120,z+5*d),(x+7*k,-87,z+5*d),1.31,C,10)
    self.strut((x+5*k,-85,z+5*d),(30*k,-45,16*d),1.26,M,10)
    for jy in (-82,-76,-74,-69,-58):
     self.collar(jy,6.29,1.15,A,x,z,32,.18)
    for j in range(3):
     self.strut((x+k*10.05,-127,z+d*(j-1)*1.32),(x+k*10.05,-101,z+d*(j-1)*1.32),.65,M if j==0 else A)
    for u in range(4):
     P(vane,-162+2.88*u,58.6,14.76,.65,1.29,.74,G)
    Q(vane,[(-146,47),(-137,41),(-130,41),(-137,48)],14.19,.54,A,G)
    Q(vane,[(-144,46.5),(-136.7,42),(-132,42),(-137,47)],14.56,.66,M,A)
    for u in (-140,-137,-134):P(vane,u,55.33,15.54,.62,1.13,.38,L)
   def flank(y,z,h):return (d*(48-.113*(y+114)+h),y,z)
   Q(flank,[(-157,-10),(-143,-15),(-119,-9.5),(-91,-7),(-75,-4),(-78,6),(-133,13),(-156,10)],-13,13.4,A,G,.56)
   for j,(u,v) in enumerate([(-156,-143),(-142,-119),(-118,-101),(-100,-86)]):
    P(flank,(u+v)/2,0,.14,(v-u)/2,9.4-1.42*j,1.87,[G,M,G,M][j],1.56,.29,L)
    if j==1:
     self.digits(lambda y,z,h:flank(-131+y*d,z,h),0,.33,1.16,2.01,I)
    else:
     for k in range(4):P(flank,u+2.6+k*(v-u-5)/3,0,1.87,.87,5.7-j,1.07,A)
   # Secondary banks flank the centreline on both sides.
   for k in (-1,1):
    x,z=15*k,39*d
    self.turning([(-121,8),(-99,9),(-73,7),(-68,5),(-54,4.2)],M,x,z,32)
    for y,r,w in [(-118,9,4),(-107,9.51,3),(-94,9,3),(-72,7.5,4),(-61,5.6,2.5)]:
     self.collar(y,r,w,A,x,z,28)
    self.strut((x,-56,z),(11*k,-40,26*d),3.7,G,16)
  self.engines()
 def engines(self):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  self.group('05 · 双扁口推进舱')
  P=self.block
  def aft(x,z,h):return (x,-h,z)
  P(aft,0,0,133,39,27,24,G,10,1.27,A)
  P(aft,0,0,155,35.8,23.5,4.4,A,8.8,.76,L)
  for d in (-1,1):
   x=16.45*d
   # Stepped exhaust wells, using JE's original object-space light gradient.
   def loop(y,w,h,c):
    return [self.vertex((x+u,-y,-3.44+v)) for u,v in [(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c),(-w+c,-h),(w-c,-h)]]
   last=None
   for y,w,h,c,m in [(155,16.33,14.3,5,A),(164,16.27,12.5,4,G),(170,15.5,10.1,3.6,M),(171,14.6,9.3,2.9,L),(171,13.1,7.6,2.3,A),(169,12.86,7.4,2.21,K),(162,12.1,5.8,2,G),(158,11.8,5.6,2,A)]:
    row=loop(y,w,h,c)
    if last:
     for j in range(8):self.face([last[j-1],last[j],row[j],row[j-1]],m)
    else:first=row
    last=row
   for j in range(8):self.face([last[j-1],last[j],first[j],first[j-1]],K)
   P(aft,x,-3.44,158,12.1,5.72,3.9,self.drive,2.04,.28,K)
   for k in (-1,1):
    P(aft,x,-3.44+4.75*k,161,11,.34,3.32,A)
    for j in range(7):P(aft,x+(j-3)*3.57,-3.44+k*9.99,166.6,1.17,.55,2.82,G)
   P(aft,x,15,158,13.32,3.82,4.2,G,.79,.36,M)
   P(aft,x,15,162,12.2,2.94,1.05,K)
   for j in range(12):P(aft,x+(j-5.5)*1.91,15,162.8,.51,2.35,.89,M)
   for k in (-1,1):
    x0,z0=38*d,18*k
    self.turning([(-162,6.21),(-158,8.3),(-148,9.5),(-132,9)],A,x0,z0,32)
    self.collar(-157,8.82,2.2,M,x0,z0,32)
    self.collar(-162,5.47,2.72,G,x0,z0,32)
    self.collar(-163.4,4.19,1,K,x0,z0,32)
    for j in range(3):P(aft,x0,z0+(j-1)*1.38,163.7,2.49,.24,.49,C if j!=1 else T)
 def build(self):
  self.core();self.cabin();self.fork();self.stern()
  self.group('06 · 四向联动感应窗')
  for k in range(4):self.add(self.radar,self.n,k)
  # The narrow ends are drawn down from the root. Keep all layers in the same local frame.
  for v in self.bm.verts:
   x,y,z=v.co
   if y>140:
    f=min((y-140)/100,1.)
    v.co.x=x*(1-.36*f)
    v.co.z=z*(1-.218*f)+math.copysign(f*1.73,z)
   if y>23:v.co.y=23+1.076*(y-23)
   if y<-38:v.co.y=-38+1.145*(abs(y)-38)*(-1)
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces))
  print('KC',self.n,len(self.bm.verts),len(self.bm.faces),flush=True)
  self.finish()
for kc_n in (20,21):AxialHull(kc_n).build()
s['修订说明']='三体舰队 · 20、21 号预警舰中央舰体重构，双叉舰艏、轴向桁架与双推进尾舱。双环后倾 0°，沿舰体纵轴反向旋转。双叉蓝色流光每 90 帧循环。'
s.frame_set(820)



# Only the shared bow window shader changes. The KC animation driver is kept intact.
def kd_color():
 mat=b.data.materials['预警舰 · 舰艏蓝色流光']
 nt=mat.node_tree;link=nt.links.new
 assert all(b.data.objects[n].data.materials[-1]==mat for n in ('Watch','Watch.001'))
 mat.diffuse_color=(.002,.51,1.,1)
 v=next(n for n in nt.nodes if n.type=='SEPXYZ')
 ramp=next(n for n in nt.nodes if n.type=='VALTORGB')
 em=next(n for n in nt.nodes if n.type=='EMISSION')
 out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
 em.location=(955,160);out.location=(1170,160)
 def fill(r,colors):
  cr=r.color_ramp;cr.interpolation='EASE'
  while len(cr.elements)>2:cr.elements.remove(cr.elements[1])
  cr.elements[0].color=cr.elements[1].color=(*colors[0][1],1)
  for t,c in colors[1:]:cr.elements.new(t).color=(*c,1)
 # Blue tail, electric cyan shoulder and narrow icy crest.
 ramp.label='钴蓝底色与电蓝光峰'
 fill(ramp,[(0,(0,.039,.169)),(.09,(0,.06,.193)),(.238,(0,.131,.213)),
  (.35,(0,.227,.232)),(.428,(0,.338,.315)),(.48,(0,.452,.408)),
  (.5,(.003,.78,1.04)),(.518,(0,.46,.55)),(.55,(0,.104,.323)),(.618,(0,.039,.169))])
 def node(kind,x,y):
  nd=nt.nodes.new('ShaderNode'+kind);nd.location=(x,y);return nd
 def connect(a,sock):
  if isinstance(a,(int,float)):sock.default_value=a
  else:link(a,sock)
 def op(kind,a,c,x,y):
  nd=node('Math',x,y);nd.operation=kind
  connect(a,nd.inputs[0]);connect(c,nd.inputs[1]);return nd.outputs[0]
 # Measure signed distance across a pane in the existing tapered local frame.
 y=op('SUBTRACT',v.outputs['Y'],23,-1120,-480)
 dy=op('MULTIPLY',y,1/1.076,-937,-480)
 t=op('SUBTRACT',dy,117,-751,-480)
 z=op('MULTIPLY_ADD',t,.031,-563,-370);z.node.inputs[2].default_value=8.62
 scale=op('MULTIPLY_ADD',t,-.00218,-563,-570);scale.node.inputs[2].default_value=1
 dz=op('MULTIPLY',t,.0173,-563,-770)
 s1=op('MULTIPLY_ADD',z,scale,-371,-370);link(dz,s1.node.inputs[2])
 az=op('ABSOLUTE',v.outputs['Z'],0,-371,-600)
 depth=op('SUBTRACT',az,s1,-175,-370)
 gap=op('ABSOLUTE',depth,0,13,-370)
 u=op('DIVIDE',gap,scale,203,-370)
 gradient=node('ValToRGB',393,-225);gradient.label='横向亮芯和蓝色边缘'
 link(u,gradient.inputs[0])
 fill(gradient,[(0,(.66,2.58,2.28)),(.089,(.56,2.1,2.11)),(.245,(.23,1.19,.952)),(.55,(.16,.532,.912)),(.812,(.09,.136,.88)),(.928,(.09,.26,.74))])
 gradient.color_ramp.elements[-1].color=(.09,.22,.58,1)
 mix=node('MixRGB',720,120);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.use_clamp=False
 link(ramp.outputs[0],mix.inputs[1]);link(gradient.outputs[0],mix.inputs[2]);link(mix.outputs[0],em.inputs[0])
 path=node('LightPath',409,-590)
 power=op('MULTIPLY_ADD',path.outputs['Is Camera Ray'],-39.6,725,-291)
 power.node.inputs[2].default_value=48.
 power.node.label='蓝光反射 · 灯窗亮度'
 link(power,em.inputs[1])
kd_color()
s['修订说明']=s['修订说明']+' KD · 舰艏流光增强电蓝色与青色，保留 90 帧周期。'


# KE. Translate the two freely suspended rings together in their common parent's frame.
for ke_id,ke_home in [(20,-7.),(21,-9.)]:
 ke_outer=objects['Radar.%d'%ke_id]
 ke_inner=objects['Array.%d'%ke_id]
 assert ke_outer.parent==ke_inner.parent
 for ke_ob in (ke_outer,ke_inner):
  assert abs(ke_ob.location.y-ke_home)<1e-5 and abs(ke_ob.rotation_euler.x)<1e-6
  ke_ob.location.y=ke_home+24.
s.frame_set(820)
s['修订说明']='三体舰队 · 20、21 号预警舰内外环沿舰体纵轴向前平移 24。保持 0° 后倾、双环反转和舰艏蓝色流光。'


stepsave("KE-rebuilt")
