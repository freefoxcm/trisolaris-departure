from pathlib import Path
import bpy as b,hashlib,numpy as np,json
from mathutils import Vector as V
D=Path(__file__).resolve().parent
old=json.loads((D.parent.parent/'R3-roster.json').read_text(encoding='utf8'))['active']
roster=json.loads((D.parent/'R4-roster.json').read_text(encoding='utf8'))
def inspect(rev):
 s=b.context.scene;O=s.objects;root=O['Mothership'].parent
 assert not b.utils.blend_paths() and not b.data.libraries
 assert s.camera.name=='Dolly' and s.frame_start==1 and s.frame_end==1800
 assert sum((o.parent==root and o.type=='MESH') for o in O)==(18 if rev else 17)
 ref=hashlib.sha256()
 if rev:
  relay=O['Relay']
  signals=[o for o in relay.children if o.name.startswith('光路')]
  assert len(signals)==4 and all(o.data.attributes.get('Uplink') for o in signals)
  mats=[m for m in b.data.materials if m.name.startswith('08 光导')]
  assert len(mats)==6
  assert relay.parent==root and len(relay.children)==40 and relay['舰号']=='08'
  assert len([o for o in relay.children if o.type=='MESH'])==26
  assert any(x.type=='FONT' and x.data.body=='08' for x in relay.children)
 subjects=[O[v['object']] for k,v in old.items()]
 for o in subjects:
  for seq,attr,w,dtype in [(o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   buf=np.empty(len(seq)*w,dtype);seq.foreach_get(attr,buf);ref.update(buf.tobytes())
  ref.update('|'.join(m.name if m else '' for m in o.data.materials).encode('utf8'))
 maxdiff=0
 for f in range(1,1801):
  s.frame_set(f)
  if rev:
   for m in mats:assert abs(m.node_tree.nodes['Clock'].outputs[0].default_value-m['起始相位']-(f-1)/(m['脉冲周期_秒']*s.render.fps))<.00002
   v=relay.matrix_world.translation-O['Mothership'].matrix_world.translation
   maxdiff=max(maxdiff,(v-V((6200000,6000000,700000))).length)
  for o in [s.camera,*subjects]:ref.update(np.asarray(o.matrix_world,np.float32).tobytes())
  ref.update(np.asarray([s.camera.data.lens,s.camera.data.dof.focus_distance],np.float32).tobytes())
 return ref.hexdigest(),maxdiff
h,d=inspect(True)
b.ops.wm.open_mainfile(filepath=str(D.parent.parent/'Keel-R3.blend'))
h0,_=inspect(False)
print('comparison',h,h0,'offset error',d)
assert h==h0 and d<3
b.ops.wm.open_mainfile(filepath=str(D/'Egret-08-Pulse.blend'))
assert not b.utils.blend_paths() and not b.data.libraries
(D/'fleet-check.json').write_text(json.dumps(dict(ships=18,frames=1800,originalTracksAndGeometryUnchanged=True,hash=h,relativePositionKm=roster['active']['08']['offsetKm'],maxDriftMetres=d,externalPaths=[]),indent=2))
print('PASS')
