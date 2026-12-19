import bpy as b,bmesh,numpy as np,sys
from math import sin,cos,tau
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
s=b.context.scene;o=s.objects['Mothership'];m=o.data
ships=o.users_collection[0]
def verts(mesh):
 xyz=np.empty(3*len(mesh.vertices),'f');mesh.vertices.foreach_get('co',xyz);return xyz.reshape(-1,3)
def links(mesh):
 a=np.empty(2*len(mesh.edges),'i');mesh.edges.foreach_get('vertices',a);return a.reshape(-1,2)
def whole(mask,edges):
 while True:
  cross=edges[mask[edges[:,0]]^mask[edges[:,1]]]
  if not len(cross):return mask
  mask[cross.ravel()]=True
def zone(label):
 return next(x.index for x in o.vertex_groups if x.name.startswith(label))
pts=verts(m);E=links(m)
gid=np.full(len(pts),-1,'i')
for v in m.vertices:
 for u in v.groups:gid[v.index]=u.group
X,Y,Z=pts.T
tower=whole(gid==zone('03 ·'),E)
trim=(gid==zone('05 ·'))&(abs(X)<45)&(Y>188)&(Y<231)&(Z>88)
remove=whole((gid==zone('舰背主造型'))|trim,E)
print('selection',tower.sum(),remove.sum(),trim.sum(),pts[tower].min(0),pts[tower].max(0),flush=True)
assert tower.sum()==24515 and remove.sum()==177192 and not (tower&remove).any()
assert np.all((gid[tower]<0)|(gid[tower]==zone('03 ·')))
b.ops.object.select_all(action='DESELECT');b.context.view_layer.objects.active=o;o.select_set(True)
bm=bmesh.new();bm.from_mesh(m)
bm.verts.ensure_lookup_table()
for f in bm.faces:f.select=False
for e in bm.edges:e.select=False
for v in bm.verts:v.select=bool(tower[v.index])
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(remove).tolist()],context='VERTS')
bm.select_mode={'VERT'};bm.select_flush_mode();bm.to_mesh(m);bm.free();m.update()
b.context.tool_settings.mesh_select_mode=(True,False,False)
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.separate(type='SELECTED');b.ops.object.mode_set(mode='OBJECT')
island,=[ob for ob in b.context.selected_objects if ob!=o]
assert len(island.data.vertices)==tower.sum()
island.name=island.data.name='01 · 主塔台（独立）'
island.parent=o;island.matrix_parent_inverse=Matrix.Identity(4)
island.data.transform(Matrix.Translation((33,-435,-72)))
island.location=(0,206,82)
bm=bmesh.new();bm.from_mesh(island.data)
# Give the collinear closure faces on window mullions a submillimetre return.
for k in range(4):
 bad=[f for f in bm.faces if f.calc_area()<1e-9]
 if not bad:break
 for f in bad:
  for j,v in enumerate(f.verts):
   v.co.y+=.00024*((j%3)-1)
   v.co.z+=.00016*((j+1)%2)
bm.normal_update()
assert all(f.calc_area()>1e-9 for f in bm.faces)
bm.to_mesh(island.data);bm.free();island.data.update()
for vg in list(island.vertex_groups):
 if not vg.name.startswith('03 ·'):island.vertex_groups.remove(vg)
for vg in list(o.vertex_groups):
 if vg.name.startswith(('03 ·','舰背主造型')):o.vertex_groups.remove(vg)
# Keep the two guardrails accessible at the port edge
steps=s.objects['精修 / 系留点、检修车与踏步'].data
q=verts(steps);mask=whole((q[:,0]>19)&(q[:,0]<26)&(q[:,1]>363)&(q[:,1]<499),links(steps))
assert mask.sum()==320
q[mask,0]-=83.5
steps.vertices.foreach_set('co',q.ravel());steps.update()
M=list(m.materials)
iron,slate,deck,steel,fog,cer,ivory,amber=1,9,26,21,24,30,17,19
source=(D/'yard.py').read_text(encoding='utf8')
exec(source[source.index('class Group:'):source.index('def beam(')])
exec(source[source.index('def strut('):source.index('def pipe(')])
# Bridge saddle with an internal load path down to the closed hull, no exposed underside gap.
def tier(rows,k):
 g.loft([[(x,y+center,z) for x,y in corners(w,d,c)] for z,w,d,c,center in rows],k)
tier([(34,71,140,14,201),(58,85,155,10,204),(68,92,161,10,206),(76,98,161,7,206)],slate)
tier([(66.5,92,139,8,217),(74,102,140,7,217),(78.5,105,145,6,215)],fog)
tier([(75.4,97,157,7,206),(78,106,163,5,206),(79.6,106,163,5,206)],iron)
tier([(79.45,106.4,163.4,5,206),(80.1,108,165,5,206),(81.73,108,165,5,206),(82,107.4,164.4,5,206)],fog)
box(0,206,81.97,85,151,.13,slate,12)
for sg in (-1,1):
 for side in (-1,1):
  x=sg*58*.791;y=206+side*83*.855
  box(x,y,82.22,13.56,18.42,.68,iron,2.4)
  box(x,y,82.56,12.58,17.64,.22,steel,2.05)
 for i,(a,e) in enumerate([(142,176),(178,204),(206,239),(241,271)]):
  y=(a+e)/2
  box(sg*53.06,y,80.47,2.28,e-a,1.24,slate,.4)
  box(sg*54.19,y,80.52,.19,e-a-2,.48,steel if i!=2 else 6,.06)
  box(sg*45,y,82,8,e-a-2,.22,iron,.83)
  box(sg*45,y,82.13,7.42,e-a-2.69,.16,fog if i%2 else slate,.64)
  for yy in (a+2,e-2):box(sg*45,yy,82.24,4,.54,.17,steel,.08)
 for x in [-26,-15,15,26]:
  box(x,206+sg*82.49,80.87,6,.23,.48,iron,.11)
  box(x,206+sg*82.62,80.87,3.3,.085,.29,6,.04)
 for y in [153,196,247,268]:
  box(47.6*sg,y,71.8,6.2,5.6,13.85,slate,.89)
  box(50.78*sg,y,75,1.1,4.5,6.2,steel,.21)
foundation=g.end('主塔台 · 后置承台',.09)
# Low ramp between the base and the mid platform. Preserve the elevator at Y=336.
for j in range(55):
 h=(55-j)*10/56
 box(-29,288.55+j*.31,71.87+h/2,7,.32,h+.26,fog if j%9 else slate,.033)
for sg in (-1,1):
 x=-29+sg*3.43
 for j in range(10):
  y=288.55+j*1.86;z=72+(55-6*j)*10/56
  line((x,y,z-.33),(x,y,z+1.12),.064,steel,10)
 for h in [-.11,.54,1.1]:
  line((x,288.55,72+55*10/56+h),(x,305.29,72+10/56+h),.075 if h>0 else .19,amber if h>0 else iron,12)
stairs=g.end('承台 · 登台阶梯',.011)
s.frame_set(268);s.camera=s.objects['03 · 近地轨道']
b.context.view_layer.update()
tree=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
for y in (307,335,372,383,395,425,460,487,505):
 print('surface',y,[round(tree.ray_cast((x,y,200),(0,0,-1))[0].z,3) for x in [-63,-55,-30,0,25,55,63]])
# Clear former footprint, with fine low-profile corner markings only
for sx in (-1,1):
 for sy in (-1,1):
  x=sx*51;y=445+sy*58
  box(x-sx*4.8,y,72.028,10.3,.65,.065,ivory,.08)
  box(x,y-sy*5.2,72.028,.64,9.79,.065,ivory,.08)
  for j in range(3):box(x-sx*(13+j*1.5),y,72.026,.69,.64,.062,amber,.07)
mark=g.end('中部平台 · 边角标记',.009)
for obj in (o,island,foundation,stairs,mark):
 bm=bmesh.new();bm.from_mesh(obj.data)
 print('mesh',obj.name,len(bm.faces),sum(not e.is_manifold for e in bm.edges),sum(f.calc_area()<1e-9 for f in bm.faces));bm.free()
b.ops.object.select_all(action='DESELECT')
island.select_set(True);b.context.view_layer.objects.active=island
s['修订']='主塔台后移 229 米，右移 33 米，原整流罩移除。原塔位为平台，保留两座升降台。'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=0
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-Aft.blend'),compress=True,copy=True)
