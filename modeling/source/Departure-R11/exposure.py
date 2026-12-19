import bpy as b,math,json
s=b.context.scene;s.frame_set(511)
for k in ['Escort.003','Scout','Watch','Supply.001','Mothership','Attack.22','Vigil.24']:
 o=s.objects[k]
 for c in [p for p in o.children if p.type=='LIGHT'][:4]:
  d=c.data;print(k,c.name,d.type,d.energy,d.shadow_soft_size if hasattr(d,'shadow_soft_size') else d.size,d.animation_data and d.animation_data.action,[n.driver.expression for n in d.animation_data.drivers] if d.animation_data else '',d.use_nodes)
print('highest',sorted((o.data.energy,o.name) for o in s.objects if o.type=='LIGHT')[-8:])
for a in s.objects:
 if a.type=='LIGHT' and a.data.type=='SUN':print(a.name,a.data.energy,a.light_linking.receiver_collection)
for ma in s.objects['Escort.003'].data.materials[-10:]:
 if ma and ma.node_tree:
  print(ma.name,[(n.inputs['Emission Strength'].default_value,n.inputs['Emission Strength'].is_linked,n.inputs['Emission Color'].is_linked) for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'])
