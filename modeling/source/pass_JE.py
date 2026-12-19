jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# Three-body fleet. Local X across, Y forward. Ship poses are inherited unchanged.
J_ESC=(1,2,3,4,10,11,12,13)
class Mantle(Fold):
 def __init__(self,i):
  super().__init__(i)
  self.i=i;self.n=i+1;self.variant=j=J_ESC.index(i)
  self.zone=self.o.vertex_groups.new(name='下壳 · 折面龙骨').index
  self.stern=(39.9,34.8,35.8,40.6,35.1,36.2,40.7,39.8)[j]
  self.width=(81,77,71,94,88,75,74,79)[j]
  self.rise=(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)[j]
  self.sweep=(68,63,69,74,64,72,66,71)[j]
  self.stop=(120,118,121,119,117,122,119,120)[j]
  self.stripe=(.461,.487,.413,.503,.473,.444,.515,.432)[j]
  self.paint=[]
  for m in Jpaint:self.o.data.materials.append(m);self.paint.append(len(self.o.data.materials)-1)
  self.shellgrey,self.white,self.red,self.slate,self.silver,self.crease,self.mark,self.ceramic=self.paint
 def vertex(self,xyz):
  vert=super().vertex(xyz)
  if getattr(self,'rigid',False):self.keep.add(vert)
  return vert
 def shorten(self):
  inv=self.ax.inverted()
  for vert in self.bm.verts:
   q=inv@vert.co
   if vert in self.keep:
    q.y-=20.
   elif q.y>0.:
    q.y-=min(q.y,100.)*.2
   else:continue
   vert.co=self.ax@q
 def clear(self):
  gone=[];inv=self.ax.inverted()
  for vv,a,c in gparts(self):
   if len(vv)==32 and (c[0]-a[0])>6.7 and .64<c[1]-a[1]<1.12 and -68<a[1]<-56 and a[2]>11.6:
     for u in vv:
      q=inv@u.co;q.y=(a[1]+c[1])*.5+(q.y-(a[1]+c[1])*.5)*.64;u.co=self.ax@q
   if vv[0][self.layer].keys():continue
   width=max(abs(a[0]),abs(c[0]));z=a[2];b=c[2]
   # Retire the paired bulges and the outboard covers unique to 12.
   if (z<-12.54 and c[1]<53 and len(vv) in (864,192,24)) or (len(vv)==16 and abs(a[1]+92.67)<.07 and b<-6.1 and z<-11.9):
    gone.extend(vv);continue
   # Tuck low, round legacy surfaces back beneath the new chine. Keep their upper faces.
   if len(vv) in (864,1248) and c[1]>-85 and z<-4. and b>0:
    for u in vv:
     q=inv@u.co
     if q.z<-2.6:
      q.z=-2.6+(q.z+2.6)*.61
      u.co=self.ax@q
  bmesh.ops.delete(self.bm,geom=gone,context='VERTS')
  print('Ventral cleanup',self.n,len(gone),flush=True)
 def keel(self):
  W=self.stern;K=self.crease;A=self.slate;M=self.shellgrey;L=self.silver
  # One continuous pressure shell and shadow rebate below the old side gallery.
  st=[(-119,24.1,9.68),(-115,28.42,11.18),(-101,32.91,13.51),(-89,35.61,15.62),(-73,W,16.91),(-52,W,17.42),(-27,W-.51,17.42),(-14,34.46,16.84),(8,30.62,15.22),(32,24.81,13.87),(54,18.24,11.72),(74,12.96,9.22),(88,8.82,6.81)]
  rows=[]
  for y,w,h in st:
   side=[(0,-1.11),(.86*w,-1.11),(.955*w,-2.19),(.994*w,-.293*h),(w,-.345*h),(w,-.39*h),(.98*w,-.415*h),(.966*w,-.425*h),(.965*w,-.53*h),(.983*w,-.54*h),(.973*w,-.605*h),(.77*w,-.889*h),(.69*w,-.953*h),(.51*w,-h),(0,-h)]
   rows.append([(x,y,z) for x,z in side]+[(-x,y,z) for x,z in side[-2:0:-1]])
  slots=[K,A,A,L,A,K,K,K,47,L,M,47,A,A]
  self.skin(rows,slots+slots[::-1],A)
  def slab(u,v,h):return (-u,v,-h)
  # Vented keel doors and a broad flush service band.
  P=self.panel
  def depth(y):
   for (a,x,f),(c,z,g) in zip(st,st[1:]):
    if a-.001<=y<=c+.001:return f+(g-f)*(y-a)/(c-a)
   return 10.
  for idx,(a,b,w) in enumerate([(-112.61,-101.2,12.25),(-100.84,-89.18,14.4),(-88.84,-73.22,15.37),(-72.72,-52.22,16.51),(-51.74,-27.22,16.84),(-26.78,-14.27,15.68),(-13.67,7.6,13.7),(8.12,31.54,10.8),(32.3,53.42,8.1)]):
   def at(x,y,z):return (-x,y,-depth(y)-z)
   mid=(a+b)/2;ll=(b-a)/2
   P(0,mid,-.52,w,ll,.94,K,1.4,.129,A,axis=at)
   P(0,mid,.267,w-.46,ll-.34,.471,A if idx not in (1,4,8) else 47,1.2,.096,K,axis=at)
   if idx in (1,3,5,7):
    for d in (-1,1):
     P(d*w*.774,mid-ll*.45,.64,1.12,1.45,.221,K,.31,.03,L,axis=at)
     for j in range(3):P(d*w*.774,mid-ll*.45+.59*(j-1),.802,.771,.136,.14,L if j!=1 else self.red,.083,.019,K,axis=at)
   if idx==2:
    P(0,mid-.71,.623,w-.74,2.6,.23,self.red,.47,.063,K,axis=at)
    P(0,mid+2.86,.631,w-.74,.57,.23,self.white,.32,.064,K,axis=at)
   if idx in (1,5,7):
    r=(.19 if idx==1 else .29 if idx==5 else .36)
    P(w*.19,mid,.669,w*r,ll*.66,.215,K,.62,.049,L,axis=at)
    P(w*.19,mid,.822,w*r-.37,ll*.66-.37,.165,M,.45,.046,A,axis=at)
    for k in range(4):
     P(-w*.44,mid+ll*.24*(k-1.5),.657,w*.069,ll*.058,.182,L if k!=3 else self.white,.129,.027,K,axis=at)
   if idx in (0,3,4,6):
    P(0,mid,.641,w*.542,ll*.70,.396,K,.9,.088,47,axis=at)
    if idx in (0,4):
     for m in range(9):
      P(0,mid+ll*.126*(m-4),.946,w*.481,ll*.030,.281,L if m==1 else A,.26,.064,K,axis=at)
    else:
     P(0,mid,1.,w*.482,ll*.63,.27,M,.76,.059,A,axis=at)
  # Flush panels follow the actual tapered chine, not a row of cylinders.
  for d in (-1,1):
   for k,((a,wa,ha),(b,wb,hb)) in enumerate(zip(st,st[1:])):
    if a<-116 or a>=54:continue
    mid=(a+b)/2;ll=(b-a)/2-.24
    def chine(u,y,z):
     f=(y-a)/(b-a);w=wa+(wb-wa)*f;h=ha+(hb-ha)*f
     ang=math.atan2(.284*h,.203*w)
     return (d*.8715*w-cos(ang)*u+d*sin(ang)*z,y,-.747*h-d*sin(ang)*u-cos(ang)*z)
    hw=min(4.21,math.hypot(.203*min(wa,wb),.284*min(ha,hb))*.418)
    P(0,mid,-.47,hw,ll,.639,K,.7,.116,A,axis=chine)
    P(0,mid,.058,hw-.256,ll-.26,.344, self.red if k==3 else A if k%3==0 else M,.58,.092,K,axis=chine)
    if k in (3,5,7):
     P(0,mid+ll*.57,.30,hw-.38,.42,.204,self.white if k==3 else L,.21,.048,A,axis=chine)
    if k in (2,5,8):
     for u,v,c in [(0,0,K),(-.43,-.62,L),(.43,.62,self.white)]:
      P(u,mid-ll*.34+v,.31 if not u else .499,1.33 if not u else .6,1.57 if not u else .235,.215,A if not u else c,.14,.031,K,axis=chine)
    if k in (4,6):
     P(.12,mid,.31,hw*.438,ll*.68,.248,A,.41,.057,K,axis=chine)
     for m in (-1,1):P(.12,mid+ll*.45*m,.504,.61,.27,.142,L,.129,.035,K,axis=chine)
 def point(self,u,v,h=0):
  # Cambered crescent surface. u is signed span, v runs from shoulder to leading edge.
  f=abs(u);p=f*f
  sweep=self.sweep-68.
  lead=self.stop+17.-55.*f-51.*p-(18.+sweep)*f**5
  aft=self.stop-81.+21.*sin(pi*f/.91)-27.*p-(3.+sweep)*f**5
  # The aft lip bends towards the deck in the centre and hooks aft at the tips.
  y=aft+(lead-aft)*v
  z=self.rise+6.4-(self.rise+29.)*(.31*p+.55*p*p+.14*f)
  z-=(1.-.78*p)*(4.8*(1.-v)**3+18.9*max(v,0.)**2.36+4.6*v)
  z+=2.25*max(0.,1.-f/.166)
  # The last eighth of the span runs to a narrow, oblique tip.
  k=max(0.,(f-.865)/.135)
  y-=k*k*(7.+9.04*v)
  z-=k*k*(4.45-3.36*v)
  return (self.width*u+(1 if u>0 else -1)*k*k*8.5,y,z+h*(1.-.71*k*k))
 def bridge(self):
  B=self.spine;P=self.panel;S=self.slate;G=self.shellgrey;K=self.crease
  # Shield saddle and the two tapered returns below the arch.
  # Contoured support kept inside the grey root area, clear of the painted bands.
  B([(29,0,6.,9.,3.1),(42,0,8.,13.,4.4),(53,0,8.2,14.,5.4),(65,0,10.,16.,7.),(79,0,10.,16.,8.5),(92,0,6.,15.,8.4),(107,0,1.51,10.8,6.9)],S,.58,K)
  # A single tapered chin disappears under the raised front, with a slanted return.
  B([(47,0,-4.,18.,5.21),(64,0,-1.,19.,9.82),(79,0,2.1,18.8,11.6),(95,0,6.4,17.9,12.41),(105,0,8.18,15.1,10.2),(114,0,9.81,11.2,7.2),(121,0,9.1,7.8,4.4),(126,0,8.9,4.,2.3)],S,.77,K)
  for d in (-1,1):
   B([(y,d*x,z,w,h) for y,x,z,w,h in [(33,14,3.,5.1,3.8),(48,16,4.4,6.7,4.4),(62,18,5.,7.3,5.7),(77,19,6.,7.8,6.8),(94,17,3.,6.7,5.9),(104,14,1.1,5.,4.2)]],S,.61,K)
   # Recessed shoulders with nickel trims running back to the main deck.
   for u in (0.,1.):
    B([(y,d*x,z,w,h) for y,x,z,w,h in [(35+u,13,8.4,2.4-u,1.8+.2*u),(44,15,9.1,3.1-u,2.2+.35*u),(53,16,10.7,3.3-u,2.6+.46*u),(66,17,12.85,3.5-u,3.+.43*u),(78,17,13.,3.1-u,2.7+.36*u)]],G if u else K,.57,S)
   self.rigid=True
   # Tapered collar under the rear lip. Its two bevels follow the inside curvature.
   for m,t,v in [(S,1.,.255),(G,.52,.19)]:
    rows=[]
    for j in range(43):
     f=.093+.629*j/42
     height=(6.42 if t==1. else 7.21)*(1.-(j/42)**2*.86)
     w=(.167-.092*j/42)*t
     D=14.2-9.4*f**1.42
     row=[]
     for a,h in [(-1.,.57),(-.87,1.),(.86,1.),(1.,.61),(1.,-.38),(-1.,-.38)]:
      u=v+w*a
      row.append(self.point(d*f,u,-D*(.66+.375*u)-height*h))
     rows.append(row)
    self.skin(rows,[K if t==1 else S,m,m,K,K,K],K)
   self.rigid=False
 def bow(self):
  self.keep=set();self.bridge();self.rigid=True
  K,A,M,W,L,R=self.crease,self.slate,self.shellgrey,self.white,self.silver,self.red
  band=self.stripe
  # Cross-section runs from the rear lip to the foremost crest, undercut, and lower flange.
  vlist=sorted(set([round(i/40,5) for i in range(41)]+[.018,.04,.045,.244,.248,.579,.583,.872,.877,.951,.963,.981,.992]))
  cuts=[.0,.163,.167,.293,.297,band-.046,band-.031,band,band+.098,band+.12,band+.136,.704,.709,.829,.833,.902,.931,.966,.984,1.]
  span=(.165,.295,.7065,.831);ribs=(.246,.581,.8745)
  cuts.extend(t+r for t in span for r in (-.00096,.00096))
  vlist=sorted(set(vlist+[t+r for t in ribs for r in (-.001,.001)]))
  cuts=sorted(cuts+[-x for x in cuts if x>0])
  ul=[]
  for a,c in zip(cuts,cuts[1:]):
   N=math.ceil((c-a)*100)
   ul.extend([a+(c-a)*k/N for k in range(N)])
  ul.append(1.)
  last=None
  for i,u in enumerate(ul):
   f=abs(u);zdrop=max(0.,(f-.984)/.016)
   thick=14.2-9.4*f**1.42
   prof=[]
   for t in vlist:
    h=-(.74 if t==0 else 0)-zdrop*.33
    if t>.981:h-=min(1.42,.25*thick)*((t-.981)/.019)**1.6
    # Narrow V shoulders lead into real dark channels.
    groove=min(abs(f-x) for x in span)
    if f>=.163 or t<.55:groove=min(groove,min(abs(t-x) for x in ribs))
    h-=.042*max(0.,min(1.,(.00194-groove)/.00131))
    prof.append((t,h))
   edge=[(1.003,-min(2.13,thick*.34)), (1.002,-thick*.408),(.991,-thick*.463),(.975,-thick*.471),(.969,-thick*.636),(.989,-thick*.651),(.988,-thick*.814),(.973,-thick*.89),(.948,-thick*.97)]
   bottom=[(.91-.86*k/28,-thick*(1.01-.33*k/28)) for k in range(29)]
   prof+=edge+bottom+[(.026,-thick*.669),(.005,-thick*.581),(-.004,-min(3.01,.50*thick)),(-.004,-1.22)]
   row=[self.vertex(self.point(u,t,h)) for t,h in prof]
   if last:
    a=abs((ul[i-1]+u)*.5)
    for j,(v,h) in enumerate(prof):
     t=(prof[j-1][0]+v)/2
     mat=K;smooth=False
     if 0<j<len(vlist):
      smooth=(t>.018 and t<.981)
      mat=W if a<.165 else (M if a<.70 else W)
      if a<.294 and t<.246:mat=M
      if .829<a<.966:mat=M
      if t<.040:mat=A
      if t>.951:mat=L if t<.981 else A
      if band<a<band+.098 or .902<a<.931:mat=R
      if band-.046<a<band-.031 or band+.098<a<band+.12:mat=self.ceramic
      if min(abs(a-x) for x in span)<.0011 or (min(abs(t-x) for x in ribs)<.0011 and (a>.163 or t<.55)):mat=K
      if a>.984:mat=A
     elif j>=len(vlist):
      b0=j-len(vlist)
      if b0<9:mat=[L,M,A,K,K,K,A,L,A][b0]
      elif b0<38:
       mat=47 if .19<t<.74 else A;smooth=True
       if band<a<band+.098 and t>.66:mat=R
       if a>.96 or .704<a<.709:mat=K
      else:mat=[9,L,A,K][b0-38]
     face=self.bm.faces.new((last[j-1],last[j],row[j],row[j-1]))
     face.material_index=mat;face.smooth=smooth
   else:self.face(row[::-1],A)
   last=row
  self.face(last,A)
  # Small engraved hatches, dark pockets and service latches at the swept tips.
  for d in (-1,1):
   def fit(u,t,h):return self.point(d*u,t,h)
   def inset(u,t,hw,hl,base,thick,mat):
    self.panel(u,t,base,hw,hl,thick,mat,min(hw,hl)*.36,.0011,mat,axis=fit)
   for j in range(5):
    u=.734+j*.0162
    inset(u,.343,.0048,.040,-.15,.278,K)
    inset(u,.343,.0023,.035,.044,.12,L)
   for x in (.204,.264):
    inset(x,.165,.012,.029,-.083,.148,47)
   inset(.866,.645,.021,.035,-.11,.253,A)
   inset(.866,.645,.014,.016,.09,.121,28)
   for k in (0,1,2,4,5,6,7,10,11):
    u=.209+.0178*k
    def rim(x,r,h):
     f=abs(x);T=14.2-9.4*f**1.42
     return self.point(d*x,.972+h,-T*r)
    self.panel(u,.552,-.009,.0059,.021,.019,28 if k not in (2,5,10) else 3,.004,.001,9,axis=rim)
   for u,t in ((.225,.713),(.636,.36),(.799,.731)):
    inset(u,t,.020,.011,-.079,.178,A)
    for j in range(3):inset(u-.015+j*.012,t,.0031,.006,-.075,.246,self.ceramic if j!=2 else R)
    for j in (1,2):inset(u-.018+.004*j,t-.013*j-.005,.024-.004*j,.0025,-.075,.159,A)
   for u in (.313,.681,.816):
    for t in (.221,.56,.848):
     inset(u,t,.006,.008,-.09,.158,K)
     inset(u,t,.003,.004,.047,.063,L)
   # Radial seams terminate in paired black registration marks.
   for u in (.326,.679,.791):
    for v in (.27,.842):
     inset(u,v,.009,.004,-.084,.146,K)
  self.emblem()
 def emblem(self):
  # Low relief stencils, draped across the surface. Reading direction faces the bow.
  def stamp(x,y,h):
   return self.point(-x/self.width,.733-(y-.355*abs(x))/92,.075+h)
  def ink(x,y,w,l,mat):
   self.panel(x,y,-.169,w,l,.201,mat,.137,.027,mat,axis=stamp)
  M=self.mark
  for idx,num in enumerate('%02d'%self.n):
   x=(idx-.5)*8.64
   for s0 in {'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd'}[num]:
    dx,y,w,l={'a':(0,5.54,2.91,.63),'d':(0,-5.54,2.91,.63),'g':(0,0,2.81,.60),'f':(-3.16,2.86,.63,2.35),'e':(-3.16,-2.86,.63,2.35),'b':(3.16,2.86,.63,2.35),'c':(3.16,-2.86,.63,2.35)}[s0]
    ink(x+dx,y,w,l,M)
   if num=='1':ink(x+1.74,5.55,1.22,.62,M)
  def emblem(x,y,h):return self.point(-x/self.width,.397-y/94,.089+h)
  for k in range(3):
   a=tau*k/3
   pts=[(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)) for u,v in [(0,7.67),(-3.23,2.48),(-1.47,2.48),(0,4.24),(1.47,2.48),(3.23,2.48)]]
   self.shell([[emblem(x,y,h) for x,y in pts] for h in (-.31,.074)],M)
  # Split at the ridge to keep the red centre flush with both faces.
  rings=[]
  for h in (-.24,.082):
   row=[self.vertex(emblem(1.67*cos(tau*k/40),1.67*sin(tau*k/40),h)) for k in range(40)]
   center=self.vertex(emblem(0.,0.,h))
   for k in range(40):self.face((center,row[k-1],row[k]),self.red)
   rings.append(row)
  a,c=rings
  for k in range(40):self.face((a[k-1],a[k],c[k],c[k-1]),self.red)
 def build(self):
  self.clear()
  f0=len(self.bm.faces);self.keel()
  self.zone=self.o.vertex_groups.new(name='舰艏 · 后掠拱盾').index
  self.bow();self.shorten()
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces)[f0:])
  self.finish()
def new_finish(name,c,metal,rough):
 mt=b.data.materials.new('护卫舰 · '+name);mt.use_nodes=True;nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
 q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.342
 co=new('ShaderNodeTexCoord');co.location=(-1280,390)
 noise=new('ShaderNodeTexNoise');noise.location=(-1050,390);noise.inputs['Scale'].default_value=.83;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.61
 ln(co.outputs['Object'],noise.inputs[0])
 ramp=new('ShaderNodeValToRGB');ramp.location=(-768,423);ln(noise.outputs[0],ramp.inputs[0])
 for e,m,f in zip(ramp.color_ramp.elements,[.936,1.058],[.22,.81]):e.position=f;e.color=(*(z*m for z in c),1)
 ln(ramp.outputs[0],q['Base Color'])
 remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.275;remap.inputs[2].default_value=.704;remap.inputs[3].default_value=rough-.032;remap.inputs[4].default_value=rough+.041
 remap.location=(-490,92);ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
 bevel=new('ShaderNodeBevel');bevel.location=(-388,-206);bevel.samples=3;bevel.inputs['Radius'].default_value=.042*S;ln(bevel.outputs[0],q['Normal'])
 return mt
Jpaint=[new_finish(*arg) for arg in [
 ('烟灰钛',(.204,.224,.253),.64,.41),('灰白陶金',(.33,.353,.379),.58,.417),('舰队朱红',(.324,.03,.013),.34,.456),
 ('钢青',(.091,.119,.151),.596,.433),('拉丝镍边',(.324,.345,.383),.724,.34),('深槽',(.013,.022,.034),.392,.57),
 ('深色舷号',(.022,.034,.052),.241,.50),('陶瓷识别条',(.714,.702,.648),.225,.41)]]
for j_idx in J_ESC:Mantle(j_idx).build()
s['修订说明']='三体舰队 · 8 艘护卫舰，前段缩短两成、尖脊前盾整体后移、后腹甲收束'

def j_return():
 if objects.get('护卫舰 · 行星反照'):return
 g=b.data.collections.new('护卫舰 · 下壳受光')
 for i in J_ESC:g.objects.link(vessels[i])
 lamp=b.data.lights.new('护卫舰 · 行星反照','SUN')
 lamp.energy=2.37;lamp.angle=radians(58);lamp.color=(.82,.891,1.)
 ob=objects.new(lamp.name,lamp);s.collection.objects.link(ob)
 ob.rotation_euler=Vector((.24,-.70,-1)).to_track_quat('Z','Y').to_euler()
 ob.light_linking.receiver_collection=g
j_return()
# end JE
