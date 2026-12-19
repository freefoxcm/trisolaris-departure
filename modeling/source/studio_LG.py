# Produce a small, editable companion scene from the saved fleet.
import bpy as b, bmesh, json
from pathlib import Path
from mathutils import Vector, Matrix
s=b.context.scene
s.frame_set(820)
source=b.data.objects['Strike.001']
camera=json.loads(Path('LF-Bow07.json').read_text())
original_position=source.matrix_world.translation.copy()
source_faces=len(source.data.polygons)
sun=[(o.data.copy(),o.matrix_world.copy()) for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN']
# New datablocks only. The source project is never saved over.
scene=b.data.scenes.new('07  ·  攻击舰')
scene.world=s.world.copy()
scene.render.engine='CYCLES'
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.cycles.samples=36
scene.cycles.use_denoising=True
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//Strike-07.png'
b.context.window.scene=scene
def collection(name):
 col=b.data.collections.new(name)
 scene.collection.children.link(col)
 return col
hull=collection('01   舰体')
gear=collection('02   武器外观')
studio=collection('03   摄影与照明')
palette={3:(.24,.16,.09),9:(.062,.07,.08),13:(.32,.36,.4),17:(.81,.82,.77),21:(.4,.42,.46),24:(.51,.54,.57),25:(.18,.19,.2),30:(.62,.63,.63),32:(.62,.061,.024),34:(.024,.03,.045),50:(.04,.38,.875),51:(.24,.71,1),52:(.14,.18,.22),53:(.36,.37,.39),54:(.72,.71,.64),55:(.58,.052,.024)}
for j,m in enumerate(source.data.materials):
 if not m:continue
 m.diffuse_color=(*palette.get(j,(.29,.31,.34)),1)
 if m.node_tree:
  for node in m.node_tree.nodes:
   if node.type=='BEVEL' and not node.inputs['Radius'].is_linked:
    node.inputs['Radius'].default_value/=5000
parts=[]
for index in [None,2,3,4,5,6,7,8,9]:
 obj=source.copy()
 obj.data=source.data.copy()
 obj.parent=None
 obj.matrix_world=Matrix.Identity(4)
 obj.animation_data_clear()
 obj.name='07  ·  '+(source.vertex_groups[index].name[5:] if index else '舰体')
 obj.data.name=obj.name
 (gear if index else hull).objects.link(obj)
 bm=bmesh.new()
 bm.from_mesh(obj.data)
 deform=bm.verts.layers.deform.active
 remove=[v for v in bm.verts if (index not in v[deform] if index else any(k>=2 for k in v[deform].keys()))]
 bmesh.ops.delete(bm,geom=remove,context='VERTS')
 if index:
  center=sum((v.co for v in bm.verts),Vector())/len(bm.verts)
  if index in (6,7):
   # The existing collar is the first connected island in each side group.
   ring=list(bm.verts)[:320]
   center=sum((v.co for v in ring),Vector())/len(ring)
  bm.transform(Matrix.Translation(-center))
  obj.location=center
  obj.parent=parts[0]
 bm.to_mesh(obj.data)
 bm.free()
 for group in list(obj.vertex_groups)[::-1]:
  if (index and group.index!=index) or (not index and group.index>=2):obj.vertex_groups.remove(group)
 parts.append(obj)
assert sum(len(o.data.polygons) for o in parts)==source_faces
for data,mat in sun[:3]:
 o=b.data.objects.new('日光',data)
 studio.objects.link(o)
 o.matrix_world=mat
 o.location=mat.to_quaternion()@Vector((0,0,150))
 o.hide_set(True)
cam=b.data.cameras.new('07')
ob=b.data.objects.new('07  ·  舰艏',cam)
studio.objects.link(ob)
scene.camera=ob
ob.rotation_mode='QUATERNION'
ob.rotation_quaternion=camera['rotation']
ob.location=(Vector(camera['position'])-original_position)/5000
cam.lens=camera['lens']
cam.sensor_fit='HORIZONTAL'
cam.shift_x,cam.shift_y=camera['shift']
cam.clip_end=2000
for stored in list(b.data.scenes):
 if stored!=scene:b.data.scenes.remove(stored)
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.camera=ob
   sp.clip_start=.05
   sp.clip_end=3000
   sp.lens=58
   sp.shading.type='SOLID'
   sp.shading.color_type='MATERIAL'
   sp.shading.show_cavity=True
   sp.shading.cavity_type='BOTH'
   sp.overlay.show_overlays=False
   rv=sp.region_3d
   rv.view_perspective='PERSP'
   rv.view_location=(0,-11,5)
   rv.view_distance=132
   rv.view_rotation=Vector((-158,159,-145)).to_track_quat('-Z','Y')
b.context.view_layer.objects.active=parts[-1]
parts[-1].select_set(True)
b.context.view_layer.update()
print([(obj.name,len(obj.data.polygons)) for obj in parts])
b.data.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(Path('Strike-07-LG.blend').resolve()),copy=True,compress=True)
