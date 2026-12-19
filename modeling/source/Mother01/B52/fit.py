from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from motion import *
from survey import find
from mathutils.bvhtree import BVHTree
isolate(('14','12','27'))
def tree(q,n=None):
    if q.data.shape_keys:q=q.evaluated_get(b.context.evaluated_depsgraph_get())
    return BVHTree.FromPolygons([q.matrix_world@p.co for p in q.data.vertices],[p.vertices[:] for p in q.data.polygons if not n or p.vertices[0]<n])
c08=find('27','玻璃夹层')
dogs=[o for o in ships['27'].children_recursive if '偏心压爪' in o.name]
assert len(dogs)==6
for fr in range(2341,2581,3):
    s.frame_set(fr)
    w0=tree(c08,4970)
    for ob in dogs:
        assert not tree(ob).overlap(w0),(fr,ob.name)
print('C08 80 frames x 6 dogs clear of front trim and glass',flush=True)
for k,period in [('14',range(2161,2341,12)),('12',range(520,1001,32))]:
    banks=[[o for o in ships[k].children_recursive if '热控活动叶 '+str(i)+'-' in o.name] for i in range(2)]
    for fr in period:
        s.frame_set(fr)
        for bank in banks:
            bodies=[tree(o) for o in bank]
            assert len(bodies)==(9 if k=='14' else 12)
            for i,q in enumerate(bodies):
                for p in bodies[:i]:assert not q.overlap(p),(k,fr,i)
    print('blade check',k,len(period),flush=True)
print('PASS')
