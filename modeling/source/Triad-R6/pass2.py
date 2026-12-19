from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r1'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('shaders')
s=s.replace('x,4.91','x,6.31').replace('z,4.91','z,6.31').replace('u,3.52','u,4.87').replace(" l=g.add(.24,g.mul(1.48,noise))",""" wisps=g.proc if False else g.get('TexNoise')
 wisps.noise_dimensions='4D';g.wire(wisps.inputs['Vector'],uv);g.wire(wisps.inputs['W'],g.mul(t,1.09));wisps.inputs['Scale'].default_value=.474;wisps.inputs['Detail'].default_value=4
 wa=wisps.outputs[0]
 l=g.add(.13,g.mul(1.814,noise))
 wave=g.math('SINE',g.add(g.mul(26.8,u),g.add(g.mul(t,-3.142),g.mul(5,seed))))
 shift=g.mul(.31,u,g.sub(wa,.51))
 x=g.add(x,shift);z=g.add(z,g.mul(.296,u,g.sub(noise,.48)))""").replace('g.proc if False else ','')
s=s.replace("waist=g.add(.215,g.mul(.48,g.sub(1,u)))","waist=g.add(.468,g.mul(.181,g.sub(1,u)),)\n waist=g.mul(waist,g.add(.867,g.mul(.168,wave)))")
s=s.replace('rad,-4.7','rad,-4.96').replace('rad,-1.81','rad,-1.395')
s=s.replace("fall=g.math('POWER',g.math('MAXIMUM',0,g.sub(1,u)),1.44)","""fade=g.add(g.sub(1,u),g.mul(g.sub(wa,.52),g.mul(u,1.33)))
 fall=g.mul(g.math('POWER',g.math('MAXIMUM',0,fade),1.49),g.math('MINIMUM',1,g.mul(8,g.sub(1,u))))""")
s=s.replace('g.mul(core,2.86),g.mul(mist,.532)','g.mul(core,1.218),g.mul(mist,.27)').replace('g.sq(l),1.94/scale','g.sq(l),g.mul(wa,2.01),1.657/scale')
s=s.replace("(.69,.929,1)","(.371,.864,1)").replace("(.17,.591,1)","(.065,.506,1)").replace("(.029,.308,1)","(.017,.224,1)")
s=s.replace('1/2,[.217,.185,.159]','1/2,[.743,.795,.749]')
put('shaders',s)
s=get('effects').replace('from shaders import *','from shaders import *\nfrom finish import detail')
s=s.replace("w=.844*(1-.834*u**1.34)","w=.777+.34*u").replace("r*r*5.5,r*.38","r*r*7.81,r*.551")
s=s.replace("   for j,pt in enumerate(ports(i,t)):","   detail(o,o.users_collection[0],k,i,t,fleet,Pins)\n   for j,pt in enumerate(ports(i,t)):")
s=s.replace("43*d+side*8.862,y,15.137+max(0,y-53)*.047","42*d+side*8.47,y,15.67+(y-52)*.023")
s=s.replace("phase,1.02,.107","phase,.356,.079").replace("phase+.038,.56,.096","phase+.038,.377,.081").replace("h,16.54","h,7.21")
s=s.replace("f+ph,'sweep'","f+ph+.526,'sweep'")
put('effects',s)
s=get('render').replace("('08','流光',820)","('08','反向',846)").replace("('15','流光',820)","('15','反向',846)").replace("('22','反向',820)","('22','流光',846)")
put('render',s)
