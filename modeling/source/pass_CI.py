selection=["open","cargo","bow"]
def cargo_view():
 c=objects['Supply inspection'];c.location=(508,-440,226)
 c.rotation_euler=(Vector((209,-358,228))-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.lens=38
cargo_view()
sun(0,(3.48,5.51,3.49),9.3,(1,.855,.733),2.04)
sun(2,(3,-4,1.8),1.53,(.55,.699,1),29)
for name in ('Satin nickel pressure shell','Brushed replacement jacket'):
 inputs=bs(name)
 inputs['Metallic'].default_value=.68
 inputs['Specular IOR Level'].default_value=.426
def gallery():
 import numpy as np
 m=mother.data
 idx=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',idx)
 c=np.empty((len(idx),3),np.float32);m.polygons.foreach_get('center',c.ravel())
 x,y,z=c.T
 for k,mt in enumerate(m.materials):
  if '舷侧磨砂' in mt.name:
   mask=idx==k
   idx[mask&(abs(z)>37.4)]=int(mt.name.split('磨砂')[-1][:2])
   q=bs(mt);q['Metallic'].default_value*=.63
   q['Specular IOR Level'].default_value=.21
 m.polygons.foreach_set('material_index',idx);m.update()
gallery()
s['镜头说明']+=' 补给舰检查机位在 CI 版改为平视。'
# end CI
