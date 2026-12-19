from pathlib import Path
import bpy as b,sys,math,time
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
from studio import s,shoot
assert Path(b.data.filepath).name=='Supply-B46.blend'
s.camera=s.objects['09 N 后掠 / 4s']
crew=s.objects['Supply']
# For this pass only, keep the original jet envelopes and put the drives at low power.
for ob in s.objects:
    if ob.type=='MESH' and ob!=crew and ob not in crew.children_recursive:ob.hide_render=True
    if ob not in crew.children_recursive or '体积尾焰' not in ob.name:continue
    ob.hide_render=False;ob.hide_set(False)
    m=ob.data.materials[0].copy();ob.data.materials[0]=m
    t=m.node_tree;t.animation_data_clear()
    for nd in t.nodes:
        if nd.bl_idname=='ShaderNodeValue':
            nd.outputs[0].default_value=.017 if '时间' not in nd.name else .23
    ob.visible_diffuse=False;ob.visible_glossy=False
    ob.visible_shadow=False
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
for dev in p.get_devices_for_type('OPTIX'):dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
s.cycles.use_adaptive_sampling=False;s.cycles.samples=8
s.cycles.volume_step_rate=4.;s.cycles.max_bounces=3
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.compression=12
s.render.use_persistent_data=True
frames=d/'frames';frames.mkdir(exist_ok=True)
for f in [1,48,96]+[i for i in range(2,96) if i!=48]:
    path=frames/f'{f:04d}.png'
    if path.is_file():continue
    s.frame_set(f)
    s.render.filepath=str(path);t0=time.time()
    b.ops.render.render(write_still=True)
    print('Frame',f,round(time.time()-t0,3),flush=True)
