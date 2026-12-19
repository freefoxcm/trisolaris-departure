# A single raked casing, with the upper gallery cantilevered towards the bow.
hab=next(c for c in b.data.collections if c.name.startswith('24   /   C'))
random.seed(9172)
paint=finish('旧石灰面漆',(.279,.302,.318),.38,.496,.86)
steel=finish('发蓝舱壁',(.103,.134,.167),.56,.421,.84)
seal=gm('橡胶')
glass=mat('舰桥隔热玻璃',(.017,.065,.104),.23,.127,0,False)
bs=glass.node_tree.nodes.get('Principled BSDF')
bs.inputs['Transmission Weight'].default_value=.44
s.cycles.transmission_bounces=max(4,s.cycles.transmission_bounces)
t=glass.node_tree;mix=t.nodes.new('ShaderNodeMixShader');mix.location=(810,100)
cl=t.nodes.new('ShaderNodeBsdfTransparent');cl.inputs[0].default_value=(.69,.85,.98,1);cl.location=(490,-470)
mix.inputs[0].default_value=.43
t.links.new(bs.outputs[0],mix.inputs[1]);t.links.new(cl.outputs[0],mix.inputs[2])
out=t.nodes.get('Material Output');out.location=(1080,100);t.links.new(mix.outputs[0],out.inputs[0])
bs.inputs['IOR'].default_value=1.51
bs.inputs['Coat Weight'].default_value=.36
dim=mat('暗舱天光',(.042,.122,.184),.21,.26,.48)
def ring8(z,w,rear,face,cut):
 return [V((x,(face+rear)/2+y,z)) for x,y in rect(w,face-rear,cut)]
def casting(tab,m):
 rings=[ring8(*row) for row in tab];loft(rings,m);return rings
def plane(a,b,c,d,u,v,dz=0):
 n=(b-a).cross(d-a).normalized()
 return surf(a,b,c,d,u,v)+n*dz
def pad(q,u,v,x,y,h,m,d=-.048):
 loft([[plane(*q,i,j,k) for i,j in [(u,v),(x,v),(x,y),(u,y)]] for k in (d,h)],m)
def wall(t,k):
 return [t[0][k],t[0][(k+1)%8],t[-1][(k+1)%8],t[-1][k]]
casting([(46,53,-203,-88,8),(50.81,55,-197,-89,8),(52.23,52.5,-194,-91,7.1)],[side,field,slate,side,matt,side,slate,field])
flank=casting([(51.7,50.7,-194,-92,7.9),(55,47,-185,-95,7.08),(68.35,31.8,-154,-105,5.86)],[field,slate,side,field,steel,field,side,slate])
# Front fairing rises out of the spine.
casting([(49,22.8,-119,-83,4),(52.6,21.4,-117,-88,3.4),(64.4,16.1,-113,-103,2.3)],matt)
casting([(50.3,16.1,-104,-83,3.8),(53.7,15.8,-106,-91,2.3),(62.44,12.8,-110,-102,1.4)],field)
for sg in [-1,1]:
 def fin(rows,m):
  return rib([(z,sg*x,y,w,l,c) for z,x,y,w,l,c in rows],m)
 fin([(49.3,23,-145,10,79,4),(52.5,22.8,-144.5,9.7,75,3.92),(65.1,16.65,-134,6.94,38,2.3),(69.12,16.18,-128,6.23,31,2.4)],matt)
 fin([(50,25,-150,6.2,74,2.3),(53.7,24,-148,6.51,66,2.36),(66.54,18.52,-135,3.82,31,1.1)],field)
 fin([(50.2,23.23,-109,6.91,20,2.2),(54.65,22,-111,6.86,18,2.14),(66.2,16.7,-118,4,10,1.57),(70.4,15.81,-119,3.6,9.38,1.16)],slate)
 # Swept gaskets and machining seams follow the slope of the support.
 a=V((sg*27.16,-176,53.24));c=V((sg*20.12,-146,66.17))
 for off,r,m in [(0,.262,graph),(1.1,.111,brass)]:
  rod(a+Y*off,c+Y*off,r,m,10)
 a=V((sg*26.12,-115,52.9));c=V((sg*18,-120,67.82))
 strut(a,c,.65,1.14,graph,.11)
 # Splayed side shoulders, tied into the lower walkway.
 for y,w in [(-160,10.9),(-132,15.72)]:
  v=V((sg*27.4,y,53.28));d=V((sg*21.4,y+6.3,63.94))
  q=[v-Y*w*.5,v+Y*w*.5,d+Y*w*.38,d-Y*w*.38]
  if sg<0:q=[q[1],q[0],q[3],q[2]]
  pad(q,0,0,1,1,.247,graph,-1.56)
  pad(q,.013,.024,.988,.97,.42,side,.14)
  pad(q,.07,.61,.93,.849,.49,matt,.32)
  if y==-160:
   for i in range(3):pad(q,.115+i*.273,.679,.326+i*.273,.773,.55,dim if i==0 else seal,.45)
  else:
   for i in range(4):pad(q,.1,.643+.049*i,.91,.666+.049*i,.58,slate,.432)
end('舰桥   /   斜收主塔与翼根',.073,hab)
# Narrow galleries with walkable grating above a concealed support.
for sg in [-1,1]:
 a=-176 if sg>0 else -171;d=-106 if sg>0 else -110
 x=sg*28.1
 box(x,(a+d)*.5,51.63,4.53,d-a,.98,matt,.71)
 box(x,(a+d)*.5,52.13,4.31,d-a-.24,.144,side,.48)
 box(x+sg*1.33,(a+d)*.5,52.222,.144,d-a-2.1,.058,amber,.021)
 for y in [a+1,a+11.8,a+29.4,d-17,d-7.5]:
  box(x,y,52.186,3.83,.113,.082,seam)
 for u,v in [(a+.26,-150),(-147.8,d-.38)]:
  for h,r,m in [(.13,.105,matt),(.6,.046,slate),(1.13,.064,silver)]:
   rod((sg*30.06,u,52.21+h),(sg*30.06,v,52.21+h),r,m,8)
  count=ceil((v-u)/2.7)
  for i in range(count+1):
   y=u+(v-u)*i/count
   rod((sg*30.06,y,52.16),(sg*30.06,y,53.36),.067,graph,8)
   rod((sg*30.06,y,52.16),(sg*30.06,y,52.46),.117,side,8)
 for y in ([a+8,-149,d-12] if sg<0 else [-153,-119]):
  p=V((sg*27.48,y,52.23));q=Y;v=V((-.48*sg,0,1)).normalized();n=V((sg,0,.48)).normalized()
  def flat(dx,dy,d0,w,h,t,m,c=.1):
   rim(p+q*dx+v*dy+n*d0,q*w,v*h,n*t,m,c)
  flat(0,1.53,-2.06,3.54,3.32,2.52,matt,.28)
  flat(0,1.48,.387,2.23,2.87,.142,dark,.35)
  flat(.79 if y==-149 else 0,1.5,.493,1.85,2.57,.132,side,.3)
  flat(.79 if y==-149 else 0,2.06,.605,.76,.49,.128,seal,.12)
  flat(.79 if y==-149 else 0,2.06,.708,.62,.327,.043,W[2] if y==-149 else glass,.062)
  flat(.26 if y==-149 else -.53,1.35,.63,.091,.42,.22,brass,.04)
  flat(1.26,1.56,.5,.351,.72,.17,red,.05)
  flat(0,3.07,.42,1.71,.26,.58,graph,.086)
  flat(0,2.934,.71,1.19,.053,.263,W[1],.019)
  lamp=p+v*2.77+n*.94
  light('栈桥   /   舱门照明',lamp,p+n*1.21,44,(1,.68,.39),1.36,.26)
  if y==-149:
   flat(-.39,1.36,.55,.62,2.15,.018,matt)
   flat(-.36,2.32,.57,.61,.124,.036,W[0],.021)
   flat(-.533,1.25,.569,.116,1.86,.031,graph,.02)
   flat(.08,1.07,.575,.104,1.42,.03,brass,.026)
  for k in [-1,1]:
   t=p+q*k*1.24+n*.69
   tube([t+v*.29,t+v*.43+n*.17,t+v*1.21+n*.17,t+v*1.35],.048,alu,8)
 if sg<0:
  tube([(-26.9,-149,52.93),(-28.1,-149.16,52.32),(-28.8,-149.65,52.27),(-29,-151,52.276),(-28.15,-152,52.262),(-27.98,-155,52.3)],.061,seal)
  box(-28.3,-155,52.59,.83,1.39,.74,graph,.086)
  box(-28.3,-155,52.97,.86,1.4,.142,amber,.074)
end('栈桥   /   防滑步道、气密门和检修线',.014,hab)
# Tapered flight deck, with an overhanging single visor.
casting([(64.51,31,-151,-104,5.82),(67.56,41,-153,-96,7.7),(69.1,46.8,-154,-94.3,8.8),(70.48,47.6,-153,-93.85,8.5)],[side,field,field,slate,matt,slate,field,field])
casting([(70.36,47.41,-153,-94,8.5),(70.94,46.7,-152.6,-94.47,8.1)],dark)
casting([(70.87,40.4,-151,-98,7.3),(74.2,41.4,-151,-97,7.4)],ink)
gl=[ring8(70.87,44.9,-151.74,-95.39,8.4),ring8(74.15,47.42,-152.56,-94.01,8.44)]
casting([(74,49.2,-154,-92.46,8.29),(74.56,50.5,-154.4,-92,8.57)],graph)
casting([(74.51,50.7,-154.6,-91.96,8.67),(74.96,50.9,-154.7,-91.87,8.72),(76.04,47.4,-153.5,-93.6,8.3)],paint)
casting([(75.99,44.8,-152.3,-95.46,8),(76.28,44.2,-152,-95.66,7.77)],side)
end('瞭望舱   /   整体悬挑檐与夹层玻璃',.054,hab)
# Rear and side blackouts alternate with occupied bays behind small laminated panes.
for k in range(8):
 q=wall(gl,k);ln=(q[1]-q[0]).length
 count=[9,3,13,4,10,4,13,3][k]
 cuts=[0];widths=[U(2.4,3.58) for i in range(count)]
 for w in widths:cuts.append(cuts[-1]+w/sum(widths))
 for j,(u,v) in enumerate(zip(cuts,cuts[1:])):
  gap=(.15 if j%4 else .29)/ln
  pad(q,u-gap*.4,0,u+gap*.5,1,.18,graph,-.34)
  pad(q,u+gap*.39,.039,v-gap*.37,.12,.092,steel)
  if (k,j) in [(2,2),(2,3),(6,9),(6,10),(0,5),(0,6)]:
   pad(q,u,.03,v,.99,.33,side,-.165)
   pad(q,u+.014,.39,v-.014,.57,.375,dark,.24)
   continue
  pad(q,u+gap*.42,.107,v-gap*.37,.941,.031,glass,-.068)
  pad(q,u+gap*.53,.13,v-gap*.55,.9,-.36,C([dim,steel,dim,matt]),-.42)
  if (k==4 and j in [1,2,3,6,8]) or (k==6 and j in [0,2,3,6,7,8,11]) or (k not in [4,6] and U(0,1)<.43):
   pad(q,u+gap,.667,v-gap,.76,-.21,C([W[0],W[1],W[3],W[2]]),-.265)
   pad(q,u+gap,.626,v-gap*.81,.653,-.19,matt,-.268)
   pad(q,u+gap*.73,.166,u+gap*1.51,.844,-.12,ink,-.371)
   pad(q,u+.38*(v-u),.275,u+.65*(v-u),.454,-.116,graph,-.343)
   pad(q,u+gap,.34,v-gap,.397,-.17,C([W[2],dim]),-.26)
  if j%3==0:
   pad(q,u+.23*(v-u),.43,u+.52*(v-u),.57,-.13,W[3],-.29)
  if j in (1,count-2):pad(q,u,.03,u+gap*.72,.97,.238,slate)
 pad(q,0,.931,1,.995,.212,matt)
 pad(q,0,.037,1,.115,.176,brass)
 if k in (3,4,5):
  pad(q,.02,-.073,.98,-.034,.83,amber,.31)
end('瞭望舱   /   竖梃、遮板与值班内廊',.012,hab)
load('roof');load('weather')
