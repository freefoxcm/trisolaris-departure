picks=[4,7,6]
def seated_caps(i):
 p=Plating(i);bm=p.bm;B=p.spine;P=p.panel
 if i in ATTACK_W:
  inv=p.ax.inverted()
  # Lower the two bottom edge loops of the cover into the actual plane of the deck.
  rim=0;depth=[]
  for v in bm.verts:
   co=inv@v.co
   if abs(co.x)>9.24 or not 5.819<co.y<19.74:continue
   val=co.z-(18.34-.326*(co.y-8))
   if min(abs(val+1.85),abs(val+1.686))<.00025:
    a=val<-1.76
    seat=16.46-.199*co.y
    co.z=seat-(.57 if a else .31)
    v.co=p.ax@co;rim+=1;depth.append(seat-co.z)
  print('Seat check',i+1,rim,round(min(depth),3),flush=True)
  assert rim==16
  # Follow both creases into a wider collar. Its edges run underneath the raised detail.
  for d in [-1,1]:
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(4.63,7.13,14.46,1.39,.77),(7.14,7.09,15.81,2.24,1.87),(10.26,7.28,15.23,2.76,1.84),(15.95,6.86,13.88,2.33,1.57),(20.35,5.54,12.36,1.39,.64)]],25,.62,24)
  if i in (5,14):
   for d in (-1,1):
    B([(t,d*x,z,w,h) for t,x,z,w,h in [(-45,32.61,-.3,2.38,1.81),(-36,30.96,1.01,3.42,2.29),(-25,28.62,1.82,4.16,2.63),(-12,26.74,2.19,3.37,2.84),(3.55,24.67,1.72,2.66,2.57),(7.98,23.77,1,1.87,1.77)]],25,.68,9)
    for a1,a2 in [(-32,-22.4),(-21.7,-11.8)]:
     B([(t,d*(29.37-(t+28)*.154),4.39+.043*(t+25),1.93,.43) for t in (a1,a1+.31,a2-.31,a2)],9,.48,8)
     for k in range(3):
      t=a1+2.3+2.1*k
      P(d*(29.37-(t+28)*.154),t,4.69+.043*(t+25),1.36,.51,.311,0 if k!=0 else 3,.21,.076)
 else:
  # Keep the original silhouette at the base. Flatten and rake just the upper canopy.
  inv=p.ax.inverted();layer=p.layer
  for v in bm.verts:
   if 0 not in v[layer]:continue
   co=inv@v.co;fac=max(0,min(1,(co.z-10.35)/4.))
   co.z-=.78*fac+.123*max(0,co.z-15.)
   co.y+=max(0,co.z-14)*.126
   v.co=p.ax@co
  # The small side returns fill the reveal under the cap without covering the inset band.
  center=17.3 if i in (2,11) else 14.7
  w=[1,.94,.91,1.025][(i-1)%4]
  for d in (-1,1):
   B([(center+t,d*x*w,z,wx,h) for t,x,z,wx,h in [(-17,11.74,12.3,1.94,.82),(-14,13.98,13.26,1.66,.89),(-6.15,14,13.31,1.72,.97),(5.31,12.37,13.37,1.71,.81),(13.43,11.02,13.33,1.41,.73),(17.97,9.4,12.92,.83,.48)]],25,.53,8)
 p.finish()
for wi in ATTACK_W+ESCORT_W:seated_caps(wi)
s['修订说明']='三体舰队 · CZ · 连续楔形舰艏与低矮舰背外罩，保留原有色带与三角标识。'
# end CZ
