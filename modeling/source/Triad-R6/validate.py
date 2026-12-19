from pathlib import Path
import bpy as b,json,sys,numpy as np,hashlib
D=Path(__file__).parent
sys.path.insert(0,str(D))
from optics import IDS,ports
s=b.context.scene
fleet='fleet' in sys.argv
name='Keel' if fleet else 'Triad'
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert not b.utils.blend_paths()
assert (s.frame_start,s.frame_end,s.render.fps)==(1,1800,60)
assert (s.render.resolution_x,s.render.resolution_y)==(1920,1080)
assert s['流光亮度']==s['尾焰亮度']==1.
if not fleet:assert len([o for o in s.objects if o.type=='CAMERA'])==24
report={};plumes=[];lights=[];sweeps=[];meshes=[]
for i,pair in enumerate(IDS):
 for t,k in enumerate(pair):
  root=s.objects['Attack.'+k] if fleet else next(o for o in s.objects if o.type=='EMPTY' and o.get('舰号')==k)
  P=sorted([o for o in root.children if o.get('FX')=='plume'],key=lambda o:o.name)
  L=[o for o in root.children if o.get('FX') and o.type=='LIGHT']
  G=[o for o in root.children if o.get('FX')=='sweep' and o.type=='MESH']
  body=[o for o in root.children if not o.get('FX') and o.type=='MESH']+([root] if fleet else [])
  assert len(P)==len(ports(i,t)) and len(G)==1 and len(L)>len(P)
  assert G[0].data.attributes.get('R6_Path') and G[0].bound_box[0][1]>0
  for ob,(x,y,z,r,l) in zip(P,ports(i,t)):
   assert np.linalg.norm(np.array(ob.location)-[x,y-.136*r,z])<.001 and ob.location.y<0 and ob.scale.y>0
   assert ob.data.materials[0].node_tree.nodes.get('Material Output').inputs['Volume'].is_linked
  for ob in body+P+G:
   m=ob.data;idx=np.empty(len(m.loops),np.int32);m.loops.foreach_get('edge_index',idx)
   assert np.all(np.bincount(idx,minlength=len(m.edges))==2),ob.name
   co=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',co);assert np.isfinite(co).all()
  report[k]=dict(hullParts=len(body),hullFaces=sum(len(o.data.polygons) for o in body),plumes=len(P),flowSurfaces=len(G),lightSpill=len(L))
  meshes+=body;plumes+=P;lights+=L;sweeps+=G
assert len(plumes)==20 and len(sweeps)==6
fx=[m.node_tree for m in b.data.materials if m.name.startswith('R6  /')]
assert len(fx)==6
def driven_values(frame):
 s.frame_set(frame)
 v=[]
 for nt in fx:
  assert len(nt.animation_data.drivers)==2 and all(c.driver.is_valid for c in nt.animation_data.drivers)
  v.append(next(n.outputs[0].default_value for n in nt.nodes if n.type=='VALUE' and ' · ' in n.name))
 for o in lights:
  assert o.data.animation_data.drivers[0].driver.is_valid
  v.append(o.data.energy)
 for o in plumes:
  assert o.animation_data.drivers[0].driver.is_valid
  v.append(o.scale.y)
 return v
table=np.asarray([driven_values(i) for i in [1,23,61,86,820,846,1012,1800]])
assert np.all(np.ptp(table,axis=0)>.0001)
for p,roles in [('尾焰亮度','jet'),('流光亮度','sweep')]:
 s[p]=0.;s.update_tag();s.frame_set(832)
 for nt in fx:
  if nt.nodes.get(p):assert nt.nodes[p].outputs[0].default_value==0
 for ob in lights:
  if ob['FX']==roles:assert ob.data.energy<1e-8
  else:assert ob.data.energy>0
 s[p]=1.;s.update_tag();s.frame_set(820)
print('FX VERIFIED',name,report,flush=True)
out=dict(ships=report,animatedChannels=len(fx)*2+len(lights)+len(plumes),framesChecked=[1,23,61,86,820,846,1012,1800],independentControls=True,missingFiles=b.utils.blend_paths(),closedEdges=True)
(D/(name+'-checks.json')).write_text(json.dumps(out,indent=2),encoding='utf8')
