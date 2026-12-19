# Visual orientation in the baked, banked mesh frame. Only the two
# upper assemblies move. The collars and the faceted skin stay fixed.
def align_art(i):
 ob=vessels[i]
 deck=OriginalDeck()
 deck.setup(i)
 ax=axes(i).to_3x3()
 inv=ax.inverted()
 Z=(ax@Vector((0,0,1))).normalized()
 Y=(ax@Vector((0,1,0))).normalized()
 seat=[21.3,21.4,24.3][deck.v]-(.65 if deck.port else 0)
 verts=ob.data.vertices
 for d,idx in [(-1,6),(1,7)]:
  assert '双联副炮' in ob.vertex_groups[idx].name
  def edge(t):
   x,y,_=deck.pt(d,t)
   return ax@Vector((x,y,0))
  V=(edge(-26)-edge(-43)).normalized()
  theta=math.atan2(Z.dot(Y.cross(V)),Y.dot(V))
  center=ax@Vector((seat*d,-42.15,14.4))
  rot=Matrix.Rotation(theta,3,Z)
  vs=[v for v in verts if any(g.group==idx for g in v.groups)]
  # Identify the integral ring from its connected component.
  ids={v.index for v in vs}
  nbr={j:[] for j in ids}
  for e in ob.data.edges:
   a,c=e.vertices
   if a in ids:nbr[a].append(c);nbr[c].append(a)
  todo=[min(ids,key=lambda j:(inv@verts[j].co).z)]
  fixed=set()
  while todo:
   j=todo.pop()
   if j in fixed:continue
   fixed.add(j);todo.extend(nbr[j])
  assert len(fixed)==320
  for j in ids-fixed:
   v=verts[j];v.co=center+rot@(v.co-center)
  print(ob.name,idx,round(math.degrees(theta),3),len(ids-fixed),flush=True)
 ob.data.update()
for i_art in (5,6,7,14,15,16):align_art(i_art)
s['修订说明']='三体舰队 · 攻击舰左右副炮顺各自舷边内收。保留原折面装甲、座圈和主炮。'
