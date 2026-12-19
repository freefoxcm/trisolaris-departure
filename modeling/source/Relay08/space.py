s.world=b.data.worlds.new('Vacuum')
t,N,L=linktree(s.world);back=t.nodes.get('Background')
back.inputs['Color'].default_value=(.0025,.0048,.009,1);back.inputs['Strength'].default_value=.48
sun=light('常星',(0,0,520),(-.83,-.37,-.53),8.84,(1,.89,.74),0,c=sky);sun.data.angle=.012
fill=light('大气反照',(0,0,-420),(.42,-.47,.8),2.37,(.39,.625,1),0,c=sky);fill.data.angle=1.42
rim=light('高轨散射',(0,220,20),(.32,.88,-.28),1.34,(.54,.72,1),0,c=sky);rim.data.angle=.53
# Physical stellar points distributed isotropically
stars=[mat('高色温',(.58,.74,1),0,.3,False,.39),mat('主序星',(1,.94,.84),0,.3,False,.23),mat('远星',(.68,.79,1),0,.3,False,.081)]
for m in stars:m.cycles.emission_sampling='NONE'
for i in range(2800):
 u=U(0,tau);v=U(-1,1);k=V((cos(u)*sqrt(1-v*v),sin(u)*sqrt(1-v*v),v))
 p=k*132000;a,d,h=basis(k);r=U(16,46)
 if U(0,1)<.026:r*=1.77
 rod(p,p+h*12,r,C([stars[2]]*9+stars[:2]),6)
st=B.save('星野 / 视差球',sky);st.visible_shadow=False;st.visible_diffuse=False;st.visible_glossy=False
def planet():
 pc=V((-.12,-.59,-.81)).normalized()*10400000
 def sphere(n,r,m):
  b.ops.mesh.primitive_uv_sphere_add(segments=320,ring_count=160,radius=r,location=pc)
  o=b.context.object;o.name=n;o.data.materials.append(m)
  for c in list(o.users_collection):c.objects.unlink(o)
  sky.objects.link(o)
  for f in o.data.polygons:f.use_smooth=True
  return o
 m=b.data.materials.new('海洋与卷云');t,N,L=linktree(m);q=t.nodes.get('Principled BSDF');q.location=(580,0);t.nodes.get('Material Output').location=(860,0)
 tex=N('TexCoord',-1420,0).outputs['Generated']
 v=N('VectorMath',-1200,60);v.operation='MULTIPLY';v.inputs[1].default_value=(.73,1.53,2.74);L(tex,v.inputs[0])
 def noise(x,y,sc,det,dis,vec):
  u=N('TexNoise',x,y);L(vec,u.inputs[0]);u.inputs['Scale'].default_value=sc;u.inputs['Detail'].default_value=det;u.inputs['Roughness'].default_value=.61;u.inputs['Distortion'].default_value=dis;return u.outputs[0]
 a=noise(-983,550,16,9,.96,v.outputs[0]);f=noise(-983,50,311,7,.53,v.outputs[0])
 u=N('MixRGB',-670,460);u.inputs[0].default_value=.235;L(a,u.inputs[1]);L(f,u.inputs[2])
 r=N('ValToRGB',-395,440);L(u.outputs[0],r.inputs[0]);e=r.color_ramp.elements;e.remove(e[1])
 for i,(z,c) in enumerate([(.41,(.012,.059,.131)),(.477,(.049,.113,.18)),(.506,(.17,.257,.352)),(.527,(.341,.427,.497)),(.577,(.66,.695,.716)),(.619,(.93,.94,.96))]):
  v1=e.new(z) if i else e[0];v1.position=z;v1.color=(*c,1)
 mix=N('MixRGB',140,360);mix.inputs[2].default_value=(.16,.35,.62,1);L(r.outputs[0],mix.inputs[1])
 w=N('LayerWeight',-386,50)
 v=N('Math',-100,20);v.operation='POWER';ex=v.inputs[1];ex.default_value=2.5;L(w.outputs[1],v.inputs[0]);L(v.outputs[0],mix.inputs[0])
 L(mix.outputs[0],q.inputs[0]);q.inputs['Roughness'].default_value=.8
 bump=N('Bump',130,-245);bump.inputs['Strength'].default_value=.36;bump.inputs['Distance'].default_value=3200;L(f,bump.inputs['Height']);L(bump.outputs[0],q.inputs['Normal'])
 earth=sphere('行星 / 海面和气旋',6371000,m)
 # thin atmospheric volume
 am=b.data.materials.new('高空分子散射');t,N,L=linktree(am);t.nodes.remove(t.nodes.get('Principled BSDF'))
 sc=N('VolumeScatter',-320,10);sc.inputs['Color'].default_value=(.126,.412,.93,1);sc.inputs['Density'].default_value=.0000032;sc.inputs['Anisotropy'].default_value=.12
 L(sc.outputs[0],t.nodes.get('Material Output').inputs['Volume'])
 sphere('平流层 / 39 km',6428000,am)
planet()
# The R3 local coordinate system is used as a metre stage.
with b.data.libraries.load(str(D.parent/'Keel-R3.blend'),link=False) as (src,dst):dst.objects=['Mothership','Scout','Escort.003']
for o in dst.objects:
 o.parent=None;o.location-=V((1240,1200,140));wing.objects.link(o)
b.data.orphans_purge(do_recursive=True)
