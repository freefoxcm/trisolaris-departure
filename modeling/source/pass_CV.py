selection=["escort","wide","cargo"]
def dock_mask(i):
 ob=vessels[i];ax=axes(i);back=ax.inverted()
 m=ob.data.materials
 copies={}
 g=None
 for idx in [0,8,13,24,25,30]:
  plain=m[idx].copy();plain.name='三体舰队 · %02d 未涂装配件 %02d'%(i,idx)
  q=bs(plain);tr=plain.node_tree;mix=q['Base Color'].links[0].from_node
  g=mix.inputs[0].links[0].from_node.node_tree
  if mix.inputs[1].is_linked:tr.links.new(mix.inputs[1].links[0].from_socket,q['Base Color'])
  else:
   tr.links.remove(q['Base Color'].links[0]);q['Base Color'].default_value=mix.inputs[1].default_value
  met=q['Metallic'];old=met.links[0].from_node.inputs[3].default_value;tr.links.remove(met.links[0]);met.default_value=old
  copies[idx]=len(m);m.append(plain)
 # Separate trim, valves, narrow strips, raised louvres and covers by connected shell.
 bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(back)
 for v in bm.verts:v.tag=False
 cargo=i in (8,9,17,18);strike=i in (5,6,7,14,15,16);escort=i in (1,2,3,4,10,11,12,13)
 for face in bm.faces:
  if face.material_index not in copies or face.verts[0].tag:continue
  todo=[face.verts[0]];verts=[];faces=set()
  while todo:
   v=todo.pop()
   if v.tag:continue
   v.tag=True;verts.append(v);faces.update(v.link_faces)
   for e in v.link_edges:
    w=e.other_vert(v)
    if not w.tag:todo.append(w)
  lo=[min(v.co[k] for v in verts) for k in range(3)];hi=[max(v.co[k] for v in verts) for k in range(3)]
  w,l,h=[z-a for a,z in zip(lo,hi)]
  small=(w<3.61 or h<2.36 or l<9.05 or w*l*h<316)
  if escort and lo[1]<-90 and hi[2]>13.89:small=True
  if small:
   for f in faces:
    if f.material_index in copies:
     f.material_index=29 if escort and lo[2]>14.1 and 15<w<17 and 36<l<39 else copies[f.material_index]
 if escort:
  for v in bm.verts:
   y=v.co.y
   if y<-72:
    t=max(0,min(1,(-y-72)/54));t=t*t*(3-2*t)
    v.co.z*=1-.213*t
    v.co.x*=1-.092*t
    v.co.y+=t*(3.68+max(0,abs(v.co.x)-17)*.228)
 if cargo:
  for v in bm.verts:
   t=min(1,max(0,(-v.co.y-77)/19));v.co.z*=1-.114*t
 bm.transform(ax);bm.normal_update();bm.to_mesh(ob.data);bm.free();ob.data.update()
 # Break up large fields with localized dry paint variation. Keep service markings readable.
 nd=g.nodes;ln=g.links.new
 ramp=next(n for n in nd if n.bl_idname=='ShaderNodeValToRGB')
 for el in list(ramp.color_ramp.elements):
  x=el.position*270-145
  if el.color[3]<.1:continue
  isred=el.color[1]<.08
  if escort and x<-85:
   if i in (1,4,10,12):el.color=(.226,.246,.259,.83) if not isred else (.116,.132,.143,.76)
   elif isred and x<-106:el.color=(.33,.346,.345,.91)
   elif isred:el.color=(.177,.209,.215,.94)
  if escort and x>19 and i in (3,11,13) and x<48:el.color=(.077,.086,.105,.54)
  if cargo and x>0:
   el.color=(.255,.24,.219,.78) if not isred else (.137,.157,.166,.73)
  if strike:
   if x<-20:el.color=(.134,.15,.163,.74)
   if isred and i%2==0 and x>23:el.color=(.166,.17,.18,.93)
  if i>=19 and x<0:el.color=(.13,.16,.175,.66)
 paint=next(n for n in nd if n.bl_idname=='ShaderNodeMixRGB')
 paint.inputs[0].default_value=.315
 out=next(n for n in nd if n.bl_idname=='NodeGroupOutput')
 diffuse=nd.new('ShaderNodeMixRGB');diffuse.blend_type='MULTIPLY';diffuse.inputs[0].default_value=.22
 tx=nd.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=.63;tx.inputs['Detail'].default_value=4.6
 uv=next(n for n in nd if n.bl_idname=='ShaderNodeTexCoord')
 ln(uv.outputs['Object'],tx.inputs[0]);ln(tx.outputs[0],diffuse.inputs[2]);ln(paint.outputs[0],diffuse.inputs[1]);ln(diffuse.outputs[0],out.inputs[0])
for ci in range(1,21):dock_mask(ci)

def yard_finish():
 for i in (8,9,17,18):
  p=Fold(i);B=p.spine;P=p.panel
  for d in (-1,1):
   # Cross the open tank recess with a load-bearing sill.
   for sg in (-1,1):
    z=sg*11.6
    B([(y,d*x,z,w,h) for y,x,w,h in [(-87,42.37,2.36,1.61),(-76,44.76,2.72,2.12),(-51,45.16,2.55,2.03),(-37,46.72,2.37,2.62),(27,46.68,2.37,2.5),(43,43.42,2.62,1.95),(58,36.17,2.22,1.24)]],25,.51,21)
    for y1,y2,mat in [(-37.82,-20.36,30),(-19.92,6.86,29),(7.3,23.86,30),(24.18,33.74,32)]:
     B([(v,d*49.08,z,.53,1.39) for v in [y1,y1+.6,y2-.67,y2]],mat if mat!=30 else 29,.54,8)
     for v in [y1+1.13,y2-1.13]:
      P(d*49.6,v,z-.78,.14,.32,1.56,9,.103,.058)
    for t in (-30.3,-27.6,-24.9):
     B([(v,d*49.62,z,.132,1.38) for v in (t,t+1.74)],32,.38)
   # Soft return between the stern housing and the bay frame.
   B([(-115,d*39.41,0,1.03,7.13),(-107,d*42.8,0,2.03,9.9),(-99,d*44.06,0,2.09,10.64),(-86,d*44.11,0,1.54,11.75)],25,.64,21)
   for v in [-106,-103.4,-100.8]:
    P(d*45.69,v,-6.9,.64,.68,13.8,21 if v!=-103.4 else 3,.34,.18)
  p.finish()
 for i in (5,6,7,14,15,16):
  p=Fold(i);P=p.panel
  end=(27,36,52)[(i-5)%9];z=(-3,12,6)[(i-5)%9]
  for d in (-1,1):
   # Outboard wing identifiers follow the slope and sweep of each variant.
   def local(u,t,h):
    s0=(t+51)/24;ht=(1-s0)*(z*.73+6.08)+s0*11.13
    return (d*((1-s0)*(end-9)+s0*22)+u,t,ht+h)
   for j,(v,sz,mat) in enumerate([(-29.37,.71,32),(-27.94,.53,17),(-48.78,1.17,33)]):
    P(0,v,-.127,3.12,sz,.31,mat,.163,.052,axis=local)
  p.finish()
yard_finish()
s['修订说明']='保留 CR 母舰与原编队。护卫舰采用横贯式尾舱。作业件与编号避开大面积识别色，补给舰使用跨舱侧梁。'
# end CV
