# Retire the wide grille bank and carve the twin-sided recess into the aft heel.
def clear_parts(ob,accept):
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
 for v in bm.verts:v.tag=False
 kill=[]
 for v in bm.verts:
  if v.tag:continue
  v.tag=True;q=[v]
  for u in q:
   for ed in u.link_edges:
    w=ed.other_vert(u)
    if not w.tag:w.tag=True;q.append(w)
  c=sum((i.co for i in q),V((0,0,0)))/len(q)
  if accept(*c):kill+=q
 if kill:bmesh.ops.delete(bm,geom=kill,context='VERTS')
 bm.to_mesh(ob.data);bm.free();ob.data.update()
for ob in meshes():
 if '舰首压条与腹舱后框' in ob.name or '下翼 · 底面' in ob.name:
  b.data.objects.remove(ob,do_unlink=True);continue
 if '后腹 · 内收' in ob.name:clear_parts(ob,lambda x,y,z:z<-174)
 if any(t in ob.name for t in ['翼面','掠翼','翼根','回掠翼','发光舱沿']):continue
 p=data(ob);x,y,z=p.T.copy();v=blend((-z-127)/86)*blend((481-y)/105)
 p[:,0]*=1-.285*v;p[:,1]-=v*21;p[:,2]+=v*11
 update(ob,p)
# Split underslung skids, open on centreline. Outer edge follows two tangents then rolls into the belly.
def ventral(t,v,h):
 f=S((t-243)/34)
 y=t+v*(22-27*f)
 x=(43+46*f)+(159+26*S((t-110)/50)-77*f)*v
 z=-248+2*v+61*f+23*S((t-307)/17)
 return (x,y,z+h*(5.5+6*f+3*v))
def bottom(a,c,p,q,l,h,k,n=9):
 g.loft([[ventral(t,(p+q)*.5+v,(l+h)*.5-u) for v,u in corners(q-p,h-l,.022)] for t in np.linspace(a,c,n+1)],k)
for sn in both():
 bottom(-12,329,.01,.98,-.82,.85,iron,58)
 bottom(-11,320,.022,.954,-.99,.94,slate,63)
 bottom(-12,314,.926,1.01,-.64,.66,clay,60)
 bottom(17,45,.936,1.016,-.62,.62,red,4)
 bottom(51,58,.936,1.016,-.62,.62,red,4)
 for a,c in [(-10,39),(40,82),(83,137),(138,172),(173,208),(209,244),(245,275),(276,307)]:
  for i,(p,q) in enumerate([(.03,.23),(.24,.57),(.58,.89)]):
   bottom(a,c,p,q,-1.12,-.89,C([clay,fog,slate]))
   bottom(a,c,p,q,.81,1.036,C([slate,fog,clay]))
   if i==1 and a in [40,173,245]:
    bottom(a+3,c-3,p+.035,q-.035,-1.28,-1,iron)
    for t in np.linspace(a+5,c-6,7):bottom(t,t+1.29,p+.062,q-.062,-1.4,-1.17,slate,2)
   else:bottom(a+4,a+7,q-.11,q-.03,-1.21,-1.07,ash,2)
 # Hollowed triangular transition shoe, tapering from service trench
 poly(116,202,[(31,-239),(90,-187),(202,-173),(290,-191),(217,-236),(193,-245)],ash,.039)
 poly(162,207,[(40,-236),(95,-188),(177,-192),(196,-236)],fog,.046)
 for y in [105,121,152,176]:
  shutter(207,y,-212,11,24)
 for y in (69,107,172):
  strut((116,y,-247),(98,y+61,-161),19,19,slate,4)
 # Tapered shoulder closes at the top of the bevel. Recessed flanges face the ground.
 poly(91,168,[(182,-155),(428,-114),(342,-217),(291,-231),(227,-215)],iron,.119)
 poly(122,184,[(191,-149),(402,-124),(332,-221),(310,-226),(231,-199)],slate,.08)
 poly(148,191,[(215,-159),(392,-129),(316,-210)],fog,.045)
 splice(150,192,(311,-216),(390,-130),7,clay)
 for y,z,r in [(320,-170,12),(278,-170,7)]:
  disk(161,193,y,z,r,iron)
  disk(192,196,y,z,r*.72,slate,r*.6)
  disk(195,197,y,z,r*.4,al,n=12)
 # inboard return leads to the bottom of the central rectangular service hatch
 a=V((104,260,-224));c=V((104,429,-126))
 strut(a,c,112,18,ash,4)
 for x in [62,151]:
  u=a.copy();v=c.copy();u.x=x;v.x=x
  strut(u,v,13,22,clay,1.35)
  for h in [.22,.38,.63,.79]:strut(u.lerp(v,h),u.lerp(v,h+.024),15,24,slate,1)
 for t,r in [(.21,19),(.73,11)]:
  ctr=a.lerp(c,t);n=V((0,.501,-.865))
  for h,H,w,k in [(4,14,r+6,iron),(12,17,r+3,slate),(16,20,r,ash),(19,21,r*.74,al),(20,22,r*.61,iron)]:
   line(ctr+h*n,ctr+H*n,w,k,48)
 for h in [-1,1]:
  t=V((h*28,8,-11))
  line(a+t,c+t,2.39,slate)
  for v in [.17,.47,.74]:
   line(a.lerp(c,v)+t,a.lerp(c,v+.045)+t,3.27,al)
 finish('舰底 · 后掠双翼与斜接舱',.096)
