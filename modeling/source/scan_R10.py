import bpy as b,json,collections
from pathlib import Path
s=b.context.scene
def snap(o):
 return [o.name, o.type,o.parent.name if o.parent else '',[round(x,3) for x in o.location], [round(x,3) for x in o.scale],list(o.keys()),len(o.children_recursive),o.hide_render,[(c.type,c.name) for c in o.constraints], [g.name for g in o.users_collection],len(o.data.polygons) if o.type=='MESH' else 0]
import numpy as np,hashlib
r=s.objects['Mothership']
pts=[]; hashes={}
for o in [r]+list(r.children_recursive):
 if o.type!='MESH' or o.hide_render:continue
 q=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',q)
 pts.append(q.reshape((-1,3))@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation))
 hashes[o.name]=hashlib.sha256(q.tobytes()).hexdigest()
p=np.concatenate(pts)
print('Mother',p.min(0),p.max(0),np.ptp(p,axis=0),s.get('修订'),flush=True)
print('Cameras',[(o.name,o.parent.name if o.parent else '') for o in s.objects if o.type=='CAMERA'][-12:])
data=dict(meshHashes=hashes,size=np.ptp(p,axis=0).tolist(),scene=list(s.keys()),collections=[[g.name,len(g.objects),g.hide_render] for g in b.data.collections],objects=[snap(o) for o in s.objects],anims=[[o.name,o.animation_data.action.name if o.animation_data.action else '-'] for o in s.objects if o.animation_data],mats=[m.name for m in b.data.materials if m.node_tree and m.node_tree.animation_data],world=s.world.name)
Path('R10-'+Path(b.data.filepath).stem+'.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
