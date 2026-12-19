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
