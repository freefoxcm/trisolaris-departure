selection=["wide","strike","watch"]
def instrument_frames():
 for i in (19,20):
  p=Yard(i);T=p.strut;P=p.panel
  # Seat the upper frame into a bevelled annular plinth.
  def band(seq,mat):
   prev=None
   for r,z in seq:
    row=[p.vertex((r*cos(tau*k/128),r*sin(tau*k/128),z)) for k in range(128)]
    if prev:
     for k in range(128):p.face((prev[k-1],prev[k],row[k],row[k-1]),mat)
    prev=row
  band([(14.9,37.34),(14.9,38.12),(14.3,39.01),(13.86,39.65),(12.48,39.96),(12.1,39.75)],25)
  band([(13.94,39.4),(13.87,39.85),(13.49,40.06),(12.71,40.12),(12.29,39.89)],21)
  for j in range(8):
   t=(j-.5)*pi/4+.099
   def axis(u,v,h):return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),h)
   P(46,0,31.93,6.05,2.72,.75,9,.48,.165,24,axis=axis)
   for r in [42.62,49.3]:
    P(r,0,33.37,.46,2.46,.21,21,.21,.066,axis=axis)
   for u in [-.131,.171]:
    a=t+u
    T((40*cos(a),40*sin(a),24.82),(40*cos(a),40*sin(a),30.45),.35,24,12)
  for j in range(6):
   t=j*pi/3+.922
   P(13.15,0,39.35,1.19,1.27,1.22,24,.36,.19,0,axis=axis)
   P(13.15,0,40.49,.48,.74,.24,3 if j%3 else 21,.19,.052,axis=axis)
  p.finish()
  for k in (8,24,25):finish_skin(i,k,.49)
instrument_frames()
def saddle_bridge():
 for i in (8,9,17,18):
  p=Yard(i);P=p.panel;B=p.spine;T=p.strut
  for d in (-1,1):
   spans=[(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]
   for j in range(len(spans)-1):
    if not all((k+i+(d==1))%3!=0 for k in [j,j+1]):continue
    mid=-81.5+sum(spans[:j+1])
    for sign in (-1,1):
     B([(mid+y,d*x,sign*z,w,h) for y,x,z,w,h in [(-9.3,44,6,1.72,.56),(-7.6,44.62,6.72,2.63,1.52),(-4.4,44.18,5.51,2.53,1.39),(4.4,44.18,5.51,2.53,1.39),(7.6,44.62,6.72,2.63,1.52),(9.3,44,6,1.72,.56)]],24,.5,21)
     T((d*46.6,mid-5,sign*5.97),(d*46.6,mid+5,sign*5.97),.42,3,16)
     for off in [-7.07,7.07]:
      P(d*46.26,mid+off,sign*6.52-1.05,1.15,1.23,2.11,0,.35,.162)
      T((d*47,mid+off,sign*6.52),(d*47.72,mid+off,sign*6.52),.61,9,16)
    P(d*43.36,mid,-5.55,1.8,2.3,11.12,9,.72,.33)
    P(d*45.26,mid,-3.76,.54,1.77,7.5,21,.29,.13)
    P(d*45.8,mid,-1.4,.3,1.25,2.83,14,.28,.083)
    for off in [-2.86,2.86]:T((d*44.13,mid+off,-4.79),(d*44.13,mid+off,4.79),.48,20,16)
  p.finish()
saddle_bridge()
def hull_ids():
 # Lift the original insignia to the outboard face, retaining the existing outlines.
 for i in (1,2,3,4,10,11,12,13,19,20):
  p=Yard(i);P=p.panel
  m=p.ax;inv=m.inverted()
  loc=16.19 if i>18 else 33.19
  depth=20.84 if i>18 else (40.22 if i in (1,4,10,12,13) else 35.86)
  moved=set()
  for f in p.bm.faces:
   if f.material_index not in (16,17):continue
   vs=[inv@v.co for v in f.verts]
   if all(abs(abs(u.x)-loc)<.002 and -48<u.y<-29 and -2<u.z<6 for u in vs):
    for v in f.verts:moved.add(v)
  for v in moved:
   coord=inv@v.co;coord.x=math.copysign(depth,coord.x);v.co=m@coord
  print('ID',i,len(moved),flush=True)
  for d in (-1,1):
   def face(u,v,h):return(d*h,d*u,v)
   # Front and rear face extend to the existing side structure
   P(-38.48*d,2,loc-1.51,13.12,4.1,depth-loc+1.11,25,1.52,.33,9,axis=face)
   P(-38.48*d,2,depth-.46,12.54,3.73,.415,9,1.27,.136,24,axis=face)
   for du in [-1,1]:
    P(-38.48*d+du*10.68,2,depth-.054,.47,3.12,.112,32 if du*d<0 else 21,.21,.038,axis=face)
  p.finish()
hull_ids()
def stern():
 for i in (1,2,3,4,10,11,12,13):
  p=Yard(i)
  mt=vessels[i].data.materials[20].copy();vessels[i].data.materials.append(mt)
  which=len(vessels[i].data.materials)-1
  mt.name='三体舰队 · %02d 冷灰套环'%(i+1)
  q=bs(mt);q['Metallic'].default_value=.32;q['Specular IOR Level'].default_value=.315
  inp=q['Base Color']
  if inp.is_linked:mt.node_tree.links.remove(inp.links[0])
  inp.default_value=(.124,.211,.297,1)
  for d in [-1,1]:
   for x,y,z,r in [(d*24,-116,1,6.2),(d*9.36,-101,0,6.12)]:
    # Open annulus. The recessed blue light can reach the inward sloping surface.
    sections=[(-.443,.674),(-.549,.741),(-.606,.828),(-.571,.911),(-.469,.922)]
    prev=None
    for n,(yy,rr) in enumerate(sections):
     row=[p.vertex((x+r*rr*cos(tau*k/64),y+r*yy,z+r*rr*sin(tau*k/64))) for k in range(64)]
     if prev:
      for k in range(64):p.face((prev[k-1],prev[k],row[k],row[k-1]),which if n<=2 else 21 if n==3 else 9)
     prev=row
    for j in range(12):
     a=j*pi/6
     p.strut((x+r*.795*cos(a),y-.578*r,z+r*.795*sin(a)),(x+r*.963*cos(a),y-.473*r,z+r*.963*sin(a)),.116,9,8)
  p.finish()
stern()
s['美术说明']='三体舰队 · 保留 CN 母舰及原编队，精修 8 艘护卫舰、6 艘攻击舰、4 艘补给舰及 2 艘预警舰。'
# end CQ
