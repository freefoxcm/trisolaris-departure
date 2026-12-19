from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
def tree(q):
    return BVHTree.FromPolygons([q.matrix_world@p.co for p in q.data.vertices],[p.vertices[:] for p in q.data.polygons])
if not fleet:
    checks={p:tree(find('01',p)) for p in ['舱盖与卷盘','收缆层','检修梯','回油管']}
    obs=[find('01',p) for p in ['主臂 ·','前臂 ·','光学检测头','套筒棘轮']]
    for f in range(97,193):
        s.frame_set(f)
        for q in obs:
            Q=tree(q)
            for name,a in checks.items():
                if name=='回油管' and '主臂' in q.name:continue
                c=Q.overlap(a)
                if name=='回油管' and '套筒' in q.name:c=[(i,j) for i,j in c if q.data.polygons[i].vertices[0]>=360]
                if c:
                    hit=find('01',name)
                    print('CONTACT',f,name,q.name,len(c), [tuple(round(x,2) for x in hit.matrix_world@hit.data.polygons[j].center) for i,j in c[::max(len(c)//3,1)]],flush=True)
    print('end',flush=True)
