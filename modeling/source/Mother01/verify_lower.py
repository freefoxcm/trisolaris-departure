from pathlib import Path
import bpy as b, numpy as np,hashlib
D=Path(__file__).resolve().parent
def record():
 s=b.context.scene;o=s.objects['Mothership'];res={}
 for ob in [o]+list(o.children):
  if ob.type!='MESH':continue
  p=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',p)
  p=p.reshape(-1,3)
  if '窄艏 ·' in ob.name:
   p=p[p[:,2]>=-170]
   p=p[np.lexsort(p.T)]
  res[ob.name]=hashlib.sha256(p.tobytes()+np.array(ob.matrix_world).tobytes()).hexdigest()
 return res
orig=record()
b.ops.wm.open_mainfile(filepath=str(D/'Mothership-01-LowerKeel.blend'))
result=record()
diff=[k for k in set(orig)|set(result) if orig.get(k)!=result.get(k)]
print('Upper / unchanged',len(result),'DIFF',diff,flush=True)
assert not diff
