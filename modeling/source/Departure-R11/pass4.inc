# Local work pools aimed at maintenance recesses, with individual, serviceable fixtures
top=b.data.collections.new('R11 / 作业灯与局部舷号');s.collection.children.link(top)
for i in (9,10,18,19,20,21,24,26,25,27,22,23,5,14,8,17,15,16):
 k=f'{i:02d}';root=O[roster[k]['object']];col=top;rng=random.Random(i+134)
 sites=[a for a in pads[k]['sites'] if a[1]==1]
 for side,kind,p,x,y,z,L,w,mn,mx,name in sites:
  if k=='21' and side<0:continue
  P,X,Y,Z=map(V,(p,x,y,z))
  P=P+Z*(mx+.060*L)+Y*.401*L-X*.126*w
  A=Batch()
  A.box(P,X,Y,Z,w*.596,L*.036,L*.128,rail)
  A.box(P+Z*.061*L-Y*.054*L,X,Y,Z,w*.64,L*.12,L*.033,nickel)
  A.box(P+Z*.039*L-Y*.075*L,X,Y,Z,w*.49,L*.076,L*.025,warm if side>0 else white)
  for t in range(2+i%3):A.box(P+X*(.34+t*.081)*w+Z*(-.006*L),X,Y,Z,w*.041,L*.078,.034*L,flame)
  A.save(k+' · 检修灯遮光檐')
  data=b.data.lights.new(k+' · 交班照明',type='AREA');ob=b.data.objects.new(data.name,data);col.objects.link(ob)
  ob.parent=root;ob.matrix_parent_inverse=root.matrix_world.inverted()@Matrix.Translation(root.matrix_world.translation)
  ob.location=P+Z*.014*L-Y*.095*L;ob.rotation_euler=(-Y-Z*.28).to_track_quat('-Z','Y').to_euler()
  data.energy=(1.48 if side<0 else 2.35)*L*L;data.color=(1,.591,.241) if side>0 else (.39,.68,1)
  data.shape='RECTANGLE';data.size=w*.42;data.size_y=L*.05;data.use_custom_distance=True;data.cutoff_distance=L*1.75
# Add weak planet-side edge reflections to exposed shadow-side cargo recesses
for i in [9,10,18,19]:
 k=str(i).zfill(2);root=O[roster[k]['object']]
 for side in (-1,1):
  d=b.data.lights.new(k+' · 货台灯','AREA');obj=b.data.objects.new(d.name,d);top.objects.link(obj)
  obj.parent=root;obj.location=(side*51,-16,9)
  obj.rotation_euler=V((-side,0,-.39)).to_track_quat('-Z','Y').to_euler()
  d.shape='RECTANGLE';d.size=3.;d.size_y=38.;d.energy=560 if i!=19 else 960;d.color=(.44,.62,1);d.use_custom_distance=True;d.cutoff_distance=34
s.cycles.volume_max_steps=96;s.cycles.volume_step_rate=1.38
