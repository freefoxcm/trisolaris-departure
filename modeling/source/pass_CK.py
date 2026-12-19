selection=["wide","bow","close"]
def radial_glow(ob):
 import numpy as np
 m=ob.data
 vals=np.full(len(m.vertices),.35,dtype=np.float32)
 inds=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',inds)
 for i in np.nonzero(inds==10)[0].tolist():
  poly=m.polygons[i];ids=list(poly.vertices)
  pts=[m.vertices[k].co for k in ids]
  for j in range(len(ids)):
   if (pts[j]-pts[j-1]).length<.0001:
    vals[ids[j]]=vals[ids[j-1]]=1.12
    for k in range(len(ids)):
     if k!=j and k!=(j-1)%len(ids):vals[ids[k]]=.183
    break
 attr=m.attributes.new('flux_profile','FLOAT','POINT')
 attr.data.foreach_set('value',vals);m.update()
 mt=m.materials[10];tree=mt.node_tree
 q=bs(mt)
 a=tree.nodes.new('ShaderNodeAttribute');a.attribute_name='flux_profile'
 a.location=(-665,-462)
 mul=tree.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-438,-452)
 mul.inputs[1].default_value=q['Emission Strength'].default_value
 tree.links.new(a.outputs['Fac'],mul.inputs[0]);tree.links.new(mul.outputs[0],q['Emission Strength'])
 print('Emission centres',ob.name,int((vals>1).sum()),flush=True)
for ship in list(s.objects):
 if ship.type=='MESH' and ship.parent==fleet:
  if ship.name.startswith(('Mothership','Escort','Supply')):radial_glow(ship)
  if ship.name.startswith('Strike'):
   q=bs(ship.data.materials[10]);q['Emission Strength'].default_value*=.78
def tank_hoops():
 for i,ob in enumerate(sorted([o for o in s.objects if o.name.startswith('Supply') and o.type=='MESH'],key=lambda o:o.name)):
  m=ob.data
  for fa in m.polygons:
   x,y,z=fa.center
   if abs(x)<30 or abs(x)>47.2:continue
   r=math.hypot(abs(x)-32,z)
   if 14.67<r<15.24 and fa.material_index in (9,3):
    if (i==0 and -34<y<-12) or (i!=0 and 0<y<40):
     fa.material_index=0 if fa.material_index==9 else 14
    if len(fa.vertices)==4 and fa.area<3.72:fa.use_smooth=True
  m.update()
tank_hoops()
s.cycles.filter_width=1.63
s['美术说明']='三体舰队 · 双叉航母，舷侧分区磨砂、机库系泊座、分层尾光、储罐紧固环。'
# end CK
