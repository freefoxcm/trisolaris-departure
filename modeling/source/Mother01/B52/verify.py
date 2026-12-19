import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from scene51 import *
from survey import find
import numpy as np
assert v=='B52' and s['B49 转运引导']==0
assert len(ships)==(27 if fleet else 1)
assert rd.use_motion_blur and all(o.packed_file for o in b.data.images if o.source=='FILE')
def seq(o,name,frames,n):
    anim=o.animation_data
    fc=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    return np.array([[fc.find(name,index=i).evaluate(f) for i in range(n)] for f in frames])
def checks():
    ref=json.loads((d.parent/'B51'/('verify-'+tag+'.json')).read_text(encoding='utf8'))
    marks=sorted(s.timeline_markers,key=lambda m:m.frame)
    assert len(marks)==(13 if fleet else 2)
    from mathutils import Euler
    for rec,m in zip(ref['camera'],marks):
        a=m.camera;cd=a.data
        frames=list(range(rec['frame'],rec['last']+1))
        assert m.frame==rec['frame'] and cd.lens==rec['lens'] and cd.dof.use_dof
        xx=seq(a,'location',frames,3)
        if a.rotation_mode=='QUATERNION':qq=seq(a,'rotation_quaternion',frames,4)
        else:qq=np.array([tuple(Euler(e,a.rotation_mode).to_quaternion()) for e in seq(a,'rotation_euler',frames,3)])
        ff=seq(cd,'dof.focus_distance',frames,1)
        assert hashlib.sha256(xx.tobytes()+qq.tobytes()+ff.tobytes()).hexdigest()==rec['motion_hash']
    arm={}
    for t in (97,115,127,141,154,166,180,192):
        f=1+(t-1)*rd.fps/24
        s.frame_set(int(f),subframe=f-int(f))
        wrist=find('01','随动腕');base=find('01','检修臂底座')
        p=base.matrix_world.inverted()@wrist.matrix_world
        assert (p.to_3x3()@V((0,0,1))-V((0,0,1))).length<.0001
        arm[str(t)]=val(p.translation)
    assert arm['97'][0]-arm['192'][0]>4
    summary={'arm_24fps':arm,'B51_cameras_checked':len(ref['camera']),'frame_end':s.frame_end,'fps':rd.fps,'new_meshes':len([o for o in s.objects if o.type=='MESH' and o.name.startswith('B52')])}
    if fleet:
        prior=json.loads((d/'verify-M.json').read_text(encoding='utf8'))
        assert np.allclose(list(prior['arm_24fps'].values()),list(arm.values()),atol=.0005)
        props=[m.node_tree.nodes['B52 load'] for m in b.data.materials if m.node_tree and 'B52 load' in m.node_tree.nodes]
        assert len(props)==74
        door=find('27','闭合压力门');panel=find('27','玻璃夹层')
        locks=[o for o in ships['27'].children_recursive if 'C08 压锁 ' in o.name]
        banks=[o for o in s.objects if '叶轴 ' in o.name]
        assert len(banks)==42 and len(locks)==6
        summary['samples']=[]
        for f in [520,985,2041,2101,2165,2245,2335,2351,2421,2496,2514,2530,2555]:
            s.frame_set(f)
            x=door.data.shape_keys.key_blocks[1].value
            assert abs(x-panel.data.shape_keys.key_blocks[1].value)<.0001
            rail=find('27','门扇随动托架')
            assert abs(rail.location.x-x*3.24)<.0002
            locked=sum(abs(q.rotation_euler.y)<.001 for q in locks)
            assert not (x>.001 and locked)
            if f==2555:assert locked==6 and x==0.
            assert all(0.0<o.inputs[1].default_value<1.6 for o in props)
            stats=[]
            for k in ['12','14']:
                a=[round(math.degrees(q.rotation_euler.x),2) for q in banks if k+' /' in q.name]
                stats.append([min(a),max(a)])
            a=next(q for q in props if q.id_data.nodes.get('B52 load').label.endswith('08'))
            summary['samples'].append(dict(frame=f,travel_m=round(x*3.24,4),locked=locked,angles=stats,load08=round(a.inputs[1].default_value,4)))
        assert summary['samples'][2]['load08']<summary['samples'][3]['load08']
    (d/('verify-'+tag+'.json')).write_text(json.dumps(summary,indent=1),encoding='utf8')
    print('PASS',tag,flush=True)
checks()
