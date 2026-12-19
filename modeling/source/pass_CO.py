selection=["escort","strike","wide"]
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
def coat_ship(i,slot,color,factor,metal,rough):
 ob=vessels[i];assert ob!=mother
 m=ob.data.materials[slot].copy();ob.data.materials[slot]=m;m.name='三体舰队 · %02d 局部合金 %02d'%(i+1,slot)
 q=bs(m);nt=m.node_tree;ln=nt.links.new
 q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.276
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=factor;mix.inputs[2].default_value=(*color,1)
 base=q['Base Color']
 if base.is_linked:ln(base.links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=base.default_value
 ln(mix.outputs[0],base)
 rr=q['Roughness']
 if rr.is_linked:
  remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs[3].default_value=rough-.064;remap.inputs[4].default_value=rough+.105
  ln(rr.links[0].from_socket,remap.inputs[0]);ln(remap.outputs[0],rr)
 else:rr.default_value=rough
 for nd in nt.nodes:
  if nd.bl_idname=='ShaderNodeTexVoronoi' and nd.feature=='DISTANCE_TO_EDGE':
   for l in nd.outputs['Distance'].links:
    if l.to_node.bl_idname=='ShaderNodeValToRGB':
     e=l.to_node.color_ramp.elements[0];e.color=(.93,.93,.93,1)
 return m
def survey(name,i,offset,target,focal):
 c=b.data.cameras.new(name);ob=objects.new(name,c);s.collection.objects.link(ob);ob.parent=fleet
 ob.location=vessels[i].location+Vector(offset);ob.rotation_euler=(Vector(target)-Vector(offset)).to_track_quat('-Z','Y').to_euler()
 c.lens=focal;c.clip_start=125;c.clip_end=6e7
 c.dof.use_dof=True;c.dof.focus_distance=(Vector(offset)-Vector(target)).length*S;c.dof.aperture_fstop=4.2
survey('Escort inspection',2,(206,-172,107),(0,-5,3),48)
survey('Strike inspection',7,(196,-118,131),(0,-12,0),43)
survey('Watch inspection',20,(201,-147,126),(0,-3,14),47)
s['镜头说明']+=' Escort inspection、Strike inspection、Watch inspection 分别检查护卫、攻击和预警舰。'

def cruisers():
 for i in (1,2,3,4,10,11,12,13):
  p=Yard(i);B=p.spine;P=p.panel;T=p.strut
  v=(i-1)%4;shift=(i%3)*2
  coat_ship(i,8,(.116,.136,.154),.48,.582,.398)
  coat_ship(i,13,(.165,.175,.179),.26,.531,.417)
  coat_ship(i,0,(.259,.268,.274),.41,.651,.366)
  for sg in (-1,1):
   # Paired shoulder chines clad around the coolers with a dark band under each lip.
   def profile(stations,mat,k=.46,edge=None):
    B([(y,sg*x,z,w,h) for y,x,z,w,h in stations],mat,k,edge)
   ext=(4.9,0,1.1,5.8)[v]
   profile([(-93,23,2,2.9,1.7),(-78,26+ext,2,7.84,7.4),(-59,26+ext,2.9,8.51,7.41),(-30,24+ext,2.4,8.4,7.3),(-19,23+ext*.77,2.4,7.32,6.36),(13,17,2,4.22,4.1)],9,.64)
   profile([(-92+shift,23,4,3,1.2),(-78,26+ext,7.7,8.69,2.3),(-68,26+ext,9.24,8.37,2.7),(-54,26+ext,9.56,8.32,2.42),(-48,25+ext,9.3,7.8,2.12)],24,.66,8)
   profile([(-47,25+ext,9.2,7.74,2.01),(-33,24+ext,9.61,7.23,2.25),(-18,23+ext*.7,9.38,6.4,2.44),(10+shift,18.1,7.4,5.66,1.43),(42,12.8,5.31,2.42,.84)],0 if v in (0,2) else 24,.56,13)
   profile([(-81,26+ext,-2.4,6,2.81),(-76,26+ext,-3,8.6,2.67),(-56,26+ext,-4,8.92,2.51),(-30,24+ext,-4.6,8.2,2.16),(19,17,-4.6,4.92,1.9),(59,10,-2.6,2,.71)],13,.68)
   # Recessed radiator cassettes. Outboard glazing follows the taper.
   P(sg*(26+ext),-61.7,11.67,4.83,5.7,.52,34,.73,.142)
   for j in range(6):
    P(sg*(26+ext),-66.13+1.76*j,12.11,4.04,.53,.42,20 if j!=2 else 3,.34,.124)
   for j,y in enumerate([-73,-71.4,-69.6]):
    P(sg*(26+ext),y,11.29,5.5,.57,.5,32 if j!=1 else 17,.33,.111)
   for y in [-75,-55]:
    P(sg*(34.5+ext),y,1.8,.66,.89,4.22,21,.37,.29)
   P(sg*(34.38+ext),-64.5,2.95,.39,8.46,1.94,34,.31,.14)
   for j in range(5):
    P(sg*(34.74+ext),-70.67+j*3.04,3.48,.09,1.1,.43,28 if (i+j)%4 else 3,.065,.044)
   P(sg*(34.5+ext),-64.5,4.76,.93,9.13,.65,24,.65,.182)
   # Ventral bridge fairing under the forward spine
   profile([(-18,11,-6,4,2),(2,13,-8,6,3.4),(25,10,-8,5.12,3.61),(42+shift,7.38,-6.3,4.7,2.8),(77,4,-2,2.7,.94)],25,.67,8)
  p.finish()
cruisers()
def cutters():
 for i in (5,6,7,14,15,16):
  p=Yard(i);P=p.panel;B=p.spine
  v=(i-5)%9
  coat_ship(i,8,(.072,.088,.109),.67,.49,.437)
  coat_ship(i,0,(.177,.206,.229),.68,.54,.397)
  coat_ship(i,13,(.162,.169,.171),.36,.51,.452)
  for d in (-1,1):
   end=(27,36,52)[v]
   z=(-3,12,6)[v]
   def profile(rows,m,k=.55,edge=None):B([(y,d*x,h,w,t) for y,x,h,w,t in rows],m,k,edge)
   profile([(-78,end,z,2.41,1.13),(-68,end-4,z,4.8,2.69),(-51,end-9,z*.73+2,6.48,3.37),(-27,22,6.5,7.7,3.48),(3,14,6.9,6.15,3),(30,10,5.9,3.94,2.1),(53,6,4,2,.86)],25,.65,13)
   profile([(-65,end-5,z+2,2.48,1.14),(-51,end-9,z*.73+4.86,4.12,1.22),(-27,22,9.52,5.08,1.61),(-13,18.3,9.7,4.62,1.29),(5,14,9.68,3.7,.95),(35,9.1,7.28,1.9,.68)],30 if i in (6,7,14) else 0,.56,8)
   for u in range(3):
    y=-25+u*2.67
    profile([(t,22-(t+27)*.264,11.08,3.9,.147) for t in (y,y+1.86)],32 if u!=1 else 17)
   profile([(-50,17,-3,3.3,1.13),(-34,16,-5.5,4.73,2.11),(19,10,-5,4.39,3.36),(59,6,-2,1.7,.94)],24,.6)
   P(d*22.1,-53,3.42,3.34,6.64,2.22,9,.9,.48)
   P(d*22.1,-53,5.56,2.53,5.73,.72,41,.77,.16)
   for j in range(5):P(d*22.1,-57.4+j*2.18,6.21,2.17,.63,.61,0 if j!=1 else 3,.32,.18)
  p.finish()
cutters()
# end CO
