selection=["open","cargo","wide"]
def restore_surface():
 import numpy as np
 m=mother.data
 def read_attr(m,k,n=1,dt=np.int32):
  a=np.empty(len(m.polygons)*n,dt);m.polygons.foreach_get(k,a)
  return a.reshape((-1,n)) if n>1 else a
 with b.data.libraries.load(os.path.abspath('Keel-CG.blend'),link=False) as (lib,dst):
  dst.meshes=[m.name]
 prev=dst.meshes[0];n=len(prev.polygons)
 idx=read_attr(m,'material_index');orig=read_attr(prev,'material_index')
 c=read_attr(m,'center',3,np.float32)[:n];delta=abs(c-read_attr(prev,'center',3,np.float32)).max()
 print('Surface registration',delta,flush=True)
 if delta<.0001:
  fix=(idx[:n]<44)&(idx[:n]!=orig)
  print('Restored faces',fix.sum(),flush=True)
  idx[:n][fix]=orig[fix]
  m.polygons.foreach_set('material_index',idx);m.update()
 b.data.meshes.remove(prev)
restore_surface()
# REBUILD FROM HERE
def refine_tanks():
 for ob in list(s.objects):
  if ob.type!='MESH' or not ob.name.startswith('Supply'):continue
  bm=bmesh.new();bm.from_mesh(ob.data)
  for f in bm.faces:
   if f.material_index in (12,18,20):f.smooth=True
  edges=[e for e in bm.edges if e.is_manifold and all(f.material_index in (12,18,20) for f in e.link_faces) and .33<e.calc_length()<2.48 and e.calc_face_angle(0)<.48]
  if edges:bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True,smooth=.32)
  bm.normal_update();bm.to_mesh(ob.data);bm.free();ob.data.update()
 for idx in (12,18,20):
  mat=mother.data.materials[idx];soften(mat,.067)
  for nd in mat.node_tree.nodes:
   if nd.bl_idname=='ShaderNodeBump':nd.inputs['Strength'].default_value*=.52
refine_tanks()
for ob in list(s.objects):
 if ob.type=='MESH' and ob.name.startswith('Watch'):
  q=ob.data.materials[8].copy();ob.data.materials[8]=q
  bs(q)['Metallic'].default_value=.482
  bs(q)['Specular IOR Level'].default_value=.28
sun(0,(3.44,5.46,3.69),9.19,(1,.845,.736),2.25)
# end CJ
