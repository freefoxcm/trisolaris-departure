from pathlib import Path
base=Path(__file__).resolve().parent
def load(name):exec(compile((base/(name+'.py')).read_text(encoding='utf8'),name+'.py','exec'),globals())
for file in ['base','hull','systems','dock']:load(file)
for i in range(2,rev+1):load('r%d'%i)
s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.32
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.volume_bounces=1
s.cycles.samples=24;s.cycles.adaptive_threshold=.046
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=12
s.render.filepath='//frames/Vigil-'
b.data.orphans_purge(do_recursive=True)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_start=.1;v.clip_end=1e8;v.region_3d.view_distance=860;v.region_3d.view_location=(0,0,0);v.region_3d.view_rotation=V((-1,-.94,-.74)).to_track_quat('-Z','Y');v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
if 'save' not in sys.argv:
 for o in root.children:
  for mod in o.modifiers:mod.show_viewport=False
s.frame_set(190);s.camera=cams[2]
if 'save' in sys.argv:
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Vigil-24.blend'),compress=True,copy=True)
else:
 s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=16
 out=D/'review'/('r%d'%rev);out.mkdir(exist_ok=True)
 for f in [31,101,190]:
  if (out/('%03d.png'%f)).exists():continue
  s.frame_set(f);s.camera=cams[0 if f<61 else 1 if f<133 else 2]
  s.render.filepath=str(out/('%03d.png'%f));print('PREVIEW',f,flush=True);b.ops.render.render(write_still=True)
print('DONE')
