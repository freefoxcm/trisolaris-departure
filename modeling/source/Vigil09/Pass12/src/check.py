from pathlib import Path
import bpy as b,bmesh,json,sys,numpy as np
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1];s=b.context.scene
root=next(o for o in s.objects if o.get('舰号')=='24')
v={'Blender':b.app.version_string,'scene':s.name,'engine':s.render.engine,'color':s.view_settings.view_transform,'look':s.view_settings.look,'exposure':s.view_settings.exposure,'motionBlur':s.render.motion_blur_shutter,'samples':s.cycles.samples,'assets':list(b.utils.blend_paths()),'libraryCount':len(b.data.libraries),'lights':0,'meshes':{},'cuts':[]}
a=[];T=0;hard=[];jets={}
for o in root.children:
 if o.type=='LIGHT':v['lights']+=1
 if o.type!='MESH':continue
 a.extend([list(o.matrix_world@V(p)) for p in o.bound_box])
 if o.users_collection[0].name.startswith('24   /   H'):
  node=next(n for n in o.data.materials[0].node_tree.nodes if n.label=='沿负 Y 流动')
  jets[o.name]=(node,[])
 elif not o.display_type=='WIRE':hard.extend([list(o.matrix_world@V(p)) for p in o.bound_box])
 bm=bmesh.new();bm.from_mesh(o.data)
 r={'points':len(bm.verts),'faces':len(bm.faces),'boundaries':sum(e.is_boundary for e in bm.edges),'nonmanifoldEdges':sum(not e.is_manifold for e in bm.edges),'nonmanifoldVertices':sum(not e.is_manifold for e in bm.verts),'winding':sum(not e.is_contiguous for e in bm.edges),'degenerate':sum(f.calc_area()<1e-9 for f in bm.faces)}
 T+=r['faces'];bm.free()
 if any(list(r.values())[2:]):print('ISSUE',o.name,r,flush=True)
 v['meshes'][o.name]=r
v['size_m']=np.ptp(a,axis=0).tolist();v['bounds']=[np.min(a,axis=0).tolist(),np.max(a,axis=0).tolist()];v['baseFaces']=T
v['physical_size_m']=np.ptp(hard,axis=0).tolist()
v['position_m']=list(root.matrix_world.translation-s.objects['Mothership'].matrix_world.translation)
prev='';cams=[]
for f in range(1,s.frame_end+1):
 s.frame_set(f);c=s.camera
 if c.name!=prev:v['cuts'].append([f,c.name,c.data.lens,c.data.dof.aperture_fstop]);prev=c.name
 assert c.data.dof.use_dof and abs((c.location).length-c.data.dof.focus_distance)<170 and np.isfinite(np.asarray(c.matrix_world)).all()
 cams.append(tuple(c.location))
 for node,offsets in jets.values():
  offsets.append(round(node.inputs[1].default_value[1],4))
v['distinctPositions']=len(set(cams))
v['flow_states']={k:len(set(steps)) for k,(n,steps) in jets.items()};assert len(jets)==3 and min(v['flow_states'].values())==228
print({k:j for k,j in v.items() if k!='meshes'},flush=True)
(D/'check.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
