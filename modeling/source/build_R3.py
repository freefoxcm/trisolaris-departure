"""Run in Blender on Keel-R2.blend from this directory. Leave the R2 master untouched."""
import bpy as b, json, sys
from pathlib import Path
from mathutils import Vector
s=b.context.scene
O=b.data.objects
root=O['Mothership'].parent
number=lambda i:f'{i:02d}'
def save_json(name,value):
 Path(name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
def reclassify():
 assert s['修订'].startswith('R2') and s.camera.name=='Dolly'
 assert not Path('Keel-R3.blend').exists()
 rows=json.loads(Path('positions-R2.json').read_text(encoding='utf8'))
 ships={number(i):O[r[0]] for i,r in enumerate(rows,1)}
 assert len(ships)==21 and all(o.parent==root for o in ships.values())
 roles={'Escort':'护卫舰','Mothership':'母舰','Supply':'补给舰','Watch':'预警舰','Scout':'侦察舰'}
 reserve={}
 for key in ('08','15','16','17'):
  obj=ships.pop(key)
  assert obj.name.startswith('Strike') and len(obj.children)==4 and all(ch.type=='LIGHT' for ch in obj.children)
  reserve[key]={'localXYZ':list(obj.location),'offsetKm':rows[int(key)-1][1:],'pair':obj['编队对位'],'opposite':obj['对舰编号']}
  for child in list(obj.children):
   light=child.data
   O.remove(child,do_unlink=True)
   if not light.users:b.data.lights.remove(light)
  mesh=obj.data
  O.remove(obj,do_unlink=True)
  if not mesh.users:b.data.meshes.remove(mesh)
 for key,name in [('06','Scout'),('07','Scout.001')]:
  o=ships[key]
  assert o.name.startswith('Strike')
  o.name=name;o.data.name=name
  o['舰名']='三体舰队 · '+key+' 侦察舰'
 for key,o in ships.items():
  o['舰号']=key
  o['舰种']=roles[o.name.split('.')[0]]
 # The old camera no longer has its subject at that position. Keep it on the moving fleet.
 cam=O['Strike inspection']
 cam.name=cam.data.name='Scout inspection'
 assert cam.parent==root
 offset=Vector((154,-161,127));aim=Vector((0,-6,5))
 cam.location=ships['07'].location+offset
 cam.rotation_euler=(aim-offset).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=50
 cam.data.dof.focus_distance=(offset-aim).length*5000
 cam['舰号']='07'
 for shot in ('Stern','Bow','Angle'):
  cam=O['R2 '+shot]
  cam.name=cam.data.name='R3 '+shot
 s['修订']='R3 · 三体舰队 · 侦察舰编队'
 s['修订说明']='01 号母舰居中，左右八对共 17 艘。06、07 号侦察舰领航。'
 s['镜头说明']=s['镜头说明'].replace('Strike inspection','Scout inspection').replace('护卫、攻击和预警','护卫、侦察和预警')
 s['审核机位']='R3 Stern / R3 Bow / R3 Angle'
 s['预留舰位']=json.dumps(reserve,ensure_ascii=False)
 s['在编数量']=len(ships)
 s.frame_set(820)
 b.context.view_layer.update()
 roster={key:{'object':o.name,'role':o['舰种'],'opposite':o.get('对舰编号'),'pair':o.get('编队对位'),'offsetKm':rows[int(key)-1][1:]} for key,o in ships.items()}
 save_json('R3-roster.json',{'count':len(ships),'active':roster,'vacant':reserve,'reference':root.name})
 save_json('positions-R3.json',[[o.name,*roster[k]['offsetKm']] for k,o in ships.items()])
 assert len([o for o in s.objects if o.type=='MESH' and o.parent==root])==17
 assert not any(o.name.startswith('Strike') for o in s.objects)
 b.ops.wm.save_as_mainfile(filepath=str(Path('Keel-R3.blend').resolve()),copy=True)
def render():
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='OPTIX'
  devices=p.get_devices_for_type('OPTIX')
  for device in devices:device.use=device.type=='OPTIX'
  if any(device.type=='OPTIX' for device in devices):s.cycles.device='GPU'
 except Exception as error:print(error)
 s.render.use_persistent_data=True
 s.render.use_motion_blur=False
 s.cycles.samples=32
 s.render.image_settings.file_format='PNG'
 for shot in ('Angle','Stern','Bow'):
  s.camera=O['R3 '+shot]
  out=Path('R3-Fleet-'+shot+'.png').resolve()
  s.render.filepath=str(out)
  print('RENDER',out,flush=True)
  if not out.exists():b.ops.render.render(write_still=True)
if not s['修订'].startswith('R3'):reclassify()
if 'render' in sys.argv:render()
