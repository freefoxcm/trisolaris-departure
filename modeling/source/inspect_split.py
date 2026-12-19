import bpy as bpy
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
scene.frame_set(820)
mother=scene.objects['Mothership']
tree=BVHTree.FromPolygons([p.co for p in mother.data.vertices],[tuple(f.vertices) for f in mother.data.polygons])
def surface(x,y):
 return tree.ray_cast(Vector((x,y,400)),Vector((0,0,-1)))[0]
checks=0
for y in range(651,1067,2):
 for x in range(-29,30):
  assert surface(x,y) is None,(x,y)
  checks+=1
 for x in (-120,120):
  assert surface(x,y) is not None,(x,y)
print('Open slot tests',checks,'left and right decks continuous')
for cam in ('Dolly','Crown inspection','Island inspection','Bow inspection'):
 eye=scene.objects[cam]
 inv=eye.matrix_world.inverted() @ mother.matrix_world
 print(cam, tuple(round(n,3) for n in eye.location),eye.data.lens)
 if cam=='Bow inspection':
  coords=[inv@v.co for v in mother.data.vertices]
  print('Frame coverage',[(round(min(v[k]*eye.data.lens/-v.z/w+.5 for v in coords),3),round(max(v[k]*eye.data.lens/-v.z/w+.5 for v in coords),3)) for k,w in [(0,36),(1,20.25)]])
