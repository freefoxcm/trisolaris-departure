import bpy as b,hashlib,json
s=b.context.scene;s.frame_set(101)
c={o.name:[o.data.lens,o.data.dof.focus_distance,[list(r) for r in o.matrix_world]] for o in s.objects if o.type=='CAMERA' and o.name.startswith('24 ')}
assert len(c)==5
print('5 CAMERA MATCH',hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest())
