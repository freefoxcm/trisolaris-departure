import numpy as np
from pathlib import Path
def parts(path):
 a=np.load(path);p=a['p'];e=a['edges'];f=a['fm']
 idx=np.arange(len(p))
 u,v=e.T
 for j in range(100):
  old=idx.copy()
  np.minimum.at(idx,u,idx[v]);np.minimum.at(idx,v,idx[u]);idx=idx[idx]
  if np.array_equal(idx,old):break
 assert (idx[u]==idx[v]).all()
 k,inv,count=np.unique(idx,return_inverse=True,return_counts=True)
 lo=np.full((len(k),3),1e4);hi=-lo.copy()
 np.minimum.at(lo,inv,p);np.maximum.at(hi,inv,p)
 mat=np.zeros(len(k),int);mat[inv[f[:,0]]]=f[:,1]
 return p,idx,k,inv,count,lo,hi,mat
if __name__=='__main__':
 p,idx,k,inv,count,lo,hi,mat=parts('Supply-B46/Supply.npz')
 for i,j in enumerate(k):
  if lo[i,1]<-107 and hi[i,0]>0 and (count[i]>40 or hi[i,1]-lo[i,1]>8 or lo[i,1]<-117):
   print('%6d %4d %2d'%(j,count[i],mat[i]),' '.join('%6.2f'%q for q in [*lo[i],*hi[i]]))
