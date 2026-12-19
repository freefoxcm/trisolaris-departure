selection=["open","close","cargo"]
def soften_metal():
 import numpy as np
 m=mother.data
 idx=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',idx)
 c=np.empty((len(idx),3),np.float32);m.polygons.foreach_get('center',c.ravel())
 x,y,z=c.T
 for mask,region,limit in [((abs(x)>146)&(abs(x)<200)&(y<174)&(y>-174)&(abs(z)>13),'舷侧',.532),((abs(x)<18.3)&(y<237)&(y>98)&(z>78),'脊线',.456)]:
  for i in [0,1,7,8,9,13,18,19,21,22,24,25]:
   zone=mask&(idx==i)
   if not zone.any():continue
   mat=m.materials[i].copy();mat.name='三体舰队 · '+region+'磨砂 %02d'%i
   tree=mat.node_tree;ins=bs(mat)
   ins['Metallic'].default_value*=.81
   ins['Specular IOR Level'].default_value=.27
   slot=ins['Roughness']
   if slot.is_linked:
    add=tree.nodes.new('ShaderNodeMapRange')
    add.inputs[3].default_value=limit-.04;add.inputs[4].default_value=limit+.113
    tree.links.new(slot.links[0].from_socket,add.inputs[0]);tree.links.new(add.outputs[0],slot)
   else:slot.default_value=limit
   for node in tree.nodes:
    if node.bl_idname=='ShaderNodeBump':node.inputs['Strength'].default_value*=.33
   idx[zone]=len(m.materials);m.materials.append(mat)
 m.polygons.foreach_set('material_index',idx);m.update()
soften_metal()
def hangar_shift():
 p=Panels(zone='01');P=p.panel
 for y in (-88,-18,47,87):
  P(184.17,y,.04,1.09,2.8,1.53,9,.38,.185,24)
  for dy in [-1,1]:
   P(185.17,y+dy*1.85,.62,.24,.28,.44,28,.13,.086)
   P(184.18,y+dy*1.92,1.49,.65,.37,.132,14,.098,.043)
  P(185.24,y,.41,.13,.92,.57,34,.11,.062)
  P(185.33,y,.52,.11,.64,.33,21,.075,.041)
 for y in [-83,46]:
  light('三体舰队 · 登舰台',(187.2,y,4.72),1100,(1,.502,.228),1.2)
 p.finish()
hangar_shift()
s.cycles.filter_width=1.55
# end CH
