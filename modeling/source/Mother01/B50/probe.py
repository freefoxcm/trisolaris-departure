from pathlib import Path
import sys,json,collections
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
def xyz(q):
    a=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def mm(p):return list(np.round(p.min(0),2))+list(np.round(p.max(0),2))
def mat(q):
    ids=np.empty(len(q.data.polygons),'i');q.data.polygons.foreach_get('material_index',ids)
    return [(q.data.materials[i].name,n) for i,n in collections.Counter(ids).most_common() if q.data.materials[i]]
def bounds(q,R):
    return np.array([tuple(R@V(p)) for p in q.bound_box])
for k,o in sorted(fleetmap.items()):
    if k in ['20','21','24','25','26','27']:continue
    a=xyz(o);print(k,'S',tuple(round(x,4) for x in o.scale), 'local',mm(a),'rot',tuple(round(x,3) for x in o.rotation_euler),flush=True)
    with (w/(k+'.txt')).open('w',encoding='utf8') as f:
        print('BASE',k,mm(a),mat(o),file=f)
        for q in o.children_recursive:
            if q.type!='MESH' or q.hide_render:continue
            T=o.matrix_world.inverted()@q.matrix_world
            print(q.name,mm(bounds(q,T)),mat(q)[:5],file=f)
        if k in ['01','09','10','18','19']:continue
        T=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
        for d0 in [1,-1]:
            print('top' if d0>0 else 'bottom',file=f)
            for y in np.arange(round(a[:,1].min()/5)*5,round(a[:,1].max()/5)*5+1,5 if k=='06' else 10):
                row=[]
                for x in np.arange(0,round(a[:,0].max()+1),4 if k in ['06','07'] else 8):
                    v=T.ray_cast(V((x,y,d0*200)),V((0,0,-d0)))[0]
                    row.append(str(round(v.z)) if v else '-')
                print(int(y),' '.join(row),file=f)
    if k in ['06','07','02']:
        matids={p.vertices[0]:p.material_index for p in o.data.polygons}
        with (w/(k+'parts.txt')).open('w',encoding='utf8') as f:
            for ids in parts(o):
                p=a[ids]
                print(ids[0],ids[-1],len(ids),o.data.materials[matids.get(ids[0],0)].name,*mm(p),file=f)
    if k in ['09','10','18','19']:
        for q in o.children:
            if q.type=='MESH' and '货运设备' in q.name:
                M=o.matrix_world.inverted()@q.matrix_world
                p=xyz(q)@np.array(M.to_3x3()).T+np.array(M.translation)
                with (w/(k+'parts.txt')).open('w',encoding='utf8') as f:
                    for ids in parts(q):print(ids[0],ids[-1],len(ids),*mm(p[ids]),file=f)
