import sys,hashlib,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from scene51 import *
def seq(o,name,frames,n):
    anim=o.animation_data
    fc=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    return np.array([[fc.find(name,index=i).evaluate(f) for i in range(n)] for f in frames])
def signature():
    h=hashlib.sha256()
    for ob in sorted((o for o in s.objects if o.type=='MESH'),key=lambda o:o.name):
        h.update(ob.name.encode());vs=ob.data.vertices
        a=np.empty(len(vs)*3,'f');vs.foreach_get('co',a);h.update(a.tobytes())
        a=np.empty(len(ob.data.loops),'i');ob.data.loops.foreach_get('vertex_index',a);h.update(a.tobytes())
    return h.hexdigest()
def signature_anim():
    marks=sorted(s.timeline_markers,key=lambda m:m.frame)
    out=[]
    for i,m in enumerate(marks):
        a=m.camera;cd=a.data;end=marks[i+1].frame if i+1<len(marks) else s.frame_end+1
        frames=list(range(m.frame,end))
        xx=seq(a,'location',frames,3)
        if a.rotation_mode=='QUATERNION':qq=seq(a,'rotation_quaternion',frames,4)
        else:
            from mathutils import Euler
            qq=np.array([tuple(Euler(e,a.rotation_mode).to_quaternion()) for e in seq(a,'rotation_euler',frames,3)])
        ff=seq(cd,'dof.focus_distance',frames,1)
        assert np.isfinite(qq).all() and np.isfinite(xx).all() and np.min(ff)>cd.clip_start and np.max(ff)<cd.clip_end and cd.dof.use_dof
        h=hashlib.sha256(xx.tobytes()+qq.tobytes()+ff.tobytes()).hexdigest()
        qq/=np.linalg.norm(qq,axis=1)[:,None]
        angle=np.degrees(2*np.arccos(np.clip(np.abs((qq[1:]*qq[:-1]).sum(axis=1)),0,1)))
        delta=np.linalg.norm(np.diff(xx,axis=0),axis=1)
        assert angle.max()<1. and abs(np.diff(delta)).max()<.15,(a.name,angle.max(),abs(np.diff(delta)).max())
        out.append(dict(frame=m.frame,last=end-1,shot=m.name,lens=cd.lens,f_stop=cd.dof.aperture_fstop,focus_m=[float(ff.min()),float(ff.max())],speed_m_per_s=[float(delta.min()*rd.fps),float(delta.max()*rd.fps)],max_turn_deg_per_frame=float(angle.max()),motion_hash=h))
    return out
def validate():
    cams=signature_anim()
    rec=dict(geometry=signature(),ships=sorted(ships),camera=cams,fps=rd.fps,shutter=rd.motion_blur_shutter,exposure=s.view_settings.exposure)
    print('CHECK',tag,v,len(cams),rec['geometry'],flush=True)
    ref=w/('ref-'+tag+'.json')
    if v=='B50':
        ref.write_text(json.dumps(rec,ensure_ascii=False),encoding='utf8');return
    old=json.loads(ref.read_text(encoding='utf8'))
    for key in ('geometry','ships','fps'):assert old[key]==rec[key],key
    n=8 if fleet else 1
    assert cams[:n]==old['camera'][:n]
    assert len(cams)==(11 if fleet else 2)
    assert all(im.packed_file for im in b.data.images if im.source=='FILE')
    assert rd.use_motion_blur and rd.use_compositing and s['B49 转运引导']==0
    rec['propulsion']=[]
    for fr in ([1,737,1800,1981,2159] if fleet else [1,174,192]):
        s.frame_set(fr);b.context.view_layer.update()
        nodes=[m.node_tree.nodes.get('B51 thrust') for m in b.data.materials if m.node_tree]
        nodes=[node for node in nodes if node]
        vs=[node.inputs[1].default_value for node in nodes]
        assert len(nodes)==(74 if fleet else 12) and min(vs)>0 and max(vs)<1.5
        assert all(all(f.is_valid for f in a.id_data.animation_data.drivers if 'B51 thrust' in f.data_path) for a in nodes)
        power=s['B51 推进功率']
        assert abs(min(vs)-power*.72)<.001,(min(vs),power)
        rec['propulsion'].append([fr,round(power,4),len(nodes),round(min(vs),4),round(max(vs),4),s.camera.name])
    if not fleet:
        import bpy_extras.object_utils as oo
        positions=[]
        for fr in (169,180,192):
            s.frame_set(fr)
            positions.append([fr,*(list(val(oo.world_to_camera_view(s,s.camera,V(vv)))) for vv in ((406.66,82.14,-91.1),(406.66,87.86,-91.1),(404.6,84.1,-98),(412.8,93.22,-98)))])
            assert all(.005<p[0]<.995 and .005<p[1]<.995 and p[2]>0 for p in positions[-1][1:]),positions
        rec['lamp_and_couplers']=positions
    rec['unchanged_cameras']=n
    (d/('verify-'+tag+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')
    print('PASS',tag,flush=True)
validate()
