from pathlib import Path
D=Path(__file__).resolve().parent
for f in ['guide','service']:
 srcfile=D/(f+'.py');exec(compile(srcfile.read_text(encoding='utf8'),str(srcfile),'exec'))
for c in (deck,traces,rails):
 for o in c.objects:
  if fleet:o.parent=s.objects['Relay']
  print('GEOMETRY',o.name,len(o.data.polygons))
def lens():
 t=b.data.node_groups.new('白鹭 / 光学散射','CompositorNodeTree');s.compositing_node_group=t
 t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 r=t.nodes.new('CompositorNodeRLayers');r.location=(-420,0);r.scene=s
 out=t.nodes.new('NodeGroupOutput');out.location=(442,0)
 g=t.nodes.new('CompositorNodeGlare');g.location=(-36,36);g.label='光导溢光  /  Bloom';g.name='Bloom'
 for k,v in [('Type','Fog Glow'),('Quality','High'),('Threshold',2.26),('Smoothness',.42),('Size',.34),('Strength',.72),('Saturation',1.19)]:g.inputs[k].default_value=v
 t.links.new(r.outputs['Image'],g.inputs['Image']);t.links.new(g.outputs['Image'],out.inputs[0])
 s.render.use_compositing=True
lens()
s['流光说明']='08 流光集合内四组独立网格。六种 08 光导材质中 Clock 控制相位，Power 控制峰值。光晕由合成树 Bloom 调节。'
s['光导版本']='P'+str(rev)
if fleet:
 s['修订']='R4 · 白鹭 / 流光版'
 s.frame_set(820);filename='Keel-R4-Pulse.blend'
else:
 gpu()
 s.view_settings.exposure=-.37;s.render.filepath='//frames/Pulse-'
 s.cycles.denoising_use_gpu=True
 s.cycles.denoising_prefilter='FAST'
 s.cycles.samples=16;s.cycles.adaptive_min_samples=5
 s.frame_set(96);filename='Egret-08-Pulse.blend'
 s.name='08 / 白鹭 · 星间脉冲'
if 'save' in sys.argv:
 assert not b.utils.blend_paths()
 b.ops.wm.save_as_mainfile(filepath=str(D/filename),compress=True)
else:
 out=D/('p%d'%rev);out.mkdir(exist_ok=True)
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 for f in [43,96,172]:
  s.frame_set(f);s.render.filepath=str(out/(str(f)+'.png'))
  print('FRAME',f,s.camera.name,flush=True)
  b.ops.render.render(write_still=True)
