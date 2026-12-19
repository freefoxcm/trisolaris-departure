import bpy as b
from pathlib import Path
s=b.context.scene
assert Path(b.data.filepath).name=='Keel-KE.blend'
s.frame_set(820)
sources={"Escort":["JL","Escort",4],"Escort.001":["JL","Escort.001",3],"Escort.002":["JL","Escort.002",3],"Escort.003":["JL","Escort.003",4],"Strike":["LH","Strike",10],"Strike.001":["LH","Strike.001",10],"Strike.002":["LH","Strike.002",10],"Escort.004":["JL","Escort.004",4],"Escort.005":["JL","Escort.005",3],"Escort.006":["JL","Escort.006",4],"Escort.007":["JL","Escort.007",3],"Strike.003":["LH","Strike.003",10],"Strike.004":["LH","Strike.004",10],"Strike.005":["LH","Strike.005",10]}
for tag in ('JL','LH'):
 entries=[(name,mesh,expected) for name,(rev,mesh,expected) in sources.items() if rev==tag]
 pre=set(b.data.materials)
 with b.data.libraries.load(str(Path('Keel-'+tag+'.blend').resolve()),link=False) as (src,dst):
  dst.meshes=[mesh for name,mesh,expected in entries]
 for (name,mesh,expected),m in zip(entries,dst.meshes):
  o=s.objects[name];old=o.data
  assert m is not None and len(m.materials)==len(old.materials)
  for i,mat in enumerate(old.materials):m.materials[i]=mat
  o.data=m
  assert len(o.vertex_groups)==expected,(name,len(o.vertex_groups))
  assert old.users==0
  b.data.meshes.remove(old)
  m.name=mesh
  print(tag,name,len(m.polygons))
 for mt in set(b.data.materials)-pre:
  if mt.users==0:b.data.materials.remove(mt)
s['修订']='R1 · 三体舰队 · 全舰审核'
s['修订说明']='护卫舰 JL、攻击舰 LH、预警舰 KE。各源工程保持独立。'
b.context.view_layer.update()
print('In memory',b.utils.blend_paths())
assert all(not m.library for m in b.data.meshes)
target=Path('Keel-R1.blend').resolve()
assert not target.exists()
b.ops.wm.save_as_mainfile(filepath=str(target),copy=True)
