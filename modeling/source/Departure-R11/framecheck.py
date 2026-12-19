from pathlib import Path
import sys,numpy as np
D=Path(__file__).parent;sys.path.insert(0,str(D))
from cameras import *
cloud=dict(np.load(D.parent/'R7-tiny.npz'))
# optical envelope samples
for k,p in list(cloud.items()):
 cloud[k]=p*np.array([1,.94,.9]) if k=='01' else p
cloud['24']*=1.957;cloud['26']=cloud['24'];cloud['27']=cloud['25']
def view(j,u):
 e,r,l,dist,sx,sy=pose(j,u);scale=l/36
 for k,p in cloud.items():
  q=(p+np.array(origin[k]-e))@np.array(r.to_matrix());q=q[q[:,2]<-5]
  if not len(q):continue
  q=(-q[:,:2]/q[:,2:]*scale-[sx,sy])*[1,-16/9]+[.5,.5]
  a=q.min(0);z=q.max(0)
  if a.max()<=1.06 and z.min()>=-.06:print(k,*(np.array([*a,*z]).round(2)))
for j in [2,4,5,6]:
 for u in [0,.57,1]:
  print(j,u);view(j,u)
