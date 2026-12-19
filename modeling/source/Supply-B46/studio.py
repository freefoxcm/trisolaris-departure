from pathlib import Path
import bpy as b,math,sys
from mathutils import Vector,Matrix
d=Path(__file__).resolve().parent
s=b.context.scene
ships={'09':'Supply','10':'Supply.001','18':'Supply.002','19':'Supply.003'}
def isolate():
    s.frame_set(1)
    roots=[s.objects[n] for n in ships.values()]
    keep={a for r in roots for a in [r,*r.children_recursive]}
    for i,r in enumerate(roots):
        r.parent=None;r.matrix_world=Matrix.Translation((i*1200,0,0))
        for ob in r.children_recursive:
            if '体积尾焰' in ob.name:ob.hide_render=True;ob.hide_set(True)
    s.timeline_markers.clear()
    if s.sequence_editor:s.sequence_editor_clear()
    b.data.batch_remove(ids=[o for o in b.data.objects if o not in keep])
    s.render.use_sequencer=False;s.render.use_compositing=False;s.compositing_node_group=None
    s.render.use_motion_blur=False
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.name='B46 · 补给舰 / 静态检修'
    s.render.engine='CYCLES'
    s.render.film_transparent=False
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
    s.render.use_border=False;s.render.filepath='//Supply.png'
    s.render.image_settings.color_depth='8'
    s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
    s.cycles.sample_clamp_indirect=4;s.cycles.volume_bounces=0
    s.cycles.device='GPU'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0.
    rig=b.data.collections.new('摄影机与灯光');s.collection.children.link(rig)
    def sun(name,dir,energy,rgb,angle):
        o=b.data.objects.new(name,b.data.lights.new(name,'SUN'));rig.objects.link(o)
        o.rotation_euler=(-Vector(dir)).to_track_quat('-Z','Y').to_euler();o.location=Vector(dir).normalized()*800
        o.data.energy=energy;o.data.angle=math.radians(angle);o.data.color=rgb
    sun('主光',(1.15,-.39,.84),5.45,(1.,.865,.702),2.2)
    sun('冷光',(-.73,.87,.45),2.42,(.59,.78,1.),5)
    sun('反光',(-.41,-.76,-.46),.64,(.56,.72,1.),9)
    w=b.data.worlds.new('恒星背景');w.use_nodes=True;s.world=w
    t=w.node_tree;t.nodes.clear()
    def add(kind,x,y):
        a=t.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
    def wire(a,i,bb,j):t.links.new(a.outputs[i],bb.inputs[j])
    stars=add('RGB',-690,320)
    stars.outputs[0].default_value=(0.,0.,0.,1.)
    bg=add('Background',-120,310);bg.inputs[1].default_value=.65
    pl=add('MixRGB',-395,310);pl.blend_type='ADD';pl.inputs[0].default_value=1.;pl.inputs[2].default_value=(.007,.013,.024,1)
    wire(stars,0,pl,1);wire(pl,0,bg,0)
    fill=add('Background',-120,95);fill.inputs[0].default_value=(.49,.65,.92,1);fill.inputs[1].default_value=.19
    ray=add('LightPath',-150,-115);mix=add('MixShader',135,300)
    wire(ray,0,mix,0);wire(fill,0,mix,1);wire(bg,0,mix,2)
    wire(mix,0,add('OutputWorld',385,300),0)
    for i,(num,n) in enumerate(ships.items()):
        def cam(tag,target,offset,lens):
            name=num+' '+tag
            c=b.data.cameras.new(name);o=b.data.objects.new(name,c);rig.objects.link(o)
            c.lens=lens;c.clip_start=.2;c.clip_end=650
            o.location=Vector((i*1200,0,0))+Vector(target)+Vector(offset)
            o.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
            c.dof.use_dof=True;c.dof.focus_distance=Vector(offset).length;c.dof.aperture_fstop=2.8;c.dof.aperture_blades=9
        y=[1,1.08,.94,.85][i]
        cam('A 舰尾',(0,-101*y,2),(46,-132,31),48)
        cam('B 主喷管',(25,-110*y,0),(24,-48,14),48)
        cam('C 全舰',(0,-22,4 if i!=2 else 10),(266,-293,157),64)
        cam('D 正后方',(0,-110*y,3),(0,-157,0),54)
        cam('E 舷侧',(0,-5,6),(360,0,0),49)
        cam('F 俯瞰',(0,-5,0),(0.01,0,470),37)
        cam('G 舰艏',(0,12,3),(242,332,135),61)
        cam('H 装卸导轨',(42,-42,3),(85,38,31),48)
        cam('I 值班检修',(0,-91.3*y,14),(10,-17,16),43)
        cam('J 喷管连接件',(31,-118*y,5),(13,-16,8),61)
        cam('K 货舱系统',(16,-48*y,30),(88,-110,42),48)
        cam('L 吊装锁',(49,-7*y,10),(39,-16,7),52)
        cam('M 腹部设备',(0,-24,-12),(180,-246,-178),51)
    s.camera=s.objects['09 A 舰尾']
    for ob in s.objects:ob.select_set(False)
    b.context.view_layer.objects.active=roots[0]
    for col in list(b.data.collections):
        if not col.all_objects:b.data.collections.remove(col)
    for scr in b.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.clip_start=.05;v.clip_end=5000
                v.region_3d.view_distance=130;v.region_3d.view_location=(0,-100,0)
                v.camera=s.camera;v.region_3d.view_perspective='CAMERA'
                v.overlay.show_overlays=False
                v.shading.type='SOLID';v.shading.color_type='MATERIAL'
def shoot(label,pct,samples,*ids):
    p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
    devices=p.get_devices_for_type('OPTIX')
    for dev in devices:dev.use=dev.type=='OPTIX'
    s.cycles.device='GPU' if any(dev.use for dev in devices) else 'CPU'
    s.render.use_persistent_data=True
    s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
    s.render.resolution_percentage=int(pct);s.cycles.samples=int(samples)
    s.render.image_settings.compression=24
    for key in ids:
        s.camera=next(ob for ob in s.objects if ob.type=='CAMERA' and ob.name.startswith(key[:2]+' '+key[2]))
        s.render.filepath=str(d/(label+'-'+key+'.png'))
        b.ops.render.render(write_still=True)
if __name__=='__main__':
    if 'Keel' in b.data.filepath:isolate()
    shoot(*sys.argv[sys.argv.index('--')+1:])

def track():
    s.frame_start=1;s.frame_end=96;s.render.fps=24;s.render.fps_base=1
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5
    c=b.data.cameras.new('65 mm · 180°');cam=b.data.objects.new('09 N 后掠 / 4s',c)
    s.collection.objects.link(cam);c.lens=65;c.clip_start=.12;c.clip_end=560
    c.dof.use_dof=True;c.dof.aperture_fstop=2.;c.dof.aperture_blades=9
    for frame in range(0,98):
        u=(frame-1)/95
        a=math.radians(43-23*u);radius=47+11*u
        look=Vector((26.25-3.43*u,-117.2,1.65-.91*u))
        off=Vector((radius*math.sin(a),-radius*math.cos(a),14.5-8.7*u))
        cam.location=look+off
        cam.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert(data_path='location',frame=frame);cam.keyframe_insert(data_path='rotation_euler',frame=frame)
        c.dof.focus_distance=off.length-3.65
        c.dof.keyframe_insert(data_path='focus_distance',frame=frame)
    s.frame_set(1)
    s['镜头']='09 N 后掠 / 4s · 65 mm · 24 fps · 180° 快门。静帧默认 09 A。'
