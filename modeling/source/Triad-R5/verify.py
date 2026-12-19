import bpy as b,numpy as np,itertools,hashlib,sys,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent
def load(path):return json.loads(path.read_text(encoding='utf8'))
def digest(o):
 m=o.data
 h=hashlib.sha256()
 for data,key,size,dtype in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'material_index',1,np.int32)]:
  buf=np.empty(len(data)*size,dtype)
  data.foreach_get(key,buf)
  h.update(buf.tobytes())
 return h.hexdigest()
s=b.context.scene
plan=load(D/'R5-roster.json')['active']
assert plan==load(D.parent/'Triad'/'R4-roster.json')['active']
outlines=load(D/'geometry.json')
old=load(D.parent/'R3-verified.json')
ships={k:s.objects[r['object']] for k,r in plan.items()}
assert s.camera.name=='Dolly' and not b.utils.blend_paths()
assert s.render.use_motion_blur and s.camera.data.dof.use_dof
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,1800,60,1920,1080)
root=ships['01'].parent
assert len([o for o in s.objects if o.parent==root and o.type=='MESH'])==len(ships)==23
for k,o in ships.items():
 assert o['舰号']==k and o['舰种']==plan[k]['role']
 assert [round(q*5) for q in o.location]==plan[k]['offsetKm']
 if k in old['meshHashes']:assert digest(o)==old['meshHashes'][k]
 else:
  assert o['舰种']=='攻击舰' and o['舰首方向']=='+Y'
  assert len(o.data.polygons)==outlines[k]['faces']
  assert o.data.attributes.get('panel_space')
  assert max(abs(v) for v in o.rotation_euler)<1e-6
  assert np.max(abs(np.ptp(np.array(o.bound_box),axis=0)-outlines[k]['bounds']))<.005
print('Original hulls secured',flush=True)
trace=hashlib.sha256()
for f in range(1,1801):
 s.frame_set(f)
 v={k:ob.matrix_world.translation for k,ob in ships.items()}
 for k,o in ships.items():
  if k=='01':continue
  p=v[k]-v['01'];q=v[o['对舰编号']]-v['01']
  assert max(abs(p.x+q.x),abs(p.y-q.y),abs(p.z-q.z))<4
 for o in [s.camera,*[ships[k] for k in old['meshHashes']]]:trace.update(np.asarray(o.matrix_world,np.float32).tobytes())
 trace.update(np.asarray([s.camera.data.lens,s.camera.data.dof.focus_distance],np.float32).tobytes())
s.frame_set(820)
print(trace.hexdigest(),flush=True)
assert trace.hexdigest()==old['cameraAndFormation']
positions={}
for k,obj in ships.items():
 vv=[]
 for o in [obj]+[ch for ch in obj.children if ch.type=='MESH']:
  pts=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',pts.ravel())
  vv.append(pts@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation))
 positions[k]=np.concatenate(vv)
for i,j in itertools.combinations(positions,2):
 a=positions[i];c=positions[j];assert np.any((a.max(0)<c.min(0))|(a.min(0)>c.max(0)))
shots={}
for label in ['Angle','Stern','Bow']:
 o=s.objects['R3 '+label];cam=o.data
 rays=np.stack([np.cos(np.arange(60)*np.pi/60),np.sin(np.arange(60)*np.pi/60)])
 hulls={};rects={}
 for k,xyz in positions.items():
  p=(xyz-np.array(o.location))@np.array(o.rotation_quaternion.to_matrix())
  pix=(-p[:,:2]/p[:,2:]*cam.lens/36-[cam.shift_x,cam.shift_y])*[1920,-1920]+[960,540]
  bb=np.stack([pix.min(0),pix.max(0)])
  assert np.all(bb[0]>[10,10]) and np.all(bb[1]<[1910,1070])
  rects[k]=bb.round(2).tolist()
  sub=pix[np.unique(np.r_[pix.argmin(0),pix.argmax(0)])]
  # Exact directional support over all projected vertices
  spans=[chunk@rays for chunk in np.array_split(pix,max(1,len(pix)//8192))]
  hulls[k]=(np.min([a.min(0) for a in spans],axis=0),np.max([a.max(0) for a in spans],axis=0))
 gaps=[]
 for a,c in itertools.combinations(hulls,2):
  l,h=hulls[a];m,n=hulls[c]
  gaps.append([round(float(max((m-h).max(),(l-n).max())),2),a,c])
 print(label,sorted(gaps)[:4],flush=True)
 shots[label]=dict(closest=sorted(gaps)[:4],boxes=rects)
report=dict(ships=23,pairs=11,frames=1800,unchangedMeshes=17,cameraAndFormation=trace.hexdigest(),files=b.utils.blend_paths(),views=shots)
(D/'R5-verified.json').write_text(json.dumps(report,indent=2))
print('R5 checks complete',flush=True)
if 'still' in sys.argv:
 sys.path.insert(0,str(D))
 from layout import gpu
 gpu(s);s.camera=s.objects['R3 Angle'];s.render.use_motion_blur=False;s.render.image_settings.file_format='PNG';s.cycles.samples=26
 s.render.resolution_percentage=100;s.render.filepath=str(D/'Fleet.png')
 b.ops.render.render(write_still=True)
