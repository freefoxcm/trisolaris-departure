from layout import *
import random,bmesh
# Geometry uses real, closed solids. Local coordinate zero is the centre of the ship.
X,Y,Z=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def lerp(a,c,u):return a*(1-u)+c*u
def maps(x,y,z):return V((x,y,z))
def frame(p,u,v,w):
 p,u,v,w=map(V,(p,u,v,w))
 return lambda x,y,z:p+u*x+v*y+w*z
def xy(x,y,a,c,k):
 k=min(k,a*.81,c*.81)
 return [(x+u,y+v) for u,v in [(a,-c+k),(a,c-k),(a-k,c),(-a+k,c),(-a,c-k),(-a,-c+k),(-a+k,-c),(a-k,-c)]]
def mesh_object(name,vs,fs,slots,materials,col):
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs)
 used=list(dict.fromkeys(slots))
 for key in used:me.materials.append(materials[key])
 table={k:j for j,k in enumerate(used)}
 me.polygons.foreach_set('material_index',np.asarray([table[k] for k in slots],dtype=np.int32))
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 me.update()
 obj=b.data.objects.new(name,me);col.objects.link(obj)
 return obj
class Forge:
 def __init__(self,i,t,serial,col,mats):
  self.i=i;self.t=t;self.serial=serial;self.col=col;self.mats=mats
  self.r=random.Random(45926+int(serial)*161)
  self.U=self.r.uniform;self.C=self.r.choice
  self.lacquer=[];self.smooth=set();self.parts=[];self.v=[];self.f=[];self.m=[];self.group=''
 def batch(self,label=''):
  if self.v:
   obj=mesh_object(self.serial+' · '+self.group,self.v,self.f,self.m,self.mats,self.col)
   for idx in self.smooth:obj.data.polygons[idx].use_smooth=True
   self.smooth.clear()
   if self.lacquer:
    attr=obj.data.attributes.new('panel_space','FLOAT_VECTOR','POINT')
    coords=np.zeros((len(obj.data.vertices),3),np.float32)
    for i,l in self.lacquer:coords[i:i+len(l),:]=l
    attr.data.foreach_set('vector',coords.ravel())
    self.lacquer.clear()
   self.parts.append(obj)
   self.v=[];self.f=[];self.m=[]
  self.group=label
 def face(self,row,m):
  self.f.append(row);self.m.append(m)
 def loft(self,rows,m,side=None,cap=None,loop=False):
  n=len(rows[0]);a=len(self.v)
  for j,row in enumerate(rows):
   assert len(row)==n
   self.v.extend(row)
   if j or loop:
    h=a+j*n;g=a+((j-1)%len(rows))*n
    for k in range(n):
     q=(k+1)%n
     self.face((g+k,g+q,h+q,h+k),side(j,k) if side else m)
  if not loop:
   self.face(tuple(range(a,a+n))[::-1],m)
   e=a+(len(rows)-1)*n;self.face(tuple(range(e,e+n)),cap or m)
 def panel(self,x,y,z,w,h,d,m='alloy',k=.28,bev=.065,edge=None,F=maps):
  r=min(bev,w*.21,h*.21,d*.34,k*.59)
  steps=[(0,r),(r,0),(d-r,0),(d,r)] if r>.002 else [(0,0),(d,0)]
  if min(w,h)>1.32 and d>.42 and getattr(F,'__name__','')=='panelmap':
   # Preserve cut corner boundaries and tessellate the warped outer skin in surface space.
   def profile(e,f):
    a=xy(x,y,w-e,h-e,k-e*.49)
    line=[]
    for j,((u,v),(uu,vv)) in enumerate(zip(a,a[1:]+a[:1])):
     cuts=1 if j%2 else 4
     for q in range(cuts):line.append((x+(u+(uu-u)*q/cuts-x)*f,y+(v+(vv-v)*q/cuts-y)*f))
    return line
   rings=[];first=len(self.v);nf=len(self.f)
   for high,e in steps:
    rings.append([F(a,c,z+high) for a,c in profile(e,1)])
   n=len(rings[0])
   for a in [1,.811,.616,.417,.206]:
    line=profile(r,a)
    if a<1:rings.append([F(u,v,z+d) for u,v in line])
    self.lacquer.append((first+(len(rings)-1)*n,[((u-x)/w,(v-y)/h,1) for u,v in line]))
   self.loft(rings,m,lambda j,l:(edge or m) if j==3 else ('gap' if j==1 else m))
   self.smooth.update(range(nf+3*n,len(self.f)-2));self.smooth.add(len(self.f)-1)
  else:
   self.loft([[F(a,c,z+f) for a,c in xy(x,y,w-e,h-e,k-e*.49)] for f,e in steps],m,lambda j,l:(edge or m) if j==3 else ('gap' if j==1 else m))
   if min(w,h)>1 and m not in ('glass','honey','gap'):
    self.lacquer.append((len(self.v)-8,[((a-x)/w,(c-y)/h,1) for a,c in xy(x,y,w-r,h-r,k-r*.49)]))
 def tube(self,p,q,r,m='pipe',n=10,r2=None):
  p,q=V(p),V(q);axis=(q-p).normalized()
  u=axis.orthogonal().normalized();v=axis.cross(u)
  self.loft([[t+(u*cos(j*tau/n)+v*sin(j*tau/n))*rad for j in range(n)] for t,rad in [(p,r),(q,r2 or r)]],m)
 def lathe(self,F,profile,n=40,cap='gap',loop=False):
  self.loft([[F(rad*cos(j*tau/n),rad*sin(j*tau/n),t) for j in range(n)] for t,rad,m in profile],profile[0][2],lambda j,k:profile[j][2],cap,loop)
 def pipe(self,path,r,m='pipe',n=10):
  chain=list(map(V,path));rows=[];u=None
  for j,p in enumerate(chain):
   a=(chain[min(j+1,len(chain)-1)]-chain[max(j-1,0)]).normalized()
   if u==None:u=a.orthogonal().normalized()
   u=(u-a*u.dot(a)).normalized();v=a.cross(u)
   rows.append([p+r*(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)])
  self.loft(rows,m)
 def slot(self,F,x,y,z,w,h,glow='warm',m='dark'):
  P=self.panel
  P(x,y,z-.057,w,h,.141,m,min(.19,w*.3),.031,'edge',F)
  P(x,y,z+.064,w*.82,h*.64,.06,'glass',.1,.015,None,F)
  P(x,y,z+.114,w*.73,h*.35,.038,glow,.06,.01,None,F)
 def grille(self,F,x,y,z,w,h,ct):
  P=self.panel
  P(x,y,z-.074,w,h,.153,'dark',.26,.04,'edge',F)
  P(x,y,z+.05,w*.922,h*.93,.118,'gap',.18,.023,None,F)
  for j in range(ct):
   dy=1.69*h/ct
   P(x,y+(j-(ct-1)/2)*dy,z+.138,.852*w,dy*.225,.17,'pipe' if j%5 else 'tarnish',.09,.034,None,F)
 def stamp(self,F,x,y,z,h,txt,m='bone'):
  for j,ch in enumerate(txt):
   for c in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(ch)]:
    a,v,w,d=dict(a=(.245,.432,.47,.085),b=(.471,.213,.09,.381),c=(.471,-.213,.09,.381),d=(.245,-.432,.47,.085),e=(.019,-.213,.09,.381),f=(.019,.213,.09,.381),g=(.245,0,.43,.08))[c]
    if ch=='1':a=.24
    self.panel(x+(a+j*.673-.57)*h,y+v*h,z-.012,w*h/2,d*h/2,.028,m,.025,.004,None,F)
 def hatch(self,F,x,y,z,w,h,mat='dust'):
  P=self.panel
  P(x,y,z-.131,w,h,.184,'gap',.4,.032,'edge',F)
  P(x,y,z+.032,w-.12,h-.12,.143,mat,.35,.041,'alloy',F)
  for j in [-1,1]:
   P(x+w*.61*j,y-h*.63,z+.15,w*.089,h*.061,.09,'dark',.044,.013,None,F)
 def rack(self,F,x,y,z,w,h):
  P=self.panel
  P(x,y,z-.112,w,h,.19,'gap',.23,.055,'edge',F)
  for j in [-1,0,1]:
   xx=x+j*w*.49
   a=self.U(.43,.71)
   self.tube(F(xx,y-h*.93,z+.17),F(xx,y+h*.93,z+.17),min(.21,w*.12),self.C(['pipe','tarnish','edge']),10)
   for b1 in [-1,1]:P(xx,y+h*b1*a,z+.04,w*.18,h*.048,.39,'dark',.09,.033,'alloy',F)
 def rim(self,F,x,y,z,r):
  def L(a,c,h):return F(x+a,y+c,h+z)
  self.lathe(L,[(-.13,r*.92,'gap'),(.05,r,'dark'),(.24,r*.961,'edge'),(.26,.89*r,'pipe'),(.16,r*.83,'gap'),(.185,r*.7,'dark'),(.21,.635*r,'edge')],24,'dust')
  for j in range(8 if r<3 else 16):
   a=tau*j/(8 if r<3 else 16)
   self.tube(L(r*.805*cos(a),r*.805*sin(a),.067),L(r*.805*cos(a),r*.805*sin(a),.286),r*.044,'patina' if j%3 else 'edge',8)
  self.panel(x,y,z+.169,r*.29,r*.06,.094,'dark',.06,.022,None,F)
  if r>1.2:
   for d in (-1,1):
    self.panel(x+d*r*.51,y,z+.168,.067,r*.16,.12,'ochre',.027,.009,None,F)
 def facekit(self,F,w,h,mat,emph,seed):
  # Details occupy different maintenance zones. Use physical scale cutoffs.
  P=self.panel;r=self.r
  if w<.75 or h<1.02:return
  if self.U(0,1)<.38:
   for d in [-1,1]:
    P(w*.72*d,-h*.76,.425,.093,.216,.058,'gap',.054,.013,None,F)
    P(w*.72*d,-h*.746,.474,.051,.085,.039,'edge',.033,.008,None,F)
  if not emph or min(w,h)<1.24:return
  ty=self.U(0,1)
  if ty<.11:self.grille(F,0,.08*h,.43,w*.68,min(h*.52,3.9),r.randint(4,10))
  elif ty<.21:self.rack(F,0,0,.43,min(w*.62,1.78),h*.71)
  elif ty<.37:self.hatch(F,-w*.08,h*.07,.43,w*.65,h*.552,self.C(['dark',mat,'dust']))
  elif ty<.49:self.rim(F,0,0,.43,min(w,h)*.32)
  elif ty<.68:
   for j in range(2+(seed%2)):
    P(-w*.52+j*.32,h*.48,.432,.077,h*.214,.039,'stencil' if j else 'oxide',.047,.008,None,F)
  elif ty<.81:
   for d in [-1,1]:
    P(w*.36*d,0,.402,.12,.67*h,.119,'gap',.067,.018,None,F)
    P(w*.36*d,0,.498,.066,.58*h,.067,'pipe',.04,.016,None,F)
  else:
   P(-w*.53,0,.419,.12,h*.54,.064,'edge',.07,.016,None,F)
   P(-w*.25,h*.3,.418,w*.163,.091,.041,'stencil',.05,.011,None,F)
 def nozzle(self,x,y,z,r,kind=0):
  def L(u,v,w):return (x+u*r,y-w*r,z+v*r)
  lamp=['ice','blue','cold','low','hot'][(int(abs(x))+(2 if x<0 else 0)+(1 if z<0 else 0)+self.t)%5]
  for j in range(15):
   a=tau*j/15
   def E(u,v,w):return L((.824+w)*cos(a)-u*sin(a),(.824+w)*sin(a)+u*cos(a),v)
   for e in range(self.r.randint(2,8)):
    self.panel(self.U(-.145,.145),.611,self.U(-.046,.031),self.U(.009,.038),.0026,self.U(.005,.021),self.C(['patina','cinder','edge','cobalt']),.002,0,None,E)
  if self.i==1:
   # Mottled heat shield with a few replacement tiles; independent seed for each engine.
   rng=random.Random(1231+round(x*100)+self.t)
   for j in range(39):
    th=tau*j/39
    def band(u,v,w):return L((.826+w)*cos(th)-u*sin(th),(.826+w)*sin(th)+u*cos(th),v)
    m=rng.choice(['patina','temper','cobalt','cinder','pipe'] if j%13<6 else ['pipe','alloy','cobalt'])
    self.panel(0,.604,-.033,.061,.009,.091,m,.009,.003,'cobalt',band)
    for k in range(5):
     self.panel(rng.uniform(-.055,.055),.616,rng.uniform(-.016,.046),rng.uniform(.001,.009),.004,rng.uniform(.003,.021),rng.choice(['edge','cinder','temper']),.002,0,None,band)
   for j in range(24):
    th=tau*j/24
    def lining(u,v,w):return L((.599+w+(v-.13)*.319)*cos(th)-u*sin(th),(.599+w+(v-.13)*.319)*sin(th)+u*cos(th),v)
    self.panel(0,.167,-.007,.073,.060,.027,rng.choice(['pipe','temper','cobalt','patina']),.019,.004,'pipe',lining)
  for k in range(34):
   a=k*tau/34
   self.tube(L(.883*cos(a),.883*sin(a),.489),L(.842*cos(a),.842*sin(a),.619),r*.022,self.C(['cobalt','pipe','patina','temper']),12)
   if k%4==2:
    self.tube(L(.796*cos(a),.796*sin(a),.561),L(.77*cos(a),.77*sin(a),.614),r*.023,'alloy',8)

  self.lathe(L,[(-.87,.88,'gap'),(-.24,1.087,'dark'),(.04,1.09,'pipe'),(.09,1.014,'edge'),(.19,1.01,'tarnish'),(.25,1.055,'edge'),(.32,1.06,'pipe'),(.38,.98,'dark'),(.57,.92,'alloy'),(.61,.86,'edge'),(.61,.76,'patina'),(.567,.74,'cinder'),(.43,.724,'tarnish'),(.31,.696,'cobalt'),(.16,.63,'cinder'),(.11,.602,'pipe'),(.076,.574,'blue'),(.054,.553,'cold'),(.043,.528,lamp),(.022,.502,'cobalt'),(-.012,.41,'cobalt'),(-.023,.37,'low')],96,lamp)
  for k in range(24):
   a=tau*k/24
   def U(u,v,w):return L((1+w)*cos(a)-u*sin(a),(1+w)*sin(a)+u*cos(a),v)
   self.panel(0,.425,-.119,.111,.141,.121,self.C(['cinder','cobalt','temper','cobalt','pipe','cobalt']),.031,.016,'cobalt',U)
   if k%9==0:self.panel(0,.31,.001,.049,.06,.028,'cold',.012,.005,None,U)
  for k in range(19):
   a=tau*k/19
   def leaf(u,v,w):return L((.689+w+(v-.344)*.197)*cos(a)-u*sin(a),(.689+w+(v-.344)*.197)*sin(a)+u*cos(a),v)
   self.panel(0,.35,-.024,.108,.212,.037,self.C(['cobalt','patina','cinder','pipe','cinder']),.008,.002,'edge',leaf)
   if k%3==0:self.panel(0,.214,-.031,.093,.031,.019,'cold' if k%2 else 'low',.006,.002,None,leaf)
  for k in range(12):
   th=(k+.27)*tau/12
   self.tube(L(.67*cos(th),.67*sin(th),.245),L(.74*cos(th),.74*sin(th),.53),r*.021,'dark',8)
  self.lathe(L,[(-.026,.336,'blue'),(.034,.285,lamp),(.099,.268,'cobalt'),(.116,.211,'cinder'),(.101,.176,'low')],32,'hot' if lamp=='ice' else lamp)
