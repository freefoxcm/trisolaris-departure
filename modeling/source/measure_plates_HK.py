import bpy as b,json
result={}
for obname in ('Watch','Watch.001'):
 obj=b.data.objects[obname]
 cells={}
 for k in (1,3):
  upper=k==1
  zone=[v.co.z if upper else -v.co.z for v in obj.data.vertices if abs(v.co.x)<14.5 and -30<v.co.y<18]
  peak=max(zone)
  surface=25.06 if upper else 18.07
  cells['dorsal' if upper else 'ventral']=[round(x,4) for x in (peak,surface,peak-surface)]
 result[obname]=cells
print("DETAIL "+json.dumps(result))
