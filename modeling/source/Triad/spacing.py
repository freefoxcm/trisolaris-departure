from pathlib import Path
import json,numpy as np,itertools
D=Path(__file__).parent
signs=np.array(list(itertools.product([-1,1],repeat=3)))
cases=np.array(list(itertools.product(range(580,1161,20),range(1100,1560,20),range(0,201,20))))
cost=np.ones(len(cases))*200
for name in ['Bow','Angle','Stern']:
 dat=json.loads((D.parent/('R3-Fleet-'+name+'.json')).read_text(encoding='utf8'))
 w,x,y,z=dat['rotation']
 M=np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*y*y-2*x*x]])
 cam=np.array([0,440,0])+M[:,2]*dict(Stern=5750,Bow=5400,Angle=6000)[name]
 def rect(p,half):
  a=(p[:,None,:]+signs*half-cam)@M
  xy=(-a[:,:,:2]/a[:,:,2:]*dat['lens']/36-dat['shift'])*[1920,-1920]+[960,540]
  return np.stack([xy.min(1),xy.max(1)],axis=1)
 old=[np.array(o['bbox']) for o in dat['fleet']]
 for d in [-1,1]:
  for pos,ext in [([1240*d,1200,140],[51,112,24]),([840*d,1400,140],[61,101,23])]:
   old.append(rect(np.array([pos]),ext)[0])
 for d in [-1,1]:
  trial=rect(cases*[d,1,1],[89,96,29])
  cost=np.minimum(cost,np.minimum((trial[:,0]-[50,50]).min(1),([1870,1030]-trial[:,1]).min(1)))
  for o in old:
   cost=np.minimum(cost,np.maximum(trial[:,0]-o[1],o[0]-trial[:,1]).max(1))
print(sorted(zip(cost.round(2).tolist(),cases.tolist()),reverse=True)[:4])
print(sorted([(v.tolist(),round(float(c),2)) for v,c in zip(cases,cost) if (v[0] in [640,1040] and v[1]==1820-v[0]//2 and v[2]==140)]))
