from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
for k in ['06','07','09','10','18','19','01']:
    o=fleetmap[k]
    T=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
    for q in o.children:
        if '货运设备' in q.name or '液冷检修舱' in q.name:print(q.name,q.matrix_local)
        if '体积尾焰' in q.name and ('00' in q.name or k in ['06','07']):
            print(q.name,'axis',q.matrix_local.translation)
            A=np.array([tuple(q.matrix_local@v.co) for v in q.data.vertices])
            for j in [0,len(A)-16]:
                a=A[j:j+16];print(j,np.round(a.mean(0),3),np.round(np.ptp(a,axis=0),3))
            for m in q.data.materials:
                for n in m.node_tree.nodes:
                    if n.type in ('PRINCIPLED_VOLUME','EMISSION','BSDF_PRINCIPLED','VOLUME_SCATTER'):print(n.type,[(x.name,x.is_linked,x.default_value) for x in n.inputs if x.name in ['Strength','Density','Emission Strength']])
    if k in ['06','07']:
        print(k,o.matrix_world.to_3x3())
        for z in range(-8,10,2):
            row=[]
            for x in range(-24,26,3):
                q=T.ray_cast(V((x,-90,z)),V((0,1,0)))[0];row.append(str(round(q.y,1)) if q else '.')
            print(z,' '.join(row))
    if k=='01':
        q=find(k,'分瓣陶瓷环');print(q.name,[(i,m.name) for i,m in enumerate(q.data.materials)][:18])
        for q in o.children:
            if '右舷下层' in q.name and '外弧' in q.name:
                print(q.name,q.matrix_local.translation)
                from collections import Counter
                print(Counter(len(ids) for ids in parts(q)))
