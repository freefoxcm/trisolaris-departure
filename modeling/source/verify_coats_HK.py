"""Run in Blender on the baseline and revised .blend files. Compare the JSON manifests."""
import bpy as b,json,hashlib,numpy as np
s=b.context.scene
s.frame_set(820)
def digest(t):
 return hashlib.sha256(json.dumps(t,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def val(q):
 if q is None or isinstance(q,(int,bool,float,str)):return q
 if hasattr(q,'name'):return q.name
 try:return [val(y) for y in q]
 except TypeError:return str(type(q))
def graph(mt):
 if not mt.node_tree:return mt.name
 tree=mt.node_tree
 nodes=[]
 for n in tree.nodes:
  record=[n.name,n.bl_idname,n.mute]
  for key in ('operation','blend_type','feature','interpolation','noise_dimensions','voronoi_dimensions','attribute_name','distribution','samples','only_local'):
   if hasattr(n,key):record.append([key,val(getattr(n,key))])
  if hasattr(n,'color_ramp'):
   record.append([(e.position,list(e.color)) for e in n.color_ramp.elements])
  for socket in list(n.inputs)+list(n.outputs):
   if hasattr(socket,'default_value'):record.append((socket.identifier,val(socket.default_value)))
  nodes.append(record)
 # Normalize Blender's automatic duplicate suffix separately from shader values.
 import re
 return digest([re.sub(r"\.\d{3}$","",mt.name),nodes,sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in tree.links)])
def geo(o):
 m=o.data
 h=hashlib.sha256()
 for arr,field,sz,dtype in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.edges,'vertices',2,np.int32),(m.polygons,'loop_start',1,np.int32),(m.polygons,'material_index',1,np.int32),(m.polygons,'use_smooth',1,np.bool_)]:
  buff=np.empty(len(arr)*sz,dtype);arr.foreach_get(field,buff);h.update(buff.tobytes())
 if 'flux_profile' in m.attributes:
  ar=np.empty(len(m.vertices),np.float32);m.attributes['flux_profile'].data.foreach_get('value',ar);h.update(ar.tobytes())
 return [len(m.polygons),h.hexdigest()]
ships=sorted([o for o in s.objects if o.parent and o.type=='MESH'],key=lambda ob:ob.name)
cache={}
def stamp(mat):
 if mat.name not in cache:cache[mat.name]=graph(mat)
 return cache[mat.name]
def used(o):
 slots=sorted(set(f.material_index for f in o.data.polygons))
 return digest([(i,stamp(o.data.materials[i])) for i in slots])
print('COATS '+json.dumps({t.name:used(t) for t in ships}))
