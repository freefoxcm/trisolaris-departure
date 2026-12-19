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
for ob in s.objects:
 if ob.type=='CAMERA' and ob.name in ['Dolly','Top','Starboard','Stern','Ventral']:
  print(ob.name,tuple(round(x,2) for x in ((ob.matrix_world.translation-centre)/S)),ob.data.lens,tuple(round(x,4) for x in ob.rotation_euler))
 if ob.type=='MESH' and not ob.parent and ob.dimensions.length>1000000:
  print(ob.name,tuple(round(x) for x in ((ob.matrix_world.translation-centre)/S)),round(ob.dimensions.length/S))
for i,o in enumerate(ships):
 p=coords(o);print(i+1,o.name,np.round(p.min(0),1),np.round(p.max(0),1),o.visible_camera,o.hide_render)
print(s.render.image_settings.file_format, s.cycles.device,s.view_settings.view_transform,s.render.use_compositing)
