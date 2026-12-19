import bpy as b,bmesh,sys,numpy as np
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
s=b.context.scene;o=s.objects['Mothership'];s.frame_set(268)
core=b.data.collections['07  /  前垂艏与分层舰尾']
shots=b.data.collections['05  /  外形校核']
exec((D/'bay_save.py').read_text(encoding='utf8').split("shot('甲板")[0])
def reshape(P):
 x,y,z=P.T.copy()
 # Long taper from the end of the working deck to the two stems.
 u=np.clip((y-840)/325,0,1)
 t=u*u*(1.76-.76*u)
 # retain the central reveal; retract the outer edge earlier
 a=np.abs(x);edge=np.maximum(a-13,0)
 P[:,0]=x-np.sign(x)*(.275*edge+3.1)*t*np.minimum(a/18,1)
 P[:,1]=y+t*(125-.388*a)
 # Feather the chine and raise the lower return below the two deck tips.
 r=np.clip((y-902)/263,0,1)
 f=r*r*(2-r)
 P[:,2]=z-13.75*u*u-(z-37)*.49*f
 # curve the lower aft corner slightly up into the rake
 h=np.clip((-z-198)/80,0,1)
 v=np.clip((866-y)/145,0,1)
 P[:,2]+=16*h*v*np.clip((y-620)/110,0,1)
 return P
ids=[]
for ob in [o]+list(o.children):
 if ob.type!='MESH' or max(v[1] for v in ob.bound_box)<620:continue
 if not ob.matrix_world.is_identity:continue
 a=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',a)
 p=a.reshape(-1,3);q=reshape(p.copy());change=(q!=p).any(1)
 if not np.any(change):continue
 ids.append(ob.name)
 assert np.isfinite(q).all() and not np.any(change & (p[:,1]<620))
 if ob==o:print('TIP',p[:,1].max(),q[:,1].max(),flush=True)
 ob.data.vertices.foreach_set('co',q.ravel());ob.data.update()
b.context.view_layer.update()
def meshes():return [ob for ob in core.all_objects if ob.type=='MESH']
exec((D/'arc_cleanup.py').read_text(encoding='utf8'))
views={'high':((1690,1800,747),(0,622,-16),45),'side':((2670,493,-116),(0,523,-12),57),'bow':((988,1576,749),(0,906,-42),45)}
cams={k:shot('锐艏 / '+k,*v) for k,v in views.items()}
b.context.view_layer.update()
if 'save' in sys.argv:
 s['修订']='锐艏版 · 前部双叉向中线收束，外缘后掠，艏底过渡抬升。基于弧光第 10 轮。'
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;r=space.region_3d
   r.view_location=views['high'][1];r.view_rotation=cams['high'].rotation_euler.to_quaternion();r.view_distance=1840
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-Prow.blend'),compress=True,copy=True)
if 'still' in sys.argv:
 sys.path.insert(0,str(D));from camera import gpu
 gpu();s.timeline_markers.clear();s.render.use_persistent_data=True;s.render.use_motion_blur=False
 s.render.resolution_x=1600;s.render.resolution_y=900;s.cycles.samples=18
 for k in sys.argv[sys.argv.index('still')+1:]:
  s.camera=cams[k];s.render.filepath=str(D/('Prow-'+k+'.png'));b.ops.render.render(write_still=True)
