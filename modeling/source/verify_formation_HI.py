import bpy as b, json,hashlib
s=b.context.scene
s.frame_set(820)
ships=sorted([o for o in s.objects if o.type=='MESH' and o.parent==s.objects["Mothership"].parent],key=lambda o:o.name)
assert len(ships)==21
data=[(t.name,[list(row) for row in t.matrix_world]) for t in ships]
dig=hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
print('BASE21',dig)
assert dig=='89ad2a8e08d512d921b06be0112be41d0c7403c02b4087f88c6a117290c7a96d'
for o in [s.objects['Radar.20'],s.objects['Radar.21']]:
 assert o.animation_data and all(vc.driver.is_valid for vc in o.animation_data.drivers)
 for mat in list(o.data.materials)[-3:]:
  assert len(mat.node_tree.animation_data.drivers)==1 and all(vc.driver.is_valid for vc in mat.node_tree.animation_data.drivers)
 print(o.name,o.parent.name,o['旋转周期秒'])
