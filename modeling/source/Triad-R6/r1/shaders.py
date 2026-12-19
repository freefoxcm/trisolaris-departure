from optics import *
# Distances use the nozzle's local frame. All animated channels use Blender's simple expressions.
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
 seed=g.get('ObjectInfo').outputs['Random']
 scroll=g.add(g.mul(seed,13.41),g.mul(t,-3.77))
 uv=g.get('CombineXYZ',g.mul(x,4.91),g.add(g.mul(u,3.52),scroll),g.mul(z,4.91)).outputs[0]
 n=g.get('TexNoise');n.noise_dimensions='4D';g.wire(n.inputs['Vector'],uv);g.wire(n.inputs['W'],g.mul(t,1.56));n.inputs['Scale'].default_value=1.11;n.inputs['Detail'].default_value=3.6;n.inputs['Roughness'].default_value=.64
 noise=n.outputs[0]
 l=g.add(.24,g.mul(1.48,noise))
 waist=g.add(.215,g.mul(.48,g.sub(1,u)))
 rad=g.math('DIVIDE',g.add(g.sq(x),g.sq(z)),g.mul(g.sq(waist),l))
 core=g.math('EXPONENT',g.mul(rad,-4.7))
 mist=g.math('EXPONENT',g.mul(rad,-1.81))
 ripple=g.math('SINE',g.add(g.mul(41.1,u),g.add(g.mul(-8.5,t),g.mul(6.28,seed))))
 fall=g.math('POWER',g.math('MAXIMUM',0,g.sub(1,u)),1.44)
 pulse=g.add(.93,g.mul(.19,ripple))
 strength=g.mul(g.add(g.mul(core,2.86),g.mul(mist,.532)),fall,pulse,g.sq(l),1.94/scale)
 col=g.ramp(g.add(g.mul(.95,u),g.mul(.343,rad)),[(0,(.69,.929,1)),(.959,(.022,.064,.68)),(.088,(.17,.591,1)),(.24,(.029,.308,1)),(.561,(.013,.127,1))])
 return g.done(g.get('Emission',col,strength),True)
def ribbon(i):
 g=Shader(['烬脊 · 琥珀脉冲','双港 · 炽金回路','垂翼 · 冰蓝扫光'][i])
 attr=g.get('Attribute');attr.attribute_name='R6_Path'
 u,phase,gain=g.get('SeparateXYZ',attr.outputs['Vector']).outputs
 t=g.phase('流光 · 扫描',1/2,[.217,.185,.159][i])
 trail=g.math('FRACT',g.sub(t,g.add(u,phase)))
 peak=g.ramp(trail,[(0,.161),(.999,.027),(.024,1),(.076,.701),(.158,.261),(.341,.052),(.76,.024),(.989,.026)])
 base=[(1,.14,.008),(1,.051,.006),(.014,.287,.984)][i]
 tint=[(1,.614,.21),(1,.413,.094),(.314,.884,1)][i]
 color=g.ramp(peak,[(0,base),(.976,tint),(.54,[(1,.299,.017),(1,.173,.006),(.041,.583,1)][i])])
 flux=g.mul(g.add(.61,g.mul(peak,16.71)),gain)
 coat=g.get('BsdfPrincipled');g.wire(coat.inputs['Base Color'],(*[a*.074 for a in base],1));g.wire(coat.inputs['Emission Color'],color);g.wire(coat.inputs['Emission Strength'],flux)
 coat.inputs['Metallic'].default_value=.41;coat.inputs['Roughness'].default_value=.187;coat.inputs['Coat Weight'].default_value=.76
 g.m.diffuse_color=(*base,1)
 return g.done(coat)
