picks=[12,8,3]
def clear_last_fork(wi):
 p=Plating(wi);bm=p.bm;bm.transform(p.ax.inverted())
 if True:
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
    if (yb>106 and ya>-14) or (-6.01<ya<-5.99 and 38.99<yb<39.01 and min(k.co.z for k in vv)>8.1 and len(vv)==16):discard.extend(vv)
   print('relief trim',wi,len(discard),flush=True)
   bmesh.ops.delete(bm,geom=discard,context='VERTS')
 bm.transform(p.ax);p.finish()
for wi in [3,11]:clear_last_fork(wi)

def swept_plates(i):
 p=Plating(i);P=p.panel;v=(i-5)%9;wt=[26.84,28.8,21.17][v];tip=[67.,65.5,66.1][v]+(.51 if i>10 else 0)
 rows=[(8,wt),(13.72,wt*.978),(26,wt*.852),(46,wt*.587),(tip-3.5,[6.86,8.11,5.8][v]+1.33)]
 def width(t):
  for (a,x),(b,w) in zip(rows,rows[1:]):
   if t<=b:return x+(w-x)*(t-a)/(b-a)
  return rows[-1][1]
 for d in (-1,1):
  # Use the varying section width of the bow for fitted plate returns.
  def seat(f,t,h):
   w=width(t);top=16.46-.199*t;deep=top+11.07-.124*t
   return (d*(w*(.61+.316*f)+h*.56),t,top-(.013+.217*f)*deep+h*.84)
  def patch(t0,t1,l,r,h,depth,mat):
   # All layers follow the four local folds. No screen-space projection.
   yy=[t0,t0+.154]+[z for z in (13.72,26,46) if t0+.2<z<t1-.2]+[t1-.154,t1]
   rs=[]
   for j,t in enumerate(yy):
    f=.043 if j in (0,len(yy)-1) else 0
    row=[seat(u,t,g) for u,g in [(l+f,h),(r-f,h),(r-f,h+depth*.64),(r-f-.021,h+depth),(l+f+.021,h+depth),(l+f,h+depth*.64)]]
    rs.append(row[::-1] if d==1 else row)
   p.shell(rs,mat,9)
  for j,(a,b0) in enumerate([(10.91,18.85),(19.17,27.4),(27.65,37.1),(37.38,49.52),(49.83,58.72)]):
   patch(a,b0,.05,.957,-.166,.28,24 if j in (1,3) else 13)
   patch(a+.34,b0-.43,.118,.166,.098,.045,25)
   if j in (0,3):
    patch(a+1.38,b0-1.56,.28,.792,.08,.149,41)
    patch(a+1.82,b0-2.05,.341,.729,.203,.127,0)
    for k in (0,1):patch(a+2.21+k*.69,a+2.63+k*.69,.39,.691,.316,.087,9 if k else 3)
   if j==4:patch(a+.92,a+1.58,.36,.848,.074,.114,17)
   for yy in (a+.52,b0-.96):patch(yy,yy+.36,.72,.843,.071,.106,9)
  # Step around the smooth shoulder of the earlier airframe and return into the body.
  p.spine([(y,d*x,z,w,h) for y,x,z,w,h in [(-11.8,wt*.6,4.61,3.6,2.1),(-4,wt*.75,5.71,5.31,4.68),(5.5,wt*.842,5.34,wt*.183,5.67),(10.35,wt*.851,4.92,wt*.183,5.23),(17.3,wt*.772,4.54,wt*.142,3.26)]],25,.68,8)
  # Metallic edge caps are separated by narrow dark insets.
  for j,(a,b0) in enumerate([(28,32.67),(33.19,40.71),(41.26,45.14),(46.83,54.26)]):
   p.spine([(t,d*width(t)*.948,2.14-.035*t,.413,.513) for t in (a,a+.43,b0-.42,b0)],21 if j==1 else 9,.54,8)
 # Small three-part crest on the central access cover.
 for m in range(3):
  th=m*tau/3
  row=[]
  for u,v0 in [(-.182,.176),(0,.535),(.182,.176),(.062,.176),(0,.296),(-.062,.176)]:
   x=(u*cos(th)-v0*sin(th))*6.92;y=36.39+(u*sin(th)+v0*cos(th))*6.92
   row.append(p.vertex((x,y,16.46-.199*y+.748)))
  p.face(row[::-1],9)
 P(0,36.39,-.037,.38,.38,.12,32,.29,.036,axis=lambda x,y,h:(x,y,16.46-.199*y+.717+h))
 p.finish()
for wi in ATTACK_W:swept_plates(wi)

def housing_finish(i):
 p=Plating(i);B=p.spine;P=p.panel
 y=17.3 if i in (2,11) else 14.7
 w=[1,.94,.91,1.025][(i-1)%4]
 # Connect the upper and lower courses, interrupted by sloping inlays.
 p.tier([(12.48,y-18.86,y+21.8,14.53*w,10.98*w,3.01),(12.97,y-18.49,y+21.67,14.48*w,10.93*w,3.01),(13.76,y-18.22,y+21.45,14.37*w,10.81*w,2.99),(13.99,y-18.1,y+21.34,14.13*w,10.62*w,2.89)],8,21)
 for d in (-1,1):
  # A single cranked saddle on each side folds over the deck seam.
  B([(y+t,d*w*x,z,ww,h) for t,x,z,ww,h in [(-22.1,10.37,10.62,2.87,1.44),(-14.92,14.37,11.74,3.35,3.76),(-9.8,14.78,12.51,3.26,4.17),(1.92,14.13,12.21,3.12,4.01),(10.72,12.76,11.4,2.44,2.47),(17.31,11.19,10.42,1.87,1.13)]],25,.64,13)
  # Split the side cheek on its own raked plane.
  def cheek(u,t,h):
   return (d*((14.71-3.07*t-.141*(u+4))*w+.77*h),y+u,17.62+4.39*t+h*.62)
  def tile(a,b0,top,bt,offset,h,slot):
   ls=[]
   for j,t in enumerate([bt,bt+.037,top-.037,top]):
    k=.24 if j in (0,3) else 0
    r=[cheek(v,t,f) for v,f in [(a+k,offset),(a+k,offset+h),(b0-k,offset+h),(b0-k,offset)]]
    ls.append(r if d>0 else r[::-1])
   p.shell(ls,slot,8)
  tile(-9,11.61,.92,.035,-.094,.371,9)
  tile(-8.47,-3.5,.835,.136,.258,.221,0)
  tile(-3.17,10.96,.835,.14,.246,.246,24)
  tile(-1.84,7.82,.665,.276,.471,.144,34)
  for j in range(7):tile(-1.31+j*1.222,-.57+j*1.222,.641,.301,.59,.13,21 if j not in (0,6) else 3)
  for tt in [8.47,9.34]:tile(tt,tt+.49,.68,.291,.461,.171,17 if tt<9 else 32)
  # Thin bright returns stop short of the corners.
  def mask(u,v,h):
   return (u,y+21.32-v*6.48+h*.6,17.68+v*4.21+h*.84)
  P(d*3.82,y*0+.485,-.052,2.93*w,.273,.167,25,.146,.051,8,axis=mask)
  P(d*3.68,.478,.097,2.24*w,.126,.088,41,.084,.025,axis=mask)
  for j in range(3):P(d*(2.4+1.27*j),.48,.169,.423,.068,.042,21 if j!=1 else 3,.04,.012,axis=mask)
  # Side running lights in segmented sills
  for j in range(3):
   yy=y-8.63+3.36*j;xx=d*(w*(14.78-(yy-y+9.8)*.056)+3.19)
   P(xx,yy,11.92,.24,1.41,1.37,9,.194,.079,8)
   P(xx+d*.237,yy,12.29,.077,.87,.411,28 if j==1 else 21,.061,.023)
  P(d*5.52*w,y+.91,24.82,.48,3.17,.24,34,.22,.043)
  for dt in [-1.41,2.82]:P(d*5.52*w,y+dt,25.01,.34,.58,.216,21,.14,.057)
 P(0,y+1.89,25.37,3.01,2.16,.253,24,.49,.074,21)
 for k in [-1,1]:P(k*1.94,y+1.89,25.56,.22,1.32,.116,9,.15,.04)
 p.finish()
for wi in ESCORT_W:housing_finish(wi)
# end CX
