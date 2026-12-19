from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r8'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('yard')
i=s.index('   for side in [-1,1]:\n    for k in range(2):');j=s.index('   self.grille(F,0,0,.31',i)
s=s[:i]+"""   for x in (-4.27,4.27):
    P(x,0,.24,.854,1.91,.454,'cobalt',.423,.112,'pipe',F)
    for n in [-1,0,1]:
     self.slot(F,x,n*1.01,.642,.49,.36,'warm' if n!=1 else 'honey')
     P(x,n*1.01+.411,.621,.628,.141,.52,'patina',.094,.058,'edge',F)
"""+s[j:]
s=s.replace('1.6,a+h*(2*j+1),.41,.181,h-.36,.118,\'amber\'',"""1.6,a+h*(2*j+1),.41,.138,h-.36,.118,'amber' if j!=1 else 'honey'""")
i=s.index('   for x in [17.36,21.96]:');j=s.index('  self.batch(\'前部外廊',i)
s=s[:i]+"""   def panel(u,v,z):
    return (d*(16.24+u),41+v,18-.022*max(0,v-5)+z)
   P(0,0,-2.11,3.49,12.51,2.93,'slate',.68,.192,'pipe',panel)
   P(0,0,.73,3.12,11.74,.246,'gap',.678,.089,'edge',panel)
   for k in (-1,1):
    P(2.94*k,0,.84,.219,11.44,.363,'pipe',.148,.081,'edge',panel)
   for j in range(21):
    def fin(x,y,z):return panel(x,(j-10)*1.06+y,z+.55*y)
    P(0,0,.853,2.74,.391,.438,'cobalt' if j%4 else 'patina',.14,.071,'pipe',fin)
"""+s[j:]
s=s.replace("    path=[(14,80,-6.44),(32,81,-12.33),(53,83,-18.11),(61+5*t,84,-20.47)]","""    path=[(14,80,-6.44),(32,81,-12.33),(53,83,-18.11),(60+5*t,84,-21.06)]
    B([(y,d*(x+sign*1.94),z-1.17,1.04,1.33) for y,x,z in path],'cobalt','slate')
    B([(y+5*t,d*(84+sign*x),z,w,h) for y,x,z,w,h in [(57,1.91,-21.6,1.09,1.55),(59,1.94,-21.31,1.12,1.78),(61,1.82,-21.53,1.09,1.39),(63,1.29,-22.07,.935,1.01),(65,.76,-22.89,.716,.694)]],'slate','pipe',.78)""")
s=s.replace("0,29.64,-.65,6.19,6.57,.68,'bronze'","0,29.64,-1.62,6.19,6.57,1.67,'cobalt'").replace("   self.slot(wind,d*5.83","""   for k in (25.2,31.21,34.51):
    P(d*2.69,k,.124,2.91,.069,.159,'pipe',.047,.019,'bronze',wind)
   self.slot(wind,d*5.83""")
s=s.replace("    P(x,y,1.77","    P(x,y,1.77")
s=s.replace("  a=radians(36 if t else 70)","""  for side in (-1,1):
   for j in range(44):
    P(self.U(-4.37,4.37),side*self.U(3.861,4.221),1.608,self.U(.036,.214),self.U(.04,.116),.099,self.C(['edge','patina','alloy','cinder']),.019,.005,None,F)
  a=radians(36 if t else 70)""")
put("yard",s)
s=get('surface').replace('8.9)','3.06)').replace('g.mix(.26 if name in grain else .57','g.mix(.22 if name in grain else .476').replace('(.311,1.),(.353,0.),(.641,0.),(.693,.96)','(.292,.84),(.327,0.),(.671,0.),(.727,.78)').replace('=.217','=.176').replace('=.018','=.015')
put('surface',s)
s=get('plates').replace("if (tag=='Bridge' and k==11)","if (tag=='Bridge' and k in (0,10,11))").replace("tag=='Mantle' and k in [0,10,11] and j in [1,2]","tag=='Mantle' and k in [0,1,9,10,11] and j in [1,2]")
put('plates',s)
