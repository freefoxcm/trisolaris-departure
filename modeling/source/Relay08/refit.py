# Operating marks at the mechanisms, scratches lie on the relevant contact surfaces
S=random.Random(227)
for j in range(12):
 a=tau*j/12
 p=V((hx+.72*cos(a),15,cz+.61+.72*sin(a)))
 rod(p-Y*.065,p+Y*.179,.032,C([steel,silver]),8)
hoop((hx,15.2,cz+.61),Y,.788,.066,steel)
hoop((hx,15.19,cz+.61),Y,.844,.038,silver)
for j in range(6):
 z=cz+.19+.162*j;w=1.22-.049*abs(j-3)
 plate(hx,15.024,z,w,.054,.048,steel,.016)
plate(hx+.37,15.09,cz+.63,.067,.041,.81,warm)
plate(hx+.26,15.09,cz+.64,.031,.041,.71,ice)
plate(hx-.19,15.04,cz+.37,.41,.032,.099,blue)
light('检视灯',(-11.92,16.73,-29.82),(.92,-1,-.88),62,(.77,.89,1),1.5,.23)
for j in range(520):
 x=S.uniform(hx-2.06,hx+2.06);z=S.uniform(cz-2.45,cz+2.54)
 if j%3==0:x=hx+S.choice([-2,2])+S.uniform(-.14,.14)
 if (x-hx)**2+(z-cz-.61)**2<1.91:continue
 y=14.676 if x<hx-1.84 else 14.5
 p=V((x,y,z));q=p+X*S.uniform(-.079,.12)+Z*S.uniform(-.035,.035)
 rod(p,q,S.uniform(.003,.018),S.choice([grey,steel,cream,black]),5)
for j in range(110):
 p=V((S.uniform(-20,-5),16.16,-34.84))
 if -15.87<p.x<-12.63:continue
 rod(p,p+X*S.uniform(.011,.074),.0566,S.choice([steel,rust,dark]),10)
for i in range(8):
 x=-15.4+.45*i
 plate(x,14.8,-35.876,.36,1.77,.086,steel,.014)
 for j in range(7):plate(x,14.1+.23*j,-35.829,.32,.076,.033,dark,.012)
# clips attaching the service line to the hatch
for p,q in [(v[-1],V((hx-1.95,14.78,cz-1.38))),(v[0],V((-18.81,13.44,-30.94)))]:
 rod(p,q,.119,steel);rod(p,p.lerp(q,.34),.152,blue)
for x in [-17.93,-8.96]:
 for z in [-29,-32.5,-34]:
  path([(x,11,z),(x,12.31,z),(x,12.31,z-1),(x,11,z-1)],.062,yellow)
B.save('舱外 / 玻璃夹层 · 防滑板与磨痕',dock)
# Thickened pivots and structural gussets, each joint has an individual housing.
for x,y,z,r,h in [(38,-6,-2,9.4,12.3),(-10,0,-1.8,14.7,10.2),(37,-6,-14,7.89,3.3),(-11.5,0,-49.3,12.4,5.4)]:
 p=V((x,y,z))
 for u,w,k,m in [(-.44,.9,.986,dark),(-.53,.095,1.061,grey),(.455,.104,1.039,ice),(-.325,.074,1.025,steel),(.286,.048,1.01,silver)]:
  rod(p+Z*h*u,p+Z*h*(u+w),r*k,m,64)
 for j in range(36):
  a=j*tau/36;t=V((cos(a),sin(a),0));g=Z.cross(t);q=p+t*r
  box(q,(r*.13,.38,h*.84),C([grey,steel,ice,dark]),.11,(g,-t,Z))
  if j%6==0:
   box(q,(.25*r,1.14,h*.81),blue,.26,(g,-t,Z))
   box(q+Z*h*.17+t*.58,(.13*r,.1,h*.056),C([warm,dark,pv]),.02,(g,-t,Z))
  for a1 in [-1,1]:
   l=q+Z*h*.48*a1;rod(l,l+Z*h*.1*a1,.144,steel,8)
for x,y,w in [(38,-6,9),(-10,0,14)]:
 for sg in (-1,1):
  for u in (-1,1):
   p=V((x+sg*w*.62,y+u*3.6,-7));q=V((x+sg*(w+9),u*1.8,-3))
   beam(p,q,1.64,2.02,ice,.33)
   beam(p+Z*10.3,q+Z*3.7,1.61,1.88,grey,.22)
   for j in range(3):
    a=q.lerp(p,.32+j*.19);beam(a,a+Z*5,.7,1,steel,.11)
B.save('基座 / 回转法兰与剪力支座',hull,.04)
for P,y0,cuts in [(main,0,[-239,-198,-164,-117,-85,89,112,129]),(aux,-6,[-48,28,73,94,105])]:
 for z in cuts:
  x,w,d=sample(z,P)
  for j,(l,h,m,k) in enumerate([(-1.25,.38,silver,.14),(-.87,1.74,dark,.11),(.88,.53,grey,.2)]):
   vane(z+l,z+l+h,0,tau,k,m,64,0,.38)
  for j in range(16):
   a=j*tau/16
   vane(z-.7,z+.72,a,a+.21,.227,C([blue,steel,ice]),4,0,.24)
  if z>90 or z<-190:
   for a in (0,pi):
    p=pt(z,a,.04);q=pt(z+5,a,.15);rod(p,q,.17,steel);rod(q,q+Z*5,.093,silver)
B.save('分节式阵子 / 环箍',hull,.018)
