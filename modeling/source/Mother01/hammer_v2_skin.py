exec((D/'hammer_skin.py').read_text(encoding='utf8').split('for i,(p,k)')[0])
def cladding(p,x,k,w=42,h=29,shear=.13):
 center=np.mean(p,axis=0)
 pts=[V((y+shear*z,z)) for y,z in [center+(np.array(t)-center)*.96 for t in p]]
 low,high=np.min(pts,axis=0),np.max(pts,axis=0)
 z=low[1]-U(2,17)
 while z<high[1]:
  H=h*U(.7,1.4);row=clip2(clip2(pts,1,z,1),1,z+H-.36,-1)
  y=low[0]-U(2,36)
  while y<high[0]:
   W=w*U(.64,1.6);f=clip2(clip2(row,0,y,1),0,y+W-.33,-1)
   area2=abs(sum(a.x*c.y-c.x*a.y for a,c in zip(f,f[1:]+f[:1])))
   if len(f)>=3 and area2>136 and all((a-c).length>.17 for a,c in zip(f,f[1:]+f[:1])):
    col=C([k,k,k,k,clay,fog,75] if k!=slate else [k,k,ash,fog,k])
    poly(x-7,x+U(.2,.53),[(a-shear*b,b) for a,b in f],col)
    if area2>W*H*1.96:
     y0=y+W*.5-shear*(z+H*.5)
     for xx in [-W*.38,W*.38]:
      for zz in [.15,.86]:pad(x+.09,y0+xx,z+H*zz,2.48,.61,ash,.55,.08)
     if R.random()<.35:pad(x+.03,y0-.12*W,z+H*.8,6.1,.98,C([pearl,slate]),.61)
   y+=W
  z+=H
def flange(x,y,z,r):
 disk(x-14,x+3,y,z,r,iron,r*.98)
 disk(x+2,x+7,y,z,r*.96,slate,r*.88)
 disk(x+6,x+9,y,z,r*.78,rub)
 disk(x+8,x+12,y,z,r*.65,ash,r*.62)
 disk(x+10,x+14,y,z,r*.4,iron,n=24)
 for i in range(12):
  a=tau*i/12
  arc(x+4,x+8,y,z,r*.794,r*.891,a+.005,a+.51,clay if i!=4 else red,5)
  arc(x+11,x+13,y,z,r*.48,r*.56,a+.028,a+.47,al,4)
  disk(x+5,x+9,y+.837*r*cos(a+.24),z+.837*r*sin(a+.24),r*.028,iron,n=8)
 for j in range(5):
  pad(x+12,y,z+(j-2)*r*.106,r*(.5 if j in [0,4] else .61),r*.072,slate,2.59,.27)
def module(x,y,z,w,h):
 pad(x-5,y,z,w,h,iron,6,1.7)
 pad(x+.7,y,z,w-1.2,h-1.3,slate,1.25)
 pad(x+1.8,y,z,w*.66,h*.82,C([clay,ash,fog]),2.26,1.3)
 if w>13:shutter(x+4,y,z,w*.52,h*.7)
 for j in [-1,1]:
  pad(x+.82,y+w*.411*j,z,w*.102,h*.92,ash,3.7)
  for k0 in [-1,1]:pad(x+4.1,y+w*.411*j,z+h*.3*k0,w*.1,1.3,al,.62,.11)
def conduit(x,path,r,k):
 pipe([(x,y,z) for y,z in path],r,k,10)
 for a,c in zip(path,path[1:]):
  n=int((V(c)-V(a)).length/12)
  for i in range(n):
   y,z=V(a).lerp(V(c),(i+.5)/n)
   pad(x-7,y,z,2.17,r*3.35,slate,7+r*1.2,.18)
cladding(nose,232,clay,44,29,.13)
cladding(tip,236,pearl,39,31,-.05)
end('窄艏 · 蒙皮',.067,True)
cladding(bridge,249,fog,39,27,-.17)
cladding(stem,248,clay,36,22,.12)
cladding([(166,-140),(389,-133),(319,-218),(289,-224),(194,-179)],226,fog,29,21,.12)
cladding([(18,-249),(86,-184),(161,-184),(253,-210),(259,-229),(216,-249)],214,clay,32,22,-.15)
end('舰腹 · 分片蒙皮',.067)
# contrasting recessed panel cut through the forebody, consistent diagonal with the bow
poly(230,233,[(633,-153),(687,-141),(735,-194),(807,-195),(826,-176),(831,-212),(746,-212),(709,-201)],slate)
poly(230,233,[(791,-52),(807,-49),(828,-93),(849,-107),(843,-180),(831,-182),(833,-124),(805,-114)],fog)
poly(232,237,[(907,-41),(963,-38),(978,-55),(951,-92),(891,-92),(891,-73)],ash)
poly(226,237,[(845,-235),(859,-234),(882,-202),(866,-202)],red)
for a,c in [((699,-236),(765,-265)),((771,-267),(824,-268)),((653,-104),(780,-70)),((872,-166),(891,-158)),((855,-178),(853,-228)),((927,-114),(892,-166))]:
 splice(230,237.1,a,c,.66,ash)
for a,c in [((815,-257),(829,-257)),((823,-252),(829,-252))]:splice(231,233,a,c,1.7,red)
end('窄艏 · 嵌板',.067,True)
flange(233,680,-141,38)
flange(233,747,-203,11)
flange(233,618,-120,9.4)
pad(229,924,-65,63,31,rub,10,3)
for j in range(4):
 y=902+j*14.3
 cell(239,y,-61,13,12,j==0)
 shutter(238.7,y,-74,12.5,8)
for j in [1,-1]:
 pad(230,925,-65+j*15,73,2.5,slate,13)
 pad(242,925,-65+j*15,66,1,al,1.48)
for y,z,w,h in [(824,-143,24,18),(835,-119,14,15),(813,-185,17,10),(797,-220,28,7),(762,-133,13,10),(735,-192,12,11),(701,-226,9,7),(814,-233,12,22),(802,-126,19,12),(735,-92,11,20)]:
 module(233,y,z,w,h)
for y,z,w,h in [(873,-131,16,27),(889,-119,9,9),(869,-93,34,11),(907,-103,19,12),(962,-32,16,6),(883,-47,22,11),(865,-184,8,13)]:
 module(237,y,z,w,h)
for j in range(3):
 conduit(234,[(700,-158+j*2),(745,-201+j*2),(790,-201+j*2),(828,-175+j*2),(828,-126)],.74,[ash,slate,al][j])
 conduit(238,[(865+j*2,-132),(883+j*2,-132),(918+j*2,-98),(918+j*2,-81)],.67,[slate,al,ash][j])
for j in [0,1]:
 conduit(234,[(764+j*2,-133),(779+j*2,-109),(810,-109+j*2),(828,-134+j*2)],.61,ash)
for i in range(9):
 y=755+i*6.2
 pad(230,y,-254,5.6,6.1,slate,3.3)
 pad(233,y,-254,4.8,5.41,fog,.75)
 if i in (2,5,6):pad(233.57,y,-254,3.3,.64,ice,.41,.07)
# forward rake carries ribbed spine detail
for x in (137,167,191):
 a=V((x,1010,-58));c=V((x,871,-249))
 strut(a,c,13,12,ash,2)
 for j in range(13):
  p=a.lerp(c,j/13);u=a.lerp(c,(j+.93)/13)
  strut(p,u,14,14,C([slate,fog,slate,iron]),1.5)
  strut(p,p.lerp(u,.2),15,15,al if j in [1,5,7] else ash,1)
for j in range(9):
 p=V((61,1009,-55)).lerp(V((61,849,-273)),j/9)
 u=V((61,1009,-55)).lerp(V((61,849,-273)),(j+.97)/9)
 strut(p,u,114,12,C([fog,clay,slate]),2)
 strut(p+V((0,4,-4)),u+V((0,4,-4)),19,6,ash,1)
for j in range(7):
 box(123,772+j*10,-272,68,9.7,6,ash if j==0 else slate,1)
 box(124,772+j*10,-275,49,5,1.2,iron,.53)
end('窄艏 · 舱盖管线与艏底纵桁',.084,True)
