selection=["wide","close","open"]
for ob in list(s.objects):
 if ob.type=='MESH' and ob.name.startswith('Strike'):
  for idx in (0,8,13,9):soften(ob.data.materials[idx],.119)
  mt=ob.data.materials[10].copy();ob.data.materials[10]=mt
  q=bs(mt);q['Emission Strength'].default_value*=.46
  q['Emission Color'].default_value=(.119,.422,.741,1)
 if ob.type=='LIGHT' and ob.data.name.startswith('尾缘漫射'):
  ob.data.energy*=.72;ob.data.shadow_soft_size*=1.28
s.cycles.filter_width=1.67
def crown_trim():
 p=Panels(zone='05');P=p.panel
 def face(u,v,d):return (1.78*(d-.065*(v-8)),185+1.78*u,66+1.78*v)
 for side in [-1,1]:
  for i in range(2):
   a=7.27+i*5.15+side*.42;v=16.75+.1*(a-7.27)+side*.78
   p.strut(face(a,v,19.61),face(a+5.06,v+.506,19.61),.119,25 if side==-1 else 19)
   for off in [.26,4.86]:P(a+off,v+off*.1,19.54,.13,.217,.25,9,.04,.023,8,axis=face)
 for j in (0,4,10,15):
  u=7.57+j*.635;v=16.21+j*.0635
  p.strut(face(u,v,19.604),face(u+.93,v+1.08,19.604),.084,24)
 p.finish()
crown_trim()
# end CF
