from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r4'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('layout').replace("'OPTIX'","'CUDA'")
put('layout',s)
s=get('build').replace('for i in range(3):make(i,t)','for i in range(3):make(i,1 if not release and rev in [5,6,8] else t)').replace('pts,origin,i,[.41,.35,.427][i])','''pts,origin,i,(2 if rev==5 else 3 if rev==6 else [.41,.35,.427][i]) if not release else [.41,.35,.427][i])
 if release:
  camera(serial+' · 反向',pts,origin,i,2)
  camera(serial+' · 腹侧',pts,origin,i,3)''')
put('build',s)
s=get('plates').replace('  self.batch()','  self.refit()\n  self.batch()')
s=s.replace("      self.facekit(panelmap","""      if (tag=='Bridge' and k==11) or (tag=='Pod' and k==11 and j<2) or (tag=='Mantle' and k in [0,10,11] and j in [1,2]):continue
      self.facekit(panelmap""")
put('plates',s)
s=get('yard').replace("  self.rim(F,0,.33,7.847,3.62)","""  P(0,.28,7.79,4.83,4.41,.37,'dark',1.27,.086,'alloy',F)
  for k in [-1,1]:
   self.hatch(F,1.91*k,.05,8.11,1.78,3.61,'slate' if k<0 else 'cobalt')
   for side in [-1,1]:
    P(4.14*k,side*2.6,8.05,.45,.961,.39,'pipe',.216,.087,'edge',F)
    self.tube(F(4.14*k,side*2.6,8.38),F(4.14*k,side*2.6,8.54),.232,'cinder',10)
  self.rim(F,1.91,.81,8.263,1.21)""").replace('2.14,3.06','2.14,2.39').replace('y,13.61,.784,1.68,.848','y,12.94,.784,1.68,.671').replace('k*.54,14.36','k*.54,13.52').replace("for x in [18.4,24.2]:","for x in [17.36,21.96]:").replace("P(d*x,43,15.6,2.18,14.7,2.84,'graphite',.81,.142,'edge')","""P(d*x,43,13.6,2.18,14.7,5.041-.121*(x-17.36),'cobalt',.81,.224,'edge')
    for v in (-1,1):
     P(d*x+v*1.912,43,17.81-.121*(x-17.36),.238,13.94,1.14,'slate',.13,.096,'pipe')""").replace("d*x,43,18.38,1.78","d*x,43,18.61-.121*(x-17.36),1.78").replace("0,-18,16.3,6.18,9.66,2.66","0,-18,16.3,6.18,9.66,2.26").replace('0,-18,18.91','0,-18,18.54')
s=s.replace("],'ice','blue')","],self.C(['ice','cold','cold','blue']),'blue')")
s=s.replace("8.8,self.serial","6.76,self.serial").replace("   self.grille(maps,42*d,-54.99","""   for u in [-1,1]:
    for v in [-1,1]:
     x=d*42+u*6.98;y=-66+v*6.28
     P(x,y,15.91,.43,.43,.146,'dark',.14,.049,'pipe')
     self.tube((x,y,16.03),(x,y,16.12),.258,'patina',8)
     for p in range(15):
      P(x+self.U(-.55,.55),y+self.U(-.69,.69),15.98,self.U(.037,.136),self.U(.051,.176),.054,self.C(['pipe','patina','edge','cinder']),.031,.006)
   self.grille(maps,42*d,-54.99""")
s+= '\n'+(D/'refit.txt').read_text(encoding='utf8')
put('yard',s)
s=get('forge').replace("lamp=self.C(['ice','cold','cold','blue','low'])","lamp=['ice','blue','cold','low','hot'][(int(abs(x))+(2 if x<0 else 0)+(1 if z<0 else 0)+self.t)%5]")
s=s.replace('  for k in range(34):','''  for j in range(15):
   a=tau*j/15
   def E(u,v,w):return L((.824+w)*cos(a)-u*sin(a),(.824+w)*sin(a)+u*cos(a),v)
   for e in range(self.r.randint(2,8)):
    self.panel(self.U(-.145,.145),.611,self.U(-.046,.031),self.U(.009,.038),.0026,self.U(.005,.021),self.C(['patina','cinder','edge','cobalt']),.002,0,None,E)
  for k in range(34):''')
put('forge',s)
