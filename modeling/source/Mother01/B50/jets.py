from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
obj=find('01','分瓣陶瓷环')
v=np.array([tuple(obj.matrix_local@p.co) for p in obj.data.vertices])
for x in [169,202]:
    for z in [-12,12]:
        a=v[(abs(v[:,0]-x)<15)&(abs(v[:,2]-z)<11.99)]
        R=np.linalg.norm(a[:,[0,2]]-[x,z],axis=1)
        print(x,z, a.min(0),a.max(0),np.percentile(R,[0,25,50,75,100]))
        print([ (i,round(float(q[:,1].min()),3),round(float(q[:,1].max()),3)) for i in range(6,13) if len(q:=a[(R>i)&(R<=i+1)])])
        print('outer',[(round(float(a[j,1]),3),round(float(R[j]),2)) for j in np.argsort(a[:,1])[0:128:20]])
