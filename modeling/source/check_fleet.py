import bpy as b,json,itertools
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
v=[o for o in s.objects if o.type=='MESH' and o.parent]
rows=[]
for o in v:
 p=o.matrix_world.translation-o.parent.matrix_world.translation
 rows.append([o.name,*[round(x/1000) for x in p]])
print(rows)
print(len(v),s.render.engine,s.view_settings.view_transform,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_end,len(b.utils.blend_paths()))
for pair in itertools.combinations(v,2):
 boxes=[[o.matrix_world@Vector(t) for t in o.bound_box] for o in pair]
 assert any(max(t[i] for t in boxes[k])<min(t[i] for t in boxes[1-k]) for k in range(2) for i in range(3))
for name in ['Stern','Top','Starboard','Dolly']:
 c=b.data.objects[name]
 pp=[world_to_camera_view(s,c,o.matrix_world@Vector(t)) for o in v for t in o.bound_box]
 print(name,[(round(min(p[i] for p in pp),3),round(max(p[i] for p in pp),3)) for i in range(2)])
for f in range(1,1801,15):
 s.frame_set(f)
 for o in v:assert (o.matrix_world.translation-o.parent.matrix_world.translation-o.location*5000).length<4
open('positions.json','w').write(json.dumps(rows))
