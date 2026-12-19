import bpy as b, numpy as np,json
from pathlib import Path
out=Path('Voyage180')
s=b.context.scene;s.frame_set(1)
data=json.loads(Path('positions-R10.json').read_text())
def get(a,k,n,d='f'):
 u=np.empty((len(a),n),d);a.foreach_get(k,u.ravel());return u
palette={}
f=(out/'raw.txt').open('w',encoding='utf8')
def describe(a):
 if not a:return '-'
 if a.name in palette:return a.name
 ns=a.node_tree.nodes if a.node_tree else []
 bs=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
 c=list(a.diffuse_color[:3]);e=[0,0,0];v=0
 if bs:
  col=bs.inputs['Base Color'];c=list(col.default_value[:3])
  if col.is_linked:
   for n in ns:
    if n.type=='MIX_RGB' and not n.inputs[1].is_linked:
     c=list(n.inputs[1].default_value[:3]);break
    if n.type=='VALTORGB' and len(n.color_ramp.elements)==2:
     c=np.mean([k.color[:3] for k in n.color_ramp.elements],axis=0).tolist()
  e=list(bs.inputs['Emission Color'].default_value[:3]);v=bs.inputs['Emission Strength'].default_value
 for n in ns:
  if n.type=='EMISSION':
   e=list(n.inputs[0].default_value[:3]);v=n.inputs[1].default_value
 palette[a.name]=[c,e,v]
 return a.name
def gather(obs,name):
 ps=[];ts=[];ns=[];ms=[];names=[];off=0;pieces=[]
 for o in obs:
  if o.type!='MESH' or o.hide_render or not len(o.data.polygons):continue
  m=o.data;w=np.array(o.matrix_world.to_3x3())/5000
  p=(get(m.vertices,'co',3)@w.T+np.array(o.matrix_world.translation-ship.matrix_world.translation)/5000).astype('f')
  tri=get(m.loop_triangles,'vertices',3,'i'); mat=get(m.loop_triangles,'material_index',1,'i').ravel()
  n=get(m.loop_triangles,'normal',3)@np.linalg.inv(w)
  n/=np.maximum(1e-6,np.linalg.norm(n,axis=1)[:,None])
  slots=[describe(a) for a in m.materials] or ['-']
  print(i+1,o.name,len(tri),np.round(p.min(0),1),np.round(p.max(0),1),file=f)
  if any(x in o.name for x in ['尾流','焰','尾迹','雾','辉光体','光晕','尾羽','尾喷光','光束','羽流']):continue
  pieces.append([o.name,len(tri)])
  ps.append(p);ts.append(tri+off);ns.append(n.astype('f'));ms.append(mat+len(names));names+=slots;off+=len(p)
 p=np.concatenate(ps)
 print(name,sum(len(t) for t in ts),np.round(p.min(0),1),np.round(p.max(0),1),flush=True)
 np.savez(out/(name+'.npz'),p=p,t=np.concatenate(ts),n=np.concatenate(ns),m=np.concatenate(ms),mats=np.array(names),idx=i)
for i,(name,*_) in enumerate(data):
 ship=b.data.objects[name]
 obs=[ship]+list(ship.children_recursive)
 if name.startswith('Watch'):
  for item in obs:
   if item.name.startswith(('Array.','Radar.')):gather([item],item.name)
  obs=[o for o in obs if not o.name.startswith(('Array.','Radar.'))]
 gather(obs,name)
(out/'palette.json').write_text(json.dumps(palette,ensure_ascii=False),encoding='utf8')
f.close()
