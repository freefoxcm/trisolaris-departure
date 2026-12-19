import bpy as b
sc=b.context.scene
lights=[l for l in sc.objects if l.type=='LIGHT' and l.name.startswith('尾缘漫射')]
parents={l.parent.name for l in lights}
print('Lights',len(lights),'ships',len(parents))
assert len(parents)==20
for f in [1,820,1800]:
 sc.frame_set(f)
 for light in lights:
  origin=light.parent.matrix_world.inverted()@light.matrix_world.translation
  assert (origin-light.location).length<.01
print('Lighting local transforms verified')
