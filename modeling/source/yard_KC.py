import bpy as b, math, os, random, time
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians,tau
s=b.context.scene
objects=b.data.objects
mats=b.data.materials
mother=objects['Mothership']
fleet=mother.parent
S=5000.
assert s['舰队名称']=='三体舰队'
def bs(mt):
 return (mats[mt] if isinstance(mt,str) else mt).node_tree.nodes['Principled BSDF'].inputs
def sun(index,loc,power,color,angle):
 obj=sorted([o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'],key=lambda o:o.name)[index]
 obj.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
 obj.data.energy=power;obj.data.color=color;obj.data.angle=radians(angle)
def light(label,xyz,power,color,radius):
 l=b.data.lights.new(label,'POINT');l.color=color;l.energy=power*S*S;l.shadow_soft_size=radius*S
 ob=objects.new(label,l);s.collection.objects.link(ob);ob.parent=fleet;ob.location=xyz
 return ob
def standard():
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.cycles.samples=32;s.camera=objects['Dolly'];s.frame_set(820);s.render.filepath='//Trisolaris_frames/'
def stepsave(tag):
 standard()
 s['修订']=tag+' · 三体舰队 · 启航'
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Keel-'+tag+'.blend'),copy=True)
import bmesh
class Panels:
 def __init__(self,o=mother,zone='06'):
  self.o=o;self.bm=bmesh.new();self.bm.from_mesh(o.data)
  self.layer=self.bm.verts.layers.deform.active
  self.zone=next((g.index for g in o.vertex_groups if g.name.startswith(zone)),None)
 def vertex(self,xyz):
  v=self.bm.verts.new(xyz)
  if self.zone!=None and self.layer is not None:v[self.layer][self.zone]=1.
  return v
 def face(self,points,mat):
  f=self.bm.faces.new(points);f.material_index=mat
 def shell(self,rows,mat,edge=None):
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for i in range(len(vs)):
     self.face((last[i-1],last[i],vs[i],vs[i-1]),edge if edge!=None and k in (1,len(rows)-1) else mat)
   else:self.face(vs[::-1],mat)
   last=vs
  self.face(last,mat)
 def panel(self,x,y,z,wx,wy,h,mat,c=.55,bev=.106,edge=None,axis=None):
  # Half extents in the XY plane, lower height at z.
  cham=min(wx*.68,wy*.68,c);r=min(bev,h*.35,cham*.5)
  rows=[]
  for lift,cut in [(0,r),(r,0),(h-r,0),(h,r)]:
   X,Y,k=wx-cut,wy-cut,cham-.48*cut
   row=[(x+u,y+v,z+lift) for u,v in [(X,-Y+k),(X,Y-k),(X-k,Y),(-X+k,Y),(-X,Y-k),(-X,-Y+k),(-X+k,-Y),(X-k,-Y)]]
   rows.append([axis(*p) for p in row] if axis else row)
  self.shell(rows,mat,edge)
 def strut(self,start,end,r,mat,n=8):
  u=Vector(start);v=Vector(end);d=(v-u).normalized();a=d.orthogonal().normalized();e=d.cross(a)
  self.shell([[p+r*(cos(tau*j/n)*a+sin(tau*j/n)*e) for j in range(n)] for p in (u,v)],mat)
 def finish(self):
  self.bm.normal_update();self.bm.to_mesh(self.o.data);self.bm.free();self.o.data.update()
def cap_material(mat,name,c,m,rough):
 x=mat.copy();x.name=name;tree=x.node_tree;q=bs(x)
 for k in ('Base Color','Metallic','Roughness','Normal'):
  for wire in list(q[k].links):tree.links.remove(wire)
 q['Base Color'].default_value=(*c,1);q['Metallic'].default_value=m;q['Roughness'].default_value=rough
 mother.data.materials.append(x)
 return len(mother.data.materials)-1
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX'
 devices=p.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 if any(d.type=='OPTIX' for d in devices):s.cycles.device='GPU'
except Exception as error:print(str(error))
s.render.use_persistent_data=True
from mathutils import Matrix
import json

vessels=[mother]+[min((ob for ob in s.objects if ob.type=='MESH' and ob.parent==fleet),key=lambda ob:(ob.location-Vector(row)).length) for row in [[347,7,420],[885,-159,279],[728,878,162],[742,847,-689],[145,1405,-258],[-370,2400,-791],[510,751,-166],[209,-358,228],[320,-340,-256],[-347,7,420],[-885,-159,279],[-728,878,162],[-742,847,-689],[-145,1405,-258],[-650,2400,-791],[-225,1095,277],[-209,-358,228],[-320,-340,-256],[0,1140,382],[0,486,-508]]]
assert len(set(vessels))==21

class KC_Optics(Panels):
 def add(self,outer,number,k):
  self.zone=self.o.vertex_groups[-1].index
  side=k%2==0
  channel=self.glass+1+k
  # Local XY follows the deck. On the flanks X points along the ship.
  sign=1 if k in (0,1) else -1
  if side:
   root=27.72
   X,Y,H=6.88,4.68,4.26
   def local(x,y,h):return (sign*(root+h),outer.location.y+x,sign*y)
  else:
   X,Y,H=(9.17,9.61,3.58) if k==1 else (9.73,9.41,4.92)
   root=27.72
   cy=outer.location.y
   def local(x,y,h):return (sign*x,cy+y,sign*(root+h))
  def lid(x,y,z,w,l,d,mat,c=.29,bv=.083,rim=9):
   self.panel(x,y,z,w,l,d,mat,c,bv,rim,axis=local)
  def edge(x,y,z,w,l,c):
   return [local(x+u,y+v,z) for u,v in [(w,-l+c),(w,l-c),(w-c,l),(-w+c,l),(-w,l-c),(-w,-l+c),(-w+c,-l),(w-c,-l),(w,-l+c)]][:-1]
  # Sheared, shallow footing progressively tapers into the existing deck.
  self.shell([edge(0,Y*dy,z,X*wx,Y*wy,min(X,Y)*bevel) for z,wx,wy,dy,bevel in [
   (-2.82,1.012,1.04,.03,.34),(-.19,1.045,1.05,.03,.35),
   (.25,1.03,1.033,.03,.34),(.40*H,.951,.856,.02,.30),
   (.58*H,.92,.744,.02,.26),(.63*H,.884,.701,.018,.238)]],48,9)
  # Recess with an outer bevel, machined bright edge, a dark rubber return
  # and a deep stepped inner wall. Each loop is joined at both sides.
  y0=.083*Y
  track=[]
  for z,wx,wy,c,mat in [(.54,.88,.54,.26,9),(.65,.923,.566,.265,9),(.72,.914,.55,.255,47),
    (.935,.868,.442,.23,50),(.972,.847,.425,.207,51),(.975,.78,.341,.161,47),
    (.927,.751,.314,.14,51),(.812,.726,.286,.117,9),(.78,.705,.265,.102,47),(.54,.705,.265,.102,9)]:
   row=[self.vertex(p) for p in edge(0,y0,z*H,X*wx,Y*wy,min(X,Y)*c)]
   if track:
    for j in range(8):self.face((track[-1][j-1],track[-1][j],row[j],row[j-1]),mat)
   track.append(row)
  for j in range(8):self.face((track[-1][j-1],track[-1][j],track[0][j],track[0][j-1]),9)
  # Insulated dark cavity, two active cells, a narrow separator and retained seal.
  lid(0,y0,H*.56,X*.722,Y*.284,H*.112,9,.58,.077)
  lid(0,y0,H*.657,X*.681,Y*.249,H*.031,27,.39,.038,47)
  # A dark receiver with a fine light guide, four shorter active elements and metal contacts.
  lid(0,y0,H*.678,X*.61,Y*.121,.107,34,.23,.035,9)
  for j,(a,c) in enumerate([(-.573,-.409),(-.387,-.25),(-.208,.199),(.244,.577)]):
   mid=X*(a+c)*.5;half=X*(c-a)*.5
   lid(mid,y0,H*.678+.084,half,.091*Y,.074,50,.09,.022,9)
   lid(mid,y0-Y*.021,H*.678+.135,half-.059,Y*.026,.065,channel,.041,.014,27)
   if j>=2:
    for f in (-1,1):
     lid(mid+f*.72*half,y0+Y*.052,H*.678+.139,.079,.141,.046,14,.031,.011,47)
  for d in (-1,1):
   lid(0,y0+d*Y*.184,H*.66,X*.63,Y*.019,.138,47,.078,.044)
   lid(d*X*.653,y0,H*.66,.167,Y*.207,H*.176,48,.103,.045,9)
  # Closed cylindrically crowned cover. Only the narrow perimeter enters the rebate.
  # The varying normal allows a moving highlight to sweep across the dark glass.
  def optic(xwidth,ywidth,floor,rise,bulge,place):
   n=24;last=None
   for j in range(n+1):
    t=2*j/n-1;u=abs(t)
    radius=xwidth-min(xwidth*.092,ywidth*.29)*max(0,(u-.75)*4)
    edge=rise*.184
    ht=rise+bulge*(1-t*t)
    v=[self.vertex(place(x,t*ywidth,floor+z)) for x,z in
       [(-radius+edge,0),(radius-edge,0),(radius,edge),(radius,ht-edge),
        (radius-edge,ht),(-radius+edge,ht),(-radius,ht-edge),(-radius,edge)]]
    if last:
     for l in range(8):
      fs=self.bm.faces.new([last[l-1],last[l],v[l],v[l-1]])
      fs.material_index=self.glass;fs.smooth=(l==5)
    else:self.face(v[::-1],self.glass)
    last=v
   self.face(last,self.glass)
  optic(X*.689,Y*.251,H*.813,H*.051,H*.046,lambda u,v,h:local(u,y0+v,h))
  for d in (-1,1):
   for m in (-1,1):
    # Seated quarter-turn locks with dark centers.
    x=X*m*.736;y=y0+d*.333*Y
    self.strut(local(x,y,H*.896),local(x,y,H*.994),.207,51,12)
    self.strut(local(x,y,H*.988),local(x,y,H*1.002),.093,9,8)
   if not side:
    # Shallow forward and aft repeaters keep the signal visible at grazing angles.
    def wall(u,v,h):
     t=(v/H-.4)/.18
     return local(-d*u,Y*.02+d*(Y*(.856-.112*t)+h),v)
    self.panel(0,.485*H,-.205,X*.671,H*.126,.275,9,.24,.049,47,axis=wall)
    self.panel(0,.485*H,.028,X*.599,H*.096,.108,27,.158,.028,9,axis=wall)
    for left,right in [(-.535,-.32),(-.302,.302),(.32,.535)]:
     self.panel(X*(left+right)/2,H*.485,.113,X*(right-left)/2,H*.029,.071,channel,.062,.019,9,axis=wall)
    for j in (-1,1):
     self.panel(j*X*.592,H*.485,.023,X*.042,H*.106,.325,47,.122,.04,9,axis=wall)
    optic(X*.574,H*.092,.222,.078,.026,lambda u,v,h:wall(u,H*.485+v,h))
   lid(X*d*.804,y0-.292*Y,.877*H,.236,Y*.065,.126,53,.071,.027)

# KC. Dimensions in fleet space, positive Y points forward.
def kc_titanium(name,c,metal,rough,light=None):
 m=b.data.materials.new('预警舰 · '+name);m.use_nodes=True
 m.diffuse_color=(*c,1);q=bs(m);nt=m.node_tree;link=nt.links.new
 q['Metallic'].default_value=metal
 def node(kind,x,y):
  nd=nt.nodes.new('ShaderNode'+kind);nd.location=(x,y);return nd
 tc=node('TexCoord',-1330,200);noise=node('TexNoise',-1050,200)
 link(tc.outputs['Object'],noise.inputs[0]);noise.inputs['Scale'].default_value=.38;noise.inputs['Detail'].default_value=6
 noise.inputs['Roughness'].default_value=.67
 ramp=node('ValToRGB',-740,278);link(noise.outputs[0],ramp.inputs[0])
 for e,p,k in zip(ramp.color_ramp.elements,(.29,.71),(.81,1.167)):
  e.position=p;e.color=(*(v*k for v in c),1)
 link(ramp.outputs[0],q['Base Color'])
 rm=node('MapRange',-735,-38);link(noise.outputs[0],rm.inputs[0])
 rm.inputs[3].default_value=rough-.102;rm.inputs[4].default_value=rough+.098;link(rm.outputs[0],q['Roughness'])
 if light:
  q['Emission Color'].default_value=(*light[:3],1);q['Emission Strength'].default_value=light[3]
 else:
  bv=node('Bevel',-374,-200);bv.samples=3;bv.inputs['Radius'].default_value=.063*S;link(bv.outputs[0],q['Normal'])
 return m
kc_mats=[kc_titanium(*a) for a in [
 ('钛黑',(.018,.023,.034),.46,.47),('暗部结构钢',(.062,.076,.097),.71,.434),
 ('岩灰合金',(.112,.131,.162),.61,.414),('镍灰护板',(.203,.219,.249),.66,.395),
 ('雾银陶瓷',(.362,.378,.403),.46,.421),('磨光镍',(.408,.416,.44),.83,.285),
 ('旧铜',(.289,.154,.081),.69,.385),('舰队朱红',(.31,.037,.012),.37,.42),
 ('雾白丝印',(.634,.619,.584),.22,.48),('钴蓝镜面',(.021,.073,.174),.61,.221,(.005,.085,.62,2.8)),
 ('蓝白端灯',(.076,.336,.72),.22,.243,(.097,.42,1.,7.6)),('琥珀指示',(.35,.11,.034),.41,.31,(1.,.29,.055,2.4))]]
def kc_flow():
 mat=b.data.materials.new('预警舰 · 舰艏蓝色流光');mat.use_nodes=True
 mat.diffuse_color=(.01,.27,1,1)
 nt=mat.node_tree;nt.nodes.clear();link=nt.links.new
 def node(kind,x,y):
  o=nt.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
 tex=node('TexCoord',-1200,180);v=node('SeparateXYZ',-985,180);link(tex.outputs['Object'],v.inputs[0])
 phase=node('Value',-740,-125);phase.name='Blue Phase';phase.label='根部至尖端 · 90 帧'
 phase.outputs[0].driver_add('default_value').driver.expression='(frame-820)/90.0+210.0/76.0-0.5'
 scale=node('Math',-750,180);scale.operation='DIVIDE';scale.inputs[1].default_value=76.;link(v.outputs['Y'],scale.inputs[0])
 # Evaluate in the hull's local Y. The phase wraps continuously across every window.
 sub=node('Math',-536,180);sub.operation='SUBTRACT';link(scale.outputs[0],sub.inputs[0]);link(phase.outputs[0],sub.inputs[1])
 frac=node('Math',-346,180);frac.operation='FRACT';link(sub.outputs[0],frac.inputs[0])
 ramp=node('ValToRGB',-132,190);link(frac.outputs[0],ramp.inputs[0])
 cr=ramp.color_ramp;cr.interpolation='EASE'
 cr.elements[0].color=cr.elements[1].color=(.0009,.021,.132,1)
 for f,col in [(.056,(.0014,.036,.21)),(.19,(.002,.088,.48)),(.305,(.003,.205,.83)),(.387,(.013,.424,1.32)),(.465,(.187,.802,1.98)),(.5,(.42,1.02,2.33)),(.544,(.073,.558,1.74)),(.596,(.002,.097,.56)),(.64,(.0009,.021,.132))]:
  cr.elements.new(f).color=(*col,1)
 em=node('Emission',182,190);em.inputs[1].default_value=6.75;link(ramp.outputs[0],em.inputs[0])
 link(em.outputs[0],node('OutputMaterial',407,190).inputs[0]);return mat
kc_pulse=kc_flow()


class AxialHull(KC_Optics):
 def __init__(self,n):
  self.n=n;self.radar=objects['Radar.%d'%n];self.mid=self.radar.location.y
  self.radar['环阵后倾角度']=0.
  for ring in (self.radar,objects['Array.%d'%n]):
   assert ring.rotation_mode=='YXZ'
   ring.rotation_euler.x=0.
   ring.rotation_euler.z=0.
  ob=self.radar.parent
  super().__init__(ob)
  self.bm.clear();self.layer=self.bm.verts.layers.deform.verify()
  ob.vertex_groups[0].name='01 · 穿环中轴与桁架'
  self.zone=0
  m=ob.data.materials
  self.glass=len(m)-5
  assert '玻璃' in m[self.glass].name
  self.drive=next(i for i,mt in enumerate(m) if '双推进' in mt.name)
  self.pal=list(range(len(m),len(m)+len(kc_mats)))
  for mt in kc_mats:m.append(mt)
  self.glow=len(m);m.append(kc_pulse)
 def group(self,name):
  self.zone=self.o.vertex_groups.new(name=name).index
 def plate(self,fn,xy,z,h,m,lip=None,r=.19):
  # Chamfered plates on an arbitrary local plane. XY is a convex outline.
  if sum(u*w-v*t for (u,v),(t,w) in zip(xy,xy[1:]+xy[:1]))<0:xy=xy[::-1]
  r=min(h*.38,r);delta=[]
  for j,p in enumerate(xy):
   a=Vector(p)-Vector(xy[j-1]);c=Vector(xy[(j+1)%len(xy)])-Vector(p)
   u=Vector((-a.y,a.x)).normalized();v=Vector((-c.y,c.x)).normalized()
   delta.append((u+v)/max(.22,1+u.dot(v)))
  self.shell([[fn(x+w*d.x,y+w*d.y,z+t) for (x,y),d in zip(xy,delta)] for t,w in ((0,r),(r,0),(h-r,0),(h,r))],m,lip)
 def turning(self,rows,m,x=0,z=0,N=48,smooth=True):
  last=None
  for i,(y,r) in enumerate(rows):
   row=[self.vertex((x+r*cos(j*tau/N),y,z-r*sin(j*tau/N))) for j in range(N)]
   if last:
    for j in range(N):
     f=self.bm.faces.new((last[j-1],last[j],row[j],row[j-1]))
     f.material_index=m[i-1] if isinstance(m,list) else m
     f.smooth=smooth and abs(rows[i-1][0]-y)>abs(rows[i-1][1]-r)*1.6
   else:self.face(row[::-1],m[0] if isinstance(m,list) else m)
   last=row
  self.face(row,m[-1] if isinstance(m,list) else m)
 def collar(self,y,r,w,m,x=0,z=0,N=48,c=.42):
  c=min(c,w*.32,r*.23)
  self.turning([(y-w/2,r-c),(y-w/2+c,r),(y+w/2-c,r),(y+w/2,r-c)],m,x,z,N)
 def arc(self,y0,y1,r0,r1,a,span,m,edge,N=8,x=0,z=0,bev=.27):
  t=min(bev,(r1-r0)*.36,(y1-y0)*.33)
  self.shell([[(x+r*cos(ang),y,z+r*sin(ang)) for y,r in [(y0+t,r0),(y1-t,r0),(y1,r0+t),(y1,r1-t),(y1-t,r1),(y0+t,r1),(y0,r1-t),(y0,r0+t)]] for ang in [a+span*(j/N-.5) for j in range(N+1)]],m,edge)
 def belt(self,y0,y1,r0,r1,N,m,edge,offset=0,fill=.96):
  for j in range(N):self.arc(y0,y1,r0,r1,offset+j*tau/N,tau/N*fill,m[j%len(m)] if isinstance(m,list) else m,edge)
 def block(self,fn,x,y,z,w,l,h,m,c=.35,r=.11,e=None):
  self.panel(x,y,z,w,l,h,m,c,r,e,axis=fn)
 def core(self):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal;U=self.mid
  self.turning([(-70,22),(-41,24),(-31,22),(14,22),(24,26),(41,26)],A)
  for y,w,r,m in [(-43,7,29,G),(-37,3,27,L),(-34,2,26,A),(-29,6,26,G),(11,3,26,L),(16,6,29,A),(21,4.6,31,M)]:
   self.collar(y,r,w,m)
  self.belt(-44,-37.6,28.4,31.3,16,[M,G,G],A)
  self.belt(14,19,28,31.5,16,[G,M],K)
  # Open diamond truss between the two bearing flanges.
  for y0,y1 in [(-34,U-8.1),(U+8.1,15.3)]:
   for y in (y0,y1):self.collar(y,31,1.25,A)
   for j in range(24):
    def p(k,y,r=30.4):return (r*cos(tau*k/24),y,r*sin(tau*k/24))
    self.strut(p(j,y0),p(j+1,y1),.586,G)
    self.strut(p(j,y1),p(j+1,y0),.49,A)
    if j%2==0:self.strut(p(j,y0,25),p(j,y1,25),.97,C if j%6==0 else M)
  self.collar(U,27.87,16.51,G,N=64)
  self.belt(U-7.5,U+7.5,27.1,29.8,16,[G,A,G],K)
  for k in range(4):
   a=k*pi/2
   for d in (-1,1):
    self.arc(U-6.26,U+6.26,29.1,30.3,a+d*.47,.18,M,A)
    self.arc(U-4.11,U+4.11,30.1,30.45,a+d*.47,.045,C,K)
 def stamp(self,fn,cy,z,r,base,paint):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  # Small fleet mark, low-relief stencil and red centre.
  for k in range(3):
   t=tau*k/3
   vs=[(cy+r*(u*cos(t)-v*sin(t)),z+r*(u*sin(t)+v*cos(t))) for u,v in [(0,1),(-.445,.265),(-.213,.265),(0,.588),(.213,.265),(.445,.265)]]
   self.shell([[fn(u,v,base+h) for u,v in vs] for h in (-.064,.058)],paint)
  self.strut(fn(cy,z,base-.093),fn(cy,z,base+.097),r*.14,R,16)
 def digits(self,fn,x,z,r,h,mat):
  for k,ch in enumerate(str(self.n)):
   for part in {'2':'abged','0':'abcdef','1':'bc'}[ch]:
    u,v,w,l=dict(a=(0,2.41,1.46,.242),b=(1.43,1.21,.246,1.062),c=(1.43,-1.21,.246,1.062),d=(0,-2.41,1.46,.242),e=(-1.43,-1.21,.246,1.062),f=(-1.43,1.21,.246,1.062),g=(0,0,1.41,.219))[part]
    self.block(fn,x+(u+4.41*(k-.5))*r,z+v*r,h-.062,w*r,l*r,.117,mat,.033,.013)
 def cabin(self):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  P=self.block;Q=self.plate
  self.group('02 · 前舱与折面侧甲')
  self.turning([(19,24),(25,29.4),(31,31),(50,31),(72,28.7),(92,23.4),(106,17),(112,15)],A,N=16,smooth=False)
  self.belt(22.8,30.3,27.5,32.35,16,[G,M,G,A],A,pi/16)
  self.collar(31.6,32.25,1.44,L,N=32)
  for d in (-1,1):
   # Raised cheek plates with a machined perimeter over an undercut recess.
   def flank(y,z,h):return (d*(33.6-.185*(y-36)+h),y,z)
   def face(y,z,h):return flank(65+d*(y-65),z,h)
   Q(flank,[(29,-8),(37,-13.5),(69,-13.5),(98,-10),(104,-6),(104,6),(94,10),(48,13),(34,11),(29,8)],-9,9.2,A,K,.83)
   Q(flank,[(33,-8),(38,-10.6),(72,-10.6),(99,-7.85),(101,5),(95,8.4),(43,10.8),(33,8)],-.38,1.13,K,G,.235)
   Q(flank,[(34,-7.45),(38,-9.8),(47,-9.8),(47,9.73),(39,9.45),(34,7.46)],.45,1.62,M,L)
   for k in [-1,1]:
    P(flank,39,4.18*k,1.9,3.7,1.38,.56,A)
    P(flank,38.48,4.18*k,2.32,3.22,.82,.44,G)
    P(flank,57,k*9.88,.38,9,.26,.78,L)
   Q(flank,[(47.47,-9.51),(72,-9.51),(76,-6.75),(76,7.97),(47.47,9.68)],.38,1.65,G,M)
   Q(flank,[(76.42,-8.31),(89.7,-7.28),(92,-3.76),(92,6.96),(76.42,7.92)],.39,1.52,G,M)
   self.stamp(face,65-5*d,.49,4.43,2.03,I)
   self.digits(face,65+4.86*d,.49,.76,2.03,I)
   for j in range(3):
    P(flank,50.4,-4.88+j*4.96,1.91,1.34,2.02,.44,M)
    P(flank,82.1,-4.36+j*4.51,1.79,4.6,1.79,.51,A if j==1 else M)
    for k in range(4):P(flank,79.21+1.8*k,-4.36+j*4.51,2.17,.31,1.24,.31,G)
   for j,(u,w) in enumerate([(54.68,2.1),(60.93,3.81),(66.92,1.82),(71.3,2.11)]):
    P(flank,u,-6.76,1.93,w,1.06,.32,A,.27,.07)
    P(flank,u,-6.76,2.17,w-.25,.63,.28,M if j!=1 else G)
    if j==1:
     for l in range(5):P(flank,u-2.67+1.33*l,-6.76,2.37,.38,.36,.19,I if l in (1,2,3) else C)
   P(flank,65,4.71,1.89,.094,3.65,.22,A)
   P(flank,65,-5.96,1.89,.094,3.46,.22,A)
   for a,w in [(54,2.5),(62,4.4),(71,2.25)]:
    P(flank,a,7.04,1.92,w,.56,.28,A)
    for j in range(int(w)):P(flank,a-w+.84+1.54*j,7.06,2.16,.56,.153,.078,I)
   P(flank,94.74,.26,.54,4.36,6.32,1.57,A,1.43,.23,L)
   P(flank,95.3,.26,1.96,2.69,4.91,.61,K,1.24,.14,M)
   P(flank,95.3,.26,2.48,1.67,3.33,.39,B,.91)
   for k in [-1,1]:P(flank,95.3+.67*k,.26,2.77,.273,2.63,.27,F)
   for j in (36.87,45.3,74,88):
    for k in (-1,1):
     v=5.38 if j>72 else 7.55
     self.strut(flank(j,v*k,1.63),flank(j,v*k,2.19),.345,L,10)
   # Crown and keel carry recessed tracks, lit insets and tapered facets.
   def deck(y,x,h):return (x,y,d*(34.4-.112*(y-42)+h))
   Q(deck,[(29,-7.2),(43,-14.7),(76,-13),(100,-6.7),(104,6.2),(78,12.9),(43,14.7),(29,7.2)],-13.7,12.4,G,A,.52)
   Q(deck,[(36,-8),(46,-13.1),(71,-12.1),(90,-6),(90,6),(71,12.1),(46,13.1),(36,8)],-2.1,2.52,M if d>0 else G,A,.47)
   P(deck,62,0,.22,18.14,5.39,.78,A,1.24,.21,L)
   for j in range(8):P(deck,47+j*4.12,0,.91,1.36,4.82,.59,G if j!=5 else M)
   for k in (-1,1):
    P(deck,60,8.71*k,.24,12.83,.79,.68,L)
    def slope(y,u,h):
     r=32.84-.172*(y-38)+h
     return (k*(r+.707*u)*.707,y,d*(r-.707*u)*.707)
    Q(slope,[(28,-6.81),(39,-10.5),(76,-10.4),(98,-6.33),(99,5.67),(63,11.28),(36,10.4),(28,6.4)],-7.5,8.58,A,K,.52)
    Q(slope,[(30,-5),(38,-9.54),(50,-9.54),(44,9.11),(34,8.51),(30,4.45)],.71,1.96,M if d>0 else G,L)
    Q(slope,[(50.54,-9.45),(75,-9.45),(87,-6.32),(81,6.53),(45,9.15)],.57,2.69,W if d>0 else G,M,.36)
    Q(slope,[(87.59,-6.25),(96,-5.22),(97,4.39),(81.63,6.49)],.77,1.63,M,A)
    P(slope,63,0,3.13,13.57,3.08,.47,G if d>0 else A,.68)
    P(slope,62.81,0,3.51,12.64,2.52,.336,K,.55)
    for j in range(6):P(slope,53.51+3.42*j,0,3.76,1.32,1.91,.52,M if d>0 else G)
    P(slope,74.21,0,3.71,1.31,1.9,.42,R)
    self.strut(slope(37,9.16,1.8),slope(86,7.16,1.12),.61,L,12)
    # Secondary flanges. Fine lines follow the rake of the upper and lower armour.
    for lo,hi in [(33,38),(38.26,40),(40.24,45)]:
     P(slope,(lo+hi)/2,-.64,2.49,(hi-lo)/2,3.78,.51,G,.35,.088,A)
    for j in range(3):
     P(slope,35.48,-2.65+j*1.88,2.92,1.61,.4,.29,A)
    for u in (-1,1):
     P(slope,64,u*5.14,3.08,12.93,.177,.34,G)
     P(slope,55.41,u*6.14,3.14,2.38,.32,.21,L)
     P(slope,71.71,u*6.14,3.14,3.77,.32,.21,M)
     for j in range(3):
      P(slope,59.29+j*1.24,u*6.11,3.14,.351,.29,.21,C if j==2 else A)
     P(slope,89.14,u*3.39,2.31,2.47,.87,.37,A)
     for j in range(4):P(slope,87.81+.92*j,u*3.39,2.58,.19,.54,.25,L)
    # Small triangulated stringers in the unplated channel.
    for y0,y1 in ((36,46),(46,55),(55,66),(66,80)):

     def rail(y,v):
      return (k*(33.6-.185*(y-36)-4.21-v*3.4),y,d*(11.07-.046*(y-36)+7.85*v))
     self.strut(rail(y0,0),rail(y1,1),.43,G)
     self.strut(rail(y0,1),rail(y1,0),.34,M)
     self.strut(rail(y0,1),rail(y1,1),.61,A)
     if y0==36:self.strut(rail(y0,0),rail(y0,1),.81,A)
    P(deck,38,k*3.66,.22,1.54,1.11,.69,A)
    P(deck,38,k*3.66,.81,.84,.729,.26,C)

 def fork(self):
  self.group('03 · 双叉舰艏与探针')
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  P=self.block;Q=self.plate
  self.turning([(98,17),(105,18),(109,18),(112,14),(118,12.9),(124,13.7),(130,10.5),(138,10),(144,7),(155,6),(163,4.5)], [G,M,A,G,A,M,G,A,A,G])
  for y,r,w,m in [(104,20,3,A),(107.8,19.3,3.8,L),(111.4,17.9,2.5,G),(116,14.3,2,L),(123,14.7,2,M),(130,11.34,1.5,A),(136,11.46,3,L),(142,8.93,2,M),(155,6.3,2,L),(161,5.6,1.9,G)]:
   self.collar(y,r,w,m)
  self.belt(104,110,18.71,20.35,12,[M,W,M],G)
  self.belt(118,122,12.21,14.69,12,[G,A],L,0,.83)
  self.belt(146,152,5.8,7.82,8,[A,G],M)
  for d in (-1,1):
   def blade(y,z,h):return (h,y,d*z)
   # Open fork, with separate polished outer bevels, deep inner rails and tapered tips.
   Q(blade,[(128,13),(144,5.4),(167,5.4),(232,9.5),(239,12.5),(240,15),(236,16.7),(151,19.72),(137,17.5)],-5.21,10.42,A,G,.52)
   Q(blade,[(129,16.4),(142,12.5),(161,12.5),(235,13.16),(239,15.51),(235,18.94),(150,21.49),(134,20.12)],-6.54,13.08,M,L,.44)
   Q(blade,[(135,11.8),(143,4.6),(162,4.6),(178,6.93),(169,10.5),(141,11.8)],-6.85,13.7,G,A,.34)
   for k in (-1,1):
    def skin(y,z,h):return (k*h,y,d*z)
    Q(skin,[(130.4,16.55),(143,13.18),(158,13.21),(152.52,20.6),(134.62,19.37)],6.29,.92,W,M)
    Q(skin,[(158.83,13.21),(188,13.54),(194,19.57),(153.28,20.54)],6.29,.92,W,L)
    Q(skin,[(189,13.54),(232,13.93),(235,17.97),(194.79,19.52)],6.29,.92,M,L)
    for j in range(3):P(skin,197.9+j*2.32,16.62,7.11,.62,1.69,.23,R if j==0 else W)
    def number(u,v,h):return skin(214+u*k,v*d,h)
    self.digits(number,0,16.47*d,.647,7.21,I)
    for j in range(-3,11):
     y=180+j*4.83
     z0=9.86+.031*(y-180)
     P(skin,y,z0,4.94,2.09,1.278,.74,G,.29,.09,A)
     P(skin,y,z0,5.51,1.92,1.087,.341,K,.21,.065,L)
     P(skin,y,z0,5.79,1.739,.874,.219,self.glow,.18,.061,B)
    self.strut(skin(170,6.62,4.1),skin(233,10.2,4.1),.59,L,10)
    for j in range(7):
     y=185+j*7
     P(skin,y,6.37+.06*(y-185),2.45,.41,1.27,1.28,M)
   self.turning([(144,4.62),(151,4.62),(153,3.96),(174,3.51),(179,3.08)],G,0,d*5.43,28)
   for y,r,w,m in [(151,5,1.4,L),(156,4.64,2.3,A),(169,4.21,1.48,L),(176,3.92,2.61,M)]:
    self.collar(y,r,w,m,0,d*5.43,32)
   self.turning([(177,1.84),(188,1.41),(225,.87),(246,.58),(250,.23)],L,0,d*9.14,20)
   for k in (-1,1):
    def top(y,x,h):return (x,y,d*(21.49-.03*(y-150)+h))
    for left,right in [(145,162),(162.33,185),(185.33,189),(189.32,209),(209.3,229)]:
     P(top,(left+right)/2,k*3.01,-.57,(right-left)/2,2.66,.89,M if left<185 else G,.57,.155,A)
    for j in range(7):
     P(top,150+1.37*j,k*3.01,.19,.346,1.74,.34,A)
    def outside(y,z,h):return (k*h,y,d*z)
    P(outside,174,15.32,7.13,12.51,.184,.22,G)
    P(outside,177,16.81,7.14,6.72,.53,.19,M)
    for j in range(3):P(outside,161.94+1.63*j,16.86,7.12,.43,.59,.26,G)
    for u in (141,155,183,229):P(outside,u,15.5,7.06,.59,.59,.27,L)
   for j in range(7):self.collar(183+j*8,1.74-j*.106,1.02,A,0,d*9.14,20)
   self.collar(242,1.09,1.94,M,0,d*9.14,16)
 def stern(self):
  self.group('04 · 后舱与外露管组')
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  P=self.block;Q=self.plate
  self.turning([(-156,33),(-147,42),(-122,45),(-105,44),(-78,38),(-51,32),(-44,24)],A,N=20,smooth=False)
  for y,r,w,m in [(-146,43,6,G),(-132,45,3.3,M),(-119,46,5,G),(-105,44.5,2.71,L),(-87,41.2,6,G),(-70,38.32,4.45,M),(-50,32.5,5.23,G)]:
   self.collar(y,r,w,m,N=40)
  for a,c,r0,r1 in [(-142,-135,42,45),(-128,-121,44,47),(-113,-108,42,45.55),(-101,-90,39,43),(-81,-73,37,40.21),(-65,-54,32,36)]:
   self.belt(a,c,r0,r1,16,[G,A,M,G],A,pi/16,.91)
  for d in (-1,1):
   def fin(y,z,h):return (h,y,d*z)
   Q(fin,[(-180,58),(-147,31),(-112,32),(-85,41),(-99,51),(-166,64),(-180,64)],-13.8,27.6,G,A,.83)
   Q(fin,[(-181,62),(-147,53),(-90,45),(-95,51),(-173,66),(-181,66)],-15,30,M,L,.65)
   for k in (-1,1):
    def vane(y,z,h):return (k*h,y,d*z)
    Q(vane,[(-177,60),(-145,36),(-125,39),(-137,51),(-172,62)],13.3,1.16,W,M)
    Q(vane,[(-144,54),(-111,50),(-115,54),(-149,60)],14.71,.94,G,L)
    P(vane,-150,50,13.56,5.1,1.98,1.59,A)
    for j in range(4):P(vane,-153+j*1.94,50,14.96,.41,1.48,.41,M)
    # Four swept shoulders and armoured casing around each conduit.
    def rib(y,x,h):return (k*(35.25-.101*(y+109)+x*.685+h*.707),y,d*(32.41-.101*(y+109)-x*.685+h*.707))
    Q(rib,[(-151,-6),(-143,-13),(-92,-13),(-64,-5),(-69,10),(-132,14),(-148,8)],-14.2,15.27,A,G,.86)
    for j,(y0,y1) in enumerate([(-146,-131),(-130,-115),(-114,-110),(-109,-86),(-85,-72)]):
     ww=7 if j in (0,4) else 10.6
     P(rib,(y0+y1)/2,0,.67,(y1-y0)/2,ww,2.04,[G,G,R,M,G][j],.97,.24,M)
     if j==2:continue
     P(rib,(y0+y1)/2,0,2.57,(y1-y0)*.398,ww*.65,.58,A,.68)
     if j==3:
      for u in range(9):
       y=y0+3+2.07*u
       P(rib,y,0,3.03,.59,ww*.521,.54,G,.26,.1,M)
     else:
      for u in range(3):
       P(rib,(y0+y1)/2,(u-1)*ww*.396,3.02,(y1-y0)*.302,ww*.145,.41,G if j!=1 else M)
     for e in (-1,1):
      P(rib,(y0+y1)/2,e*ww*.826,2.54,(y1-y0)*.37,.33,.33,A)
      for l in (y0+2.43,y1-2.43):
       self.strut(rib(l,e*ww*.826,2.68),rib(l,e*ww*.826,3.09),.33,L,10)
    x,z=40.3*k,15*d
    self.turning([(-146,8.5),(-133,11),(-103,11),(-96,9),(-83,9),(-80,6),(-59,6),(-53,5.2)],G,x,z,32)
    for y,r,w,m in [(-136,11.5,4,L),(-128,12,6,A),(-118,11.53,2.1,M),(-102,11.41,2.53,L),(-92,9.68,3,A),(-84,10,2.4,M),(-78,6.42,2,L),(-65,6.5,2.5,M),(-59,6.71,2,A)]:
     self.collar(y,r,w,m,x,z,32)
    for i in range(7):
     t=pi*i/6
     self.arc(-124,-105,10.58,11.7,t if k>0 else t+pi,.41,M,G,4,x,z)
    self.strut((x,-60,z),(30*k,-44,11*d),4.98,A,16)
    self.strut((x+9*k,-120,z+5*d),(x+7*k,-87,z+5*d),1.31,C,10)
    self.strut((x+5*k,-85,z+5*d),(30*k,-45,16*d),1.26,M,10)
    for jy in (-82,-76,-74,-69,-58):
     self.collar(jy,6.29,1.15,A,x,z,32,.18)
    for j in range(3):
     self.strut((x+k*10.05,-127,z+d*(j-1)*1.32),(x+k*10.05,-101,z+d*(j-1)*1.32),.65,M if j==0 else A)
    for u in range(4):
     P(vane,-162+2.88*u,58.6,14.76,.65,1.29,.74,G)
    Q(vane,[(-146,47),(-137,41),(-130,41),(-137,48)],14.19,.54,A,G)
    Q(vane,[(-144,46.5),(-136.7,42),(-132,42),(-137,47)],14.56,.66,M,A)
    for u in (-140,-137,-134):P(vane,u,55.33,15.54,.62,1.13,.38,L)
   def flank(y,z,h):return (d*(48-.113*(y+114)+h),y,z)
   Q(flank,[(-157,-10),(-143,-15),(-119,-9.5),(-91,-7),(-75,-4),(-78,6),(-133,13),(-156,10)],-13,13.4,A,G,.56)
   for j,(u,v) in enumerate([(-156,-143),(-142,-119),(-118,-101),(-100,-86)]):
    P(flank,(u+v)/2,0,.14,(v-u)/2,9.4-1.42*j,1.87,[G,M,G,M][j],1.56,.29,L)
    if j==1:
     self.digits(lambda y,z,h:flank(-131+y*d,z,h),0,.33,1.16,2.01,I)
    else:
     for k in range(4):P(flank,u+2.6+k*(v-u-5)/3,0,1.87,.87,5.7-j,1.07,A)
   # Secondary banks flank the centreline on both sides.
   for k in (-1,1):
    x,z=15*k,39*d
    self.turning([(-121,8),(-99,9),(-73,7),(-68,5),(-54,4.2)],M,x,z,32)
    for y,r,w in [(-118,9,4),(-107,9.51,3),(-94,9,3),(-72,7.5,4),(-61,5.6,2.5)]:
     self.collar(y,r,w,A,x,z,28)
    self.strut((x,-56,z),(11*k,-40,26*d),3.7,G,16)
  self.engines()
 def engines(self):
  K,A,G,M,W,L,C,R,I,B,F,T=self.pal
  self.group('05 · 双扁口推进舱')
  P=self.block
  def aft(x,z,h):return (x,-h,z)
  P(aft,0,0,133,39,27,24,G,10,1.27,A)
  P(aft,0,0,155,35.8,23.5,4.4,A,8.8,.76,L)
  for d in (-1,1):
   x=16.45*d
   # Stepped exhaust wells, using JE's original object-space light gradient.
   def loop(y,w,h,c):
    return [self.vertex((x+u,-y,-3.44+v)) for u,v in [(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c),(-w+c,-h),(w-c,-h)]]
   last=None
   for y,w,h,c,m in [(155,16.33,14.3,5,A),(164,16.27,12.5,4,G),(170,15.5,10.1,3.6,M),(171,14.6,9.3,2.9,L),(171,13.1,7.6,2.3,A),(169,12.86,7.4,2.21,K),(162,12.1,5.8,2,G),(158,11.8,5.6,2,A)]:
    row=loop(y,w,h,c)
    if last:
     for j in range(8):self.face([last[j-1],last[j],row[j],row[j-1]],m)
    else:first=row
    last=row
   for j in range(8):self.face([last[j-1],last[j],first[j],first[j-1]],K)
   P(aft,x,-3.44,158,12.1,5.72,3.9,self.drive,2.04,.28,K)
   for k in (-1,1):
    P(aft,x,-3.44+4.75*k,161,11,.34,3.32,A)
    for j in range(7):P(aft,x+(j-3)*3.57,-3.44+k*9.99,166.6,1.17,.55,2.82,G)
   P(aft,x,15,158,13.32,3.82,4.2,G,.79,.36,M)
   P(aft,x,15,162,12.2,2.94,1.05,K)
   for j in range(12):P(aft,x+(j-5.5)*1.91,15,162.8,.51,2.35,.89,M)
   for k in (-1,1):
    x0,z0=38*d,18*k
    self.turning([(-162,6.21),(-158,8.3),(-148,9.5),(-132,9)],A,x0,z0,32)
    self.collar(-157,8.82,2.2,M,x0,z0,32)
    self.collar(-162,5.47,2.72,G,x0,z0,32)
    self.collar(-163.4,4.19,1,K,x0,z0,32)
    for j in range(3):P(aft,x0,z0+(j-1)*1.38,163.7,2.49,.24,.49,C if j!=1 else T)
 def build(self):
  self.core();self.cabin();self.fork();self.stern()
  self.group('06 · 四向联动感应窗')
  for k in range(4):self.add(self.radar,self.n,k)
  # The narrow ends are drawn down from the root. Keep all layers in the same local frame.
  for v in self.bm.verts:
   x,y,z=v.co
   if y>140:
    f=min((y-140)/100,1.)
    v.co.x=x*(1-.36*f)
    v.co.z=z*(1-.218*f)+math.copysign(f*1.73,z)
   if y>23:v.co.y=23+1.076*(y-23)
   if y<-38:v.co.y=-38+1.145*(abs(y)-38)*(-1)
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces))
  print('KC',self.n,len(self.bm.verts),len(self.bm.faces),flush=True)
  self.finish()
for kc_n in (20,21):AxialHull(kc_n).build()
s['修订说明']='三体舰队 · 20、21 号预警舰中央舰体重构，双叉舰艏、轴向桁架与双推进尾舱。双环后倾 0°，沿舰体纵轴反向旋转。双叉蓝色流光每 90 帧循环。'
s.frame_set(820)



stepsave("KC")
import sys
def proof(n,v,target,label,roll=0,width=None,frame=820):
 s.frame_set(frame)
 o=objects['Radar.%d'%n].parent
 for obj in s.objects:
  if obj.type=='MESH' and obj.parent:obj.visible_camera=obj==o or obj.parent==o
 cam=b.data.cameras.new('KC proof');ob=objects.new('KC proof',cam);s.collection.objects.link(ob);s.camera=ob
 cam.clip_start=100;cam.clip_end=1.5e8;cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
 cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
 vec=Vector(v);ctr=Vector(target)
 ob.location=o.matrix_world.translation+vec*S
 ob.rotation_quaternion=((ctr-vec).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_quaternion()
 b.context.view_layer.update()
 pts=[]
 for item in [o]+[ch for ch in o.children if ch.type=='MESH']:
  a=np.empty(len(item.data.vertices)*3,np.float32);item.data.vertices.foreach_get('co',a)
  pts.append((a.reshape((-1,3))@np.array(item.matrix_world.to_3x3()).T+np.array(item.matrix_world.translation)-np.array(ob.location))@np.array(ob.rotation_quaternion.to_matrix()))
 local=np.concatenate(pts);uv=-local[:,:2]/local[:,2:]
 mn=uv.min(0);mx=uv.max(0);cn=(mn+mx)/2
 scale=min(.918/(mx[0]-mn[0]),.492/(mx[1]-mn[1]))
 if width:scale=(vec-ctr).length/width;cn=(0,0)
 cam.lens=scale*36;cam.shift_x=cn[0]*scale;cam.shift_y=cn[1]*scale
 if label=='Side':
  cam.type='ORTHO';cam.ortho_scale=S*514;cam.shift_x=0;cam.shift_y=0
 out=('KC-test-' if quick else 'KC-')+label+str(n)+'.png'
 Path(out[:-4]+'.json').write_text(json.dumps(dict(frame=frame,eye=v,target=target,roll=roll,focusWidth=width,lens=cam.lens,shift=[cam.shift_x,cam.shift_y]),indent=2))
 s.render.filepath=os.path.abspath(out)
 print('FRAMING',out,round(cam.lens,3),flush=True)
 b.ops.render.render(write_still=True)
 objects.remove(ob,do_unlink=True);b.data.cameras.remove(cam)
import numpy as np
quick='quick' in sys.argv
s.render.use_motion_blur=False;s.render.resolution_percentage=65 if quick else 100;s.cycles.samples=6 if quick else 32
s.render.use_persistent_data=True
proof(20,(830,769,-111),(0,33,0),'',-6)
proof(21,(610,-452,196),(0,6,0),'Aft',7)
proof(20,(322,155,91),(0,76,0),'Detail',-6,195,882)


proof(20,(800,33,0),(0,33,0),'Side')
proof(20,(230,268,29),(0,198,0),'Flow',-5,154,820)
