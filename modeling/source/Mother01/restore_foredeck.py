from pathlib import Path
D=Path(__file__).resolve().parent
exec((D/'flat_check.py').read_text(encoding='utf8').split('arc=gather()')[0])
a0=(D/'loft_refine.py').read_text(encoding='utf8')
exec(a0[:a0.index('def blend')].replace("F=coll('06  /  沿舷细部',core)","F=coll('07  /  垂艏 · 折角侧板',core)"))
exec(a0[a0.index('def bow('):a0.index('for ob in [o]')])
nv=0
for name,P in ref.items():
 ob=s.objects[name];A=data(ob)
 idx=A[:,1]>802
 P=P[P[:,1]>802];Q=bow(P.copy())
 if not np.allclose(A[idx],Q,atol=.001):
  from mathutils.kdtree import KDTree
  k=KDTree(len(Q))
  for i,point in enumerate(Q):k.insert(point,i)
  k.balance()
  match=[k.find(pt) for pt in A[idx]]
  assert max(val[2] for val in match)<.002,name
  P=P[[val[1] for val in match]]
 A[idx]=P;update(ob,A);nv+=len(P)
print('RESTORED',nv,flush=True)
for ob in meshes():
 if '窄艏 ·' in ob.name:b.data.objects.remove(ob,do_unlink=True)
# Rebuild the forward drop at full scale. YZ stations along the side and underside.
def plane(y,z):return 89-.036*(y-730)+.168*(z+155)
def plated(label,bv=.13):
 ob=finish(label,bv)
 p=data(ob);x,y,z=p.T.copy();v=np.abs(x)-100+plane(y,z);p[:,0]=side*np.where(v<12,12*np.exp((v-12)*.08333),v)
 update(ob,p)
 return ob
side=1;tag='中轴'
outline=[(621,-37),(914,-12),(1010,-13),(1054,-51),(1066,-77),(844,-311),(818,-333),(756,-327),(733,-315),(682,-279),(649,-141)]
def body(p):
 if sum(y*Z-z*Y for (y,z),(Y,Z) in zip(p,p[1:]+p[:1]))<0:p=p[::-1]
 rings=[]
 for sn in [-1,1]:
  rings.append([(sn*(plane(y,z)-18),y,z) for y,z in p])
 g.loft(rings,ash)
body(outline)
beam([(616,0,-50,142,56,16),(653,0,-65,186,111,19),(821,0,-58,179,104,17),(977,0,-42,170,83,14),(1057,0,-46,90,45,8)],iron)
finish('垂艏 · 内龙骨',.87)
for sn in both():
 # stepped trailing shoulder, cropped toe and angled bolsters
 p=[(626,-72),(837,-41),(900,-76),(860,-139),(864,-187),(824,-324),(809,-331),(753,-324),(683,-278),(653,-146)]
 poly(56,97,p,iron,.017)
 poly(74,98,[(633,-89),(846,-72),(875,-97),(865,-150),(823,-202),(743,-223),(660,-172)],slate)
 poly(68,99,[(644,-119),(715,-104),(735,-174),(760,-222),(810,-276),(802,-327),(750,-320),(683,-277)],clay,.015)
 poly(87,100,[(642,-115),(824,-69),(850,-87),(829,-105),(796,-107),(783,-133),(763,-174),(750,-195),(727,-199),(691,-181)],fog)
 poly(77,101,[(660,-166),(681,-177),(699,-207),(719,-221),(741,-245),(792,-253),(824,-271),(818,-319),(808,-330),(749,-322),(683,-277)],clay,.009)
 poly(80,100,[(839,-94),(875,-99),(884,-135),(854,-188),(838,-204),(832,-234),(779,-240),(730,-204),(746,-187),(783,-180)],fog)
 # raised fair cheek with distinctive stepped cutout and a long slant forward
 poly(49,95,[(816,-70),(994,-19),(1050,-43),(1032,-96),(858,-297),(843,-299),(827,-329),(811,-333),(827,-224),(853,-159),(836,-117)],iron)
 poly(57,104,[(849,-92),(908,-63),(971,-31),(1040,-47),(1047,-65),(1021,-85),(992,-87),(974,-108),(856,-297),(840,-297),(830,-320),(819,-320),(837,-219),(859,-181),(873,-150),(857,-141),(838,-125)],pearl,.012)
 poly(92,105,[(893,-128),(956,-106),(925,-161),(856,-279),(851,-287),(840,-287),(852,-214)],clay)
 poly(61,96,[(635,-101),(651,-142),(681,-278),(692,-285),(731,-314),(710,-304),(672,-281),(655,-205)],slate)
 # faceted transom under the flat upper deck
 poly(71,109,[(834,-91),(938,-41),(983,-38),(1048,-51),(1043,-70),(981,-85),(910,-96),(876,-116),(840,-116)],clay,.027)
 poly(88,111,[(952,-58),(1032,-63),(1024,-84),(966,-82),(939,-78)],iron)
 # leading edge recessed return, full-depth service colour
 poly(27,77,[(1047,-41),(1073,-63),(1062,-91),(850,-314),(825,-330),(815,-326),(838,-292),(930,-160),(997,-75)],ash)
 poly(40,93,[(1000,-80),(1036,-75),(1060,-83),(858,-299),(831,-323),(840,-292),(936,-162)],red,.026)
 poly(31,59,[(1050,-66),(1070,-74),(1067,-91),(977,-188),(872,-294),(848,-312),(854,-300)],slate)
 poly(46,84,[(829,-330),(818,-335),(761,-329),(739,-321),(803,-322),(823,-310)],iron)
 plated('垂艏 · 截角侧甲与识别条',.44)
 if 'draft' not in sys.argv:run('foredeck_detail.py')
b.context.view_layer.update()
for ob in list(F.objects):
 bm=bmesh.new();bm.from_mesh(ob.data)
 for depth in [205.37,241.51,276.51,305.31]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0002,plane_co=(0,0,-depth),plane_no=(0,0,1))
 bm.to_mesh(ob.data);bm.free();ob.data.update()
 p=data(ob);f=np.maximum(-p[:,2]-205.37,0)/130
 p[:,0]*=1-.41*f;p[:,1]-=8*f;p[:,2]+=6*f
 update(ob,p)
exec((D/'arc_cleanup.py').read_text(encoding='utf8'))
cams={}
c=V((88,727,-155));n=V((cos(.54)*cos(.395),sin(.54)*cos(.395),-sin(.395)))
# left margin includes the retained engine pods
cams['match']=shot('垂艏 / 仰视',c+n*(1085/.59),c,43)
cams['match'].data.shift_x=-.119;cams['match'].data.shift_y=-.009
cams['close']=shot('垂艏 / 局部',c+n*(1085/.59),(57,835,-159),106)
cams['high']=shot('平头双叉 / 甲板',(1505,1550,824),(0,502,-15),45)
cams['side']=shot('垂艏 / 正侧面',(2440,446,-87),(0,453,-57),57)
b.context.view_layer.update()
if 'save' in sys.argv:
 s['修订']='平头双叉甲板 · 还原原甲板，重建舰首下方楔体。'
 s['垂舷']='07  /  前垂艏与分层舰尾。下方楔体分组为「07  /  垂艏 · 折角侧板」。'
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;r=space.region_3d
   r.view_location=(0,447,-68);r.view_rotation=cams['match'].rotation_euler.to_quaternion();r.view_distance=1650
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-FlatDeck.blend'),compress=True,copy=True)
if 'still' in sys.argv:
 sys.path.insert(0,str(D));from camera import gpu
 gpu();s.timeline_markers.clear();s.render.use_persistent_data=True;s.render.use_motion_blur=False
 s.render.resolution_x=1600;s.render.resolution_y=900;s.cycles.samples=18
 if 'draft' in sys.argv:s.render.resolution_percentage=80;s.cycles.samples=9
 for k in sys.argv[sys.argv.index('still')+1:]:
  s.camera=cams[k];s.render.filepath=str(D/('FlatDeck-'+k+'.png'));b.ops.render.render(write_still=True)
