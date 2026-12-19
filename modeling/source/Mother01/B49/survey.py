import bpy as b,numpy as np,sys,math
from mathutils import Vector as V,Matrix
from pathlib import Path
from collections import defaultdict
s=b.context.scene
d=Path(__file__).resolve().parent
w=d.parents[1]/'work'/'B49'
r=s.objects['Mothership']
fleet='Keel' in __import__('pathlib').Path(b.data.filepath).name
fleetmap={str(o['舰号']).zfill(2):o for o in r.parent.children if o.type=='MESH'}
def find(k,pat):
    li=[q for q in fleetmap[k].children_recursive if pat in q.name]
    assert len(li)==1,(k,pat,[q.name for q in li])
    return li[0]
def parts(o):
    m=o.data;g=defaultdict(list)
    for edge in m.edges:
        a,b=edge.vertices
        g[a].append(b);g[b].append(a)
    seen=set()
    for j in range(len(m.vertices)):
        if j in seen:continue
        stack=[j];ids=[]
        while stack:
            a=stack.pop()
            if a in seen:continue
            seen.add(a);ids.append(a);stack.extend(g[a])
        yield sorted(ids)
def rel(k,q):
    return Matrix.Translation(-fleetmap[k].matrix_world.translation)@q.matrix_world
def log(k,q,tag):
    M=rel(k,q)
    v=np.array([tuple(M@p.co) for p in q.data.vertices])
    mat={f.vertices[0]:f.material_index for f in q.data.polygons}
    with (w/(tag+'.txt')).open('w',encoding='utf8') as f:
        for ids in parts(q):
            x=v[ids];p=x.mean(0);l=x.min(0);h=x.max(0)
            print(ids[0],ids[-1],len(ids),q.data.materials[mat.get(ids[0],0)].name.split('/')[-1].strip(),*[' '.join('%.3f'%a for a in t) for t in [p,h-l,l,h]],file=f)
if __name__=='__main__':
    for k in ['01','20','21','26','27']:
        target=fleetmap[k]
        print(k,target.matrix_world)
        for q in target.children_recursive:
            if k=='01' and not ('舱盖与卷盘' in q.name or '翻盖灯' in q.name):continue
            if q.type=='LIGHT' and k=='26' and not (10<rel(k,q).translation.y<140):continue
            if q.type=='FONT' and k=='26' and (abs(rel(k,q).translation.y-78)>65):continue
            print(k,q.name,tuple(round(a,2) for a in rel(k,q).translation),tuple(round(a,2) for a in q.dimensions),q.data.users if q.data else 0)
    for k,pat,tag in [('01','舱盖与卷盘','bay'),('20','舷缘识别灯','lamp'),('20','1 · 值守检修盖','case'),('21','Radar.21','radar'),('21','Array.21','array'),('26','半开的滑门','gate'),('26','接头、锁扣','bottles'),('27','半开气闸','eva'),('27','气瓶箱','spool'),('27','玻璃夹层','glass'),('27','褶皱隔热箔','foil')]:
        q=find(k,' / '+pat if tag=='case' else pat)
        print(tag,q.matrix_world)
        log(k,q,tag)
    for k in ['20','21','26','27']:
        mats={m for o in [fleetmap[k],*fleetmap[k].children_recursive] if o.type=='MESH' for m in o.data.materials if m}
        for m in sorted(mats,key=lambda m:m.name):
            if not m.node_tree:continue
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    e=n.inputs['Emission Strength']
                    if e.is_linked or e.default_value>0:print('emit',k,m.name,e.is_linked,e.default_value)
                if n.type=='EMISSION':print('emit',k,m.name,n.inputs[1].is_linked,n.inputs[1].default_value)
