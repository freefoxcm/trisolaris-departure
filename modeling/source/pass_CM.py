selection=["close","bow","wide"]
def grain():
 for mt in mother.data.materials:
  if '脊线磨砂 13' not in mt.name:continue
  nt=mt.node_tree;q=bs(mt)
  rg=q['Roughness'].links[0].from_node
  rg.inputs[3].default_value=.344;rg.inputs[4].default_value=.433
  vec=rg.inputs[0].links[0].from_node.inputs[0].links[0].from_node
  vec.inputs[1].default_value=(3.415,.343,3.415)
  m=nt.nodes.new('ShaderNodeMixRGB');m.inputs[0].default_value=.38
  m.inputs[2].default_value=(.087,.105,.119,1)
  nt.links.new(q['Base Color'].links[0].from_socket,m.inputs[1]);nt.links.new(m.outputs[0],q['Base Color'])
  q['Metallic'].default_value=.71;q['Specular IOR Level'].default_value=.205
 for idx,ratio in [(37,(.445,.213,.594)),(38,(1.42,.28,.947))]:
  node=bs(mother.data.materials[idx])['Base Color'].links[0].from_node
  tx=node.inputs[0].links[0].from_node
  tx.inputs['Distortion'].default_value=.43
  tx.inputs[0].links[0].from_node.inputs[1].default_value=ratio
grain()
def boarding():
 p=Panels(zone='05');P=p.panel;T=p.strut
 for x,y,d in [(-202.8,330,1),(-202.8,496,-1),(202.8,317,-1),(207.8,576,1)]:
  # Walkway opens towards the cabin door. Leave free space beside the skids.
  a=x+d*11.25
  P(a,y+8.8,72.71,2.17,4.57,.77,9,.36,.15,19)
  for u in (-1.67,1.67):
   for v in (5.35,11.84):
    P(a+u,y+v,73.4,.23,.36,3.17,21,.15,.075)
   T((a+u,y+5.35,73.42),(a+u,y+11.84,76.63),.16,3)
  P(a,y+8.7,76.45,2.27,4.12,.48,14,.46,.103,8)
  P(a-d*4.71,y+7.35,76.45,2.68,1.61,.43,24,.26,.091,19)
  for i in range(7):
   P(a,y+13.01+i*.96,76.06-i*.55,1.78,.55,.39,25 if i%3 else 14,.17,.062)
  for u in [-1,1]:
   h=a+u*1.93
   for w in [4.98,12.41]:
    T((h,y+w,76.84),(h,y+w,78.76),.105,21)
   T((h,y+12.41,78.76),(h,y+19.33,74.55),.119,14)
   T((h,y+19.33,74.55),(h,y+19.33,72.73),.103,9)
  T((a+d*1.93,y+4.98,78.76),(a+d*1.93,y+12.41,78.76),.13,14)
  P(a+d*1.93,y+5,78.71,.21,.32,.36,28,.09,.05)
  light('三体舰队 · 登乘台作业灯',(a+d*1.72,y+5.3,78.53),486,(1,.558,.23),.84)
 p.finish()
boarding()
def service_covers():
 p=Panels(zone='07');P=p.panel;T=p.strut
 for x,y,w,h,paint in [(151,930,11,15,32),(52,1003,8,16,33),(110,1036,26,6,30),(-85,927,18,10,33),(-178,966,9,22,31),(-124,1029,22,7,29)]:
  for d in [-1,1]:
   u=x+d*(w-.34)
   P(u,y,75.69,1.18,h+1.72,1.66,41,.79,.29,9)
   P(u,y,77.28,.83,h+.99,1.41,paint,.61,.3,24)
   for v in [y-h+2,y+h-2]:
    P(u,v,78.5,1.14,1.33,.7,21,.31,.15)
    P(u,v,79.08,.52,.63,.27,34,.23,.073)
  if abs(x) not in [52,178]:
   P(x,y,76.78,w-2.37,h-1.16,.81,34,1.33,.21)
   for sign in (-1,1):
    P(x+sign*(w-2.37)*.486,y,77.51,(w-2.37)*.455,h-1.6,1.04,paint,1.2,.35,24)
    for dy in [-1,1]:
     P(x+sign*(w-4.32),y+dy*(h-2.89),78.47,.543,.811,.25,25,.25,.074)
   P(x,y,77.49,.25,h-2.57,.32,19,.22,.085)
 p.finish()
service_covers()
s.cycles.filter_width=1.86
# end CM
