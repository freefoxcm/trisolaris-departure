import bpy as b,bmesh,json,math,sys
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene
assert not b.utils.blend_paths()
import numpy as np
from collections import Counter
streams=[m for m in b.data.materials if m.name.startswith('08 光导')]
assert len(streams)==6
def timing(m):
 vals=[]
 for f in range(1,s.frame_end+1):
  s.frame_set(f)
  vals.append(m.node_tree.nodes['Clock'].outputs[0].default_value)
 times=np.asarray(vals)
 err=np.abs(times-(m['起始相位']+np.arange(s.frame_end)/(m['脉冲周期_秒']*s.render.fps)))
 print('CLOCK',m.name,times[0],times[-1],max(err))
 assert max(err)<.00002 and min(np.diff(times))>0
 return [m['脉冲周期_秒'],m['峰值'],float(max(err))]
clocks={m.name:timing(m) for m in streams}
parts=[o for c in s.collection.children if c.name.startswith('08  ') for o in c.objects if o.type=='MESH']
data={}
pts=[]
for o in parts:
 bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
 row=dict(faces=len(bm.faces),boundary=sum(1 for e in bm.edges if not e.is_manifold),flipped=sum(1 for e in bm.edges if not e.is_contiguous),zero=sum(1 for f in bm.faces if f.calc_area()<.00000001),loose=sum(1 for v in bm.verts if not v.link_edges))
 data[o.name]=row;pts.extend([V(pt) for pt in o.bound_box])
 if sum(list(row.values())[1:]):print(o.name,row)
 bm.free()
dims=[round(max(p[i] for p in pts)-min(p[i] for p in pts),2) for i in range(3)]
assert not b.data.libraries and not any(i.filepath and not i.packed_file for i in b.data.images)
assert all(p.endswith('Keel-R3.blend') for p in b.utils.blend_paths())
print('MESHES',len(parts),dims,'FACES',sum(o['faces'] for o in data.values()))
from bpy_extras.object_utils import world_to_camera_view
camset=[];clips=[]
for f in range(1,s.frame_end+1):
 s.frame_set(f)
 if s.camera.name not in camset:camset.append(s.camera.name)
 if f>=133:
  for pos in [(0,0,158),(-4,0,-281),(-102,0,0),(102,0,0)]:
   v=world_to_camera_view(s,s.camera,V(pos))
   if min(v.x,1-v.x,v.y,1-v.y)<.009:clips.append([f,pos,round(v.x,4),round(v.y,4)])
print('SHOTS',camset,'FRAME MARGINS',len(clips),clips[:3])
result=dict(clocks=clocks,blender=b.app.version_string,engine=s.render.engine,transform=s.view_settings.view_transform,look=s.view_settings.look,samples=s.cycles.samples,fps=s.render.fps,frames=s.frame_end,extent_m=dims,meshes=data,shots=camset,edgeAlerts=clips)
(D/'inspection.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
