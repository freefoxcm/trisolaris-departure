from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r3'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start("yard")
i=s.index('   B([(y,d*x,z,w,h) for y,x,z,w,h in [(10,16');j=s.index('   self.transition(d)',i)
s=s[:i]+s[j:]
i=s.index('  for j in range(3):\n   y=-36+10*j');j=s.index(' def score',i)
s=s[:i]+"""  # Cable trough follows the outer arch. Brackets fade into the existing arch below the wing skin.
  for a in [-1,1]:
   self.pipe([(d*52,-49+a*3,15),(d*60,-42+a*3,15.1),(d*66,-33+a*3,11.66),(d*72,-20+a*3,6.7),(d*76,-12+a*3,2.11)],.36,'cobalt')
"""+s[j:]
s=s.replace("   for k in (0,1):\n    s0=.15+.38*k","""   # Two fitted retaining bands with distinct rail caps.
   for k in (0,1):
    s0=.14+.634*k""")
i=s.index('    self.pipe([(d*(x+w-.22)');j=s.index('   F=frame((d*(u[1]',i)
s=s[:i]+"""    side=frame((d*(x+w-.42),y,-2.-3*(j+s0)/4),Y,Z,d*X)
    P(0,0,-1.93,.367,h*.655,2.48,'cobalt',.251,.087,'pipe',side)
    P(0,0,.357,.264,h*.546,.261,'patina' if k==0 else 'slate',.151,.074,'edge',side)
    for l in (-1,1):
     P(0,l*h*.47,.592,.248,.381,.116,'pipe',.143,.045,'edge',side)
"""+s[j:]
s=s.replace("(.99,.884)","(.997,.928)").replace("(.058,.973)","(.058,.973)").replace("(0,.84),(.058","(0,.928),(.058")
s=s.replace("   F=frame((d*(u[1]+u[2]-.81),u[0]+3,-3-j*.66),Y,Z,X*d)","   F=frame((d*(u[1]+u[2]-.81),u[0]+3,-3-j*.66),Y,Z,X*d)")
s=s.replace("  self.windows(frame((0,15,11),X,Z,Y),0,0,1.14,6.43,9,'ice')","""  # The narrow gallery is let into the sloping bridge just above the keel.
  H=frame((0,15.94,13.18),X,Z,Y)
  P(0,0,-3.71,5.64,1.14,4.32,'cobalt',.67,.141,'pipe',H)
  self.windows(H,0,0,.58,4.914,12,'warm')
  P(0,.893,-4.62,5.85,.341,5.93,'slate',.258,.121,'pipe',H)
  for k in [-1,1]:
   self.tube(H(5.29*k,-.96,.49),H(5.29*k,1.106,.962),.172,'pipe')
  for d in [-1,1]:
   for k in range(3):
    x=d*(6.26+.44*k)
    self.pipe([(x,-33,19.7),(x,-17,20.9),(x,-8,20.22),(x,4,17.66),(x,11,13.71)],.214,'cobalt' if k else 'tarnish')""")
s=s.replace("],12,'gap')","],48,'gap')").replace("length-2.21,2.02,'gap'","length-2.21,2.02,'cobalt'").replace("length-2.3,1.62,'patina'","length-2.3,1.62,'pipe'")
s=s.replace("   self.spine([(y,d*43,z*a-1,w,h) for y,z,w,h in [(-94,11.2,7.44,.92),(-91,12.55,9.11,1.31),(-86,13.01,9.43,1.57),(-78,14.59,7.74,1.23),(-75,14.67,6.71,.811)]],'slate','pipe')","""   def apron(u,v,h):return (43*d+u,-88+v,a*(12.84+.262*v+h)-1)
   P(0,.1,-2.44,8.32,5.43,3.57,'cobalt',1.961,.25,'pipe',apron)
   for k in [-1,1]:
    P(3.694*k,0,1.027,3.6,4.81,.461,'slate',.819,.129,'edge',apron)
    self.hatch(apron,3.69*k,.1,1.461,2.81,3.741,'cobalt' if self.t else 'slate')
    P(7.862*k,0,-3.24,.593,4.18,4.72,'graphite',.421,.171,'pipe',apron)
    for m in (-1,1):P(7.862*k,2.33*m,1.35,.467,.66,.419,'pipe',.221,.131,'edge',apron)""")
s=s.replace("  B([(-83,0,0,6,4),(-71,0,2,11,8),(-59,0,4,10,8),(-43,0,3,8,7)],'shell','edge',.72)","""  B([(-83,0,0,6,4),(-76,0,1,8.7,6.3),(-61,0,2,9.1,7.43),(-47,0,2,9.56,7.48)],'slate','cobalt',.58)
  for d in [-1,1]:
   B([(-82,5.72*d,1,1.24,2.41),(-77,8.46*d,1.43,1.69,3.19),(-68,9.37*d,1.16,1.33,3.49)],'cobalt','pipe',.521)""")
s=s.replace("   for j,y in enumerate([-70,-65,-57,-50,-46]):","""   for j,y in enumerate([-70,-65,-57,-50,-46]):""")
s=s.replace("   for y in [-58,-51,-44,-23,-17]:","""   for u in [-1,1]:
    for l in range(2):
     def flank(x,y,z):
      return (d*(34+u*(9.1-.042*(y+52))+x),y,12.54-.026*(y+52)+z+.82*t)
     P(0,-42-21*l,-1.92,.97,9.95,2.43,'graphite',.339,.127,'pipe',flank)
     self.tube(flank(0,-51-21*l,.481),flank(0,-33-21*l,.481),.263,'tarnish' if l==0 else 'cobalt')
     for m in range(7):
      P(0,-50.34+2.81*m-21*l,.311,.64,.18,.61,'pipe' if m%4 else 'patina',.127,.054,'edge',flank)
   for y in [-58,-51,-44,-23,-17]:""")
save('yard',s)
s=start('surface').replace("(.153,.18,.208),.61,.432","(.134,.151,.169),.498,.498").replace("(.081,.111,.147),.71,.457","(.082,.098,.122),.673,.496").replace(".317",".272")
s=s.replace("sun('行星反射',(-1.6,2.2,2.6),(.62,.799,1),.84,46)","sun('行星反射',(-1.6,2.2,2.6),(.62,.799,1),.93,46)")
save('surface',s)
s=start('plates').replace("  if self.U(0,1)<.038:return self.C(['dust','repair','edge','dark'])","  if self.U(0,1)<.038:return self.C(['slate','repair','cobalt','dark'])")
save('plates',s)
