import bpy as b,json,math,numpy as np,itertools
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
s=b.context.scene;s.frame_set(820);O=b.data.objects
ships=[O[n] for n,*_ in json.loads(Path('positions-HM.json').read_text(encoding='utf-8-sig'))]
centre=ships[0].matrix_world.translation.copy();S=5000.
assert len(ships)==21 and ships[0].name=='Mothership'
# starboard and port; positions in the common moving reference frame
pairs=[[6,7,440,1600,140],[15,16,840,1400,140],[8,17,1240,1200,140],[5,14,500,1020,55],[2,4,900,820,55],[3,12,500,-20,-55],[11,13,900,180,-55],[9,19,440,-600,-140],[10,18,840,-400,-140],[20,21,1300,500,0]]
assert sorted(n for a,b0,*_ in pairs for n in (a,b0))==list(range(2,22))
# The model source applied these rolls and headings to vertex coordinates.
pose={1:(-6,-1),2:(-3,1.6),3:(4,-2),4:(-2,-.7),5:(13,2),6:(-9,1),7:(-5,-1.8),10:(-11,2.8),11:(9,-2.38),12:(8,1),13:(4,1.7),14:(-13,-2.2),15:(14,-1.4),16:(-10,3)}
for number,(a,b0,x,y,z) in enumerate(pairs,1):
 for n,side in [(a,1),(b0,-1)]:
  o=ships[n-1]
  o.location=(x*side,y,z)
  roll,yaw=pose.get(n-1,(0,0))
  mat=Matrix.Rotation(radians(yaw),3,'Z') @ Matrix.Rotation(radians(roll),3,'Y')
  o.rotation_euler=mat.inverted().to_euler()
  o['编队对位']='%02d'%number
  o['对舰编号']='%02d'%(b0 if n==a else a)
b.context.view_layer.update()
s['修订']='R2 · 三体舰队 · 对称编队'
s['修订说明']='母舰居中，十对舰艇沿航向对称排列，上下错层。'
def coords(ship):
 points=[]
 for o in [ship]+[x for x in ship.children if x.type=='MESH']:
  v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
  points.append((v.reshape((-1,3))@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation-centre))/S)
 return np.concatenate(points)

from bpy_extras.object_utils import world_to_camera_view
from math import radians,cos,sin

assert not b.utils.blend_paths()
basecam=s.camera
original_blur=s.render.use_motion_blur
def configure():
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='OPTIX'
  devices=p.get_devices_for_type('OPTIX')
  for device in devices:device.use=device.type=='OPTIX'
  if any(device.type=='OPTIX' for device in devices):s.cycles.device='GPU'
 except Exception as err:print(str(err))
 s.render.use_persistent_data=True
 s.render.use_motion_blur=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.cycles.samples=32
 s.render.image_settings.file_format='PNG'
shots=[]
shippts=[coords(o) for o in ships]
for i,j in itertools.combinations(range(len(ships)),2):
 a=shippts[i];c=shippts[j]
 assert np.any((a.max(0)<c.min(0))|(a.min(0)>c.max(0))),(i,j)
positions=[[o.name,*[round(v*5) for v in o.location]] for o in ships]
Path('positions-R2.json').write_text(json.dumps(positions))
target=Vector((0,440,0))
for name,az,el,rr,r in [('Stern',-90,30,0,5750),('Bow',90,43,0,5400),('Angle',-57,27,0,6000)]:
 cam=b.data.cameras.new('R2 '+name);ob=O.new('R2 '+name,cam)
 s.collection.objects.link(ob);cam.clip_start=1000;cam.clip_end=2.2e8
 cam.sensor_width=36;cam.sensor_fit='HORIZONTAL';cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
 a,e,t=map(radians,(az,el,rr))
 d=Vector((cos(a)*cos(e),sin(a)*cos(e),sin(e)));x=Vector((-sin(a),cos(a),0));y=d.cross(x)
 U=x*cos(t)+y*sin(t);V=-x*sin(t)+y*cos(t)
 ob.rotation_quaternion=Matrix([U,V,d]).transposed().to_quaternion()
 ob.location=centre+(target+d*r)*S
 b.context.view_layer.update()
 rel=[(q-np.array((ob.location-centre)/S))@np.array(ob.rotation_quaternion.to_matrix()) for q in shippts]
 assert max(z[:,2].max() for z in rel)<0
 points=[-z[:,:2]/z[:,2:] for z in rel]
 p=np.concatenate(points)
 low=p.min(0);high=p.max(0);off=(low+high)*.5
 if name!='Angle':off[0]=0.
 scale=min(np.array([1710,926])/(high-low))
 cam.lens=scale*36/1920;cam.shift_x=off[0]*scale/1920;cam.shift_y=off[1]*scale/1920
 b.context.view_layer.update()
 info={'file':'R2-Fleet-'+name+'.png','frame':820,'lens':cam.lens,'shift':[cam.shift_x,cam.shift_y],'position':list(ob.location),'rotation':list(ob.rotation_quaternion),'fleet':[]}
 dirs=np.stack([np.cos(np.arange(90)*np.pi/90),np.sin(np.arange(90)*np.pi/90)])
 extrema=[]
 for idx,q in enumerate(points):
  pix=(q-off)*np.array([scale,-scale])+[960,540]
  lo=pix.min(0);hi=pix.max(0)
  assert np.all(lo>[45,51]) and np.all(hi<[1875,1029]),(idx,lo,hi)
  world=centre+Vector(shippts[idx][0])*S
  pt=world_to_camera_view(s,ob,world)
  assert np.linalg.norm(np.array([pt.x*1920,(1-pt.y)*1080])-pix[0])<.1
  bounds=np.stack((lo,hi)).round(2).tolist()
  info['fleet'].append({'id':'%02d'%(idx+1),'name':ships[idx].name,'bbox':bounds})
  a0=[];a1=[]
  for batch in np.array_split(pix,max(1,len(pix)//6000)):
   u=batch@dirs;a0.append(u.min(0));a1.append(u.max(0))
  extrema.append([np.min(a0,0),np.max(a1,0)])
 gaps=sorted((float(np.maximum(aa-dd,cc-bb).max()),i+1,j+1) for i,(aa,bb) in enumerate(extrema) for j,(cc,dd) in enumerate(extrema) if j>i)
 print('FLEET',name,'smallest gaps',gaps[:6],flush=True)
 info['nearest']=gaps[:6]
 Path(info['file'].replace('.png','.json')).write_text(json.dumps(info,indent=2))

 assert gaps[0][0]>5
 shots.append((ob,info))
s.camera=basecam
s['审核机位']='R2 Stern / R2 Bow / R2 Angle'
assert not Path('Keel-R2.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('Keel-R2.blend').resolve()),copy=True)
configure()
for ob,info in shots:
 s.camera=ob
 s.render.filepath=str(Path(info['file']).resolve())
 if not Path(info['file']).exists():'model-only' not in __import__('sys').argv and b.ops.render.render(write_still=True)
 print('DONE',info['file'],flush=True)
