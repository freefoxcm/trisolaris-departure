selection=["escort","cargo","watch"]
def finish_skin(i,slot,amount):
 ob=vessels[i];mt=ob.data.materials[slot].copy();ob.data.materials[slot]=mt
 mt.name='三体舰队 · 检修蒙皮 %02d.%02d'%(i+1,slot)
 nt=mt.node_tree;nd=nt.nodes;ln=nt.links.new;q=bs(mt)
 def new(kind,x,y):
  n=nd.new('ShaderNode'+kind);n.location=(x,y);return n
 def mathnode(op,a,c,x,y):
  n=new('Math',x,y);n.operation=op;ln(a,n.inputs[0])
  if type(c) in (float,int):n.inputs[1].default_value=c
  else:ln(c,n.inputs[1])
  return n.outputs[0]
 tex=new('TexCoord',-2030,-1590)
 inv=axes(i).inverted()
 xyz=new('CombineXYZ',-1530,-1630)
 for axis in (0,1,2):
  dot=new('VectorMath',-1830,-1370-220*axis);dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=inv[axis][:3];ln(tex.outputs['Object'],dot.inputs[0]);ln(dot.outputs['Value'],xyz.inputs[axis])
 # Project local X and Y along the keel. No oblique cuts from the third axis.
 coord=new('VectorMath',-1300,-1650);coord.operation='MULTIPLY'
 coord.inputs[1].default_value=(.183,.083+i*.00082,0);ln(xyz.outputs[0],coord.inputs[0])
 shift=new('VectorMath',-1090,-1530);shift.operation='ADD';shift.inputs[1].default_value=(.47,.31,.5);ln(coord.outputs[0],shift.inputs[0])
 uv=shift.outputs[0]
 def voronoi(x,y,ft):
  n=new('TexVoronoi',x,y);n.voronoi_dimensions='2D';n.feature=ft;n.inputs['Scale'].default_value=1.;n.inputs['Randomness'].default_value=0;ln(uv,n.inputs[0]);return n
 edge=voronoi(-845,-1420,'DISTANCE_TO_EDGE');tile=voronoi(-825,-1710,'F1')
 ramp=new('MapRange',-572,-1440);ramp.inputs[1].default_value=.001;ramp.inputs[2].default_value=.013
 ramp.inputs[3].default_value=.54;ramp.inputs[4].default_value=1;ln(edge.outputs[0],ramp.inputs[0])
 patina=new('TexNoise',-796,-2030);patina.inputs['Scale'].default_value=1.64;patina.inputs['Roughness'].default_value=.61;patina.inputs['Detail'].default_value=5
 ln(xyz.outputs[0],patina.inputs[0])
 tone=mathnode('MULTIPLY',tile.outputs['Color'],.32,-564,-1730)
 v=mathnode('MULTIPLY',patina.outputs[0],.56,-560,-2030)
 v=mathnode('ADD',tone,v,-358,-1780)
 factor=mathnode('ADD',v,.58,-155,-1780)
 mult=new('MixRGB',85,-1480);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=amount
 base=q['Base Color']
 if base.is_linked:ln(base.links[0].from_socket,mult.inputs[1])
 else:mult.inputs[1].default_value=base.default_value
 ln(mathnode('MULTIPLY',factor,ramp.outputs[0],-155,-1490),mult.inputs[2]);ln(mult.outputs[0],base)
 rough=q['Roughness']
 if rough.is_linked:
  diff=mathnode('SUBTRACT',v,.4,-150,-2030)
  ln(mathnode('ADD',rough.links[0].from_socket,mathnode('MULTIPLY',diff,.54,22,-2025),241,-1930),rough)
 bevel=new('Bevel',-365,-2250);bevel.samples=4;bevel.inputs['Radius'].default_value=.154*S
 normal=q['Normal']
 if normal.is_linked:ln(normal.links[0].from_socket,bevel.inputs['Normal'])
 ln(bevel.outputs[0],normal)
def update_skin():
 for i in [1,2,3,4,5,6,7,10,11,12,13,14,15,16]:
  for slot in [0,8,9,13,24,25,30]:finish_skin(i,slot,.84)
  coat_ship(i,1,(.077,.097,.114),.47,.317,.451)
  mat=vessels[i].data.materials[10]
  assert mat not in list(mother.data.materials)
  q=bs(mat)
  if q['Emission Strength'].is_linked:
   mult=q['Emission Strength'].links[0].from_node
   mult.inputs[1].default_value*=.73
update_skin()
def collars():
 for i in (1,2,3,4,10,11,12,13):
  p=Yard(i);B=p.spine;P=p.panel;T=p.strut
  for d in (-1,1):
   for j,(y,r,z) in enumerate([(-112,6.61,1),(-103,7.68,.79),(-92,8.42,.46)]):
    x=d*(24-(y+114)*.031)
    # Visible collars are continuous truncated cylinders surrounding the outer shroud.
    def sleeve(profile,m):
     rows=[]
     for yy,rr in profile:rows.append([(x+rr*cos(tau*k/48),yy,z-rr*sin(tau*k/48)) for k in range(48)])
     p.shell(rows,m)
    sleeve([(y-.86,r-.41),(y-.69,r+.17),(y+.63,r+.17),(y+.89,r-.31)],9)
    sleeve([(y-.45,r+.14),(y-.38,r+.31),(y+.27,r+.31),(y+.32,r+.14)],3 if j==1 else 20)
   for angle in [.31,.99,1.57,2.08,-.56,-1.13]:
    def pos(y,r):return (d*(24-(y+114)*.031+r*cos(angle)),y,1-(y+114)*.024+r*sin(angle))
    T(pos(-111.5,6.48),pos(-103.71,7.59),.226,21)
    T(pos(-102.38,7.53),pos(-92.33,8.38),.227,24)
   B([(-38,d*32.83,1,1.21,3.8),(-27,d*32.84,.4,1.34,4.08),(6,d*26.12,.3,1.21,3.42),(25,d*22.13,.38,.87,2.34),(58,d*14.99,.31,.71,1.26)],9,.63,24)
   for y in (-21,-7,10,28,47):
    x=d*(32.83-(y+26)*.211)
    B([(u,x-d*(u-y)*.21,.61,1.49,h) for u,h in [(y-1.6,2.69),(y-1.17,3.33),(y+.88,3.33),(y+1.4,2.66)]],24,.53,21)
  p.finish()
collars()

def joints():
 for i in (5,6,7,14,15,16):
  p=Yard(i);B=p.spine;P=p.panel;T=p.strut
  for d in (-1,1):
   def line(t,u,v):
    return (d*(14-(t-3)*.153+u),t,10.47-(t-3)*.078+v)
   for a,b1 in [(4,18.7),(19.2,32)]:
    B([(t,*line(t,0,0)[::2],3.34-(t-4)*.044,.6) for t in [a,a+.54,b1-.47,b1]],25,.62,21)
    B([(t,*line(t,0,.58)[::2],2.54-(t-4)*.047,.26) for t in [a+1,b1-1]],41,.52)
    for u in [-1,1]:
     T(line(a+.74,u*1.03,.87),line(b1-.73,u*.75,.87),.159,19 if a==4 else 3)
    for t in (a+1.36,b1-1.36):
     T(line(t,-2.31,.83),line(t,2.31,.83),.287,24)
   x=d*20
   B([(-49,d*16,7,2,1.44),(-39,d*15,9,5.9,2.15),(-31,d*14.7,9.7,5.1,2.44),(-19,d*12,9.37,2.14,1.21)],24,.61,8)
   for j in range(3):
    y=-37+2.1*j
    P(d*15,y,11.67+j*.11,3.63,.604,.65,21 if j else 3,.33,.13)
   B([(-11,d*19,8.42,2.68,1.44),(-6,d*18,8.7,2.94,2.68),(6,d*15.3,8,2.48,2.07),(14,d*13.42,7.8,2.1,1.81)],9,.56,0)
   P(d*17.92,-5.37,11.31,1.42,2.54,.46,24,.51,.129)
   P(d*17.92,-5.37,11.72,.76,1.86,.21,34,.36,.06)
  p.finish()
joints()
def lookouts():
 for i in (19,20):
  p=Yard(i);P=p.panel;B=p.spine;T=p.strut
  coat_ship(i,8,(.112,.139,.165),.56,.566,.427)
  def arc(a,b,r,w,z,h,slot,bev=.24):
   # Closed radial cross-sections, bevelled on the inner and outer edges.
   n=max(4,math.ceil((b-a)*44))
   k=min(bev,w*.66,h*.61)
   rows=[]
   for j in range(n+1):
    t=a+(b-a)*j/n
    rows.append([((r+u)*cos(t),(r+u)*sin(t),z+v) for u,v in [(w,h-k),(w,-h+k),(w-k,-h),(-w+k,-h),(-w,-h+k),(-w,h-k),(-w+k,h),(w-k,h)]])
   p.shell(rows,slot)
  for j in range(8):
   a=(j-.5)*pi/4;b=a+pi/4
   arc(a+.005,b-.005,46,6.45,30.73,1.43,24 if j%3 else 0,.72)
   arc(a+.007,b-.007,46,6.28,23.41,1.07,25,.4)
   arc(a+.012,b-.012,52.05,.44,26.8,2.14,34)
   arc(a+.014,b-.014,52.48,.26,27.33,.31,21,.115)
   arc(a+.024,b-.024,40.24,.85,29.02,2.03,3,.37)
   arc(a+.033,b-.033,45.92,3.2,32.24,.37,9)
   for k in range(3 if j%2 else 2):
    dt=(b-a-.102)/(3 if j%2 else 2);u=a+.05+k*dt
    arc(u,u+dt-.013,45.93,2.88,32.68,.42,30 if j in (1,4) and i==19 else 13 if j%2 else 0,.21)
   arc(a+.054,a+.124,46,5.8,32.99,.47,32 if (j+i)%3 else 3)
   arc(a+.135,a+.157,46,5.8,32.99,.47,17)
   for k in (0,1):
    at=b-.082-k*.045
    arc(at,at+.03,52.53,.22,26.1,.48,6 if j%3 else 28,.11)
  for j in (1,3,5,7):
   t=j*pi/4
   def local(u,v,d):return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),d)
   P(30,0,23,12,3.1,4.5,9,1.31,.44,24,axis=local)
   P(30,0,27.34,11.72,2.66,1.21,0,1.28,.36,13,axis=local)
   P(30,0,28.41,7.42,1.15,.64,41,.47,.2,axis=local)
   for dx in [24.1,35.9]:P(dx,0,28.41,.7,2.7,1.28,21,.24,.18,axis=local)
   for side in (-1,1):T(local(20,side*2.77,29),local(40,side*2.77,29),.39,3,14)
  for j in range(6):
   a=j*tau/6
   arc(a+.017,a+tau/6-.017,18.47,1.68,34.44,1.04,24,.49)
   arc(a+.011,a+tau/6-.012,22.1,1.08,30.01,.64,21,.32)
   arc(a+.06,a+.78,13.2,.44,39.87,.37,9)
  for d in [-1,1]:
   B([(-71,d*9,4,2,1),(-48,d*13,6,7,4),(-27,d*14,7,7.3,4),(0,d*13,6,5,3),(49,d*7,4,3,1.66)],24,.58,8)
   B([(-40,d*13,6,3,2),(-31,d*12,9,4.2,4.31),(-17,d*11,18,5,6),(8,d*11,17,5,6),(26,d*9,7,2.9,2.4)],25,.62)
  p.finish()
lookouts()

def transport():
 for i in (8,9,17,18):
  p=Yard(i);P=p.panel;T=p.strut;B=p.spine
  for slot in [8,13,18,24]:finish_skin(i,slot,.52)
  for d in [-1,1]:
   t=-80
   for j,span in enumerate([(46,27,39,25),(32,55,24,26),(60,33,44),(35,32,40,30)][[8,9,17,18].index(i)]):
    end=t+span-3;cx=d*32;mid=(end+t)/2
    if (j+i+(d==1))%3!=0:
     for edge in [t+5.92,end-5.23]:
      P(cx,edge,13.42,3.67,1.72,2.26,9,.51,.3,20)
      P(cx,edge,15.53,2.47,.87,.48,14 if (j+i)%2 else 32,.28,.12)
     for x in [cx-1.7,cx+1.7]:T((x,t+6,15.2),(x,end-5,15.2),.37,21,16)
     for y in [mid-2.52,mid+.63]:
      P(cx,y,13.49,3.72,1.33,1.05,24,.41,.21)
     # Offset upper locking pads, separate the different tank lengths.
     for h in (1,-1):
      P(d*46.29,mid+h*4.6,1.14,.79,1.29,1.67,14 if j==1 else 24,.35,.19,9)
    else:
     P(d*44.14,mid,8.24,.91,span*.421,2.84,25,.48,.25,8)
     P(d*45.03,mid,8.64,.27,span*.334,1.73,14 if i in (8,18) else 32,.22,.13)
     for y in (t+4.36,end-4.36):P(d*45.12,y,8.42,.53,.68,2.61,20,.33,.15)
    t=end+3
   B([(-106,d*26,9,4,1.7),(-96,d*26.4,11,6,2.5),(-86,d*27,11,5,2.65),(-74,d*28,10,2,1.62)],24,.6,8)
   for y in [-98,-95,-92,-89]:P(d*26,y,13.41,3.97,.79,.73,9,.43,.16)
  p.finish()
transport()
objects['Escort inspection'].data.lens=39
objects['Strike inspection'].data.lens=35
# end CP
