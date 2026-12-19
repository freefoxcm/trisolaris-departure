from locked import install,pose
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
# Tame specular sparkle and establish the orbital light side.
s.cycles.blur_glossy=1.08
s.cycles.sample_clamp_direct=17.
for n in ['Sphere','低层云底','中层云脊','高层云顶','高层大气']:
 O[n].delta_location=(330000,0,-500000)
for a in s.objects:
 if a.type=='LIGHT' and '尾缘漫射' in a.name:
  a.data.energy*=.69
# Luminance accents for distant hulls.
s['舷侧流光']=1.34
s['等离子羽流']=1.12
for ob in O['Mothership'].children:
 if ob.type=='LIGHT' and '工作灯' in ob.name:ob.data.color=(1,.65,.38)
