selection=["wide","close"]
def level_trim():
 import numpy as np
 m=mother.data
 pts=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',pts);verts=pts.reshape((-1,3))
 x,y,z=verts.T
 def smooth(a,b,v):
  z0=np.clip((v-a)/(b-a),0,1);return z0*z0*(3-2*z0)
 dy=(y-185)/1.78;dz=(z-66)/1.78
 # Solve the small deformation in reverse, leave the top plates almost planar.
 xo=x.copy();zo=z.copy()
 for j in range(6):
  zz=(zo-66)/1.78
  mask=smooth(9.73,12.24,zz)*(1-smooth(22.65,24.2,zz))*smooth(-18,-12,dy)*(1-smooth(26,33,dy))
  mask*=smooth(10.6,12.2,abs(xo)/1.78)*(1-smooth(20.7,22.8,abs(xo)/1.78))
  xo=x-np.sign(x)*mask*(.72*np.cos((zz-16.2)*.402)+.41*np.cos((dy-6)*.123))
  zo=z-mask*(.37*np.sin((dy+9)*.185))
 x[:]=xo+.033*(x-xo);z[:]=zo+.033*(z-zo)
 m.vertices.foreach_set('co',pts);m.update()
level_trim()
def soften_peaks():
 for ob in [o for o in s.objects if o.type=='MESH' and o.name.startswith('Strike')]:
  for slot in (0,8,13,21,19,9,24):
   mat=ob.data.materials[slot].copy();ob.data.materials[slot]=mat
   q=bs(mat);q['Specular IOR Level'].default_value=.168
   q['Metallic'].default_value*=.78
   inp=q['Roughness'];nt=mat.node_tree
   if inp.is_linked:
    add=nt.nodes.new('ShaderNodeMath');add.operation='MAXIMUM';add.inputs[1].default_value=.517
    nt.links.new(inp.links[0].from_socket,add.inputs[0]);nt.links.new(add.outputs[0],inp)
   else:inp.default_value=.512
soften_peaks()
s.cycles.sample_clamp_indirect=4.75
s.cycles.sample_clamp_direct=8.5
s.cycles.use_adaptive_sampling=False
def inspection_samples(scene,*args):
 scene.cycles.samples=32
b.app.handlers.render_pre.append(inspection_samples)
for mt in ('三体舰队 · 磷灰色缎光钛板','Cargo enamel','Gunmetal'):
 for nd in mats[mt].node_tree.nodes:
  if nd.bl_idname=='ShaderNodeAmbientOcclusion':
   nd.inputs['Distance'].default_value*=.48
sun(0,(2.23,5.68,3.14),9.73,(1,.836,.721),1.74)
# end CE
