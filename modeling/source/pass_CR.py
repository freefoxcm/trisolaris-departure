selection=["wide","strike","escort"]
def hull_breaks():
 # Map each brushed skin in its local axes, stagger boundaries by material,
 # retain light grain and remove the continuous painted grid across chine lines.
 for i in (5,6,7,14,15,16):
  for idx in (0,8,9,13,24,25,30):
   mt=vessels[i].data.materials[idx];assert mt not in list(mother.data.materials)
   for n in mt.node_tree.nodes:
    if n.bl_idname=='ShaderNodeMapRange' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.bl_idname=='ShaderNodeTexVoronoi':
     n.inputs[3].default_value=.966
    if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='ADD' and abs(n.inputs[1].default_value[0]-.47)<.001:
     n.inputs[1].default_value=(.31+idx*.173,.37+idx*.257,.5)
    if n.bl_idname=='ShaderNodeMath' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.32)<.001:n.inputs[1].default_value=.162
   bs(mt)['Metallic'].default_value=.438 if idx in (0,8,30) else .531
  p=Yard(i);P=p.panel;T=p.strut;B=p.spine
  for d in (-1,1):
   # Close the wing root with a long tapered rebate. Fit panels to the actual slope.
   end=(27,36,52)[(i-5)%9];z=(-3,12,6)[(i-5)%9]
   def seat(t,du,dz):
    u=(t+51)/24;h=(1-u)*(z*.73+6.08)+u*11.13
    return (d*((1-u)*(end-9)+u*22)+du,t,h+dz)
   def face(u,t,h):return seat(t,u,h)
   P(0,-39,-.18,2.38,8.84,.48,9,.69,.09,21,axis=face)
   P(0,-39,.224,1.92,8.11,.162,41,.63,.052,axis=face)
   P(0,-42.81,.37,1.619,3.72,.29,24,.53,.08,8,axis=face)
   for j in range(5):
    P(0,-37.31+j*1.31,.291,1.698,.382,.44,0 if j!=3 else 3,.24,.083,axis=face)
   for u in (-1,1):T(seat(-46.31,u*2.16,.31),seat(-31.86,u*2.16,.31),.111,19,12)
   for y in (-45.5,-40.27):
    P(0,y,.62,.97,.129,.124,17 if y<-41 else 9,.083,.03,axis=face)
   # Short, split outer service rail along the delta wing
   if i in (7,16):
    def web(u,t,h):
     a=(t+52.5)/68.5
     return (d*(52-35*a-3.34)+u,t,3+3*a+h)
    for t0,t1 in [(-52,-42),(-41.65,-21.08),(-20.64,-8.31)]:
     v=(t0+t1)*.5;w=(t1-t0)*.5
     P(0,v,-.84,2.24,w,1.42,25,.85,.232,8,axis=web)
     P(0,v,.48,1.68,w-.82,.43,41,.56,.103,axis=web)
     P(0,v,.84,1.12,w-1.42,.31,0 if t0<-30 else 24,.33,.097,axis=web)
     for y in (t0+1.8,t1-1.8):
      P(0,y,1.14,.71,.286,.159,3,.18,.043,axis=web)
  p.finish()
hull_breaks()
def local_response():
 for i in (1,2,3,4,10,11,12,13):
  ob=vessels[i];q=bs(ob.data.materials[10])
  q['Emission Strength'].links[0].from_node.inputs[1].default_value*=.57
  # Cool glints confined to facet strips facing the existing local spill lights.
  mt=ob.data.materials[-1];assert '冷灰套环' in mt.name
  q=bs(mt);q['Base Color'].default_value=(.218,.367,.518,1)
  q['Metallic'].default_value=.216
  coat_ship(i,21,(.204,.291,.365),.56,.395,.357)
  coat_ship(i,1,(.113,.153,.189),.45,.242,.398)
 for i in (19,20):
  ob=vessels[i]
  coat_ship(i,9,(.138,.17,.207),.53,.336,.423)
  coat_ship(i,1,(.092,.117,.156),.57,.322,.461)
  coat_ship(i,24,(.193,.218,.235),.48,.52,.424)
  coat_ship(i,32,(.126,.062,.051),.62,.38,.496)
  # Narrow the bright painted area by following it with a dark mounting strip.
  p=Yard(i);P=p.panel
  for j in range(8):
   t=(j-.5)*pi/4+.072
   def axis(u,v,h):return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),h)
   P(46,0,33.35,2.93,.838,.224,25,.38,.067,21,axis=axis)
   P(46,0,33.56,2.08,.325,.141,9,.106,.042,axis=axis)
  p.finish()
local_response()
# end CR
