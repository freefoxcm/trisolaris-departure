import bpy as b,bmesh,numpy as np,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
s=b.context.scene
s.frame_set(268)
o=s.objects['Mothership'];a=s.objects['01 · 主塔台（独立）'];c=s.objects['主塔台 · 后置承台']
assert a.parent==o and not any('舰背主造型' in g.name for g in o.vertex_groups)
dg=b.context.evaluated_depsgraph_get()
def tree(x):
 bm=bmesh.new();bm.from_mesh(x.evaluated_get(dg).data);bm.transform(x.matrix_world);t=BVHTree.FromBMesh(bm);bm.free();return t
ts={x:tree(x) for x in [o]+[v for v in o.children if v.type=='MESH']}
for obj,t in ts.items():
 if obj==a:continue
 n=len(ts[a].overlap(t))
 if n:print('contact',obj.name,n)
 if obj!=c:assert n==0
pts=[(x,y) for x in range(-51,52) for y in range(387,504)]
for x,y in pts:
 hit=ts[o].ray_cast((x,y,310),(0,0,-1))[0]
 assert hit and abs(hit.z-72)<.01,(x,y,hit)
 for obj,t in ts.items():
  if obj!=o and not obj.name.startswith('中部平台'):assert t.ray_cast((x,y,310),(0,0,-1),237.99)[0] is None,(obj.name,x,y)
for x in (-45.878,45.878):
 for y in [135.035,276.965]:
  base=ts[c].ray_cast((x,y,90),(0,0,-1))[0].z
  foot=ts[a].ray_cast((x,y,74),(0,0,1))[0].z
  print('foot',base,foot);assert 0<=base-foot<1
p=world_to_camera_view(s,s.camera,a.location)
print('screen',1280*p.x,720*(1-p.y),'clear samples',len(pts),flush=True)
if 'still' in sys.argv:
 sys.path.insert(0,str(D));from camera import gpu;gpu()
 s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=16
 s.render.filepath=str(D/'Mothership-01-Aft.png')
 b.ops.render.render(write_still=True)
