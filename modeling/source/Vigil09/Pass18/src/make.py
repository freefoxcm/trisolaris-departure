import bpy as b,bmesh,sys,json,time,math,random
from math import *
from pathlib import Path
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parents[1];s=b.context.scene
root=next(o for o in s.objects if o.get('舰号')=='24')
def load(k):exec(compile((D/'src'/(k+'.py')).read_text(encoding='utf8'),k,'exec'),globals())
shell=next(iter(root.users_collection));lum=next(c for c in b.data.collections if c.name.startswith('24   /   E'))
aft=b.data.collections.new('24   /   I    连续后肩与中脊');s.collection.children.link(aft)
load('mesh')
random.seed(5747);U=random.uniform;C=random.choice
def gm(n):return b.data.materials['VS   /   '+n]
ash,pale,ice,slate,graph,ink,pit,alu,bronze,gold,red,warm,cool,nav=[gm(k) for k in ['高温陶瓷','耐烧蚀白','补片','钛灰','热盾','钝化层','密封缝','裸铝','热处理','航标黄','氧化红','工作灯','日光灯','航行灯']]
W=[gm('值班'+str(i)) for i in range(4)]
# Replace the former diced outer skin and its rail, retaining the thrust cells and ship's internals.
def exclude(o,test):
 mesh=o.data;bm=bmesh.new();bm.from_mesh(mesh)
 seen=set();gone=[]
 for v in bm.verts:
  if v in seen:continue
  seen.add(v);queue=[v]
  for a in queue:
   for e in a.link_edges:
    u=e.other_vert(a)
    if u not in seen:seen.add(u);queue.append(u)
  center=sum((v.co for v in queue),V())/len(queue)
  if test(*center):gone.extend(queue)
 if gone:bmesh.ops.delete(bm,geom=gone,context='VERTS')
 print(o.name,'removed',len(gone),'remain',len(bm.verts))
 bm.to_mesh(mesh);bm.free();mesh.update()
for o in list(root.children):
 n=o.name
 if any(k in n for k in ('后部配管','指挥塔','桅顶','分层观测窗','后肩复合装甲','轴心设备舱','侧舱散热鳃','机舱基座')):
  b.data.objects.remove(o,do_unlink=True)
 elif n.startswith('热控   /'):exclude(o,lambda x,y,z:y<0)
 elif n.startswith('背脊   /'):exclude(o,lambda x,y,z:abs(x)>37 or z>46)
 elif n.startswith('04   /'):exclude(o,lambda x,y,z:y<32 and z>25)
 elif n.startswith('中央扁口   /'):exclude(o,lambda x,y,z:abs(x)<20 and y<-289 and 8.1<z<16.25)
 elif n.startswith('尾部   /   烧蚀'):exclude(o,lambda x,y,z:abs(x)<12.1 and -300<y<-278 and z>10.1)
# Skin materials have physically shared metre-space patina, not random per-block tints.
def finish(n,c,metal,rough,wear=.86):
 m=mat(n,c,metal,rough)
 for u in m.node_tree.nodes:
  if u.type=='VALTORGB':
   for k in u.color_ramp.elements:
    orig=k.color[:3]
    k.color=(*[v+(a-v)*wear for v,a in zip(c,orig)],1)
  if u.type=='BUMP':u.inputs['Distance'].default_value=.017
  if u.type=='TEX_NOISE' and u.inputs['Scale'].default_value<1:
   u.inputs['Scale'].default_value= .172;u.inputs['Detail'].default_value=6
  if u.type=='VECT_MATH' and u.operation=='MULTIPLY':u.inputs[1].default_value=(1.3,.42,1.7)
 return m
alloy=finish('轻灰热障涂层',(.228,.247,.269),.4,.491)
field=finish('氧化面漆',(.216,.24,.259),.4,.482)
side=finish('冷灰折边',(.168,.188,.205),.46,.454)
silver=finish('研磨钛带',(.307,.321,.339),.61,.404)
matt=finish('脊背石墨',(.086,.107,.128),.485,.48)
dark=finish('沟底消光',(.026,.034,.047),.38,.58)
seam=finish('填缝胶',(.053,.066,.075),.29,.55)
amber=finish('褪色金线',(.62,.299,.047),.45,.44,.94)
cinder=finish('热变色',(.158,.12,.081),.72,.41)
# Monotone Hermite loft in station space. Corners have tangent runouts rather than sharp elbows.
def val(table,y):
 if y<=table[0][0]:return table[0][1:]
 if y>=table[-1][0]:return table[-1][1:]
 for j,(a,z) in enumerate(zip(table,table[1:])):
  if y<=z[0]:break
 h=z[0]-a[0];u=(y-a[0])/h
 def slope(i,k):
  p=table[max(0,i-1)];r=table[i];q=table[min(len(table)-1,i+1)]
  if i in [0,len(table)-1]:return (q[k]-p[k])/(q[0]-p[0])
  l=(r[k]-p[k])/(r[0]-p[0]);v=(q[k]-r[k])/(q[0]-r[0])
  return 0 if l*v<=0 else 2*l*v/(l+v)
 return [a[k]+(z[k]-a[k])*(3-2*u)*u*u+h*u*(1-u)*((1-u)*slope(j,k)-u*slope(j+1,k)) for k in range(1,len(a))]
def smoothloft(name,rows,materials,bev=.06,limit=.32):
 loft(rows,materials);o=end(name,0,aft)
 me=o.data
 bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
 for f in bm.faces:f.smooth=len(f.verts)==4
 for e in bm.edges:e.smooth=e.calc_face_angle(0)<limit
 bm.to_mesh(me);bm.free();me.update()
 if bev:
  mo=o.modifiers.new('局部滚压圆角','BEVEL');mo.width=bev;mo.segments=3;mo.limit_method='ANGLE';mo.angle_limit=limit;mo.use_clamp_overlap=True;mo.harden_normals=True
 return o
def bands(fun,y1,y2,a,b0,m,h=.07,under=-.066,step=2.21,skew=0,front=0,tail=0):
 rows=[];n=max(1,ceil((y2-y1)/step))
 for j in range(n+1):
  u=j/n;y=y1+(y2-y1)*u
  def pt(t,z):
   dx=(a+(b0-a)*t)+(front*(1-u)+tail*u)
   return fun(y+(t-.5)*skew,dx,z)
  rows.append([pt(0,under),pt(1,under),pt(1,h),pt(0,h)])
 loft(rows,m)
def path(fun,t,y1,y2,rad,m,h=.0,inc=3):
 n=max(1,ceil((y2-y1)/inc));p=[fun(y1+(y2-y1)*i/n,t,h) for i in range(n+1)]
 tube(p,rad,m,8)
def frame(fn,y,u):
 p=fn(y,u,0);v=(fn(y+.26,u,0)-fn(y-.26,u,0)).normalized();q=fn(y,u+.001,0)-fn(y,u-.001,0);q=(q-v*q.dot(v)).normalized()
 n=q.cross(v).normalized()
 if n.z<0:n=-n
 return p,q,v,n
def plate(fn,y,u,w,l,style=0):
 p,q,v,n=frame(fn,y,u)
 def piece(dx,dy,x0,l0,t,h,m,r):
  rim(p+q*dx+v*dy+n*t,q*x0,v*l0,n*h,m,r)
 piece(0,0,w,l,-.46,.65,seam,min(w*.23,1.18))
 piece(0,0,w-.36,l-.4,.14,.156,field if style!=1 else matt,min(.92,w*.19))
 if style==1:
  piece(0,0,w-.87,l-.91,.26,.165,dark,.54)
  count=max(4,round((l-1.7)/1.08))
  for j in range(count):
   piece(0,((j+.5)/count-.5)*(l-1.34),w-1.34,.53,.38,.32,side if j%4!=1 else matt,.095)
 elif style==2:
  p1=p+.29*n;rod(p1,p1+n*.34,w*.37,graph,28)
  roundel(p1,n,[(.27,w*.334),(.51,w*.327),(.51,w*.286),(.27,w*.288)],silver,32)
  rod(p1+n*.31,p1+n*.39,w*.286,matt,24)
 else:
  for t in [-1,1]:
   piece(0,t*(l*.5-.92),w*.45,.42,.267,.147,graph,.09)
   piece(0,t*(l*.5-.92),w*.22,.22,.39,.071,brass,.053)
 for s0 in [-1,1]:
  for s1 in [-1,1]:
   o=p+q*(w*.5-.73)*s0+v*(l*.5-.74)*s1
   rod(o+n*.23,o+n*.36,.115,alu,8)
brass=gm('热蚀铬')
load('mantle');load('back')
load('trunk')
load('citadel')
name="24 D  /  舰桥近景"
data=b.data.cameras.new(name);cam=b.data.objects.new(name,data);s.collection.objects.link(cam)
p=V((-203,51,148));v=V((0,-141,66))-p
cam.location=p;cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
data.clip_start=.2;data.clip_end=1e8;data.lens=66;data.sensor_width=36;data.dof.use_dof=True;data.dof.focus_distance=v.length;data.dof.aperture_fstop=4;data.dof.aperture_blades=9
name="24 E  /  侧廊与值班舱"
data=b.data.cameras.new(name);cam=b.data.objects.new(name,data);s.collection.objects.link(cam)
p=V((-123,-85,72.4));v=V((-18,-128,64.45))-p
cam.location=p;cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
data.clip_start=.2;data.clip_end=1e8;data.lens=86;data.sensor_width=36;data.dof.use_dof=True;data.dof.focus_distance=v.length;data.dof.aperture_fstop=5.6;data.dof.aperture_blades=9
s.name='望舒  /  18   低檐舰桥与值班甲板';s.render.filepath='//renders/Pass18-'
b.data.orphans_purge(do_recursive=True)
s.frame_set(190)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Vigil-24-Pass18.blend'),compress=True,copy=True)
print('DONE')
