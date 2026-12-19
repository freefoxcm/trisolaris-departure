selection=["close","wide"]
def rolled_shell():
 # Leave the broad hull panels alone. Suppress 3D tile cuts across the curved fairings.
 for mat in mother.data.materials:
  if '脊线磨砂' not in mat.name:continue
  nt=mat.node_tree; inp=bs(mat)
  for node in nt.nodes:
   if node.bl_idname=='ShaderNodeTexVoronoi':
    for out in node.outputs:
     for lnk in list(out.links):
      dest=lnk.to_node
      if dest.bl_idname=='ShaderNodeValToRGB':
       for elem in dest.color_ramp.elements:elem.color=(1,1,1,1)
      if dest.bl_idname=='ShaderNodeMixRGB':dest.inputs[0].default_value=0
  if not mat.name.endswith('13'):continue
  new=nt.nodes.new;ln=nt.links.new
  tex=new('ShaderNodeTexCoord');vec=new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
  vec.inputs[1].default_value=(1.38,.105,1.38);ln(tex.outputs['Object'],vec.inputs[0])
  noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.06;noise.inputs['Detail'].default_value=3.5;ln(vec.outputs[0],noise.inputs[0])
  micro=new('ShaderNodeMapRange');micro.inputs[1].default_value=.27;micro.inputs[2].default_value=.73
  micro.inputs[3].default_value=.413;micro.inputs[4].default_value=.522
  ln(noise.outputs[0],micro.inputs[0]);ln(micro.outputs[0],inp['Roughness'])
  inp['Metallic'].default_value=.661
  for j,node in enumerate([tex,vec,noise,micro]):node.location=(-1140+226*j,-945)
rolled_shell()
# end CL
