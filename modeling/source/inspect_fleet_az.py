import bpy,math
s=bpy.context.scene
assert s.camera.name=='Dolly'
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1,1800,60,1920,1080,100)
assert s.render.use_motion_blur and s.camera.data.dof.use_dof
assert not bpy.utils.blend_paths()
for name in ('Crown inspection','Supply inspection'):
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
assert len(groups['Mothership'])==8
assert len(groups)==15
values=[]
for f in (1,300,710,1170,1590,1800):
 s.frame_set(f)
 v=bpy.data.materials['三体舰队 · 霜蓝弧光'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
 values.append(round(v,3))
print('Emission sample values',values)
assert len(set(values))>3
exec(compile(open('inspect_trisolaris.py',encoding='utf-8-sig').read(),'inspect_trisolaris.py','exec'))
