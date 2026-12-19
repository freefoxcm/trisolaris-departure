import bpy as b, numpy as np,hashlib
h=hashlib.sha256()
for o in sorted((o for o in b.context.scene.objects if o.type=='MESH' and o.parent),key=lambda o:o.name):
 m=o.data
 for data,k,t,c in [(m.vertices,'co',np.float32,3),(m.polygons,'material_index',np.int32,1),(m.loops,'vertex_index',np.int32,1)]:
  ar=np.empty(len(data)*c,t);data.foreach_get(k,ar)
  h.update(ar.tobytes())
 if 'flux_profile' in m.attributes:
  ar=np.empty(len(m.vertices),np.float32)
  m.attributes['flux_profile'].data.foreach_get('value',ar)
  h.update(ar.tobytes())
print('Fleet geometry signature',h.hexdigest())
