selection=["wide","close","bow"]
# A grazing key, reflected planet light and warm service spaces.
sun(0,(1.92,5.85,2.95),10.32,(1,.791,.612),1.29)
sun(1,(-2,-1,-3),3.11,(.228,.51,1),29)
sun(2,(3,-4,1),1.23,(.487,.675,1),30)
sun(3,(.76,-5,3.5),.91,(.64,.784,1),36)
sun(4,(3,-1,-4),.73,(.37,.67,1),30)
for l in b.data.lights:
 if l.name.startswith(('Bay flood','Apron beam','Gallery bounce')):l.energy*=1.68
s.view_settings.exposure=-.115
s.view_settings.look='AgX - Medium High Contrast'
# Avoid crushing the information in the unlit panels.
def lift_dark_materials():
 for mat in (mats['Gunmetal'],mats['Carbon'],mats['Cargo enamel'],mats['三体舰队 · 磷灰色缎光钛板']):
  q=bs(mat);q['Emission Color'].default_value=(.009,.016,.026,1)
  q['Emission Strength'].default_value=.29
lift_dark_materials()
# end CB
