# Transient low-resolution motion check. All production settings were saved before this step.
def motion_check(cam,ob):
 ship=vessels[19];dest=Path('HM-motion');dest.mkdir(exist_ok=True)
 s.camera=ob;s.render.use_motion_blur=False
 for v in vessels:v.visible_camera=(v==ship)
 for rid in (20,21):objects['Radar.%d'%rid].visible_camera=objects['Array.%d'%rid].visible_camera=(rid==20)
 s.render.resolution_x=896;s.render.resolution_y=504;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=5
 s.cycles.use_animated_seed=False
 cam.lens=34.75
 for ix in range(96):
  number=820+ix*2.5
  s.frame_set(int(number),subframe=number-int(number))
  if ix<60:
   vec=Vector((221,-315,-61));look=Vector((0,-7,0));cam.lens=34.75
  else:
   vec=Vector((60,88,89));look=Vector((0,-10,19));cam.lens=64.
  ob.location=ship.matrix_world.translation+vec*S
  ob.rotation_quaternion=(look-vec).to_track_quat('-Z','Y')
  path=dest/('%04d.png'%ix)
  if not path.exists():
   s.render.filepath=str(path.resolve())
   b.ops.render.render(write_still=True)
 print('SWEEP FINISHED',flush=True)
motion_check(cam,camera)
# render sweep
