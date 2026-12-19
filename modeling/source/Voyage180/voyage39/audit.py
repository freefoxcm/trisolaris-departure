import bpy as b,numpy as np
from pathlib import Path
s=b.context.scene
o=b.data.objects['Mothership']
print('scene',s.name,len(s.objects),s.frame_current,s.render.engine,s.view_settings.view_transform,s.unit_settings.scale_length)
print('root',o.name,len(o.children_recursive),o.matrix_world, o.scale, o.parent,len(o.modifiers))
for mesh in [o]+list(o.children_recursive):
 if '舷缘识别灯' in mesh.name or ('右舷' in mesh.name and '弧翼' in mesh.name):print('object',mesh.name,len(mesh.data.loop_triangles),len(mesh.modifiers),mesh.data.users,mesh.parent.name,mesh.hide_render)
print('col',[(c.name,len(c.objects)) for c in o.users_collection])
print('mats',[(i,a.name,a.users,len(a.node_tree.nodes) if a and a.node_tree else 0) for i,a in enumerate(o.data.materials) if i in (0,7,19,21,22,29,30,31,44,46,47,50,51,66,74,75)])
print('shared',[(u.name,u.data.users) for u in [o]+list(o.children_recursive) if u.type=='MESH' and u.data.users>1][:20])
print('image',[(i.name,i.filepath, bool(i.packed_file)) for i in b.data.images][:12])
print('views',len(s.view_layers),s.camera,'parent', o.parent, 'world',s.world,'lights',[(u.name,u.data.type,u.data.energy) for u in s.objects if u.type=='LIGHT'][:8])
print('deps',len(b.data.libraries),'others',len(b.data.scenes))
s.frame_set(1)
j=0
for u in [o]+list(o.children_recursive):
 if u.type!='MESH' or u.hide_render or any(x in u.name for x in ['尾流','焰','尾迹','雾','辉光体','光晕','尾羽','尾喷光','光束','羽流']):continue
 m=u.data
 if j<=1322540<j+len(m.loop_triangles):
  i=1322540-j;print('deck',u.name,j,len(m.vertices),len(m.polygons),m.loop_triangles[i].polygon_index, m.loop_triangles[i+1].polygon_index, len(m.polygons[m.loop_triangles[i].polygon_index].vertices),u.matrix_world)
 if j<=998428<j+len(m.loop_triangles):print('beacon',u.name,u.matrix_world)
 j+=len(m.loop_triangles)
print('sum',j,'end')
