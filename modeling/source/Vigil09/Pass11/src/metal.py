for sg in [-1,1]:
 p=V((sg*50,-286,0))
 roundel(p,-Y,[(2.6,11.81),(5.3,10.43),(5.82,8.2),(3,7.25)],iron,72)
 roundel(p,-Y,[(4,8.6),(5,8.87),(5.51,8.35),(5,7.17),(3.4,6.9)],brass,72)
 rod(p-Y*3,p-Y*5.34,4.16,graph,48,2.78)
 for j in range(17):
  a=tau*j/17
  sector(p,a+.01,a+.35,[(1.98,12.28),(6.45,12.26),(6.1,10.66),(3,9.16)],C([soot,graph,ink,iron]))
 for j in range(13):
  a=tau*j/13;d=X*cos(a)+Z*sin(a);v=X*sin(a)-Z*cos(a)
  sector(p,a+.016,a+.464,[(14,21.03),(19.91,20.93),(20.3,18.96),(19.54,18.36),(17,19.7)],C([slate,iron,graph,iron,brass]))
  if j%3!=2:
   a0=p+d*19.92-Y*20.41
   rim(a0,v*3.15,d*1.1,-Y*.31,ink,.25)
   for t in [-1,1]:rod(a0+t*1.09*v,a0+t*1.09*v-Y*.49,.216,brass,8)
 for j in range(7):
  a=tau*j/7;d=X*cos(a)+Z*sin(a)
  light('唇缘反照',p+d*13-Y*20.96,p+d*18.9-Y*19,U(61,319),(.243,.47,.863),4.69,2.81)
for i in range(0):
 x=-19+i*1.8
 box(x,-292.27,-2.11,1.67,1.73,7.57,iron,.34)
 for sg in (-1,1):box(x,-293.56,-2.12+sg*2.56,1.26,.91,1.84,C([slate,ink,brass]),.21)
for sg in [-1,1]:
 for x0,x1 in [(-20,-12.5),(-12,1.3),(1.9,7.8),(8.2,20)]:
  box(.5*(x0+x1),-307.61,-2.1+sg*8.41,x1-x0,1.56,1.63,graph,.23)
  for x in [x0+.46,x1-.46]:rod((x,-308,-2.1+sg*8.42),(x,-308.63,-2.1+sg*8.42),.192,alu,8)
 box(sg*24.52,-307.62,-2,1.87,1.32,8.1,iron,.23)
 for z in [-4.6,-.12,.48]:box(sg*24.42,-308.47,z,1.46,.42,.41,brass)
 for x in [6,15]:
  p=V((sg*x,-309,1));light('折返间接光',p,p+V((.5,.5,5.88)),105,(.16,.39,.7),4,2)
for x in (-17,-9,9,17):
 y=-290
 strut((x,-299,10.26),(x,-283,16.71),1.6,1.6,iron,.29)
 for j in range(4):
  p=V((x,-296+3*j,12+1.21*j));rod(p-Z*.46,p+Z*.54,.41,brass,8)
end('推进舱   /   内层衬瓦、隔片与唇缘',.054,rear)

for sg in [-1,1]:
 p=V((sg*50,-286,0))
 # Deliberately interrupted cast, concentric around the warm throat
 for i in range(13):
  t=tau*i/13+.065*sg;d=X*cos(t)+Z*sin(t)
  sector(p,t+.004,t+.465,[(6.22,7.53),(6.91,6.73),(7.53,5.51),(6.52,5.26),(6.18,5.47)],C([graph,iron,ink,brass]))
  if False:sector(p,t+.04,t+U(.239,.457),[(6.87,6.46),(7.2,6.21),(7.36,5.87),(7,5.84)],C([darkhot,arc,darkhot]))
  if (i+sg)%3==0:
   rod(p+d*6.73-Y*7,p+d*4.27-Y*7.48,.221,iron,9)
 for i in range(10):
  a1=i*tau/10+.31;u=X*cos(a1)+Z*sin(a1)
  light('冷却环回光',p+u*12.92-Y*24,p+u*20.28-Y*18.5,U(450,1250),(.193,.431,.716),7.4,3.7)
 for t in [1.56,4.28]:
  u=X*cos(t)+Z*sin(t)
  light('护罩反射',p+u*22-Y*14,p+u*24+Y*6,1580,(.12,.31,.52),8.3,2.1)
for sg in (-1,1):
 # slanted heat shields in the slot, dark teeth break the edges
 for k in range(0):
  x=-19.17+k*2.955;h=U(.73,1.31)
  a=V((x,-295.2,-2.1+sg*1.07*h));q=V((x+sg*.33,-298.28,-2.1+sg*(2.3*h+.37)))
  strut(a,q,2.72,.58,C([brass,iron,slate]),.15)
  strut(a-Y*.31,q-Y*.31,1.85,.16,C([arc,darkhot,darkhot,graph]),.062)
  if k in (1,5,11):box(x,-298,-2.1+sg*2.54,.54,1.89,2.33,soot,.16)
 for k in [-17.8,-10.22,-2.01,5.17,13.2,19.5]:
  light('平口热唇',(k,-311.67,-2.1+sg*4.21),(k,-307.43,-2.1+sg*8.78),U(153,319),(.19,.52,.82),6.6,2.6)

end('喷口   /   外环隔片',.042,rear)
