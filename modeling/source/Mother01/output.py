import json
out=D/('r%d'%rev);out.mkdir(exist_ok=True)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_start=.1;v.clip_end=1e8;v.region_3d.view_distance=1540;v.region_3d.view_location=(0,340,30);v.region_3d.view_rotation=V((-1,.8,-.64)).to_track_quat('-Z','Y');v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
b.context.view_layer.objects.active=o;o.select_set(True)
def check_view(pos,target,focal=50):
 d=b.data.cameras.new('外观检查');c=b.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=pos;c.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
 d.lens=focal;d.clip_end=100000000;d.clip_start=.2
 return c
inspection=[check_view((-1120,1890,715),(0,460,20),46),check_view((-1060,-870,-648),(0,300,0),43),check_view((440,-524,345),(0,54,24),52)]
s.frame_set(286)
s.camera=cams[-1]
print('OBJECTS',[(a.name,len(a.data.polygons)) for a in ships.objects],flush=True)
if 'save' in sys.argv:
 s.render.use_file_extension=True
 b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01.blend'),compress=True,copy=True)
else:
 s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=20
 frames=[39,125,268] if 'angles' not in sys.argv else [-1,-2,-3]
 if rev==4:frames=[39,125,-2]
 if rev==5:frames=[-1,-2,-3]
 if rev==6:frames=[39,-2,-3]
 if rev==7:frames=[39,125,-3]
 for f in frames:
  if f>0:s.frame_set(f);s.camera=cams[0 if f<85 else 1 if f<181 else 2]
  else:
   s.timeline_markers.clear();s.camera=inspection[-f-1];s.render.use_motion_blur=False
  s.render.filepath=str(out/(str(f)+'.png'))
  print('STILL',f,s.camera.name,flush=True)
  b.ops.render.render(write_still=True)
