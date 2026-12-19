def kc_flow():
 mat=b.data.materials.new('预警舰 · 舰艏蓝色流光');mat.use_nodes=True
 mat.diffuse_color=(.01,.27,1,1)
 nt=mat.node_tree;nt.nodes.clear();link=nt.links.new
 def node(kind,x,y):
  o=nt.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
 tex=node('TexCoord',-1200,180);v=node('SeparateXYZ',-985,180);link(tex.outputs['Object'],v.inputs[0])
 phase=node('Value',-740,-125);phase.name='Blue Phase';phase.label='根部至尖端 · 90 帧'
 phase.outputs[0].driver_add('default_value').driver.expression='(frame-820)/90.0+210.0/76.0-0.5'
 scale=node('Math',-750,180);scale.operation='DIVIDE';scale.inputs[1].default_value=76.;link(v.outputs['Y'],scale.inputs[0])
 # Evaluate in the hull's local Y. The phase wraps continuously across every window.
 sub=node('Math',-536,180);sub.operation='SUBTRACT';link(scale.outputs[0],sub.inputs[0]);link(phase.outputs[0],sub.inputs[1])
 frac=node('Math',-346,180);frac.operation='FRACT';link(sub.outputs[0],frac.inputs[0])
 ramp=node('ValToRGB',-132,190);link(frac.outputs[0],ramp.inputs[0])
 cr=ramp.color_ramp;cr.interpolation='EASE'
 cr.elements[0].color=cr.elements[1].color=(.0009,.021,.132,1)
 for f,col in [(.056,(.0014,.036,.21)),(.19,(.002,.088,.48)),(.305,(.003,.205,.83)),(.387,(.013,.424,1.32)),(.465,(.187,.802,1.98)),(.5,(.42,1.02,2.33)),(.544,(.073,.558,1.74)),(.596,(.002,.097,.56)),(.64,(.0009,.021,.132))]:
  cr.elements.new(f).color=(*col,1)
 em=node('Emission',182,190);em.inputs[1].default_value=6.75;link(ramp.outputs[0],em.inputs[0])
 link(em.outputs[0],node('OutputMaterial',407,190).inputs[0]);return mat
kc_pulse=kc_flow()
