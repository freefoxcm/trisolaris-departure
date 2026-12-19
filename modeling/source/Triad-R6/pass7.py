from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r6'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('effects').replace("   if i==2:\n    cool=", "   if i in (0,1,2):\n    cool=")
s=s.replace("o.color=(((num*37+int(k)*11)%101)/101.,.58,.94,1)","o.color=(((num*37+int(k)*11)%101)/101.,.58,.94,1)")
s=s.replace("r*r*1.97","r*r*1.77").replace("r*r*9.43","r*r*10.5")
s=s.replace(" o.scale=(r,l,r)"," o.scale=(r,l,r)")
s=s.replace("    def mark(y):return","    def mark(y):return")
s=s.replace('phase,.356,.079','phase,.407,.087')
put('effects',s)
s=get('shaders').replace("g.mul(.801,u","g.mul(.973,u").replace("g.mul(f,.637","g.mul(f,.724").replace("g.mul(.642,f","g.mul(.682,f")
s=s.replace(" strength=g.add(strength,g.mul(velvet", """ # A smooth, diffuse afterglow takes over at the terminus of the filaments.
 w=g.math('SMOOTH_MIN',1.,g.mul(1.284,u),.11)
 veil=g.mul(g.math('EXPONENT',g.mul(-7.36,g.add(g.sq(x),g.sq(z)))),g.math('POWER',g.sub(1,u),1.41),.609/scale,g.nt.nodes['尾焰亮度'].outputs[0])
 strength=g.add(g.mul(strength,g.sub(1,g.mul(w,w,.876))),g.mul(veil,w,w))
 strength=g.add(strength,g.mul(velvet""")
s=s.replace("g.mul(u,5.91)","g.mul(u,7.33 if i==1 else 5.91)")
s=s.replace("g.mul(wa,2.01)","g.mul(wa,2.126 if i==2 else 1.943)")
put('shaders',s)
