from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r3'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('shaders')
s=s.replace("g.mul(x,6.31)","g.mul(x,5.91)").replace("g.mul(z,6.31)","g.mul(z,5.91)").replace("g.mul(u,4.87)","g.mul(u,5.91)")
s=s.replace("shift=g.mul(.413,u,g.sub(wa,.51))","""eddy=g.get('TexNoise');eddy.noise_dimensions='4D'
 wind=g.get('CombineXYZ',g.mul(x,3.216),g.add(g.mul(7.31,u),scroll),g.mul(z,3.216)).outputs[0]
 g.wire(eddy.inputs['Vector'],wind);g.wire(eddy.inputs['W'],g.add(t,seed));eddy.inputs['Scale'].default_value=.59;eddy.inputs['Detail'].default_value=3
 tint=eddy.outputs['Color']
 qx,qz,dense=g.get('SeparateXYZ',tint).outputs
 f=g.math('SINE',g.mul(u,3.06))
 shift=g.add(g.mul(.822,u,g.sub(wa,.495)),g.mul(f,.619,g.sub(qx,.49)))""")
s=s.replace("g.mul(.396,u,g.sub(noise,.48))","g.mul(.687,f,g.sub(qz,.494))")
s=s.replace(" waist=g.mul(waist,g.add(.867,g.mul(.071,wave)))",""" waist=g.mul(waist,g.add(.933,g.mul(.084,wave)))
 waist=g.add(waist,g.mul(.214,g.math('EXPONENT',g.mul(u,-13))))""")
s=s.replace("pulse=g.add(.93,g.mul(.082,ripple))","""gust=g.math('MAXIMUM',.059,g.add(1,g.mul(g.sub(dense,.495),3.33)))
 pulse=g.mul(g.add(.892,g.mul(.136,ripple)),gust)""")
s=s.replace("g.mul(core,.829),g.mul(mist,.179)","g.mul(core,.997),g.mul(mist,.19)").replace('1.41/scale','1.26/scale')
put('shaders',s)
s=get('effects').replace("y-.177*r","y-.136*r").replace("r*r*5.31,r*.401","r*r*6.22,r*.411")
s=s.replace(" if i==2 and abs(x)>60:",""" # Recessed bounce next to the lip and a larger, softer light reflected by the stern.
 light(name+' · 尾部散射',col,root,(x,y-1.637*r,z+.47*r),(.048,.285,.92),r*r*16.5,r*.86,scale,.43*num,'jet')
 if i==2 and abs(x)>60:""")
s=s.replace("r*r*4.74","r*r*7.63")
s=s.replace(" plasma=[jet(i,scale)",""" for m in b.data.materials:
  if m.name.startswith('TRI   /') and m.name.split()[-1] in ['blue','hot','ice','cold']:
   p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   p.inputs['Emission Strength'].default_value*=.481 if m.name.endswith('hot') else .734
 plasma=[jet(i,scale)""")
put('effects',s)
s=get('render').replace("'反向',782","'反向',820")
put('render',s)
