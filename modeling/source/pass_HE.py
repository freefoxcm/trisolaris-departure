picks=[20,21,120]
class MeridianGate(Fold):
 def __init__(self,i):
  super().__init__(i);self.zone=0;self.index=i;self.mid=-7 if i==19 else -9
 def stand(self):
  drop=[]
  for vv,a,c in gparts(self):
   low=min(math.hypot(v.co.x,v.co.y+6.4) for v in vv)
   if self.zone not in vv[0][self.layer] or (a[2]>30):
    if low>=70.0:
     # Rotate the circumferential course around the longitudinal axis of the local gantry.
     for v in vv:
      x,y,z=v.co;v.co=(x,self.mid+(z-38.62)*1.16,-y-6.4)
    else:drop.extend(vv)
   elif c[2]>15.6 or abs(c[2]-14.34)<.04:
    drop.extend(vv)
   elif a[1]<-87.3 and c[1]>-35 and len(vv)==48:
    # Clear the complete width of both recessed light wells.
    for v in vv:
     if v.co.y<-87 and abs(v.co.x)<28:v.co.x=math.copysign(28.82,v.co.x)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  mat=self.o.data.materials[-1]
  assert '双推进' in mat.name
  q=bs(mat);r=q['Emission Color'].links[0].from_node;nt=mat.node_tree
  ramp=r.color_ramp
  for e,col in zip(ramp.elements,[(.51,.86,1,1),(.036,.207,.53,1),(.006,.05,.13,1),(.002,.009,.03,1)]):e.color=col
  q['Emission Strength'].default_value=4.86
  # Taper the gradient at both ends in each engine's own coordinates.
  def op(name,arg,val):
   n=nt.nodes.new('ShaderNodeMath');n.operation=name;nt.links.new(arg,n.inputs[0])
   if isinstance(val,float):n.inputs[1].default_value=val
   elif val!=None:nt.links.new(val,n.inputs[1])
   return n.outputs[0]
  old=r.inputs[0].links[0].from_socket;tx=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ')
  nt.links.new(tx.outputs['Object'],sep.inputs[0])
  x=op('SUBTRACT',op('ABSOLUTE',sep.outputs['X'],None),16.45)
  xx=op('MULTIPLY',op('MULTIPLY',x,x),.0031)
  nt.links.new(op('ADD',op('MULTIPLY',old,2.86),xx),r.inputs[0])
  self.o.vertex_groups[0].name='穿环舰身 · 双喷口与斜撑'
 def yoke(self,d,k):
  # Four separately plated, swept frames follow the inner edge of the annulus.
  y=self.mid;P=self.panel
  start=Vector((d*(21.6 if k>0 else 17.1),y,k*(9.62 if k>0 else 14.1)))
  phi=radians(45 if k>0 else 56)
  end=Vector((d*76.9*cos(phi),y,k*76.9*sin(phi)))
  dist=(end-start).length
  u=(end-start).normalized();v=Vector((0,1,0));w=u.cross(v)
  def basis(t,j,h):return start+u*t+v*j+w*h
  def course(seq,m,cap):
   rows=[]
   for t,b,h in seq:
    r=min(b,h)*.46
    rows.append([basis(t,j,f) for j,f in [(b,-h+r),(b,h-r),(b-r,h),(-b+r,h),(-b,h-r),(-b,-h+r),(-b+r,-h),(b-r,-h)]])
   self.shell(rows,m,cap)
  course([(-3,13.4,5.12),(2.3,15.1,5.64),(8.8,11.5,5.22),(15.3,5.74,3.13),(dist-11.1,4.21,2.85),(dist-6.3,4.42,3.32),(dist-1.11,5.52,6.3),(dist+1.34,5.47,6.17)],48,9)
  course([(dist-6.44,4.59,3.93),(dist-5.55,5.61,4.67),(dist-2.19,6.14,7.32),(dist+.24,6.37,7.54)],50,9)
  for side in (-1,1):
   # Local inboard/outboard service cover. Follow the taper of the spar.
   def skin(t,j,h):return basis(t,side*(5.76-1.55*(t-15.3)/(dist-26.4)+h),-side*j)
   def joint(t,j,h):return basis(t,side*(6.15+h),-side*j)
   P(dist/2+2.1,0,-.87,(dist-26.4)/2+.87,2.37,1.11,47,.58,.141,9,axis=skin)
   P(dist/2+2.1,0,.19,(dist-26.4)/2-.33,1.02,.25,9,.31,.067,25,axis=skin)
   P(dist-2.,0,-.83,1.88,5.81,1.24,9,.78,.192,47,axis=joint)
   P(dist-1.96,0,.32,1.42,5.1,.27,53 if k>0 else 47,.49,.054,9,axis=joint)
   for a in (-1,1):P(dist-1.96,a*4.11,.52,1.13,.372,.18,52,.25,.05,9,axis=joint)
 def body(self):
  P=self.panel;B=self.spine
  self.stand()
  for d in (-1,1):
   for k in (-1,1):self.yoke(d,k)
   # Forward shoulders merge into the central dorsal housing.
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-49,15,10.5,4.6,2.11),(-39,16.3,13.91,7.45,3.57),(-21,17,14.37,7.11,4.04),(11,17,14.37,7.11,4.04),(24,15.22,13.85,6.32,3.76),(42,13.18,12.36,4.86,2.96)]],50,.58,9)
   for a,b,m in [(-36,-22,47),(-21.7,-17.53,53),(-17.29,11,48),(11.28,19.31,50)]:
    P(d*17,(a+b)*.5,16.52,4.56,(b-a)/2,2.18,m,.69,.121,9)
   P(d*17,-4,18.43,3.52,10.57,.66,9,.71,.11,47)
   for j in range(6):P(d*17,3.77-j*3.16,18.97,2.56,.93,.47,47,.33,.071,9)
   # Thermal break along the outside shoulder of the two stern apertures.
   for k in (-1,1):
    def lip(a,t,h):return (d*16.45+k*a,t,k*(3.98+.132*abs(a)+h)-3.44)
    for j in (-1,1):
     for u in (3.8,8.8):
      P(j*u,-88.45,1.31,2.22,2.16,1.16,50 if u<8 else 47,.321,.098,9,axis=lip)
  B([(-42,0,12.81,8.46,2.76),(-33,0,15.6,11.2,4.5),(-20,0,17.1,12.66,5.94),(18,0,17.1,12.66,5.94),(25,0,16.8,12.21,5.73),(32,0,13.96,11.81,4.61),(47,0,12.81,7.87,2.71)],48,.69,9)
  P(0,0,22.71,10.51,19.17,1.66,9,2.15,.21,47)
  for d in (-1,1):
   P(d*5.07,-.1,24.2,4.87,18.6,.63,50,1.57,.148,9)
   P(d*5.07,10.11,24.72,4.67,1.72,.26,53,.38,.061,48)
   P(d*5.07,7.74,24.72,4.67,.52,.26,52,.26,.051,48)
   P(d*5.07,-6.82,24.72,3.52,7.21,.34,47,.61,.077,9)
  self.finish()
for hi in (19,20):MeridianGate(hi).body()
s['修订说明']='三体舰队 · 预警舰，垂直环绕雷达，四向斜撑，双扁口推进器。'
# end HE
