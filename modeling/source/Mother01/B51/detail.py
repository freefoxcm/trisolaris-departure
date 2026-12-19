from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from scene51 import *
for k,o in ships.items():
    print(k,[(a.name,len(a.data.materials)) for a in o.children_recursive if a.type=='MESH' and ('尾焰' in a.name or '喷流' in a.name)][:2],[(q.name,round(q.data.energy,1)) for q in o.children_recursive if q.type=='LIGHT' and ('离子' in q.name or '喷' in q.name or '推进' in q.name or '尾' in q.name)][:2])
for o in r.children_recursive:
    if o.type=='LIGHT' and (o.matrix_world.translation-V((408,85,-98))).length<30:print('near',o.name,o.data.type,o.data.energy,o.data.color[:],val(o.matrix_world.translation),look(o))
    if o.type=='MESH' and ('卷盘' in o.name or '检修' in o.name or '插头' in o.name):
        print(o.name,val(o.matrix_world.translation))
        if '舱盖与卷盘' in o.name:
            import numpy as np
            for i,m in enumerate(o.data.materials):
                ar=np.array([tuple(o.matrix_world @ p.center) for p in o.data.polygons if p.material_index==i])
                if ar.size:print(m.name,ar.min(axis=0).round(2),ar.max(axis=0).round(2))
for n in s.compositing_node_group.nodes:
    if n.type=='GLARE':print([(i.name,val(i.default_value)) for i in n.inputs if hasattr(i,'default_value')])
for m in b.data.materials:
    if m.node_tree and ('离子焰' in m.name or '等离子芯' in m.name) and ('01 /' in m.name or m.name.startswith('B47')) and '.' not in m.name:
        print(m.name,[(n.name,n.type,[(i.name,val(i.default_value) if not i.is_linked else i.links[0].from_node.name) for i in n.inputs if i.enabled and hasattr(i,'default_value')][:5]) for n in m.node_tree.nodes])
print('emitters',[(m.name,m.users) for m in b.data.materials if m.node_tree and any(n.type=='EMISSION' or n.type=='BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value>0 for n in m.node_tree.nodes) and not any(a in m.name for a in ('B48','离子焰','B50','B49'))][:90])
for k in ('01','05','06','08','16','19','22'):
    if k not in ships:continue
    q=ships[k];print('anim',k,q.animation_data is not None,[(c.name,c.type) for c in q.constraints],[(o.name,o.animation_data is not None) for o in q.children_recursive if o.animation_data][:6])
