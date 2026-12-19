import bpy as b,bmesh,numpy as np,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
s=b.context.scene;o=s.objects['Mothership'];m=o.data
target=D/'Mothership-01-OpenDeck.blend'
if 'build' in sys.argv:
 group=next(g for g in o.vertex_groups if '辅助塔楼' in g.name)
 ids={v.index for v in m.vertices if any(g.group==group.index for g in v.groups)}
 bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
 drop=set(bm.verts[i] for i in ids);q=list(drop)
 while q:
  v=q.pop()
  for e in v.link_edges:
   u=e.other_vert(v)
   if u not in drop:q.append(u);drop.add(u)
 p=np.array([list(v.co) for v in drop])
 print('auxiliary tower',len(drop),p.min(0),p.max(0))
 assert 3828<=len(drop)<3900 and (p.min(0)>[-71,509,70]).all() and (p.max(0)<[-9,629,131]).all()
 bmesh.ops.delete(bm,geom=list(drop),context='VERTS')
 bm.to_mesh(m);bm.free();m.update()
 o.vertex_groups.remove(group)
 s['修订']='保留后移的主塔台和两座圆形升降台，移除前方辅助塔楼及其底座。'
assert not any('辅助塔楼' in g.name for g in o.vertex_groups)
assert (s.objects['01 · 主塔台（独立）'].location-__import__('mathutils').Vector((0,206,82))).length<.001
bm=bmesh.new();bm.from_mesh(m)
print('nonmanifold',sum(not e.is_manifold for e in bm.edges),'zero area',sum(f.calc_area()<1e-9 for f in bm.faces))
assert not any(not e.is_manifold for e in bm.edges)
tree=BVHTree.FromBMesh(bm);bm.free()
def height(x,y):
 h=tree.ray_cast((x,y,155),(0,0,-1))[0]
 return h.z if h else -999
samples=np.array([[x,y,height(x,y)] for x in range(-71,-9) for y in range(510,629)])
print('surface',np.unique(samples[:,2].round(2),return_counts=True)[0][:22],samples[:,2].min(),samples[:,2].max())
for x,y in [(24,336),(28,590)]:print('lift',x,y,height(x,y));assert 72.9<height(x,y)<73.3
for x in (-70,-63,-57,-45,-27,-16,-10): print(x,[round(height(x,y),2) for y in (510,520,542,546,556,584,611,620,628)])
if 'build' in sys.argv:
 assert not target.exists()
 b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True)
if 'check' in sys.argv:
 assert Path(b.data.filepath)==target
 sys.path.insert(0,str(D));from camera import gpu;gpu()
 s.frame_set(268);s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=16
 s.render.filepath=str(target.with_suffix('.png'))
 b.ops.render.render(write_still=True)
