import sys,json,hashlib,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
report={}
def chk(key,test,val=None):
    print(key,test,val,flush=True)
    if not test:raise RuntimeError(key)
    report[key]=True if val is None else val
def tree(o,lo=0,hi=10**10):
    M=o.matrix_world
    return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons if lo<=p.vertices[0]<hi])
def touch(a,c):
    return len(tree(a).overlap(tree(c)))
def hashmesh(o):
    arr=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',arr)
    return hashlib.sha256(arr.tobytes()).hexdigest()
version=Path(b.data.filepath).stem[-3:]
f=s.frame_current
o=find('01','舱盖与卷盘')
R=tree(o,6336,7560);B=tree(o,7560,9504)
v=[p.co for p in o.data.vertices]
def gap(t,P):return min(t.find_nearest(o.matrix_world@p)[3] for p in P)
pairs=len(R.overlap(B));dis=min(gap(R,v[7560:9504]),gap(B,v[6336:7560]))
chk('cableCrossings',pairs==0 if version=='B49' else pairs>0,pairs)
report['cableVertexSurfaceGapM']=dis
report['bayMeshHash']=hashmesh(o)
chk('packedImages',all(i.packed_file for i in b.data.images if i.source=='FILE'))
chk('timeline',s.frame_end==(1800 if fleet else 192) and s.render.fps==(60 if fleet else 24) and len(s.timeline_markers)==(8 if fleet else 2),[s.frame_start,s.frame_end,s.render.fps,len(s.timeline_markers),s.camera.name])
if fleet:
    chk('ships',len(fleetmap)==27)
    report['rootMatrix']={n:np.round(np.array(q.matrix_world),5).tolist() for n,q in fleetmap.items()}
    report['unchanged']={k:{ob.name:hashmesh(ob) for ob in [q,*q.children_recursive] if ob.type=='MESH'} for k,q in fleetmap.items() if k not in ['01','20','21','26','27']}
if version=='B49':
    chk('cruise',s['B49 转运引导']==0.0 and s['B48 流光亮度']==.25)
    items=[x for x in r.children if x.name.startswith('B49') and '减反灯罩' in x.name]
    chk('lensCount',len(items)==4 and sum(x['灯片数'] for x in items)==294,sum(x['灯片数'] for x in items))
    emit=[x.data.materials[2] for x in r.children if x.name.startswith('B48') and x.type=='MESH']
    for gain in (0.,1.):
        s['B49 转运引导']=gain;s.update_tag()
        series=[]
        for sec in (0,1,2,3,4):
            s.frame_set(1+sec*s.render.fps)
            b.context.view_layer.update()
            for m in emit:
                assert all(fc.driver.is_valid for fc in m.node_tree.animation_data.drivers)
                assert abs(m.node_tree.nodes['流光亮度'].outputs[0].default_value-.25*gain)<1e-6
            series.append([m.node_tree.nodes['循环相位'].outputs[0].default_value for m in emit])
        chk('driver'+str(gain),np.max(np.abs(np.array(series)[0]-np.array(series)[-1]))<.001 and np.ptp(series,axis=0).min()>.7)
    s['B49 转运引导']=0.;s.frame_set(f);b.context.view_layer.update()
    added=[q for q in s.objects if q.name.startswith('B49') and q.type=='MESH']
    for q in added:
        bm=bmesh.new();bm.from_mesh(q.data)
        assert q.parent and all(e.is_manifold for e in bm.edges),q.name
        bm.free()
    report['solidAdditions']=len(added)
    if fleet:
        lamp=find('20','舷缘识别灯');base=find('20','双梁底座');cover=find('20',' / 1 · 值守检修盖')
        a=touch(lamp,base);c=touch(cover,base)
        chk('lampFootContact',a>0 and c>0,[a,c])
        for k,q,anchor in [('21','翻盖与拆卸','Array.21'),('21','备用接口','Array.21'),('26','右肩 · 分区','右   /   艉肩整体'),('26','左肩 · 分区','左   /   艉肩整体'),('27','展开式双组','主桅 / 浮动')]:
            a=touch(find(k,q),find(k,anchor))
            print(q,'overlap',a,flush=True);report[q]=a
        gate=find('26','合拢双扇门')
        def pts(obj,a,c,k):return np.array([tuple(rel(k,obj)@v.co) for v in obj.data.vertices[a:c]])
        y1=pts(gate,2264,2280,'26')[:,1].max();y2=pts(gate,2568,2584,'26')[:,1].min()
        chk('sealGapM',0<y2-y1<.2,float(y2-y1))
        eva=find('27','已闭合压力门')
        center=pts(eva,3160,3176,'27').mean(0)
        chk('lockedDoor',abs(center[0]+13.50)<.001,center.tolist())
        chk('removedGear',not any('打开的工具车' in i.name or '泄压薄雾' in i.name for i in fleetmap['26'].children_recursive) and not any(i.type=='FONT' and i.data.body.strip()=='O2' for i in fleetmap['27'].children_recursive))
    old=json.loads((w/('base-'+('fleet' if fleet else 'solo')+'.json')).read_text(encoding='utf8'))
    chk('cameraPreserved',old['timeline']==report['timeline'])
    if fleet:
        chk('fleetPositions',old['rootMatrix']==report['rootMatrix'])
        chk('original22',old['unchanged']==report['unchanged'])
    report.pop('rootMatrix',None);report.pop('unchanged',None)
print('tested',b.data.filepath,dis,flush=True)
out=(w if version=='B48' else d)/(('base-' if version=='B48' else 'verified-')+('fleet' if fleet else 'solo')+'.json')
out.write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
