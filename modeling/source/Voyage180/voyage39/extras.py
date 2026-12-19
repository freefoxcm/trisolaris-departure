import bpy as b, numpy as np
from collections import Counter
o=b.data.objects['Mothership'];s=b.context.scene
print('color',s.view_settings.look,s.view_settings.exposure,'fps',s.render.fps)
print('type',Counter(x.type for x in o.children_recursive))
for name in ['01 / 1 · 舷缘识别灯','右舷  /  弧翼 · 整体肩缘 1']:
 m=b.data.objects[name]
 for mod in m.modifiers:print('mod',name,mod.name,mod.type,getattr(mod,'width',None),mod.show_render)
 print(m.matrix_parent_inverse,m.data.shape_keys)
print('collections',[(c.name,c.hide_render) for c in b.data.collections if o in list(c.all_objects)])
print('status',[(x.name,x.hide_render,x.type) for x in o.children_recursive if x.type=='LIGHT'][:6])
print('v',b.data.version)
print('timeline',len(s.timeline_markers),'VSE',s.sequence_editor,'nodes',s.compositing_node_group)
print('mesh mat',(len(o.data.materials)), 'mods', Counter(k.type for x in o.children_recursive for k in x.modifiers))
