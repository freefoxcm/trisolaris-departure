# Three-dimensional continuous emissivity field with axial advection and asymmetric cross-stream mixing.
flow=group('H    可关闭的三维尾流')
def jet(name,x,y,z,w,h,length,amp,phase):
 slit=not x
 m=b.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
 def node(typ,x,y,n=''):
  q=t.nodes.new('ShaderNode'+typ);q.location=(x,y);q.label=n;return q
 def plug(value,p):
  if isinstance(value,(int,float,tuple)):p.default_value=value
  else:L(value,p)
 def vec(op,a,c,x,y):
  q=node('VectorMath',x,y);q.operation=op;plug(a,q.inputs[0]);plug(c,q.inputs[1]);return q.outputs[0]
 def calc(op,a,c,x,y):
  q=node('Math',x,y);q.operation=op;plug(a,q.inputs[0]);plug(c,q.inputs[1]);return q.outputs[0]
 def mul(a,c,x,y):return calc('MULTIPLY',a,c,x,y)
 def add(a,c,x,y):return calc('ADD',a,c,x,y)
 def sq(a,x,y):return mul(a,a,x,y)
 def inv(a,c,x,y):return calc('DIVIDE',a,c,x,y)
 def rng(a,start,end,a1,b1,x,y,n=''):
  q=node('MapRange',x,y,n);q.interpolation_type='SMOOTHERSTEP';q.clamp=True
  for i,item in enumerate([a,start,end,a1,b1]):plug(item,q.inputs[i])
  return q.outputs[0]
 def noise(p,k,rough,x,y,n):
  q=node('TexNoise',x,y,n);plug(p,q.inputs[0]);q.inputs['Scale'].default_value=1;q.inputs['Detail'].default_value=k;q.inputs['Roughness'].default_value=rough
  return q.outputs
 def split(p,x,y):
  u=node('SeparateXYZ',x,y);plug(p,u.inputs[0]);return u.outputs
 p=node('TexCoord',-4080,274).outputs['Object'];p=vec('SUBTRACT',p,(x,y,z),-3850,313)
 axis=vec('MULTIPLY',p,(1/w,-1/length,1/h),-3620,415)
 cx,dist,cz=split(axis,-3410,670)
 drift=node('VectorMath',-3610,-89,'沿负 Y 流动');drift.operation='ADD';plug(p,drift.inputs[0])
 track=drift.inputs[1]
 for f in [-2,231]:
  track.default_value=(phase*7.7,f*(1.78+phase*.16),phase*4);track.keyframe_insert('default_value',frame=f)
 for curve in t.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  for key in curve.keyframe_points:key.interpolation='LINEAR'
 n0=noise(vec('MULTIPLY',drift.outputs[0],(.13,.048,.163),-3390,-52),4.8,.64,-3150,-110,'剪切层')
 n1=noise(vec('MULTIPLY',drift.outputs[0],(.417,.126,.482),-3390,-532),4.2,.635,-3140,-510,'细丝')
 n2=noise(vec('MULTIPLY',drift.outputs[0],(.962,.197,1.12),-3390,-857),3.6,.56,-3140,-901,'轴向纹理')
 # turbulent diffusion broadens envelope; far field brightness declines along flight path
 warp=rng(dist,.004,.72,.044,1.22,-2980,588,'扩散')
 shift=vec('SUBTRACT',n0[1],(.5,.5,.5),-2930,41)
 shift=vec('MULTIPLY',shift,(.67 if slit else .823,0,1.33 if slit else 1.16),-2716,57)
 shift=vec('MULTIPLY',shift,warp,-2500,88)
 small=vec('MULTIPLY',vec('SUBTRACT',n1[1],(.5,.5,.5),-2850,-404),(.105,0,.19),-2560,-328)
 off=vec('ADD',shift,small,-2290,-61)
 u,l,v=split(vec('ADD',axis,off,-2080,-20),-1880,102)
 xscale=add(mul(dist,.049 if slit else .364,-2290,744),.872,-2050,736)
 zscale=add(mul(dist,1.67 if slit else .507,-2290,459),.81,-2050,496)
 r1=sq(inv(u,xscale,-1650,654),-1430,700);r2=sq(inv(v,zscale,-1650,391),-1420,434)
 if slit:r1=sq(r1,-1230,780)
 # Broad, faint launch boundary under a tapered, turbulent core.
 def wave(a,fq,bias,i,j):
  aa=add(mul(a,fq,i,j),bias,i+195,j)
  u=node('Math',i+380,j);u.operation='SINE';plug(aa,u.inputs[0]);return u.outputs[0]
 wv=wave(dist,27+phase*2.1,.52+phase*.15,-2260,2108)
 recover=mul(wv,rng(dist,.015,.45,.36,0,-1730,1855),-1543,2110)
 width=add(1,recover,-1330,2110)
 rad=mul(add(r1,r2,-1010,630),width,-892,792)
 wide=rng(rad,.03,1.12,1,0,-744,571,'冷焰')
 corewidth=rng(dist,.013,.66,.62 if slit else .52,.095,-1030,1594)
 axiscore=rng(rad,.002,corewidth,1,0,-762,1004,'炽白芯')
 age=calc('MAXIMUM',dist,0,-1880,1105)
 fade=calc('POWER',add(mul(age,6.3 if slit else 6.12,-1660,1114),1,-1440,1109),-2.17,-1220,1091)
 fade=mul(fade,rng(dist,.354,.968,1,0,-1420,1411),-1010,1224)
 cut=rng(dist,-.036,.026,0,1,-1450,1754)
 fade=mul(fade,cut,-759,1410)
 # Fine striation travels through the field, not placed on the volume shell.
 mix=add(mul(n1[0],.58,-2260,-502),mul(n2[0],.42,-2260,-726),-1970,-622)
 ripples=rng(mix,.323,.68,.39,1.89,-1750,-568)
 clumps=rng(n0[0],.357,.65,.28,1.66,-1740,-245)
 noiseval=mul(ripples,clumps,-1480,-339)
 # Cool sheath and thin uneven longitudinal filaments
 base=add(mul(n0[0],.55,-1630,-820),mul(n2[0],.45,-1630,-1150),-1430,-956)
 strand=rng(base,.451,.652,0,1.75,-1190,-993)
 flick=mul(strand,rng(dist,.05,.42,.38,1.1,-914,-903),-686,-870)
 noiseval=add(noiseval,flick,-463,-710)
 g=add(mul(axiscore,.77,-451,1009),mul(wide,.267,-451,578),-230,776)
 taper=mul(g,fade,2,984)
 val=mul(taper,noiseval,225,687)
 inner=mul(axiscore,rng(age,.015,.279,1,0,-443,1419),-174,1302)
 power=add(mul(inner,.72,62,1340),mul(taper,.41,254,1102),490,1256)
 ramp=node('ValToRGB',732,1160,'热梯度');plug(power,ramp.inputs[0]);e=ramp.color_ramp.elements
 e[0].position=0;e[0].color=(.053,.127,.266,1);e[1].position=.92;e[1].color=(.87,.932,1,1)
 for pos,c in [(.11,(.068,.262,.598)),(.45,(.215,.52,.893)),(.74,(.631,.821,1))]:
  a1=e.new(pos);a1.color=(*c,1)
 out=node('OutputMaterial',1650,780)
 sc=node('VolumePrincipled',1220,803,'电离尾流');sc.inputs['Color'].default_value=(.23,.41,.62,1)
 plug(mul(val,.003,797,580),sc.inputs['Density'])
 plug(mul(val,amp,792,303),sc.inputs['Emission Strength']);plug(ramp.outputs[0],sc.inputs['Emission Color'])
 L(sc.outputs[0],out.inputs['Volume']);m.cycles.emission_sampling='NONE'
 box(x,y-.49*length,z,w*4.43,1.073*length,h*(8.5 if slit else 5.23),m,.83)
 o=end(name,0,flow);o.display_type='WIRE';o.visible_shadow=False
 return o
# deep, non-emissive recess and continuous upper and lower liners
for sg in (-1,1):
 hull([(-301,0,-2.1+sg*4.84,42,1.15,.42),(-297,0,-2.1+sg*3.6,40,1.36,.44),(-292,0,-2.1+sg*3.1,41,1.7,.54)],brass)
 strut((-20,-301.8,-2.1+sg*5.81),(20,-301.8,-2.1+sg*5.81),1.03,.76,iron,.22)
 light('近场回光',(0,-314,-2.1+sg*3),(0,-307,-2.1+sg*8.64),2471,(.19,.5,.91),34,2.6)
 for x in [-50,50]:
  light('溢出',(x,-315,sg*8),(x,-307,sg*21),3040,(.164,.406,.732),17,6)
end('中央长槽   /   连续热衬',.083,rear)
jet('中间   /   扁平尾流',0,-294,-2.1,21.7,5.18,107,.246,2.41)
jet('左舷   /   主尾流',-50,-292,0,14.02,14.14,148,.224,1.036)
jet('右舷   /   主尾流',50,-292,0,13.76,14.02,166,.247,4.13)
