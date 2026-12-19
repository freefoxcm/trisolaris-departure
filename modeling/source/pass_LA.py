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
  # The deep skirt enters the angled wing, under a stepped turntable.
  self.shield(x,y,[(5.72,8.35,18.4,12.88,5.34,3.62,0),(10.76,7.5,14.12,10.12,6.29,3.2,TITAN),(11.37,7.21,13.27,9.83,6.23,3.16,SEAM),(12.51,6.82,10.44,8.6,6.05,2.67,TITAN),(13.8,6.1,8.1,7.3,5.7,2.12,TRIM),(14,5.9,7.9,7.1,5.5,2.04,SEAM)],TITAN)
  def wall(u,v,h):return (x+d*(7.5-.169*v+h),y+u,10.76+v+.17*h)
  P(-4.47,-.52,-.42,4.14,1.42,.57,TITAN,.67,.113,SEAM,axis=wall)
  P(-4.47,-.52,.094,3.68,1.04,.142,BLACK,.39,.042,axis=wall)
  for j in range(7):
   P(-7.44+j*.986,-.52,.21,.254,.82,.208,TRIM if j!=1 else BRASS,.18,.053,axis=wall)
  def skirt(u,t,h):return (x+d*u,y+t,13.69+.334*(t+8.1)-.14*u+h)
  P(1.22,-10.3,-1.06,2.91,3.53,1.18,TITAN,.88,.082,TRIM,axis=skirt)
  P(1.22,-10.3,.075,2.51,3.13,.152,SEAM,.71,.044,axis=skirt)
  P(1.22,-10.3,.183,2.25,2.86,.169,TRIM,.62,.048,axis=skirt)
  P(1.22,-9.38,.314,1.96,.33,.113,RUST,.14,.031,axis=skirt)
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
 def build(self):
  self.crown()
  for d in (-1,1):self.wing(d)
  self.bm.faces.ensure_lookup_table()
  faces=list(self.bm.faces)[self.old:]
  bmesh.ops.recalc_face_normals(self.bm,faces=faces)
  assert all(f.calc_area()>1e-7 and all(e.is_manifold for e in f.edges) for f in faces)
  print(self.o.name,len(faces),'new faces',flush=True)
  self.finish()

if sys.argv[-1]!='before':
 for idx in (5,6,7,14,15,16):Halo(idx).build()
 s['修订说明']='三体舰队 · 六艘攻击舰增设双脊主炮及两侧双联副炮外观。'
