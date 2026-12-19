from pathlib import Path
def src(n):return Path(n+'.py').read_text(encoding='utf-8-sig')
def out(n,t):Path(n+'.py').write_text(t,encoding='utf-8')
a=src('pass_KA').replace('KA','KB')
def sub(old,new):
 global a
 assert old in a,old
 a=a.replace(old,new)
sub('self.mid=self.radar.location.y','''self.mid=self.radar.location.y
  self.radar['环阵后倾角度']=0.
  for ring in (self.radar,objects['Array.%d'%n]):
   assert ring.rotation_mode=='YXZ'
   ring.rotation_euler.x=0.
   ring.rotation_euler.z=0.''')
sub('保留双环动画','双环后倾 0°，沿舰体纵轴反向旋转')
sub('(.139,.156,.187)','(.112,.131,.162)')
sub('(.256,.281,.317)','(.203,.219,.249)')
sub('(.429,.448,.47)','(.362,.378,.403)')
sub('(.472,.477,.501)','(.408,.416,.44)')
sub('(.46,.043,.013)','(.31,.037,.012)')
sub('(.752,.733,.68)','(.634,.619,.584)')
sub('(.29,.71),(.75,1.21)','(.29,.71),(.81,1.167)')
sub('self.stamp(face,65-5*d,0,5.45,2.03,I)','self.stamp(face,65-5*d,.49,4.43,2.03,I)')
sub('65+4.86*d,.4,.99','65+4.86*d,.49,.76')
sub('0,0,1.61,2.01,I','0,.33,1.16,2.01,I')
sub('for j in range(11):','for j in (0,1,2,4,5,6,7,9,10):')
sub('1.77,1.25,1.12','1.71,1.08,.74')
sub('self.strut(slope(37,9.16,1.8),slope(86,7.16,1.12),.81,L,12)','''self.strut(slope(37,9.16,1.8),slope(86,7.16,1.12),.61,L,12)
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
     ylo=11.81-.049*(y0-36);yhi=11.81-.049*(y1-36)
     def rail(y,v):
      return (k*(33.6-.185*(y-36)-4.21-v*3.4),y,d*(11.07-.046*(y-36)+7.85*v))
     self.strut(rail(y0,0),rail(y1,1),.43,G)
     self.strut(rail(y0,1),rail(y1,0),.34,M)
     self.strut(rail(y0,1),rail(y1,1),.61,A)
     if y0==36:self.strut(rail(y0,0),rail(y0,1),.81,A)
    P(deck,38,k*3.66,.22,1.54,1.11,.69,A)
    P(deck,38,k*3.66,.81,.84,.729,.26,C)''')
sub('for a,w in [(54,2.5)', '''for j,(u,w) in enumerate([(54.68,2.1),(60.93,3.81),(66.92,1.82),(71.3,2.11)]):
    P(flank,u,-6.76,1.93,w,1.06,.32,A,.27,.07)
    P(flank,u,-6.76,2.17,w-.25,.63,.28,M if j!=1 else G)
    if j==1:
     for l in range(5):P(flank,u-2.67+1.33*l,-6.76,2.37,.38,.36,.19,I if l in (1,2,3) else C)
   P(flank,65,4.71,1.89,.094,3.65,.22,A)
   P(flank,65,-5.96,1.89,.094,3.46,.22,A)
   for a,w in [(54,2.5)''')
sub('for j in range(7):self.collar(183','''for k in (-1,1):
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
   for j in range(7):self.collar(183''')
sub('P(rib,(y0+y1)/2,0,.67,(y1-y0)/2,ww,2.04,[M,G,R,M,G][j],1.43,.33,L)','P(rib,(y0+y1)/2,0,.67,(y1-y0)/2,ww,2.04,[G,G,R,M,G][j],.97,.24,M)')
sub('for u in range(3):\n      P(rib,(y0+y1)/2,(u-1)*ww*.396,3.02,(y1-y0)*.302,ww*.135,.56,G)','''if j==3:
      for u in range(9):
       y=y0+3+2.07*u
       P(rib,y,0,3.03,.59,ww*.521,.54,G,.26,.1,M)
     else:
      for u in range(3):
       P(rib,(y0+y1)/2,(u-1)*ww*.396,3.02,(y1-y0)*.302,ww*.145,.41,G if j!=1 else M)
     for e in (-1,1):
      P(rib,(y0+y1)/2,e*ww*.826,2.54,(y1-y0)*.37,.33,.33,A)
      for l in (y0+2.43,y1-2.43):
       self.strut(rib(l,e*ww*.826,2.68),rib(l,e*ww*.826,3.09),.33,L,10)''')
sub('self.strut((x+5*k,-85,z+5*d),(30*k,-45,16*d),1.26,M,10)','''self.strut((x+5*k,-85,z+5*d),(30*k,-45,16*d),1.26,M,10)
    for jy in (-82,-76,-74,-69,-58):
     self.collar(jy,6.29,1.15,A,x,z,32,.18)
    for j in range(3):
     self.strut((x+k*10.05,-127,z+d*(j-1)*1.32),(x+k*10.05,-101,z+d*(j-1)*1.32),.65,M if j==0 else A)
    for u in range(4):
     P(vane,-162+2.88*u,58.6,14.36,.65,1.77,.51,G)
    Q(vane,[(-146,47),(-137,41),(-130,41),(-137,48)],14.19,.54,A,G)
    Q(vane,[(-144,46.5),(-136.7,42),(-132,42),(-137,47)],14.56,.66,M,A)
    for u in (-140,-137,-134):P(vane,u,55.33,15.54,.62,1.13,.38,L)''')
sub('bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces))','''# The narrow ends are drawn down from the root. Keep all layers in the same local frame.
  for v in self.bm.verts:
   x,y,z=v.co
   if y>140:
    f=min((y-140)/100,1.)
    v.co.x=x*(1-.36*f)
    v.co.z=z*(1-.218*f)+math.copysign(f*1.73,z)
   if y>23:v.co.y=23+1.076*(y-23)
   if y<-38:v.co.y=-38+1.145*(abs(y)-38)*(-1)
  bmesh.ops.recalc_face_normals(self.bm,faces=list(self.bm.faces))''')
out('pass_KB',a)
out('assemble_KB',src('assemble_KA').replace('KA','KB').replace('JE','JF').replace("base=src('yard_JF')","base=src('yard_JE')"))
v=src('views_KA').replace('KA','KB').replace('(760,561,-128),(0,33,0),\'\',-5','(830,769,-111),(0,33,0),\'\',-6').replace('(322,155,91),(0,69,0)','(322,155,91),(0,76,0)').replace('out=(\'KB-test-','''if label=='Side':
  cam.type='ORTHO';cam.ortho_scale=S*514;cam.shift_x=0;cam.shift_y=0
 out=('KB-test-''')+"\nproof(20,(800,33,0),(0,33,0),'Side')\n"
out('views_KB',v)
out('verify_KB',src('verify_KA').replace('KA','KB').replace('radians(14)','radians(0)'))
