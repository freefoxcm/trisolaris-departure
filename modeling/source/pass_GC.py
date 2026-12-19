picks=[10,20,21]
def match_livery(p):
 # Reuse the ship's actual hull material slots, never copy over the paints of another class.
 inv=p.ax.inverted()
 for f in p.bm.faces:
  if not f.verts[0][p.layer].keys():continue
  m=f.material_index;x,y,z=inv@f.calc_center_median()
  if p.i>=19:
   if m==50:m=9 if z<2 else 24
   elif m==51:m=45
   elif m==52:m=45 if y>50 else 48
   elif m==53:m=32
   elif m==8 and y>32:m=45
   elif m==25 and y>31:m=48
  else:
   if m==50:m=8 if z>11.5 else 25
   elif m==51:m=44 if z>18.2 else 24
   elif m==52:m=17
   elif m==53:m=16
   elif m==25 and z>21.25:m=9
  f.material_index=m
def ring_seat(i):
 p=GFore(i);P=p.panel
 # Same profile as the adjacent keel, extending under the ring. Preserve the ring's own mesh.
 for d in (-1,1):
  rows=[]
  for y,x,b,a,h,z in [(-17.34,16.83,9.41,7.12,5.41,-4.2),(-7.98,19.42,9.55,8.13,6.41,-5.89),(6.2,20.93,10.73,8.14,7.51,-6.94),(22.16,22.16,11.35,8.87,9.12,-7.11),(32.05,22.91,11.61,10.16,10.04,-7.21),(39.21,22.43,10.39,9.51,9.63,-6.81),(46.62,20.9,8.23,8.06,7.66,-4.58),(53.3,16.72,6.31,6.61,4.14,-3.5)]:
   q=[(a,b),(x*.75,h),(x-.86,h-2.78),(x,h-4.04),(x,z+2.69),(x-1.36,z+1.22),(a,z)]
   row=[(d*u,y,v) for u,v in q]
   rows.append(row if d>0 else row[::-1])
  m=[9,45,48,24,9,25,9]
  p.skin(rows,m if d>0 else m[:-1][::-1]+m[-1:])
  # Swept buttresses with a broad bearing surface under the ring.
  rows=[]
  for y,u,w,z,b in [(13.0,9,6,10.42,4.8),(22.1,10,7.4,14.19,5.11),(33.5,11.39,7.8,19.32,5.66),(38.91,11.82,7.07,22.68,6.17),(43.24,12.03,6.45,22.86,7.8),(45.01,11.98,6.11,21.84,7.93),(49.83,11.42,5.17,13.75,6.9),(53.13,10.51,3.76,8.62,5.86)]:
   q=[(u-w,z-.69),(u-w+.96,z),(u+w*.56,z),(u+w,z-1.23),(u+w+.98,b+1.23),(u+w,b),(u-w-.49,b)]
   row=[(d*x,y,v) for x,v in q]
   rows.append(row if d>0 else row[::-1])
  m=[25,9,45,24,9,25,25]
  p.skin(rows,m if d>0 else m[:-1][::-1]+m[-1:])
  def side(a,t,h):
   return (d*(22.91-(t-32.05)*.48/7.16+h),t,-d*a+.41)
  P(0,35.56,-.24,3.48,3.02,.351,9,.73,.08,25,axis=side)
  P(0,35.56,.088,3.17,2.71,.156,48,.58,.05,9,axis=side)
  for j in range(2):
   P(-d*1.58,34.38+j*2.16,.196,.192,.64,.117,28,.098,.033,axis=side)
  # Two subdued indicators at the forward rim.
  def prow(x,z,h):
   return (x,p.tip-.86+.93*z+h,-z)
  p.tip=68.8 if i==20 else 69.72
  P(d*3.13,.23,.166,.83,.129,.102,21,.111,.022,9,axis=prow)
 match_livery(p)
 p.finish()
def tanker_deck(i):
 p=GFore(i);p.zone=1
 # Taper the tank-side apron and replace the hot angular glints with the parent trim.
 inv=p.ax.inverted()
 for v in p.bm.verts:
  if 1 not in v[p.layer]:continue
  q=inv@v.co
  if q.z<21 and abs(q.x)>18 and q.y>35:
   q.x*=1-.045*max(0,min(1,(abs(q.x)-18)/10))
   v.co=p.ax@q
 match_livery(p);p.finish()
for gi in (19,20):ring_seat(gi)
tanker_deck(9)
s['修订说明']='三体舰队 · 预警舰收短舰首并加宽环座，补给舰采用横向舰桥。'
# end GC
