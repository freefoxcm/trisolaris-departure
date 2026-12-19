from pathlib import Path
D=Path(__file__).resolve().parent
exec((D/'hammer.py').read_text(encoding='utf8').split('for side,tag in')[0].replace("core=coll('07  /  锤形垂舷')","core=b.data.collections['07  /  前垂艏与分层舰尾']").replace("light=coll('03  /  舷侧照明',core);shots=coll('04  /  垂舷机位',core)","light=b.data.collections['03  /  舷侧照明'];shots=coll('05  /  外形校核',core)"))
exec((D/'hammer_work.py').read_text(encoding='utf8').split('# mechanical trench')[0])
rev=int(sys.argv[sys.argv.index('--')+1])
target=D/'line_review';target.mkdir(exist_ok=True)
F=coll('06  /  沿舷细部',core);ships=F
def data(ob):
 a=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def update(ob,P):
 ob.data.vertices.foreach_set('co',np.ascontiguousarray(P).ravel());ob.data.update()
def both():
 global side,tag
 for side,tag in [(1,'右舷'),(-1,'左舷')]:yield side
def meshes():
 return [ob for ob in core.all_objects if ob.type=='MESH']
def blend(u):
 u=np.clip(u,0,1);return u*u*(3-2*u)
def bow(P):
 x,y,z=P.T.copy();t=np.maximum((y-802)/269,0);a=np.abs(x)
 # Continuous shear, with the inner chines carrying the stem
 P[:,0]=x*(1-.255*t-.128*t*t)
 P[:,1]=y+(118-.65*a)*t*t
 P[:,2]=z-19*t*t-np.maximum(z-31,0)*.21*t
 return P
for ob in [o]+list(o.children):
 if ob.type=='MESH' and ob.matrix_world.is_identity and max(v[1] for v in ob.bound_box)>802:
  update(ob,bow(data(ob)))
for i in range(2,rev+1):run('line%02d.py'%i)
b.context.view_layer.update()
views={'side':((2510,401,-168),(0,460,-17),58),'low':((1190,1820,-745),(0,572,-48),41),'high':((1485,1690,590),(0,548,-21),45),'aft':((1280,-998,386),(0,353,-34),43),'wing':((1210,-513,-121),(244,214,-28),46),'stem':((985,1610,325),(0,875,-60),47),'port':((-1440,1620,-580),(0,545,-32),43)}
cameras={key:shot('弧光 / '+key,*a) for key,a in views.items()}
if 'save' in sys.argv:
 s['修订']='弧光 / 第 %d 轮 · 掠角双艏、内收式前龙骨、上下回掠翼。'%rev
 s['垂舷']='07  /  前垂艏与分层舰尾。双叉甲板的收尖已建入原舰网格。'
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.clip_end=1e8
   r=v.region_3d;r.view_perspective='PERSP';r.view_location=views['high'][1]
   r.view_rotation=cameras['high'].rotation_euler.to_quaternion();r.view_distance=1750
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-Arc.blend'),compress=True,copy=True)
if 'still' in sys.argv:
 sys.path.insert(0,str(D));from camera import gpu
 gpu();s.timeline_markers.clear();s.render.use_persistent_data=True;s.render.use_motion_blur=False
 s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=10
 if 'save' in sys.argv:s.render.resolution_x=1920;s.render.resolution_y=1080;s.cycles.samples=24
 for name in sys.argv[sys.argv.index('still')+1:]:
  s.camera=cameras[name];s.render.filepath=str(target/('R%02d-'%rev+name+'.png'));b.ops.render.render(write_still=True)
