import bpy as b,bmesh,numpy as np,math,random,sys
from pathlib import Path
from mathutils import Matrix,Vector as V
from math import cos,sin,tau,pi
D=Path(__file__).resolve().parent
exec((D/'layout_scan.py').read_text(encoding='utf8').split('for i,g0')[0])
s.frame_set(268);lift=b.context.view_layer.objects.active
assert lift.name.startswith('L01') and o.vertex_groups[5].name.startswith('05')
def erase(me,mask):
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(mask).tolist()],context='VERTS')
 bm.to_mesh(me);bm.free();me.update()
def update(me,q):
 me.vertices.foreach_set('co',np.ascontiguousarray(q,'f').ravel());me.update()
# Move complete connected components. Never split fasteners or inset markings.
q=p.copy()
def reposition(mask,old,new,factor=(1.,1.,1.)):
 a=mask[idx];q[a]=(p[a]-old)*factor+new
 return mask.sum()
for xc,yc,newY in [(24,336,341),(28,590,561)]:
 mask=(gid==6)&(abs(x-xc)<39.1)&(abs(y-yc)<44.1)&(lo[:,2]>71.99)&(hi[:,2]<73.35)
 assert reposition(mask,(xc,yc,72),(0,newY,72),(.80,.80,.80))==210
# Maintain left and right parking delineations, class labels and physical support.
purge=np.zeros(len(cnt),bool)
apron=sel&(gid==5)
for side in (-1,1):
 A=apron&(x*side>0)
 old=[330,414,496,564] if side<0 else [317,387,482,576]
 for j,y0 in enumerate(old):
  x0=side*(207 if j==3 else 202)
  station=331+80*j
  mask=A&(abs(x-x0)<20.77)&(abs(y-y0)<26.1)
  assert reposition(mask,(x0,y0,72),(side*204,station,72)) in (16,21)
  purge|=mask&(rad[:,0]>2)&(rad[:,0]<6)&(z>72.8)
  # Match the curved apron marks to the new rows while retaining minor wear.
  wheels=(gid==5)&(x*side>0)&(ax<175)&(z>72.65)&(z<72.69)&(y>y0-39)&(y<y0+7)
  reposition(wheels,(0,y0,0),(0,station,0))
 for y0,newY in [(408,411),(510,491)]:
  mask=A&(abs(ax-239)<13.1)&(abs(y-y0)<26)
  assert reposition(mask,(side*239,y0,72),(side*245,newY,72),(.92,.84,1))==7
 for y0,newY in [(361,411),(481.8,491)]:
  mask=A&(abs(ax-283)<1)&(abs(y-y0)<13.1)
  assert reposition(mask,(side*283,y0,72),(side*283,newY,72))==8
purge|=apron&(abs(x-283)<1)&(abs(y-391.2)<13.1)
assert purge.sum()==13
# Keep the long port runway and its own threshold. Set the shared paint and inset lights to the same stations.
for width,depth,ymin,offset in [(.72,5.85,218,9),(7.72,2.81,218,-33),(45,.19,218,9),(.53,.6,218,15),(.49,2.3,218,-3)]:
 spec=(gid==5)&(ax<180)&(ax>83)&(z>72.55)&(y>ymin)&(abs(rad[:,0]-width)<.01)&(abs(rad[:,1]-depth)<.01)
 left=spec&(x<0);right=spec&(x>0)
 q[left[idx],1]+=offset
 assert sorted(np.round(y[left]+offset,1))[-right.sum():]==sorted(np.round(y[right],1))
 if width in [.72,.53]:
  target={round(float(y[u]),1):u for u in np.where(right)[0]}
  convert={i:target[round(float(y[i]+offset),1)] for i in np.where(left)[0] if round(float(y[i]+offset),1) in target}
  starts=np.empty(len(m.polygons),'i');m.polygons.foreach_get('loop_start',starts)
  vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
  mi=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',mi)
  labels=idx[vi[starts]]
  for i,j in convert.items():mi[labels==i]=mi[np.flatnonzero(labels==j)[0]]
  m.polygons.foreach_set('material_index',mi)
update(m,q);erase(m,purge[idx])
o.vertex_groups[5].name='05 · 跑道标线、空机位与格栅'
o.vertex_groups[6].name='06 · 圆标平台及舷侧细节'
# Clear the old offset service markings. Retain the two short handrails as a symmetrical pair.
st=s.objects['精修 / 系留点与踏步'];st.name='中线 / 成对检修护栏'
ps,ids,ls,hs,cs=parts(st.data)
sideparts=abs(ps[:,0])>100
assert not np.any((ls[:,0]<100)&(hs[:,0]>100))
for y0,f in [(376.6,-1),(487.5,1)]:
 pad=(abs(ps[:,1]-y0)<8)&~sideparts
 assert pad.sum()==160
 ps[pad,1]+=451-y0
 ps[pad,0]=f*(abs(ps[pad,0])-.5)
update(st.data,ps);erase(st.data,sideparts)
b.data.objects.remove(s.objects['停机坪 / 空泊位与低平系留点'],do_unlink=True)
ships=b.data.collections.new('06  /  甲板泊位及检修标记');b.data.collections['00  /  中央航空甲板'].children.link(ships)
code=(D/'bay.py').read_text(encoding='utf8')
exec(code[code.index('R=random'):code.index("run('bay_interior.py')")])
# Individual surfaces use the same muted anti-slip finish, distinct serial and wear marks.
for side in [-1,1]:
 for j,y0 in enumerate((331,411,491,571),1):
  x0=side*204
  slab(x0,y0,30.44,45.2,72.69,72.779,26,3.92)
  for u in [-1,1]:
   for d in [-1,1]:
    xx=x0+u*12.47;yy=y0+16.73*d
    tick((xx,yy,72.775),(xx-5.47*u,yy,0),.61,.052,mark)
    tick((xx,yy,72.775),(xx,yy-d*6.31,0),.61,.052,mark)
    xx-=1.64*u;yy-=1.77*d
    line((xx,yy,72.76),(xx,yy,72.83),.79,iron,12)
    line((xx,yy,72.8),(xx,yy,72.9),.31,steel,8)
   for v in (-4,0,4):
    slab(x0+13.67*u,y0+v,1.14,2.81,72.768,72.86,iron,.17)
    slab(x0+13.67*u,y0+v,.57,2.16,72.84,72.901,6 if not v else steel,.11)
   tick((x0+u*2,y0+3,72.776),(x0+u*7.24,y0+3,0),.52,.049,19)
   tick((x0,y0+3+u*2,72.776),(x0,y0+3+u*7.2,0),.52,.049,19)
  stroke(x0-5.48,y0-11.91,72.781,'0',4.35,6.94,.82,mark)
  stroke(x0+1.13,y0-11.91,72.781,str(j),4.35,6.94,.82,mark)
  for n in range(21):
   x1=x0+U(-10.4,10.4);y1=y0+U(-13.4,12.8)
   tick((x1,y1,72.78),(x1+U(-.19,.19),y1+U(.68,3.7),0),U(.039,.16),.013,38)
  # Flush guidance strips only, with a clear walkway between runway and stands.
  for u in (-1,1):
   tick((side*176.5,y0+u*5,72.022),(side*182.8,y0+u*5,0),.46,.04,paint)
  # Each painted berth remains individually selectable.
  name=('左舷' if side<0 else '右舷')+' / 空机位 %02d · 系留点与标记'%j
  piece=g.end(name,.01);piece.data.transform(Matrix.Translation((-x0,-y0,-72)));piece.location=(x0,y0,72)
 # Matched hatches in the gaps between paired stands
 for y0 in [371,531]:
  x0=side*204
  slab(x0,y0,11,6.3,71.96,72.16,iron,1.07)
  for d in [-1,1]:
   slab(x0+2.6*d,y0,4.92,5.54,72.14,72.29,30,.52)
   slab(x0+3.07*d,y0,1.6,.68,72.265,72.34,steel,.11)
 # Side maintenance covers, leave the passages beside them free.
 for y0 in [411,491]:
  x0=side*245
  for d in [-1,1]:
   box(x0+d*12.74,y0,72.48,.63,43.44,.25,ash,.18)
   for j in range(5):
    slab(x0+d*12.74,y0+(j-2)*9,1.03,2.61,72.59,72.75,steel,.19)
  for j in range(3):
   slab(x0,y0+(j-1)*3.11,8.81,1.31,72.412,72.49,41,.2)
 # Frame the central run without introducing more equipment or extending into the lift.
 for y0 in [341,561]:
  for d in [-1,1]:
   tick((side*35.52,y0+d*31,72.011),(side*35.52,y0+d*18,0),.41,.035,19)
   for u in range(3):
    slab(side*40.55,y0+d*(21+3.33*u),2.73,1.18,71.99,72.08,ash,.11)
  for d in [-1,1]:
   slab(side*35,y0+d*10,1.48,2.8,71.99,72.1,iron,.18)
   slab(side*35,y0+d*10,.71,1.88,72.09,72.19,6,.18)
g.end('成对检修盖及低平引导标记',.012)
b.data.orphans_purge(do_recursive=True)
s['修订']='整列版 · 中线三平台，双跑道，左右对称四排空机位。'
s['甲板说明']='L01 为独立升降台。前后圆标平台固定。两侧空机位各 4 个，大检修盖和格栅各 2 组。外缘四件为静态外观模型。'
note=b.data.texts['00 · L01 操作']
note.write('\n甲板布置\n中心线上的 L01 是独立升降台，圆标平台是两块固定甲板。两舷空机位从舰尾向舰艏编号 01 至 04，编号相同的左右泊位位于同一横排。没有停放舰载机。\n')
s.camera=s.objects['03 · 近地轨道']
b.ops.object.select_all(action='DESELECT');lift.select_set(True);b.context.view_layer.objects.active=lift
b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
target=D/'Mothership-01-Deck.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True)
