import bpy as b
s=b.context.scene
for root in s.objects:
 if root.type!='EMPTY':continue
 k=root['舰号'];ports={'08':[(35,0),(10,-1),(23,-5)],'15':[(0,0),(11.62,0)],'22':[(0,2),(14,-4),(66,3)]}
 if k not in ports:continue
 for x,z in ports[k]:
  hits=[]
  for o in root.children:
   ok,p,n,i=o.ray_cast((x,-180,z),(0,1,0))
   if ok:hits.append((round(p.y,2),o.name))
  print(k,x,sorted(hits)[:4])
print(s.view_settings.view_transform,s.frame_current,s.frame_end)
print([(n.name,[i.name for i in n.inputs][:8]) for n in s.compositing_node_group.nodes])
