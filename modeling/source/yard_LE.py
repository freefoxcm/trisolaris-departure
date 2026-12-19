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
def axes(i):
 if i in (8,19,20):return Matrix.Identity(4)
 if i in (9,17,18):return Matrix.Diagonal((*{9:(1.04,1.08,1.07),17:(.94,.94,.95),18:(.92,.85,.97)}[i],1))
 else:
   sx,sy,sz=({1:(1.05,1.11,1.06),2:(.94,.92,.86),3:(1.24,1.03,1.27),4:(.82,1.19,.84),10:(.89,1.07,.94),11:(1,1,1.14),12:(.91,.83,.88),13:(1.16,1.12,1.27)}.get(i,[(1.15,.9,1),(.8,1.25,.83),(.94,.85,.82)][i%3]))
   # Small bank and heading differences remain fixed in the shared moving reference frame.
   bank,yaw,stretch={1:(-6,-1,1.08),2:(-3,1.6,1),3:(4,-2,1.03),4:(-2,-.7,1.1),5:(13,2,.83),6:(-9,1,.86),7:(-5,-1.8,1.09),10:(-11,2.8,.84),11:(9,-2.38,.91),12:(8,1,.84),13:(4,1.7,1.08),14:(-13,-2.2,1.11),15:(14,-1.4,1.18),16:(-10,3,1.03)}[i]
   lightFrame=Matrix.Rotation(radians(yaw),4,'Z') @ Matrix.Rotation(radians(bank),4,'Y') @ Matrix.Diagonal((sx*stretch,sy*stretch,sz*stretch,1))
   return lightFrame
class Yard(Panels):
 def __init__(self,i):
  ob=vessels[i];assert ob!=mother
  super().__init__(ob,zone='航行附属');self.ax=axes(i)
 def vertex(self,p):return super().vertex(self.ax@Vector(p))
 def spine(self,rows,mat,corner=.42,edge=None):
  # y, x, z, half width, half height. Clockwise when looking along the keel.
  rings=[]
  for y,x,z,w,h in rows:
   k=min(w,h)*corner
   rings.append([(x+u,y,z+v) for u,v in [(w,-h+k),(w-k,-h),(-w+k,-h),(-w,-h+k),(-w,h-k),(-w+k,h),(w-k,h),(w,h-k)]])
  self.shell(rings,mat,edge)

import sys
# Static sci-fi detailing. Dimensions are the unbanked art-space of the DC hulls.
TITAN,TRIM,IVORY,RUST=52,53,54,55
BLUE,ICE,BLACK,SEAM,BRASS=50,51,34,9,3
class Halo(Yard):
 def __init__(self,i):
  super().__init__(i)
  self.i=i
  assert self.o.name.startswith('Strike') and self.o.data.materials[55].name.endswith('暗红')
  assert len(self.o.vertex_groups)==2
  self.old=len(self.bm.faces)
 def group(self,name):
  self.zone=self.o.vertex_groups.new(name='武器 · '+name).index
 def loft(self,rows,colors,cap):
  last=None
  for j,row in enumerate(rows):
   vs=[self.vertex(p) for p in row]
   if last:
    for k in range(len(vs)):
     self.face([last[k-1],last[k],vs[k],vs[k-1]],colors[j-1])
   else:self.face(vs[::-1],colors[0])
   last=vs
  self.face(last,cap)
 def roundel(self,frame,profile,cap,n=32):
  self.loft([[frame(r*cos(tau*j/n),r*sin(tau*j/n),z) for j in range(n)] for z,r,m in profile],[m for z,r,m in profile[1:]],cap)
 def shield(self,x,y,rows,cap):
  rings=[]
  for z,w,back,front,tip,c,m in rows:
   side=[(w-c,-back),(w,-back+c),(w,0),(tip,front-c),(tip-c,front)]
   rings.append([(x+u,y+t,z) for u,t in side]+[(x-u,y+t,z) for u,t in side[::-1]])
  self.loft(rings,[m for *_,m in rows[1:]],cap)
 def crown(self):
  self.group('主炮座')
  P=self.panel
  self.shield(0,0,[(13.3,9.4,18.4,16.2,7.9,3,0),(16.2,10.93,14.76,15.36,9.75,2.6,TITAN),(18.46,10.12,12.1,13.1,9.41,2.6,TRIM),(18.72,9.93,11.79,12.88,9.25,2.56,SEAM)],TITAN)
  self.shield(0,0,[(18.51,9.41,11.23,12,8.98,2.3,0),(19.21,9.26,10.66,11.5,8.71,2.26,BLACK),(19.49,9.03,10.41,11.11,8.54,2.2,TRIM),(19.96,8.98,10.22,11,8.43,2.2,TITAN)],SEAM)
  self.shield(0,0,[(19.75,8.8,9.61,9.94,8.15,1.82,0),(20.06,9.26,9.94,9.83,8.55,1.9,TRIM),(22.33,8.87,8.77,8.85,8.21,2.4,TITAN),(24.05,7.74,6.68,7.26,7.36,2.2,IVORY),(24.32,7.43,6.33,6.94,7.04,2.17,TRIM)],IVORY)
  # Low central cowl flanked by two circular inlaid cheeks.
  P(0,-.38,24.18,4.12,5.9,.46,SEAM,1.48,.095,TITAN)
  P(0,-.49,24.57,3.74,5.41,.36,TRIM,1.31,.094)
  P(0,2.2,24.88,3.44,1.71,.12,IVORY,.74,.036)
  P(0,-.21,24.89,3.44,.56,.101,RUST,.17,.03)
  P(0,-3.31,24.88,2.83,1.78,.16,BLACK,.42,.044)
  for j in range(6):P((j-2.5)*.88,-3.31,24.99,.235,1.44,.21,TRIM if j!=4 else BRASS,.21,.055)
  P(0,-9.42,20.26,4.01,.57,1.1,BLACK,.37,.092)
  for j in range(5):P((j-2)*1.38,-9.98,20.57,.49,.082,.32,BLUE if j!=2 else TRIM,.048,.02)
  for d in (-1,1):
   # Recessed panel across the sloping back edge of the broad central collar.
   def back(u,v,h):return (u,-14.76+1.177*v-h,16.2+v+.85*h)
   P(5.68*d,1.01,-.126,2.15,.68,.206,SEAM,.23,.053,axis=back)
   for j in range(4):
    P((4.31+.91*j)*d,1.01,.041,.255,.49,.144,TRIM if j!=2 else BRASS,.12,.033,axis=back)
   self.roundel(lambda u,v,h:(d*h,.5+u,21.25+v),[(7.1,3.11,0),(9.4,3.19,TITAN),(9.74,2.96,TRIM),(9.79,2.63,IVORY),(9.68,2.55,SEAM),(9.69,2.31,BLACK),(9.95,2.1,TRIM),(10.42,1.67,TITAN),(10.5,1.37,TRIM),(10.3,1.19,BLACK),(10.34,.91,BLUE),(10.55,.78,TRIM)],TITAN)
   for j in range(8):
    a=(j+.5)*tau/8
    self.strut((9.58*d,.5+2.8*cos(a),21.25+2.8*sin(a)),(9.81*d,.5+2.8*cos(a),21.25+2.8*sin(a)),.119,SEAM,8)
   P(d*5.73,-.83,24.23,.93,3.99,.193,TITAN,.44,.043)
   for j in range(3):P(d*5.73,-3.39+1.08*j,24.37,.69,.31,.192,TRIM,.13,.05)
   P(d*5.73,1.61,24.37,.65,.85,.151,RUST,.23,.045)
  for d in (-1,1):self.blade(d)
 def blade(self,d):
  self.group('主炮 '+('左' if d<0 else '右'))
  # Inclined twin blades frame the existing central insignia.
  def f(x,y,h):return (d*(6.82-.054*y+x),y,22.62-.194*y+h)
  def line(y,x,z,w,h,c):
   return [f(x+u,y,z+v) for u,v in [(w,-h+c),(w-c,-h),(-w+c,-h),(-w,-h+c),(-w,h-c),(-w+c,h),(w-c,h),(w,h-c)]]
  def form(rows,cap):
   self.loft([line(*r[:-1]) for r in rows],[r[-1] for r in rows[1:]],cap)
  form([(3,0,0,2.11,2.01,.69,0),(9,0,0,2.13,2.17,.67,BLACK),(14,0,0,1.97,2.02,.67,TITAN),(18,0,0,1.63,1.66,.41,SEAM),(49,0,0,1.27,1.29,.37,TITAN),(57,0,0,1.24,1.27,.37,SEAM),(58,0,0,1.29,1.29,.43,TRIM)],BLACK)
  form([(1.32,0,-.26,2.34,2.09,.73,0),(4.21,0,-.24,2.96,2.62,.83,TRIM),(8.2,0,-.26,3.14,2.71,.94,IVORY),(13.38,0,-.32,2.87,2.54,.78,IVORY),(16.11,0,-.27,2.49,2.28,.69,TRIM),(16.57,0,-.25,2.31,2.16,.66,TITAN)],SEAM)
  P=self.panel
  P(0,8.7,2.05,1.41,4.21,.46,TITAN,.65,.096,TRIM,axis=f)
  P(0,7.25,2.455,1.28,2.31,.14,IVORY,.46,.041,axis=f)
  P(0,10.33,2.45,1.27,.54,.157,RUST,.18,.041,axis=f)
  for j in range(3):P(0,11.46+j*.55,2.45,.86,.14,.126,SEAM,.09,.036,axis=f)
  for j in range(4):
   y=16.8+1.21*j
   form([(y,0,0,1.75,1.76,.45,0),(y+.19,0,0,1.97,1.99,.56,TRIM),(y+.76,0,0,1.97,1.99,.56,TRIM if j!=1 else BRASS),(y+.93,0,0,1.75,1.76,.45,SEAM)],SEAM)
  # Broken porcelain flanges leave the luminous line below the top rims.
  for a,c in [(21.5,28.68),(28.94,44.72),(44.98,50.35)]:
   for sign in (-1,1):
    def edge(y,off,m):
     w=1.93-.016*(y-21)
     return (y,sign*(w*.61),.29,w*.39-off,w-.11-off,.32,m)
    form([edge(a,.135,0),edge(a+.23,0,TRIM),edge(c-.23,0,IVORY if sign>0 else TRIM),edge(c,.135,TITAN)],SEAM)
   P(0,(a+c)/2,1.21,.54,(c-a)/2-.12,.54,BLACK,.18,.065,axis=f)
   P(0,(a+c)/2,1.7,.24,(c-a)/2-.36,.117,BLUE if a>25 else ICE,.12,.028,axis=f)
   def flank(u,t,h):return f(1.93-.016*(t-21)+h,t,u)
   P(.13,(a+c)/2,-.11,.435,(c-a)/2-.56,.186,TITAN,.24,.052,SEAM,axis=flank)
   P(.13,(a+c)/2,.044,.218,(c-a)/2-.76,.089,BLACK,.14,.023,axis=flank)
   P(.13,(a+c)/2,.11,.092,(c-a)/2-.95,.042,BLUE,.065,.011,axis=flank)
   for t in (a+1.01,c-1.01):P(.13,t,.104,.194,.21,.067,BRASS,.042,.018,axis=flank)
  form([(50.48,0,0,1.54,1.51,.49,0),(51.06,0,0,1.88,1.81,.58,TRIM),(52.33,0,0,1.88,1.81,.58,TITAN),(52.57,0,0,1.84,1.78,.57,RUST),(56.92,0,0,1.65,1.6,.52,IVORY),(58.72,0,0,1.55,1.53,.48,TRIM),(59.02,0,0,1.4,1.38,.47,TITAN),(59.02,0,0,1.09,1.06,.36,TRIM),(58.27,0,0,.96,.92,.31,BLACK),(58.22,0,0,.71,.68,.25,BLUE)],ICE)
 def wing(self,d):
  self.group('双联副炮 '+('左' if d<0 else '右'))
  x=d*[20.2,21.23,18.48][(self.i-5)%9]
  y=-15.7
  P=self.panel
  self.roundel(lambda u,v,h:(x+u,y+v,h),[(13.86,5.49,0),(14.31,5.76,TRIM),(14.65,5.76,TITAN),(14.78,5.47,TRIM),(14.82,5.06,BLACK),(15.34,4.97,SEAM),(15.54,5.27,TRIM),(15.85,5.21,TITAN)],SEAM,40)
  self.shield(x,y,[(15.59,4.3,5.9,4.43,3.88,1.55,0),(16.21,5.21,6.67,4.88,4.21,1.62,TRIM),(18.69,5.19,6.33,4.74,4.21,1.74,TITAN),(20.48,4.19,5.11,3.89,3.47,1.4,IVORY),(20.7,3.97,4.88,3.62,3.24,1.28,TRIM)],IVORY)
  P(x,y-1.09,20.61,2.62,3.31,.23,TITAN,.8,.063)
  P(x,y-.17,20.8,2.36,2.09,.16,TRIM,.71,.044)
  P(x,y-1.49,20.92,2.27,.41,.11,RUST,.16,.031)
  def rear(u,v,h):return (x+u,y-6.67+.137*v-h,16.21+v+.137*h)
  P(0,1.25,-.074,2.92,.74,.225,SEAM,.31,.061,TRIM,axis=rear)
  for j in range(5):P((j-2)*1.03,1.25,.108,.36,.46,.171,TITAN if j!=2 else BRASS,.161,.048,axis=rear)
  for j in range(3):P(x,y-3.71+j*.452,20.8,1.68,.108,.154,BLACK,.077,.034)
  self.roundel(lambda u,v,h:(x+d*h,y+u,17.89+v),[(4.11,1.8,0),(5.18,2.01,SEAM),(5.49,1.76,TRIM),(5.49,1.39,TITAN),(5.37,1.24,BLACK),(5.65,1.02,TRIM),(5.69,.63,SEAM)],RUST,24)
  for k in [-1,1]:
   xc=x+k*1.79
   self.spine([(y+t,xc,18.03,w,h) for t,w,h in [(2.36,1.29,1.51),(4.86,1.56,1.63),(7.41,1.48,1.46),(9.41,1.14,1.13)]],TITAN,.59,TRIM)
   P(xc,y+6.15,19.29,.77,1.54,.36,IVORY,.29,.073)
   self.roundel(lambda u,v,h:(xc+u,y+h,18.04-v),[(8.87,1.04,0),(9.5,1.13,SEAM),(10.17,1.13,TRIM),(10.27,.89,SEAM),(11.14,.89,BRASS),(11.34,1.03,TRIM),(12.03,1.03,TITAN),(12.25,.88,TRIM),(18.82,.74,TITAN),(19.35,1.02,TRIM),(21.62,1,SEAM),(22.48,.89,TRIM),(22.48,.66,TITAN),(21.92,.56,BLACK),(21.81,.41,BLUE)],ICE,16)
   for t in (13,17.48):
    self.strut((xc,y+t,18.04),(xc,y+t+.29,18.04),.91,TRIM,16)

def serial(p,n,x0,y0,h,plane,idx):
 for j,ch in enumerate('%02d'%n):
  for c in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(ch)]:
   u,v,w,d=dict(a=(.21,.37,.38,.085),b=(.41,.19,.088,.31),c=(.41,-.19,.088,.31),d=(.21,-.37,.38,.085),e=(.01,-.19,.088,.31),f=(.01,.19,.088,.31),g=(.21,0,.38,.08))[c]
   if ch=='1':u=.21
   p.panel(x0+(u+j*.63-.526)*h,y0+v*h,0,w*h*.5,d*h*.5,.031,idx,.028,.009,axis=plane)


# The whole weapons cluster now sits over the aft third, clear of the foredeck.
class SternHalo(Halo):
 def vertex(self,p):
  x,y,z=p
  if self.zone==2:
   # Aft command pedestal, broad rear edge sitting across the old ID hatch.
   return super().vertex((1.09*x,-36.8+.87*y,22.6+1.13*(z-21.25)))
  if self.zone in (3,4):
   # Short, level paired emitters. End the casing before it reaches the old bridge.
   return super().vertex((1.09*x,-36.8+.536*y,22.55+1.1*(z-22.62+.194*y)+.012*y))
  if self.zone in (6,7):
   center=[20.2,21.23,18.48][(self.i-5)%9]
   seat=[21.3,21.4,24.3][(self.i-5)%9]-(.65 if self.i>10 else 0)
   return super().vertex((math.copysign(seat+.927*(abs(x)-center),x),-42.15+.92*(y+15.7),z-.79))
  return super().vertex(p)
 def crown(self):
  super().crown()
  self.group('后甲板与舰号')
  P=self.panel
  self.shield(0,-37,[(9.61,12.63,22.6,20.7,8.89,3.01,0),(13.98,13.05,19.61,19.8,9.49,3.75,TITAN),(14.27,12.92,19.31,19.46,9.25,3.64,TRIM),(15.42,11.83,16.82,17.67,8.81,3.25,TITAN),(15.77,11.34,16.18,17.12,8.53,3.11,SEAM)],TITAN)
  for d in (-1,1):
   P(d*10.68,-41.52,15.49,.53,6.51,.49,SEAM,.39,.091,TRIM)
   for j in range(6):P(d*10.68,-46.39+1.63*j,15.92,.32,.51,.196,TRIM if j!=1 else BRASS,.14,.056)
  # The serial is repeated on a raked transom, behind the new pedestal.
  def ramp(x,y,z):return (x,y,13.61+.165*(y+60)+z)
  P(0,-59.1,-3.48,10.78,8.44,3.52,TITAN,2.12,.238,TRIM,axis=ramp)
  P(0,-59.53,-.07,9.78,7.32,.34,SEAM,1.81,.088,axis=ramp)
  P(0,-59.63,.21,9.52,6.96,.33,TITAN,1.76,.075,TRIM,axis=ramp)
  P(0,-60.36,.48,7.43,4.64,.31,IVORY,1.21,.094,axis=ramp)
  serial(self,self.i+1,0,-60.36,8.47,lambda x,y,z:ramp(x,y,z+.782),SEAM)
  P(0,-54.85,.492,7.43,.59,.294,RUST,.23,.058,axis=ramp)
  for d in (-1,1):
   P(d*8.41,-60.36,.49,.4,4.52,.27,SEAM,.27,.068,axis=ramp)
   for j in (-1,1):P(d*8.41,-60.36+j*3.16,.7,.23,.66,.19,TRIM,.14,.054,axis=ramp)
  for d in (-1,1):self.wing(d)
 def build(self):
  self.crown()
  faces=[face for face in self.bm.faces if any(k>=2 for k in face.verts[0][self.layer].keys())]
  bmesh.ops.recalc_face_normals(self.bm,faces=faces)
  assert all(f.calc_area()>1e-7 and all(e.is_manifold for e in f.edges) for f in faces)
  print(self.o.name,len(faces),'new faces',flush=True)
  self.finish()

class OriginalDeck:
 def setup(self,i):
  self.i=i;self.v=(i-5)%9;self.port=i>10
  self.a=[26.84,28.8,21.17][self.v]
  self.w=[34.9,34.55,43.4][self.v]+(-1.72 if i>10 else .0)
  self.start=[-71.55,-73.1,-72.45][self.v]+(1.14 if self.port else 0.)
  self.up=[-.8,2.62,.68][self.v] *(-.6 if i==14 else 1)
  self.taper=[4.4,2.17,8.1][self.v]
  self.stations=[(self.start,self.w*.87,8.21,-7.68),(self.start+.61,self.w*.91,8.7,-8.05),(self.start+4.7,self.w*.947,9.68,-8.77),(-54,self.w,11.44,-9.52),(-43,self.w*.982,12.17,-10.34),(-26,self.w*.905,12.59,-10.68),(-12,self.a*1.123,12.96,-10.01),(-2,self.a*1.053,13.91,-9.79),(7,self.a*.99,14.11,-9.32),(12.4,self.a*.935,12.18,-8.31)]
 def section(self,t):
  A,C=next(((a,c) for a,c in zip(self.stations,self.stations[1:]) if t<=c[0]),self.stations[-2:])
  u=(t-A[0])/(C[0]-A[0])
  return [a+u*(c-a) for a,c in zip(A[1:],C[1:])]
 def along(self,f,t):
  return t-max(0,min(1,(-t-12)/54))*(self.taper*max(0,(abs(f)-.47)/.53))
 def pt(self,f,t,h=0.):
  w,z,bot=self.section(t);u=abs(f);v=self.up*min(1.,max(0.,(-t-7)/39))
  keys=[(0,z+.39),(.39,z),(.64,z-1.24),(.902,z-5.14+v),(.976,z-6.6+v),(1,z-7.53+v)]
  a,c=next(((l,r) for l,r in zip(keys,keys[1:]) if u<=r[0]),keys[-2:])
  y=self.along(f,t)
  return (w*f,y,a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0])+h)
 def band(self,d,left,right,t0,t1,base,height,mat,edge=9,skew=0):
  # Cladding follows the same breakpoints as the underlying cross sections.
  fs=sorted(set([left,right]+[f for f in [.39,.64,.902,.976] if left+.001<f<right-.001]))
  ts=sorted(set([t0,t0+.168,t1-.168,t1]+[t for t,*_ in self.stations if t0+.19<t<t1-.19]))
  rows=[]
  for j,t in enumerate(ts):
   k=.007 if j in (0,len(ts)-1) else 0;pts=[]
   for f in fs:
    u=f+k if f==left else f-k if f==right else f
    pts.append(self.pt(d*u,t+skew*(f-left),base+height-(.074 if k else 0)))
   pts.extend([self.pt(d*f,t+skew*(f-left),base) for f in fs[::-1]])
   rows.append(pts if d>0 else pts[::-1])
  self.shell(rows,mat,edge)

class Shoulder(SternHalo,OriginalDeck):
 def __init__(self,i):
  SternHalo.__init__(self,i)
  self.setup(i)
  self.anchor=[21.3,21.4,24.3][self.v]-(.65 if self.port else 0)
  self.titan=TITAN;self.lip=TRIM;self.porcelain=IVORY;self.ox=RUST
  self.strip()
  self.old=len(self.bm.faces)
 def strip(self):
  # Reconstruct the original DC wing-panel islands, compare their coordinates,
  # and remove only these cladding islands from this hull.
  from collections import Counter
  expected=Counter()
  def key(p):return tuple(round(x,4) for x in p)
  def record(rows,*args):
   expected.update(key(self.ax@Vector(q)) for row in rows for q in row)
  self.shell=record
  for d in [-1,1]:
   for row in (0,1):
    lo,hi=(.424,.633) if row==0 else (.649,.889)
    if row==0:blocks=[(self.start+1.96,-58.31,24),(-58.15,-48.67,self.lip),(-48.53,-32.52,self.titan)]
    else:blocks=[(self.start+2.11,-53.81,self.lip),(-53.67,-49.64,self.ox),(-49.57,-47.91,self.porcelain),(-47.82,-44.74,self.ox),(-44.6,-25.74,self.titan)]
    for a,c,slot in blocks:
     self.band(d,lo,hi,a,c,-.27,.499,slot,9,-2.8)
     if c-a>8:
      for t in [a+.84,c-.96]:self.band(d,lo+.031,lo+.066,t,t+.33,.211,.141,9,3,-2.8)
   t=-42.53 if self.v!=1 else -41.48
   self.band(d,.695,.85,t,t+9.81,.049,.359,41,25,-2.8)
   for k in range(6):
    ty=t+.96+1.429*k
    self.band(d,.712,.83,ty,ty+.754,.324,.326,self.lip,9,-2.8)
  del self.shell
  old=[v for v in self.bm.verts if 1 in v[self.layer] and key(v.co) in expected]
  assert Counter(key(v.co) for v in old)==expected,(self.i,len(old),sum(expected.values()))
  oldset=set(old)
  assert all(e.other_vert(v) in oldset for v in old for e in v.link_edges)
  bmesh.ops.delete(self.bm,geom=old,context='VERTS')
  print(self.i+1,'replaced cladding',len(old),flush=True)
 def crown(self):
  super().crown()
  for d in [-1,1]:
   self.group('翼面过渡 '+('左' if d<0 else '右'))
   self.shoulder(d)
 def shoulder(self,d):
  # Restore the two DC skin courses and continue the fleet livery below
  # the flat rear return. Both courses use the same rake at the break.
  for lane,(left,right,end) in enumerate([(.424,.633,-32.52),(.649,.889,-25.74)]):
   def tile(a,c,m,base=-.266,height=.502,l=left,r=right):
    self.band(d,l,r,a-2.8*(l-.424),c-2.8*(l-.424),base,height,m,SEAM,-2.8)
   back=self.start+2.12
   tile(back,-59.9,TITAN if lane==1 else TRIM)
   tile(-59.77,-56.64,RUST)
   tile(-56.57,-55.07,IVORY)
   tile(-55,-51.89,RUST)
   tile(-51.73,-33.32,TITAN)
   if lane==1:tile(-33.16,end+.63,TITAN)
   else:tile(-33.17,end,TRIM)
   # Narrow stepped access panels follow the original two planes.
   tile(back+.84,-61.25,SEAM,.181,.176,left+.031,right-.027)
   tile(back+1.05,-61.47,TITAN,.324,.123,left+.039,right-.035)
   for t in (back+1.57,-62.41):
    for f in [left+.055,right-.076]:
     tile(t,t+.37,TRIM,.418,.094,f,f+.021)
   if lane==1:
    tile(-31.95,-28.06,SEAM,.158,.243,.711,.845)
    for j in range(5):
     t=-31.57+j*.674
     tile(t,t+.343,TRIM if j!=3 else BRASS,.35,.218,.722,.834)
  # Local y runs forward, x runs outboard. Each section is a clipped
  # rectangle. All four major facets have constant slopes on each hull.
  ox=self.anchor;oy=-42.15
  def local(x,y,z):return (d*(ox+x),oy+y,z)
  slope=[.492,.475,.907][self.v]-(.044 if self.port else 0)
  def outline(h,inset=0):
   outer=5.72+slope*h-inset
   inside=5.65+.88*h-inset
   back=5.96+1.29*h-inset
   fore=5.99+.898*h-inset
   cut=2.34+.34*h-.55*inset
   return [(-inside+cut,-back),(outer-cut,-back),(outer,-back+cut),
           (outer,fore-cut),(outer-cut,fore),(-inside+cut,fore),
           (-inside,fore-cut),(-inside,-back+cut)]
  def course(profile,top):
   self.loft([[local(u,v,z) for u,v in outline(h,ins)] for z,h,ins,m in profile],
             [r[3] for r in profile[1:]],top)
  # The root flares to hull level. A step and an exposed steel bevel trace
  # the same octagon, with the round inset carried only on the top face.
  course([(5.91,7.06,.16,TITAN),(6.11,6.89,0,TITAN),
          (12.27,.73,0,TITAN),(12.53,.47,.072,TRIM),
          (12.58,.42,.161,SEAM),(12.73,.27,.162,BLACK),
          (12.81,.19,.035,TRIM),(13.04,0,.064,TITAN),
          (13.18,0,.22,TRIM)],TITAN)
  # Return of the sheet at the centerline is buried below the original
  # bridge. Keep service markings on the visible flat faces only.
  P=self.panel
  def side(u,t,h):
   return local(5.72+slope*t+h,u,13-t+slope*h)
  depth=[3.61,1.82,2.64][self.v]
  yc=.898+depth/2
  P(.03,yc,-.128,3.46,depth/2,.176,SEAM,.52,.049,TRIM,axis=side)
  P(.03,yc,.014,3.21,depth/2-.146,.12,TITAN,.38,.038,TRIM,axis=side)
  P(-.45,yc,.112,2.34,depth/2-.32,.104,BLACK,.28,.035,SEAM,axis=side)
  for k in range(6):
   P(-2.33+k*.746,yc,.19,.188,depth/2-.485,.166,TRIM if k!=1 else BRASS,.118,.046,axis=side)
  for h in [-.23,.23]:
   P(2.48,yc+h,.101,.379,.082,.092,IVORY if h>0 else RUST,.058,.029,axis=side)
  # Low satin-metal aft hatch, inset key and paired catches.
  def stern(u,t,h):
   t=.838+(t-.922)*.546
   return local(u,-5.96-1.29*t-h,13-t+1.29*h)
  P(.1,1.56,-.117,3.81,.638,.163,SEAM,.237,.044,TRIM,axis=stern)
  P(.1,1.56,.021,3.55,.512,.097,TRIM,.18,.03,TITAN,axis=stern)
  P(-.33,1.56,.098,1.93,.243,.069,TITAN,.123,.019,axis=stern)
  P(-1.47,1.56,.15,.515,.162,.061,RUST,.06,.018,axis=stern)
  for k in [-1,1]:
   P(.1+2.97*k,1.56,.098,.233,.254,.106,SEAM,.122,.031,axis=stern)
   P(.1+2.97*k,1.56,.183,.132,.159,.079,BRASS,.062,.021,axis=stern)
  # The four corner keepers follow the bevel flats, away from the round seat.
  self.roundel(lambda u,v,h:local(u,v,h),[(12.93,5.27,0),(13.24,5.34,SEAM),(13.315,5.2,TRIM),(13.32,4.97,BLACK)],BLACK,40)
  for k in (-1,1):
   for j in (-1,1):
    def tab(u,v,h):
     return local(k*(4.04+.707*(u+v)),j*(4.12+.707*(v-u)),h)
    P(0,0,13.121,.928,.246,.138,SEAM,.14,.037,TRIM,axis=tab)
    for q in [-1,1]:P(q*.588,0,13.223,.134,.134,.094,TRIM,.082,.032,axis=tab)
for idx in (5,6,7,14,15,16):Shoulder(idx).build()
s['修订说明']='三体舰队 · 攻击舰后甲板副炮翼面采用切角金属装甲、分层嵌板和直线红白识别带。'


import sys, numpy as np
def preview(mode):
    quick=mode=='draft'
    s.frame_set(820)
    cam=b.data.cameras.new('LE inspection')
    ob=objects.new('LE inspection',cam)
    s.collection.objects.link(ob)
    s.camera=ob
    cam.clip_start=100
    cam.clip_end=1.5e8
    cam.sensor_width=36
    cam.sensor_fit='HORIZONTAL'
    cam.dof.use_dof=False
    ob.rotation_mode='QUATERNION'
    s.render.resolution_percentage=60 if quick else 100
    s.render.use_motion_blur=False
    s.cycles.samples=6 if quick else 36
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'
    shots=[
      (6,(173,-227,87),(0,0,5),-10,'Aft',0),
      (6,(122,-144,88),(19,-43,13),-7,'Joint',43),
      (7,(168,244,126),(0,1,4),-5,'Bow',0),
      (8,(152,121,118),(0,-34,13),-8,'Detail',79),
      (15,(103,-12,304),(0,0,5),-2,'Deck',0),
      (16,(-135,-220,153),(0,0,5),4,'Port',0),
      (17,(146,135,57),(0,0,4),-5,'Low',0)]
    for n,eye,at,roll,label,width in shots[:(3 if quick or mode=='before' else 7)]:
        if 'only17' in sys.argv and n!=17:continue
        ship=vessels[n-1]
        for obj in s.objects:
            if obj.type=='MESH' and obj.parent:obj.visible_camera=obj==ship
        vec=Vector(eye)
        target=axes(n-1)@Vector(at)
        ob.location=ship.matrix_world.translation+vec*S
        ob.rotation_quaternion=((target-vec).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_quaternion()
        b.context.view_layer.update()
        v=ship.data.vertices
        pts=np.empty(len(v)*3,np.float32)
        v.foreach_get('co',pts)
        local=(pts.reshape((-1,3))@np.array(ship.matrix_world.to_3x3()).T+np.array(ship.matrix_world.translation)-np.array(ob.location))@np.array(ob.rotation_quaternion.to_matrix())
        uv=-local[:,:2]/local[:,2:]
        mn=uv.min(0)
        mx=uv.max(0)
        ctr=(mn+mx)/2
        scale=min(.906/(mx[0]-mn[0]),.475/(mx[1]-mn[1]))
        if width:scale=(vec-target).length/width;ctr=(0,0)
        label=label+('%02d'%n)
        path=Path('LE-'+label+'.json')
        if mode in ('before','final','draft') and label!='Joint06':
            info=json.loads(Path('LC-'+label+'.json').read_text())
            if mode=='final':path.write_text(json.dumps(info,indent=2))
            cam.lens=info['lens']
            cam.shift_x,cam.shift_y=info['shift']
        else:
            cam.lens=scale*36
            cam.shift_x=ctr[0]*scale
            cam.shift_y=ctr[1]*scale
            if not quick:
                path.write_text(json.dumps(dict(id=n,lens=cam.lens,position=list(ob.location),rotation=list(ob.rotation_quaternion),shift=[cam.shift_x,cam.shift_y],object=ship.name,frame=s.frame_current),indent=2))
        s.render.filepath=os.path.abspath(('LE-' if mode=='final' else 'LE-'+mode+'-')+label+'.png')
        print('FRAMING',s.render.filepath,round(cam.lens,3),flush=True)
        b.ops.render.render(write_still=True)
mode=sys.argv[-1]
if mode=='final':
    stepsave('LE')
if mode in ('final','draft','before'):preview(mode)
