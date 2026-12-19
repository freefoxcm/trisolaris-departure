# Old fleet root also carried spill lights outside the ship hierarchies.
for ob in list(s.objects):
 if ob.type!='LIGHT' or ob.data.type=='SUN':continue
 d=ob.data
 if d.energy>1e8 or ob.parent==O['Mothership'].parent:
  print('legacy illumination reset',ob.name,d.energy,flush=True)
  if d.energy>1e8:d.energy/=25000000
  if d.type=='AREA':
   d.size/=5000
   if d.shape in ('RECTANGLE','ELLIPSE'):d.size_y/=5000
  else:d.shadow_soft_size/=5000
  # These fixtures are superseded by the metre-scale Dawn work lights.
  if ob.parent==O['Mothership'].parent:ob.hide_render=True
assert max(a.data.energy for a in s.objects if a.type=='LIGHT' and not a.hide_render)<1e7
for a in s.objects:
 if a.type=='CAMERA' and a.name.startswith('03 · 羽翼'):a.data.lens=36
for n in s.compositing_node_group.nodes:
 if n.type=='GLARE':
  for name in ['Strength','Threshold']:
   if name in n.inputs:print('glare',name,n.inputs[name].default_value,flush=True)
  n.inputs['Strength'].default_value=.14;n.inputs['Threshold'].default_value=3.1
# Irregular drape and hanging lower edge, leave the strap contact intact.
ob=O['屏风 / 蓝帆布与斜向垂褶'];me=ob.data
a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);a=a.reshape(-1,3);x,y,z=a.T.copy()
u=(x-x.min())/np.ptp(x);v=(z.max()-z)/np.ptp(z)
env=np.clip(v*5,0,1)*(1-.97*np.exp(-((v-.51)/.155)**2)*np.clip((u-.57)*5,0,1))
a[:,0]+=env*(.087*np.sin(u*15+3*v)+.071*np.cos(u*7+6*v)+.017*np.sin(71*u+11*v))
a[:,1]+=env*(.11*np.cos(u*19+v*8)+.038*np.sin(31*u-12*v)+.009*np.sin(106*u+v*21))
a[:,2]+=env*(v**1.6*(.102*np.sin(25*u+2*v)+.056*np.cos(47*u-3*v))+.021*np.sin(67*u+14*v))
me.vertices.foreach_set('co',np.ascontiguousarray(a).ravel());me.update()
mat=next(m for m in b.data.materials if '磨亮的树脂地坪' in m.name)
nt=mat.node_tree;p=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
def elem(ty,x,y):
 n=nt.nodes.new('ShaderNode'+ty);n.location=(x,y);return n
def wire(x,v):
 if hasattr(v,'node'):nt.links.new(v,x)
 else:x.default_value=v
def op(code,a,c):
 n=elem('Math',-1400+len(nt.nodes)*9,-1880);n.operation=code;wire(n.inputs[0],a);wire(n.inputs[1],c);return n.outputs[0]
co=elem('TexCoord',-2150,-1720).outputs['Object'];sep=elem('SeparateXYZ',-1860,-1720);wire(sep.inputs[0],co)
x,y,_=sep.outputs
side=op('ADD',x,op('MULTIPLY',.049,op('MULTIPLY',op('SUBTRACT',y,446),op('SUBTRACT',y,446))))
left=op('ABSOLUTE',op('SUBTRACT',side,83.918),0)
right=op('ABSOLUTE',op('SUBTRACT',side,85.455),0)
mask=op('MINIMUM',left,right)
track=elem('MapRange',-795,-2020);wire(track.inputs[0],mask);track.inputs[1].default_value=.023;track.inputs[2].default_value=.067;track.inputs[3].default_value=1;track.inputs[4].default_value=0
noise=elem('TexNoise',-1400,-2370);wire(noise.inputs['Vector'],co);noise.inputs['Scale'].default_value=2.7;noise.inputs['Detail'].default_value=5.4
wear=op('MULTIPLY',track.outputs[0],noise.outputs[0]);mask=op('ADD',op('MULTIPLY',wear,-.163),op('MULTIPLY',noise.outputs[0],.126))
sock=p.inputs['Roughness'];wire(sock,op('ADD',sock.links[0].from_socket,mask))
col=p.inputs['Base Color'];mix=elem('MixRGB',-368,-1522);wire(mix.inputs[0],op('MULTIPLY',.49,wear));wire(mix.inputs[1],col.links[0].from_socket);mix.inputs[2].default_value=(.033,.029,.025,1);wire(col,mix.outputs[0])
