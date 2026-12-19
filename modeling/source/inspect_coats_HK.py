import bpy as b
from collections import Counter
for name in ['Watch','Array.20','Radar.20']:
 o=b.data.objects[name];m=o.data
 print(name)
 areas=Counter()
 for f in m.polygons:areas[f.material_index]+=f.area
 for i,a in areas.most_common():
  t=m.materials[i];q=t.node_tree.nodes.get('Principled BSDF')
  if not q:continue
  def p(k):
   slot=q.inputs[k]
   v=slot.default_value
   return (slot.links[0].from_node.bl_idname.replace("ShaderNode","") if slot.is_linked else str(round(v,3) if type(v)==float else [round(x,3) for x in v][:3]))
  print(i,int(a),t.name,p('Base Color'),p('Metallic'),p('Roughness'),p('Normal'),p('Emission Strength'))
