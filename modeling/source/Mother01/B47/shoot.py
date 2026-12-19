from pathlib import Path
import bpy as b, math,sys
from mathutils import Vector
d=Path(__file__).resolve().parent
s=b.context.scene
poses={
'A':((297,148,-29),(613,-507,216),42,'右舷双层'),
'B':((316,146,96),(205,-225,201),52,'上层甲板'),
'C':((357,109,-96),(275,-248,136),55,'下层内面'),
'D':((332,86,-110),(192,-265,-196),46,'舰腹视角'),
'E':((369,205,4),(823,-220,62),54,'曲边和轴座'),
'F':((-310,155,-2),(-550,-501,-188),52,'左舷双层'),
'G':((0,173,0),(0,-1490,128),54,'正后方'),
'H':((150,299,6),(1525,-955,600),48,'全舰斜后'),
'I':((334,44,96),(39,-103,26),56,'上层尾梁'),
'J':((369,-13,-109),(46,-100,25),56,'下层尾梁'),
'K':((421,48,-109),(68,-52,22),48,'右舷护轨'),
'L':((407.9,85,-95.4),(15,-22,22),41,'下层检修位'),
'M':((375,118,106),(17,-27,19),51,'上层系留位'),
'N':((279,86,100),(44,-100,106),45,'转运盘'),
'O':((380,204,-72),(135,-88,34),44,'下弧转折'),
'P':((352,35,-100),(96,-113,107),46,'热控甲板'),
'Q':((311,15,-110),(120,-268,-201),44,'下层背部'),
'R':((304,147,0),(614,-631,73),51,'双层尾端'),
}
def cam(tag,at,offset,lens,name):
    o=b.data.objects.new('B47 '+tag+' · '+name,b.data.cameras.new(name))
    s.collection.objects.link(o);c=o.data;c.lens=lens;c.clip_start=.06;c.clip_end=24000
    o.location=Vector(at)+Vector(offset);o.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    c.dof.use_dof=True;c.dof.focus_distance=Vector(offset).length;c.dof.aperture_fstop=3.2;c.dof.aperture_blades=9
    return o
def rig():
    for tag,args in poses.items():cam(tag,*args)
    s.camera=s.objects['B47 A · 右舷双层']
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    for scr in b.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.camera=s.camera;v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_distance=520;v.region_3d.view_location=(293,161,0)
                v.overlay.show_overlays=False
def setup():
    p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
    for dev in p.get_devices_for_type('OPTIX'):dev.use=dev.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.cycles.volume_step_rate=5.
    s.cycles.max_bounces=4;s.render.use_persistent_data=True;s.render.image_settings.compression=18
    s.render.resolution_percentage=100
def stills(label,width,samples,keys):
    setup();s.render.resolution_x=int(width);s.render.resolution_y=int(width)*9//16;s.cycles.samples=int(samples)
    for key in keys:
        s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('B47 '+key+' '))
        s.render.filepath=str(d/(label+'-'+key+'.png'))
        b.ops.render.render(write_still=True)
def track():
    o=cam('V',(0,0,0),(1,1,1),51,'右舷下层掠影')
    s.render.fps=24;s.render.fps_base=1;s.frame_start=1;s.frame_end=96
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5
    for frame in range(0,98):
        u=(frame-1)/95
        at=Vector((380+31*u,-9+62*u,-107+4*u))
        a=math.radians(31+24*u)
        off=Vector((100*math.sin(a),-100*math.cos(a),27+14*u))
        o.location=at+off;o.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
        o.keyframe_insert(data_path='location',frame=frame);o.keyframe_insert(data_path='rotation_euler',frame=frame)
        o.data.dof.focus_distance=off.length;o.data.dof.keyframe_insert(data_path='focus_distance',frame=frame)
    s.frame_set(1)
if __name__=='__main__':
    if not any(o.name.startswith('B47 A ') for o in s.objects):rig()
    stills(*sys.argv[sys.argv.index('--')+1:])
