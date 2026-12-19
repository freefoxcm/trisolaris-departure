picks=[120,20,21]
class SurveyRefit(Fold):
 def __init__(self,i):
  super().__init__(i);self.zone=0
 def refit(self):
  P=self.panel
  for vv,a,c in gparts(self):
   if self.zone not in vv[0][self.layer]:continue
   cx,cy,cz=[(x+y)/2 for x,y in zip(a,c)]
   # Seat the four buried cover plates on the actual sloping shoulder.
   if abs(abs(cy)-27.72)<.06 and abs(cz-27.1)<.03 and abs(abs(cx)-26.375)<.05:
    for v in vv:v.co.x+=.83 if cx>0 else -.83
   # Vary satin returns on the keel and inset bay doors.
   if cz<-20.8 and abs(abs(cx)-19.8)<.12:
    for f in {f for v in vv for f in v.link_faces}:
     if f.normal.z<-.94 and f.material_index in (45,48):f.material_index=51 if cy>0 else 50
  # Annular bus retains its full diameter. Bevel the underside with two stepped concentric lips.
  for j in range(8):
   a=j*pi/4
   def radial(x,y,h):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)-6.4,h)
   def back(x,y,h):return radial(x,-y,-h)
   for r,w,m in [(76.41,1.31,50),(92.5,1.16,47)]:
    for k in range(2):
     theta=a-.378+k*.389
     self.shell([[(rr*cos(t),rr*sin(t)-6.4,h) for rr,h in [(r-w+.31,31.19),(r+w-.31,31.19),(r+w,31.5),(r+w,32.64),(r-w,32.64),(r-w,31.51)]][::-1] for t in [theta+.368*i/14 for i in range(15)]],m,9)
   # Underside of the main radial web.
   P(58,0,-33.36,16.73,4.72,1.18,48,1.1,.21,9,axis=back)
   P(58,0,-32.41,15.91,3.82,.53,9,1.,.148,47,axis=back)
   for k in (-1,1):
    P(58,2.98*k,-31.98,15.31,.48,.422,51,.22,.101,25,axis=back)
   for h in range(4):
    P(46.96+7.32*h,0,-31.97,3.46,2.04,.414,50 if h!=2 else 47,.57,.116,9,axis=back)
   # Alternate plain radial spars receive mounting plates on their upper surfaces.
   if not j%2:
    for n in range(3):
     P(47.8+10*n,0,37.29,4.78,4.52,.84,48,.82,.16,9,axis=radial)
     P(47.8+10*n,0,38.04,4.39,3.97,.32,50 if n!=1 else 47,.67,.091,9,axis=radial)
  # Thin longitudinal plates and connector strips below the engine housings.
  for d in (-1,1):
   def aft(u,t,h):return (-u,t,-h+.074*(-t-82))
   for x,w in [(7.58,3.13),(18.62,6.43),(27.79,2.21)]:
    P(d*x,-79.8,8.34,w,9.89,4.07,48,.91,.161,9,axis=aft)
    P(d*x,-79.8,12.26,w-.19,9.47,.42,50 if x<20 else 47,.82,.12,9,axis=aft)
    for h in [0,1]:
     P(d*x,-87.12+h*1.18,12.56,w-.88,.34,.39,9,.24,.071,47,axis=aft)
  self.finish()
for hi in (19,20):SurveyRefit(hi).refit()
s['修订说明']='三体舰队 · 预警舰超宽环阵，后掠双喷口与径向检修甲。'
# end HD
