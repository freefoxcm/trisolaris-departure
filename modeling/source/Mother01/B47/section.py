from pathlib import Path
import numpy as np
d=Path(__file__).parent
for j,ids in [(1,[122,139,137,146]),(-1,[123,138,136,145])]:
 lines=[]
 for i in ids:
  m=np.load((d if (d/f'm{i}.npz').exists() else d/'Process')/f'm{i}.npz');p=m['p'];t=m['t'];lines.append(p[np.vstack([t[:,[i,i-1]] for i in range(3)])])
 a,c=np.concatenate(lines).transpose(1,0,2)
 def cut(ax,pos):
  q=(a[:,ax]<pos)!=(c[:,ax]<pos)
  return a[q]+(c[q]-a[q])*((pos-a[q,ax])/(c[q,ax]-a[q,ax]))[:,None]
 for t in [-313,-303,-273,-241,-210,-194,-176,-155,-137,-120,-105,-90,-74,-60,-42,-20]:
  p=cut(1,t+(357 if j==1 else 302));x=p[:,0].max();z=p[p[:,0]>x-1.5,2];print(t,'  %.2f %.2f %.2f'%(x,z.min(),z.max()))
 for x in range(170,441,10):
  p=cut(0,x)
  if len(p):
   y=p[:,1].min();z=p[p[:,1]<y+3,2];print('x',x,'%.2f %.2f %.2f'%(y,z.min(),z.max()))
