import bpy as b,json,itertools,math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
s=b.context.scene
ships=[o for o in s.objects if o.parent and o.type=='MESH']
assert len(ships)==21
data=json.load(open('positions.json'))
v={n:[x,y,z] for n,x,y,z in data}
for o in ships:
 assert v[o.name]==[round(x*5) for x in o.location]
 assert all(math.isfinite(x) for p in o.data.vertices for x in p.co)
boxes={o.name:[o.matrix_world@Vector(p) for p in o.bound_box] for o in ships}
for A,B in itertools.combinations(boxes.values(),2):
 assert any(max(p[i] for p in A)<min(p[i] for p in B) or max(p[i] for p in B)<min(p[i] for p in A) for i in range(3))
for name in ['Dolly','Top','Stern','Starboard','Ventral']:
 c=b.data.objects[name]
 pp=[world_to_camera_view(s,c,p) for n,pts in boxes.items() if name!='Ventral' or n=='Mothership' for p in pts]
 print(name,[(round(min(p[i] for p in pp),3),round(max(p[i] for p in pp),3)) for i in range(2)])
print('main camera',s.camera.name,s.render.engine,s.view_settings.view_transform,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_end,s.cycles.samples,len(b.utils.blend_paths()))
print('ship meshes',len(ships),'faces',sum(len(o.data.polygons) for o in ships))
for f in range(1,1801,15):
 s.frame_set(f)
 for o in ships:assert (o.matrix_world.translation-o.parent.matrix_world.translation-o.location*5000).length<4
print('120 timeline checks passed')
