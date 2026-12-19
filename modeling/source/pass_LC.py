class Shoulder(SternHalo,OriginalDeck):
 def __init__(self,i):
  SternHalo.__init__(self,i)
  self.setup(i)
  self.anchor=[21.3,21.4,24.3][self.v]-(.65 if self.port else 0)
  self.titan=TITAN;self.lip=TRIM;self.porcelain=IVORY;self.ox=RUST
  self.strip()
  self.old=len(self.bm.faces)
 def strip(self):
  # Reconstruct the original DC wing-panel islands, compare their coordinates,
  # and remove only these cladding islands from this hull.
  from collections import Counter
  expected=Counter()
  def key(p):return tuple(round(x,4) for x in p)
  def record(rows,*args):
   expected.update(key(self.ax@Vector(q)) for row in rows for q in row)
  self.shell=record
  for d in [-1,1]:
   for row in (0,1):
    lo,hi=(.424,.633) if row==0 else (.649,.889)
    if row==0:blocks=[(self.start+1.96,-58.31,24),(-58.15,-48.67,self.lip),(-48.53,-32.52,self.titan)]
    else:blocks=[(self.start+2.11,-53.81,self.lip),(-53.67,-49.64,self.ox),(-49.57,-47.91,self.porcelain),(-47.82,-44.74,self.ox),(-44.6,-25.74,self.titan)]
    for a,c,slot in blocks:
     self.band(d,lo,hi,a,c,-.27,.499,slot,9,-2.8)
     if c-a>8:
      for t in [a+.84,c-.96]:self.band(d,lo+.031,lo+.066,t,t+.33,.211,.141,9,3,-2.8)
   t=-42.53 if self.v!=1 else -41.48
   self.band(d,.695,.85,t,t+9.81,.049,.359,41,25,-2.8)
   for k in range(6):
    ty=t+.96+1.429*k
    self.band(d,.712,.83,ty,ty+.754,.324,.326,self.lip,9,-2.8)
  del self.shell
  old=[v for v in self.bm.verts if 1 in v[self.layer] and key(v.co) in expected]
  assert Counter(key(v.co) for v in old)==expected,(self.i,len(old),sum(expected.values()))
  oldset=set(old)
  assert all(e.other_vert(v) in oldset for v in old for e in v.link_edges)
  bmesh.ops.delete(self.bm,geom=old,context='VERTS')
  print(self.i+1,'replaced cladding',len(old),flush=True)
 def crown(self):
  super().crown()
  for d in [-1,1]:
   self.group('翼面过渡 '+('左' if d<0 else '右'))
   self.shoulder(d)
 def shoulder(self,d):
  # One continuous skin. The painted sections share vertices across each
  # colour change and each side is derived from its own hull section.
  def sat(a):return min(1.,max(0.,a))
  def smooth(a):
   a=sat(a)
   return a*a*(3-2*a)
  def surface(f,t):
   x,y,z=self.pt(f,t)
   z+=.255
   # Ease the outer chine into a low, broad oval. The central disk is level.
   u=abs(x-self.anchor);v=abs(y+42.15)
   rr=math.hypot(u,v)
   blend=1-smooth((rr-5.09)/(5.17+.202*v))
   fade=smooth((f-.418)/.073)*smooth((.892-f)/.083)*smooth((-t-32.44)/2.85)
   blend*=fade
   return d*x,y,z+(13.26-z)*blend
  # Sweep the colour band round the aft lip, then drop it back onto the chine.
  def stripe(f):
   u=(f*self.w-self.anchor)
   return -52.05+4.5*smooth(abs(u)/10.8)-1.15*(f-.42)
  # Regular sections plus explicit boundaries for the small inlaid louvres.
  fs=[.42,.425,.441,.456,.49,.53,.57,.603,.623,.64,.66,.684,.704,.721,.729,.74,.766,.79,.805,.819,.828,.844,.868,.884,.89]
  def grid(f):
   mid=stripe(f)
   a=self.start+2.11-2.8*(f-.424)
   c=-32.57-2.8*(f-.424)
   # z offsets along paint borders and longitudinal plate joins
   rows=[(a,-.098,SEAM),(a+.15,0,SEAM)]
   for j in range(1,7):rows.append((a+.15+(mid-4.37-a-.15)*j/6,0,TITAN))
   rows.extend([(mid-4.22,-.059,TRIM),(mid-4.12,-.059,SEAM),(mid-3.99,0,RUST)])
   for k in range(1,4):rows.append((mid-3.99+3.17*k/3,0,RUST))
   rows.extend([(mid,0,IVORY),(mid+.82,0,IVORY)])
   for k in range(1,4):rows.append((mid+.82+2.86*k/3,0,RUST))
   rows.extend([(mid+3.82,-.049,RUST),(mid+3.9,-.049,SEAM),(mid+4.06,0,TRIM)])
   for k in range(1,13):rows.append((mid+4.06+(c-.18-mid-4.06)*k/12,0,TITAN))
   rows.append((c,-.091,SEAM))
   return rows
  cols=[]
  for j,f in enumerate(fs):
   col=[]
   for t,off,m in grid(f):
    x,y,z=surface(f,t)
    if j in (0,len(fs)-1):off-=.081
    col.append((self.vertex((x,y,z+off)),self.vertex((x,y,self.pt(f,t)[2]-1.2)),m))
   cols.append(col)
  for j,(A,C) in enumerate(zip(cols,cols[1:])):
   for k in range(1,len(A)):
    m=A[k][2]
    if j==0 or j==len(cols)-2:m=SEAM
    top=[A[k-1][0],C[k-1][0],C[k][0],A[k][0]]
    self.face(top,m)
    if m in (TITAN,RUST,IVORY) and j not in (0,len(fs)-2):
     self.bm.faces.get(top).smooth=True
    self.face([A[k-1][1],C[k-1][1],C[k][1],A[k][1]],TITAN)
   for k in [0,-1]:
    self.face([A[k][0],A[k][1],C[k][1],C[k][0]],SEAM)
  for col in [cols[0],cols[-1]]:
   for a,c in zip(col,col[1:]):self.face([a[0],c[0],c[1],a[1]],SEAM)
  # Continuous return above the old service panel.
  self.band(d,.649,.889,-33.012,-25.74,-.27,.499,TITAN,9,-2.8)
  # Small recessed outboard vents, conforming to the changed sheet.
  def inset(f0,f1,a,c,base,high,mat):
   rows=[]
   for n in range(9):
    t=a+(c-a)*n/8
    margin=.006 if n in (0,8) else 0
    vals=[f0+margin+(f1-f0-2*margin)*j/6 for j in range(7)]
    row=[]
    for i,f in enumerate(vals+vals[::-1]):
     x,y,z=surface(f,t-1.9*(f-.68))
     if i<7:
      h=high-(.05 if i in (0,6) or margin else 0)
     else:h=base
     row.append((x,y,z+h))
    rows.append(row)
   self.shell(rows,mat,SEAM)
  inset(.763,.867,-37.65,-33.94,-.37,.146,SEAM)
  for j in range(5):
   t=-37.31+.645*j
   inset(.774,.856,t,t+.364,-.05,.261,TRIM if j!=3 else BRASS)
  # Tight dark reveal around the embedded ring. Allow the outer edge
  # to dip towards the side where the shoulder falls away.
  self.roundel(lambda u,v,h:(d*(self.anchor+u),-42.15+v,h),[(10.81,5.78,0),(13.18,5.89,TITAN),(13.34,5.66,TRIM),(13.38,5.42,SEAM),(13.36,4.99,BLACK)],BLACK,48)
  for j in range(10):
   a=tau*(j+.5)/10
   x=d*(self.anchor+5.56*cos(a));y=-42.15+5.56*sin(a)
   self.strut((x,y,13.22),(x,y,13.389),.101,SEAM,8)
for idx in (5,6,7,14,15,16):Shoulder(idx).build()
s['修订说明']='三体舰队 · 后置副炮与后掠翼面一体化。保留主炮、舰号及舰艏。'
