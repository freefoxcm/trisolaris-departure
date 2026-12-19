from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r7'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get("surface").replace("(.713,.837,1),1.88,12","(.713,.837,1),1.15,18").replace("=.263","=.217").replace('-.17\n','-.28\n')
s=s.replace("  cloud=g.proc(uv,.248,6,.73,-1330,820)","""  grain={'oxide':(.62,3,.53),'shell':(.117,5,.689),'ceramic':(.093,4,.663),'bone':(.059,5,.67),'frost':(.183,4,.56),'slate':(.56,6,.704)}
  cloud=g.proc(uv,*grain.get(name,(.249,5,.707)),-1330,820)""")
s=s.replace("g.mix(.53,paint","g.mix(.26 if name in grain else .57,paint").replace('mult(c,.776)','mult(c,.823)').replace("(.17,.77),(.97,0.),(.65,.48),(.78,.059)","(.17,.894),(.97,0.),(.62,.491),(.756,.026)")
s=s.replace("  g.link(oxide,s['Base Color'])","""  # Translucent carbon deposits streak aft along the hull.
  pat=g.proc(g.scale(uv,(1.6,.116,1.33),-1550,-1310),.56,4,.608,-1240,-1310)
  faded=g.grad(pat,[(.221,.751),(.408,0.),(.345,.146)],-961,-1310)
  g.link(g.mix(faded,oxide,rgb((.068,.052,.047)),-27,236),s['Base Color'])""")
put("surface",s)
s=get("yard").replace("(.814,1.84,'cinder')],32,'cobalt')","(.814,1.84,'cinder')],96,'cobalt')").replace("  self.slot(F,0,0,.814","""  first=len(self.f)-96*10-2
  self.smooth.update(first+96*l+k for l in [0,1,2,3,6,7] for k in range(96))
  self.slot(F,0,0,.814""")
s=s.replace("""    for y0 in (-66,-53,-34):
     P(d*22,y0,-14.78,3.66,1.1,4.68,'slate',.54,.142,'alloy')""","""    for y0,z0 in [(-66,-12.92),(-53,-14.09),(-34,-14.47)]:
     x0=22 if y0<-52 else 20.66
     P(d*x0,y0,z0-.32,1.93,.379,3.16,'cobalt',.256,.099,'pipe')
     for dx in [-1,1]:
      x=(x0+dx)*d
      self.tube((x,y0-.491,z0),(x,y0+.491,z0),.657,'alloy',20)
      self.tube((x,y0-.27,z0),(x,y0+.27,z0),.714,'patina',20)
      P(x,y0,z0-.86,.269,.327,.294,'pipe',.114,.046)
    for u in [21,23]:
     self.tube((d*u,-76,-10),(d*u,-71,-12.8),.774,'pipe',24)
     self.tube((d*(u-2.794),-10,-10.72),(d*(u-2.61),-13,-11.46),.749,'slate',24)""")
s=s.replace("   for j in range(4):\n    chip(x,y-.396","""   for q in range(19):
    a=q*tau/19
    chip(x+U(.138,.368)*cos(a),y+U(.46,.94)*sin(a),.448,U(.024,.083),U(.051,.193),C(['pipe','patina','tarnish','edge']) if False else self.C(['pipe','patina','tarnish','edge']))
   for j in range(4):
    chip(x,y-.396""").replace("C(['pipe','patina','tarnish','edge']) if False else self.C","self.C")
put("yard",s)
s=get("forge").replace("self.parts=[];","self.smooth=set();self.parts=[];").replace('   self.parts.append(obj)','''   for idx in self.smooth:obj.data.polygons[idx].use_smooth=True
   self.smooth.clear()
   self.parts.append(obj)''')
put('forge',s)
s=get("build").replace(" objs=ship.run()",""" objs=ship.run()
 from contact import check
 fixes=check(serial,objs)
 if fixes:
  ship.batch('饰面固定件')
  for p,q,n,r in fixes:
   if (p-q).length>.001:ship.tube(p,q,r,'cobalt',8)
  ship.batch()""")
put("build",s)
