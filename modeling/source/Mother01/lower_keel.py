from pathlib import Path
D=Path(__file__).resolve().parent
s0=(D/'refine_prow.py').read_text(encoding='utf8')
exec(s0.split('def reshape')[0])
def taper(p):
 x,y,z=p.T.copy()
 a=np.clip((-z-170)/108.,0.,1.)
 # Keep the hatch and its surround unchanged; taper in plan and elevation below it.
 p[:,0]=x*(1-.46*a**1.48)
 p[:,1]=y+(12+.46*(873-y))*a**2.08
 p[:,2]=z-52*a**1.28+np.clip(866-y,0,161)*.46*a**1.9
 return p
ids=[]
for ob in core.all_objects:
 if ob.type!='MESH' or '窄艏 ·' not in ob.name:continue
 assert ob.matrix_world.is_identity
 bm=bmesh.new();bm.from_mesh(ob.data)
 for height in [170.31,188.17,205.91,218.34,231.79,242.63,251.42,261.19,269.69]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0004,plane_co=(0,0,-height),plane_no=(0,0,1))
 bm.to_mesh(ob.data);bm.free();ob.data.update()
 a=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',a)
 p=a.reshape(-1,3);q=taper(p.copy())
 assert np.isfinite(q).all() and np.array_equal(q[p[:,2]>=-170],p[p[:,2]>=-170])
 ids.append(ob.name);ob.data.vertices.foreach_set('co',q.ravel());ob.data.update()
print('CHANGED',ids,flush=True)
b.context.view_layer.update()
def meshes():return [ob for ob in core.all_objects if ob.type=='MESH']
exec((D/'arc_cleanup.py').read_text(encoding='utf8'))
views={'low':((1270,1830,-646),(0,557,-57),42),'side':((2510,465,-79),(0,465,-52),57),'detail':((886,1284,-314),(0,838,-149),47)}
cams={k:shot('下垂艏 / '+k,*v) for k,v in views.items()}
b.context.view_layer.update()
if 'save' in sys.argv:
 s['修订']='弧光 · 下垂艏收尖。仅修改前龙骨下段，双叉甲板沿用弧光第十轮。'
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;r=space.region_3d
   r.view_location=views['low'][1];r.view_rotation=cams['low'].rotation_euler.to_quaternion();r.view_distance=1720
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-LowerKeel.blend'),compress=True,copy=True)
exec("if 'still' in sys.argv:"+s0.split("if 'still' in sys.argv:")[1].replace('Prow-','LowerKeel-'))
