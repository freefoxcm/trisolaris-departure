from shaders import *
from finish import detail
def mesh(label,verts,faces,mat,parent,col,role):
 me=b.data.meshes.new(label);me.from_pydata(verts,[],faces);me.materials.append(mat);me.update()
 o=b.data.objects.new(label,me);col.objects.link(o);o.parent=parent;o['FX']=role
 return o
def plume(root,col,k,i,t,num,port,mat,scale):
 x,y,z,r,l=port
 # Smooth closed envelope. The field fades to zero at the downstream end.
 verts=[];faces=[];n=48
 for j in range(25):
  u=j/24;w=.777+.34*u
  for h in range(n):
   a=tau*h/n;rad=w*(1+.036*sin(5*a+j*.513+num)+.018*cos(9*a+j*.77))
   verts.append((rad*cos(a),-u,rad*sin(a)))
   if j:
    v=(j-1)*n+h;q=(j-1)*n+(h+1)%n;faces.append((v,q,q+n,v+n))
 faces.extend([tuple(reversed(range(n))),tuple(range(24*n,25*n))])
 name=k+' · 尾焰 '+str(num+1).zfill(2)
 o=mesh(name,verts,faces,mat,root,col,'plume')
 o.color=(((num*37+int(k)*11)%101)/101.,.58,.94,1)
 o.location=(x,y-.136*r,z);o.display_type='WIRE';o.show_in_front=False;o.visible_shadow=False
 o.scale=(r,l,r)
 o.rotation_euler=(0,.93*int(k)+2.39*num,0)
 fc=o.driver_add('scale',1);fc.driver.expression=f'{l}*(1+.041*sin((frame-1)*{.117+.013*num+.001*int(k)}+{num+int(k)})+.017*sin((frame-1)*0.41887902+{num*2.1}))'
 o['长度基准']=l
 if hasattr(o,'cycles') and hasattr(o.cycles,'volume_step_size'):o.cycles.volume_step_size=.34*scale
 light(name+' · 环口反照',col,root,(x,y-.91*r,z),(.071,.409,1),r*r*1.77,r*.56,scale,num*.37,'jet')
 # Recessed bounce next to the lip and a larger, softer light reflected by the stern.
 light(name+' · 尾部散射',col,root,(x,y-1.637*r,z+.47*r),(.048,.285,.92),r*r*10.5,r*.87,scale,.43*num,'jet')
 light(name+' · 护环冷光',col,root,(x+(.8 if num%2 else -.8)*r,y-1.14*r,z+r*.77),(.086,.344,.87),r*r*6.1,r*.35,scale,num*.79,'jet')
 if i==2 and abs(x)>60:
  light(name+' · 外侧反射',col,root,(x+3.75*(1 if x>0 else -1),y-1.46*r,z+3.8),(.086,.433,1),r*r*7.63,1.57,scale,num*.42,'jet')
def light(name,col,root,pos,color,power,radius,scale,ph,role):
 d=b.data.lights.new(name,'POINT');o=b.data.objects.new(name,d);col.objects.link(o);o.parent=root;o.location=pos;o['FX']=role
 d.color=color;d.shadow_soft_size=radius*scale;d.energy=power*scale*scale
 n=d.driver_add('energy');amp=power*scale**2
 if role=='jet':n.driver.expression=f'{amp}*(1+.09*sin((frame-1)*.20943951+{ph}))'
 else:n.driver.expression=f'{amp}*(.103+.897*(.5+.5*cos((frame-1)*.052359878-{ph*tau}))**5)'
 parameter(n.driver,'尾焰亮度' if role=='jet' else '流光亮度')
 n.driver.expression='gain*('+n.driver.expression+')'
 return o
class Pins:
 def __init__(self):self.v=[];self.f=[];self.a=[]
 def wire(self,rows,w,h,axis,ph,gain,n=10):
  a=len(self.v);pts=[V(p) for p,u in rows]
  for j,(p,u) in enumerate(rows):
   w0=V(axis);t=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
   v=t.cross(w0).normalized();w0=v.cross(t).normalized()
   for l in range(n):
    q=tau*l/n;self.v.append(V(p)+w0*(cos(q)*w)+v*(sin(q)*h));self.a.append((u,ph,gain))
    if j:
     b0=a+(j-1)*n+l;c=a+(j-1)*n+(l+1)%n
     self.f.append((b0,c,c+n,b0+n))
  self.f.extend([tuple(reversed(range(a,a+n))),tuple(range(len(self.v)-n,len(self.v)))])
 def arc(self,x,y,z,r,lo,hi,phase,brightness,wide):
  v=[]
  for j in range(11):
   th=lo+(hi-lo)*j/10
   v.append(((x+r*cos(th),y,z+r*sin(th)),th/tau))
  self.wire(v,wide,wide*1.25,Y,phase,brightness)
 def create(self,name,mat,parent,col,role):
  if not self.v:return
  o=mesh(name,self.v,self.f,mat,parent,col,role);me=o.data
  me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
  attr=me.attributes.new('R6_Path','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',np.asarray(self.a,dtype=np.float32).ravel())
  return o
def flows(root,col,k,i,t,mat,scale):
 g=Pins();ph=t*.191
 def lamp(p,f,power):
  color=[(1,.201,.027),(1,.117,.014),(.038,.478,1)][i]
  light(k+' · 槽壁回光',col,root,p,color,power,.58,scale,f+ph+[.316,.27,.316][i],'sweep')
 for d in (-1,1):
  p0=ph+.028*d
  if i==0:
   def m(y):return (d*(9.2-.041*(y-62)),y,6.728-.081*(y-62))
   for left,right in [(45,62.3),(63,79),(79.6,93.4),(94.08,104)]:
    for j in range(3):
     ys=[left+((right-left)/3)*(j+.041+.918*l/6) for l in range(7)]
     g.wire([(m(y),.759*(y-45)/59) for y in ys],.262,.159,X,p0,1.15)
    for a0 in (.22,.78):
     x,y,z=m(left+(right-left)*a0);lamp((x,y,z+.364),.759*(y-45)/59+.028*d,17.26)
  elif i==1:
   for a in (-1,1):
    for h in (-1,1):
     x=d*43+5.57*a;z=-1+5.17*h
     dist=7.82+(1.29 if a*d<0 else 0)+.71*h+.83*t
     y=88+dist
     phase=ph+.109*a*d+.079*h+.032*d
     for j in range(8):
      if j not in (1,5):
       g.arc(x,y-.031,z,2.409,tau*(j+.109)/8,tau*(j+.828)/8,phase,.337 if j%2 else .472,.131)
      g.arc(x,y-1.831,z,1.288,tau*(j+.064)/8,tau*(j+.91)/8,phase+.038,.303,.118)
     lamp((x+.748*a,y-.869,z+.49*h),.495+.109*a*d+.079*h+.032*d,23.53)
   for side in (-1,1):
    def mark(y):return (42*d+side*8.47,y,15.67+(y-52)*.023)
    for yy in [52.6,60.8,69.3]:
     p=V(mark(yy));p.z+=.42;lamp(p,.62*(yy-49)/25-.08+.028*d,7.44)
    for j in range(9):
     ys=[49.2+(j+.061+.878*l/4)*2.691 for l in range(5)]
     g.wire([(mark(y),.62*(y-49)/25) for y in ys],.178,.141,X,p0-.08,.697)
  else:
   path=[(14,80,-6.44),(32,81,-12.33),(53,83,-18.11),(60+5*t,84,-21.06)]
   for sign in (-1,1):
    for j,n in enumerate([3,4,2]):
     a,c=V(path[j]),V(path[j+1])
     for m in range(n):
      ps=[]
      for f in range(6):
       y,x,z=a.lerp(c,(m+.115+.789*f/5)/n)
       ps.append(((d*(x+sign*1.94),y,z+.959),.783*(y-14)/(46+5*t)))
      g.wire(ps,.228,.136,X,p0+.043*sign,.85)
   for j in range(3):
    for q in (.24,.76):
     y,x,z=V(path[j]).lerp(V(path[j+1]),q)
     lamp((d*x,y,z+1.721),.783*(y-14)/(46+5*t)+.028*d,25.87)
 g.create(k+' · 武器流光',mat,root,col,'sweep')
def apply_all(s,fleet):
 scale=5000 if fleet else 1
 for label in ['尾焰亮度','流光亮度']:
  s[label]=1.
  s.id_properties_ui(label).update(min=0.,max=4.,soft_min=0.,soft_max=2.,default=1.,description='0 关闭，1 为交付亮度。控制发光材质和相应反射补光。')
 for m in b.data.materials:
  if m.name.startswith('TRI   /') and m.name.split()[-1] in ['blue','hot','ice','cold']:
   p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   p.inputs['Emission Strength'].default_value*=.233 if m.name.endswith('hot') else .523
 plasma=[jet(i,scale) for i in range(3)];bands=[ribbon(i) for i in range(3)]
 s.frame_start=1;s.frame_end=1800;s.render.fps=60
 for i,pair in enumerate(IDS):
  for t,k in enumerate(pair):
   o=s.objects['Attack.'+k] if fleet else next(ob for ob in s.objects if ob.type=='EMPTY' and ob.get('舰号')==k)
   if i in (0,1,2):
    cool=next(m for m in b.data.materials if m.name.strip().startswith('TRI') and m.name.endswith('cobalt'))
    for part in ([o] if fleet else o.children):
     if part.type!='MESH':continue
     me=part.data
     slots=[j for j,m in enumerate(me.materials) if m.name.split()[-1] in ('ice','cold','blue','hot','low')]
     if not slots:continue
     if cool.name not in me.materials:me.materials.append(cool)
     dark=me.materials.find(cool.name)
     for face in me.polygons:
      if face.material_index not in slots:continue
      xx,yy,zz=face.center
      for px,py,pz,r,l in ports(i,t):
       if py-.32*r<yy<py+.26*r and (xx-px)**2+(zz-pz)**2<(.712*r)**2:
        face.material_index=dark
     me.update()
   col=b.data.collections.new(k+'   /   动态光效');o.users_collection[0].children.link(col)
   detail(o,o.users_collection[0],k,i,t,fleet,Pins)
   for j,pt in enumerate(ports(i,t)):plume(o,col,k,i,t,j,pt,plasma[i],scale)
   flows(o,col,k,i,t,bands[i],scale)
   if not fleet:fit(s,o,k,i,t)
 s['特效']='R6 · 随舰尾焰和武器流光。材质时间由场景帧号驱动。'
 s.frame_set(820);b.context.view_layer.update()
