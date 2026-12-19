import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene
print('sources',set(b.utils.blend_paths()))
sourcepath=Path(b.data.filepath)
ids=[m for t in [b.data.meshes,b.data.materials,b.data.lights,b.data.curves,b.data.node_groups,b.data.collections,b.data.fonts] for m in t if m.library_weak_reference]
print('provenance entries',len(ids))
for old in ids:
 name=old.name
 new=old.copy();old.user_remap(new)
 if not isinstance(old,b.types.VectorFont):old.name='Imported__'+name;new.name=name
 if old.use_fake_user:old.use_fake_user=False
b.data.orphans_purge(do_recursive=True)
print('provenance after copy',set(b.utils.blend_paths()))
assert not b.utils.blend_paths()
assert not b.data.libraries
if 'Egret' in sourcepath.name:
 s.cycles.samples=16;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.056;s.cycles.adaptive_min_samples=5
 s.render.image_settings.compression=9
 s['片段']='01–64 交班后 | 65–132 上行链路 | 133–216 右舷前哨'
 s['使用说明']='单舰拍摄场景，含三艘 R3 背景舰；全编队另见 Keel-R4.blend。'
else:
 s['审核机位']='R3 Stern / R3 Bow / R3 Angle / 08 inspection'
 s['比例说明']='全编队采用 R3 的 5000 倍场景比例，独立拍摄场景以米建模。'
b.ops.wm.save_as_mainfile(filepath=str(sourcepath),compress=True)
