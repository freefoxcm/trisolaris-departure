exec(open('Departure-R11/stat.py',encoding='utf8').read())
m=next(x for x in b.data.materials if '离子焰' in x.name)
for q in (m,m.cycles,next(x for x in s.objects if '体积尾焰' in x.name).cycles,s.cycles):
 for k in dir(q):
  if any(t in k for t in ['volume','sampl','majorant','emission','grid','step','blur']): print(k,getattr(q,k),[i.identifier for i in q.bl_rna.properties[k].enum_items] if q.bl_rna.properties[k].type=='ENUM' else '')
print('bvh',[(k,getattr(s.cycles,k)) for k in dir(s.cycles) if 'bvh' in k])
print('COMPO',[(x.name,x.type) for x in s.compositing_node_group.nodes])
