picks=[4,7,6]
ATTACK_W=(5,6,7,14,15,16)
ESCORT_W=(1,2,3,4,10,11,12,13)
class Plating(Fold):
 def __init__(self,i):
  super().__init__(i);self.zone=0
 def trim(self,i):
  bm=self.bm;bm.transform(self.ax.inverted())
  old=[v for v in bm.verts if 0 in v[self.layer]]
  assert old
  bmesh.ops.delete(bm,geom=old,context='VERTS')
  if i in ATTACK_W:
   # Discard the parallel tips and taper the old shoulder ends under the new skin.
   cut=14.
   bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00002,plane_co=(0,cut,0),plane_no=(0,1,0),clear_outer=True)
   for v in bm.verts:
    if v.co.y>-3.0:
     u=(v.co.y+3)/17
     v.co.x*=1-.177*u*u;v.co.z*=1-.267*u*u
  elif i in (3,12):
   # Remove the old pair of ridges that extend outside the deck and the fork at the bow.
   for v in bm.verts:v.tag=False
   discard=[]
   for v in bm.verts:
    if v.tag:continue
    todo=[v];vv=[]
    while todo:
     k=todo.pop()
     if k.tag:continue
     vv.append(k);k.tag=True
     for e in k.link_edges:
      u=e.other_vert(k)
      if not u.tag:todo.append(u)
    ya=min(k.co.y for k in vv);yb=max(k.co.y for k in vv)
    if (yb>106 and ya>-14) or (-6.01<ya<-5.99 and 38.99<yb<39.01 and min(k.co.z for k in vv)>8.8):discard.extend(vv)
   print('relief trim',i,len(discard),flush=True)
   bmesh.ops.delete(bm,geom=discard,context='VERTS')
  bm.transform(self.ax)
 def prow(self,stations,mm):
  # Clockwise sections in XZ with a flat continuous top, recessed waist and broken lower chine.
  rows=[]
  for y,w,h,l in stations:
   t=h-l
   half=[(.57*w,h),(.61*w,h-.013*t),(.926*w,h-.23*t),(.978*w,h-.29*t),(w,h-.33*t),(w,h-.43*t),(.95*w,h-.46*t),(.943*w,h-.58*t),(.981*w,h-.61*t),(.957*w,h-.696*t),(.681*w,l+.062*t),(.573*w,l)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[::-1]])
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for j in range(24):
     l=(j+1)%24
     col=mm[min(j,22-j)] if j!=23 else mm[-1]
     if k==len(rows)-1:col=21
     self.face([last[j],last[l],vs[l],vs[j]],col)
   else:self.face(vs[::-1],25)
   last=vs
  self.face(last,25)
 def tier(self,rows,mat,bezel=0):
  rr=[]
  for z,y0,y1,w0,w1,d in rows:
   side=[(w0-d,y0),(w0,y0+d),(w0,y0+(y1-y0)*.36),(w1,y1-d),(w1-d,y1)]
   rr.append([(x,y,z) for x,y in side]+[(-x,y,z) for x,y in side[::-1]])
  self.shell(rr,mat,bezel)
def wedge(i):
 p=Plating(i);p.trim(i);P=p.panel;B=p.spine
 v=(i-5)%9;wt=[26.84,28.8,21.17][v]
 tip=[67.,65.5,66.1][v]+(.51 if i>10 else 0)
 def top(y):return 16.46-.199*y
 def lo(y):return -11.07+.124*y
 w1=wt*.852;w2=wt*.587;nw=[6.86,8.11,5.8][v]
 seq=[(-17,9.1,11.7,-5.76),(-9,16.7,13.04,-7.5),(-1,wt*.846,14.68,-8.42),(8,wt,top(8),lo(8)),(13.72,wt*.978,top(13.72),lo(13.72)),(26,w1,top(26),lo(26)),(46,w2,top(46),lo(46)),(tip-3.5,nw+1.33,top(tip-3.5),lo(tip-3.5)),(tip-.47,nw,top(tip-.47),lo(tip-.47)),(tip,nw-.39,top(tip)-.27,lo(tip)+.28)]
 p.prow(seq,[0,13,0,25,8,9,34,9,25,13,8,9,24])
 # Sloped upper insets and a forward recessed dark lip.
 def roof(u,t,z):return(u,t,top(t)+z)
 P(0,tip-.05,.31,nw*.664,.34,1.15,34,.22,.108,8)
 P(0,tip+.25,.69,nw*.478,.12,.38,6,.09,.044)
 p.lid([(-4.1,14.8),(4.1,14.8),(5.87,20.3),(3.21,46.3),(2.21,49),(-2.21,49),(-3.21,46.3),(-5.87,20.3)],lambda x,y:top(y)-.28,.595,25,9,.12)
 p.lid([(-3.67,16.6),(3.67,16.6),(5.07,20.56),(2.57,45.8),(1.86,47.5),(-1.86,47.5),(-2.57,45.8),(-5.07,20.56)],lambda x,y:top(y)+.28,.43,30,21,.112)
 for d in [-1,1]:
  # Armoured cheek seams change direction at the deck fold.
  def pt(y,k):return(d*(wt*(.852-(y-26)*.01325)*k),y,top(y))
  for a,e in [(13.75,24.93),(25.31,36.41),(36.76,45.55)]:
   poly=[pt(a,.41)[:2],pt(a,.55)[:2],pt(e,.55)[:2],pt(e,.41)[:2]]
   p.lid(poly,lambda x,y:top(y)-.07,.245,13 if a<20 else 24,9,.057)
   for j in (a+.86,e-.86):
    u=pt(j,.48)[0];P(u,j,.142,.33,.37,.138,41,.1,.04,axis=roof)
  for a,b1 in [(14,19.71),(20.06,25.24)]:
   B([(q,d*((wt*.978)+(w1-wt*.978)*(q-13.72)/12.28)*.952,top(q)-(top(q)-lo(q))*.53,.39,.55) for q in (a,b1)],27,.36,9)
  for j in range(4):
   y=51.33+j*1.66;P(d*1.99,y,-.05,.92,.514,.179,9 if j!=1 else 3,.17,.05,axis=roof)
 # One stepped spine returns into the deck behind the prow.
 p.tier([(8.54,-26,16,8.32,6.11,2.2),(12.93,-21,15.22,10.24,7.99,2.34),(15.7,-15,13.4,9.41,7.24,2.26),(16.1,-14,12.8,8.99,6.97,2.16)],25,8)
 p.tier([(15.93,-13.4,12.1,8.43,6.82,1.96),(16.32,-12.89,11.71,8.22,6.72,1.92),(18.49,-8.1,7.81,6.41,5.91,1.72),(18.86,-7.61,7.19,6.17,5.66,1.43)],24,0)
 P(0,-.4,18.72,4.34,5.33,.49,9,1.48,.11,21)
 P(0,-.4,19.15,3.77,4.78,.25,0,1.12,.07)
 P(0,-3.2,19.37,3.58,.54,.075,32,.13,.025)
 p.finish()
def shellhouse(i):
 p=Plating(i);p.trim(i);P=p.panel;B=p.spine
 # Enclosed sculpted dorsal silhouette. Offsets compensate the older CV shoulders.
 y=17.3 if i in (2,11) else 14.7
 scale=[1,.94,.91,1.025][(i-1)%4]
 def tier(rows,m,e):p.tier([(z,y+t,y+u,w*scale,v*scale,d) for z,t,u,w,v,d in rows],m,e)
 tier([(7.4,-21,24,12.38,10.78,3.61),(10.96,-20.8,23,15.44,11.8,3.45),(12.34,-19.62,22.7,15.43,11.64,3.42),(13.05,-18.92,22.12,14.87,11.21,3.21)],25,8)
 tier([(12.91,-18,21.16,13.83,10.42,2.83),(13.21,-17.6,21.03,13.72,10.23,2.78),(14.66,-17.19,20.71,13.72,10.23,2.72),(14.96,-17,20.57,13.5,10.08,2.64)],34,21)
 tier([(14.64,-18.44,20.49,14.07,10.91,3.06),(15.54,-18.46,21.76,14.86,11.53,3.26),(17.71,-18.22,21.43,14.76,11.42,3.21),(21.93,-15.51,14.8,11.61,9.82,3.25),(22.37,-14.76,14.43,11.13,9.33,2.97)],24,0)
 tier([(22.26,-14.3,13.81,10.76,8.82,2.76),(22.57,-13.92,13.44,10.49,8.51,2.48),(22.85,-13.74,13.11,10.36,8.43,2.45),(23.24,-13.11,12.48,9.97,8.09,2.21)],9,25)
 tier([(23.14,-12.98,12.22,9.79,7.94,2.13),(23.49,-12.52,11.76,9.43,7.61,2.03),(24.74,-10.73,8.34,8.12,6.63,1.88),(24.97,-10.34,8.02,7.82,6.38,1.87)],24,8)
 # One recessed transverse band and offset ceramic inlays.
 P(0,y+21.42,15.53,7.8*scale,.54,1.98,34,.49,.126,21)
 P(0,y+21.97,16.02,6.68*scale,.16,.87,27,.118,.056)
 for d in (-1,1):
  P(d*4.61*scale,y+22.12,16.21,1.82*scale,.097,.36,6,.076,.022)
  P(d*10.6*scale,y+12,12.98,.362,2.64,1.64,19,.24,.14,8)
  P(d*12.92*scale,y-5.4,13.03,.84,5.47,1.62,3,.39,.14,21)
 P(0,y-6.24,24.91,6.49*scale,.99,.141,32,.29,.043)
 P(0,y-4.57,24.91,6.32*scale,.34,.141,17,.17,.042)
 P(0,y+1.89,24.89,4.26*scale,3.46,.35,9,.92,.103,21)
 P(0,y+1.89,25.18,3.81*scale,3.03,.24,0,.73,.076)
 p.finish()
for wi in ATTACK_W:wedge(wi)
for wi in ESCORT_W:shellhouse(wi)
s['修订说明']='三体舰队 · 攻击舰一体舰艏与护卫舰封闭式舰背外罩。保留母舰、补给舰、预警舰。'
# end CW
