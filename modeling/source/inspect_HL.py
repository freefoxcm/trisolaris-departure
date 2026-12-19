import bpy,math
s=bpy.context.scene
assert s.camera.name=='Dolly'
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1,1800,60,1920,1080,100)
assert s.render.use_motion_blur and s.camera.data.dof.use_dof
assert not bpy.utils.blend_paths()
for name in ('Crown inspection','Bow inspection','Island inspection','Supply inspection'):
 assert bpy.data.objects[name].type=='CAMERA'
groups={}
for o in s.objects:
 if o.type!='MESH' or not o.vertex_groups:continue
 counts={g.index:0 for g in o.vertex_groups}
 for v in o.data.vertices:
  for g in v.groups:counts[g.group]+=1
 assert min(counts.values())>0
 groups[o.name]=[counts[g.index] for g in o.vertex_groups]
print('Grouped detail meshes',groups)
assert len(groups['Mothership'])==15
assert len(groups)==21
assert all(len(groups[name])==(1 if name.startswith("Watch") else 2) for name in groups if name.startswith(("Watch","Supply")))
values=[]
for f in (1,300,710,1170,1590,1800):
 s.frame_set(f)
 v=bpy.data.materials['三体舰队 · 霜蓝弧光'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
 values.append(round(v,3))
print('Emission sample values',values)
assert len(set(values))>3
import bpy as bpy,math
from mathutils import Vector
sc=bpy.context.scene
assert sc['舰队名称']=='三体舰队'
globe=bpy.data.objects[next(o.name for o in sc.objects if o.type=='MESH' and o.data.materials[0].name=='Cirrus')]
ships0=[o for o in sc.objects if o.type=='MESH' and o.parent]
sc.frame_set(1)
planet=globe.matrix_world.translation
gap=min((o.matrix_world.translation-planet).length-max((o.matrix_world@Vector(p)-o.matrix_world.translation).length for p in o.bound_box) for o in ships0)-16111000-875000
assert gap>0
print('Min clearance bound km',gap/1000)
print('Scene',sc.name,ships0[0].parent.name)
sc.frame_set(1799)
import bpy as b,json,itertools,math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
s=b.context.scene
ships=[o for o in s.objects if o.parent and o.type=='MESH' and o.parent==s.objects['Mothership'].parent]
assert len(ships)==21
data=json.load(open('positions-HL.json'))
v={n:[x,y,z] for n,x,y,z in data}
for o in ships:
 assert v[o.name]==[round(x*5) for x in o.location]
 assert all(math.isfinite(x) for p in o.data.vertices for x in p.co)
boxes={o.name:[o.matrix_world@Vector(p) for p in o.bound_box] for o in ships}
for rid in (20,21):
 ring=s.objects['Radar.%02d'%rid]
 origin=ring.matrix_world.translation
 boxes[ring.parent.name]+=[origin+Vector((x,y,z))*5000 for x in (-100,100) for y in (-34,34) for z in (-100,100)]
for A,B in itertools.combinations(boxes.values(),2):
 assert any(max(p[i] for p in A)<min(p[i] for p in B) or max(p[i] for p in B)<min(p[i] for p in A) for i in range(3))
for name in ['Dolly','Top','Stern','Starboard','Ventral']:
 c=b.data.objects[name]
 pp=[world_to_camera_view(s,c,p) for n,pts in boxes.items() if name!='Ventral' or n=='Mothership' for p in pts]
 print(name,[(round(min(p[i] for p in pp),3),round(max(p[i] for p in pp),3)) for i in range(2)])
print('main camera',s.camera.name,s.render.engine,s.view_settings.view_transform,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_end,s.cycles.samples,len(b.utils.blend_paths()))
print('ship meshes',len(ships),'faces',sum(len(o.data.polygons) for o in ships))
for f in range(1,1801,15):
 s.frame_set(f)
 for o in ships:assert (o.matrix_world.translation-o.parent.matrix_world.translation-o.location*5000).length<4
print('120 timeline checks passed')
from mathutils.bvhtree import BVHTree
trees={o:BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in ships}
# Intersect observer rays with each ship's actual surface. Sample in fleet space.
print('Hull dimensions in km',tuple(round(x/1000,1) for x in b.data.objects['Mothership'].dimensions))
matches={}
closest=1e9
for f in sorted(set(range(1,1801,15))|{820,1800}):
 s.frame_set(f)
 c=s.camera;eye=c.matrix_world.translation
 inv=c.matrix_world.inverted()
 for target in ships:
  tr=target.matrix_world.translation
  near=(target.matrix_world.inverted()@eye)
  di=sum(max(0,min(p[q] for p in target.bound_box)-near[q],near[q]-max(p[q] for p in target.bound_box))**2 for q in range(3))**.5
  closest=min(closest,di*5)
  for offset in range(-9,10):
   pt=tr+Vector((0,offset*target.dimensions.y/20+(520*5000 if target.name=='Mothership' else 0),0))
   q=inv@pt
   if q.z>=0 or abs(q.x)>-q.z*18/33 or abs(q.y)>-q.z*18/33*9/16:continue
   d=(pt-eye).normalized()
   hit,_,_,dist=trees[target].ray_cast((eye-tr)/5000,d)
   if hit is None:continue
   for block in ships:
    if block==target:continue
    start=(eye-block.matrix_world.translation)/5000
    if trees[block].ray_cast(start,d,dist)[0] is not None:
     matches.setdefault((block.name,target.name),set()).add(f)
assert closest>1
print('Closest sampled camera / bounding box km',round(closest))
print('At 820', [pair for pair,times in matches.items() if 820 in times])
print('Occlusion samples',[(pair,len(times),min(times),max(times)) for pair,times in matches.items()])
print('Samples with overlap',len(set.union(*matches.values())))
