import bpy as b, numpy as np,collections
from pathlib import Path
D=Path(__file__).parent
src=(D/'hangar_scan.py').read_text(encoding='utf8')
exec(src[:src.index("print('parts'")])
G=np.full(len(p),-1,dtype=int)
for v in m.vertices:
 for vg in v.groups:G[v.index]=vg.group
gid=np.full(len(cnt),-1,dtype=int);np.maximum.at(gid,idx,G)
mid=(lo+hi)*.5;rad=(hi-lo)*.5
x,y,z=mid.T;ax=abs(x)
sel=(ax>=174)&(y>=275)&(y<=607)&(hi[:,2]>72.1)&(lo[:,2]>71.8)
for i,g0 in enumerate(o.vertex_groups):print(i,g0.name)
for k in sorted(set(gid[sel])):
 mask=sel&(gid==k)
 print(k,mask.sum(),collections.Counter([(round(a,1),round(d,1)) for a,d in zip(lo[mask,2],hi[mask,2])]).most_common(12))
 for u in np.where(mask&(rad[:,0]>8)&(rad[:,1]>6))[0]:
  print(u,mid[u].round(2),rad[u].round(2))
for k in [(-15,336),(28,590)]:
 a=np.where((ax<=68)&(abs(y-k[1])<45)&(hi[:,2]>72.01)&(lo[:,2]>71.95))[0]
 print('center',k,collections.Counter(gid[a]))
 for u in a[rad[a,0]>10][:10]:print(u,mid[u].round(2),rad[u].round(2),gid[u])
v=sel&(rad[:,0]<8.01)&(rad[:,1]<10)&(gid!=5)
print('small',np.unique(mid[v].round(),axis=0)[:20])
print('side',[(k.name,len(k.data.vertices)) for k in o.children if k.type=='MESH' and k.dimensions.z<9])
