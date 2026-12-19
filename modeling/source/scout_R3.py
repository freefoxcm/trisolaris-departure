from pathlib import Path
import bpy as b
s=b.context.scene
assert len([x for x in s.objects if x.type=='MESH'])==9
s.name='07 · 侦察舰'
s['舰种']='侦察舰'
s['舰号']='07'
s['修订']='R3 · 侦察舰 07'
s.render.filepath='//Scout-07.png'
for x in s.objects:
 if x.type!='MESH': continue
 x['舰种']='侦察舰';x['舰号']='07'
 if not x.parent:x.name=x.data.name='Scout.001'
assert not Path('Scout-07-R3.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('Scout-07-R3.blend').resolve()),copy=True,compress=True)
