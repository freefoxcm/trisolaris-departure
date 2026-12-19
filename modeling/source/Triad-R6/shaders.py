from optics import *
# Distances use the nozzle's local frame. All animated channels use Blender's simple expressions.
def parameter(drv,key):
 v=drv.variables.new();v.name='gain';v.type='SINGLE_PROP'
 trg=v.targets[0];trg.id_type='SCENE';trg.id=b.context.scene;trg.data_path='["'+key+'"]'
 return drv
class Shader:
 def __init__(self,name):
  self.m=b.data.materials.new('R6  /  '+name);self.m.use_nodes=True
  self.nt=self.m.node_tree;self.nt.nodes.clear()
  self.levels={};self.rows={}
 def get(self,t,*args,**kwargs):
  a=self.nt.nodes.new('ShaderNode'+t)
  for n,x in enumerate(args):
   if x is not None:self.wire(a.inputs[n],x)
  for n,x in kwargs.items():self.wire(a.inputs[n],x)
  return a
 def wire(self,s,x):
  if hasattr(x,'node'):self.nt.links.new(x,s)
  else:s.default_value=x
 def math(self,op,*args):
  n=self.get('Math');n.operation=op
  for j,v in enumerate(args):self.wire(n.inputs[j],v)
  return n.outputs[0]
 def add(self,a,c):return self.math('ADD',a,c)
 def sub(self,a,c):return self.math('SUBTRACT',a,c)
 def mul(self,a,*args):
  for v in args:a=self.math('MULTIPLY',a,v)
  return a
 def sq(self,a):return self.mul(a,a)
 def phase(self,name,speed,shift):
  n=self.get('Value');n.name=n.label=name
  a=n.outputs[0];a.driver_add('default_value').driver.expression=f'(frame-1)*{speed:.9f}/60+{shift:.8f}'
  return a
 def adjust(self,key):
  n=self.get('Value');n.name=n.label=key
  a=n.outputs[0];a.default_value=1
  parameter(a.driver_add('default_value').driver,key).expression='gain'
  return a
 def ramp(self,v,knots):
  n=self.get('ValToRGB',v);r=n.color_ramp
  for i,(p,c) in enumerate(knots):
   e=r.elements[i] if i<2 else r.elements.new(p)
   e.position=p;e.color=(*(c if isinstance(c,tuple) else [c]*3),1)
  return n.outputs[0]
 def done(self,node,volume=False):
  out=self.get('OutputMaterial');self.wire(out.inputs['Volume' if volume else 'Surface'],node.outputs[0])
  def visit(n,d):
   if self.levels.get(n,-1)>=d:return
   self.levels[n]=d
   for pin in n.inputs:
    if pin.is_linked:visit(pin.links[0].from_node,d+1)
  visit(out,0)
  for n,d in self.levels.items():
   row=self.rows.get(d,0);n.location=(-245*d,-row);self.rows[d]=row+(396 if n.type in ['TEX_NOISE','VALTORGB','BSDF_PRINCIPLED'] else 225)
  return self.m
def jet(i,scale):
 g=Shader(['烬脊 · 蓝焰','双港 · 蓝焰','垂翼 · 蓝焰'][i])
 t=g.phase('尾流 · 秒',1,0)
 xyz=g.get('TexCoord').outputs['Object']
 x,y,z=g.get('SeparateXYZ',xyz).outputs
 u=g.mul(y,-1)
 seed=g.get('ObjectInfo').outputs['Color']
 seed=g.get('SeparateXYZ',seed).outputs[0]
 scroll=g.add(g.mul(seed,27.43),g.mul(t,g.add(-2.34,g.mul(seed,-1.973))))
 uv=g.get('CombineXYZ',g.mul(x,5.91),g.add(g.mul(u,7.33 if i==1 else 5.91),scroll),g.mul(z,5.91)).outputs[0]
 n=g.get('TexNoise');n.noise_dimensions='4D';g.wire(n.inputs['Vector'],uv);g.wire(n.inputs['W'],g.mul(t,1.56));n.inputs['Scale'].default_value=1.11;n.inputs['Detail'].default_value=3.6;n.inputs['Roughness'].default_value=.64
 noise=n.outputs[0]
 wisps=g.get('TexNoise')
 wisps.noise_dimensions='4D';g.wire(wisps.inputs['Vector'],uv);g.wire(wisps.inputs['W'],g.mul(t,1.09));wisps.inputs['Scale'].default_value=.474;wisps.inputs['Detail'].default_value=4
 wa=wisps.outputs[0]
 l=g.add(.017,g.mul(1.967,noise))
 wave=g.math('SINE',g.add(g.mul(g.add(17.16,g.mul(11.3,seed)),u),g.add(g.mul(t,-3.142),g.mul(5,seed))))
 eddy=g.get('TexNoise');eddy.noise_dimensions='4D'
 wind=g.get('CombineXYZ',g.mul(x,3.216),g.add(g.mul(g.add(6.3,g.mul(seed,4.78)),u),scroll),g.mul(z,3.216)).outputs[0]
 g.wire(eddy.inputs['Vector'],wind);g.wire(eddy.inputs['W'],g.add(t,seed));eddy.inputs['Scale'].default_value=.59;eddy.inputs['Detail'].default_value=3
 tint=eddy.outputs['Color']
 qx,qz,dense=g.get('SeparateXYZ',tint).outputs
 f=g.math('SINE',g.mul(u,3.06))
 shift=g.add(g.mul(.973,u,g.sub(wa,.495)),g.mul(f,.724,g.sub(qx,.49)))
 x=g.add(x,shift);z=g.add(z,g.mul(.682,f,g.sub(qz,.494)))
 waist=g.add(.468,g.mul(.181,g.sub(1,u)),)
 waist=g.mul(waist,g.add(.933,g.mul(.062,wave)))
 waist=g.add(waist,g.mul(.057,g.math('EXPONENT',g.mul(u,-17))))
 rad=g.math('DIVIDE',g.add(g.sq(x),g.sq(z)),g.mul(g.sq(waist),l))
 core=g.math('EXPONENT',g.mul(rad,-4.96))
 mist=g.math('EXPONENT',g.mul(rad,-1.395))
 ripple=g.math('SINE',g.add(g.mul(g.add(30.21,g.mul(22.9,seed)),u),g.add(g.mul(-8.5,t),g.mul(6.28,seed))))
 fade=g.add(g.sub(1,u),g.mul(g.sub(wa,.52),g.mul(u,1.13)))
 fall=g.mul(g.math('POWER',g.math('MAXIMUM',0,fade),1.49),g.math('MINIMUM',1,g.mul(8,g.sub(1,u))))
 gust=g.math('MAXIMUM',.059,g.add(1,g.mul(g.sub(dense,.495),3.33)))
 pulse=g.mul(g.add(.892,g.mul(.136,ripple)),gust)
 breakup=g.add(.855,g.mul(.23,g.math('SINE',g.add(g.mul(19.51,seed),g.mul(u,g.add(11.5,g.mul(seed,12.9)))))))
 velvet=g.mul(g.math('EXPONENT',g.mul(-6.85,g.add(g.sq(x),g.sq(z)))),g.math('EXPONENT',g.mul(-18.26,u)),.91)
 strength=g.mul(breakup,g.add(g.mul(core,.873),g.mul(mist,.236)),fall,pulse,g.sq(l),g.mul(wa,2.126 if i==2 else 1.943),1.26/scale,g.adjust('尾焰亮度'),g.add(.816,g.mul(.471,seed)))
 # A smooth, diffuse afterglow takes over at the terminus of the filaments.
 w=g.math('SMOOTH_MIN',1.,g.mul(1.284,u),.11)
 veil=g.mul(g.math('EXPONENT',g.mul(-7.36,g.add(g.sq(x),g.sq(z)))),g.math('POWER',g.sub(1,u),1.41),.609/scale,g.nt.nodes['尾焰亮度'].outputs[0])
 strength=g.add(g.mul(strength,g.sub(1,g.mul(w,w,.876))),g.mul(veil,w,w))
 strength=g.add(strength,g.mul(velvet,g.nt.nodes['尾焰亮度'].outputs[0],1/scale))
 col=g.ramp(g.add(g.mul(.95,u),g.mul(.343,rad)),[(0,(.214,.687,1)),(.959,(.034,.133,.376)),(.088,(.094,.516,1)),(.24,(.036,.314,1)),(.561,(.032,.196,.677))])
 return g.done(g.get('Emission',col,strength),True)
def ribbon(i):
 g=Shader(['烬脊 · 琥珀脉冲','双港 · 炽金回路','垂翼 · 冰蓝扫光'][i])
 attr=g.get('Attribute');attr.attribute_name='R6_Path'
 u,phase,gain=g.get('SeparateXYZ',attr.outputs['Vector']).outputs
 t=g.phase('流光 · 扫描',1/2,[.743,.795,.749][i])
 trail=g.math('FRACT',g.sub(t,g.add(u,phase)))
 peak=g.ramp(trail,[(0,.161),(.999,.027),(.043,.914),(.119,.719),(.202,.332),(.395,.062),(.76,.024),(.989,.026)])
 base=[(1,.182,.022),(.789,.152,.043),(.014,.319,.938)][i]
 tint=[(1,.438,.068),(1,.341,.073),(.139,.651,1)][i]
 color=g.ramp(peak,[(0,base),(.976,tint),(.54,[(1,.299,.017),(1,.225,.031),(.041,.583,1)][i])])
 flux=g.mul(g.add([.55,.317,.451][i],g.mul(peak,[10.71,11.22,11.36][i])),gain,g.adjust('流光亮度'))
 coat=g.get('BsdfPrincipled');g.wire(coat.inputs['Base Color'],(*[a*.074 for a in base],1));g.wire(coat.inputs['Emission Color'],color);g.wire(coat.inputs['Emission Strength'],flux)
 coat.inputs['Metallic'].default_value=.41;coat.inputs['Roughness'].default_value=.187;coat.inputs['Coat Weight'].default_value=.76
 g.m.diffuse_color=(*base,1)
 return g.done(coat)
