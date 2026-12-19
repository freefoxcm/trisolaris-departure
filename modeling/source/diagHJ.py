import bpy as b,bmesh,json,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import radians,cos,pi,tau
s=b.context.scene
seq={20:[],21:[]}
for frame in (1,2,820,821,827,855):
 s.frame_set(frame)
 for n in (20,):
  main=b.data.objects['Radar.%d'%n];inner=b.data.objects['Array.%d'%n];hub=main.parent
  for ob in (main,inner):
   axis=ob.rotation_euler.to_matrix()@Vector((0,1,0))
   assert (axis-Vector((0,cos(radians(14)),math.sin(radians(14))))).length<1.e-5
  spin=main.rotation_euler.y
  phase=next(v for v in main.data.materials[-3].node_tree.nodes if v.type=='VALUE').outputs[0].default_value
  lights=[next(x for x in m.node_tree.nodes if x.type=='EMISSION').inputs[1].default_value for m in list(hub.data.materials)[-4:]]
  expect=[.36+7.6*((1+cos(3*spin+tau*(phase+.75*k-.48)))*.5)**8 for k in range(4)]
  seq[n].append([spin,inner.rotation_euler.y,phase,*lights,max(abs(x-y) for x,y in zip(lights,expect))])

  print(frame,spin,phase,lights,expect)
for m in list(hub.data.materials)[-4:]:
 d=m.node_tree.animation_data.drivers[0].driver
 print(m.name,d.expression,[(v.name,v.targets[0].id.name,v.targets[0].data_path) for v in d.variables])
