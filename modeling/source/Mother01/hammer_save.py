cams=[shot('垂舷 / 全舰',(1610,-817,541),(0,363,-46),47),shot('垂舷 / 舰腹',(1500,1420,-435),(0,487,-38),43),shot('垂舷 / 侧面',(1185,6,-132),(249,417,-124),46)]
sun=b.data.lights.new('地球反照 · 舷侧','SUN');sun.angle=.55;sun.energy=1.16;sun.color=(.56,.75,1)
a=b.data.objects.new(sun.name,sun);light.objects.link(a);a.parent=o;a.rotation_euler=V((-1,.52,.48)).to_track_quat('-Z','Y').to_euler()
b.context.view_layer.update()
if 'save' in sys.argv:
 s['垂舷']='07  /  锤形垂舷     ·     整组可隐藏，左右舷可分别编辑。'
 b.ops.object.select_all(action='DESELECT')
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.clip_end=1e8
   r=v.region_3d;r.view_perspective='PERSP';r.view_location=(0,370,-40)
   r.view_rotation=cams[0].rotation_euler.to_quaternion();r.view_distance=1620
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-Hammer.blend'),compress=True,copy=True)
if 'preview' in sys.argv:
 sys.path.insert(0,str(D));from camera import gpu
 gpu();s.timeline_markers.clear();s.render.use_persistent_data=True;s.render.use_motion_blur=False
 s.render.resolution_x=1600;s.render.resolution_y=900;s.cycles.samples=20
 if 'draft' in sys.argv:s.render.resolution_percentage=80;s.cycles.samples=8
 for label,cam in zip(['Hero','Belly','Detail'],cams):
  if 'draft' in sys.argv and label=='Belly':continue
  s.camera=cam;s.render.filepath=str(D/('Hammer-'+label+'.png'));b.ops.render.render(write_still=True)
