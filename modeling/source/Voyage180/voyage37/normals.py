from pathlib import Path
import numpy as np
d=Path(__file__).resolve().parent
mesh=np.load(d.parent/'voyage36/assembly.npy')
# Recompute shared optical normals across the existing molded cover. Keep flat faces intact.
for mat in [24,25]:
 keep=mesh[:,0,9]==mat
 lens=mesh[keep].reshape(-1,10).copy()
 _,ix=np.unique(lens[:,:3],axis=0,return_inverse=True)
 ix=ix.ravel()
 e=lens.reshape(-1,3,10)[:,:,:3].astype(float)
 def norm(n):return n/np.maximum(1e-10,np.linalg.norm(n,axis=-1,keepdims=True))
 w=np.arccos(np.clip(np.sum(norm(np.roll(e,1,axis=1)-e)*norm(np.roll(e,-1,axis=1)-e),axis=-1),-1,1)).ravel()
 v=lens[:,3:6].copy()
 acc=np.zeros((ix.max()+1,3))
 np.add.at(acc,ix,v*w[:,None])
 sm=norm(acc[ix])
 good=(np.sum(sm*v,1)>.76)&(v[:,2]<.99999)
 lens[good,3:6]=norm(sm[good]+v[good]*.09)
 mesh[keep]=lens.reshape(-1,3,10)
np.save(d/'optics.npy',mesh)
