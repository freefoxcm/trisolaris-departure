picks=[108,15,17]
def serial(p,n,x0,y0,h,plane,idx):
 for j,ch in enumerate('%02d'%n):
  for c in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(ch)]:
   u,v,w,d=dict(a=(.21,.37,.38,.085),b=(.41,.19,.088,.31),c=(.41,-.19,.088,.31),d=(.21,-.37,.38,.085),e=(.01,-.19,.088,.31),f=(.01,.19,.088,.31),g=(.21,0,.38,.08))[c]
   if ch=='1':u=.21
   p.panel(x0+(u+j*.63-.526)*h,y0+v*h,0,w*h*.5,d*h*.5,.031,idx,.028,.009,axis=plane)

class DeltaPanel(Delta):
 def __init__(self,i):
  super().__init__(i)
  self.zone=self.o.vertex_groups['尾段 · 后掠船壳'].index
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  mt=mats[24].copy();mats.append(mt);mt.name='三体舰队 · %02d 尾壳%s'%(self.i+1,name)
  nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
  for k in ['Base Color','Roughness','Metallic','Normal']:
   for l in list(q[k].links):nt.links.remove(l)
  q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.295
  co=new('ShaderNodeTexCoord');scale=new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.83,.365,2.53)
  ln(co.outputs['Object'],scale.inputs[0]);noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.58;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.62
  ln(scale.outputs[0],noise.inputs[0])
  ramp=new('ShaderNodeValToRGB');ln(noise.outputs[0],ramp.inputs[0])
  for e,m,f in zip(ramp.color_ramp.elements,[.792,1.06],[.241,.74]):e.position=f;e.color=(*(z*m for z in c),1)
  ln(ramp.outputs[0],q['Base Color'])
  remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.26;remap.inputs[2].default_value=.73;remap.inputs[3].default_value=rough-.078;remap.inputs[4].default_value=rough+.103
  ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
  bevel=new('ShaderNodeBevel');bevel.samples=4;bevel.inputs['Radius'].default_value=.146*S;ln(bevel.outputs[0],q['Normal'])
  for n,x,y in [(co,-1440,910),(scale,-1220,910),(noise,-987,910),(ramp,-711,1050),(remap,-680,774),(bevel,-420,562)]:n.location=(x,y)
  return len(mats)-1
 def body(self):
  cold=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘内壁'))
  hot=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘光带'))
  def ring(pts):return [self.vertex(p) for p in pts]
  def join(near,far,ma):
   for j in range(26):
    k=min(j,25-j)
    self.face([near[j],near[(j+1)%26],far[(j+1)%26],far[j]],ma if isinstance(ma,int) else ma[k])
  first=last=ring(self.hullring(self.start))
  for t,w,z,bottom in self.stations[1:]:
   now=ring(self.hullring(t));join(last,now,21 if t==self.start+.61 else [self.titan,8,self.titan,0,8,25,9,34,21,9,24,25,9]);last=now
  self.face(last,9)
  # A continuous, swept, recessed light well between two broad chined skins.
  def outline(dep,fw,ht,crank=1.):
   half=[]
   for u,r in [(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]:
    half.append((self.w*u*fw,self.start+dep-crank*abs(u)*1.82,r*ht+.11))
   return half+[(-x,y,z) for x,y,z in half[-2:0:-1]]
  last=first
  for dep,fw,h,k,slot in [(-.07,.782,5.23,1,25),(-.38,.761,5.01,1,0),(-.36,.734,4.61,1,9),(.12,.708,4.34,1,21),(.53,.692,4.16,1,1),(2.31,.666,3.86,.9,25),(2.45,.648,3.68,.9,3),(3.08,.641,3.38,.85,21),(3.2,.634,3.29,.84,cold),(3.42,.626,3.14,.81,9),(5.75,.608,3.03,.77,34),(6.17,.583,2.86,.71,3),(6.38,.579,2.72,.7,cold),(6.57,.571,2.18,.7,9),(9.21,.539,1.69,.64,cold)]:
   cur=ring(outline(dep,fw,h,k));join(cur,last,slot);last=cur
  self.face(last[::-1],hot)
  # Recessed bay, more open toward its narrow ends.
  for d in (-1,1):
   for j,x in enumerate([.154,.491]):
    self.spine([(self.start+dep,d*self.w*(x-.005*dep),.12,w,h) for dep,w,h in [(-x*1.5,.17,3.46),(.73,.31,3.67),(6.3,.31,2.54),(9.42,.17,1.91)]],25,.49,self.lip)
   for row in (0,1):
    lo,hi=(.424,.633) if row==0 else (.649,.889)
    gap=.128
    if row==0:blocks=[(self.start+1.96,-58.31,24),(-58.15,-48.67,self.lip),(-48.53,-32.52,self.titan),(-32.37,-9.28,13)]
    else:blocks=[(self.start+2.11,-53.81,13),(-53.67,-49.64,self.ox),(-49.57,-47.91,self.porcelain),(-47.82,-44.74,self.ox),(-44.6,-25.74,self.titan),(-25.62,-11.32,24)]
    for k,(a,c,slot) in enumerate(blocks):
     self.band(d,lo,hi,a,c,-.27,.499,slot,9,-2.8)
     if c-a>8:
      for t in [a+.84,c-.96]:
       self.band(d,lo+.031,lo+.066,t,t+.33,.211,.141,9,3,-2.8)
   # Angled rectangular vents with machined inserts in the aft shoulders.
   side=(self.i+d)%3
   t=-42.53 if self.v!=1 else -41.48
   self.band(d,.695,.85,t,t+9.81,.049,.359,41,25,-2.8)
   for k in range(6):
    ty=t+.96+1.429*k
    self.band(d,.712,.83,ty,ty+.754,.324,.326,self.lip if k!=side else 3,9,-2.8)
   self.band(d,.447,.598,-28.93,-15.85,.116,.314,25,8,-2.8)
   self.band(d,.461,.586,-28.59,-16.33,.371,.271,0,9,-2.8)
   for k in (0,1):
    self.band(d,.481,.563,-27.7+k*1.43,-27+k*1.43,.601,.167,9,25,-2.8)
   # Edge-mounted recessed windows, fixed to the local side of the outer fold.
   for t0,t1 in [(-64.1,-55.31),(-53.76,-39.24),(-37.66,-27.38)]:
    def outer(t,delta,z):
     w,top,bt=self.section(t)
     vv=self.up*min(1.,max(0.,(-t-7)/39))
     return (self.along(1,t),d*(w+delta),vv+1.3+z)
    self.spine([(*outer(t,-.07,0),.41,.92) for t in [t0,t0+.43,t1-.42,t1]],9,.54,self.lip)
    for j in range(int((t1-t0-1)/2.25)):
     a=t0+.64+2.25*j
     self.spine([(*outer(t,.37,0),.1,.261) for t in (a,a+1.26)],28 if (j+self.i)%5 else 3,.5)
  self.deck()
 def deck(self):
  P=self.panel
  def surface(x,y,h):
   return (x,y,12.39+(y+45)*.053+h)
  # Wide transverse deck cap, dark seal and a debossed maintenance number.
  yc=-45.59+2.21*self.v
  P(0,yc,-.74,10.9,13.43,1.33,25,2.87,.18,self.lip,axis=surface)
  P(0,yc,.54,10.36,12.84,.263,34,2.55,.081,axis=surface)
  P(0,yc,.72,9.87,12.31,.513,self.titan,2.19,.104,9,axis=surface)
  P(0,yc-3.06,1.12,8.03,6.36,.36,self.porcelain,1.61,.114,self.lip,axis=surface)
  serial(self,self.i+1,0,yc-3.06,10.16,lambda x,y,h:surface(x,y,h+1.471),9)
  P(0,yc+5.61,1.11,8.02,1.24,.279,self.ox,.68,.081,axis=surface)
  P(0,yc+7.83,1.11,8.02,.44,.29,self.porcelain,.34,.084,axis=surface)
  for d in (-1,1):
   for t in [yc-8.87,yc+.422,yc+7.74]:
    P(d*9.04,t,1.156,.34,.91,.25,9,.21,.069,axis=surface)
   for j in range(2):
    a=yc+14.81+4.21*j
    P(d*5.87,a,-.42,4.64,1.49,.97,9,.51,.14,21,axis=surface)
    P(d*5.87,a,.48,3.96,.97,.182,0,.43,.057,axis=surface)
   self.band(d,.141,.37,self.start+1.77,yc-14.51,-.31,.78,self.titan,9)
   self.band(d,.211,.318,self.start+2.62,yc-15.37,.35,.283,34,8)
  self.finish()
for di in D_SQUAD:DeltaPanel(di).body()
# end DB
