jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# JG. The crown remains intact. Bring shield forward edge and collar back together.
class FlushBow(Fold):
 def __init__(self,i):
  super().__init__(i)
  self.i=i; self.inv=self.ax.inverted()
  self.zone=self.o.vertex_groups[-1].index
  self.w=(81,77,71,94,88,75,74,79)[(1,2,3,4,10,11,12,13).index(i)]
  self.gunmetal,self.grey,self.red,self.dark,self.nickel,self.shadow,self.ink,self.white=range(len(self.o.data.materials)-8,len(self.o.data.materials))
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
    if shield:q.y-=18.
    elif q.y>0:q.y*=.695
    else:continue
    v.co=self.ax@q
  assert (count,temp)==(95,8),(count,temp)
  bmesh.ops.delete(self.bm,geom=gone,context='VERTS')
 def ramp(self):
  # Follow the rear edge of each individual shield above the deck.
  z0=(16.6,14.3,10.1,18.6,14.9,10.1,18.4,10.1)[self.j]
  S,G,N,K=self.dark,self.gunmetal,self.nickel,self.shadow
  def surface(u,t,h=0):
   a=abs(u);q=min(1.,t)
   w=20.+8.5*q*q*(3.-2.*q)
   x=u*w; f=abs(x)/self.w;p=f*f
   lip=self.stop-119.+21.*sin(pi*f/.91)-27.*p-(self.sweep-65.)*f**5
   z1=self.rise+6.4-(self.rise+29.)*(.31*p+.55*p*p+.14*f)-4.8*(1.-.78*p)+2.25*max(0.,1.-f/.166)-1.39
   z1+=.26*(self.rise+29.)*(max(0.,f-.32)/.68)**2
   base=-23.4+9.*a*a
   y=base+(lip-base)*t
   ease=q*q*(2.5-1.5*q)
   zz=(1.-ease)*(z0-2.7*a*a)+ease*z1+max(t-1.,0.)*4.
   zz-=4.8*max(0.,(a-.63)/.37)**1.65+.68*a*a
   zz-=.094*max(0.,1.-abs(a-.483)/.009)
   if t<.75:zz-=.077*max(0.,1.-abs(t-.646)/.009)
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
   low=[(x*.978,y,6.2),(x*.92,y,2.),(.7*x,y,-1.4),(-.7*x,y,-1.4),(-x*.92,y,2.),(-x*.978,y,6.2)]
   row=[self.vertex(v) for v in top+low]
   if prev is None:self.face(row[::-1],S)
   else:
    for k,v in enumerate(row):
     mat=S
     if 0<k<len(ul):
      a=abs((ul[k]+ul[k-1])*.5);mid=(t+ts[j-1])*.5
      mat=G if a<.48 else S
      if .475<a<.491 or .637<mid<.655:mat=K
      if .73<a<.752 or .927<mid<.943:mat=N
      if .78<a<.804:mat=self.red
      if a>.94:mat=S if a>.958 else G
      if mid>.971:mat=K
     face=self.bm.faces.new((prev[k-1],prev[k],v,row[k-1]));face.material_index=mat
     face.smooth=0<k<len(ul)
   prev=row
  self.face(prev,S)
  # Small access marks, aligned to the inclined surface.
  for d in (-1,1):
   for u,mat in [(.343,K),(.402,K)]:
    self.panel(u,.79,-.105,.016,.041,.188,mat,.007,.002,mat,axis=lambda x,y,z:surface(d*x,y,z))
   for j in range(3):
    self.panel(.52+.043*j,.562,-.114,.012,.013,.209,self.red if j==0 else N,.004,.001,S,axis=lambda x,y,z:surface(d*x,y,z))
 def chin(self):
  S,G,N,K=self.dark,self.gunmetal,self.nickel,self.shadow
  # One swept lower shell with a broad chine. Ends inside the arch.
  stations=[(1,26.,6.5,-7.1),(15,27.,9.3,-10.1),(24,27.4,14.8,-11.4),(31,27.,18.3,-11.8),(38,25.6,20.,-11.81),(46,24.,21.1,-10.47),(54,21.8,21.5,-8.07),(62,19.,21.,-4.1),(69,15.9,20.1,-.02),(76,12.,18.7,3.87),(81,8.6,17.9,7.1),(85,5.7,16.44,8.8)]
  last=None
  for y,w,hi,lo in stations:
   half=[(0,hi),(.52*w,hi-.82),(.79*w,hi-2.4),(.981*w,hi-(hi-lo)*.345),(w,hi-(hi-lo)*.421),(.997*w,hi-(hi-lo)*.479),(.98*w,hi-(hi-lo)*.49),(.97*w,hi-(hi-lo)*.54),(.963*w,hi-(hi-lo)*.57),(.794*w,lo+.16*(hi-lo)),(.59*w,lo+.054*(hi-lo)),(.54*w,lo+.039*(hi-lo)),(.36*w,lo),(0,lo)]
   section=half+[(-x,z) for x,z in half[-2:0:-1]]
   row=[self.vertex((x,y,z)) for x,z in section];mat=[S,S,S,G,G,K,K,N,G,S,K,S,S]
   if last is None:self.face(row[::-1],S)
   else:
    for j,v in enumerate(row):
     face=self.bm.faces.new((last[j-1],last[j],v,row[j-1]))
     face.material_index=(mat+mat[::-1])[j-1]
     face.smooth=(j in (0,1,2,12,13,14,15,25))
   last=row
  self.face(last,S)
 def build(self,j):
  self.j=j;self.rise=(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)[j]
  self.stop=(120,118,121,119,117,122,119,120)[j];self.sweep=(68,63,69,74,64,72,66,71)[j]
  self.prep()
  self.zone=0;self.o.vertex_groups[0].name='舰艏 · 盾根过渡甲'
  n=len(self.bm.faces)
  self.chin();self.ramp()
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces)[n:])
  self.finish()
for gj,gi in enumerate((1,2,3,4,10,11,12,13)):FlushBow(gi).build(gj)
s['修订说明']='三体舰队 · 八艘护卫舰去除前部首座突起舱段，前盾内收并沿甲板弧面过渡。'
# end JG
