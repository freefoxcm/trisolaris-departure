import bpy as b,json,sys
from pathlib import Path
import numpy as np
from mathutils import Vector
d=Path(__file__).parent
s=b.context.scene
r=s.objects['Mothership']
fleet='Keel' in __import__('pathlib').Path(b.data.filepath).name
tag='fleet' if fleet else 'solo'
fps=s.render.fps/s.render.fps_base
assert fps==(60 if fleet else 24)
assert 'B48' in r and 'B47' in r and 'B39' in r
assert all(i.packed_file for i in b.data.images if i.source=='FILE')
if fleet:
    assert s.camera.name=='08 · 启航' and len(s.timeline_markers)==8 and s.frame_current==1730
    assert all('B46' in s.objects[n] for n in ['Supply','Supply.001','Supply.002','Supply.003'])
    assert s.frame_end==1800
else:
    assert s.frame_end==192 and s.frame_start==1
    for f,k in [(1,'双层顺序灯'),(96,'双层顺序灯'),(97,'右舷尾灯'),(192,'右舷尾灯')]:
        s.frame_set(f);assert s.camera.name=='B48 '+k
old=json.loads((d.parent/'B47'/'manifest.json').read_text(encoding='utf8'))
for name,(group,data,origin,faces) in old.items():
    o=s.objects[name]
    assert o.parent==r and (o.location-Vector(origin)).length<.001
    if faces>0:assert len(o.data.polygons)==faces
objs=sorted([o for o in r.children if o.name.startswith('B48')],key=lambda ob:ob.name)
rails=[o for o in objs if o.type=='MESH']
lights=[o for o in objs if o.type=='LIGHT']
assert len(rails)==4 and len(lights)==12
stats={}
for ob in rails:
    a=ob.data.attributes['B48_distance']
    ph=sorted(set(round(p.value,6) for p in a.data if p.value>0))
    assert len(ph)==ob['灯片数'] and 0<ph[0]<.015 and .835<ph[-1]<.88
    stats[ob.name]=[len(ph),float(ob['弧长米'])]
assert sum(v[0] for v in stats.values())==294
markers=sorted([m for m in b.data.materials if m.name.startswith('B48') and '识别' in m.name],key=lambda m:m.name)
assert len(markers)==8
def sample(t):
    s.frame_set(1+int(t*fps),subframe=(t*fps)%1)
    b.context.view_layer.update()
    for mat in markers+[o.data.materials[-1] for o in rails]:
        assert all(f.driver.is_valid for f in mat.node_tree.animation_data.drivers),mat.name
    for o in lights:
        assert o.data.animation_data.drivers[0].driver.is_valid
    phase=[o.data.materials[-1].node_tree.nodes['循环相位'].outputs[0].default_value for o in rails]
    strength=[m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value for m in markers]
    watts=[o.data.energy for o in lights]
    return np.array(phase+strength+watts)
a=np.array([sample(t/12) for t in range(49)])
assert np.max(abs(a[-1]-a[0]))<.002
assert np.all(np.ptp(a,axis=0)[:4]>.9)
assert np.all(np.ptp(a,axis=0)[4:12]>15)
assert np.all(np.ptp(a,axis=0)[12:]>100)
s['B48 流光亮度']=0.;s['B48 舷灯脉冲']=0.;s['B48 周期秒数']=6.
s.update_tag()
m=sample(1)
assert np.max(abs(m[4:12]-4.2))<.001
for ob,phase in zip(rails,m[:4]):
    assert abs(ob['相位']+1/6-phase)<1e-5
    assert ob.data.materials[-1].node_tree.nodes['流光亮度'].outputs[0].default_value==0
report=dict(fps=fps,period=4,rails=stats,markers=len(markers),lights=len(lights),preserved_B47=len(old),samples=a.tolist())
(d/(tag+'-audit.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
print('PASS',tag,stats,'peak',a[:,4:12].max(),flush=True)
