from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r9'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('yard')
s=s.replace("1.87)],'glass','bronze'","1.87)],'glass','cobalt'").replace("1.025,5.86,.191,'honey' if j!=1 else 'glass',.41,.046,'bronze',wind)","""1.074,5.86,.191,'glass',.287,.046,'cinder',wind)
   xx=(j-2)*2.29
   for k,(y,h) in enumerate([(24.89,1.24),(28.21,1.96),(32.07,1.723),(34.84,.878)]):
    P(xx,y,.104,.96,h,.117,'honey' if (j*3+k)%7 not in (2,5) else 'glass',.177,.051,'pipe',wind)
    P(xx,y-h,.125,1.084,.057,.182,'cobalt',.048,.027,'edge',wind)
   for u in (-1,1):
    P(xx+1.044*u,29.65,.082,.059,5.86,.158,'dark',.039,.023,'pipe',wind)
    for k in range(9):P(xx+u*1.052,24.16+k*1.34,.19,.061,.084,.087,'alloy',.038,.014,None,wind)""")
s=s.replace("   for k in (25.2,31.21,34.51):\n    P(d*2.69,k,.124,2.91,.069,.159,'pipe',.047,.019,'bronze',wind)","""   P(d*6.09,29.47,-.33,.488,6.23,.883,'cobalt',.25,.119,'pipe',wind)
   for a in range(7):
    P(d*6.23,24.61+a*1.66,.51,.295,.446,.141,'dark',.073,.031,'edge',wind)""")
s=s.replace("   P(42*d,-64,14.61","""   for j,(y,z) in enumerate([(-83,10.5),(-72,12.67),(-51,12.56),(-37,11.2)]):
    for u in (-1,1):
     x=43*d+u*11.76
     P(x,y,z-2.68,1.42,.571,3.49,'cobalt',.461,.129,'pipe')
     for k in range(3):
      self.tube((x+(k-1)*.61,y-.39,z+.042),(x+(k-1)*.61,y+.39,z+.042),.361,'patina' if k==0 else 'pipe',16)
   for u in (-1,1):
    self.tube((43*d+11.76*u,-87,3.31),(43*d+11.76*u,-86,8.51),1.114,'slate',16)
    self.tube((40*d+11.76*u,-28,8.12),(39*d+10.61*u,-26,5.51),1.12,'pipe',16)
   P(42*d,-64,14.61""")
s=s.replace('    self.grille(F,x,.06,8.49,1.27,4.18,10)','    self.hatch(F,x,.06,8.49,1.27,4.18,"slate")').replace('   self.grille(maps,x*d,-44.1,20.66,2.81,3.24,6)','   self.hatch(maps,x*d,-44.1,20.66,2.81,3.24,"cobalt") if x==22 else self.rack(maps,x*d,-44.1,20.66,2.81,3.24)')
s=s.replace('  self.grille(maps,0,-24,21.872,5,8.74,12)','  self.grille(maps,0,-22,21.872,4.87,6.72,12)')
put('yard',s)
s=get('plates').replace("      self.facekit(panelmap","""      if tag=='Pod' and k in (0,1,9,10):continue
      if i==2 and tag in ['Core','Arch','Bridge','Blade'] and k in (0,1,10,11):
       if j%2==0 and k==11 and ix==0 and min(wa,ha)>3.6 and jt==0:
        self.hatch(panelmap,0,0,.403,wa*.58,ha*.61,mat)
       continue
      self.facekit(panelmap""").replace('min(.051,wa*.056,ha*.062)','min(.084 if tag in ("Arch","Blade","Jaw","Cheek","Shoulder") else .052,wa*.056,ha*.062)')
put('plates',s)
s=get('surface').replace('(.213,.085,.017),.56,.189','(.056,.027,.013),.26,.115').replace("=.286","=.163").replace('=.21\n','=.369\n').replace('4.84,4.13','4.68,5.72').replace('.83,.385','.79,.427').replace('.87,.31','.82,.377').replace('.78,.324','.754,.389')
put('surface',s)
s=get('build').replace("else:\n for j,(o,c,cam,pts) in enumerate(fleet):","""if not release or 'stills' in sys.argv:
 s.cycles.samples=42 if release else 28
 for j,(o,c,cam,pts) in enumerate(fleet[:3]):""")
put('build',s)
