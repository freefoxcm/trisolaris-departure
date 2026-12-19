# Remove the auxiliary leading rails that project beyond the chamfer at glancing incidence.
for ob in list(hull.objects):
 if '包边分缝' in ob.name:b.data.objects.remove(ob,do_unlink=True)
for nm in ['地坪 / 擦痕与油滴','隔帘 / 收边和扎带','隔帘 / 束起的右缘']:
 b.data.objects.remove(s.objects[nm],do_unlink=True)
# Poured non-slip coating on the removable floor tiles.
deck=material('机库 · 磨亮的树脂地坪',(.084,.101,.115),.26,.34,.12)
nt=M[deck].node_tree;N=nt.nodes;link=nt.links.new;pbr=N['Principled BSDF']
def nd(name,x,y):
 n=N.new('ShaderNode'+name);n.location=(x,y);return n
coord=nd('TexCoord',-1490,-1040).outputs['Object']
def stain(sc,scale,lo,hi,y):
 a=nd('VectorMath',-1260,y);a.operation='MULTIPLY';a.inputs[1].default_value=sc;link(coord,a.inputs[0])
 r=nd('TexNoise',-1050,y);link(a.outputs[0],r.inputs[0]);r.inputs['Scale'].default_value=scale;r.inputs['Detail'].default_value=5.8;r.inputs['Roughness'].default_value=.689
 f=nd('MapRange',-820,y);link(r.outputs[0],f.inputs[0]);f.inputs[1].default_value=lo;f.inputs[2].default_value=hi;return f.outputs[0]
st=stain((1,1.6,1),1.36,.579,.691,-801);track=stain((.171,8,1),4.25,.559,.694,-1251);micro=stain((.281,5.2,1),96,.412,.603,-1662)
def modulate(sock,factor,val,row):
 m=nd('MixRGB',-464,row);link(factor,m.inputs[0]);old=pbr.inputs[sock].links[0].from_socket;link(old,m.inputs[1]);m.inputs[2].default_value=(*val,1);link(m.outputs[0],pbr.inputs[sock])
modulate('Base Color',track,(.144,.157,.167),-1240);modulate('Base Color',st,(.035,.036,.032),-981)
modulate('Roughness',track,(.51,)*3,-1430);modulate('Roughness',st,(.177,)*3,-1215)
bu=nd('Bump',-354,-1700);bu.inputs['Strength'].default_value=.145;bu.inputs['Distance'].default_value=.00063;link(micro,bu.inputs['Height']);link(bu.outputs[0],pbr.inputs['Normal'])
for a in list(work.objects):
 if a.type=='MESH' and '容积' not in a.name:a.location.z+=.078
for a in lights.objects:
 if a.type=='LIGHT':a.location.z+=.078
for i in range(-2,4):
 for j in range(-2,4):
  x=85.1+4.35*i;y=446.95+4.86*j
  box(x,y,30.019,4.342,4.851,.138,deck,.017)
  for k in (-1,1):
   for h in (-1,1):
    px=x+k*2.115;py=y+h*2.359
    line((px,py,30.082),(px,py,30.089),.019,graphite,12)
    line((px,py,30.088),(px,py,30.09),.012,surf,6)
g.end('工位 / 齐平的承压地坪',.003)
Z+=.078
canvas=material('防尘帷幕 · 靛青编织层',(.023,.045,.057),.02,.81,.061)
q=M[canvas].node_tree.nodes['Principled BSDF'];q.inputs['Sheen Weight'].default_value=.27
def sail(u,v):
 # gather the right portion towards a fixed buckle; folds open above and below.
 t=math.exp(-((v-.537)/.19)**2);k=u**2
 xx=-3.91+4.81*u-.88*k*t+.075*sin(v*6)*u
 phi=71*u+2.11*sin(11*u+v)+.8*sin(23*u+v*3)+.74*sin(19*u-v)
 yy=5.809+.101*(1-.61*k*t)*sin(phi)+.03*sin(phi*2+v)+.087*sin(5*u+v*8)+.061*sin(7*v+13*u)
 zz=3.645-3.42*v+.099*v**2*sin(17*u)-.032*sin(12*pi*u)**2+.173*v**3*k
 return at(xx,yy,zz)
sheet('屏风 / 蓝帆布与斜向垂褶',sail,250,110,canvas,.007)
def bandloop(u,v):
 a=tau*u
 return at(-.441+.574*cos(a),5.776+.292*sin(a),1.814+.14*v+.082*cos(a))
sheet('隔帘 / 独立束带',bandloop,100,5,graphite,.01)
block(-.161,5.517,1.91,.128,.037,.171,surf,.011)
block(-.161,5.493,1.91,.081,.017,.116,graphite,.004)
for j in [0,1]:
 cable([(-.153,5.52,1.83),(-.129,5.45,1.61),(-.19,5.47,1.42+j*.066)],.014,teal)
g.end('隔帘 / 压扣',.003)
# Place atmosphere in the deep bay, away from the foreground and away from the exterior vacuum.
mist.location.y=36;mist.location.x=-1.4
for n0 in mist.data.materials[0].node_tree.nodes:
 if n0.type=='MAP_RANGE':n0.inputs[3].default_value=.0024
# Unpainted wear at corners, fine pitting near handles.
for i in range(84):
 x=U(-.742,.75);z=C([.36,.54,.708,.97])
 block(x,-.489,z+U(-.016,.014),U(.003,.054),.004,U(.001,.004),C([surf,graphite,slate]))
def label(name,string,loc,size,k,angle=(pi/2,0,0)):
 data=b.data.curves.new(name,'FONT');data.body=string;data.align_x='CENTER';data.align_y='CENTER';data.size=size;data.extrude=.00041;data.resolution_u=6
 ob=b.data.objects.new(name,data);ships.objects.link(ob);ob.parent=o;ob.location=loc;ob.rotation_euler=angle;data.materials.append(M[k]);return ob
label('抽屉 / 编号','H  07',at(-.542,-.486,.436),.074,sand)
label('边架 / 工位','07',at(-.875,-.15,.77),.14,sand,(pi/2,0,-pi/2))
label('容器 / 液位','0.6 L',at(-.63,.178,1.297),.022,pearl)
for i in range(6):
 block(-.858,-.447,.55+.093*i,.009,.008,.035,surf)
# art-directed practical pool and kick
g.end('工位 / 涂层边缘',.0004)
for ob in lights.objects:
 if '软反射' in ob.name:ob.data.energy=19
 if '通道反光' in ob.name:ob.data.energy=172
area('维修库 / 库门日返光',at(4,4,3.55),at(-.56,-.4,.79),2.6,1.25,571,(.47,.715,1))
area('维修库 / 小车暖反光',at(-1.2,-2.41,.99),at(.4,.11,.64),1.4,.44,7.72,(1,.48,.21))
cams[0].data.dof.aperture_fstop=1.48
for ov in list(s.objects):
 if ov.type=='LIGHT' and 60<ov.location.x<110 and 380<ov.location.y<495 and ov not in list(lights.objects):ov.data.energy*=.29
