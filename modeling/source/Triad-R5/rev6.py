from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r5'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('yard')
i=s.index("    for m in [0,1,2]:");j=s.index("   self.cowl(d)",i)
s=s[:i]+"""    for m in [0,1,2]:
     a,b=V(path[m]),V(path[m+1])
     n=[3,4,2][m]
     for q in range(n):
      left=a.lerp(b,(q+.03)/n)
      right=a.lerp(b,(q+.97)/n)
      def strip(f,o,w,h,mat,edge):
       B([(y,d*(x+sign*1.94+o),z+f,w,h) for y,x,z in (left,right)],mat,edge)
      level=(q+2*m+int(sign)+self.t)%5
      strip(.612,0,.49,.129,'cobalt','alloy')
      strip(.763,0,.314,.157,['ice','cold','glass','blue','cold'][level],'glass')
      for side in (-1,1):
       strip(.792,side*.455,.133,.202,'lightwell' if level!=2 else 'cobalt','alloy')
      def ledge(u,v,h):
       y,x,z=left
       return (d*(x+sign*1.94+u),y+v,z+h-.3*v)
      P(0,0,.53,.927,.32,.519,'slate' if q%2 else 'cobalt',.173,.064,'pipe',ledge)
      for o in [-.613,.613]:P(o,0,.933,.134,.151,.157,'alloy',.083,.032,'edge',ledge)
"""+s[j:]
s=s.replace("  for j in range(4):\n   x=28+j*3.34","""  # Recessed utility well beneath the arch, recessed lip and unequal terminations
  F=frame((32.87*d,-35.71,12.33),d*X,Z,Y)
  P(0,-.74,-6.67,8.64,3.084,7.26,'cobalt',1.32,.192,'pipe',F)
  P(0,-.74,.31,8.16,2.624,.544,'gap',.751,.154,'slate',F)
  for side in (-1,1):
   P(0,-.74+2.674*side,.05,8.23,.294,1.16,'slate',.217,.096,'pipe',F)
  self.slot(F,1.54,-2.749,.826,2.629,.17,'warm')
  for j in range(4):
   x=28+j*3.34""")
s=s.replace("d*x,-36.21,12.12-j*.367","d*x,-34.94,12.12-j*.367").replace("d*x,-35.66,13.35-j*.367","d*x,-34.21,13.35-j*.367").replace("d*x,-35.49,12.29-j*.367","d*x,-34.16,12.29-j*.367")
s=s.replace("   self.tube(F(0,0,.811),F(0,.811,.812),.372,'patina',20)","""   self.tube(F(0,0,.811),F(0,.811,.812),.372,'patina',20)
   for u in (-1,1):
    self.tube(F(.732*u,-.589,.24),F(.732*u,-.589,.746),.191,'alloy',10)
   self.tube(F(0,.41,.71),F(0,.91,.71),.584,'tarnish' if j%2 else 'alloy',20)""")
s=s.replace("     for g in range(3):P(u*2.98","""     for g in range(3):P(u*2.98""")
s=s.replace("    self.lathe(H,[(length-2.6","""    for m in range(16):
     a0=tau*m/16
     def step(u,v,w):return H((2.073-.029*w+v)*cos(a0)-u*sin(a0),(2.073-.029*w+v)*sin(a0)+u*cos(a0),length-1.34+w)
     P(0,0,0,.374,.119,.87,['temper','patina','burnt','pipe'][(m+k+self.t)%4],.046,.032,'pipe',step)
     if m%3==1:P(0,.331,1.247,.301,.139,.149,'tarnish' if m%2 else 'cobalt',.066,.024,'edge',step)
    self.lathe(H,[(length-2.6""")
save('yard',s)
s=start('surface').replace("swatches={","swatches={'lightwell':((.174,.311,.4),.687,.37),'burnt':((.174,.123,.085),.682,.412),")
s=s.replace("  if name in ('glass','honey'):","""  if name in ('lightwell','burnt'):
   s['Emission Color'].default_value=rgb((.039,.233,.379) if name=='lightwell' else (.207,.084,.039))
   s['Emission Strength'].default_value=.584 if name=='lightwell' else .431
  if name in ('glass','honey'):""")
save('surface',s)
s=start('build').replace("s.cycles.samples=48 if release","s.cycles.samples=80 if release").replace("s.cycles.filter_width=1.98","s.cycles.filter_width=2.17;s.cycles.sample_clamp_direct=8.;s.cycles.sample_clamp_indirect=2.41;s.cycles.blur_glossy=1.31")
s=s.replace("s.cycles.samples=80 if release else 28","s.cycles.samples=80 if release else 28\n s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.022;s.cycles.adaptive_min_samples=20")
save("build",s)
