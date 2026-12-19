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


print('spacing')
print("mother",ships[0].matrix_world)
for i,o in enumerate(ships):
 pts=coords(o)-np.array(o.location)
 print(i+1,o.name,np.round(pts.min(0)),np.round(pts.max(0)),list(o.rotation_euler),list(o.scale),[p.name for p in o.children if p.type=='LIGHT'][:1])
print("suns",[(o.name,list(o.location)) for o in s.objects if o.type=='LIGHT' and o.parent==ships[0].parent][:6])
for f in (1,300,600,820,1020,1220,1500,1800):
 s.frame_set(f)
 print(f, list((s.camera.matrix_world.translation-ships[0].matrix_world.translation)/S))
for o in s.objects:
 if o.type=='MESH' and not o.parent and o.dimensions.length>800000:
  print(o.name,(o.matrix_world.translation-centre)/S,o.dimensions/S)
