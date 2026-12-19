from pathlib import Path
D=Path(__file__).parent
def start(file):return (D/(file+'.py')).read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('yard')
def splice(a,c,repl):
 global s
 i=s.index(a);j=s.index(c,i)
 s=s[:i]+repl+s[j:]
splice("   self.batch(('左' if d<0 else '右')+' · 四联","   for u in [-1,1]:", """   self.batch(('左' if d<0 else '右')+' · 武器单元')
   self.prism(d)
   self.batch(('左' if d<0 else '右')+' · 舱后检修廊')
""")
splice("  self.batch('前部外廊","   for h in [4.37", """  self.batch('舰尾 · 主推进器')
  self.engine_room()
  for d in [-1,1]:
""")
s=s.replace('下层船坞及尾锥','舰首 · 驾驶舱与腹部船坞').replace('   self.nozzle(d*3.3,-83,0,2.46)',"""   F=frame((0,-83,0),X,Z,-Y)
   P(2.87*d,0,-.572,2.98,2.65,1.23,'slate',1.1,.227,'pipe',F)
   self.windows(F,2.71*d,.13,.613,2.364,4,'warm')
   for k in (-1,1):P(d*2.76,k*1.26,.51,2.81,.355,1.19,'shell',.21,.073,'edge',F)""")
s=s.replace("y=-68+j*12.36","y=(-68,-57.8,-42.6)[j]").replace(".82 if k==0 else .56","(1.03,.684,1.19)[j] if k==0 else .43").replace("y=-21+j*5.26","y=(-21,-16.74,-10.26,-5.9,.98,5.83,10.42)[j]")
s=s.replace("   self.stamp(maps,42*d,-66,16.016,6.76,self.serial)","   self.stamp(frame((42*d,-66,16.016),-X,-Y,Z),0,0,0,6.76,self.serial)")
s=s.replace("  self.nightshift()","  self.nightshift()\n  self.backbone()")
s=s.replace("  self.hinge(d)","  self.hinge(d)\n   self.fairings(d)")
s=s.replace('  P(0,0,-6.24,10.94,6.86,13.58,\'cobalt\',3.45,.6,\'pipe\',F)',"""  for lo,hi,w,h,m in [(-6.4,4.85,10.67,7.09,'slate'),(4.61,5.44,10.31,6.94,'pipe'),(5.31,6.43,9.87,6.28,'dark'),(6.24,6.96,9.57,6.,'slate')]:
   P(0,0,lo,w,h,hi-lo,m,3.93,.235,'pipe',F)
  for k in range(13):
   x=(k-6)*1.22
   P(x,0,5.17,.232,6.56,1.37,'cobalt' if k%4 else 'patina',.147,.063,'edge',F)""")
s=s.replace("  for j in range(3):\n   y=-36+10*j","  for j in range(3):\n   y=-36+10*j").replace('tau/18','tau/64').replace("for k in range(18)])","for k in range(64)])").replace("   self.loft(rings,'cobalt',lambda l,k:","   self.smooth.update(range(len(self.f),len(self.f)+64*5))\n   self.loft(rings,'cobalt',lambda l,k:")
s+="""
 def prism(self,d):
  # Closed decorative light wells in a cloverleaf armour mask.
  P=self.panel;F=frame((43*d,-88,-1),X,Z,-Y)
  P(0,0,-2.21,13.36,12.66,3.13,'slate',4.74,.296,'pipe',F)
  P(0,0,.71,12.71,11.96,.719,'gap',4.35,.163,'alloy',F)
  for k in [-1,1]:
   P(k*12.18,0,.88,1.28,7.92,4.28,'graphite',.847,.223,'edge',F)
   P(k*12.19,0,5.09,.94,6.04,.327,'oxide',.61,.061,'pipe',F)
   P(0,k*11.42,.74,8.19,1.21,3.86,'cobalt',.85,.213,'edge',F)
   for j in range(-4,5):
    P(j*1.59,k*11.48,4.54,.54,.638,.261,'patina' if j%4==1 else 'pipe',.17,.063,'slate',F)
  for a in [-1,1]:
   for k in [-1,1]:
    H=frame(F(5.57*a,5.17*k,0),X,Z,-Y)
    self.lathe(H,[(-.87,5.04,'dark'),(1.89,5.12,'cobalt'),(2.464,4.97,'alloy'),(2.58,4.81,'cinder'),(3.26,4.81,'graphite'),(3.5,4.51,'pipe'),(3.53,3.94,'cobalt'),(3.24,3.77,'bronze'),(1.71,3.68,'cinder'),(1.6,3.01,'dark'),(1.78,2.66,'pipe'),(1.82,2.49,'tarnish'),(1.86,2.33,'glass')],64,'honey')
    for m in range(8):
     ang=tau*(m+.5)/8
     def leaf(x,y,z):return H(y*cos(ang)-x*sin(ang),y*sin(ang)+x*cos(ang),z)
     P(.04,4.34,3.39,1.464,.532,.518,'cobalt' if m%3 else 'slate',.25,.104,'pipe',leaf)
     P(0,3.48,1.58,.43,.451,1.33,'patina',.237,.157,'edge',leaf)
     P(0,2.19,1.81,.397,.448,.23,'amber' if m%2==0 else 'bronze',.107,.036,'cinder',leaf)
    self.lathe(H,[(1.74,1.87,'bronze'),(2.11,1.78,'dark'),(2.21,1.43,'amber'),(2.34,1.06,'honey'),(2.4,.72,'bronze'),(2.423,.627,'glass')],12,'warm' if a*d!=k else 'amber')
  self.rim(F,0,0,1.41,1.97)
  for a in [-1,1]:
   self.spine([(y,d*43,z*a-1,w,h) for y,z,w,h in [(-94,11.2,7.44,.92),(-91,12.55,9.11,1.31),(-86,13.01,9.43,1.57),(-78,14.59,7.74,1.23),(-75,14.67,6.71,.811)]],'slate','pipe')
 def engine_room(self):
  F=frame((0,104,0),X,Z,Y);P=self.panel
  P(0,0,-7.24,18.15,8.6,7.96,'slate',4.52,.42,'edge',F)
  P(0,0,.42,17.8,8.31,1.02,'dark',4.67,.211,'alloy',F)
  for d in (-1,1):
   for k in (-1,1):
    P(d*11.3,k*6.78,1.29,3.53,.772,.806,'cobalt',.59,.13,'pipe',F)
    self.slot(F,d*11.3,k*6.78,2.04,2.79,.261,'cold')
  for j in [0,-1,1]:
   a=len(self.v)
   self.nozzle(11.62*j,-106.1 if j else -107.5,0,4.66 if j else 6.29)
   for k in range(a,len(self.v)):
    x,y,z=self.v[k];self.v[k]=(x,-y,z)
  for d in [-1,1]:
   self.spine([(y,0,d*z,w,h) for y,z,w,h in [(88,8.15,16.44,1.84),(96,9.54,15.41,2.19),(103,8.58,14.31,1.49),(106,8.46,12.62,.512)]],'cobalt','pipe')
 def backbone(self):
  self.batch('舰桥 · 分层侧廊与防滑步道')
  P=self.panel
  for d in [-1,1]:
   F=frame((d*10.24,-12,20.31),Y,Z,d*X)
   P(0,0,-2.17,15.21,1.95,2.05,'dark',1.34,.174,'pipe',F)
   for side in [-1,1]:
    P(-.3,1.49*side,-.71,15.87,.376,1.23,'slate',.314,.109,'pipe',F)
   for j in range(7):
    x=-12.6+j*4.13
    if j in (0,4,5):self.windows(F,x,0,-.009,1.86,4,'warm')
    else:self.grille(F,x,0,-.04,1.874,.879,5)
    P(x-1.96,0,-.28,.156,1.42,.641,'pipe',.108,.054,'edge',F)
   for k in range(3):
    self.pipe([(d*(12.04+.51*k),-31,17),(d*(12.04+.51*k),-25,18.9),(d*(11.92+.51*k),-8,18.3),(d*(11.21+.51*k),1,17.7),(d*10,9,16)],.184,'pipe' if k else 'tarnish')
   for x in (7.47,8.93):
    self.tube((d*x,-23,23.06),(d*x,-8,22.37),.092,'alloy')
    for j in range(6):self.tube((d*x,-23+j*3,20.87),(d*x,-23+j*3,23.06-.139*j),.086,'pipe')
   for j in range(19):
    P(d*8.2,-22.8+.751*j,21.18,.879,.234,1.874-j*.032,'cobalt' if j%4 else 'patina',.116,.08,'pipe')
 def fairings(self,d):
  P=self.panel
  for x,z in [(22,16),(43,17.24)]:
   F=frame((x*d,-39,z),d*X,Z,Y)
   for side in [-1,1]:
    P(0,side*2.11,-4.43,4.91,.424,6.25,'cobalt',.343,.171,'pipe',F)
   P(0,0,-2.64,4.31,2.05,3.81,'dark',1.15,.177,'edge',F)
   for j in range(7):
    P((j-3)*1.07,0,.75,.195,1.87,.973,'slate',.132,.088,'pipe',F)
   for side in [-1,1]:
    self.pipe([F(3.7*side,4.21,-7),F(3.7*side,4.18,-1.9),F(3.7*side,1.32,2.06),F(3.7*side,-2.61,2.06),F(3.7*side,-3.47,-.71)],.239,'pipe')
  for j in range(4):
   x=28+j*3.34
   self.pipe([(d*x,-50,18),(d*x,-38,18.62),(d*x,-36,16.81),(d*x,-36,11.57),(d*x,-39,9.52)],.397,'pipe' if j!=2 else 'patina')
   for y,z in [(-37.22,17),(-37.21,12)]:
    P(d*x,y,z,1.12,1.74,.579,'cobalt',.34,.124,'pipe')
"""
save('yard',s)
s=start('plates')
i=s.index('  rings=[]\n  for y,x,z,w,h');j=s.index(' def run(',i)
s=s[:i]+"""  rings=[]
  fillet=self.i in [0,2] and min(min(w,h) for y,x,z,w,h in rows)>.45
  for y,x,z,w,h in rows:
   k=min(w,h)*corner
   path=[V((x+u,y,z+v)) for u,v in [(w,-h+k),(w-k,-h),(-w+k,-h),(-w,-h+k),(-w,h-k),(-w+k,h),(w-k,h),(w,h-k)]]
   if not fillet:rings.append(path);continue
   ring=[]
   for j,pt in enumerate(path):
    l,r=path[j-1],path[(j+1)%8];w0=min(.29*min((pt-l).length,(pt-r).length),1.34)
    a=pt+(l-pt).normalized()*w0;c=pt+(r-pt).normalized()*w0
    for k in range(5):
     t=k/4;ring.append((1-t)**2*a+2*(1-t)*t*pt+t*t*c)
   rings.append(ring)
  if fillet:
   self.smooth.update(range(len(self.f),len(self.f)+40*(len(rings)-1)))
  self.loft(rings,mat,lambda j,k:edge if ((k//5 if fillet else k)%2==0) else mat)
"""+s[j:]
save('plates',s)
s=start('surface').replace('4.68,5.72','5.33,3.01').replace("h.inputs['Strength'].default_value=.32","h.inputs['Strength'].default_value=.43").replace("(-2.3,-3.2,2.76)","(-1.83,-3.77,2.24)").replace('=.176','=.209').replace('(.102,.123,.15)','(.068,.083,.108)')
save('surface',s)
