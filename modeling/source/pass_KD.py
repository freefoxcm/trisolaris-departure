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
