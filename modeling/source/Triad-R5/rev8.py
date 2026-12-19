from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r7'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('forge')
s=s.replace("self.panel(0,.607,0,.061,.012,.147,m,.009,.003,'pipe',band)","self.panel(0,.604,-.033,.061,.009,.091,m,.009,.003,'cobalt',band)").replace("rng.uniform(.016,.127),rng.uniform(.001,.009),.006","rng.uniform(-.016,.046),rng.uniform(.001,.009),.004")
s=s.replace("  for k in range(34):\n   a=tau*k/34","  for k in range(34):\n   a=tau*k/34").replace("),r*.033,self.C(['cinder','pipe','patina','edge']),8)","),r*.022,self.C(['cobalt','pipe','patina','temper']),12)")
s=s.replace("(.045,.574,lamp),(.03,.536,'cold'),(.022,.502,'dark')","(.076,.574,'blue'),(.054,.553,'cold'),(.043,.528,lamp),(.022,.502,'cobalt')").replace("],64,lamp)","],96,lamp)")
s=s.replace("rng.choice(['pipe','temper','cobalt','patina'])","rng.choice(['pipe','temper','cobalt','patina'])").replace("  for k in range(24):\n   a=tau*k/24","  for k in range(24):\n   a=tau*k/24")
s=s.replace("self.panel(0,.425,-.109,.098,.144,.146,self.C(['cinder','pipe','patina','cobalt','pipe','cobalt']),.03,.012,'edge',U)","self.panel(0,.425,-.119,.111,.141,.121,self.C(['cinder','cobalt','temper','cobalt','pipe','cobalt']),.031,.016,'cobalt',U)")
s=s.replace("if k%9==0:self.panel(0,.31,.017,.049,.06,.028,'ice'","if k%9==0:self.panel(0,.31,.001,.049,.06,.028,'cold'")
s=s.replace("for j in range(15):\n    th=tau*j/15","for j in range(24):\n    th=tau*j/24").replace("self.panel(0,.138,-.011,.091,.078,.026","self.panel(0,.167,-.007,.073,.060,.027")
save('forge',s)
s=start('plates').replace('gap=min(.036 if jt%3 else .069,ww*.05,hh*.05)',"""gap=min((.019 if jt%3 else .043) if tag=='Mantle' else (.036 if jt%3 else .069),ww*.05,hh*.05)""").replace('rise=self.U(-.024,.046)','rise=self.U(-.011,.023) if tag=="Mantle" else self.U(-.024,.046)')
s=s.replace('      self.fasten(panelmap,wa,ha,mat,tag,k)','''      self.fasten(panelmap,wa,ha,mat,tag,k)
      if mat in ["oxide","ceramic","shell","bone","ashpaint"] and min(wa,ha)>2.45 and k in [0,1,10,11] and (jt+ix+j)%2==0:
       self.scuff(panelmap,wa,ha,mat,tag,k,j,ix,jt)''')
save('plates',s)
s=start('yard')
s+="""
 def scuff(self,F,w,h,mat,tag,k,j,ix,jt):
  # Local wear around sprung panel locks. The surrounding finish stays intact.
  r=random.Random(337*int(self.serial)+k*127+j*67+ix*11+jt*13)
  x=w*.64*r.choice((-1,1));y=h*r.uniform(-.59,.59)
  for side in (-1,1):
   u=x+side*.51
   self.panel(u,y,.314,.36,.65,.159,'cinder',.126,.037,'patina',F)
   self.panel(u,y,.433,.276,.513,.117,'pipe',.106,.034,'edge',F)
   self.panel(u,y,.529,.096,.322,.066,'graphite',.051,.017,None,F)
  for l in range(35):
   a=r.uniform(0,tau);rad=r.uniform(.65,1.27)
   u=x+rad*cos(a);v=y+rad*sin(a)*.916
   if abs(u)>w-.15 or abs(v)>h-.28:continue
   m=r.choice(['temper','cobalt','edge','pipe','patina'] if mat!='oxide' else ['pipe','slate','alloy','dust'])
   size=r.uniform(.026,.103)
   self.loft([[F(u+p*size,v+q*size,z) for p,q in [(-.84,-.72),(.67,-1.7),(1,.69),(-.23,1.28)]] for z in (.366,.459)],m)
"""
save('yard',s)
s=start('surface').replace("(.997,.41),(.951,.085)","(.997,.281),(.951,.046)").replace("(.999,.692),(.993,.118)","(.999,.449),(.993,.091)")
save('surface',s)
s=start('build').replace('s.cycles.samples=80 if release','s.cycles.samples=88 if release')
save('build',s)
