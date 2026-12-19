from cut5 import install,pose
old=[a for a in s.objects if a.type=='CAMERA']
s.timeline_markers.clear()
for a in old:b.data.objects.remove(a,do_unlink=True)
group=b.data.collections.get('00 · 摄影机 / 连续跟焦')
if group and len(group.objects)==0:b.data.collections.remove(group)
cams=install(s)
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.use_local_camera=False;v.camera=cams[-1]
s.frame_set(1730)

s.cycles.volume_biased=True
s.cycles.volume_step_rate=.8
s.cycles.volume_max_steps=128
for ob in s.objects:
 if ob.type=='MESH' and not ob.animation_data and not ob.constraints:
  a=ob.parent
  while a and not a.animation_data and not a.constraints:a=a.parent
  if not a:ob.cycles.use_motion_blur=False
for m in b.data.materials:
 if not m.node_tree:continue
 if any(n.type=='OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in m.node_tree.nodes):
  m.cycles.emission_sampling='NONE'
s['镜头说明']='8 个镜头 · 30 秒 / 60 fps · 1–1800'
