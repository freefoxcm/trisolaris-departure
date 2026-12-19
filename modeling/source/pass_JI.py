jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# JI. Shape the inner trailing edge and the deck with one continuous longitudinal profile.
class FlushBow(Fold):
 def __init__(self,i):
  super().__init__(i)
  self.i=i; self.inv=self.ax.inverted()
  self.zone=self.o.vertex_groups[-1].index
  self.w=(81,77,71,94,88,75,74,79)[(1,2,3,4,10,11,12,13).index(i)]
  self.gunmetal,self.grey,self.red,self.dark,self.nickel,self.shadow,self.ink,self.white=range(len(self.o.data.materials)-8,len(self.o.data.materials))
 def contour(self,f):
  p=f*f
  lip=self.stop-119.+21.*sin(pi*f/.91)-27.*p-(self.sweep-65.)*f**5
  front=self.stop-21.-55.*f-51.*p-(18.+self.sweep-68.)*f**5
  top=self.rise+6.4-(self.rise+29.)*(.31*p+.55*p*p+.14*f)+2.25*max(0.,1.-f/.166)
  def z(t):return top-(1.-.78*p)*(4.8*(1.-t)**3+18.9*max(t,0.)**2.36+4.6*t)
  fade=min(1.,max(0.,(f-.23)/.245))
  mix=1.-fade*fade*(3.-2.*fade)
  shift=6.8*max(0.,1.-f/.18)**2
  base=(17.5,16.4,10.36,19.55,15.83,10.36,19.25,10.36)[self.j]
  level=(19.65,19.48,16.75,21.8,19.12,16.95,21.65,17.44)[self.j]-.93*(f/.25)**2
  return lip,front,z,mix,shift,base,level
 def prep(self):
  gone=[];count=0;temp=0
  for vs,a,c in gparts(self):
   layer=vs[0][self.layer].keys()
   if 0 in layer and a[1]>-10.32 and c[1]<34. and c[2]>6 and max(abs(a[0]),abs(c[0]))<21:
    count+=1;gone.extend(vs);continue
   shield=self.zone in layer
   if shield and len(vs) in (56,64,48,40) and a[1]>22.9:
    temp+=1;gone.extend(vs);continue
   if not shield and c[1]<0:continue
   for v in vs:
    q=self.inv@v.co
    if shield:
     q.y-=18.
     f=abs(q.x)/self.w
     lip=self.stop-119.+21.*sin(pi*f/.91)-27.*f*f-(self.sweep-65.)*f**5
     if f<.475:
      lip,front,z,mix,shift,base,level=self.contour(f)
      length=front-lip
      u=(q.y-lip)/length
      r=min(1.,max(0.,u/.41))
      ease=r*r*(3.-2.*r)
      dy=shift*(1.-ease)
      # Fit to original crown height and slope at the far end of the fillet.
      end=z(.41); slope=(z(.4101)-z(.4099))/.0002
      h=(1.-ease)*level+ease*end+r*(1.-r)*(.24*length*.41*(1.-r)-r*.41*slope)
      if u<.41:
       recess=.74*max(0.,1.-abs(u)/.018) if q.z>z(u)-.96 else 0.
       q.z+=mix*(h-z(u)+recess)
       q.y+=dy
      q.z-=(1.-mix)*4.35*max(0.,1.-(f/.445)**2)**2*(1.-ease)
    elif q.y>6.4:q.y=6.4+(q.y-6.4)*.67
    else:continue
    v.co=self.ax@q
  assert (count,temp)==(95,8),(count,temp)
  bmesh.ops.delete(self.bm,geom=gone,context='VERTS')
 def ramp(self):
  # Follow the rear edge of each individual shield above the deck.
  z0=(16.45,14.1,10.1,18.75,14.8,10.1,18.75,10.1)[self.j]
  S,G,N,K=self.dark,self.gunmetal,self.nickel,self.shadow
  def surface(u,t,h=0):
   a=abs(u);q=min(1.,t)
   w=20.7+7.7*q*q*(3.-2.*q)
   x=u*w; f=abs(x)/self.w;p=f*f
   lip=self.stop-119.+21.*sin(pi*f/.91)-27.*p-(self.sweep-65.)*f**5
   z1=self.rise+6.4-(self.rise+29.)*(.31*p+.55*p*p+.14*f)-4.8*(1.-.78*p)+2.25*max(0.,1.-f/.166)-1.39
   z1+=.26*(self.rise+29.)*(max(0.,f-.32)/.68)**2
   z1-=4.35*max(0.,1.-(f/.445)**2)**2
   _,_,_,mix,shift,start,level=self.contour(f)
   lip+=shift
   base=-28.2+5.2*a*a
   y=base+(lip-base)*t
   z1=mix*(level-.20)+(1.-mix)*z1
   zbase=start-3.8*a*a
   ease=q*q*(3.-2.*q)
   zz=zbase*(1.-ease)+z1*ease-.24*(lip-base)*q*q*(1.-q)
   zz+=max(t-1.,0.)*5.0
   zz-=(1.12+3.3*q)*max(0.,(a-.61)/.39)**1.69
   zz-=.033*max(0.,1.-abs(a-.483)/.009)
   if t<.75:zz-=.028*max(0.,1.-abs(t-.646)/.009)
   return x,y,zz+h
  cuts=[0.,.153,.275,.464,.475,.483,.491,.503,.63,.73,.752,.78,.804,.94,.958,.98,1.]
  ul=[]
  for a,b0 in zip(cuts,cuts[1:]):
   n=math.ceil(36*(b0-a))
   ul.extend([a+(b0-a)*k/n for k in range(n)])
  ul=sorted(ul+[1]+[-x for x in ul if x]+[-1])
  ts=sorted(set([i/42 for i in range(43)]+[.637,.646,.655,.927,.943,.971,.984,1.05,1.13,1.21]))
  prev=None
  for j,t in enumerate(ts):
   top=[surface(u,t) for u in ul]
   x,y,z=top[-1]
   low=[(x*.978,y,3.8),(x*.92,y,2.),(.7*x,y,-1.4),(-.7*x,y,-1.4),(-x*.92,y,2.),(-x*.978,y,3.8)]
   row=[self.vertex(v) for v in top+low]
   if prev is None:self.face(row[::-1],S)
   else:
    for k,v in enumerate(row):
     mat=S
     if 0<k<len(ul):
      a=abs((ul[k]+ul[k-1])*.5);mid=(t+ts[j-1])*.5
      mat=G if a<.73 else S
      if a<.153:mat=G
      if .475<a<.491 or .637<mid<.655:mat=S
      if .73<a<.752:mat=N
      if .78<a<.804:mat=self.red
      if a>.94:mat=S if a>.958 else G
      if mid>.994:mat=S
     face=self.bm.faces.new((prev[k-1],prev[k],v,row[k-1]));face.material_index=mat
     face.smooth=0<k<len(ul)
   prev=row
  self.face(prev,S)
  # Small access marks, aligned to the inclined surface.
  for d in (-1,1):
   for j in range(3):
    self.panel(.52+.043*j,.562,-.114,.012,.013,.209,self.red if j==0 else N,.004,.001,S,axis=lambda x,y,z:surface(d*x,y,z))
 def chin(self):
  S,G,N,K=self.dark,self.gunmetal,self.nickel,self.shadow
  # One swept lower shell with a broad chine. Ends inside the arch.
  stations=[(-11,31.,5.5,-7.4),(-1,32.,7.3,-9.8),(6,31.8,9.5,-11.15),(13,31.,11.5,-12.13),(19,30.1,13.6,-12.65),(25,29.1,15.9,-12.9),(31,27.85,17.7,-12.74),(38,26.,19.2,-11.99),(46,24.,20.45,-10.47),(54,21.8,21.5,-8.07),(62,19.,21.,-4.1),(69,15.9,20.1,-.02),(76,12.,18.7,3.87),(81,8.6,17.9,7.1),(85,5.7,16.44,8.8)]
  last=None
  for y,w,hi,lo in stations:
   half=[(0,hi),(.52*w,hi-.82),(.79*w,hi-2.4),(.981*w,hi-(hi-lo)*.345),(w,hi-(hi-lo)*.421),(.997*w,hi-(hi-lo)*.479),(.98*w,hi-(hi-lo)*.49),(.97*w,hi-(hi-lo)*.54),(.963*w,hi-(hi-lo)*.57),(.794*w,lo+.145*(hi-lo)),(.59*w,lo+.054*(hi-lo)),(.54*w,lo+.039*(hi-lo)),(.36*w,lo),(0,lo)]
   section=half+[(-x,z) for x,z in half[-2:0:-1]]
   row=[self.vertex((x,y,z)) for x,z in section];mat=[S,S,S,G,G,K,K,N,G,S,K,S,S]
   if last is None:self.face(row[::-1],S)
   else:
    for j,v in enumerate(row):
     face=self.bm.faces.new((last[j-1],last[j],v,row[j-1]))
     face.material_index=(mat+mat[::-1])[j-1]
     face.smooth=(j in (0,1,2,3,4,9,10,12,13,14,15,17,18,23,24,25))
   last=row
  self.face(last,S)
 def build(self,j):
  self.j=j;self.rise=(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)[j]
  self.stop=(120,118,121,119,117,122,119,120)[j];self.sweep=(68,63,69,74,64,72,66,71)[j]
  self.prep()
  self.zone=0;self.o.vertex_groups[0].name='舰艏 · 盾根过渡甲'
  n=len(self.bm.faces)
  self.chin();self.ramp()
  # The swept side fairings taper into the lower rim on both sides.
  for d in (-1,1):
   rows=[]
   for y,x,w,z,h in [(-16,28.,3.7,4.,2.4),(-5,28.,4.7,4.8,3.25),(7,27.,5.2,5.3,3.44),(15,26.5,5.05,5.6,3.03),(24,25.7,4.16,6.25,2.62),(34,24.8,3.1,7.24,2.31),(43,22.38,2.37,8.5,1.95),(51,20.4,1.47,9.61,1.31),(56,18.33,.74,10.1,.8)]:
    rows.append([(d*(x+u*w),y,z+v*h) for u,v in [(-1,-.68),(.8,-1.),(.967,-.48),(1.,-.11),(.992,.44),(.72,.74),(.04,1.),(-1,.75)]])
   self.skin(rows,[self.dark,self.nickel,self.shadow,self.gunmetal,self.nickel,self.gunmetal,self.dark,self.dark])
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces)[n:])
  self.finish()
for gj,gi in enumerate((1,2,3,4,10,11,12,13)):FlushBow(gi).build(gj)
s['修订说明']='三体舰队 · 八艘护卫舰压低盾根，甲板与拱盾共用连续过渡曲线。'
# end JI
