import bpy as b,json,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
d=Path(__file__).resolve().parent
s=b.context.scene
fleet='Keel' in b.data.filepath
label='fleet' if fleet else 'supply'
report={}
assert all(im.packed_file for im in b.data.images if im.source=='FILE')
if fleet:
    assert 'B39' in s.objects['Mothership'] and s.frame_current==1730
    assert len(s.timeline_markers)==8 and s.camera.name=='08 · 启航'
    expect=json.loads((d.parent/'Voyage180/voyage39/unaffected.json').read_text(encoding='utf8'))
    for name,values in expect.items():
        o=s.objects[name]
        rec=[o.type,o.data.name if o.data else '',[m.name if m else '-' for m in o.data.materials] if o.type in ('MESH','FONT') else [],o.parent.name if o.parent else '',len(o.data.polygons) if o.type=='MESH' else 0]
        if name in ('Supply','Supply.001','Supply.002','Supply.003'):rec[-1]=values[-1]
        assert rec==values,(name,rec,values)
    report['B39_legacy_objects_checked']=len(expect)
else:
    assert s.frame_end==96 and s.frame_start==1 and s.render.fps==24
    assert s.objects['09 N 后掠 / 4s'].animation_data and s.render.use_motion_blur
    assert s.camera.name=='09 A 舰尾'
s.frame_set(1)
deps=b.context.evaluated_depsgraph_get()
for i,num in enumerate(['09','10','18','19']):
    root=s.objects[['Supply','Supply.001','Supply.002','Supply.003'][i]]
    obs=[o for o in [root,*root.children_recursive] if o.type=='MESH' and '体积尾焰' not in o.name]
    jets=[o for o in root.children_recursive if '体积尾焰' in o.name]
    assert len(jets)==4 and all(o.hide_render!=fleet for o in jets)
    engines=[o for o in obs if o.name.endswith(('主机','辅机')) and o.name.startswith('B46')]
    assert len(engines)==4
    stats=[]
    trees=[(o,BVHTree.FromObject(o,deps),o.matrix_world.inverted()) for o in obs]
    for eng in engines:
        pos=eng.location
        jet=min(jets,key=lambda o:abs(sum(p[0] for p in o.bound_box)/8-pos.x))
        err=abs(sum(p[0] for p in jet.bound_box)/8-pos.x)
        assert err<.001 and abs(sum(p[2] for p in jet.bound_box)/8-pos.z)<.001
        checks=0
        for j in range(1,6):
            for l in range(48):
                a=math.tau*l/48
                org=eng.matrix_world@Vector((5.49*j/5*math.cos(a),-12,5.49*j/5*math.sin(a)))
                hit=[]
                for obj,tree,M in trees:
                    v=M.to_3x3()@Vector((0,1,0))
                    q,_,_,dist=tree.ray_cast(M@org,v.normalized(),14*eng.scale.y*v.length)
                    if q is not None:hit.append((dist/v.length,obj,obj.matrix_world@q))
                _,o,p=min(hit,key=lambda h:h[0])
                assert o==eng,(eng.name,j,l,o,p)
                z=-(eng.matrix_world.inverted()@p).y
                assert 0<=z<.85,(eng.name,j,l,z)
                checks+=1
        stats.append(dict(engine=eng.name,axis_error_m=round(err,7),clear_rays=checks))
    report[num]=dict(engines=stats,added_faces=sum(len(o.data.polygons) for o in obs if o.name.startswith('B46')),original_hull_remaining_faces=len(root.data.polygons))
    print(num,report[num],flush=True)
(d/(label+'-audit.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('PASS',label,flush=True)
