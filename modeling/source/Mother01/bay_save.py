def shot(label,p,t,lens):
 d=b.data.cameras.new(label);c=b.data.objects.new(label,d);shots.objects.link(c)
 c.parent=o;c.location=p;c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
 d.lens=lens;d.clip_start=.11;d.clip_end=1e8;d.dof.use_dof=True;d.dof.focus_distance=(V(t)-V(p)).length;d.dof.aperture_fstop=5.6;return c
shot('甲板 / 井口',(199,330,292),(0,451,55),46)
shot('机库 / 观察廊',(78,418,36),(-35,475,42),24)
shot('甲板 / 两舷',(0,216,982),(0,448,65),43)
shot('甲板 / 舷侧',(395,357,122),(273,455,76),57)
s['修订']='主塔台后移，中央机库 L01 独立升降，移除甲板作业艇，保留空机位。'
s['升降台']='选中 L01 后按 G Z 拖动，位置 Z = 72 m 齐平，30 m 到达机库。'
no=b.data.texts.new('00 · L01 操作')
no.write('中央升降台 L01\n\n选中 L01，按 G 再按 Z 即可升降。按 N 打开侧栏，在「项目」中输入位置 Z，72 米为甲板，30 米为机库。行程 42 米。\n\n打开时台面与甲板齐平。若要查看内部，先降到 30 米。在大纲视图的「05 / 检查机位」选择机库观察廊相机，按 Ctrl + 小键盘 0 切换。原有三段时间线镜头保留。\n')
s.frame_set(268);s.camera=s.objects['03 · 近地轨道']
b.ops.object.select_all(action='DESELECT');lift.select_set(True);b.context.view_layer.objects.active=lift
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
  v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=0
  v.region_3d.view_distance=619;v.region_3d.view_location=(0,451,56)
  v.region_3d.view_rotation=V((-.8,.53,-1.34)).to_track_quat('-Z','Y')
b.context.preferences.filepaths.save_version=0
b.context.view_layer.update()
for obj in [hull,*hold.objects,*flank.objects,lift]:
 bm=bmesh.new();bm.from_mesh(obj.data);print(obj.name,len(bm.faces),'bad',sum(not e.is_manifold for e in bm.edges),sum(f.calc_area()<1e-9 for f in bm.faces),flush=True);bm.free()
b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-Hangar.blend'),compress=True,copy=True)
