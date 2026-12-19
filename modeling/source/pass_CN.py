selection=["wide","close","bow"]
def cast_panels():
 import numpy as np
 m=mother.data;f=m.polygons
 c=np.empty((len(f),3),np.float32);f.foreach_get('center',c.ravel())
 idx=np.empty(len(f),np.int32);f.foreach_get('material_index',idx)
 mid=next(i for i,mt in enumerate(m.materials) if '脊线磨砂 13' in mt.name)
 x,y,z=c.T
 for j,(a,bb,lo,hi,metal) in enumerate([(70,163.9,.392,.47,.63),(163.9,190.34,.417,.499,.545),(190.34,207,.356,.433,.582),(207,254,.449,.536,.605)]):
  mask=(idx==mid)&(y>=a)&(y<bb)
  if not mask.any():continue
  mt=m.materials[mid].copy();mt.name='三体舰队 · 舰背分区抛光 '+str(j+1)
  q=bs(mt);q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.176
  rg=q['Roughness'].links[0].from_node
  rg.inputs[3].default_value=lo;rg.inputs[4].default_value=hi
  idx[mask]=len(m.materials);m.materials.append(mt)
 f.foreach_set('material_index',idx);m.update()
 for i,lo,hi,freq,dist in [(37,(.044,.049,.054),(.071,.074,.079),(.419,.148,.461),.143),(38,(.024,.029,.033),(.059,.06,.062),(1.91,.141,.74),.217)]:
  ramp=bs(m.materials[i])['Base Color'].links[0].from_node
  for e,rgb in zip(ramp.color_ramp.elements,(lo,hi)):e.color=(*rgb,1)
  noise=ramp.inputs[0].links[0].from_node
  noise.inputs['Distortion'].default_value=dist
  noise.inputs[0].links[0].from_node.inputs[1].default_value=freq
cast_panels()
for name,loc in [('Strike.001',(-370,2400,-791)),('Strike.004',(-650,2400,-791))]:
 ob=objects[name];ob.location=loc
 for i in [0,8,9,13,21,24]:
  q=bs(ob.data.materials[i]);q['Specular IOR Level'].default_value=.108
  nt=ob.data.materials[i].node_tree
  tone=nt.nodes.new('ShaderNodeMixRGB');tone.inputs[0].default_value=.32
  tone.inputs[2].default_value=(.058,.072,.097,1)
  base=q['Base Color']
  if base.is_linked:nt.links.new(base.links[0].from_socket,tone.inputs[1])
  else:tone.inputs[1].default_value=base.default_value
  nt.links.new(tone.outputs[0],base)
sun(0,(3.21,5.9,3.31),9.07,(1,.838,.702),1.93)
s.cycles.filter_width=1.79
s['美术说明']='三体舰队 · 舰背分区抛光、双叉舰艏检修口、登乘平台与纵深编队。'
# end CN
