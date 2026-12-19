# Service trunk slopes continuously from transom to the bridge heel.
def dz(y):return val(B,y)[1]
def cpt(x,y,h):return V((x,y,dz(y)+h))
def cowl(table,m,returnmat=side):
 rings=[]
 for y,x,w,z in table:
  rings.append([cpt(x+i*w*.5,y,h*z) for i,h in [(-1,-.4),(-1,.34),(-.7,.92),(-.61,1),(.65,1),(.96,.46),(1,.32),(1,-.4)]])
 loft(rings,[dark,returnmat,m,m,returnmat,graph,matt,dark])
cowl([(-273,0,8,1),(-254,0,10,1.8),(-223,0,11.5,2.93),(-211,0,14,4),(-189,0,19,7.7),(-170,0,23,7.2)],field)
cowl([(-266,-9,5,1.7),(-258,-9.7,8.6,2.3),(-235,-11.2,9.1,3.1),(-231,-11.4,7.4,2.3)],slate)
cowl([(-253,10.6,8,2.19),(-238,10.9,10.75,3.24),(-210,14.4,12.5,4.32),(-196,16.8,14.1,5.09),(-178,17.5,14.4,4.9)],alloy)
cowl([(-211,-15.5,12.3,3.7),(-201,-16.2,13,5),(-175,-17,14,6.1)],side)
for sg,y,t,x1,x2 in [(-1,-232,-209,11,14.5),(1,-271,-251,7.95,10.81)]:
 for i,(offset,r,m) in enumerate([(-2,.71,slate),(-.26,.59,bronze),(1.45,.87,brass),(2.66,.23,alu)]):
  def pos(k,h=0):
   return cpt(sg*(x1+(x2-x1)*k+offset),y+k*(t-y),1.29+h)
  pts=[pos(-.058,-2),pos(.026),pos(.254),pos(.724),pos(.923),pos(1.061,-.92)]
  tube(pts,r,m,16)
  for k in [.16+i*.023,.834-i*.024]:
   rod(pos(k-.021),pos(k+.021),r*1.22,matt,16)
   rod(pos(k+.021),pos(k+.032),r*1.16,silver,16)
 for k in ([.38,.63] if sg<0 else [.58]):
  q=cpt(sg*(x1+(x2-x1)*k),y+k*(t-y),2.37)
  rim(q,X*7.74,Y*1.15,Z*.436,graph,.16)
  for a in [-1,1]:
   o=q+X*3.58*a
   rod(o-Z*2.83,o+Z*.55,.342,side,10)
   rod(o+Z*.55,o+Z*.68,.24,alu,8)
for sg in [-1,1]:
 for dx,r,m in [(0,.391,graph),(1.03,.287,brass)]:
  pts=[cpt(sg*(x+dx),y,z) for x,y,z in [(9,-273,-.6),(11.6,-268,.93),(15.9,-244,1.32),(18.8,-225,1.21),(22.9,-211,1.64),(24.4,-197,1.54),(23,-179,.8)]]
  tube(pts,r,m,12)
for pts in [[(0,-271,1.32),(0,-254,1.86),(0,-223,2.99),(0,-211,4.1),(0,-194,7.41)],[(9,-250,2.54),(9.37,-238,3.33),(12.86,-210,4.42),(15,-196,5.26)]]:
 tube([cpt(*p) for p in pts],.107,seam)
for x,y,w,l,offset in [(0,-250,4.46,7,2.16),(0,-222,6.8,10,3.15),(11.1,-228,4,7.4,3.78),(-10,-246,3.14,4.45,2.76)]:
 v=(cpt(x,y+2,0)-cpt(x,y-2,0)).normalized();n=X.cross(v);p=cpt(x,y,offset)
 rim(p-n*.27,X*w,v*l,n*.51,graph,.55)
 rim(p+n*.17,X*(w-.42),v*(l-.44),n*.21,side,.45)
 for dy in (-1,1):
  rim(p+n*.372+v*dy*(l*.5-.76),X*(w*.41),v*.33,n*.18,brass,.08)
end('艉部   /   斜背罩壳与两处管线检查口',.043,aft)
