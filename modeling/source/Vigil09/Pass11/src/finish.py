# Low relief plates use the evaluated upper skin, including its station-dependent slope.
reg=mat('舰号氧化底漆',(.091,.114,.137),.32,.51)
shellwhite=mat('识别漆白',(.736,.705,.604),.23,.48)
bluegray=mat('深灰替换件',(.109,.129,.147),.55,.44)
oxidebrown=mat('退火钛',(.173,.106,.069),.71,.47)
def plane(x,y,d=.51):
 p=V((sg*x,y,height(sg*x,y)))
 dx=(height(sg*(x+d),y)-height(sg*(x-d),y))/(2*d)
 dy=(height(sg*x,y+d)-height(sg*x,y-d))/(2*d)
 vx=V((sg,0,dx)).normalized();vy=V((0,1,dy));vy=(vy-vx*vy.dot(vx)).normalized()
 n=vx.cross(vy)*sg
 return p,vx,vy,n
def relief(x,y,w,l,z,k,r=.12,h=.0):
 p,u,v,n=plane(x,y)
 rim(p+n*(h-.16),w*u,l*v,n*(z+.16),k,r)
def mount(x,y,r,k,h=.06,base=.0):
 p,u,v,n=plane(x,y)
 rod(p+n*(base-.24),p+n*(base+h),r,k,10)
def spline(coords,m,r,hei):
 for a,b1 in zip(coords,coords[1:]):
  count=max(1,ceil(hypot(b1[0]-a[0],b1[1]-a[1])/1.21))
  pts=[]
  for i in range(count+1):
   t=i/count;xx=a[0]*(1-t)+b1[0]*t;yy=a[1]*(1-t)+b1[1]*t
   pts.append(V((sg*xx,yy,height(sg*xx,yy)+hei)))
  tube(pts,r,m,8)
for sg,lr in [(-1,'左舷'),(1,'右舷')]:
 # Deck number follows the final deformed surface. Lettering and bars sit above the header plate.
 p=V((sg*43.6,126.36,height(sg*43.6,126.36)))
 tang=V((sg,0,-.0141)).normalized();long=V((0,1,-.0928));long=(long-tang*long.dot(tang)).normalized()
 up=tang.cross(long)*sg
 rim(p-up*.235,tang*11.11,long*17.58,up*.365,reg,1.14)
 rim(p+up*.054,tang*10.54,long*17.07,up*.108,graph,.94)
 word('24',p+up*.175,11.3,shellwhite,long*sg,-tang,fore)
 for sign in [-1,1]:
  for corner in [-1,1]:
   o=p+tang*4.51*sign+long*7.55*corner
   rod(o+up*.119,o+up*.186,.107,brass,8)
  rim(p+tang*4.46*sign+up*.131,tang*.135,long*10.1,up*.051,brass,.04)
 for i in range(3):
  rim(p+long*(9.62+i*.78)+tang*(1.5+i*.5)-up*.21,tang*(5.22-i*1.02),long*.36,up*.31,slate,.067)
 # Wing root seam, narrow curved returns, brushed leading edge, and corner abrasion
 for path in [[(72.7,64),(79,66.5),(88.3,73),(89.5,85.4),(86.1,92.4),(78.3,98.1)],[(74.6,71.43),(85,75.6),(87.2,79),(87.38,84.8),(82.8,91.9),(76,94.3)],[(79,63),(88,69.2),(93.7,72.2),(95.5,85.9),(91.2,93.9)],[(69.8,68),(71.5,78),(73.3,91),(70.5,98)]]:
  spline(path,ink,.119,.005)
  spline([(x+.29,y) for x,y in path],brass,.058,.067)
 for path in [[(77,62),(86.7,68),(93.9,72)],[(93.5,76.4),(94,84.1),(92.4,87.4)],[(78.7,95),(83,95.4),(88.3,93.3)]]:
  spline(path,slate,.333,-.014)
  spline(path,ash,.156,.295)
 relief(80.86,81.18,10.91,10.49,.22,ink,1.67)
 relief(80.86,81.18,10.28,9.92,.19,bluegray if sg<0 else slate,1.46,.211)
 if sg<0:
  relief(80.8,81,7.8,6.12,.172,ink,.7,.399)
  for j in range(5):
   relief(80.8,78.92+j*1.039,6.84,.57,.235,brass if j==3 else slate,.13,.56)
 else:
  for j in range(2):
   relief(78.67+j*4.38,81.31,3.94,6.98,.16,ash,.38,.398)
   relief(78.69+j*4.38,82.78,2.21,.61,.22,iron,.13,.54)
 for a in [-1,1]:
  for j in [-1,1]:
   mount(80.86+a*4.08,81.18+j*3.95,.216,alu,.126,.39)
 for y in (75.48,81.62,86.15):
  relief(91.75,y,2.79,2.93,.19,iron,.47)
  relief(91.75,y,2.46,2.62,.24,slate,.31,.16)
  mount(91.75,y,.56,ink,.14,.39);mount(91.75,y,.28,brass,.19,.49)
 for j in range(6):
  x=74.4+j*1.1
  relief(x,70.81,.62,2.73,.181,ochre if j in [1,2] else graph,.091)
 for j in range(21):
  x=U(76,87);y=U(87,92)
  relief(x,y,U(.07,.158),U(.39,1.52),.062,C([iron,ash,slate]),.026)
 # The inboard elbow meets a separate pressure seam.
 spline([(53.6,61),(60,77),(62.13,88),(61,94),(60.28,101)],iron,.136,.02)
 for y,x in [(62,53.4),(76,58.67),(90,61.3),(95,62.4)]:
  relief(x,y,2.9,1.2,.186,graph,.25)
  for j in [-1,1]:mount(x+j*.77,y,.21,alu,.12,.16)
 # Butt-seams and chipped paint on the long upper plates.
 for path in [[(27,155),(26.7,180),(25,187),(24.6,200)],[(48,157),(43.2,188),(39.7,216)],[(23,219),(22.6,235),(21.09,248)],[(41,223),(40.5,237),(38,249),(34.7,257)]]:
  spline(path,gray,.078,.016)
 for x,y in [(34.4,154),(46,166),(40,198),(33,221),(26.3,244),(29.3,259)]:
  relief(x,y,2.1,3.47,.124,iron,.341)
  relief(x,y,1.76,3.12,.14,ash,.241,.122)
  for j in [-.77,.77]:mount(x,y+j,.149,slate,.081,.263)
 end(lr+'   /   承压盖、边缘嵌条与舰号',.021,fore)
# Curved liners on the sides of the slot. Keep the channel fully open through its centre.
cer=mat('热套边缘',(.17,.182,.212),.81,.362)
burn=mat('隔热裙内壁',(.059,.044,.041),.68,.58)
for sg in (-1,1):
 for i,(y,z,w) in enumerate([(-296,3.62,38.81),(-299.54,4.78,41.55),(-303.72,5.94,44.46)]):
  hull([(y+1.45,0,-2.1+sg*(z-.27),w-.61,1.23,.28),(y-.53,0,-2.1+sg*(z+.37),w,1.47,.4)],burn if i==0 else cer)
  for x in [sg*13.7,sg*17.4]:
   strut((x,y+2,-2.1+sg*(z+.23)),(x,y-.14,-2.1+sg*(z+.42)),.42,.75,iron,.097)
 hull([(-294,sg*19,-2.1,4.2,8.77,1.31),(-302,sg*21.7,-2.1,4.26,9.84,.82),(-306,sg*22.8,-2.1,2.87,9.34,.72)],graph)
 for j in [0,1]:
  rod((sg*(20.4+j*1.37),-297,-4.55),(sg*(23.1+j*.61),-305,-4.82),.29,brass,10)
 for x in [-19.8,19.8]:
  strut((x,-308.25,-2.1+sg*7.86),(x*.67,-308.25,-2.1+sg*8.1),.74,.86,cer,.16)
 # Break up the large flat crown over the aperture
 for k in range(3):
  x=(4.7+3.1*k)*sg
  a=V((x,-295.35,12.87));q=V((x,-279,19.74))
  strut(a-Z*.62,q-Z*.52,2.88,1.31,graph,.19)
  strut(a,q,2.41,.77,slate if k!=2 else oxidebrown,.13)
  for t in (.14,.89):
   pt=a.lerp(q,t)
   rod(pt-Z*.34,pt+Z*.57,.31,brass,10)
 p=V((sg*50,-286,0))
 for j in range(17):
  a=j*tau/17+.165
  u=X*cos(a)+Z*sin(a);v=X*sin(a)-Z*cos(a)
  # Segment contacts on the outer spool are not emissive
  tip=p-Y*14+u*20.92
  rim(tip,v*1.12,u*.78,Y*4.32,iron,.11)
  if j%4!=1:rod(tip-Y*.22,tip+Y*1.23,.32,C([brass,alu,graph]),10)
  if j%3:
   sector(p,a+.026,a+.252,[(16.03,21.02),(18.5,21.48),(19.01,21.19),(18.48,20.51),(16.57,20.23)],C([cer,oxidebrown,slate]))
 for j in range(4):
  t=.14+j*pi/2;u=X*cos(t)+Z*sin(t)
  light('内锥反射',p+u*7-Y*17.4,p+u*15-Y*12.6,U(500,980),(.29,.55,.83),6,2.2)
 # Subtle spill across the edges and the underside of the plenum
 light('扩散反照',(15*sg,-318.71,1.4),(27*sg,-306,5.72),921,(.28,.51,.78),7.8,4.6)
end('尾部   /   烧蚀热裙、锁边和分瓣接缝',.039,rear)
