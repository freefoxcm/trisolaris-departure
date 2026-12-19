import numpy as np
from pathlib import Path
d=Path(__file__).parent
result={}
for j,ids in [(1,[122,139,137,146]),(-1,[123,138,136,145])]:
 for outer in (True,False):
  lines=[]
  for i in ids[1:3] if outer else [ids[0],ids[3]]:
   m=np.load((d if (d/f'm{i}.npz').exists() else d/'Process')/f'm{i}.npz');p=m['p'];t=m['t']
   lines.append(p[np.vstack([t[:,[i,i-1]] for i in range(3)])])
  a,c=np.concatenate(lines).transpose(1,0,2)
  def cut(pos):
   q=(a[:,1]<pos)!=(c[:,1]<pos)
   return a[q]+(c[q]-a[q])*((pos-a[q,1])/(c[q,1]-a[q,1]))[:,None]
  data=[]
  for t in range(-314 if outer else -295,-17):
   p=cut(t+(357 if j==1 else 302));x=p[:,0].max();z=p[p[:,0]>x-1.45,2]
   data.append([t,x,(z.min()+z.max())*.5,(z.max()-z.min())*.5])
  data=np.array(data)
  for i in range(1,4):
   a=data[:,i]
   a[:]=np.convolve(np.pad(a,4,mode='edge'),np.array([1,2,3,4,5,4,3,2,1])/25,mode='valid')
  print(j,outer,data[::30].round(1))
  result[('outer' if outer else 'inner')+str(j)]=data
np.savez(d/'profiles.npz',**result)
