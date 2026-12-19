from pathlib import Path
import sys,hashlib,json,bmesh,collections
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
v=Path(b.data.filepath).stem[-3:];tag='fleet' if fleet else 'solo'
new=v=='B50'
rep={}
def check(k,passed,data=True):
    print(k,passed,data,flush=True);assert passed,k;rep[k]=data
def geom(q):
    x=q.data
    data=np.empty(len(x.vertices)*3,'f');x.vertices.foreach_get('co',data)
    return hashlib.sha256(data.tobytes()).hexdigest()
def tree(q,u=0,h=10**9):
    M=q.matrix_world
    return BVHTree.FromPolygons([M@p.co for p in q.data.vertices],[p.vertices[:] for p in q.data.polygons if u<=p.vertices[0]<h])
def allobj(o):return [o]+list(o.children_recursive)
def bbox(q):
    a=np.array([tuple(q.matrix_world@V(p)) for p in q.bound_box])
    return a.min(0),a.max(0)
def common():
    baseline={}
    for k,o in sorted(fleetmap.items()):
        baseline[k]=[np.round(np.array(o.matrix_world),5).tolist(),geom(o)]
    untouched={q.name:geom(q) for k,o in fleetmap.items() if k in ['20','21','24','25','26','27'] for q in allobj(o) if q.type=='MESH'}
    previous={q.name:geom(q) for q in s.objects if q.type=='MESH' and q.name.startswith('B49')}
    meta=[s.frame_start,s.frame_end,s.render.fps,s.frame_current,s.camera.name,[[m.frame,m.camera.name] for m in s.timeline_markers],s.render.use_motion_blur,s.render.motion_blur_shutter]
    return {'bases':baseline,'unchanged':untouched,'P0':previous,'meta':meta}
before=w/('reference-'+tag+'.json');meta=common()
if not new:
    before.write_text(json.dumps(meta,ensure_ascii=False),encoding='utf8')
else:
    ref=json.loads(before.read_text(encoding='utf8'))
    check('ship count and positions, original root vertices',meta['bases']==ref['bases'],len(fleetmap))
    check('P0 mesh vertices',meta['P0']==ref['P0'],len(meta['P0']))
    check('unchanged 20 21 24 25 26 27',ref['unchanged']==meta['unchanged'])
    check('timeline and cameras',meta['meta']==ref['meta'],meta['meta'][:4])
    check('packed files',all(q.packed_file for q in b.data.images if q.source=='FILE'))
    bay=find('01','舱盖与卷盘')
    check('cable overlaps',not tree(bay,6336,7560).overlap(tree(bay,7560,9504)),0)
    if fleet:
        seat=tree(find('20','双梁底座'))
        check('lamp support',bool(seat.overlap(tree(find('20','舷缘识别灯'))) and seat.overlap(tree(find('20',' / 1 · 值守检修盖')))))
    seen=set()
    report={}
    for k,o in sorted(fleetmap.items()):
        additions=[a for a in o.children_recursive if a.type=='MESH' and a.name.startswith('B50')]
        if not additions:continue
        seen.add(k)
        body=[q for q in allobj(o) if q.type=='MESH' and not q.hide_render and '尾焰' not in q.name]
        boxes={q:bbox(q) for q in body};cache={}
        def BV(q):
            if q not in cache:cache[q]=tree(q)
            return cache[q]
        connected=set(body)-set(additions)
        pending=set(additions)
        while pending:
            orig=len(pending)
            for q in list(pending):
                lo,hi=boxes[q]
                opts=[a for a in connected if (boxes[a][1]>=lo).all() and (boxes[a][0]<=hi).all()]
                for a in sorted(opts,key=lambda a:len(a.data.vertices)):
                    if BV(q).overlap(BV(a)):
                        connected.add(q);pending.remove(q);break
            if orig==len(pending):break
        gaps=[]
        for q in pending:
            lo,hi=boxes[q]
            opts=[a for a in connected if (boxes[a][1]>=lo-1.5).all() and (boxes[a][0]<=hi+1.5).all()]
            samples=[q.matrix_world@q.data.vertices[i].co for i in range(0,len(q.data.vertices),max(1,len(q.data.vertices)//600))]
            vals=[(min(BV(a).find_nearest(p)[3] for p in samples),a.name) for a in opts]
            gaps.append([q.name,min(vals,default=(99,'none'))])
        print('FIT',k,len(additions),gaps,flush=True)
        for q in additions:
            bm=bmesh.new();bm.from_mesh(q.data)
            assert all(e.is_manifold for e in bm.edges),q.name
            assert q.parent==o and not q.hide_render
            bm.free()
        report[k]={'added':len(additions),'polygons':sum(len(q.data.polygons) for q in additions),'no_surface_overlap':gaps,'state':o.get('B50')}
        if k=='01':report[k]['geometry']={q.name:geom(q) for q in additions}
        cache.clear()
    check('P1 covered',seen==({f'{i:02d}' for i in [*range(1,20),22,23]} if fleet else {'01'}),sorted(seen))
    frame=s.frame_current
    for gain in [0.,1.]:
        s['B49 转运引导']=gain;s.update_tag()
        for sec in [0,1,2,3,4]:
            s.frame_set(1+sec*s.render.fps)
            for q in r.children:
                if q.name.startswith('B48') and q.type=='MESH':
                    m=q.data.materials[2]
                    assert abs(m.node_tree.nodes['流光亮度'].outputs[0].default_value-.25*gain)<.001
                    assert all(f.driver.is_valid for f in m.node_tree.animation_data.drivers)
    rep['ships']=report
    (d/('verified-'+tag+'.json')).write_text(json.dumps(rep,ensure_ascii=False,indent=1),encoding='utf8')
    print('PASS',tag,flush=True)
