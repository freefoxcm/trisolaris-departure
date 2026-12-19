import bpy as b, bmesh, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
exec(Path('yard_LE.py').read_text(encoding='utf8').split('# Static sci-fi')[0])
def signature(o):
 return [tuple(tuple(v.co) for v in o.data.vertices if any(g.group==k for g in v.groups)) for k in range(8)]
r={}
for i in (5,6,7,14,15,16):
 o=vessels[i]
 r[o.name]=signature(o)
 inv=axes(i).inverted()
 center=[21.3,21.4,24.3][(i-5)%9]-(.65 if i>10 else 0)
 co=[inv@v.co for v in o.data.vertices]
 group=[max([g.group for g in v.groups]+[-1]) for v in o.data.vertices]
 deck=[list(f.vertices) for f in o.data.polygons if group[f.vertices[0]]<8 or (group[f.vertices[0]]>=8 and max(co[j].z for j in f.vertices)<12.7 and min(co[j].y for j in f.vertices)<-51)]
 decktree=BVHTree.FromPolygons(co,deck)
 def gap(x,y,z):
  hit,_,_,_=decktree.ray_cast((x,y,90),(0,0,-1))
  return round(z-hit.z,2)
 slope=[.492,.475,.907][(i-5)%9]-(.044 if i>10 else 0)
 depth=[3.61,1.82,2.64][(i-5)%9]
 print(i+1,'hatch',[gap(center+x,-42.15-5.96-1.29*1.53-.118,13-1.53+1.29*.118) for x in [-3.2,-2,-1,0,1,2,3]],'side',[gap(center+5.72+slope*(.898+depth)+.134,-42.15+y,13-(.898+depth)+slope*.134) for y in [-3,0,3]])
b.ops.wm.open_mainfile(filepath=str(Path('Keel-LC.blend').resolve()))
for name,info in r.items():
 assert info==signature(b.data.objects[name]),name
print('All groups 0..7 retained on six hulls')
