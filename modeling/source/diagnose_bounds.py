import bpy as b,itertools
from mathutils import Vector
ships=[o for o in b.context.scene.objects if o.parent and o.type=='MESH']
for a,c in itertools.combinations(ships,2):
 boxes=[[o.location+Vector(v) for v in o.bound_box] for o in (a,c)]
 dims=[[(round(min(p[i] for p in box),2),round(max(p[i] for p in box),2)) for i in range(3)] for box in boxes]
 overlap=[min(z[i][1] for z in dims)-max(z[i][0] for z in dims) for i in range(3)]
 if min(overlap)>-3:print(a.name,c.name,overlap,dims)
