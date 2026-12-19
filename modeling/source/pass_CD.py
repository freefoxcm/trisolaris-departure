selection=["close","wide"]
# Curve the slopes of the two high shell panels in their local frame, preserving all surface-mounted trim.
def reform():
 import numpy as np
 m=mother.data
 pts=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',pts);verts=pts.reshape((-1,3))
 x,y,z=verts.T
 def smooth(a,b,q):
  v=np.clip((q-a)/(b-a),0,1);return v*v*(3-2*v)
 dy=(y-185)/1.78;dz=(z-66)/1.78
 mask=smooth(9.73,12.24,dz)*(1-smooth(22.65,24.2,dz))*smooth(-18,-12,dy)*(1-smooth(26,33,dy))
 mask*=smooth(10.6,12.2,abs(x)/1.78)*(1-smooth(20.7,22.8,abs(x)/1.78))
 x[:]+=np.sign(x)*mask*(.72*np.cos((dz-16.2)*.402)+.41*np.cos((dy-6)*.123))
 z[:]+=mask*(.37*np.sin((dy+9)*.185))
 m.vertices.foreach_set('co',pts);m.update()
reform()
def detail3():
 p=Panels(zone='02');P=p.panel
 # Replaceable access hatches at the deck cut.
 for x,y,w,h in [(59.63,204,1.8,4.67),(66.1,203.58,2.36,3.07),(77.4,209.1,4.9,1.93)]:
  P(x,y,72.12,w,h,.14,41,.32,.037)
  P(x,y,72.23,w-.144,h-.145,.13,40 if w<2 else 30,.3,.031,8)
  for px in (x-w+.38,x+w-.38):
   for py in (y-h+.48,y+h-.48):P(px,py,72.34,.071,.126,.067,9,.032,.015)
 for i in range(4):P(70.9,201+.73*i,72.174,.48,.166,.084,9,.08,.017)
 for u in range(9):P(57.93+u*.37,197.93,72.18,.102,.175,.045,16 if u<4 else 39,.04,.011)
 p.finish()
detail3()
s.cycles.filter_width=1.44
sun(2,(3,-4,2),1.54,(.48,.692,1),27)
for name in ('甲板 · 烟灰钛包边','三体舰队 · 磷灰色缎光钛板','Cargo enamel'):
 q=bs(name)
 q['Metallic'].default_value=.694 if name!='甲板 · 烟灰钛包边' else .523
# end CD
