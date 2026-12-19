random.seed(2288)
# Heat on the physical cavity wall with an occluding copper jacket
whitehot=flare('白热炭化层',(.58,.802,1),5.9)
arc=flare('冷弧内缘',(.12,.39,.659),3.68)
darkhot=flare('尾壁渐冷',(.13,.264,.327),1.5)
for sg in [-1,1]:
 p=V((sg*50,-286,0))
 # Deliberately interrupted cast, concentric around the warm throat
 for i in range(13):
  t=tau*i/13+.065*sg;d=X*cos(t)+Z*sin(t)
  sector(p,t+.004,t+.465,[(6.22,7.53),(6.91,6.73),(7.53,5.51),(6.52,5.26),(6.18,5.47)],C([graph,iron,ink,brass]))
  if i%5!=1:sector(p,t+.04,t+U(.239,.457),[(6.87,6.46),(7.2,6.21),(7.36,5.87),(7,5.84)],C([darkhot,arc,darkhot]))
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
 for k in range(14):
  x=-19.17+k*2.955;h=U(.73,1.31)
  a=V((x,-295.2,-2.1+sg*1.07*h));q=V((x+sg*.33,-298.28,-2.1+sg*(2.3*h+.37)))
  strut(a,q,2.72,.58,C([brass,iron,slate]),.15)
  strut(a-Y*.31,q-Y*.31,1.85,.16,C([arc,darkhot,darkhot,graph]),.062)
  if k in (1,5,11):box(x,-298,-2.1+sg*2.54,.54,1.89,2.33,soot,.16)
 for k in [-17.8,-10.22,-2.01,5.17,13.2,19.5]:
  light('平口热唇',(k,-311.67,-2.1+sg*4.21),(k,-307.43,-2.1+sg*8.78),U(153,319),(.19,.52,.82),6.6,2.6)
# individual ceramic cells graded from the center to the cooler edges
for i in range(37):
 x=-19.62+i*1.09;weight=cos(x*pi/43)
 k=U(.91,1.84)*weight;lev=U(1.45,5.3)*weight**.81
 hot=flare('扁口余辉%02d'%i,(.28+weight*.17,.62,.79),lev)
 a=V((x,-294.9,-2.16))
 box(a.x,a.y,a.z,1.044,.81,1.28+k,hot,.125)
 if i%6==3:box(a.x,-295.61,a.z,.256,.63,3.9,iron,.07)
for x in [-24.27,24.27]:
 light('腔口交汇',(x,-312,-2.1),(x,-305,-1),637,(.18,.36,.69),5.41)
end('尾舱   /   辐照内衬与遮边',.031,rear)
