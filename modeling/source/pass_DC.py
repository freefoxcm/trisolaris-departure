picks=[6,7,108]
class DeltaFinal(Delta):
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
  slot=next(j for j,m in enumerate(mats) if m.name=='三体舰队 · %02d 尾壳%s'%(self.i+1,name))
  nt=mats[slot].node_tree;q=bs(mats[slot])
  ramp=q['Base Color'].links[0].from_node
  for e,m in zip(ramp.color_ramp.elements,[.936,1.013]):e.color=(*(z*m for z in c),1)
  roughness=q['Roughness'].links[0].from_node
  roughness.inputs[3].default_value=rough-.024;roughness.inputs[4].default_value=rough+.035
  ramp.inputs[0].links[0].from_node.inputs['Scale'].default_value=1.63
  q['Normal'].links[0].from_node.inputs['Radius'].default_value=.074*S
  return slot
 def body(self):
  cold=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘内壁'))
  hot=next(k for k,m in enumerate(self.o.data.materials) if m.name.endswith('尾缘光带'))
  light=self.o.data.materials[hot];nt=light.node_tree
  bs(self.o.data.materials[cold])['Emission Strength'].default_value=.61
  tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-1250,550)
  factors=[]
  for j,axis,f in [(0,0,1/(self.w*.58)),(1,2,.46)]:
   dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.location=(-986,620-j*265)
   dot.inputs[1].default_value=Vector(self.ax.to_3x3().inverted()[axis])*f
   nt.links.new(tex.outputs['Object'],dot.inputs[0])
   sq=nt.nodes.new('ShaderNodeMath');sq.operation='MULTIPLY';sq.location=(-763,620-j*265)
   for i in range(2):nt.links.new(dot.outputs['Value'],sq.inputs[i])
   factors.append(sq)
  add=nt.nodes.new('ShaderNodeMath');add.operation='ADD';add.location=(-540,530)
  for i in range(2):nt.links.new(factors[i].outputs[0],add.inputs[i])
  grad=nt.nodes.new('ShaderNodeValToRGB');grad.location=(-345,590);nt.links.new(add.outputs[0],grad.inputs[0])
  cr=grad.color_ramp;cr.interpolation='EASE'
  cr.elements[0].color=(.81,1.,1.,1);cr.elements[1].color=(.001,.013,.039,1)
  cr.elements.new(.28).color=(.055,.286,.68,1);cr.elements.new(.69).color=(.008,.068,.23,1)
  nt.links.new(grad.outputs[0],bs(light)['Emission Color']);bs(light)['Emission Strength'].default_value=6.8
  bs(light)['Base Color'].default_value=(.01,.025,.06,1)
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
  for dep,fw,h,k,slot in [(-.07,.782,5.23,1,25),(-.38,.761,5.01,1,0),(-.36,.734,4.61,1,9),(.12,.708,4.34,1,21),(.53,.692,4.16,1,1),(2.31,.666,3.86,.9,25),(2.45,.648,3.68,.9,3),(3.08,.641,3.38,.85,21),(3.2,.634,3.29,.84,9),(3.42,.626,3.14,.81,9),(5.75,.608,3.03,.77,34),(6.17,.583,2.86,.71,3),(6.38,.579,2.72,.7,cold),(6.57,.571,2.18,.7,9),(9.21,.539,1.69,.64,cold)]:
   cur=ring(outline(dep,fw,h,k));join(cur,last,slot);last=cur
  self.face(last[::-1],hot)
  # Recessed bay, more open toward its narrow ends.
  for d in (-1,1):
   for row in (0,1):
    lo,hi=(.424,.633) if row==0 else (.649,.889)
    gap=.128
    if row==0:blocks=[(self.start+1.96,-58.31,24),(-58.15,-48.67,self.lip),(-48.53,-32.52,self.titan),(-32.37,-9.28,self.lip)]
    else:blocks=[(self.start+2.11,-53.81,self.lip),(-53.67,-49.64,self.ox),(-49.57,-47.91,self.porcelain),(-47.82,-44.74,self.ox),(-44.6,-25.74,self.titan),(-25.62,-11.32,24)]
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
  # Low-profile flush marking follows both planes of the dorsal skin.
  yc=-47.1+1.38*self.v
  for d in (-1,1):
   for t0,t1,m in [(self.start+1.42,yc-7.97,self.titan),(yc-7.81,yc+6.46,self.porcelain),(yc+6.57,yc+8.06,self.ox),(yc+8.14,yc+10.44,self.titan),(yc+10.58,-23.33,self.titan)]:
    self.band(d,.002,.315,t0,t1,-.18,.386,m,9)
   self.band(d,.32,.396,self.start+1.63,-23.48,-.184,.509,self.lip,9)
   for h0,h1 in [(self.start+2.54,yc-9.06),(yc-6.88,yc+2.48),(yc+5.2,-25.12)]:
    self.band(d,.34,.373,h0,h1,.305,.119,9,25)
   self.band(d,.046,.272,self.start+2.11,yc-8.85,.18,.15,25,9)
   for j in range(3):
    a=self.start+3.18+j*1.96
    self.band(d,.066,.254,a,a+1.18,.282,.164,self.titan,9,-.97)
   self.band(d,.05,.267,yc+12.33,-25.11,.189,.186,9,25)
   self.band(d,.064,.25,yc+12.92,-25.64,.329,.173,self.lip,9)
  def facepoint(x,y,h):
   return self.pt(x/self.section(y)[0],y,.197+h)
  serial(self,self.i+1,0,yc-.53,9.8,facepoint,9)
  self.finish()
for di in D_SQUAD:DeltaFinal(di).body()
# end DC
