"""B36, starboard light assembly and conformal hull fittings. All coordinates in R11 units."""
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parent
a=np.memmap(out.parent/'beacon/Mothership_0.bin','<f',mode='r').reshape(-1,3,10)
assert np.allclose(a[998428,0,:3],[388.774,188.885,101.665],atol=.002)
idx=1322540+16*np.arange(22)
rows=a[idx,:2,:3].astype(float)
yy=rows[:,0,1]
def curve(y,k,i):return np.interp(y,yy,rows[:,k,i])
def z(x,y):
 u=(x-curve(y,0,0))/(curve(y,1,0)-curve(y,0,0))
 return curve(y,0,2)*(1-u)+curve(y,1,2)*u
def unit(v):return v/np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))
parts=[]
def add(p,c,n=None):
 p=np.asarray(p).reshape(-1,3,3)
 if n is None:
  n=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None,:]
 parts.append(np.concatenate([p,np.broadcast_to(n,p.shape),np.broadcast_to(c,(*p.shape[:2],4))],-1).astype('f'))
# Material channel 21..28: enamel, bare alloy, rubber inset, emitters, gold, fastener, deck.
titan=(.24,.275,.31,22)
brushed=(.53,.56,.57,22)
ceramic=(.54,.56,.52,21)
paint=(.125,.17,.215,21)
rail=(.064,.087,.118,22)
black=(.012,.019,.026,23)
gasket=(.022,.029,.037,23)
bronze=(.58,.286,.091,26)
screw=(.38,.42,.44,27)
dark=(.038,.052,.073,21)
teal=(.02,.86,.56,24)
ice=(.51,.82,1.,25)
def rect(w,h,r,k=3):
 theta=(np.arange(4)[:,None]+np.linspace(0,1,k+1))*np.pi*.5
 dirs=np.stack([np.cos(theta),np.sin(theta)],-1)
 return ((np.array([[1,1],[-1,1],[-1,-1],[1,-1]])[:,None,:]*([w/2-r,h/2-r]))+dirs*r).reshape(-1,2)
def circle(r,k=20,phi=0):
 t=2*np.pi*np.arange(k)/k+phi
 return np.c_[np.cos(t),np.sin(t)]*r
def loft(x,y,shape,profile,cap=True):
 last=None
 for h,d,c in profile:
  p=shape(d)+[x,y]
  p=np.c_[p,np.full(len(p),h)]
  if last is not None:
   aa,bb=last,p
   qq=np.stack([aa,np.roll(aa,-1,0),np.roll(bb,-1,0),bb],1)
   add(qq[:,[0,1,2,0,2,3]],c)
  last=p
 if cap:
  add(np.stack([p,np.roll(p,-1,0),np.broadcast_to([x,y,h],p.shape)],1),c)
def pad(x,y,w,h,z0,z1,c,r=.04,b=.015,k=2,edge=None):
 r=min(r,min(w,h)*.49);b=min(b,.87*r,(z1-z0)*.85)
 def path(d):return rect(w-d*2,h-d*2,r-d,k)
 loft(x,y,path,[(z0,0,c),(z1-b,0,c),(z1-b*.23,b*.38,edge or c),(z1,b,edge or c),(z1,b+.00015,c)])
def disk(x,y,r,z0,z1,c,k=18,b=.005):
 b=min((z1-z0)*.8,r*.25,b)
 loft(x,y,lambda d:circle(r-d,k),[(z0,0,c),(z1-b,0,c),(z1,b,c)])
def bolt(x,y,h,r=.079):
 disk(x,y,r*1.32,h-.006,h+.008,black)
 disk(x,y,r*1.13,h+.007,h+.021,brushed)
 disk(x,y,r,h+.019,h+.027,rail)
 disk(x,y,r*.87,h+.026,h+.05,screw,6,.009)
 disk(x,y,r*.41,h+.049,h+.051,black,6)
def flange(x,y,w,h,z0,z1,r,b,c,edge):
 loft(x,y,lambda d:rect(w-d*2,h-d*2,r-d,5),
 [(z0,0,c),(z1-.036,0,c),(z1-.01,.016,edge),(z1,.034,edge),(z1,b-.022,c),(z1-.013,b,edge),(z0,b,black)],False)
def housing():
 # Recessed gasket, steel fastening plate, vibration isolator, stepped ceramic shell.
 pad(0,0,3.59,7.38,-.185,.067,gasket,.49,.045,5)
 pad(0,0,3.50,7.27,.064,.138,titan,.45,.039,5,brushed)
 pad(0,0,3.38,7.16,.136,.153,black,.4,.009,5)
 pad(0,0,3.30,7.07,.151,.215,paint,.36,.025,5,titan)
 for s in [-1,1]:
  for y in [-3.05,-1.80,-.32,1.39,3.05]:bolt(s*1.49,y,.215,.079)
  for x in [-1.06,0,1.06]:bolt(x,s*3.38,.215,.064)
 pad(0,0,2.78,6.58,.209,.31,gasket,.38,.032,5)
 pad(0,0,2.73,6.52,.286,.414,ceramic,.38,.048,5,brushed)
 pad(0,0,2.60,6.35,.411,.474,rail,.37,.025,5)
 pad(0,0,2.52,6.22,.47,.65,dark,.35,.046,6,titan)
 # Fins along the flanks, locking bands, front recessed heat exchanger.
 for s in [-1,1]:
  for y in np.arange(-2.45,2.6,.195):
   pad(s*1.272,y,.101,.115,.42,.594,rail,.026,.018,1,titan)
  for y in (-2.74,-.515,2.79):
   pad(s*1.27,y,.235,.285,.375,.721,ceramic,.055,.04,2,brushed)
   bolt(s*1.27,y,.721,.055)
 for i in range(23):
  pad((i-11)*.066,-3.127,.032,.132,.44,.633,titan,.012,.009,1)
 for s in [-1,1]:
  pad(s*.993,-3.082,.34,.171,.428,.685,rail,.05,.025,3,titan)
  pad(s*.993,-3.108,.194,.144,.51,.588,bronze,.032,.011)
 # Main signal optic, sealed by replaceable polished retainer and four guard rails.
 for y,w,h,mat,top in [(1.12,2.25,2.90,teal,1.282),(-1.42,2.26,1.157,ice,1.055)]:
  pad(0,y,w+.16,h+.15,.617,.717,black,.237,.035,4)
  flange(0,y,w+.13,h+.12,.704,.813,.254,.145,titan,brushed)
  pad(0,y,w-.174,h-.182,.68,.831,gasket,.11,.02,4)
  ww=w-.25;hh=h-.245
  loft(0,y,lambda d:rect(ww-2*d,hh-2*d,.22-d,8),[(.809,0,mat),(top-.126,.012,mat),(top-.085,.025,mat),(top-.052,.044,mat),(top-.026,.071,mat),(top-.011,.102,mat),(top-.002,.15,mat),(top,.188,mat)])
  for s in [-1,1]:
   for b in [-1,1]:bolt(s*(w/2-.059),y+b*(h/2-.096),.812,.047)
  # Low louver and silver gasket across the lens foot.
  for end in (-1,1):
   pad(0,y+end*(hh*.5+.008),ww-.20,.049,.81,.871,rail,.02,.016,2,brushed)
   for x in (-.82,.82):
    pad(x,y+end*(hh*.5+.016),.09,.068,.781,.926,brushed,.022,.011,3)
  if mat==teal:
   for j in [-.68,.68]:
    pad(0,y+j,2.21,.062,.82,top+.045,rail,.028,.015,3,titan)
   for s in [-1,1]:
    pad(s*1.035,y,.10,2.48,.79,1.18,rail,.043,.02,3,titan)
    for j in (-.68,.68):
     pad(s*1.045,y+j,.153,.125,.766,1.25,titan,.027,.02)
  else:
   for j in [-.62,.62]:
    pad(j,y,.044,.97,.819,top+.022,titan,.018,.012)
 # Inset warm amber instrument band and service access cover.
 pad(0,-2.52,1.98,.696,.636,.693,black,.116,.022,4)
 for i in range(-4,5):
  pad(i*.179,-2.54,.148,.176,.69,.726,(1.,.31,.048,29),.025,.018)
 for x in (-1.03,1.03):bolt(x,-2.48,.649,.057)
 for y in [-2.338,-2.72]:
  pad(0,y,1.70,.043,.691,.727,titan,.017,.009)
 pad(0,-.564,2.17,.22,.639,.744,titan,.076,.025,2,brushed)
 for x in (-.87,-.52,.52,.87):bolt(x,-.564,.744,.041)
 pad(0,2.862,1.95,.397,.635,.722,paint,.089,.03,3,titan)
 for i in range(-8,9):pad(i*.094,2.861,.054,.284,.719,.736,black,.013,.008,1)
housing()
lamp=np.concatenate(parts);parts.clear()
origin=np.array([390.,192.45,float(z(390.,192.45))])
ex=unit(np.array([1.,0.,.11051]));ez=unit(np.array([-.11051,-.01915,1.]))
basis=np.array([ex,np.cross(ez,ex),ez])
lamp[:,:,:3]=lamp[:,:,:3]@basis+origin
lamp[:,:,3:6]=lamp[:,:,3:6]@basis
# Re-tessellate the curved starboard plating. Smooth the hull continuously across the old broad triangles.
grid=[]
for j in idx[:-1]:
 y0,y1=a[j,0,1],a[j,2,1]
 u=np.linspace(0,1,65)
 def row(y):
  x=curve(y,0,0)*(1-u)+curve(y,1,0)*u
  return np.c_[x,np.full_like(x,y),z(x,y)]
 grid.extend([row(y0),row(y1)])
grid=np.array([grid[0]]+grid[1::2])
ng=unit(np.cross(np.gradient(grid,axis=1),np.gradient(grid,axis=0)))
def strip(grid):
 return np.stack([grid[:-1,:-1],grid[:-1,1:],grid[1:,1:],grid[1:,:-1]],2)[:,:,[0,1,2,0,2,3]].reshape(-1,3,3)
add(strip(grid),(.108,.126,.142,28),strip(ng))
deck=parts.pop()
# Small inlaid hatch lids, raised cable guards, anti-glare baffles.
for x,y,w,h in [(384.52,191.15,2.71,4.46),(382.3,182.9,4.2,3.8),(390,180.75,3.9,4.65),(365.45,184,4.3,6.9),(372,166.35,3.71,6.9),(379.4,174,3.65,2.7),(352,190.66,4.9,5.3)]:
 pad(x,y,w,h,-.095,.031,black,.26,.023,3)
 pad(x,y,w-.095,h-.1,.028,.087,paint,.214,.035,3,titan)
 for s in [-1,1]:
  for b in [-1,1]:bolt(x+s*(w*.5-.223),y+b*(h*.5-.25),.087,.067)
 if x in (384.52,365.45,372):
  pad(x,y,w*.68,h*.605,.084,.105,black,.12,.015)
  for i in range(-7,8):
   pad(x,y+i*h*.037,w*.62,h*.021,.10,.18,rail,.031,.025,1,titan)
 else:
  for b in [-1,1]:
   pad(x+b*w*.264,y,.24,.94,.081,.11,black,.081,.022)
   pad(x+b*w*.264,y,.112,.75,.10,.135,titan,.031,.015)
 # inset service latch and contrasting release tab
 for b in [-1,1]:
  pad(x,y+b*(h*.5-.235),.83,.22,.083,.109,rail,.035,.012)
  pad(x,y+b*(h*.5-.235),.59,.128,.105,.131,titan,.024,.012)
  pad(x+.24,y+b*(h*.5-.235),.082,.103,.13,.14,bronze,.01,.005)
for x,ystart,n in [(386.31,160,6),(375.8,160,6),(359.23,160,6)]:
 for i in range(n):
  y=ystart+i*6.48+3.24
  pad(x,y,.58,6.45,-.18,.05,black,.109,.015,2)
  for s in [-1,1]:
   pad(x+s*.173,y,.144,6.42,.049,.138,rail,.062,.034,2,titan)
  for b in [-2.81,-.21,2.91]:
   pad(x,y+b,.574,.166,.051,.199,titan,.042,.033,2)
   bolt(x,y+b,.198,.044)
for x,y in [(392.14,188.6),(387.87,188.6),(387.87,196.3),(392.14,196.3),(381.49,188.6),(381.49,196.3),(378.91,187.1),(378.91,195.1),(368.5,176.2),(368.5,183.25),(381.75,173.75),(381.75,169.55)]:
 pad(x,y,.41,.41,-.042,.018,black,.091,.009,4)
 pad(x,y,.36,.36,.017,.036,rail,.073,.012,4,titan)
 bolt(x,y,.036,.092)
for x,y in [(383.,167.3),(366.,192.5),(380.,196.85),(354.,179.75),(365.,165.2),(370.5,194.),(352.1,167.9)]:
 disk(x,y,1.166,-.122,.05,black,36,.024)
 disk(x,y,1.096,.049,.142,rail,36,.035)
 disk(x,y,.833,.14,.149,black,36)
 disk(x,y,.763,.147,.184,paint,12)
 for i in range(8):
  a0=i*np.pi/4
  bolt(x+.96*np.cos(a0),y+.96*np.sin(a0),.14,.064)
 for k in [-1,1]:
  pad(x,y+k*.29,.96,.15,.182,.211,black,.058,.012,2)
  pad(x,y+k*.29,.88,.074,.21,.23,titan,.025,.012,2)
fittings=np.concatenate(parts)
p=fittings[:,:,:3];p[:,:,2]+=z(p[:,:,0],p[:,:,1])
q=fittings[:,:,3:6];q[:,:,0]-=.106*q[:,:,2];q[:]=unit(q)
mesh=np.concatenate([lamp,deck,fittings])
np.save(out/'assembly.npy',mesh)
print('lamp',len(lamp),'deck',len(deck),'service',len(fittings),'center',origin,'basis',basis)
