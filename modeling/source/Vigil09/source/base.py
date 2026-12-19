import os
cache=__import__('pathlib').Path(__file__).resolve().parents[1]/'cache';cache.mkdir(exist_ok=True)
os.environ['OPTIX_CACHE_PATH']=os.environ['CUDA_CACHE_PATH']=str(cache)
import bpy as b,random,sys,math,bmesh,time,json
from mathutils import Vector as V,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'source'))
from shot import setup,gpu,s,offset
rev=int(sys.argv[sys.argv.index('--')+1])
random.seed(242407);U=random.uniform;C=random.choice
s.name='24   /   望舒   ·   Vigil';s.render.engine='CYCLES';gpu()
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
for o in list(s.objects):
 if o.type=='CAMERA':b.data.objects.remove(o,do_unlink=True)
mother=s.objects['Mothership'];mother.location=-offset
for o in b.data.collections['02  /  工作照明'].objects:
 if not o.parent:o.location-=offset
cams=setup()
def group(n):
 g=b.data.collections.new('24   /   '+n);s.collection.children.link(g);return g
shell=group('A    承力构架与蒙皮');eq=group('B    机械与热控');hab=group('C    舰桥和航电');bay=group('D    三号气闸');lum=group('E    工作灯与散射')
root=b.data.objects.new('Vigil  •  24  /  望舒',None);shell.objects.link(root);root.empty_display_size=38
root['舰种']='战略舰';root['舰号']='24';root['坐标']='右 +X / 前 +Y / 上 +Z'
def obj(name,data,col):
 o=b.data.objects.new(name,data);col.objects.link(o);o.parent=root;return o
def mat(n,c,m=.38,r=.44,e=0,patina=True):
 a=b.data.materials.new('VS   /   '+n);a.use_nodes=True;a.diffuse_color=(*c,1)
 t=a.node_tree;N=t.nodes.new;L=t.links.new;bs=t.nodes.get('Principled BSDF');p=bs.inputs;bs.location=(490,180);t.nodes.get('Material Output').location=(820,180)
 p[0].default_value=(*c,1);p['Roughness'].default_value=r;p['Metallic'].default_value=m
 if e:
  p['Emission Color'].default_value=(*c,1);p['Emission Strength'].default_value=e;a.cycles.emission_sampling='NONE'
 if not patina or e:return a
 def node(typ,x,y):
  u=N('ShaderNode'+typ);u.location=(x,y);return u
 def calc(o,a,b,x,y):
  q=node('Math',x,y);q.operation=o
  for i,j in enumerate((a,b)):
   if isinstance(j,(float,int)):q.inputs[i].default_value=j
   else:L(j,q.inputs[i])
  return q.outputs[0]
 pos=node('TexCoord',-1650,50).outputs['Object']
 def noise(y,sc,de,vec=pos):
  u=node('TexNoise',-1180,y);L(vec,u.inputs[0]);u.inputs['Scale'].default_value=sc;u.inputs['Detail'].default_value=de;u.inputs['Roughness'].default_value=.68;return u.outputs[0]
 stretch=node('VectorMath',-1410,530);stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.6,.28,1.2);L(pos,stretch.inputs[0])
 broad=noise(460,.29,5,stretch.outputs[0]);grain=noise(40,3.6,4);fine=noise(-390,31,2)
 age=calc('ADD',calc('MULTIPLY',broad,.68,-925,510),calc('MULTIPLY',grain,.32,-925,295),-735,490)
 edge=node('NewGeometry',-940,5).outputs['Pointiness']
 dirt=calc('ADD',age,calc('MULTIPLY',calc('SUBTRACT',edge,.5,-713,60),.62,-515,57),-315,478)
 ramp=node('ValToRGB',-90,455);L(dirt,ramp.inputs[0]);el=ramp.color_ramp.elements
 el[0].position=.303;el[0].color=(*(v*.24 for v in c),1);el[1].position=.665;el[1].color=(*(v*1.38+.03 for v in c),1)
 for k,f in [(.445,.72),(.526,1.03),(.60,1.13)]:
  w=el.new(k);w.color=(*(v*f for v in c),1)
 L(ramp.outputs[0],p[0]);L(calc('SUBTRACT',r+.29,calc('MULTIPLY',age,.65,-246,160),170,175),p['Roughness'])
 bump=node('Bump',100,-144);bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.023
 L(calc('ADD',grain,calc('MULTIPLY',fine,.32,-769,-312),-467,-206),bump.inputs['Height']);L(bump.outputs[0],p['Normal']);return a
ash=mat('高温陶瓷',(.222,.252,.27),.31);pale=mat('耐烧蚀白',(.443,.436,.41),.24);ice=mat('补片',(.318,.348,.37),.23)
slate=mat('钛灰',(.163,.187,.207),.57);graph=mat('热盾',(.077,.093,.111),.52);ink=mat('钝化层',(.028,.036,.043),.57,.53)
pit=mat('密封缝',(.011,.015,.021),.16,.66);alu=mat('裸铝',(.398,.419,.436),.82,.33)
bronze=mat('热处理',(.27,.155,.079),.71,.39);gold=mat('航标黄',(.74,.355,.044),.35);red=mat('氧化红',(.43,.065,.019),.25)
rubber=mat('橡胶',(.021,.022,.023),.06,.76)
glass=mat('多层镀膜',(.013,.048,.078),.45,.14,0,False);glass.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.32
def glow(n,c,e):return mat(n,c,.16,.23,e)
warm=glow('工作灯',(1,.575,.237),6);cool=glow('日光灯',(.61,.82,1),5);nav=glow('航行灯',(.94,.056,.012),9);cyan=glow('蓝弧',(.105,.488,1),5)
W=[glow('值班'+str(i),c,k) for i,(c,k) in enumerate([((.7,.85,1),2.2),((.99,.69,.37),3),((1,.59,.25),.61),((.55,.72,1),.74)])]
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def light(name,pos,aim,power,color,sz,sy=0):
 d=b.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='RECTANGLE' if sy else 'DISK';d.size=sz
 if sy:d.size_y=sy
 o=obj(name,d,lum);o.location=pos;o.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler();return o
verts=[];faces=[];ids=[];mats={}
def loft(rings,m,cycle=False):
 I=len(verts);k=len(rings[0]);n=len(rings);verts.extend(tuple(p) for row in rings for p in row)
 def face(v,a):
  faces.append(v);ids.append(mats.setdefault(a,len(mats)))
 mm=m if isinstance(m,list) else [m]*k
 if not cycle:face(tuple(range(I+k-1,I-1,-1)),mm[0])
 for j in range(n if cycle else n-1):
  a=I+j*k;d=I+((j+1)%n)*k
  for i in range(k):
   l=(i+1)%k;face((a+i,a+l,d+l,d+i),mm[i])
 if not cycle:face(tuple(range(I+(n-1)*k,I+n*k)),mm[0])
def end(n,bev=.045,col=shell,seg=2):
 if not verts:return
 mesh=b.data.meshes.new(n);mesh.from_pydata(verts,[],faces)
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',ids);mesh.update()
 o=obj(n,mesh,col)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 print(n,'v/f',len(verts),len(faces),round(time.monotonic(),2),flush=True)
 if col==shell or len(verts)>26000:seg=1
 if col==shell and len(verts)>60000:bev=0
 if bev:
  md=o.modifiers.new('铣边','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=.31;md.harden_normals=True;md.use_clamp_overlap=False
  if seg>1:
   md=o.modifiers.new('加权法线','WEIGHTED_NORMAL');md.keep_sharp=True;md.weight=38
 verts.clear();faces.clear();ids.clear();mats.clear();return o
def rect(w,h,c=0):
 a=w/2;d=h/2;t=min(c,a*.94,d*.94)
 return [(-a+t,-d),(a-t,-d),(a,-d+t),(a,d-t),(a-t,d),(-a+t,d),(-a,d-t),(-a,-d+t)] if t else [(-a,-d),(a,-d),(a,d),(-a,d)]
def box(x,y,z,w,l,h,m,c=0):
 r=rect(w,l,c);loft([[(x+i,y+j,k) for i,j in r] for k in [z-h/2,z+h/2]],m)
def rim(p,a,b,d,m,c=0):
 a,b=V(a),V(b);u=a.normalized();v=b.normalized();loft([[V(p)+i*u+j*v+t*V(d) for i,j in rect(a.length,b.length,c)] for t in [0,1]],m)
def basis(v):
 u=V(v).normalized();a=u.cross(Z if abs(u.z)<.92 else X).normalized();return a,u.cross(a),u
def rod(a,z,r,m,n=10,r2=None):
 u,v,d=basis(V(z)-V(a));f=[u*cos(t*tau/n)+v*sin(t*tau/n) for t in range(n)]
 loft([[V(a)+p*r for p in f],[V(z)+p*(r2 or r) for p in f]],m)
def strut(a,z,w,h,m,c=0):
 u,v,d=basis(V(z)-V(a));rim(a,u*w,v*h,V(z)-V(a),m,c)
def tube(pts,r,m,k=10):
 pp=list(map(V,pts))
 for a,z in zip(pp,pp[1:]):
  t=(z-a).normalized()*r*.29;rod(a-t,z+t,r,m,k)
def roundel(p,axis,profile,m,n=48):
 u,v,d=basis(axis);arr=[u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
 loft([[V(p)+d*y+t*r for t in arr] for y,r in profile],m,True)
def hull(rows,m):
 rings=[]
 for y,x,z,w,h,c in rows:rings.append([V((x+i,y,z+j)) for i,j in rect(w,h,c)])
 loft(rings,m);return rings
def slab(poly,z,h,m):
 loft([[(x,y,z+k) for x,y in poly] for k in [0,h]],m)
def rib(zrows,m):
 loft([[(x+i,y+j,z) for i,j in rect(w,l,c)] for z,x,y,w,l,c in zrows],m)
def surf(A,B,C,D,u,v):
 return A.lerp(B,u).lerp(D.lerp(C,u),v)
def patch(q,u1,u2,v1,v2,depth,m,inset=0):
 A,B,C,D=q
 v=[surf(*q,x,y) for x,y in ((u1,v1),(u2,v1),(u2,v2),(u1,v2))]
 d=(D-A).cross(B-A).normalized()
 loft([[a+d*t for a in v] for t in [inset,depth]],m)
def skin(rings,side,palette,size=14,step=15,depth=.5,mark=None):
 size*=.68;step*=.69
 for j,(r,t) in enumerate(zip(rings,rings[1:])):
  q=r[side],r[(side+1)%8],t[(side+1)%8],t[side];a,z,c,d=q
  w=((z-a).length+(c-d).length)/2;l=((d-a).length+(c-z).length)/2
  n=max(1,round(w/size));us=[0]+[(i+U(-.18,.18))/n for i in range(1,n)]+[1]
  for h,(u,v) in enumerate(zip(us,us[1:])):
   k=max(1,round(l/step*U(.72,1.25)));vs=[0]+[(i+U(-.27,.27))/k for i in range(1,k)]+[1]
   for p,f in zip(vs,vs[1:]):
    du=min(.151/w,(v-u)*.09);dv=min(.164/l,(f-p)*.08)
    color=C(palette);bump=depth*U(.82,1.21)
    if U(0,1)<.096:color=C([graph,slate,slate])
    patch(q,u+du,v-du,p+dv,f-dv,bump,color,-.04)
    if w*(v-u)>5 and l*(f-p)>6 and U(0,1)<.35:
     for i in range(3):
      u0=v-du*5-.8/w;v0=f-dv*6-i*.46/l
      patch(q,u0,u0+.72/w,v0,v0+.263/l,bump+.115,C([pale,alu,slate]),bump-.017)
    if mark and mark[0]==j:patch(q,u+du,v-du,p+(f-p)*.15,p+(f-p)*.39,bump+.065,mark[1],bump-.014)
    if w*(v-u)>5 and l*(f-p)>6:
     t1=U(0,1)
     if t1<.46:
      i0=u+du*5;i1=min(v-du*4,i0+U(1.7,4.5)/w);s0=p+dv*6;s1=min(f-dv*6,s0+U(1.4,3.9)/l)
      patch(q,i0,i1,s0,s1,bump+.11,ink,bump-.03)
      if t1<.16:
       for i in range(5):
        x0=s0+(s1-s0)*(i+.2)/5;patch(q,i0+du,i1-du,x0,x0+(s1-s0)*.087,bump+.21,slate,bump+.08)
      else:patch(q,i0+du*1.8,i1-du*1.8,s0+dv*1.8,s1-dv*1.8,bump+.18,C([color,slate]),bump+.093)
     for i0 in [u+du*3,v-du*5]:
      for b0 in [p+dv*3,f-dv*6]:patch(q,i0,i0+du*2,b0,b0+dv*3,bump+.05,C([graph,alu,slate]),bump-.011)
