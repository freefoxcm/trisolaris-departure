# flowing paired returns over the stern. z is mirrored around the dark service spine
for j in (1,-1):
 def tr(y,z):return (y,z) if j>0 else (y-68,-z-15)
 y,z=tr(376,54)
 flange(337,y,z,21.7)
 for i in range(8):
  a=tau*i/8
  arc(329,337.4,y,z,24,30,a+.046,a+.72,C([slate,ash,ash,clay]),7)
  disk(333,338,y+27*cos(a+.33),z+27*sin(a+.33),1.17,iron,n=10)
 for i in range(9):
  a=-pi/2+i*.198
  arc(331,334.6,y,z,30,45,a if j>0 else -a-.183,a+.183 if j>0 else -a,clay if i%5 else fog,4)
 for i in range(3):
  conduit(332,[tr(231,98-i*3),tr(278,78-i*3),tr(314,59-i*3),tr(352,56-i*3)],.97,[slate,al,ash][i])
 for i in range(5):
  module(329,*tr(280+14*i,86-5*i),10,7)
 for i in range(11):
  t=i/11
  a=V((71,79)).lerp(V((202,85)),t)
  splice(324,334.84,tr(a.x,a.y-9),tr(a.x,a.y+9.4),.56,ash)
  if i in [1,5,6,10]:pad(324,*tr(a.x+4,a.y-4),5,1.38,slate,11.07,.11)
 for i in range(7):
  a=V((216,83)).lerp(V((302,24)),i/7)
  splice(330,334.53,tr(a.x-4,a.y-10),tr(a.x+8,a.y+8),.54,ash)
  splice(329,334.65,tr(a.x+2,a.y+1),tr(a.x+7,a.y-2),1.21,slate)
 # top & undersides of arch tips
 for y0,y1,z0,z1 in [(69,204,110,116.7),(72,196,72,64.5)]:
  for i in range(6):
   a=(i+.017)/6;c=(i+.982)/6
   p=tr(y0+(y1-y0)*a,z0+(z1-z0)*a);q=tr(y0+(y1-y0)*c,z0+(z1-z0)*c)
   for l,h in [(249,274),(274.6,312),(312.6,326)]:
    co=[(l,*p),(h,*p),(h,*q),(l,*q)]
    if (j<0)==(z0>100):co.reverse()
    patch(*co,-4.5,1.16,C([fog,clay,slate,fog]))
    if h==312:
     s0,s1=V(p),V(q)
     for k0 in range(7):
      r=s0.lerp(s1,(k0+1)/8)
      strut((282,*r),(304,*r),1.36,4.1,ash,.28)
 for i in range(5):
  a=V((265,207,111)).lerp(V((265,343,72)),i/5)
  p=tr(a.y,a.z);q=tr(a.y+24,a.z-7)
  strut((284,*p),(284,*q),74,6,C([slate,ash,fog]),1.5)
 for x in [241,253,306]:
  a=tr(76,89);c=tr(201,89)
  strut((x,*a),(x,*c),8,44,slate,2)
 for i in range(6):
  box(265+9*i,*tr(67,92),6.8,6,25,C([ash,slate]),1)
  box(265+9*i,*tr(63.9,92),5.6,1.2,3,ice if i%3==0 else al,.28)
end('尾翼 · 转角包板与肋条',.072)
# span from stern around to the forward step, with recesses of varying depth
for a,c,x,z,h in [(-52,67,235,-16,25),(67,217,255,-14,35),(217,335,269,-9,35),(335,451,267,-20,34),(451,575,264,-12,27),(575,684,268,-9,25),(684,802,252,-10,25),(802,955,250,-12,20)]:
 pad(163,(a+c)/2,z,c-a+1,h+6,iron,x-163,2)
 for j in [-1,1]:
  pad(x-3,(a+c)/2,z+j*(h/2+.7),c-a,3.4,ash,10,.35)
 n=round((c-a)/22)
 for j in range(n):
  w=(c-a)/n;y=a+w*(j+.5);d=U(1,4)
  pad(x-2,y,z,w-.6,h-1,ash,d+2)
  mode=R.randrange(4)
  if mode==0:shutter(x+d,y,z,w-3,h-4)
  elif mode==1:
   for i in [-1,1]:cell(x+d,y,z+h*.23*i,w-3,h*.41,i==1)
  elif mode==2:module(x+d,y,z,w-4,h-5)
  else:flange(x+d,y,z,min(w*.47,h*.47))
  pad(x-1,y-w/2,z,1.74,h+2,slate,10)
  if j%3==1:
   splice(x+6,x+11,(y-w*.48,z-h*.44),(y+w*.47,z+h*.44),2.55,slate)
   splice(x+10,x+11.53,(y-w*.48,z-h*.44),(y+w*.47,z+h*.44),.62,al)
 for j in range(2):
  conduit(x+10,[(a+2,z-2*j),(a+8,z-4-2*j),(c-12,z-4-2*j),(c-4,z+2-2*j)],.76,al if j==0 else ash)
for x,y,z,w,h in [(249,426,-63,27,16),(249,463,-89,21,20),(249,486,-82,19,18),(249,520,-66,23,11),(249,557,-71,11,25),(249,604,-64,26,10),(248,624,-49,10,13),(248,678,-46,37,9),(227,285,-164,24,13),(227,320,-162,31,21),(227,249,-151,38,13),(214,124,-216,25,18),(214,168,-213,9,18)]:
 module(x,y,z,w,h)
for j in range(3):
 conduit(251,[(420,-76-j*2),(470,-76-j*2),(504,-56-j*2),(581,-56-j*2),(627,-49-j*2)],.74,C([ash,slate,al]))
 conduit(230,[(197,-149-j*2),(247,-149-j*2),(284,-165-j*2),(317,-165-j*2)],.98,C([ash,slate,al]))
pad(117,125,-171,154,19,ash,97)
for i in range(8):
 pad(173,64+18*i,-175,17,20,iron,47)
 if i%2==0:cell(220,64+18*i,-175,15,14,True)
 else:shutter(220,64+18*i,-175,15,14)
for i in range(8):
 p=V((398,-141)).lerp(V((312,-233)),i/8)
 splice(218,230,p,p+V((-9,-10)),10,C([slate,ash,clay]))
for i in range(16):
 a=V((212,14,-249)).lerp(V((212,204,-249)),i/16)
 box(*a,19,11,4,C([slate,ash,slate]),1)
end('中层 · 机械夹层与舷窗',.071)
box(103,125,-248,189,221,15,iron,6)
for x in [55,111,173]:
 for j in range(10):
  box(x,26+j*22,-256,51,21.6,5,C([slate,ash,iron]),1.2)
  if j%3==1:box(x,26+j*22,-258.7,41,7,3,iron,.7)
end('下翼 · 底面',.071)
