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
s=get("plates").replace("if main and k==5 and jt%2:mat='slate'","if k==5 and i==1 and jt%3==1:mat='repair'")
s=s.replace('  self.refit()',"""  self.refit()
  self.underside()""")
put('plates',s)
s=get('surface').replace(" sun('云顶反照'"," sun('云海边光',(1.31,-2.32,-.56),(.713,.837,1),1.88,12)\n sun('云顶反照'").replace('1.12,74','.94,74')
put('surface',s)
s=get('yard').replace("   self.slot(frame((d*84,65.96+5*t,-24),X,Z,Y),0,0,.04,1.43,1.08,'ice')","""   self.cowl(d)""")
s=s.replace("self.dock(frame((0,-41,-17.1)","self.dock(frame((0,-41,-16.52)").replace("self.dock(frame((0,52,-16.84)","self.dock(frame((0,52,-16.38)").replace("self.dock(frame((0,-21,-11.92)","self.dock(frame((0,-21,-11.49)")
s+="""
 def cowl(self,d):
  F=frame((12*d,64,-5),X,Z,Y)
  P=self.panel
  P(0,0,-2.18,4.28,5.14,2.66,'slate',2.51,.26,'alloy',F)
  P(0,0,.283,3.66,4.51,.409,'pipe',2.26,.092,'edge',F)
  P(0,0,.646,3.25,4.17,.281,'cobalt',2.11,.115,'pipe',F)
  self.grille(F,0,.28,.884,2.41,2.93,9)
  self.slot(F,0,-2.94,.903,1.47,.19,'warm')
  for u in (-1,1):
   P(2.89*u,0,.773,.361,2.23,.45,'alloy',.221,.094,'pipe',F)
  y=66+5*self.t
  F=frame((84*d,y,-24),X,Z,Y)
  self.lathe(F,[(-10.22,4.27,'cobalt'),(-7.77,4.14,'slate'),(-6.44,4.05,'pipe'),(-5.11,3.66,'slate'),(-2.16,3.42,'cobalt'),(-1.7,3.51,'pipe'),(-.55,3.32,'alloy'),(.25,3.07,'slate'),(.89,2.49,'pipe'),(1.017,2.11,'cobalt'),(.814,1.84,'cinder')],32,'cobalt')
  self.slot(F,0,0,.814,1.51,.89,'cold')
  for j in range(10):
   a=j*tau/10
   self.tube(F(3.71*sin(a),3.71*cos(a),-7.09),F(3.12*sin(a),3.12*cos(a),-.47),.159,'pipe',8)
 def underside(self):
  i=self.i;P=self.panel
  self.batch('下层 · 舱门导轨与加固框')
  y,z,w,h=[(-41,-16.52,10.75,5.9),(52,-16.38,12.6,5.6),(-21,-11.49,9.47,4.71)][i]
  F=frame((0,y,z),X,Y,-Z)
  for d in (-1,1):
   for j in range(3):
    yj=(h+1.44-.41*j)*d
    P(0,yj,-3,w+1.46-j*.61,.66,3.57+j*.64,'slate' if j!=1 else 'pipe',.44,.132,'alloy',F)
   for a in [-.82,-.48,-.21,.36,.69]:
    P(w*a,d*(h-.34),2.58,.556,.57,.46,'cobalt',.214,.073,'pipe',F)
    for k in range(7):
     P(w*a+self.U(-.72,.72),d*(h-.34)+self.U(-.33,.33),2.657,.059,self.U(.04,.21),.081,self.C(['pipe','patina','edge']),.023,.008,None,F)
   for k in range(2):
    x=d*(w+.55+k*.84)
    P(x,0,-3,.52,h+1.31,5.33-k*.69,'slate',.46,.188,'pipe',F)
    self.tube(F(x,-h*.95,2.31-k*.69),F(x,h*.95,2.31-k*.69),.231,'pipe')
   self.slot(F(w*.36*d,-h+.86,2.12) if False else F,.39*w*d,h-.51,2.703,2.24,.143,'warm')
   if i==1:
    x=17*d
    for j in range(2):
     def bed(a,b,z):return (x+d*(a+j*4.6),32+b,-17+.52*j-z)
     P(0,0,-2.67,2.34,10.44,3.25,'slate',.714,.141,'edge',bed)
     P(0,0,.438,2.13,9.89,.267,'gap',.591,.111,'pipe',bed)
     for side in [-1,1]:
      P(1.96*side,0,.637,.207,9.77,.676,'pipe',.129,.064,'edge',bed)
     for a in range(12):
      def vent(u,v,t):return bed(u,(a-5.5)*1.52+v,t+v*.83)
      P(0,0,.564,1.82,.544,.51,'cobalt' if a%4 else 'patina',.159,.079,'pipe',vent)
   elif i==0:
    for u in (21,23):
     self.pipe([(d*u,-81,-8),(d*u,-73,-12.3),(d*u,-52,-14.13),(d*(u-2),-26,-14.6),(d*(u-3),-7,-10)],.45,'cobalt')
    for y0 in (-66,-53,-34):
     P(d*22,y0,-14.78,3.66,1.1,4.68,'slate',.54,.142,'alloy')
""".replace('F(w*.36*d,-h+.86,2.12) if False else F','F')
put('yard',s)
s=get("build").replace('3 if rev==6','3 if rev in (6,7)')
put("build",s)
