selection=["wide","escort","cargo"]
def campaign(i):
 # Hull-space livery. Each ship has one shared paint mask for selected metal finishes.
 g=b.data.node_groups.new('三体舰队 · 干船坞涂装 %02d'%(i+1),'ShaderNodeTree')
 g.interface.new_socket(name='Color',in_out='OUTPUT',socket_type='NodeSocketColor')
 g.interface.new_socket(name='Mask',in_out='OUTPUT',socket_type='NodeSocketFloat')
 def new(kind,x,y):
  n=g.nodes.new(kind);n.location=x,y;return n
 wire=g.links.new
 uv=new('ShaderNodeTexCoord',-1500,180).outputs['Object']
 ax=axes(i).inverted()
 x=new('ShaderNodeVectorMath',-1280,550);x.operation='DOT_PRODUCT';x.inputs[1].default_value=ax[0][:3];wire(uv,x.inputs[0])
 y=new('ShaderNodeVectorMath',-1280,250);y.operation='DOT_PRODUCT';y.inputs[1].default_value=ax[1][:3];wire(uv,y.inputs[0])
 def op(kind,a,c,h,v):
  q=new('ShaderNodeMath',h,v);q.operation=kind;wire(a,q.inputs[0])
  if type(c) in (float,int):q.inputs[1].default_value=c
  else:wire(c,q.inputs[1])
  return q.outputs[0]
 n=new('ShaderNodeTexNoise',-1270,-30);n.inputs['Scale'].default_value=3.43;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.656;wire(uv,n.inputs[0])
 err=op('MULTIPLY',n.outputs[0],.41,-1000,-70)
 strike=i in (5,6,7,14,15,16);truck=i in (8,9,17,18);ring=i>=19
 rake=-.46 if strike else .069 if truck else .03 if ring else .16
 dist=op('ABSOLUTE',x.outputs['Value'],0,-1050,550)
 abscissa=op('ADD',y.outputs['Value'],op('MULTIPLY',dist,rake,-840,540),-648,346)
 f=op('ADD',abscissa,err,-446,287)
 m=new('ShaderNodeMapRange',-249,285);m.inputs[1].default_value=-145;m.inputs[2].default_value=125;wire(f,m.inputs[0])
 base=(.065,.072,.081,0);milk=(.435,.415,.373,.94);slate=(.207,.226,.245,.87);red=(.298,.033,.018,.987);rust=(.213,.023,.014,.96)
 if strike:
  center=17+(i%3)*3
  bands=[(-66,slate),(-50,base),(-29,milk),(-23,base),(center-15,slate),(center-5,milk),(center,red),(center+6.9,milk),(center+9,rust),(center+12.31,milk),(center+24,base),(51,slate)]
 elif truck:
  bands=[(-113,slate),(-110,milk),(-102,red),(-99,milk),(-94,base),(-81,slate),(-78,base),(40,slate),(55,milk),(64,rust),(70,milk),(72,red),(78,milk),(89,slate),(98,base)]
 elif ring:
  bands=[(-81,slate),(-64,milk),(-58,red),(-50,slate),(-42,base),(-22,slate),(-17,base),(22,milk),(28,red),(32,milk),(48,base),(59,slate)]
 else:
  center=58+(i%3)*2.27
  bands=[(-123,slate),(-117,milk),(-111.52,red),(-106,milk),(-103,rust),(-100.52,milk),(-91,slate),(-86,base),(-36,slate),(-29,base),(21,milk),(29,slate),(35,milk),(center,red),(center+10.37,milk),(center+14.05,rust),(center+20.39,milk),(92,slate)]
 ramp=new('ShaderNodeValToRGB',-22,356);ramp.color_ramp.interpolation='CONSTANT'
 elements=ramp.color_ramp.elements;elements.remove(elements[-1]);elements[0].color=base
 for yy,co in bands:elements.new((yy+145)/270).color=co
 wire(m.outputs[0],ramp.inputs[0])
 wear=new('ShaderNodeMapRange',-27,-91);wire(n.outputs[0],wear.inputs[0])
 wear.inputs[1].default_value=.249;wear.inputs[2].default_value=.389;wear.inputs[3].default_value=.43;wear.inputs[4].default_value=1
 paint=new('ShaderNodeMixRGB',290,311);paint.blend_type='MULTIPLY';paint.inputs[0].default_value=.219
 wire(ramp.outputs[0],paint.inputs[1]);wire(n.outputs[0],paint.inputs[2]);out=new('NodeGroupOutput',550,260)
 wire(paint.outputs[0],out.inputs[0]);wire(op('MULTIPLY',ramp.outputs[1],wear.outputs[0],299,14),out.inputs[1])
 for idx in [0,8,13,24,25,30]:
  ob=vessels[i];mat=ob.data.materials[idx].copy();ob.data.materials[idx]=mat;nt=mat.node_tree;ln=nt.links.new
  q=bs(mat)
  group=nt.nodes.new('ShaderNodeGroup');group.node_tree=g;group.location=(-403,835)
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-137,927)
  base=q['Base Color']
  if base.is_linked:ln(base.links[0].from_socket,mix.inputs[1])
  else:mix.inputs[1].default_value=base.default_value
  ln(group.outputs[1],mix.inputs[0]);ln(group.outputs[0],mix.inputs[2]);ln(mix.outputs[0],base)
  met=nt.nodes.new('ShaderNodeMapRange');met.location=(-142,679)
  met.inputs[3].default_value=q['Metallic'].default_value;met.inputs[4].default_value=.294
  ln(group.outputs[1],met.inputs[0]);ln(met.outputs[0],q['Metallic'])
for ci in range(1,21):campaign(ci)
def serial(p,n,x0,y0,h,plane,idx):
 for j,ch in enumerate('%02d'%n):
  for c in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(ch)]:
   u,v,w,d=dict(a=(.21,.37,.38,.085),b=(.41,.19,.088,.31),c=(.41,-.19,.088,.31),d=(.21,-.37,.38,.085),e=(.01,-.19,.088,.31),f=(.01,.19,.088,.31),g=(.21,0,.38,.08))[c]
   if ch=='1':u=.21
   p.panel(x0+(u+j*.63-.526)*h,y0+v*h,0,w*h*.5,d*h*.5,.031,idx,.028,.009,axis=plane)
def polish_fleet():
 for i in (1,2,3,4,10,11,12,13):
  p=Fold(i);P=p.panel;B=p.spine;T=p.strut
  y0=-124.6-(i%3)*1.55
  # Recess the former deck intersection beneath one shaped hatch and a gasket.
  outline=[(-9.77,-109.21),(-6.66,-114.21),(6.66,-114.21),(9.77,-109.21),(9.77,-91.15),(14.76,-85.68),(14.76,-75.53),(9.71,-69.56),(-9.71,-69.56),(-14.76,-75.53),(-14.76,-85.68),(-9.77,-91.15)]
  p.lid(outline,lambda x,y:11.14,2.81,25,9,.24)
  P(0,-91.77,13.86,8.76,19.48,.46,41,2.44,.14)
  P(0,-92,14.24,8.12,18.82,.56,30,2.06,.136,19)
  P(0,-91.28,14.73,6.47,1.05,.194,32,.33,.052)
  P(0,-94.51,14.73,6.47,.442,.183,33,.28,.05)
  serial(p,i+1,0,-101,9.86,lambda u,v,h:(u,v,h+14.807),9)
  for sg in (-1,1):
   P(sg*5.92,-82.13,14.79,.57,4,.167,34,.29,.044)
   for yy in [-109,-96,-89,-76]:P(sg*7.12,yy,14.76,.28,.59,.29,21,.13,.072)
   # Brow and lower baffle break the full-height rectangular silhouette.
   for sign in [-1,1]:
    zz=sign*6.86+.29
    B([(y0-1.05,sg*16.41,zz,10.43,1.34),(y0-.65,sg*16.41,zz,11.87,1.74),(y0+1.57,sg*16.39,zz,12.62,1.91),(y0+3.65,sg*16.12,zz,10.39,1.45)],25,.65,21)
    B([(y0-1.39,sg*16.32,zz,7.3,.53),(y0-1.02,sg*16.32,zz,7.61,.69)],9,.6)
    for x1 in [11,13.45,15.9,18.36,20.81]:
     B([(t,sg*x1,zz,.65,.17) for t in (y0-1.46,y0-1.26)],21 if sign<0 else 3,.43)
   for x in (5.33,27.91):
    B([(y0-1.25,sg*x,.37,1.46,4.42),(y0+.3,sg*x,.37,1.73,6.48),(y0+4,sg*x,.37,1.84,5.33)],24,.52,8)
   # Two articulated plates around the shoulder seam.
   P(sg*26,-48.18,11.89,4.54,1.43,.42,9,.51,.113)
   for rr in range(3):P(sg*(23.05+rr*2.8),-48.18,12.24,1.03,.83,.49,21 if rr!=1 else 3,.248,.137)
   # Weathered guide marks and service doors on the ceramic prow.
   def nose(u,t,h):
    top=8.85-(t-39)*.0785
    return (u,t,top+.84-abs(u)*.089+h)
   for t in (48.51,56.87):
    P(sg*7.12,t,-.69,2.17,3.8,1.11,25,.53,.134,21,axis=nose)
    P(sg*7.12,t,.34,1.81,3.29,.36,30,.38,.11,8,axis=nose)
    P(sg*7.12,t-1.92,.681,1.16,.41,.157,9,.127,.04,axis=nose)
    for k in (1,-1):P(sg*7.12+k*1.31,t+2.16,.67,.148,.43,.21,19,.101,.05,axis=nose)
   P(sg*2.36,51.66,-.121,.33,8.32,.31,9,.22,.071,axis=nose)
   for t in (46,50,54):P(sg*2.36,t,.112,.3,.72,.14,14,.134,.031,axis=nose)
   # Lower edge wear on the dockside service plate
   for j in range(7):
    yy=-101.2+j*1.48
    P(sg*(37.56+(0,1.46,-.1,1.18)[(i-1)%4]),yy,-2.91,.17,.46,.69,19 if j%3 else 14,.097,.052)
  p.finish()
 for i in (8,9,17,18):
  p=Fold(i);B=p.spine;P=p.panel
  for d in [-1,1]:
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-115,34,0,5.94,10),(-108,36.41,0,6.81,13.39),(-95,38.72,0,7.96,16.91),(-84,38.74,0,7.88,16.93),(-75,37.54,0,6.78,12.66)]],24,.62,25)
   P(d*46.21,-89.31,-8.83,1.18,8.86,17.66,25,1,.37,9)
   P(d*47.21,-89.31,-7.59,.43,7.57,15.18,41,.38,.118)
   for k in range(6):
    P(d*47.68,-89.33,-6.84+2.34*k,.44,6.32,1.12,21 if k!=4 else 3,.37,.17,8)
   for z in (-9.4,9.4):
    P(d*46.9,-90,z-.64,.63,7.88,1.28,20,.38,.124)
    P(d*47.5,-91,z-.44,.161,3.88,.88,14,.12,.053)
  p.finish()
polish_fleet()

s['美术说明']='三体舰队 · 护卫舰整体折面尾段，补给舰贯通式货舱梁。四类僚舰采用分舰种的陶瓷白、氧化红及深灰钛涂装。'
# end CU
