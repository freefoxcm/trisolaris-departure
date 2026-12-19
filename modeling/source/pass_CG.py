selection=["open","close","wide"]
objects['Strike.005'].location=(-225,1095,277)
def crown_normals():
 p=Panels()
 bm=p.bm;bm.normal_update()
 for ed in bm.edges:
  if not ed.is_manifold:continue
  x,y,z=ed.verts[0].co
  if abs(x)>19.4 or not 86<y<246 or z<73:continue
  if ed.calc_face_angle(0)<.44:
   ed.smooth=True
   for fa in ed.link_faces:fa.smooth=True
  else:ed.smooth=False
 p.finish()
crown_normals()
for ob in [o for o in s.objects if o.type=='MESH' and o.name.startswith('Strike')]:
 q=bs(ob.data.materials[10])
 q['Emission Strength'].default_value*=.81
 q['Emission Color'].default_value=(.116,.294,.436,1)
 for idx in (0,8,13,21,19,9,24):
  q=bs(ob.data.materials[idx]);q['Specular IOR Level'].default_value=.121
s.cycles.filter_width=1.88
# end CG
