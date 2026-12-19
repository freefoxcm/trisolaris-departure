import bpy as b
s=b.context.scene;s.frame_set(101);root=next(o for o in s.objects if o.get('舰号')=='24')
for o in root.children:
 if o.type=='MESH' and max(p[2] for p in o.bound_box)>38:print(o.name,tuple(round(c,1) for c in o.bound_box[0]),tuple(round(c,1) for c in o.bound_box[6]))
 if o.type=='LIGHT' and o.location.z>43: print(o.name,o.location)
print([m.name for m in b.data.materials if m.name.startswith('VS')])
