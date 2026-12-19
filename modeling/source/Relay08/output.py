s.name='08    /    白鹭 · 通讯值更'
s['舰号']='08';s['舰种']='通讯舰';s['坐标']='R3 局部坐标 (1240, 1200, 140) · 此处以 08 为原点，1 单位 = 1 米'
s.render.filepath='//frames/Egret-'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_start=.2;v.clip_end=5e7;v.region_3d.view_distance=600;v.region_3d.view_location=(0,0,-60);v.region_3d.view_rotation=V((-.31,-1,-.31)).to_track_quat('-Z','Y');v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
print('COUNT',len(s.objects),sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),flush=True)
s.frame_set(174)
if 'save' in sys.argv:
 b.ops.wm.save_as_mainfile(filepath=str(D/'Egret-08.blend'),compress=True)
else:
 out=D/('r%d'%rev);out.mkdir(exist_ok=True)
 s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=16
 for f in [32,96,176]:
  s.frame_set(f);print('FRAME',f,s.camera.name,flush=True);s.render.filepath=str(out/(str(f)+'.png'));b.ops.render.render(write_still=True)
