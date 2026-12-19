import bpy as b,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
exec((D/'hangar_scan.py').read_text(encoding='utf8').split('p,idx,lo,hi,cnt=parts(m)')[0])
for ob in [o]+list(o.children):
 if ob.type=='LIGHT' and abs(ob.location.x)<60 and ob.location.z>18 and ob.location.z<58:print('led',ob.name,tuple(round(z,1) for z in ob.location))
 if ob.type!='MESH':continue
 p,idx,lo,hi,cnt=parts(ob.data);p+=np.array(ob.location);lo+=np.array(ob.location);hi+=np.array(ob.location)
 a=((lo[:,0]<57)&(hi[:,0]>-57)&(hi[:,2]>16.71)&(lo[:,2]<59.56)&(lo[:,1]<608)&(hi[:,1]>294)&((lo[:,1]<382.75)|(hi[:,1]>519.25)))
 d=((lo[:,0]<33.1)&(hi[:,0]>-33.1)&(hi[:,2]>57)&(lo[:,2]<76)&(lo[:,1]<598)&(hi[:,1]>304)&((lo[:,1]<378)|(hi[:,1]>524)))
 if (a|d).any():
  print(ob.name,'low',a.sum(),'high',d.sum(),'max components')
  for k in sorted(np.flatnonzero(a|d),key=lambda u:-np.prod(hi[u]-lo[u]))[:6]:print(k,lo[k].round(2),hi[k].round(2))
