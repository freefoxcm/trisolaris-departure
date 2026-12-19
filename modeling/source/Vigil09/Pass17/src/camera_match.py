import bpy as b,hashlib,json
s=b.context.scene
s.frame_set(101)
c={o.name:[o.data.lens,o.data.dof.focus_distance,[list(r) for r in o.matrix_world]] for o in s.objects if o.type=='CAMERA' and o.name.startswith(("24 A ","24 B ","24 C "))}
assert len(c)==3
print([(k,v[0]) for k,v in c.items()])
print('INSPECTION',hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest())
