from forge import *
swatches={'lightwell':((.174,.311,.4),.687,.37),'burnt':((.174,.123,.085),.682,.412),
'ironpaint':((.067,.078,.091),.326,.552),'ashpaint':((.111,.122,.136),.389,.56),'temper':((.138,.096,.081),.831,.374),
'cinder':((.083,.054,.041),.82,.488),'patina':((.136,.096,.072),.77,.397),'cobalt':((.082,.098,.122),.673,.496),
'graphite':((.061,.071,.086),.6,.442),'slate':((.134,.151,.169),.498,.498),'dust':((.265,.266,.255),.41,.488),
'pipe':((.188,.172,.157),.79,.439),'alloy':((.281,.304,.331),.769,.471),'edge':((.245,.268,.292),.78,.478),
'gap':((.011,.013,.016),.38,.545),'dark':((.034,.04,.047),.74,.397),'glass':((.014,.032,.048),.53,.16),
'honey':((.056,.027,.013),.26,.115),'tarnish':((.218,.127,.059),.76,.376),'bronze':((.35,.208,.081),.754,.389),
'oxide':((.394,.046,.018),.168,.543),'ochre':((.73,.306,.042),.5,.412),'bone':((.617,.593,.514),.265,.528),
'shell':((.431,.464,.484),.28,.522),'ceramic':((.548,.551,.535),.27,.47),'frost':((.38,.449,.52),.41,.488),
'repair':((.207,.235,.259),.38,.499),'stencil':((.746,.684,.529),.17,.52)}
lamps={'cold':((.173,.417,.714),2.4),'low':((.093,.237,.39),.918),'warm':((1,.525,.203),5.2),'amber':((1,.248,.032),3.06),'ice':((.252,.686,1),6.3),'blue':((.064,.423,1),2.1),'hot':((.681,.853,1),8.0)}
def rgb(c):return tuple(c)+(1.,)
def mult(c,v):return [a*v for a in c]
class Nodes:
 def __init__(self,mt):
  self.n=mt.node_tree.nodes;self.link=mt.node_tree.links.new
 def make(self,key,x,y):
  n=self.n.new('ShaderNode'+key);n.location=(x,y);return n
 def assign(self,s,v):
  if hasattr(v,'node'):self.link(v,s)
  else:s.default_value=v
 def proc(self,uv,scale,detail,rough,x,y):
  m=self.make('TexNoise',x,y)
  self.link(uv,m.inputs[0]);m.inputs['Scale'].default_value=scale;m.inputs['Detail'].default_value=detail;m.inputs['Roughness'].default_value=rough
  return m.outputs[0]
 def grad(self,f,keys,x,y):
  m=self.make('ValToRGB',x,y);c=m.color_ramp
  c.elements[0].position=0;c.elements[1].position=1
  for j,(pos,v) in enumerate(keys):
   e=c.elements[j] if j<2 else c.elements.new(pos)
   e.position=pos;e.color=rgb(v if isinstance(v,(list,tuple)) else [v]*3)
  self.link(f,m.inputs[0]);return m.outputs[0]
 def mix(self,f,a,c,x,y,mode='MIX'):
  m=self.make('MixRGB',x,y);m.blend_type=mode
  for s,v in zip(m.inputs,[f,a,c]):self.assign(s,v)
  return m.outputs[0]
 def math(self,op,a,c,x,y):
  m=self.make('Math',x,y);m.operation=op;self.assign(m.inputs[0],a);self.assign(m.inputs[1],c)
  return m.outputs[0]
 def scale(self,uv,v,x,y):
  m=self.make('VectorMath',x,y);m.operation='MULTIPLY';self.link(uv,m.inputs[0]);m.inputs[1].default_value=v
  return m.outputs[0]
def palette():
 out={}
 for name in [*swatches,*lamps]:
  M=out[name]=b.data.materials.new('TRI   /   '+name)
  M.use_nodes=True
  g=Nodes(M);q=g.n.get('Principled BSDF');s=q.inputs
  if name in lamps:
   c,e=lamps[name];s['Base Color'].default_value=rgb(c);s['Emission Color'].default_value=rgb(c);s['Emission Strength'].default_value=e
   M.diffuse_color=rgb(c);continue
  c,metal,rough=swatches[name]
  if name in ('oxide','shell','ceramic','frost','graphite','bone','ironpaint','ashpaint'):s['Specular IOR Level'].default_value=.272
  s['Metallic'].default_value=metal;M.diffuse_color=rgb(c)
  uv=g.make('TexCoord',-1790,420).outputs['Object']
  grain={'oxide':(.62,3,.53),'shell':(.117,5,.689),'ceramic':(.093,4,.663),'bone':(.059,5,.67),'frost':(.183,4,.56),'slate':(.56,6,.704)}
  grain.update(ironpaint=(.473,4,.578),ashpaint=(.402,3,.564))
  cloud=g.proc(uv,*grain.get(name,(.249,5,.707)),-1330,820)
  brushed=g.proc(g.scale(uv,(1.7,.203,1.1),-1560,240),2.44,5,.676,-1330,360)
  fine=g.proc(uv,8.83,3,.645,-1330,-70)
  paint=g.grad(cloud,[(.284,mult(c,.823)),(.672,mult(c,1.078)),(.475,mult(c,.893)),(.497,mult(c,.961))],-990,805)
  scratches=g.grad(brushed,[(.275,.55),(.714,1.17),(.399,.75),(.43,.96)],-945,475)
  albedo=g.mix(.22 if name in grain else .476,paint,scratches,-616,688,'MULTIPLY')
  wear=g.math('ADD',g.math('MULTIPLY',fine,.63,-948,40),g.math('MULTIPLY',brushed,.37,-954,-140),-758,70)
  chips=g.grad(wear,[(.292,.84),(.327,0.),(.671,0.),(.727,.78)],-542,251)
  alt=(.232,.18,.126) if metal<.62 else (.332,.338,.339)
  col=g.mix(chips,albedo,rgb(alt),-218,646)
  # Dirt collects in occluded seams while the rubbed edges catch grazing light.
  ao=g.make('AmbientOcclusion',-1440,-950);ao.inputs['Distance'].default_value=1.63;ao.samples=4
  basin=g.math('MULTIPLY',ao.outputs['AO'],g.math('ADD',.47,brushed,-1100,-1040),-825,-830)
  mask=g.grad(basin,[(.17,.894),(.97,0.),(.62,.491),(.756,.026)],-578,-830)
  oxide=g.mix(mask,col,rgb(mult(c,.101) if metal>.7 else (.068,.043,.028)),-90,524)
  # Translucent carbon deposits streak aft along the hull.
  pat=g.proc(g.scale(uv,(1.6,.116,1.33),-1550,-1310),.56,4,.608,-1240,-1310)
  faded=g.grad(pat,[(.221,.751),(.408,0.),(.345,.146)],-961,-1310)
  base=g.mix(faded,oxide,rgb((.068,.052,.047)),-27,236)
  # Use actual panel coordinates to weather seams and corners.
  panel=g.make('Attribute',-2100,-530);panel.attribute_name='panel_space'
  sep=g.make('SeparateXYZ',-1840,-512);g.link(panel.outputs['Vector'],sep.inputs[0])
  ux,vy=[g.math('ABSOLUTE',sep.outputs[j],0,-1690,-461-172*j) for j in range(2)]
  field=g.math('MAXIMUM',ux,vy,-1462,-432)
  ripple=g.math('MULTIPLY',.32,g.math('SUBTRACT',brushed,.5,-1417,-609),-1170,-555)
  fray=g.math('ADD',field,ripple,-983,-421)
  patina=g.grad(fray,[(.823,0.),(.997,.281),(.951,.046)],-811,-417)
  ground=g.mix(patina,base,rgb((.033,.024,.019)),76,544)
  burnish=g.grad(fray,[(.975,0.),(.999,.449),(.993,.091)],-513,-490)
  flake=g.mix(burnish,ground,rgb((.274,.227,.178) if metal>.57 else (.147,.116,.09)),273,489)
  g.link(flake,s['Base Color'])
  r=g.grad(brushed,[(.264,rough+.13),(.712,rough-.057)],-478,-61)
  g.link(g.mix(burnish,g.mix(mask,r,rgb((.643,.643,.643)),-66,-86),rgb((.323,.323,.323)),141,-83),s['Roughness'])
  q.location=(588,551)
  g.n['Material Output'].location=(1004,551)
  m=g.make('Bump',-206,-270);m.inputs['Strength'].default_value=.209;m.inputs['Distance'].default_value=.015
  g.link(wear,m.inputs['Height']);g.link(m.outputs[0],s['Normal'])
  if name in ('lightwell','burnt'):
   s['Emission Color'].default_value=rgb((.039,.233,.379) if name=='lightwell' else (.207,.084,.039))
   s['Emission Strength'].default_value=.237 if name=='lightwell' else .143
  if name in ('glass','honey'):
   s['Coat Weight'].default_value=.77;s['Coat Roughness'].default_value=.092
   s['Transmission Weight'].default_value=.369
   if name=='honey':s['Emission Color'].default_value=(1,.276,.037,1);s['Emission Strength'].default_value=.163
 return out
def sky(s):
 world=b.data.worlds.new('深空 · 星野');s.world=world;world.use_nodes=True
 g=Nodes(world);uv=g.make('TexCoord',-1140,0).outputs['Normal']
 color=rgb((.0024,.0046,.008))
 for i,(freq,power) in enumerate([(97,1.6),(316,.37)]):
  v=g.make('TexVoronoi',-860,400-460*i);v.inputs['Scale'].default_value=freq;g.link(uv,v.inputs[0])
  stars=g.grad(v.outputs[0],[(0,(power*.7,power*.78,power)),(.036 if i==0 else .054,0)],-577,457-435*i)
  color=g.mix(1.,color,stars,-281+i*190,420-i*260,'ADD')
 # Soft indirect skylight comes from the luminous earthward hemisphere.
 n=g.make('SeparateXYZ',-729,-831);g.link(uv,n.inputs[0])
 nd=g.math('MULTIPLY',n.outputs['Z'],-1,-544,-880)
 skyfill=g.grad(nd,[(0,(.081,.091,.117)),(.95,(.311,.419,.571))],-306,-779)
 view=g.make('LightPath',-766,-1159)
 result=g.mix(view.outputs['Is Camera Ray'],skyfill,color,156,-70)
 g.link(result,g.n['Background'].inputs[0])
def globe(s):
 # Spherical cloud deck with a limb brightened by grazing-angle scattering.
 r=6.2e6
 cen=V((-.92e6,-.56e6,-6.743e6))
 b.ops.mesh.primitive_uv_sphere_add(segments=512,ring_count=256,radius=r,location=cen)
 obj=b.context.object;obj.name='行星 · 云海'
 for f in obj.data.polygons:f.use_smooth=True
 M=b.data.materials.new('行星 · 风暴带');M.use_nodes=True;obj.data.materials.append(M)
 g=Nodes(M);uv=g.make('TexCoord',-1460,420).outputs['Generated']
 q=g.n['Principled BSDF'].inputs
 n=g.proc(uv,32,9,.648,-1220,420)
 n2=g.proc(uv,146,7,.674,-1220,0)
 f=g.math('ADD',n,g.math('MULTIPLY',n2,.32,-972,0),-791,260)
 a=g.grad(f,[(.523,(.003,.012,.032)),(.788,(.21,.24,.27)),(.643,(.008,.033,.072)),(.676,(.046,.081,.124))],-576,546)
 rim=g.make('LayerWeight',-948,-300).outputs['Facing']
 tint=g.grad(rim,[(.44,(.003,.014,.029)),(1.,(.24,.608,1.3)),(.74,(.028,.11,.242)),(.94,(.094,.36,.723))],-557,-230)
 g.link(a,q['Base Color']);q['Roughness'].default_value=.69
 g.link(tint,q['Emission Color']);q['Emission Strength'].default_value=.391
 g.link(g.mix(1,a,tint,-224,558,'ADD'),q['Base Color'])
def rig(s):
 sky(s);globe(s)
 def sun(label,eye,c,energy,angle):
  data=b.data.lights.new(label,'SUN');data.energy=energy;data.color=c;data.angle=radians(angle)
  o=b.data.objects.new(label,data);s.collection.objects.link(o);o.location=V(eye).normalized()*211;o.rotation_euler=V(eye).to_track_quat('Z','Y').to_euler()
 sun('恒星 · 左后',(-1.83,-3.77,2.24),(1,.878,.714),5.11,4.74)
 sun('蓝色天光',(1.7,2,-1.12),(.46,.692,1),1.18,64)
 sun('云海边光',(1.31,-2.32,-.56),(.713,.837,1),1.15,18)
 sun('云顶反照',(-2.4,.6,-1.5),(.496,.706,1),1.27,78)
 sun('行星反射',(-1.6,2.2,2.6),(.62,.799,1),1.21,53)
 s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.28
 s.use_nodes=True;g=b.data.node_groups.new('光学散射','CompositorNodeTree');s.compositing_node_group=g
 g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 a=g.nodes.new('CompositorNodeRLayers');h=g.nodes.new('CompositorNodeGlare');h.inputs[1].default_value='Fog Glow'
 h.inputs['Strength'].default_value=.43
 out=g.nodes.new('NodeGroupOutput');g.links.new(a.outputs[0],h.inputs[0]);g.links.new(h.outputs[0],out.inputs[0])
