import bpy as b,bmesh,json,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import radians,cos,pi,tau
s=b.context.scene
def clusters(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 for v in bm.verts:v.tag=False
 groups=[];bad=sum(not e.is_manifold for e in bm.edges);invalid=sum(f.calc_area()<1e-8 for f in bm.faces)
 for v in bm.verts:
  if v.tag:continue
  st=[v];vv=[]
  while st:
   v=st.pop()
   if v.tag:continue
   vv.append(v);v.tag=True;st.extend(e.other_vert(v) for e in v.link_edges)
  ids={x:i for i,x in enumerate(vv)}
  faces={f for x in vv for f in x.link_faces}
  tree=BVHTree.FromPolygons([x.co for x in vv],[[ids[v] for v in f.verts] for f in faces],epsilon=.0001)
  groups.append((tree,sum((x.co for x in vv),Vector())/len(vv),len(vv)))
 left=set(range(len(groups)));chunks=[]
 while left:
  stack=[left.pop()];part=[]
  while stack:
   i=stack.pop();part.append(i)
   more=[j for j in left if groups[i][0].overlap(groups[j][0])]
   left.difference_update(more);stack.extend(more)
  chunks.append(part)
 bm.free()
 return [bad,invalid,len(groups),sorted([len(c) for c in chunks],reverse=True),[[round(x,2) for x in groups[c[0]][1]] for c in chunks if len(c)<7][:48]]
def radii(o):
 mesh=o.data;mesh.calc_loop_triangles()
 p=np.array([list(v.co) for v in mesh.vertices])[:,[0,2]]
 tri=p[np.array([t.vertices[:] for t in mesh.loop_triangles])]
 c=tri.mean(axis=1)
 return float(np.min((tri*c[:,None,:]).sum(-1)/np.linalg.norm(c,axis=1)[:,None])),float(np.linalg.norm(p,axis=1).max())
report={}
for n in (20,21):
 main=b.data.objects['Radar.%d'%n];hub=main.parent;inner=b.data.objects['Array.%d'%n]
 assert inner.parent==hub and (main.location-inner.location).length<1e-6
 m0,m1=radii(main);i0,i1=radii(inner)
 p=(np.array([list(v.co) for v in hub.data.vertices])-np.array(main.location))@np.array(Matrix.Rotation(radians(0),3,'X'))
 # Limit the clearance test to triangles inside the entire axial sweep of both rings.
 spans=[v.co.y for o in (main,inner) for v in o.data.vertices]
 me=hub.data;me.calc_loop_triangles()
 tri=p[np.array([t.vertices[:] for t in me.loop_triangles])]
 relevant=tri[(tri[:,:,1].min(axis=1)<=max(spans)+.05)&(tri[:,:,1].max(axis=1)>=min(spans)-.05)]
 body=float(np.linalg.norm(relevant[:,:,[0,2]],axis=2).max())
 assert all(len(v.groups)==1 for v in me.vertices)
 gap=[round(q*5,3) for q in (body,i0,i1,m0,i0-body,m0-i1)]
 report[n]={'radii_gaps_km':gap,'hull':clusters(hub),'sectors':clusters(inner)}
 ys=[v.co.y for v in me.vertices]
 report[n]['length']=max(ys)-min(ys)
 report[n]['ring_Y']=main.location.y
 print(n,report[n],flush=True)
 assert min(gap[-2:])>0
 assert report[n]['hull'][0:2]==[0,0] and len(report[n]['hull'][3])==1
seq={20:[],21:[]}
for frame in range(1,1801):
 s.frame_set(frame)
 flow=b.data.materials['预警舰 · 舰艏蓝色流光']
 phase=flow.node_tree.nodes['Blue Phase'].outputs[0].default_value
 assert abs(phase-((frame-820)/90+210/76-.5))<.00001
 for n in (20,21):
  main=b.data.objects['Radar.%d'%n];inner=b.data.objects['Array.%d'%n];hub=main.parent
  for ob in (main,inner):
   assert (ob.location-Vector((0,17 if n==20 else 15,0))).length<1e-6
   axis=ob.rotation_euler.to_matrix()@Vector((0,1,0))
   assert (axis-Vector((0,cos(radians(0)),math.sin(radians(0))))).length<1.e-5
  if frame==1:
   assert hub.data.materials[-1]==flow
   assert sum(p.material_index==len(hub.data.materials)-1 for p in hub.data.polygons)==56*10
   glass=hub.data.materials[-18]
   q=glass.node_tree.nodes.get('Principled BSDF').inputs
   assert q['Transmission Weight'].default_value>.99 and abs(q['IOR'].default_value-1.49)<.001
   assert sum(f.material_index==len(hub.data.materials)-18 for f in hub.data.polygons)==8*194
  spin=main.rotation_euler.y
  phase=next(v for v in main.data.materials[-3].node_tree.nodes if v.type=='VALUE').outputs[0].default_value
  lights=[next(x for x in m.node_tree.nodes if x.type=='EMISSION').inputs[1].default_value for m in list(hub.data.materials)[-17:-13]]
  expect=[.36+7.6*((1+cos(3*spin+tau*(phase+.75*k-.48)))*.5)**8 for k in range(4)]
  seq[n].append([spin,inner.rotation_euler.y,phase,*lights,max(abs(x-y) for x,y in zip(lights,expect))])
for n in seq:
 arr=np.array(seq[n]);delta=np.diff(arr[:,:2],axis=0)
 report[n]['angles_radians_per_frame']=delta.mean(axis=0).tolist()
 report[n]['response']=[arr[:,3:7].min(axis=0).tolist(),arr[:,3:7].max(axis=0).tolist(),float(arr[:,-1].max())]
 print(n,report[n]['response'],flush=True)
 assert (delta[:,0]>0).all() and (delta[:,1]<0).all() and np.max(abs(delta-delta.mean(axis=0)))<1e-5
 assert arr[:,-1].max()<.001
lamps=[o for o in s.objects if o.type=='LIGHT' and o.name.startswith('HM · ')]
assert len(lamps)==6
for lamp in lamps:
 c=lamp.light_linking.receiver_collection
 names={q.name for q in c.objects}
 print(lamp.name,names)
 assert names and names<=set(['Watch','Watch.001','Array.20','Array.21'])
open("KE-clearance.json","w").write(json.dumps(report,indent=2))
