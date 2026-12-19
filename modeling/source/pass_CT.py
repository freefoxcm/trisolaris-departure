selection=["aft","escort","cargo"]
def rear_refit():
 for i in (1,2,3,4,10,11,12,13):
  p=Fold(i);P=p.panel;T=p.strut;B=p.spine;bm=p.bm
  ax=p.ax;inv=ax.inverted()
  # Remove the entire former four-pod termination. Cuts are buried inside the sealed forward bulkhead.
  bm.transform(inv)
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00002,plane_co=(0,-94,0),plane_no=(0,1,0),clear_inner=True)
  bm.transform(ax)
  m=vessels[i].data.materials
  def phosphor(slot,c,w):
   mt=m[slot].copy();m.append(mt)
   mt.name='三体舰队 · 光栅 %02d.%02d'%(i,len(m))
   q=bs(mt);q['Emission Color'].default_value=(*c,1);q['Emission Strength'].default_value=w
   q['Base Color'].default_value=(*c,1);return len(m)-1
  blue=phosphor(4,(.122,.476,.945),2.71)
  core=phosphor(4,(.416,.771,1),4.61)
  # Closed transom. Two apertures share a keel web, roof, and ventral armour.
  y0=-124.6-(i%3)*1.55
  flare=(0,1.46,-.1,1.18)[(i-1)%4]
  def contour(xmin,xmax,bottom,top,r1,r2):
   return [(xmin+r1,bottom),(xmax-r2,bottom),(xmax,bottom+r2),(xmax,top-r2),(xmax-r2,top),(xmin+r1,top),(xmin,top-r1),(xmin,bottom+r1)]
  for d in (-1,1):
   def ring(y,pts):
    return [p.vertex((d*x,y,z)) for x,z in (pts if d>0 else pts[::-1])]
   def link(a,b,mat,rev=False):
    for j in range(8):
     poly=[a[j-1],a[j],b[j],b[j-1]]
     p.face(poly[::-1] if rev else poly,mat)
   outer=ring(y0+.52,contour(.08,32.5+flare,-9.9,10.74,1.44,5.84))
   last=outer
   for y,w,bot,top,rad,ma in [(y0+1.31,33.42+flare,-10.47,11.52,6.14,21),(y0+4.42,33.91+flare,-10.83,11.94,6.2,25),(-105,35.48+flare,-11.3,12.64,6.23,24),(-93,35.12+flare,-10.78,12.27,6.16,24),(-84,33.95,-10.32,11.91,5.81,8),(-76,30.91,-9.58,10.66,5.45,13)]:
    new=ring(y,contour(.08,w,bot,top,1.41,rad))
    link(last,new,ma,True);last=new
   p.face(last[::-1],9)
   # A sloping thick lip, recessed reveal, ribbed luminous core.
   last=outer
   for dep,xl,xr,bt,tp,r1,r2,ma in [(.51,3.12,30.54+flare,-6.81,7.41,1.75,4.38,24),(.04,3.73,30.07+flare,-6.38,6.91,1.52,4.12,0),(.04,4.49,29.13+flare,-5.68,6.23,1.21,3.5,9),(.62,4.92,28.64+flare,-5.39,5.91,1.14,3.2,21),(2.9,5.28,28.23+flare,-5.23,5.75,1.1,3.06,25),(3.06,5.38,28.04+flare,-5.02,5.53,1,2.92,3),(6.2,6.48,26.81+flare,-3.95,4.73,.81,2.43,9),(6.32,6.94,26.27+flare,-3.5,4.18,.81,2.28,21)]:
    new=ring(y0+dep,contour(xl,xr,bt,tp,r1,r2))
    link(last,new,ma);last=new
   p.face(last,blue)
   for j in (-1,0,1):
    B([(t,d*(16.53+flare*.5),.34+2.03*j,w+flare*.5,.33) for t,w in [(y0+5.88,8.18-abs(j)),(y0+6.34,8.41-abs(j))]],core,.45)
   for j in (0,1,2,3,4):
    x=8.24+j*(4.14+flare*.22)
    B([(y0+.9,d*x,.32,.166,5.44 if j!=4 else 4.84),(y0+2.3,d*x,.32,.34,5.54 if j!=4 else 4.91),(y0+6.31,d*(x+.38),.31,.21,4.52)],25,.47,0)
   # Cheek armour wraps past the cylinder cut line into the old ship, with inset tracks.
   B([(y0+3,d*(31.47+flare),.33,2.71,4.67),(-106,d*(33.6+flare),.47,3.34,6.48),(-91,d*(33.28+flare),.49,3.5,6.37),(-80,d*(31.51+flare),.51,3.27,5.64),(-71,d*30.92,.47,2.49,3.91)],25,.72,0)
   for j,(a,c) in enumerate([(y0+7.8,-106.7),(-105.9,-89.1)]):
    def sidepos(y):return 36.98+flare-max(0,-106-y)*.153
    B([(u,d*sidepos(u),.57,.56,3.75) for u in [a,a+.8,c-.8,c]],24,.49,8)
    B([(u,d*(sidepos(u)+.52),.38,.22,1.32) for u in [a+1.03,c-1.03]],41,.48)
    for k in range(3):
     h=a+1.68+k*2.97
     B([(u,d*(sidepos(u)+.72),.42,.1,.34) for u in [h,h+1.68]],28 if j==1 else 3,.39)
   def plane(u,t,h):return (u,t,11.96+(t-y0-4)*.037+h)
   P(d*17,-107.91,-.74,10.14,10.84,1.34,9,2.4,.28,8,axis=plane)
   P(d*17,-107.91,.53,9.41,10.12,.72,24,2.33,.17,25,axis=plane)
   P(d*19,-108.21,1.18,5.46,7.61,.47,34,.81,.127,axis=plane)
   for n in range(7):
    P(d*19,-114.14+1.96*n,1.58,4.76,.58,.49,21 if n==0 else 25,.34,.107,axis=plane)
   for h in [-116.38,-113.81]:
    P(d*10.39,h,1.23,1.34,.94,.134,32 if h<-116 else 17,.31,.041,axis=plane)
   # Lock the seam between the upper shoulder plates.
   B([(-54.9,d*26,8.84,5.69,1.98),(-50,d*25.7,9.76,7.64,1.76),(-47.6,d*25.6,9.78,7.81,1.93),(-45.52,d*25.4,9.68,7.61,1.74),(-42,d*25,8.84,6.42,1.88)],25,.5,8)
   P(d*26.2,-47.58,11.62,4.98,.94,.44,24,.47,.094,0)
  B([(y0-.42,0,.17,1.92,8.47),(y0+.55,0,.24,2.67,10.84),(-104,0,.48,3.11,11.87),(-76,0,.54,4.15,9.87)],25,.41,21)
  B([(y0+.33,0,9.82,19.04,.92),(y0+2.4,0,10.78,22.36,1.35),(-111,0,11.18,23.46,1.32),(-96,0,11.38,13.2,1.55),(-79,0,9.61,11.71,1.31)],8,.68,25)
  B([(y0+.06,0,-9.29,21.83,.97),(y0+2.24,0,-10.03,24.73,1.37),(-97,0,-10.48,24.79,1.44),(-78,0,-9.75,17.74,1.28)],9,.62,24)
  p.finish()
  for slot,c,f in [(24,(.124,.138,.153),.63),(0,(.151,.175,.198),.49),(8,(.11,.122,.138),.51)]:
   coat_ship(i,slot,c,f,.47,.43)
rear_refit()

def tenders():
 for i in (8,9,17,18):
  p=Fold(i);B=p.spine;P=p.panel
  # The side rails carry past the tank ends and return into the angular bow.
  p.hull([(-96,31,11.1,-10.42),(-87,36.81,12.53,-12.81),(-72,37.83,12.88,-13.17),(-7,36.18,11.73,-13.44),(39,34.67,11.45,-12.14),(59,29.41,10.36,-10.21),(87,18.4,7.78,-7.1),(99,13.72,5.64,-4.9)],25,8)
  for d in (-1,1):
   p.cuff(d*27,-110.5,0,12,d,1.37,8)

   # Lower keel is uninterrupted. Two tapered sill plates hold the cargo row clear of it.
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-106,27,-9.72,8.88,2.81),(-92,31.19,-10.4,10,4.37),(-76,34,-13.24,11.32,4.21),(14,34.6,-14.22,11.13,3.21),(53,33.16,-11.48,9.15,3.51),(84,16.9,-7.52,4.73,2.48)]],24,.66,9)
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-105,26,9.82,9.27,2.43),(-89,32,11.48,10.51,4.31),(-71,34.53,13.29,10.72,3.57),(-22,35.62,13.73,10.01,3.61),(31,35.33,13.42,9.87,3.74),(48,32.18,11.81,8.62,3.22),(69,21,9.31,6.31,1.91)]],24 if i in [8,17] else 0,.52,8)
   # Restrain the exposed ends of each tank, leave the brushed cylinder visible.
   y=-80
   for j,span in enumerate([(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]):
    end=y+span-3
    if (j+i+(d==1))%3:
     ox=d*45.5
     for sign in [-1,1]:
      for a0,b0 in [(y+.82,y+7.72),(end-7.8,end-.81)]:
       B([(a0,d*43,sign*10.83,3.27,3.98),(a0+1.22,ox,sign*10.68,2.53,4.83),(b0-1.26,ox,sign*10.31,2.62,4.76),(b0,d*43,sign*10.13,3.9,3.87)],8,.52,25)
       P(d*48.06,(a0+b0)*.5,sign*10.71-1.32,.22,1.03,2.64,14 if sign>0 else 21,.12,.081)
    q=(y+end)*.5
    if end<52:
     P(d*35,q,16.61,6.32,(end-y)*.416,1.02,25,.96,.221,21)
     P(d*35,q,17.53,5.4,(end-y)*.37,.51,0 if j%2 else 24,.93,.16,8)
     for g in [-1,1]:P(d*35+g*3.82,q,18.01,.39,(end-y)*.305,.24,9,.16,.062)
    y=end+3
  # Transfer the original lettering to the vertical face of the new cap rail.
  ax=p.ax.inverted()
  for f in p.bm.faces:
   if f.material_index not in (16,17):continue
   if all(abs(abs((ax@v.co).x)-41.045)<.001 for v in f.verts):
    for v in f.verts:
     co=ax@v.co;co.x=math.copysign(46.63,co.x);v.co=p.ax@co
  for d in [-1,1]:
   B([(y,d*x,16,w,h) for y,x,w,h in [(-83,40.43,1.1,1.25),(-76,43.28,3.32,3.1),(-49,43.28,3.32,3.1),(-41,41.35,1.53,1.2)]],25,.41,9)
   for y in (-74.2,-54.9):P(d*46.58,y,13.99,.118,.76,3.98,32,.11,.061)
  p.finish()
tenders()
# end CT
