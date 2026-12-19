picks=[9,18,19]
class UnifiedBridge(CargoLoft):
 def finish(self):
  match_livery(self)
  inv=self.ax.inverted()
  for f in self.bm.faces:
   if not f.verts[0][self.layer].keys():continue
   x,y,z=inv@f.calc_center_median()
   # Keep seam covers unpainted, allow the hull paint to continue only on the large skins.
   if 1 in f.verts[0][self.layer] and f.material_index in (0,8,25,24) and z>18 and abs(x)>17.8:
    f.material_index=45 if z<21.21 else 47
   if f.material_index in (8,24) and y>60 and z>3 and abs(x)<14:f.material_index=45
   if f.material_index in (25,24) and y>51 and abs(x)>31 and z<10:f.material_index=48
   if f.material_index in (44,0) and y>65 and f.normal.z<.22:f.material_index=47
   if self.i==18 and f.material_index==9 and z>22.1 and abs(x)<20 and y>35:f.material_index=44
  super().finish()
 def cargo(self):
  v=self.v;P=self.panel
  yc=[48.1,49.92,54.18,48.94][v];W=[23.31,23.64,21.71,24.9][v]
  H=[25.98,26.24,27.83,26.32][v]
  # A single transverse bridge. Shoulder surfaces blend the cargo coaming into the foredeck.
  floor=[(19.8,16.5,13.04),(24.9,21.64,16.94),(32.61,22.76,18.91),(yc-10.34,W+.46,20.16),(yc-5,W+4.68,20.78),(yc+9.3,W+3.12,20.95),(yc+13.2,W+1.41,20.23),(70.,20.94,18.83),(76.,17.13,16.14)]
  rows=[]
  for y,w,t in floor:
   half=[(0,t),(.65*w,t),(.89*w,t-1.41),(w,t-4.01),(.913*w,10.47),(0,9.21)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[-2:0:-1]])
  self.skin(rows,[self.titan,self.titan,8,25,9,9,25,8,self.titan,self.titan])
  # Forward service deck closes the opening towards the cargo bay.
  self.spine([(12,0,12.5,14.38,1.75),(19.65,0,14.1,20.15,2.36),(27.3,0,15.56,22.6,2.84),(35.4,0,16.,22.96,3.51),(41.3,0,15.08,19.23,2.54)],25,.56,9)
  for d in (-1,1):
   rows=[]
   for y,r,top,f in [(23.3,24.4,15.83,13.),(31.,27.4,18.24,15.),(yc-6,30.12,19.34,16.71),(yc+7.4,31.03,19.04,16.8),(67.21,27.85,17.77,15.47),(72.,22.25,16.11,14.71)]:
    row=[(d*x,y,z) for x,z in [(f,top),(r-4.61,top-.45),(r-.5,top-3.53),(r,top-4.38),(r-1.,11.47),(f,11.31)]]
    rows.append(row if d>0 else row[::-1])
   self.skin(rows,[self.titan,8,self.lip,25,25,25] if d>0 else [25,25,self.lip,8,self.titan,25])

  # Octagonal horizontal courses with a recessed wraparound glazed clerestory.
  def course(dx,dy,cy,corner,z):
   return [(x,y+cy,z) for x,y in [(dx,-dy+corner),(dx,dy-corner),(dx-corner,dy),(-dx+corner,dy),(-dx,dy-corner),(-dx,-dy+corner),(-dx+corner,-dy),(dx-corner,-dy)]]
  courses=[(W+3.13,18.94,yc,6.63,15.11,9),(W+2.78,17.92,yc,6.51,19.1,25),(W+.35,15.61,yc,6.14,H-5.02,self.titan),(W-1.63,13.43,yc,5.68,H-4.47,self.lip),(W-2.39,12.7,yc,5.48,H-4.19,9),(W-2.92,12.19,yc,5.25,H-4.07,34),(W-3.15,11.92,yc,5.1,H-2.52,27),(W-2.29,12.71,yc,5.2,H-2.28,25),(W-2.28,12.72,yc,5.31,H-1.96,9),(W-4.67,10.45,yc-.41,4.24,H-.23,self.titan),(W-5.18,10.04,yc-.39,4.13,H,self.lip)]
  for j,(x,y,cy,r,z,slot) in enumerate(courses):
   now=[self.vertex(a) for a in course(x,y,cy,r,z)]
   if j==0:self.face(now[::-1],25)
   else:
    for k in range(8):self.face((prev[k-1],prev[k],now[k],now[k-1]),slot)
   prev=now
  self.face(now,self.titan)
  for d in (-1,1):
   # Lights are behind the upper lip and interrupted by solid frame sections.
   for j in range(5):
    t=yc-5.67+2.53*j
    self.spine([(u,d*(W-2.99),H-3.27,.153,.282) for u in (t,t+1.81)],28 if j!=v else 3,.27)
   for j in range(5):
    P(d*(1.47+2.29*j),yc+12.06,H-3.62,.806,.19,.602,28 if j!=3 else 3,.091,.064)
  P(0,yc-.23,H-.198,W-6.11,8.95,.314,9,3.76,.075,25)
  P(0,yc-.23,H+.061,W-6.48,8.61,.214,self.lip,3.51,.069,9)
  # A flush maintenance door shares the roof plane with a small registration patch.
  J=[-2.8,1.24,0.,3.3][v]
  P(J,yc+1.09,H+.23,7.98,5.19,.141,25,1.69,.042,9)
  P(J,yc+1.09,H+.34,7.62,4.89,.102,self.titan,1.63,.028,9)
  P(0,yc-5.91,H+.233,W-8.7,.95,.099,self.ox,.38,.029,9)
  for d in (-1,1):
   P(J+d*5.94,yc+4.67,H+.411,.82,.188,.108,9,.11,.031,25)
   P(d*(W-8.71),yc+.56,H+.211,.55,3.83,.143,25,.32,.051,9)
  # A sunken, two-piece threshold at the foot of the bridge.
  def apron(x,y,h):return (x,y,19.42-(y-68)*5.64/21.12+h)
  for d in (-1,1):
   P(d*8.31,72.47,.192,7.81,3.61,.199,25,.77,.06,9,axis=apron)
   P(d*8.31,72.47,.34,7.47,3.21,.139,self.titan,.61,.041,9,axis=apron)
   for j in (-1,1):
    P(d*(8.31+j*5.58),74.52,.428,.53,.27,.097,21,.161,.022,9,axis=apron)
  self.finish()


for gi in (8,17,18):UnifiedBridge(gi).build()
# end GD
