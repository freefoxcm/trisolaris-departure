from pathlib import Path
import numpy as np,sys
from mathutils import Matrix,Vector
exec(Path('yard_LG.py').read_text(encoding='utf8').split('# Static sci-fi')[0])
s.frame_set(820)
s.render.use_motion_blur=False
s.render.resolution_percentage=100
s.cycles.samples=36
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
cam=b.data.cameras.new('LG inspection')
ob=objects.new('LG inspection',cam)
s.collection.objects.link(ob)
s.camera=ob
cam.clip_start=100
cam.clip_end=1.5e8
cam.sensor_width=36
cam.sensor_fit='HORIZONTAL'
cam.dof.use_dof=False
ob.rotation_mode='QUATERNION'
def proof(ship,out,data):
 for item in s.objects:
  if item.type=='MESH' and item.parent:item.visible_camera=item==ship
 b.context.view_layer.update()
 s.render.filepath=os.path.abspath(out+'.png')
 Path(out+'.json').write_text(json.dumps(data,indent=2))
 print('VIEW',out,flush=True)
 b.ops.render.render(write_still=True)
if 'regular' not in sys.argv:
 ship=vessels[5]
 basis=axes(5).to_3x3().normalized()
 x,y,z=basis.col
 with b.data.libraries.load(str(Path('Keel-LF.blend').resolve()),link=False) as (src,dest):
  dest.meshes=[ship.data.name]
 before=dest.meshes[0]
 assert len(before.vertices)==len(ship.data.vertices)
 curr=np.empty(len(before.vertices)*3,np.float32)
 old=np.empty_like(curr)
 ship.data.vertices.foreach_get('co',curr)
 before.vertices.foreach_get('co',old)
 for kind,direction,up in [('Rear06',-y,z),('Front06',y,z)]:
  right=up.cross(direction)
  ob.rotation_quaternion=Matrix((right,up,direction)).transposed().to_quaternion()
  ob.location=ship.matrix_world.translation+(direction*228+z*5.85)*S
  cam.type='ORTHO';cam.ortho_scale=62*S
  data=dict(id=6,ortho=62,position=list(ob.location),rotation=list(ob.rotation_quaternion),frame=820)
  proof(ship,'LG-'+kind,data)
  ship.data.vertices.foreach_set('co',old);ship.data.update()
  proof(ship,'LF-'+kind,data)
  ship.data.vertices.foreach_set('co',curr);ship.data.update()
 cam.type='PERSP'
for label in ['Aft06','Joint06','Bow07','Detail08','Port16','Low17','Deck15']:
 info=json.loads(Path('LF-'+label+'.json').read_text())
 ship=vessels[info['id']-1]
 cam.lens=info['lens']
 cam.shift_x,cam.shift_y=info['shift']
 ob.location=info['position']
 ob.rotation_quaternion=info['rotation']
 proof(ship,'LG-'+label,info)
