import bpy as b,math
from mathutils import Matrix
# Numerical integration over polar cross-sections would ignore local occlusion.
# Instead union all projected triangle spans along parallel scan lines in the ring plane.
s=b.context.scene
s.frame_set(820)
def area(o,pose,h=.18):
 mesh=o.data;mesh.calc_loop_triangles()
 points=[pose@v.co for v in mesh.vertices]
 strips={}
 for tri in mesh.loop_triangles:
  a,c,d=sorted((points[i] for i in tri.vertices),key=lambda v:v.z)
  if d.z-a.z<1e-7:continue
  k=(d.x-a.x)/(d.z-a.z)
  for u,v in ((a,c),(c,d)):
   if v.z-u.z<1e-7:continue
   j=(v.x-u.x)/(v.z-u.z)
   for t in range(math.ceil(u.z/h),math.ceil(v.z/h)):
    x=a.x+(t*h-a.z)*k;y=u.x+(t*h-u.z)*j
    strips.setdefault(t,[]).append((min(x,y),max(x,y)))
 total=0.
 for spans in strips.values():
  last=-1000
  for left,right in sorted(spans):
   if right>last:total+=right-max(left,last);last=right
 return h*total
for n in (20,21):
 ring=b.data.objects['Radar.%d'%n]
 inner=b.data.objects['Array.%d'%n];ship=ring.parent
 pose=Matrix.Rotation(math.radians(-14),4,'X')@Matrix.Translation(-ring.location)
 for step in (.24,.12):
  hull=area(ship,pose,step)
  ar=area(inner,Matrix.Identity(4),step)
  aperture=math.pi*72.10**2-hull
  print('FILL',n,step,round(hull,2),round(ar,2),round(100*ar/aperture,2))
