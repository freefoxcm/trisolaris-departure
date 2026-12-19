from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r4'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('yard')
s=s.replace("""   for h in [4.37,5.03]:
    self.pipe([(d*13,103,h),(d*14.7,98,h+4),(d*15.3,85,h+9),(d*15.3,68,h+12)],.22,'pipe')""","""   def aft(x,y,z):return (d*(14+x),76+y,15.41-.096*y+z)
   P(0,0,-1.17,1.5,4.87,1.83,'slate',.91,.13,'pipe',aft)
   self.hatch(aft,0,0,.611,1.27,4.37,'dust')
   for k in range(3):P(0,2.37+.42*k,.743,.83,.091,.121,'cobalt' if k else 'oxide',.054,.013,None,aft)""")
s=s.replace("""   for k in range(3):
    x=d*(6.26+.44*k)
    self.pipe([(x,-33,19.7),(x,-17,20.9),(x,-8,20.22),(x,4,17.66),(x,11,13.71)],.214,'cobalt' if k else 'tarnish')""","""   def ledge(x,y,z):return (d*(5.56+x),y,17.92-.205*y+z)
   P(0,.3,-3.17,1.21,9.04,3.14,'cobalt',.734,.143,'pipe',ledge)
   for n in (-1,1):P(.708*n,.3,-.21,.161,8.71,.395,'slate',.111,.045,'edge',ledge)
   for j in (-5.87,6.17):
    P(0,j,-.32,.99,1.54,.669,'graphite',.37,.12,'pipe',ledge)
    for k in range(3):P(0,j-.86+k*.74,.27,.643,.162,.162,'pipe',.068,.043,'edge',ledge)
   self.tube(ledge(0,-5.71,.12),ledge(0,6.03,.12),.28,'pipe',16)""")
s=s.replace("    self.lathe(H,[(1.01,3.46","    self.smooth.update(len(self.f)+k for j in [0,2,3,5,9] for k in range(48*j,48*(j+1)))\n    self.lathe(H,[(1.01,3.46")
save('yard',s)
s=start('surface').replace("swatches={","""swatches={
'ironpaint':((.067,.078,.091),.326,.552),'ashpaint':((.111,.122,.136),.389,.56),'temper':((.138,.096,.081),.831,.374),""")
s=s.replace("'oxide','shell','ceramic','frost','graphite','bone'","'oxide','shell','ceramic','frost','graphite','bone','ironpaint','ashpaint'")
s=s.replace("  cloud=g.proc(uv,*grain","  grain.update(ironpaint=(.473,4,.578),ashpaint=(.402,3,.564))\n  cloud=g.proc(uv,*grain")
s=s.replace("(.068,.083,.108)","(.081,.091,.117)").replace("5.12,4.34","5.11,4.74")
save('surface',s)
s=start('plates').replace('      # Fleet colours',"""      if i==0 and tag in ('Core','Shoulder','Bridge','Jaw') and k in [0,1,9,10,11]:
       mat={'graphite':'ironpaint','slate':'ashpaint','repair':'ashpaint'}.get(mat,mat)
      # Fleet colours""")
save('plates',s)
s=start('forge').replace("  for k in range(34):","""  if self.i==1:
   # Mottled heat shield with a few replacement tiles; independent seed for each engine.
   rng=random.Random(1231+round(x*100)+self.t)
   for j in range(39):
    th=tau*j/39
    def band(u,v,w):return L((.826+w)*cos(th)-u*sin(th),(.826+w)*sin(th)+u*cos(th),v)
    m=rng.choice(['patina','temper','cobalt','cinder','pipe'] if j%13<6 else ['pipe','alloy','cobalt'])
    self.panel(0,.607,0,.061,.012,.147,m,.009,.003,'pipe',band)
    for k in range(5):
     self.panel(rng.uniform(-.055,.055),.616,rng.uniform(.016,.127),rng.uniform(.001,.009),.006,rng.uniform(.003,.021),rng.choice(['edge','cinder','temper']),.002,0,None,band)
   for j in range(15):
    th=tau*j/15
    def lining(u,v,w):return L((.599+w+(v-.13)*.319)*cos(th)-u*sin(th),(.599+w+(v-.13)*.319)*sin(th)+u*cos(th),v)
    self.panel(0,.138,-.011,.091,.078,.026,rng.choice(['pipe','temper','cobalt','patina']),.019,.004,'pipe',lining)
  for k in range(34):""")
save('forge',s)
s=start('build').replace('if rev in (2,4) and i==1','if rev in (2,4) and i==1').replace("s.cycles.samples=42 if release","s.cycles.samples=48 if release")
save('build',s)
