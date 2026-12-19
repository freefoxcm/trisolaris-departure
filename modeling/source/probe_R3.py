import bpy as b
s=b.context.scene
print('scene',dict(s))
for o in s.objects:
 if 'Strike' in o.name or o.name in ['Escort','Mothership','Watch','Dolly'] or o.type=='LIGHT' and o.parent:
  print(o.name,o.type,o.data.name,list(o.location),list(o.rotation_euler),dict(o),[x.name for x in o.children],[x.name for x in o.users_collection],[(c.type,getattr(c,'target',None)) for c in o.constraints])
print('meshes',[(o.name,dict(o.data)) for o in s.objects if o.name.startswith('Strike')])
print('collections',list(b.data.collections.keys()))
print('cams',[(c.name,c.data.dof.focus_object.name if c.data.dof.focus_object else '') for c in s.objects if c.type=='CAMERA'])
print('texts',b.data.texts.keys())
for k in ('meshes','lights','materials','collections','objects','cameras'):
 print(k,[m.name for m in getattr(b.data,k) if 'strike' in m.name.lower() or '攻击' in m.name or '侦察' in m.name])
