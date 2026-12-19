from pathlib import Path
import os,sys,random,time,json
from math import *
import bpy as b,bmesh
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parents[1];s=b.context.scene
os.environ['OPTIX_CACHE_PATH']=os.environ['CUDA_CACHE_PATH']=str(D.parent/'cache')
rev=int(sys.argv[sys.argv.index('--')+1]);assert rev==11
def run(n):exec(compile((D/'src'/(n+'.py')).read_text(encoding='utf8'),n+'.py','exec'),globals())
root=next(o for o in s.objects if o.get('舰号')=='24');shell=next(iter(root.users_collection))
eq,hab,bay,lum=[next(g for g in b.data.collections if g.name.startswith('24   /   '+k)) for k in 'BCDE']
def group(n):
 g=b.data.collections.new('24   /   '+n);s.collection.children.link(g);return g
fore=group('F    刃形艏甲与中轴');rear=group('G    双环与扁口推进舱')
for o in list(root.children):
 if any(k in o.name for k in ['分水艏','内缘除冰管','推进舱','推进室','错齿热屏','扩张段']) or (o.type=='LIGHT' and o.location.y<-230):
  b.data.objects.remove(o,do_unlink=True)
b.data.orphans_purge(do_recursive=True)
random.seed(3860);U=random.uniform;C=random.choice
run('mesh')
def gm(n):return b.data.materials['VS   /   '+n]
ash,pale,ice,slate,graph,ink,pit,alu,bronze,gold,red,warm,cool,nav=[gm(k) for k in ['高温陶瓷','耐烧蚀白','补片','钛灰','热盾','钝化层','密封缝','裸铝','热处理','航标黄','氧化红','工作灯','日光灯','航行灯']]
oxide=mat('旧朱砂',(.405,.035,.016),.27,.46);iron=mat('蓝钢',(.045,.065,.082),.72,.38)
ceramic=mat('冻灰',(.301,.319,.332),.37,.49);pearl=mat('残存白漆',(.62,.581,.496),.19,.51)
copper=mat('红铜',(.413,.171,.052),.69,.4);soot=mat('积碳',(.016,.019,.021),.18,.68);brass=mat('热蚀铬',(.21,.194,.154),.8,.36)
faded=mat('残红',(.254,.035,.018),.38,.5);dusk=mat('褪色蓝黑',(.036,.061,.077),.41,.47)
for m in [oxide,ceramic,pearl,iron,brass,faded,dusk]:
 t=m.node_tree
 for n in t.nodes:
  if n.type=='VALTORGB':
   el=n.color_ramp.elements;el[0].position=.341;el[0].color=(.017,.018,.021,1)
   if m in (oxide,faded):el[1].position=.423;el[1].color=(.151,.109,.086,1);el[-1].color=(.33,.256,.218,1)
  if n.type=='BUMP':n.inputs['Distance'].default_value=.037
def flare(name,c,e):return mat(name,c,.31,.4,e)
def word(st,p,h,m,ax,up,col):
 font=b.data.curves.new(st,'FONT');font.body=st;font.align_x='CENTER';font.align_y='CENTER';font.size=h;font.extrude=.006;font.resolution_u=6;font.space_character=1.08
 o=obj('漆标   /   '+st,font,col);font.materials.append(m);o.location=p;o.rotation_euler=Matrix((ax.normalized(),up.normalized(),ax.cross(up).normalized())).transposed().to_euler()
run('bow');random.seed(870);run('tail')
run('metal')
run('finishbow')
run('details')
run('finish')
run('plume')
def inspection(name,pos,aim,lens):
 data=b.data.cameras.new(name);cam=b.data.objects.new(name,data);s.collection.objects.link(cam)
 v=V(aim)-V(pos);cam.location=pos;cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler();data.clip_start=.2;data.clip_end=1e8;data.lens=lens;data.sensor_width=36;data.dof.use_dof=True;data.dof.focus_distance=v.length;data.dof.aperture_fstop=3.2;data.dof.aperture_blades=9
 return cam
a=inspection('24 A  /  艏部检查',(-286,463,203),(0,159,7),51)
z=inspection('24 B  /  推进室',(168,-626,148),(0,-302,2),46)
ref=inspection('24 C  /  参考图角度',(-850,978,674),(0,-7,0),81)
s.name='望舒  /  精雕 %02d'%rev;s.render.filepath='//renders/P11-'
s.frame_set(190)
b.data.orphans_purge(do_recursive=True)
s.cycles.samples=64;s.cycles.adaptive_threshold=.028
if 'save' in sys.argv:
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Vigil-24-Pass11.blend'),compress=True,copy=True)
else:
 pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX'
 for device in pref.get_devices_for_type('OPTIX'):device.use=device.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.cycles.samples=64
 out=D/('r%d'%rev);out.mkdir(exist_ok=True)
 s.frame_set(101);orig=ref;s.timeline_markers.clear()
 for nm,cam in [('Bow',a),('Stern',z),('Wide',orig)]:
  if (out/(nm+'.png')).exists():continue
  s.camera=cam;s.render.use_motion_blur=False;s.render.filepath=str(out/(nm+'.png'))
  print(nm,cam.name,flush=True);b.ops.render.render(write_still=True)
print('DONE')
