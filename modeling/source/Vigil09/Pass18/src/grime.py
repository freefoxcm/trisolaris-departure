# Metre-scale coating wear: drawn-out residue over fine chipped ceramic and exposed metal.
def weathered(name,c,d,scale,scar=.333,rough=.54,metal=.36):
 m=finish(name,c,metal,rough,1.03);t=m.node_tree;N=t.nodes.new;L=t.links.new
 bs=t.nodes.get('Principled BSDF')
 def add(kind,x,y):
  a=N('ShaderNode'+kind);a.location=(x,y);return a
 co=add('TexCoord',-1570,-876).outputs['Object']
 def detail(f,st,y):
  a=add('VectorMath',-1270,y);a.operation='MULTIPLY';a.inputs[1].default_value=st;L(co,a.inputs[0])
  z=add('TexNoise',-1070,y);z.inputs['Scale'].default_value=f;z.inputs['Detail'].default_value=7;z.inputs['Roughness'].default_value=.71;L(a.outputs[0],z.inputs[0]);return z.outputs[0]
 a=detail(scale,(1.5,1.93,.36),-877);d0=detail(scale*5.81,(1.2,1.1,1.06),-1270)
 j=add('MixRGB',-784,-879);j.inputs[0].default_value=.43;L(a,j.inputs[1]);L(d0,j.inputs[2])
 u=add('ValToRGB',-565,-855);L(j.outputs[0],u.inputs[0])
 r=u.color_ramp.elements;r[0].position=scar-.016;r[0].color=(1,1,1,1);r[1].position=scar+.137;r[1].color=(0,0,0,1)
 v0=r.new(scar+.018);v0.color=(.67,.67,.67,1)
 z=add('MixRGB',187,538);L(u.outputs[0],z.inputs[0]);L(bs.inputs[0].links[0].from_socket,z.inputs[1]);z.inputs[2].default_value=(*d,1);L(z.outputs[0],bs.inputs[0])
 b0=add('Bump',301,-533);b0.inputs['Strength'].default_value=.41;b0.inputs['Distance'].default_value=.014;b0.invert=True
 L(u.outputs[0],b0.inputs['Height']);L(bs.inputs['Normal'].links[0].from_socket,b0.inputs['Normal']);L(b0.outputs[0],bs.inputs['Normal'])
 return m
oxide=weathered('接缝积垢',(.126,.146,.154),(.035,.03,.021),1.46,.384)
sill=weathered('锈蚀外廊',(.128,.145,.152),(.295,.252,.176),1.14,.385)
ochre=weathered('检修车旧漆',(.423,.138,.021),(.078,.074,.071),3.07,.419)
worn=weathered('磨砂围护板',(.204,.225,.239),(.044,.041,.03),1.08,.382)
mark=weathered('斑驳舱号',(.426,.433,.417),(.081,.087,.093),2.87,.411)
walk=weathered('磨亮的踏步',(.101,.096,.084),(.29,.285,.253),2.39,.409,.39,.56)
canvas=weathered('隔热布',(.259,.24,.166),(.077,.063,.041),3.2,.413,.85,.01)
def stain(a,y,w,h,z,m):
 # Ragged silhouette embedded in the top film of paint.
 rows=[]
 for i in range(8):
  t=i/7;cx=a+U(-.103,.103)*w;dx=w*(.046+sin(pi*t)*U(.18,.52));v0=y+(t-.5)*h
  rows.append([loc(cx-dx,v0,z-.023),loc(cx+dx,v0,z-.023),loc(cx+dx,v0,z),loc(cx-dx,v0,z)])
 loft(rows,m)
