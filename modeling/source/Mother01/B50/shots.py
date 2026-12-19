from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
from math import radians
esc={'02':(50,3),'03':(42,6),'04':(47,-3),'05':(56,-3),'11':(40,-5),'12':(43,-3),'13':(32,1),'14':(55,-2)}
service={'08':(32,-48),'17':(32,-48),'15':(23,33),'16':(23,33),'22':(37,-49),'23':(37,-49)}
views={'01K':'K','01L':'L','01T':((185.5,-177,1),(35,-131,38)),'01H':((360,302,-42),(113,-42,31)),
'06':((1,-52,.1),(16,-87,6)),'07':((1,-57,0),(-18,-101,7)),
'06D':((0,-15,-9),(21,29,-43)),'07D':((0,-16,-9),(28,32,-44)),
'09':((.3,-92.2,13.45),(9,-16,17)),'10':((26,-55,28),(62,-31,20)),
'18':((14.5,-75.4,31.3),(16,-58,15)),'19':((16,-25,-32),(46,-34,-62)),
'09T':((0,-111,2),(45,-202,45)),'19T':((0,-29,-8),(198,-233,-167))}
for k,(x,y) in esc.items():views[k]=((x,y,13),(67,47,85))
for k,(x,y) in service.items():views[k]=((x,y,13),(44,37,59) if k in ['08','17'] else (38,35,51) if k in ['15','16'] else (35,-42,57))
for k in ['22','23']:views[k+'D']=((19,-39,-4),(47,51,-77))
for k in ['02','05']:views[k+'W']=((0,-18,3),(288,350,265))
for k in ['08','17']:views[k+'T']=((13,-98,2),(66,-162,40))
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
    version=Path(b.data.filepath).stem[-3:]
    keys=args[1:] or [key for key in views if key.startswith('01')!=fleet]
    rd=s.render;rd.resolution_x=768 if mode=='proof' else 1440;rd.resolution_y=rd.resolution_x*9//16
    rd.resolution_percentage=100;rd.image_settings.file_format='PNG';rd.image_settings.color_mode='RGB';rd.image_settings.compression=15
    rd.use_sequencer=False;rd.use_persistent_data=True
    s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
    s.cycles.samples=4 if mode=='proof' else 14;s.cycles.max_bounces=3;s.cycles.volume_step_rate=5;s.cycles.volume_max_steps=80
    if mode in ('gpu','cuda'):
        p=b.context.preferences.addons['cycles'].preferences
        kind='OPTIX' if mode=='gpu' else 'CUDA';p.compute_device_type=kind
        for dv in p.get_devices_for_type(kind):dv.use=dv.type==kind
        s.cycles.device='GPU'
    s.frame_set(1730 if fleet else 126);s.timeline_markers.clear()
    if fleet:
        rd.use_compositing=False;rd.use_motion_blur=False
        allparts={k:[q for q in [o,*o.children_recursive] if not q.hide_render and q.type not in ('EMPTY','CAMERA') and not(q.type=='LIGHT' and q.data.type=='SUN')] for k,o in fleetmap.items()}
        for o in s.objects:
            if o.type not in ('EMPTY','CAMERA') and not (o.type=='LIGHT' and o.data.type=='SUN'):o.hide_render=True
    cam=b.data.objects.new('P1 inspection',b.data.cameras.new('P1 inspection'));s.collection.objects.link(cam)
    cam.data.clip_end=30000;cam.data.lens=54
    # Soft, off-axis inspection bounce for shadow-side contact details. Identical for both revisions.
    data=b.data.lights.new('Review bounce','AREA');fill=b.data.objects.new(data.name,data);s.collection.objects.link(fill)
    data.shape='DISK';data.color=(.84,.914,1)
    prev=[];start=time.monotonic()
    for key in keys:
        k=key[:2];o=fleetmap[k]
        if fleet:
            for q in prev:q.hide_render=True
            prev=allparts[k]
            for q in prev:q.hide_render=False
        pose=views[key]
        if type(pose)==str:
            s.camera=next(q for q in s.objects if q.name.startswith('B47 '+pose+' '));fill.hide_render=True
        else:
            tar,off=map(V,pose);rot=o.matrix_world.to_3x3()
            if k in esc or k in service and key==k:
                sign=-1 if key.endswith('D') else 1
                hit=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get()).ray_cast(V((tar.x,tar.y,sign*250)),V((0,0,-sign)))[0] if not key.endswith('W') else None
                if hit is not None:tar.z=hit.z+.65*sign
            aim=o.matrix_world@tar;cam.location=aim+rot@off;cam.rotation_euler=(-(rot@off)).to_track_quat('-Z','Y').to_euler();s.camera=cam
            fill.hide_render=False;radius=off.length
            fill.location=aim+rot@(off*.65+off.normalized().cross(V((0,0,1)))*radius*.43+V((0,0,radius*.19)))
            data.size=radius*.82;data.energy=radius**2*(3.05 if off.z<0 or k in ['06','07'] or key.endswith('T') else .56)
            fill.rotation_euler=(aim-fill.location).to_track_quat('-Z','Y').to_euler()
        b.context.view_layer.update()
        rd.filepath=str(w/(('proof' if mode=='proof' else 'final')+'-'+version+'-'+key+'.png'))
        print('SHOT',version,key,s.frame_current,tuple(round(v,5) for v in s.camera.location),tuple(round(v,5) for v in s.camera.rotation_euler),s.camera.data.lens,s.view_settings.exposure,flush=True)
        b.ops.render.render(write_still=True);print(key,'done',round(time.monotonic()-start,2),flush=True)
