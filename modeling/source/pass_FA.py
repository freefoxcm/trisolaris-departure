picks=[10,20,18]
F_FLEET=(8,9,17,18,19,20)
class BridgeFore(Fold):
 def __init__(self,i):
  assert i in F_FLEET
  super().__init__(i)
  self.i=i;self.n=i+1;self.v=F_FLEET.index(i)
  self.freight=i<19
  self.layer=self.bm.verts.layers.deform.verify()
  self.zone=self.o.vertex_groups.new(name='舰首 · 折面前舱').index
  assert self.zone==0
  self.cut()
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  mt=mats[24].copy();mats.append(mt);mt.name='三体舰队 · %02d 舰首%s'%(self.i+1,name)
  nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
  for k in ['Base Color','Roughness','Metallic','Normal']:
   for l in list(q[k].links):nt.links.remove(l)
  q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.295
  co=new('ShaderNodeTexCoord');scale=new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.83,.365,2.53)
  ln(co.outputs['Object'],scale.inputs[0]);noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.94;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.62
  ln(scale.outputs[0],noise.inputs[0])
  ramp=new('ShaderNodeValToRGB');ln(noise.outputs[0],ramp.inputs[0])
  for e,m,f in zip(ramp.color_ramp.elements,[.91,1.035],[.241,.74]):e.position=f;e.color=(*(z*m for z in c),1)
  ln(ramp.outputs[0],q['Base Color'])
  remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.26;remap.inputs[2].default_value=.73;remap.inputs[3].default_value=rough-.031;remap.inputs[4].default_value=rough+.047
  ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
  bevel=new('ShaderNodeBevel');bevel.samples=4;bevel.inputs['Radius'].default_value=.095*S;ln(bevel.outputs[0],q['Normal'])
  for n,x,y in [(co,-1440,910),(scale,-1220,910),(noise,-987,910),(ramp,-711,1050),(remap,-680,774),(bevel,-420,562)]:n.location=(x,y)
  return len(mats)-1

 def cut(self):
  bm=self.bm;inv=self.ax.inverted()
  for u in bm.verts:u.tag=False
  removed=[]
  for u in bm.verts:
   if u.tag:continue
   stack=[u];vv=[]
   while stack:
    v=stack.pop()
    if v.tag:continue
    v.tag=True;vv.append(v)
    stack.extend(e.other_vert(v) for e in v.link_edges)
   co=[inv@v.co for v in vv]
   start=min(p.y for p in co);stop=max(p.y for p in co)
   side=min(abs(p.x) for p in co);extent=max(abs(p.x) for p in co)
   z=max(abs(p.z) for p in co)
   if self.freight:
    endcap=start>64.3 and extent<41
    shell=(len(vv) in (288,40) and start>25 and stop>94)
    strakes=(len(vv)==32 and start>48 and stop>91 and side>10)
    straps=(start>51.7 and stop<76 and len(vv)==16 and side>23 and z<=10.1)
    louvers=(start>48 and stop<76 and side>15.91 and len(vv)==16 and z>17.5 and extent<32.2)
    if endcap or shell or strakes or straps or louvers:
     removed.extend(vv);continue
    if stop>63 and start>16 and z>18 and extent<=17.01:
     for v,p in zip(vv,co):
      if p.y>62:
       p.z=min(p.z,24.3-.307*(p.y-62))
       v.co=self.ax@p
   else:
    if len(vv)==192 and stop>77:
     for v,p in zip(vv,co):
      if p.y>32:
       p.y=32+(p.y-32)*.54
       v.co=self.ax@p
  if removed:bmesh.ops.delete(bm,geom=removed,context='VERTS')
  print('BOW',self.n,len(removed),flush=True)
 def design(self):
  v=self.v
  if self.freight:
   self.tip=tip=[109.31,110.51,107.64,108.33][v]
   self.B=B=[20.4,23.6,24.61,19.12][v]
   self.A=A=[62.,63.5,64.,62.81][v]
   self.end=end=[11.86,12.2,13.06,12.53][v]
   self.start=mark=[77.,80.3,74.3,78.5][v]
   self.h=20.13
   self.courses=[(34,22,11),(45,30.61,14.19),(54,38.24,17.18),(A,39.62,self.h),(A+4,39.42,self.h),(91,32.8,16.96),(tip-3.3,B+3.3,end+1.9),(tip-1.17,B+1.34,end+.82),(tip,B,end)]
  else:
   self.tip=tip=79.2 if v==4 else 77.46
   self.B=B=9.95 if v==4 else 12.22
   self.A=A=40.61
   self.h=11.82
   self.end=end=5.73 if v==4 else 6.41
   self.start=mark=55.4 if v==4 else 59.51
   self.courses=[(16.52,13.51,7.3),(28,18.92,10.28),(A,20.73,self.h),(49.71,20.21,11.18),(66.45,16.38,8.26),(tip-2.6,B+2.22,end+1.07),(tip-.86,B+.88,end+.61),(tip,B,end)]
  self.cross=[(0,1),(.489,1),(.516,.989),(.811,.806),(.956,.512),(.987,.393),(1,.226),(.991,.177),(.921,.136),(.921,-.129),(.992,-.184),(1,-.228),(.942,-.558),(.706,-.845),(.456,-.965),(0,-.965)]
 def at(self,y):
  a,c=next(((a,c) for a,c in zip(self.courses,self.courses[1:]) if y<=c[0]),self.courses[-2:])
  f=(y-a[0])/(c[0]-a[0])
  return (a[1]+(c[1]-a[1])*f,a[2]+(c[2]-a[2])*f)
 def rings(self):
  tip=self.tip;start=self.start
  rowends=[start,start+(5.14 if self.freight else 3.24),start+(6.73 if self.freight else 4.28)]
  ends=sorted([t[0] for t in self.courses]+rowends)
  rows=[]
  for y in ends:
   w,z=self.at(y)
   p=[(x*w,y,h*z) for x,h in self.cross]
   rows.append(p+[(-x,t,h) for x,t,h in p[-2:0:-1]])
  deck=self.titan if self.freight else self.porcelain
  shoulder=self.lip if self.freight else self.porcelain
  last=None
  for j,row in enumerate(rows):
   now=[self.vertex(q) for q in row]
   if not j:self.face(now[::-1],25)
   else:
    y=(ends[j-1]+ends[j])/2
    m=[deck,self.lip,shoulder,deck,self.titan,self.lip,9,25,34,25,9,self.titan,8,25,9]
    if start<y<rowends[-1]:
     m=[self.ox if y<rowends[1] else self.porcelain if self.freight else self.titan]*6+m[6:11]+[self.ox if y<rowends[1] else self.porcelain]*2+m[13:]
    if y>tip-1.12:m=[self.lip]*7+m[7:11]+[self.lip]*4
    for k,mat in enumerate(m+m[::-1]):
     u=(k+1)%len(row)
     self.face((last[k],last[u],now[u],now[k]),mat)
   last=now
  self.face(last,25)
 def visor(self):
  P=self.panel;w=self.B;h=self.end;tip=self.tip
  def face(x,v,z):return (x,tip+z,-v)
  P(0,0,-.29,w*.885,h*.704,.574,9,2.41,.126,25,axis=face)
  P(0,0,.232,w*.836,h*.646,.227,34,2.13,.064,25,axis=face)
  if self.freight:
   for d in (-1,1):
    P(w*.402*d,0,.418,w*.391,h*.59,.322,self.titan,1.39,.081,9,axis=face)
    P(w*.41*d,0,.719,w*.306,h*.43,.176,self.lip,1.,.058,25,axis=face)
    for u in [-1,1]:
     P(w*.641*d,u*h*.343,.858,.734,.238,.127,14,.119,.037,9,axis=face)
  else:
   P(0,0,.373,w*.788,h*.547,.217,27,1.83,.064,9,axis=face)
   for d in (-1,1):
    P(w*.54*d,.18,.524,w*.151,.227,.109,28,.196,.028,axis=face)
  for d in (-1,1):
   y0=self.A+1.26
   y1=tip-2.89
   for j in range(11 if self.freight else 8):
    t=y0+(y1-y0)*j/(11 if self.freight else 8)
    width=1.97 if self.freight else 1.49
    h0=.298 if self.freight else .211
    self.spine([(y,d*(self.at(y)[0]*.921+.071),.19,.154,h0) for y in (t,t+width)],28 if (j+self.v)%4 else 3,.55)
 def detail(self):
  P=self.panel
  y1=self.A+4 if self.freight else 49.71
  y2=self.start-.66
  def axis(x,y,z):return (x,y,self.at(y)[1]+z)
  wx=14.81 if self.freight else 7.3
  P(0,(y1+y2)/2,-.27,wx,(y2-y1)*.49,.408,25,1.09,.068,9,axis=axis)
  P(0,(y1+y2)/2,.108,wx-.38,(y2-y1)*.49-.28,.207,self.lip if self.freight else self.titan,.946,.06,9,axis=axis)
  for d in (-1,1):
   def slope(x,y,z):
    w,h=self.at(y)
    return (x,y,h*.989-(abs(x)/w-.516)*h*.183/.295+z)
   p=self.start+7.52 if self.freight else self.start+4.72
   q=90.16 if self.freight else 66.03
   if q-p>1.7:
    w=self.at(q)[0]
    P(w*.678*d,(p+q)*.5,-.154,w*.102,(q-p)*.46,.288,9,.47,.071,25,axis=slope)
    P(w*.678*d,(p+q)*.5,.101,w*.089,(q-p)*.46-.198,.146,self.titan,.33,.042,9,axis=slope)
 def build(self):
  self.design();self.rings();self.visor();self.detail();self.finish()
for fi in F_FLEET:BridgeFore(fi).build()
s['修订说明']='三体舰队 · 补给舰与预警舰舰首重构，保留货舱与环形结构。'
# end FA
