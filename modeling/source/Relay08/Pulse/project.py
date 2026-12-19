import bpy as b, numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene
records={}
for o in s.objects:
 if not o.name.startswith('光路'):continue
 m=o.data
 attr=m.attributes['Uplink'].data
 for f in m.polygons:
  mat=m.materials[f.material_index];name=int(mat.name.split('/')[1].strip().split(' ')[0])
  verts=list(f.vertices)
  if len(verts)!=4:continue
  ph=float(np.mean([attr[i].value for i in verts]))
  records.setdefault(name,[]).append([*f.center,*f.normal,ph])
out={}
for k,l in records.items():
 a=np.asarray(l)
 if len(a)>2300:a=a[::3]
 good=np.where((a[:,1]>0) if k in [3,4] else np.ones(len(a),bool))[0]
 a=a[good];coords=np.c_[a[:,:3],np.ones(len(a))]
 mat=next(m for m in b.data.materials if m.name.startswith('08 光导') and m.name.split('/')[1].strip().startswith('%02d'%k))
 if k in [5,6]:first,last=1,64
 else:first,last=65,132
 proj=[]
 for f in range(first,last+1):
  s.frame_set(f)
  c=s.camera;mw=c.matrix_world
  M=c.calc_matrix_camera(b.context.evaluated_depsgraph_get(),x=1920,y=1080) @ mw.inverted()
  pixels=coords@np.asarray(M).T
  uv=pixels[:,:2]/pixels[:,3:4]
  clipped=(np.abs(uv).max(axis=1)>=.994)
  view=np.asarray(mw.translation)-coords[:,:3]
  facing=(a[:,3:6]*view).sum(axis=1)/np.linalg.norm(view,axis=1)
  valid=(~clipped)&(facing>.22)
  xy=(uv*[960,-540]+[960,540]).astype(np.int16)
  xy[~valid]=-1
  proj.append(xy)
 out['xy%d'%k]=np.asarray(proj)
 out['phase%d'%k]=a[:,6]
 out['clock%d'%k]=np.arange(first-1,last)/24/mat['脉冲周期_秒']+mat['起始相位']
 print(k,a.shape,first,last)
np.savez_compressed(D/'view.npz',**out)
