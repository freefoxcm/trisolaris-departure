import bpy as b
from mathutils import Vector
s=b.context.scene;s.frame_set(820)
for o in s.objects:
 if o.type=='LIGHT' and (o.data.type!='POINT' or (o.parent and o.parent.name.startswith('Watch'))):
  print(o.name,o.data.type,o.data.energy,list(o.data.color),list(o.matrix_world.to_quaternion()@Vector((0,0,-1))),list(o.location),list(o.scale),o.parent.name if o.parent else None)
for name in ['Watch','Array.20']:
 o=b.data.objects[name]
 print(name,list(o.scale),o.matrix_world)
 for slot in (9,25,45,47,48,50,51):
  m=o.data.materials[slot]
  q=m.node_tree.nodes.get('Principled BSDF').inputs
  print(slot,[(k,q[k].links[0].from_node.name if q[k].is_linked else list(q[k].default_value) if k.endswith('Color') else q[k].default_value) for k in ['Emission Color','Emission Strength','Metallic','Roughness']])
print(s.view_settings.exposure,s.view_settings.look,s.cycles.max_bounces,s.cycles.transmission_bounces,s.cycles.transparent_max_bounces,s.cycles.glossy_bounces)
print([x.identifier for x in o.light_linking.bl_rna.properties])
print([x.identifier for x in next(x.data for x in s.objects if x.type=='LIGHT' and x.data.type=='SUN').bl_rna.properties if 'factor' in x.identifier])
