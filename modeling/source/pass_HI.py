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
 def body(self):
  P=self.panel;B=self.spine
  self.stand()
  for d in (-1,1):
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
class ArrayTrim(Fold):
 def trim(self,i):
  self.zone=0;P=self.panel;mid=-7 if i==19 else -9
  # The bar across the former circular tower is no longer required.
  drop=[]
  for vv,a,c in gparts(self):
   if len(vv)==16 and a[2]<-90 and c[2]>90:drop.extend(vv)
  assert len(drop)==16,len(drop)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  # Shallow segmented receiver trays between rear circumferential rails.
  for k in range(8):
   a=k*pi/4
   def strip(t0,t1,r0,r1,lo,hi,slot):
    rows=[]
    for ix in range(11):
     t=a+t0+(t1-t0)*ix/10
     rows.append([(r*cos(t),mid-y,r*sin(t)) for r,y in [(r0,lo),(r0,hi-.21),(r0+.21,hi),(r1-.21,hi),(r1,hi-.21),(r1,lo)]])
    self.shell(rows,slot,9)
   for j,(x,z) in enumerate([(-.361,-.193),(-.185,.052),(.061,.196),(.206,.357)]):
    strip(x,z,78.71,90.38,6.65,7.87,47 if (j+k)%3 else 50)
    strip(x+.008,z-.008,79.32,89.73,7.73,8.16,9)
    strip(x+.014,z-.014,79.94,89.15,8.06,8.47,50 if j!=2 else (53 if k%2==0 else 48))
    if j in (1,2):
     for q in range(3):
      strip(x+.025+q*.026,x+.039+q*.026,81.33,87.87,8.32,8.73,47 if j==1 else 51)
   for j in (-1,1):
    strip(.355*j-.008,.355*j+.008,79.24,90.34,7.07,8.67,51)
  mat=self.o.data.materials[-1];q=bs(mat);nt=mat.node_tree
  ramp=q['Emission Color'].links[0].from_node
  old=ramp.inputs[0].links[0].from_socket
  tex=nt.nodes.new('ShaderNodeTexCoord')
  grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=.88;grain.inputs['Detail'].default_value=3.5
  nt.links.new(tex.outputs['Object'],grain.inputs[0])
  remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs[3].default_value=-.104;remap.inputs[4].default_value=.27
  nt.links.new(grain.outputs[0],remap.inputs[0])
  add=nt.nodes.new('ShaderNodeMath');add.operation='ADD'
  nt.links.new(old,add.inputs[0]);nt.links.new(remap.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],ramp.inputs[0])
  self.finish()
for hi in (19,20):ArrayTrim(hi).trim(hi)

# Ring sector movement lives in the local coordinate system of the radar.
# Y is the free spin axis, X is the inclination of the plane.
TILT_DEGREES=14.0
TURN_SECONDS=(30.,36.)
def scanner_material(n,lane):
 mat=b.data.materials.new('环阵 %02d · '%n+('扫描主线','交错副线','内径航标')[lane]);mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 def new(typ,x,y):
  nd=nt.nodes.new('ShaderNode'+typ);nd.location=(x,y);return nd
 def connect(v,socket):
  if isinstance(v,(float,int)):socket.default_value=v
  else:nt.links.new(v,socket)
 def op(name,a,v,x,y):
  node=new('Math',x,y);node.operation=name;connect(a,node.inputs[0]);connect(v,node.inputs[1]);return node.outputs[0]
 tx=new('TexCoord',-1660,150);sep=new('SeparateXYZ',-1470,150);connect(tx.outputs['Object'],sep.inputs[0])
 theta=op('ARCTAN2',sep.outputs['Z'],sep.outputs['X'],-1280,150)
 u=op('MULTIPLY',theta,[3,5,8][lane]/tau,-1090,150)
 phase=new('Value',-1090,-125);phase.label='扫描相位 · 帧同步'
 # A simple expression driver gives a continuous sweep, including between frames.
 phase.outputs[0].driver_add('default_value').driver.expression='(frame-820)*%.10f+%.6f'%((.0069,-.0098,.0135)[lane],(.14,.39,.77)[lane]+(n-20)*.29)
 t=op('FRACT',op('ADD',u,phase.outputs[0],-905,150),0.,-711,150)
 ramp=new('ValToRGB',-520,170);connect(t,ramp.inputs[0]);cr=ramp.color_ramp
 cr.interpolation='EASE'
 cr.elements[0].color=(.001,.014,.054,1);cr.elements[1].color=cr.elements[0].color
 for f,c in [(.12,(.001,.022,.078)),(.32,(.002,.105,.51)),(.44,(.008,.36,1.15)),(.481,(.10,.75,1.63)),(.49,(.26,.91,1.74)),(.508,(.001,.019,.071)),(.57,(.001,.014,.054)),(.576,(.008,.32,.92)),(.605,(.004,.165,.61)),(.62,(.001,.014,.054))]:
  cr.elements.new(f).color=(*c,1)
 em=new('Emission',-190,190);connect(ramp.outputs[0],em.inputs['Color']);em.inputs['Strength'].default_value=(4.7,3.2,2.6)[lane]
 dest=new('OutputMaterial',25,190);connect(em.outputs[0],dest.inputs['Surface'])
 return mat
def free_ring(i):
 mid=-7 if i==19 else -9
 ship=vessels[i];p=Fold(i);p.zone=0
 mesh=b.data.meshes.new('悬浮环阵 %02d'%(i+1));o=objects.new('Radar.%02d'%(i+1),mesh)
 ship.users_collection[0].objects.link(o);o.parent=ship;o.location=(0,mid,0)
 o.rotation_mode='YXZ';o.rotation_euler.x=radians(TILT_DEGREES)
 o['环阵后倾角度']=TILT_DEGREES;o['旋转周期秒']=TURN_SECONDS[i-19];o['原始相位']=.13 if i==19 else -.29
 spin=o.driver_add('rotation_euler',1).driver
 for key,prop in [('period','旋转周期秒'),('phase','原始相位')]:
  var=spin.variables.new();var.name=key;var.type='SINGLE_PROP';var.targets[0].id=o;var.targets[0].data_path='["'+prop+'"]'
 spin.expression='phase+(frame-820)*6.283185307179586/(60*period)'
 for mat in ship.data.materials:mesh.materials.append(mat)
 channels=[]
 for j in range(3):
  channels.append(len(mesh.materials));mesh.materials.append(scanner_material(i+1,j))
 # Pull the original shell out of the ship mesh. No support geometry is created.
 remove=[];ring=bmesh.new()
 for vv,a,c in gparts(p):
  if min(math.hypot(v.co.x,v.co.z) for v in vv)<65:continue
  vmap={v:ring.verts.new(v.co-Vector((0,mid,0))) for v in vv}
  for f in sorted({f for v in vv for f in v.link_faces},key=lambda f:f.index):
   nf=ring.faces.new([vmap[v] for v in f.verts]);nf.material_index=f.material_index;nf.smooth=f.smooth
  remove.extend(vv)
 bmesh.ops.delete(p.bm,geom=remove,context='VERTS');p.finish()
 ship.vertex_groups[0].name='预警舰身 · 双扁口与背部检修舱'
 # Faceted metallic pockets contain the moving light guides. Their arcs are real swept solids.
 def rail(start,end,r,h,w,d,mat,bevel=.14):
  count=max(6,int((end-start)*121))
  bevel=min(w*.42,d*.43,bevel)
  pairs=[(-w,0),(-w,d-bevel),(-w+bevel,d),(w-bevel,d),(w,d-bevel),(w,0)]
  last=None
  for k in range(count+1):
   t=start+(end-start)*k/count
   row=[ring.verts.new(((r+u)*cos(t),h+v*(1 if h>0 else -1),(r+u)*sin(t))) for u,v in pairs]
   if last:
    for j in range(len(row)):
     f=ring.faces.new([last[j-1],last[j],row[j],row[j-1]])
     f.material_index=mat if j in (2,3,4) or (j==1 and mat==channels[2]) else 9
   else:ring.faces.new(row[::-1]).material_index=9
   last=row
  ring.faces.new(row).material_index=9
 for k in range(8):
  t=k*pi/4
  for face,r,base,depth,w,lane in [(1,79.18,4.05,2.91,1.39,0),(1,94.14,4.01,2.4,.87,1),(-1,78.13,6.76,2.2,.93,1),(-1,91.42,6.76,2.15,1.37,0)]:
   a=t-.355;bend=t+.355
   rail(a,bend,r,face*base,w,depth,9)
   for a0,b0 in [(a+.009,t+.063),(t+.075,bend-.009)]:
    rail(a0,b0,r,face*(base+depth-.21),w*.60,.42,channels[lane])
  # Slim inner-diameter tracks are visible even when the ring is seen edge-on.
  for j in range(3):
   a=t-.354+j*.24
   rail(a,a+.225,74.05,.41,1.49,2.66,9)
   rail(a+.009,a+.216,72.78,.66,.68,2.1,channels[2])
 bmesh.ops.recalc_face_normals(ring,faces=list(ring.faces));ring.normal_update();ring.to_mesh(mesh);ring.free();mesh.update()
 assert max(math.hypot(v.co.x,v.co.z) for v in ship.data.vertices)<44
 assert min(math.hypot(v.co.x,v.co.z) for v in mesh.vertices)>71
for hi in (19,20):free_ring(hi)
s.frame_set(820)
s['修订说明']='三体舰队 · 无接触悬浮环，14° 后倾，周向扫描。'
# end HI
