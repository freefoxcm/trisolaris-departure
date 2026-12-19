import bpy as b
s=b.context.scene
print(s.name,s.frame_current,s.render.fps,s.render.fps_base,s.render.use_compositing,s.compositing_node_group,s.render.use_motion_blur)
if s.compositing_node_group:print([a.name for a in s.compositing_node_group.nodes])
for o in s.objects:
 if o.type!='MESH' or not o.name.startswith('B47 · 右舷') or ('外弧' not in o.name and '快接' not in o.name):continue
 from collections import Counter
 c=Counter(p.material_index for p in o.data.polygons)
 print(o.name,[(m.name,c[i]) for i,m in enumerate(o.data.materials) if c[i] and m.name.startswith("B47")])
print('ROOT',s.objects['Mothership'].matrix_world)
