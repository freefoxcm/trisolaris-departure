# One swept bridge saddle linking the nozzle casing and the shoulders to the bow.
B=[(-276,15.5,30.5,15.5,5),(-247,20.8,39.9,17.8,6.8),(-227,26.5,46.15,20,8),(-179,35.5,50.69,23.5,8),(-109,34.5,50.03,24.5,7),(-79,28.5,47.1,22.21,6),(-35,20.5,42.24,20,7),(12,17,37.32,17,5),(51,13,31.51,12.5,4),(78,7.5,23.74,10.5,3)]
def spine(y):
 w,z,h,k=val(B,y);x=w-k
 return [(-w+3,h),(-w,h+3),(-w,z-k),(-x,z),(x,z),(w,z-k),(w,h+3),(w-3,h)]
def center(y,u,h):
 w,z,d,k=val(B,y);return V(((w-k)*(u*2-1),y,z+h))
def edge(y,u,h):
 w,z,d,k=val(B,y);return V((sg*(w-k+u*k+h*.707),y,z-u*k+h*.707))
ys=sorted(set([p[0] for p in B]+list(range(-276,78,3))))
smoothloft('舰桥   /   一体式中脊座',[[V((x,y,z)) for x,z in spine(y)] for y in ys],[matt,side,field,side,field,side,matt,graph],.23)
for sg,lr in [(1,'右'),(-1,'左')]:
 for y,t in [(-267,-203),(-190,-116),(-106,23),(24,50)]:
  bands(edge,y,t,.144,.263,dark,.096,-.129,step=1.5)
  bands(edge,y,t,.285,.38,brass,.127,-.066,step=1.5)
 for y,t in [(-224,-213),(-101,-87),(-69,-48),(6,16)]:
  bands(edge,y,t,.45,.91,matt,.173,-.151,step=1.3,skew=-1.21)
  for i in range(int((t-y-1.16)/1.52)):
   a=y+.56+1.52*i
   bands(edge,a,a+.694,.493,.847,side,.42,.12,skew=-1.15)
 # Replace transverse piles of square blocks with two contoured, load-spreading spine roots.
 def flange(table,m):
  return hull([(y,sg*x,z,w,h,k) for y,x,z,w,h,k in table],m)
 flange([(-123,31,34,12,16,3),(-93,32.1,35,12,16,3),(-68,29,32,11.44,14,2.8),(-35,22,31,9.76,12.4,2.79),(5,18,25.8,8.76,12.51,2.3),(31,15,24,6,8,1.8)],matt)
 flange([(-94,34,36,6,9,2),(-71,32.4,34,7,8.3,2),(-25,25,30,6,8,1.8),(9,20,27,5,8,1.75),(28,17,25,3.27,4.34,1.1)],side)
 for y in [-91,-83,-57,-27,6]:
  w,z,h,k=val(B,y)
  a=V((sg*(w-1),y,z-k));d=V((sg*(w+7),y+3.5,z-k-10))
  strut(a,d,2.91,2.17,graph,.31)
  strut(a+Z*.58,d+Z*.74,1.75,1.42,slate,.23)
  rod(a,a+Z*1.37,.444,brass,12)
 # Bridge returns sit between the narrower bow and the new shoulders.
 for off,r,m in [(1.87,.8,graph),(3.81,.62,brass),(5.19,.495,slate)]:
  tube([(sg*(x+off),y,z) for x,y,z in [(35,-103,39.88),(35.35,-85,38.23),(33.7,-76,37.96),(27.11,-41,32.3),(24.2,-24,30.14),(20,7,28.33)]],r,m,12)
 for y in [-86,-71,-48,-42,-14,-4,18,32]:
  w,z,h,k=val(B,y)
  a=V((sg*(w-.42),y,z-k+1.28));d=V((sg*(w+6.48),y+3.55,z-k-8.84))
  strut(a,d,2.77,2.65,matt,.49)
  strut(a+Z*.69,d+Z*1.09,1.76,1.59,side,.34)
  rod(a+Z*.66,a+Z*1.64,.45,brass,12)
 # Cast saddles around the fins make the tail planes part of the same pressure skin.
 flange([(-281,66.7,20,4,8,1.11),(-269,67.65,25,10.9,11.5,3.4),(-254,68.9,31.9,12.72,13.2,3.77),(-237,69.33,35,10,11,2.37),(-216,68,36,5.39,7.6,1.7)],matt)
 flange([(-275,67.88,25,6,6,1.3),(-263,69.15,30.72,9,10.1,2.5),(-249,69.73,35,9.17,10,2),(-236,69.72,36.11,5.82,8.16,1.51),(-224,68.8,37.7,3.5,4.1,1.05)],field)
 for j in [-1,1]:
  tube([(sg*(68+j*4.4),-266,30.5),(sg*(69+j*5.54),-254,36.33),(sg*(69+j*4.61),-239,39.43),(sg*(68+j*2.3),-222,38.45)],.46,graph,10)
 end(lr+'   /   脊缘嵌条和尾翼根座',.058,aft)
# Emphasize longitudinal proportions and retain one small access recess near the bow end.
bands(center,-101,63,.221,.779,matt,.098,-.203,step=1.4,front=.053,tail=-.013)
for x in [.174,.791]:
 bands(center,-97,52,x,x+.023,amber,.132,-.165,step=1.24)
bands(center,-100,-92,.331,.661,field,.21,.042)
bands(center,-49,48,.39,.61,graph,.214,-.08,step=1.27)
for y in [-84,-57,-12,38]:
 bands(center,y,y+.169,.087,.911,seam,.214,-.057,skew=-.32)
for x in [.331,.661]:
 path(center,x,-47,39,.288,brass,.452)
 for y in [-43,-31,-26,-5,16,28,32]:
  p,q,v,n=frame(center,y,x)
  rim(p+n*.1,q*1.85,v*1.14,n*.81,matt,.204)
  rim(p+n*.89,q*1.36,v*.55,n*.14,silver,.138)
for y,t in [(-89,-77),(-44,-24),(23,36)]:
 bands(center,y,t,.391,.609,dark,.447,-.141,step=1.21)
 for j in range(y+1,t-1,2):
  bands(center,j,j+.985,.405,.595,slate,.914,.293)
plate(center,-65,.5,11.34,15.6,0);plate(center,12,.5,6.8,14,1)
for y in [-78,-38,-34,-20,1,22,44]:
 for u in [.095,.905]:
  p,q,v,n=frame(center,y,u)
  rim(p-n*.124,q*1.22,v*2.21,n*.32,graph,.2)
  rod(p,p+n*.286,.266,silver,8)
# The transom gets a recessed service plate, and the three nozzles share a continuous hood.
rim((0,-275.88,23),X*24.6,Z*9.76,-Y*.56,dark,2.04)
rim((0,-276.38,23),X*23.6,Z*8.66,-Y*.29,side,1.92)
for x in (-9,9):
 for z in (20.4,25.6):rod((x,-276.49,z),(x,-276.85,z),.239,alu,8)
for i in range(3):
 rim((0,-276.55,21.71+1.06*i),X*(13.6-1.5*i),Z*.59,-Y*.24,matt,.18)
end('中脊   /   暗色服务带与尾端检查盖',.033,aft)
# A single sloping service cover, inset between the two exposed return pipes.
hull([(-306,0,6.77,38,3.47,1.36),(-302,0,8.12,46.9,4.21,1.38),(-292,0,11.34,46.5,5.1,1.87),(-278,0,16.77,45.5,5.78,2.33),(-271,0,17.22,40,6.17,2.1)],matt)
for sg in [-1,1]:
 tube([(sg*17,-305,8.6),(sg*20.22,-300,11.11),(sg*20,-289,15.28),(sg*19,-281,18.27),(sg*17,-273,20.5)],.37,brass)
for x in [-8.91,8.91]:
 strut((x,-301,10.59),(x,-277,20),.56,.46,ink,.083)
for x in [-7.62,7.62]:
 for y in [-299,-293,-285]:
  z=11.58+(y+299)*.365
  rod((x,y,z-.8),(x,y,z+.093),.239,alu,10)
end('尾舱   /   连续斜盖与热封边',.072,aft)
