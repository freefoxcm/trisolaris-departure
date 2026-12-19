from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r6'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('yard')
i=s.index('  self.lathe(F,[(-10.22');j=s.index(' def underside',i)
s=s[:i]+"""  # Flush tapered blade shoes replace the circular caps.
  def shoe(seq,m,n):
   self.spine([(y+t,84*d,z,w,h) for t,z,w,h in seq],m,n,.48)
  shoe([(-12.1,-23.1,4.19,3.62),(-9.12,-23.6,4.46,4.12),(-6,-24,4.23,4.34),(-2,-24,3.86,3.86),(2,-24.3,3.11,3.26),(3,-24.4,2.55,2.68)],'slate','cobalt')
  shoe([(-6.81,-23.96,4.15,4.32),(-6.64,-23.96,4.35,4.49),(-5.69,-24,4.34,4.46),(-5.47,-24,4.14,4.24)],'pipe','patina')
  P(0,-.4,2.84,2.41,2.39,.338,'graphite',1.1,.097,'pipe',F)
  P(0,-.4,3.09,2.01,1.88,.281,'dark',.83,.091,'slate',F)
  for u in (-1,1):
   self.slot(F,u*.81,-.41,3.33,.657,.33,'low')
   def J(x,t,z):return (84*d+x,y+t,-20.346-.138*t+z)
   P(1.47*u,-1.99,-.683,1.14,3.231,.891,'graphite',.284,.089,'pipe',J)
   for a in range(3):
    P(1.47*u,-3.63+a*.894,.132,.884,.207,.243,'cobalt' if a else 'patina',.128,.042,'edge',J)
"""+s[j:]
s=s.replace("strip(.763,0,.314,.157,['ice','cold','glass','blue','cold'][level],'glass')","""strip(.723,0,.292,.174,'glass','pipe')
      if level not in (1,2):
       B([(y,d*(x+sign*1.94),z+.884,.152,.05) for y,x,z in (left.lerp(right,.09),left.lerp(right,.77))],['cold','low','low','blue','low'][level],'glass')""").replace("strip(.792,side*.455,.133,.202","strip(.788,side*.422,.171,.231")
s=s.replace("  self.lathe(F,[(-12,6,'dark')","  self.smooth.update(len(self.f)+k for j in [0,1,2,4,5] for k in range(j*96,(j+1)*96))\n  self.lathe(F,[(-12,6,'dark')").replace("(2.81,3.47,'pipe')],32,'slate'","(2.81,3.47,'pipe')],96,'slate'")
s=s.replace("   B([(-56,66*d,3,6.4,6.42),(-50,66*d,3,8.5,8.31),(-43,66*d,4,9.8,8.75),(-28,67*d,2,8,7)],'cobalt','slate',.76)","""   outer=[]
   for yy,xx,zz,ww,hh in [(-56,66,3,6.4,6.42),(-55.61,66,3,6.69,6.72),(-50,66,3,8.5,8.31),(-43,66,4,9.8,8.75),(-28,67,2,8,7)]:
    outer.append([(d*(xx+ww*cos(tau*k/96)),yy,zz+hh*sin(tau*k/96)) for k in range(96)])
   self.smooth.update(range(len(self.f),len(self.f)+4*96))
   self.loft(outer,'cobalt',lambda j,k:'pipe' if j==1 else 'ashpaint')""")
s=s.replace("['temper','patina','burnt','pipe'][(m+k+self.t)%4]","['temper','patina','burnt','pipe','cinder','cobalt','alloy'][(m*3+k+int(length*10))%7]")
s=s.replace("    for m in range(16):\n     a0=tau*m/16","    for m in range(16):\n     a0=tau*(m+.13*length)/16")
save('yard',s)
s=start('surface').replace("=.584 if name=='lightwell' else .431","=.237 if name=='lightwell' else .143").replace("(.514,.708,1),.94,74","(.496,.706,1),1.27,78").replace("(.62,.799,1),.93,46","(.62,.799,1),1.21,53")
save('surface',s)
s=start('build').replace('2 if rev in (2,4) and i==1 else 3 if rev in (6,7)','2 if rev in (2,4,7) and i==1 else 3 if rev==6').replace('rev in [2,4,6,8]','rev in [2,4,6,7]')
save('build',s)
