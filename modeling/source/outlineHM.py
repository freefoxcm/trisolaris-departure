import bpy as b,json,math,numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
s=b.context.scene;s.frame_set(820);O=b.data.objects
ships=[O[n] for n,*_ in json.loads(Path('positions-HM.json').read_text(encoding='utf-8-sig'))]
centre=ships[0].matrix_world.translation.copy();S=5000.
def coords(ship):
 points=[]
 for o in [ship]+[x for x in ship.children if x.type=='MESH']:
  v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
  points.append((v.reshape((-1,3))@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation-centre))/S)
 return np.concatenate(points)

a=np.arange(76)*2.3999632;t=np.linspace(-.997,.997,len(a));v=np.sqrt(1-t*t)
D=np.array([v*np.cos(a),v*np.sin(a),t]).T
ans=[]
for ship in ships:
 p=coords(ship)
 dirs=D/np.maximum(1,np.ptp(p,axis=0))
 ans.append(p[np.argmax(p@dirs.T,axis=0)])
np.save('outlineHM.npy',np.array(ans))
