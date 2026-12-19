import bpy as b,json,math,numpy as np,itertools
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
s=b.context.scene;s.frame_set(820);O=b.data.objects
ships=[O[n] for n,*_ in json.loads(Path('positions-HM.json').read_text(encoding='utf-8-sig'))]
centre=ships[0].matrix_world.translation.copy();S=5000.
assert len(ships)==21 and ships[0].name=='Mothership'
# starboard and port; positions in the common moving reference frame
pairs=[
(6,7,410,1580,155),
(15,16,810,1360,155),
(8,17,1210,1140,155),
(5,14,480,900,45),
(2,4,900,680,45),
(3,12,480,240,-45),
(11,13,900,20,-45),
(9,19,450,-470,-115),
(10,18,850,-250,-115),
(20,21,1310,355,0)]
assert sorted(n for a,b0,*_ in pairs for n in (a,b0))==list(range(2,22))
# The model source applied these rolls and headings to vertex coordinates.
pose={1:(-6,-1),2:(-3,1.6),3:(4,-2),4:(-2,-.7),5:(13,2),6:(-9,1),7:(-5,-1.8),10:(-11,2.8),11:(9,-2.38),12:(8,1),13:(4,1.7),14:(-13,-2.2),15:(14,-1.4),16:(-10,3)}
for number,(a,b0,x,y,z) in enumerate(pairs,1):
 for n,side in [(a,1),(b0,-1)]:
  o=ships[n-1]
  o.location=(x*side,y,z)
  roll,yaw=pose.get(n-1,(0,0))
  mat=Matrix.Rotation(radians(yaw),3,'Z') @ Matrix.Rotation(radians(roll),3,'Y')
  o.rotation_euler=mat.inverted().to_euler()
  o['编队对位']='%02d'%number
  o['对舰编号']='%02d'%(b0 if n==a else a)
b.context.view_layer.update()
s['修订']='R2 · 三体舰队 · 对称编队'
s['修订说明']='母舰居中，十对舰艇沿航向对称排列，上下错层。'
def coords(ship):
 points=[]
 for o in [ship]+[x for x in ship.children if x.type=='MESH']:
  v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
  points.append((v.reshape((-1,3))@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation-centre))/S)
 return np.concatenate(points)

for i,o in enumerate(ships):
 v=coords(o)
 for k in range(3):
  if i==0:continue
 print('EXT',i+1, np.round(v.min(0),2), np.round(v.max(0),2))
 np.save('formationR2_%02d.npy'%(i+1),v.astype(np.float32))
