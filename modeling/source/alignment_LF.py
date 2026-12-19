from pathlib import Path
import numpy as np
exec(Path('yard_LF.py').read_text(encoding='utf8').split('def align_art(')[0])
from mathutils.bvhtree import BVHTree
result={}
def pts(mesh):
 data=np.empty(len(mesh.vertices)*3,np.float32)
 mesh.vertices.foreach_get('co',data)
 return data.reshape(-1,3).astype(np.float64)
ships=[(i,vessels[i]) for i in (5,6,7,14,15,16)]
with b.data.libraries.load(str(Path('Keel-LE.blend').resolve()),link=False) as (src,dest):dest.meshes=[o.data.name for _,o in ships]
for (i,o),mesh in zip(ships,dest.meshes):
 p=pts(o.data);old=pts(mesh)
 g=np.array([max((z.group for z in v.groups),default=-1) for v in o.data.vertices])
 ax=np.array(axes(i).to_3x3())
 base=ax/np.linalg.norm(ax,axis=0)
 ortho=p@base
 co=p@np.linalg.inv(ax).T
 changed=np.any(p!=old,axis=1)
 assert np.all(np.isin(g[changed],[6,7]))
 left=[]
 for d,k in [(-1,6),(1,7)]:
  mask=(g==k)&changed
  assert mask.sum()==1338
  rim=[]
  for t in [-43,-26]:
   # The outermost top crease is a real vertex in the original swept wing.
   width=[34.9,34.55,43.4][(i-5)%9]-(1.72 if i>10 else 0)
   x=width*(.982 if t==-43 else .905)
   pick=(g==1)&(abs(co[:,0]*d-x)<.0005)&(co[:,2]>2)
   candidates=ortho[pick]
   assert len(candidates)
   rim.append(candidates[np.argmax(candidates[:,2]),:2])
  a=np.array(rim[1])-rim[0]
  a/=np.linalg.norm(a)
  p0=old[mask]@base;p1=ortho[mask]
  A,_,B=np.linalg.svd((p0-p0.mean(0)).T@(p1-p1.mean(0)))
  rotation=A@B
  error=np.linalg.norm((p0-p0.mean(0))@rotation-(p1-p1.mean(0)),axis=1).max()
  assert error<.00003
  v=rotation[1,:2]
  delta=abs(math.degrees(math.atan2(a[0]*v[1]-a[1]*v[0],a@v)))
  assert delta<.001 and v[0]*d<0
  # Exclude the side's own static collar at the contact seam.
  def tree(mask):
   faces=[list(f.vertices) for f in o.data.polygons if mask[f.vertices[0]]]
   return BVHTree.FromPolygons(p.tolist(),faces)
  assert not tree(mask).overlap(tree(g!=k))
  left.append(dict(signedYaw=round(math.degrees(math.atan2(-v[0],v[1])),4),edgeError=round(delta,6),maxShapeError=round(error,7)))
 result[i+1]=left
 print(i+1,left,flush=True)
Path('LF-alignment.json').write_text(json.dumps(result,indent=2))
