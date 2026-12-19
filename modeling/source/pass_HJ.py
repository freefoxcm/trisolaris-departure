picks=[20,21,120]
# HJ. Inner sectors share a pivot, but never touch each other or the main ring.
INNER_PERIODS=(22.0,26.0)
def receiver_light(ship,outer,number,k):
 name=('右舷','舰背','左舷','舰腹')[k]
 mat=b.data.materials.new('%02d · %s感应窗'%(number,name));mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 emit=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
 emit.location=(80,0);out.location=(350,0);emit.inputs[0].default_value=(.018,.31,1.,1)
 nt.links.new(emit.outputs[0],out.inputs[0])
 driver=emit.inputs[1].driver_add('default_value').driver
 phase=outer.data.materials[-3].node_tree
 value=next(v for v in phase.nodes if v.type=='VALUE')
 for varid,obj,field,typ in [('spin',outer,'rotation_euler[1]','OBJECT'),('scan',outer.data.materials[-3],'node_tree.'+value.outputs[0].path_from_id('default_value'),'MATERIAL')]:
  v=driver.variables.new();v.name=varid;v.type='SINGLE_PROP'
  src=v.targets[0];src.id_type=typ;src.id=obj;src.data_path=field
 # Local azimuth in the rotating shell equals fixed azimuth plus Y spin.
 driver.expression='0.36+7.6*((1+cos(3*spin+6.28318530718*(scan+%.5f-0.48)))*0.5)**8'%(k*.75)
 ship.data.materials.append(mat);return len(ship.data.materials)-1

class ReceiverDeck(Panels):
 def add(self,outer,number,k):
  self.zone=0;side=k%2==0
  channel=receiver_light(self.o,outer,number,k)
  alpha=k*pi/2
  xdir,zdir=cos(alpha),sin(alpha)
  base=37.3 if side else (22.7 if k==1 else 15.42)
  H=10.31 if side else (12.30 if k==1 else 15.68)
  cy=outer.location.y-zdir*(base+H)*math.tan(radians(14))
  w=7.18 if side else (12.38 if k==1 else 13.64);L=7.46 if side else 12.3
  def local(x,y,h):
   return (zdir*x+xdir*(base+h),cy+y,zdir*(base+h)-xdir*x)
  def block(x,y,h,ww,ll,depth,m,c=.46,e=.115,trim=9):
   self.panel(x,y,h,ww,ll,depth,m,c,e,trim,axis=local)
  def taper(layers,slot):
   rows=[]
   for a,bw,bl,rake in layers:
    X=w*bw;Y=L*bl;c=min(X,Y)*.314
    rows.append([local(u,v+rake,a) for u,v in [(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c),(-X+c,-Y),(X-c,-Y)]])
   self.shell(rows,slot,9)
  taper([(-2,1.06,1.16,0),(.49,1.12,1.19,0),(.35*H,1.08,1.12,0),(.76*H,.77,.76,-.25),(.83*H,.725,.73,-.25)],48 if side else 50)
  taper([(.65*H,.73,.71,0),(.79*H,.79,.77,0),(.90*H,.73,.72,0),(.93*H,.708,.70,0)],47)
  block(0,0,H*.915,w*.65,L*.64,H*.092,9,.78,.13,51)
  block(0,0,H*.989,w*.536,L*.55,.44,27,.49,.11)
  for j in (-1,0,1):
   block(0,j*L*.332,H*.989+.34,w*(.392 if j else .5),L*.079,.27,channel,.26,.057,47)
  # The forward and after faces carry a narrow repeater of the outward-facing lens.
  for d in (-1,1):
   # A local plate following the actual inclined wall.
   def slope(u,v,h):return local(-d*u,d*(L*(1.12-.36*(v/H-.35)/.41)+h)-.25*(v/H-.35)/.41,v)
   self.panel(0,.55*H,-.48,w*.665,.185*H,.75,9,.51,.109,47,axis=slope)
   self.panel(0,.56*H,.19,w*.53,.088*H,.27,27,.24,.052,9,axis=slope)
   for j in (-1,0,1):
    self.panel(w*.329*j,.56*H,.39,w*.142,.046*H,.18,channel,.143,.047,9,axis=slope)
   block(d*w*.62,0,.90*H,w*.063,L*.561,.112*H,53 if k==1 else 50,.22,.074,9)
  if not side:
   for d in (-1,1):
    block(d*w*.88,-1,.21*H,1.14,L*.84,.313*H,47,.53,.13)
    for j in (-1,1):block(d*w*.88,j*L*.61,.50*H,.78,1.36,.51,51,.25,.1)

class Sectors(Panels):
 def arc(self,angle,span,ri,ro,zlo,zhi,mat,bv=.23,end=.026,trim=9):
  # Variable section closed extrusion, in the local XZ plane.
  steps=max(3,math.ceil(span*91));end=min(span*.19,end)
  bevel=min((ro-ri)*.29,(zhi-zlo)*.32,bv)
  tt=[0.,end*.29,end]+[end+(span-2*end)*i/steps for i in range(1,steps)]+[span-end,span-end*.29,span]
  rows=[]
  for t in tt:
   a=angle-span*.5+t
   u=max(0,1-min(t,span-t)/end)
   cut=u*min(1.55,(ro-ri)*.19,end*52);v=u*min(.78,(zhi-zlo)*.17)
   r0=ri+cut;r1=ro-cut;h0=zlo+v;h1=zhi-v
   pts=[(r0,h0+bevel),(r0+bevel,h0),(r1-bevel,h0),(r1,h0+bevel),(r1,h1-bevel),(r1-bevel,h1),(r0+bevel,h1),(r0,h1-bevel)]
   rows.append([(r*cos(a),h,r*sin(a)) for r,h in pts])
  self.shell(rows,mat,trim)
 def build(self,ship,outer,n):
  obj=self.o;mesh=obj.data
  obj.parent=ship;obj.location=outer.location;obj.rotation_mode='YXZ';obj.rotation_euler.x=outer.rotation_euler.x
  obj['旋转周期秒']=INNER_PERIODS[n-20];obj['原始相位']=.298 if n==20 else -.175
  obj['独立弧段']=8
  drv=obj.driver_add('rotation_euler',1).driver
  for key,prop in [('period','旋转周期秒'),('phase','原始相位')]:
   var=drv.variables.new();var.name=key;var.type='SINGLE_PROP';var.targets[0].id=obj;var.targets[0].data_path='["'+prop+'"]'
  drv.expression='phase-(frame-820)*6.283185307179586/(60*period)'
  for mat in outer.data.materials:mesh.materials.append(mat)
  ice=len(mesh.materials)-2
  for j in range(8):
   # Paired heavy and light sectors have different sweep, inset and longitudinal offset.
   heavy=(j+n)%2==0
   a=j*tau/8;span=radians((38.5 if heavy else 33.0)+[.3,1.2,-1.25,0][j%4])
   ri=53.46 if heavy else 54.62;ro=67.32 if heavy else 66.91
   y=(4.12 if heavy else -.89)+(.53 if n==21 else 0)
   h=4.35 if heavy else 3.54
   A=self.arc
   A(a,span,ri,ro,y-h,y+h,48 if heavy else 47,.83,.044)
   A(a+.009,span-.049,ri-.38,ri+1.45,y-h*.71,y+h*.68,50,.28,.016)
   A(a,span-.061,ro-.59,ro+.24,y-h*.55,y+h*.57,9,.19,.015)
   # Recessed radial channel, metal bezels and a narrow live strip on both faces.
   for d in (1,-1):
    def cap(t,s,r0,r1,z0,z1,m,b=.12,e=.014):
     lo,hi=sorted((y+d*(h+z0),y+d*(h+z1)))
     A(a+t,s,r0,r1,lo,hi,m,b,e)
    cap(.0,span-.056,ri+1.18,ro-1.11,-.48,.49,9,.22,.021)
    cap(.0,span-.083,ri+1.63,ri+2.06,.33,.63,51,.083,.009)
    cap(.006,span-.104,ri+2.46,ri+3.22,.38,.68,ice,.065,.008)
    start=-span/2+.044;end=span/2-.044
    widths=([.19,.495,.315] if heavy else [.43,.39,.18])
    if j in (2,3,5):widths=widths[::-1]
    for which,fraction in enumerate(widths):
     width=fraction*(span-.088);centre=start+width/2
     finish=50 if which==1 else (47 if (which+j)%3 else 45)
     cap(centre,width-.007,ri+3.81,ro-1.57,.33,1.12,finish,.18,.013)
     if which==1:
      cap(centre,width-.031,ri+4.63,ro-2.36,1.04,1.28,9,.074,.008)
      cap(centre+.006,width-.057,ri+4.99,ro-2.8,1.18,1.44,48,.07,.008)
      for r in (ri+5.38,ro-3.26):
       cap(centre,width-.069,r,r+.25,1.38,1.54,47,.046,.004)
     if fraction<.26:
      cap(centre,.032,ri+4.02,ro-1.95,1.01,1.36,53 if j not in (1,6) else 3,.09,.006)
      cap(centre+.024,.008,ri+4.1,ro-2.02,1.01,1.32,52,.064,.002)
     if fraction>.27 and which!=1:
      for q in range(3 if heavy else 2):
       cap(centre-.025+q*.024,.013,ri+4.86,ro-2.87,1.019,1.33,9,.077,.003)
     start+=width
   for d in (-1,1):
    A(a+d*(span*.5-.016),.048,ri+2.42,ro-2.21,y-h*.69,y+h*.69,9,.31,.007)
    A(a+d*(span*.5+.001),.021,ri+3.2,ro-3.14,y-h*.49,y+h*.49,47,.21,.006)
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces))
  self.finish()
for ship_number in (20,21):
 outboard=objects['Radar.%02d'%ship_number];hull=outboard.parent
 piece=objects.new('Array.%02d'%ship_number,b.data.meshes.new('分段悬浮阵列 %02d'%ship_number))
 hull.users_collection[0].objects.link(piece)
 Sectors(piece).build(hull,outboard,ship_number)
 socket=ReceiverDeck(hull)
 for k in range(4):socket.add(outboard,ship_number,k)
 bmesh.ops.recalc_face_normals(socket.bm,faces=[f for f in socket.bm.faces if f.material_index>=len(hull.data.materials)-4])
 socket.finish()
s.frame_set(820)
s['修订说明']='三体舰队 · 双层反向悬浮环阵与四方感应基座。'
# end HJ
