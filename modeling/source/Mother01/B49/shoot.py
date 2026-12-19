from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
start=time.monotonic()
version=Path(b.data.filepath).stem[-3:]
args=sys.argv[sys.argv.index('--')+1:]
quality=args[0]
mode=quality=='proof'
if mode and version=='B48':
    import refit
    for fn,keys in [('watch',['20','21']),('vigil',['26']),('relay',['27'])]:
        if any(k[:2] in keys for k in args[1:]):getattr(refit,fn)()
    version='B49'
rd=s.render
rd.resolution_x=800 if mode else 1440;rd.resolution_y=rd.resolution_x*9//16
rd.resolution_percentage=100;rd.image_settings.file_format='PNG';rd.image_settings.color_mode='RGB';rd.image_settings.compression=22
rd.use_sequencer=False;rd.use_persistent_data=True
s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.cycles.samples=4 if mode else 14;s.cycles.max_bounces=3
s.cycles.volume_step_rate=6;s.cycles.volume_max_steps=64
if 'gpu' in quality:
    p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
    for dv in p.get_devices_for_type('OPTIX'):dv.use=dv.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
    s.cycles.samples=16
s.frame_set(1730 if fleet else 126)
s.timeline_markers.clear()
if fleet:
    rd.use_compositing=False;rd.use_motion_blur=False
    allparts={k:[q for q in [o,*o.children_recursive] if not q.hide_render and q.type not in ('EMPTY','CAMERA') and not(q.type=='LIGHT' and q.data.type=='SUN')] for k,o in fleetmap.items()}
    for o in s.objects:
        if o.type not in ('EMPTY','CAMERA') and not (o.type=='LIGHT' and o.data.type=='SUN'):o.hide_render=True
cam=b.data.objects.new('Review',b.data.cameras.new('Review'));s.collection.objects.link(cam)
cam.data.clip_end=30000;cam.data.lens=62
views={'20':((15.67,-88.855,47.78),(8.4,-3,-.75)),
'20B':((15.67,-88.855,47.66),(10.5,-6,2.2)),
'21':((46,15,38),(42,133,32)),
'21B':((0,28,0),(455,637,288)),
'27':((-11,10.85,-32),(-7,43,6)),
'27B':((-4,0,-52),(695,1420,354)),
'26':((109.58,78.27,-1.76),(194,-35,27)),
'26B':((0,30,0),(1550,1740,1000)),
'01S':((407.8,85,-96.2),(16,-6,6)),
'01D':((407.8,85,-96.2),(9,-16,16))}
prev=[]
for key in args[1:]:
    if version=='B49' and not fleet:
        s['B49 转运引导']=float(key=='01T');s.update_tag();s.frame_set(126)
    out=w/(quality+'-'+version+'-'+key+'.png')
    if fleet:
        for q in prev:q.hide_render=True
        prev=allparts[key[:2]]
        for q in prev:q.hide_render=False
    if key in ['01','01K','01T']:
        s.camera=s.objects['B48 右舷尾灯'] if key=='01T' else next(o for o in s.objects if o.name.startswith('B47 '+('K' if key=='01K' else 'L')+' '))
    else:
        delta,off=views[key];r=fleetmap[key[:2]]
        cam.location=r.matrix_world.translation+V(delta)+V(off);cam.rotation_euler=(-V(off)).to_track_quat('-Z','Y').to_euler()
        s.camera=cam
    rd.filepath=str(out);b.context.view_layer.update()
    print('SHOT',version,key,s.frame_current,s.camera.name,tuple(s.camera.location),s.view_settings.exposure,flush=True)
    b.ops.render.render(write_still=True)
    print('done',key,time.monotonic()-start,flush=True)
