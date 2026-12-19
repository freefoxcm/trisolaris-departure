import bpy as b,sys,numpy as np
from pathlib import Path
D=Path(__file__).parent
s=b.context.scene;o=s.objects['Mothership']
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,240,24,1920,1080)
assert s.render.use_motion_blur and s.render.resolution_percentage==100
assert all(abs(v)<.001 for v in o.location)
for f in [1,36,72,73,110,144,145,201,240]:
 s.frame_set(f);print(f,s.camera.name,s.camera.data.lens,tuple(round(v,3) for v in s.camera.location))
 assert s.camera.name[:2]==('01' if f<=72 else '02' if f<145 else '03') and s.camera.data.dof.use_dof
for ob in s.objects:
 if ob.type=='MESH':
  assert all(np.isfinite(np.array(ob.bound_box)).flat)
print('Flat deck max',max(v[1] for v in o.bound_box),'poly total',sum(len(a.data.polygons) for a in s.objects if a.type=='MESH'))
print('unpacked external',[(a.name,a.filepath) for a in b.data.images if a.source=='FILE' and a.filepath and not a.packed_file])
for ob in s.objects:
 if ob.name.startswith('工位 / 齐平'):print('deck',list(ob.bound_box[0]),list(ob.bound_box[6]))
# Evaluate open textile surfaces after the fabric thickness modifier.
src=(D.parent/'tri_check.py').read_text(encoding='utf8')
src=src.replace("bm=bmesh.new();bm.from_mesh(n.data)","bm=bmesh.new();bm.from_mesh(n.evaluated_get(dg).data if any(u.type=='SOLIDIFY' for u in n.modifiers) else n.data)")
exec(src)
