import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
for k,rx,ry in [('15',range(11,38,2),range(24,58,2)),('16',range(11,38,2),range(24,58,2)),('22',range(21,56,2),range(-65,-30,3)),('08',range(19,43,2),range(-62,-31,3)),('17',range(19,43,2),range(-62,-31,3))]:
    print(k,' '.join(map(str,rx)))
    o=fleetmap[k];T=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
    for y in ry:
        a=[]
        for x in rx:
            hit=T.ray_cast(V((x,y,120)),V((0,0,-1)))[0]
            a.append(str(round(hit.z,1)) if hit else '.')
        print(y,' '.join(a))
for k in ['06','07']:
    o=fleetmap[k]
    for q in o.children:
        if '体积尾焰' in q.name:
            xyz=[o.matrix_world.to_3x3()@q.matrix_local@p.co if False else o.matrix_world.to_3x3()@(q.matrix_local@p.co) for p in q.data.vertices[:24]]
            print(q.name,np.round(np.mean(xyz,axis=0),3),np.round(np.ptp(xyz,axis=0),3))
    for m in o.data.materials:
        if not m or not m.node_tree:continue
        for n in m.node_tree.nodes:
            if n.type in ['EMISSION','BSDF_PRINCIPLED']:
                e=n.inputs[1] if n.type=='EMISSION' else n.inputs['Emission Strength']
                if e.is_linked or e.default_value>.09:print(m.name,n.type,e.is_linked,round(e.default_value,2))
for q in r.children:
    if '右舷下层' in q.name and '外弧' in q.name:
        v=np.array([tuple(q.matrix_local@p.co) for p in q.data.vertices])
        t={f.vertices[0]:q.data.materials[f.material_index].name for f in q.data.polygons}
        for ids in parts(q):
            x=v[ids];c=x.mean(0)
            if 30<c[1]<65 and (len(ids)>63 or len(ids)==48 and ids[0]%13==0):
                print('rim',len(ids),t.get(ids[0]),np.round(c,2),np.round(np.ptp(x,axis=0),2))
for k in ['09','10','18','19']:
    for q in fleetmap[k].children:
        if '主机' in q.name or '辅机' in q.name:print(k,q.name,tuple(round(z,3) for z in q.location),tuple(round(z,3) for z in q.scale))
