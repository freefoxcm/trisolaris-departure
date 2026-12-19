import numpy as np,json,math,itertools
from pathlib import Path
data=np.load('R7-points.npz')
roster=json.loads(Path('R7-roster-pre.json').read_text(encoding='utf-8'))
x=np.arange(64)*np.pi/64
d=np.stack((np.cos(x),np.sin(x)))
def shrink(p):
 # keep outer points along 3-D directions
 a=np.arange(600)*2.39996323;z=np.linspace(-1,1,len(a));r=np.sqrt(1-z*z)
 q=np.stack((r*np.cos(a),r*np.sin(a),z)).astype('f')
 pt=p[::max(1,len(p)//10000)]
 return pt[np.unique((pt@q).argmax(0))]
xyz={k:np.array(v['offsetKm'])/5 for k,v in roster.items()}
if not Path('R7-tiny.npz').exists():np.savez('R7-tiny.npz',**{k:shrink(data[k]) for k in roster})
cloud=dict(np.load('R7-tiny.npz'))
def check(az,el,r=5700,verbose=True):
 a,e=np.deg2rad([az,el]);u=np.array([-np.sin(a),np.cos(a),0]);w=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);v=np.cross(w,u);A=np.stack([u,v,w]).T
 pts={}
 for k,q in cloud.items():
  p=(q+xyz[k]-[0,440,0])@A
  pts[k]=p[:,:2]/(r-p[:,2:])
 allp=np.concatenate(list(pts.values()));delta=np.ptp(allp,axis=0);scale=min(1650/delta[0],910/delta[1])
 mid=(allp.max(0)+allp.min(0))/2
 if abs(az)==90:mid[0]=0
 ranges={}
 for k,p in pts.items():
  pix=(p-mid)*[scale,-scale]+[960,540]
  vv=pix@d;ranges[k]=(vv.min(0),vv.max(0))
  if verbose==2:print(k,*pix.min(0).round().astype(int),*pix.max(0).round().astype(int))
 gaps=sorted((round(float(np.maximum(l-h2,l2-h).max()),1),i,j) for (i,(l,h)),(j,(l2,h2)) in itertools.combinations(ranges.items(),2))
 if verbose:print(az,el,gaps[:7])
 return gaps
if __name__=='__main__':
 for a,e in [(-90,30),(90,43),(-57,27)]:check(a,e,verbose=2)
