# The base coat remains continuous across the tower. A proximity field concentrates
# abrasion under fittings and in the trolley path, in hull coordinates.
def localwear(name,c0,spots,color0,k0):
 m=finish(name,c0,.414,.493,.78)
 t=m.node_tree;L=t.links.new
 bs=t.nodes.get('Principled BSDF')
 def nn(ty,x,y):
  a=t.nodes.new('ShaderNode'+ty);a.location=(x,y);return a
 co=nn('TexCoord',-2140,-641).outputs['Object']
 def calc(op,a,c,x,y):
  n=nn('Math',x,y);n.operation=op
  for i,o in enumerate((a,c)):
   if isinstance(o,(float,int)):n.inputs[i].default_value=o
   else:L(o,n.inputs[i])
  return n.outputs[0]
 prev=None
 for ii,(p0,r0) in enumerate(spots):
  y=-650-ii*222
  u=nn('VectorMath',-1890,y);u.operation='SUBTRACT';L(co,u.inputs[0]);u.inputs[1].default_value=p0
  sc=nn('VectorMath',-1660,y);sc.operation='MULTIPLY';sc.inputs[1].default_value=tuple(1/r for r in r0);L(u.outputs[0],sc.inputs[0])
  l=nn('VectorMath',-1440,y);l.operation='LENGTH';L(sc.outputs[0],l.inputs[0])
  dist=l.outputs['Value']
  prev=dist if prev is None else calc('MINIMUM',dist,prev,-1150,y)
 fade=calc('MAXIMUM',calc('SUBTRACT',1,prev,-948,-835),0,-736,-835)
 nz=nn('TexNoise',-1230,-540);nz.inputs['Scale'].default_value=k0;nz.inputs['Detail'].default_value=6;nz.inputs['Roughness'].default_value=.751;L(co,nz.inputs[0])
 fac=calc('MULTIPLY',fade,calc('MULTIPLY',calc('MAXIMUM',calc('SUBTRACT',nz.outputs[0],.37,-982,-417),0,-743,-419),3.13,-543,-441),-316,-609)
 mix=nn('MixRGB',202,472);L(bs.inputs[0].links[0].from_socket,mix.inputs[1]);L(fac,mix.inputs[0]);mix.inputs[2].default_value=(*color0,1);L(mix.outputs[0],bs.inputs[0])
 return m
bulk=localwear('塔颈熏灰',(.12,.144,.163),[((0,-123.63,66.35),(100,5.4,3.76)),((0,-134.32,59.54),(100,5.11,1.97)),((0,-128,55.4),(100,4.14,1.93))],(.026,.027,.029),1.62)
letterwall=localwear('旧漆检修区',(.096,.119,.136),[((0,-123,64.42),(100,1.7,2.6)),((0,-131,60.42),(100,2.2,1.69))],(.039,.041,.036),3.02)
foot=localwear('平台钛裙',(.111,.134,.149),[((0,-130.67,53.47),(100,5.01,1.56)),((0,-139.76,53.39),(100,2.57,.853)),((0,-115.1,51.92),(100,2.44,1.02))],(.221,.173,.116),2.77)
tread=localwear('步道擦痕',(.132,.144,.166),[((0,-129.6,53.51),(100,6.6,1.47)),((0,-138,53.48),(100,2.1,.81))],(.31,.261,.21),4.73)
skinmetal=finish('平齐检查盖',(.162,.186,.21),.46,.46,.85)
