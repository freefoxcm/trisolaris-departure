# Service panels that wrap the long foredeck edge
pad(284,692,31,34,21,slate,12.3)
for start,stop,x,X,z,Z,w,W in [(531,621,305,299,37,35,20,18),(621,793,299,289,35,25,18,15),(793,977,289,278,25,18,15,9)]:
 n=round((stop-start)/27)
 for i in range(n):
  def cover(a,c,t,T,d,k):
   def pt(u,v):
    f=(i+u)/n
    return (x+(X-x)*f,start+(stop-start)*f,z+(Z-z)*f+(w+(W-w)*f)*v)
   patch(pt(a,t),pt(c,t),pt(c,T),pt(a,T),-12,d,k,.039)
  cover(.014,.988,-.51,.5,2.27,ash)
  cover(.036,.969,-.46,.45,2.73,C([clay,fog,slate,clay]))
  if i in (1,5):
   cover(.13,.87,-.32,.26,3.17,iron)
   for u in range(9):cover(.17+u*.077,.21+u*.077,-.29,.23,3.56,slate)
  else:
   cover(.12,.34,-.36,-.29,3.04,ash)
   cover(.61,.89,.24,.33,3.05,ash)
   if i==2:cover(.38,.53,-.45,.45,3.18,red)
for j in range(2):
 conduit(252,[(28,-64-2*j),(69,-67-2*j),(132,-64-2*j),(239,-64-2*j)],.73,ash)
for i in range(6):
 y=44+i*26
 pad(182,y,-53,25,34,ash,68,1.5)
 if i%3==1:shutter(250,y,-52,22,19)
 else:cell(250,y,-49,23,16,True)
pad(219,55,-15,23,24,iron,20.5)
end('舰首 · 檐口',.073)
box(109,415,-143,175,15,13,ash,2)
for j in range(4):
 x=38+j*45
 a=V((x,323,-239));c=V((x,428,-131))
 strut(a,c,27,21,iron,4)
 if j==0 or j==3:
  for k in [-1,0,1]:
   d=V((k*8,8,-8))
   line(a+d,c+d,3.3,slate if k else al)
   for u in [.11,.52,.71,.86]:
    p=a.lerp(c,u)+d
    line(p,p+V((0,3,3)),4.28,ash)
 else:
  for i in range(3):
   p=a.lerp(c,i/3);q=a.lerp(c,(i+.98)/3)
   strut(p,q,42,26,C([clay,slate,fog]),1.2)
   strut(p.lerp(q,.12)+V((0,9,-9)),p.lerp(q,.46)+V((0,9,-9)),25,4,ash,.6)
   for u in [.2,.31,.4]:
    d=p.lerp(q,u)+V((0,11,-11))
    strut(d-V((10,0,0)),d+V((10,0,0)),2,2,slate)
for i in range(8):
 p=V((203,317,-236)).lerp(V((203,416,-133)),i/8)
 q=p+V((0,11,11))
 strut(p,q,23,17,C([ash,iron,slate]),1)
for j in range(4):
 y=197+28*j
 pad(188,y,-159,15,10,slate,42)
 for i in [-1,0,1]:pad(229,y+i*4,-159,3,1,C([ice,warm,ash]),1.66)
end('舰首压条与腹舱后框',.072)
