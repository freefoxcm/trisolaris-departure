import bpy as b,bmesh,sys,random,json,numpy as np,math
from math import sin,cos,tau,pi
from mathutils import Vector as V,Matrix
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene;o=s.objects['Mothership'];m=o.data
hull=s.objects['机库 · 开孔后的船壳和承重甲板']
me=hull.data;bm=bmesh.new();bm.from_mesh(me)
for f in bm.faces:
 if f.calc_area()<1e-9:f.verts[1].co.x+=.00036
bm.normal_update();bm.to_mesh(me);bm.free();me.update()
root=b.data.collections.new('00  /  中央航空甲板');s.collection.children.link(root)
def group(label):
 c=b.data.collections.new(label);root.children.link(c);return c
liftgroup=group('01  /  升降台 · 选中后 G Z')
hold=group('02  /  机库和井道')
light=group('03  /  机库照明')
flank=group('04  /  两舷外观件')
shots=group('05  /  检查机位')
ships=hold
R=random.Random(22);C=R.choice;U=R.uniform
M=list(m.materials)
def take(name):
 M.append(b.data.materials[name]);return len(M)-1
al,cu,pearl,patina,rub,ice,warm,red,och=[take(x) for x in ['切削铝','受热紫铜','复合陶瓷 · 亚白','氧化覆层','炭黑 · 密封胶','船坞冷光','钨丝工作灯','铁红 · 标线','铬黄 · 检修']]
ash,fog,iron,white,steel,mark,paint=65,66,67,29,21,39,43
src=(D/'yard.py').read_text(encoding='utf8')
exec(src[src.index('class Group:'):src.index('def run(name)')])
exec(src[src.index('def area('):src.index('def paint(')])
def run(name):exec(compile((D/name).read_text(encoding='utf8'),str(D/name),'exec'),globals())
def slab(x,y,w,d,z0,z1,k,c=0):box(x,y,(z0+z1)*.5,w,d,z1-z0,k,c)
def section(x,y,rows,k):
 g.loft([[(x+px,y+py,z) for px,py in corners(w,d,c)] for w,d,c,z in rows],k)
def band(x,y,z,r0,r1,a,e,thick,k,n):
 for j in range(n):
  arcs=[a+(e-a)*u/n for u in (j,j+1)]
  pts=[(x+r*cos(t),y+r*sin(t)) for r,t in [(r0,arcs[0]),(r1,arcs[0]),(r1,arcs[1]),(r0,arcs[1])]]
  g.loft([[(px,py,zz) for px,py in pts] for zz in (z,z+thick)],k)
def tick(a,c,w,h,k):
 z=a[2];u,v=c[0]-a[0],c[1]-a[1];l=math.hypot(u,v)
 x,y=-v*w*.5/l,u*w*.5/l
 g.loft([[(a[0]-x,a[1]-y,zz),(c[0]-x,c[1]-y,zz),(c[0]+x,c[1]+y,zz),(a[0]+x,a[1]+y,zz)] for zz in [z,z+h]],k)
def stroke(x,y,z,letter,w,d,width,k):
 segments={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg','L':'def','H':'bcefg','A':'abcefg'}
 for name,p,q in [('a',(0,1),(1,1)),('b',(1,1),(1,.5)),('c',(1,.5),(1,0)),('d',(1,0),(0,0)),('e',(0,0),(0,.5)),('f',(0,1),(0,.5)),('g',(0,.5),(1,.5))]:
  if name not in segments[letter]:continue
  p=V((x+p[0]*w,y+p[1]*d,z));q=V((x+q[0]*w,y+q[1]*d,z));v=(q-p).normalized()*(width*.56)
  tick(p+v,q-v,width,.026,k)
CY=451
run('bay_interior.py')
run('bay_lift.py')
run('bay_edges.py')
run('bay_details.py')
run('bay_save.py')
