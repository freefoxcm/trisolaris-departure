"""Import only B47 mesh and lamp data into the B46 fleet. Do not append the demonstration rig."""
from pathlib import Path
import bpy as b, json,sys
from mathutils import Vector
d=Path(__file__).parent
s=b.context.scene;root=s.objects['Mothership']
new=json.loads((d/'manifest.json').read_text(encoding='utf8'))
def verify(fleet):
    spec=json.loads((d/('fleet-source.json' if fleet else 'solo-source.json')).read_text(encoding='utf8'))
    for name,rec in spec.items():
        o=s.objects[name]
        values=[o.type,o.parent.name if o.parent else None,o.data.name if o.data else None,len(o.data.polygons) if o.type=='MESH' else 0,[a.name if a else '-' for a in o.data.materials] if o.type=='MESH' else [],o.hide_render]
        assert values==rec,(name,values,rec)
    assert 'B39' in root and 'B47' in root
    assert all(im.packed_file for im in b.data.images if im.source=='FILE')
    if fleet:
        assert len(s.timeline_markers)==8 and s.frame_current==1730 and s.camera.name=='08 · 启航'
        assert len(s.objects)==len(spec)+len(new)
        assert all('B46' in s.objects[obj] for obj in ('Supply','Supply.001','Supply.002','Supply.003'))
    else:
        assert s.camera.name.startswith('B47 A ') and s.frame_end==96 and s.render.fps==24
    report={'baseline_objects':len(spec),'new_objects':len(new),'panels':{},'packed_images':len([i for i in b.data.images if i.packed_file])}
    for name,(group,data,xyz,count) in new.items():
        ob=s.objects[name]
        assert ob.parent==root and ob.users_collection[0].name==group
        assert (ob.location-Vector(xyz)).length<.001
        if count<0:continue
        assert ob.data.name==data and len(ob.data.polygons)==count and not ob.hide_render
        bounds=[ob.matrix_local@Vector(p) for p in ob.bound_box]
        # Original engines are all inboard of x = 214 and behind y = -65.
        assert min(v.y for v in bounds)>-25 and min(abs(v.x) for v in bounds)>140
        report['panels'][group]=report['panels'].get(group,0)+count
    assert len(report['panels'])==4
    report['faces']=sum(report['panels'].values())
    print('PASS',report,flush=True)
    return report
if Path(b.data.filepath).name=='Keel-R11-B46.blend':
    with b.data.libraries.load(str(d/'Mothership-01-B47.blend'),link=False) as (src,dest):
        dest.meshes=[v[1] for v in new.values() if v[3]>0]
        dest.lights=[v[1] for v in new.values() if v[3]<0]
    for name,(group,data,xyz,count) in new.items():
        if group not in b.data.collections:
            c=b.data.collections.new(group);s.collection.children.link(c)
        a=(b.data.meshes if count>0 else b.data.lights)[data]
        o=b.data.objects.new(name,a);o.location=xyz;o.parent=root
        b.data.collections[group].objects.link(o)
    root['B47']='尾部弧形甲板 · 双层转运与热控 · 右舷维护状态'
    b.context.view_layer.update()
    verify(True)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(d/'Keel-R11-B47.blend'),compress=True,relative_remap=False)
else:
    fleet='Keel' in __import__('pathlib').Path(b.data.filepath).name
    report=verify(fleet)
    (d/('fleet-check.json' if fleet else 'solo-check.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
