from pathlib import Path
import bpy as b,numpy as np,hashlib,json
D=Path(__file__).resolve().parents[1]
load=lambda a: json.loads(a.read_text(encoding='utf8'))
s=b.context.scene;ship=s.objects['Vigil.24'];mount=ship.parent
ships={o['舰号']:o for o in mount.children if o.type=='MESH'}
roster=load(D/'roster.json')
assert len(ships)==24 and all(v.name==roster['active'][k]['object'] and v['舰种']==roster['active'][k]['role'] for k,v in ships.items())
assert not b.utils.blend_paths() and not b.data.libraries
s.frame_set(820);meta={'count':len(ships),'main':ship.name,'camera':s.camera.name,'relative_mounted':list(ship.location),'external':list(b.utils.blend_paths())}
pts=[]
for m in [ship]+[o for o in ship.children if o.type=='MESH']:
 a=np.empty(len(m.data.vertices)*3,np.float32);m.data.vertices.foreach_get('co',a)
 pts.append(a.reshape(-1,3)@np.array(m.matrix_world.to_3x3()).T+np.array(m.matrix_world.translation))
pts=np.concatenate(pts)
gaps={}
for k,o in ships.items():
 if k=='24':continue
 vv=[]
 for m in [o]+[a for a in o.children if a.type=='MESH']:
  a=np.empty(len(m.data.vertices)*3,np.float32);m.data.vertices.foreach_get('co',a)
  vv.append(a.reshape(-1,3)@np.array(m.matrix_world.to_3x3()).T+np.array(m.matrix_world.translation))
 vv=np.concatenate(vv)
 gaps[k]=float(np.maximum(pts.min(0)-vv.max(0),vv.min(0)-pts.max(0)).max()/5000)
assert min(gaps.values())>0
meta['minimumBoxGapLocal']=min(gaps.values())
sup=np.load(D/'supports.npz');theta=np.arange(48)*np.pi/48;ray=np.stack([np.cos(theta),np.sin(theta)])
meta['viewCheck820']={}
for key in ['Angle','Stern','Bow']:
 c=s.objects['R3 '+key];cam=c.data
 p=(pts-np.array(c.location))@np.array(c.matrix_world.to_3x3())
 pix=(-p[:,:2]/p[:,2:]*cam.lens/36-[cam.shift_x,cam.shift_y])*[1920,-1920]+[960,540]
 spans=[chunk@ray for chunk in np.array_split(pix,max(1,len(pix)//8192))]
 l,h=np.min([a.min(0) for a in spans],axis=0),np.max([a.max(0) for a in spans],axis=0)
 dg={}
 for k in gaps:
  m,n=sup[key+k]
  dg[k]=float(np.maximum(l-n,m-h).max())
 meta['viewCheck820'][key]=dict(nearest=min(dg,key=dg.get),marginPx=min(dg.values()),bounds=[pix.min(0).tolist(),pix.max(0).tolist()])
 assert min(dg.values())>0
print(meta,flush=True)
old=load(D.parent/'R3-verified.json');ref=load(D.parent/'Triad-R6'/'R6-verified.json')
trace=hashlib.sha256()
for f in range(1,1801):
 s.frame_set(f)
 delta=(ship.matrix_world.translation-ships['01'].matrix_world.translation)/1000
 assert np.max(np.abs(np.array(delta)-roster['active']['24']['offsetKm']))<.01
 for o in [s.camera,*[ships[k] for k in old['meshHashes']]]:trace.update(np.asarray(o.matrix_world,np.float32).tobytes())
 trace.update(np.asarray([s.camera.data.lens,s.camera.data.dof.focus_distance],np.float32).tobytes())
meta['originalFormationAndCameraHash']=trace.hexdigest();meta['framesChecked']=1800
assert trace.hexdigest()==ref['cameraAndFormation']
(D/'fleet-check.json').write_text(json.dumps(meta,indent=2),encoding='utf8');print('FLEET OK')
