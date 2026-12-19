from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r2'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('shaders')
s=s.replace('class Shader:',"""def parameter(drv,key):
 v=drv.variables.new();v.name='gain';v.type='SINGLE_PROP'
 trg=v.targets[0];trg.id_type='SCENE';trg.id=b.context.scene;trg.data_path='["'+key+'"]'
 return drv
class Shader:""")
s=s.replace(' def ramp(self,v,knots):',""" def adjust(self,key):
  n=self.get('Value');n.name=n.label=key
  a=n.outputs[0];a.default_value=1
  parameter(a.driver_add('default_value').driver,key).expression='gain'
  return a
 def ramp(self,v,knots):""")
s=s.replace("scroll=g.add(g.mul(seed,13.41),g.mul(t,-3.77))","scroll=g.add(g.mul(seed,27.43),g.mul(t,g.add(-2.34,g.mul(seed,-1.973))))")
s=s.replace("g.mul(26.8,u)","g.mul(g.add(17.16,g.mul(11.3,seed)),u)").replace("g.mul(.168,wave)","g.mul(.071,wave)").replace("g.mul(41.1,u)","g.mul(g.add(30.21,g.mul(22.9,seed)),u)").replace("g.mul(.19,ripple)","g.mul(.082,ripple)")
s=s.replace("g.add(.13,g.mul(1.814,noise))","g.add(.017,g.mul(1.967,noise))").replace("g.mul(.31,u","g.mul(.413,u").replace("g.mul(.296,u","g.mul(.396,u")
s=s.replace("g.mul(core,1.218),g.mul(mist,.27)","g.mul(core,.829),g.mul(mist,.179)").replace("g.mul(wa,2.01),1.657/scale","g.mul(wa,2.01),1.41/scale,g.adjust('尾焰亮度'),g.add(.816,g.mul(.378,seed))")
s=s.replace("(.371,.864,1)","(.214,.687,1)").replace("(.065,.506,1)","(.094,.516,1)").replace("(.017,.224,1)","(.056,.356,1)").replace("(.013,.127,1)","(.032,.196,.677)").replace("(.022,.064,.68)","(.034,.133,.376)")
s=s.replace("16.71)),gain)","17.53)),gain,g.adjust('流光亮度'))")
put('shaders',s)
s=get('effects').replace("o.scale=(r,l,r)","o.scale=(r,l,r)").replace(".036*sin((frame-1)*0.20943951+",".041*sin((frame-1)*{.117+.013*num+.001*int(k)}+")
s=s.replace("r*r*7.81,r*.551","r*r*5.31,r*.401")
s=s.replace(" return o\nclass Pins:", """ parameter(n.driver,'尾焰亮度' if role=='jet' else '流光亮度')
 n.driver.expression='gain*('+n.driver.expression+')'
 return o
class Pins:""")
s=s.replace(' plasma=[jet(i,scale)',""" for label in ['尾焰亮度','流光亮度']:
  s[label]=1.
  s.id_properties_ui(label).update(min=0.,max=4.,soft_min=0.,soft_max=2.,default=1.,description='0 关闭，1 为交付亮度。控制发光材质和相应反射补光。')
 plasma=[jet(i,scale)""")
s=s.replace(" for d in (-1,1):\n  p0="," for d in (-1,1):\n  p0=")
s=s.replace("  light(k+' · 槽壁","  light(k+' · 槽壁")
s=s.replace(" r*r*"," r*r*")
s=s.replace("def light(name,col,root", """ if i==2 and abs(x)>60:
  light(name+' · 外侧反射',col,root,(x+3.75*(1 if x>0 else -1),y-1.46*r,z+3.8),(.086,.433,1),r*r*4.74,1.57,scale,num*.42,'jet')
def light(name,col,root""")
put('effects',s)
s=get('render').replace("=.53;n.inputs['Threshold'].default_value=1.51","=.324;n.inputs['Threshold'].default_value=2.12")
s=s.replace("'反向',846","'反向',782").replace("'流光',846","'反向',782")
put('render',s)
