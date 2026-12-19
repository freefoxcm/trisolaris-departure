hab=next(c for c in b.data.collections if c.name.startswith('24   /   C'))
inside=b.data.collections.new('24   /   J    驾驶室与值班内廊');s.collection.children.link(inside)
random.seed(802)
steel=finish('盐灰蓝钢',(.089,.111,.131),.521,.442,.92)
smoke=finish('深烟灰',(.041,.052,.061),.46,.51,.95)
blued=finish('冷轧铝',(.124,.156,.177),.61,.415)
silt=finish('磨耗粉尘',(.253,.219,.169),.24,.67,1)
linen=finish('亚麻隔热毡',(.262,.24,.201),.07,.72,1)
putty=finish('旧象牙色内衬',(.42,.392,.31),.13,.53,.62)
coal=gm('橡胶')
tape=finish('磨旧橙漆',(.533,.155,.031),.31,.56,1.12)
glass=mat('低铁夹层玻璃',(.655,.774,.786),.02,.022,0,False)
bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=.97
bs.inputs['IOR'].default_value=1.49
s.cycles.transmission_bounces=max(5,s.cycles.transmission_bounces)
s.cycles.max_bounces=max(s.cycles.max_bounces,6)
def stencil(body,p,q,v,size,m):
 f=b.data.curves.new('蚀刻','FONT');f.body=body;f.size=size;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.003;f.resolution_u=4;f.space_character=1.1
 f.materials.append(m);o=obj('涂装   /   '+body,f,hab);o.location=p
 o.rotation_euler=Matrix((q,v,q.cross(v))).transposed().to_euler()
def reframe(p0,q0,v0):
 global p,q,v,n
 p=V(p0);q=V(q0).normalized();v=V(v0).normalized();n=q.cross(v).normalized()
def loc(x,y,z=0):return p+q*x+v*y+n*z
def tab(x,y,z,w,h,t,m,c=.06):rim(loc(x,y,z),q*w,v*h,n*t,m,c)
def line(x,y,xx,yy,z,r,m):rod(loc(x,y,z),loc(xx,yy,z),r,m,8)
def joint(x,y,z,r=.066):
 rod(loc(x,y,z-.05),loc(x,y,z+.026),r*1.4,seam,10)
 rod(loc(x,y,z+.018),loc(x,y,z+.079),r,silver,6)
def sign(body,x,y,z,size,m):stencil(body,loc(x,y,z),q,v,size,m)
def wall(rows,m):
 return rib([(z,0,(a+d)/2,w,d-a,c) for z,w,a,d,c in rows],m)
# A deep, narrow core. The thrust spine blends up behind the window deck.
wall([(47.2,43,-198,-88,7.1),(51.54,42.5,-190,-89,6.8),(53.36,37.4,-182,-92,5.7)],[side,matt,field,slate,steel,slate,field,matt])
wall([(53.15,30,-183,-98,5.4),(60.56,30,-167,-103,4.6),(67.52,26,-151,-107,4.4),(69.3,26,-150,-107,4.33)],[matt,steel,steel,smoke,smoke,steel,steel,matt])
wall([(54.1,26,-193,-139,4.1),(58.7,24,-185,-141,3.7),(66.4,19,-168,-141,3),(72.6,15,-157,-144,2.62),(75.16,12.4,-152,-144,2.1)],field)
wall([(50.1,19,-121,-81,3.4),(54.5,14.2,-114,-90,2.68),(67.14,10.38,-115,-106,1.6)],graph)
wall([(50.4,11.6,-103,-81,2.5),(52.8,10.2,-106,-85,1.6),(53.7,8.5,-105,-88,1.36)],side)
for sg in [-1,1]:
 def f(rows,m):rib([(z,sg*x,y,w,l,c) for z,x,y,w,l,c in rows],m)
 # Deep, swept structural cheeks terminate under the visor.
 f([(49.83,16.1,-109,11.42,29.1,3),(54.44,15.32,-111.16,9.4,24.72,2.7),(66.5,12.82,-116,6.1,16.86,1.46),(69.36,12.78,-115,6.13,15,1.39)],steel)
 f([(51.65,17.3,-160,8.4,49,2.8),(56,16.91,-159.7,8.3,38,2.7),(68.3,13.01,-147.51,6.23,22,1.62)],side)
 # Leading steel spar and twin shadow slot.
 a=V((sg*13.6,-94.18,52.58));z=V((sg*11.31,-106.64,68.16))
 strut(a,z,2.82,2.39,slate,.42)
 for j in [0,1]:
  xx=sg*(6.24+j*1.26)
  tube([(xx*.84,-88.97,49.95),(xx,-94.72,54.3),(xx*.94,-105.14,64.97),(xx*.97,-109.35,68.42)],.53 if j else .36,brass if j else ink,12)
 for j in range(2):
  k=sg*(7+j*1.72)
  tube([(k,-187.4,57.4),(k,-177.61,62.47),(k,-166.9,67.21),(k*.87,-157,72.43),(k*.77,-151.5,74.22)],.264 if j else .487,matt if j else brass)
 for y,x,z in [(-175.5,8.11,63.31),(-161,7.48,70.36)]:
  rim((sg*x,y,z-.88),X*3.97,(Y+Z*.47)*1.36,Z*1.77,slate,.17)
end('舰岛   /   斜承力筒与背部收坡',.067,hab)
# A clipped aerofoil planform. The straighter central lengths admit a deep room.
def bowring(z,e):
 return [V((x+e*i,y+e*j,z)) for x,y,i,j in [(-10,-153,-.43,-1),(10,-153,.43,-1),(18.64,-143,1,-.45),(18.64,-112,1,.36),(11.56,-102,.51,1),(-11.56,-102,-.51,1),(-18.64,-112,-1,.36),(-18.64,-143,-1,-.45)]]
def flange(tab0,m):loft([bowring(*pair) for pair in tab0],m)
flange([(66.27,-4.31),(67.96,-1.31),(68.42,-.35)],steel)
flange([(68.29,-.63),(68.86,.38),(69.31,.56),(69.57,.14)],side)
flange([(69.55,.06),(69.68,.11),(69.81,.06)],dark)
flange([(69.78,-.21),(69.92,-.26)],graph)
# Thin cantilevered roof, rolled perimeter and two tapers, without a high mast.
flange([(74.02,1.44),(74.18,1.77),(74.32,2.38)],smoke)
flange([(74.31,2.41),(74.55,2.53),(74.81,1.42)],silver)
flange([(74.8,1.4),(75.024,.27)],field)
flange([(75.012,-.26),(75.133,-.62)],side)
end('舷窗舱   /   折角承台及薄檐',.034,hab)
# Actual laminated panes, with two deeper solid buttresses and occasional narrow opening bays.
def quad(A,B,C,D,x,y,h):
 return surf(A,B,C,D,x,y)+(B-A).cross(D-A).normalized()*h
def skin(f,x,y,dx,dy,inset,h,m):
 loft([[quad(*f,i,j,z) for i,j in [(x,y),(dx,y),(dx,dy),(x,dy)]] for z in [inset,h]],m)
L=bowring(69.83,0);T=bowring(74.13,1.41)
for k in range(8):
 j=(k+1)%8;pan=[L[k],L[j],T[j],T[k]];le=(L[j]-L[k]).length
 cuts=[[0,.22,.44,.7,1],[0,.36,.68,1],[0,.092,.182,.286,.431,.58,.72,.86,1],[0,.435,.735,1],[0,.142,.304,.481,.659,.834,1],[0,.294,.657,1],[0,.15,.293,.456,.61,.704,.817,.907,1],[0,.31,.62,1]][k]
 for i,(u,d) in enumerate(zip(cuts,cuts[1:])):
  gap=.072/le
  shield=k in [0,1,7] or (k==2 and i in (0,1,6)) or (k==6 and i in (5,7))
  if shield:
   skin(pan,u,0,d,1,-.35,.145,steel if k in [2,6] else side)
   skin(pan,u+.28/le,.145,d-.28/le,.846,.135,.181,matt)
   skin(pan,u+.37/le,.17,d-.37/le,.82,.163,.226,steel)
   if k not in [1,7]:
    for r in range(3):skin(pan,u+.49/le,.26+.099*r,d-.49/le,.297+.099*r,.22,.28,dark)
  else:
   skin(pan,u+gap,.031,d-gap,.985,-.072,-.016,glass)
   skin(pan,u+gap,.013,d-gap,.112,-.101,.042,smoke)
  t0=.19 if i else .37
  skin(pan,u-t0/le*.58,0,u+t0/le*.58,1,-.42,.155,ink)
  skin(pan,u-t0/le*.35,0,u+t0/le*.35,1,.125,.202,blued)
 for y,dy,h,m in [(.014,.046,.21,steel),(.083,.11,.14,brass),(.948,.984,.171,graph)]:
  skin(pan,0,y,1,dy,-.19,h,m)
end('外窗   /   斜装夹胶窗、折角框与遮板',.009,hab)
load('loftdeck')
load('room')
load('grime');load('wear18')
load('apron')
load('service')
