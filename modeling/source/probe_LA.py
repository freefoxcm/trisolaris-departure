from pathlib import Path
exec(Path('yard_JF.py').read_text(encoding='utf-8-sig').split('def coat_ship')[0])
for i in [5,6,7,14,15,16]:
 o=vessels[i];ax=axes(i)
 print(i,o.name,len(o.data.vertices),[g.name for g in o.vertex_groups])
 if i==5:
  for k,mt in enumerate(o.data.materials):
   if mt:print(k,mt.name)
 for y in [-32,-24,-18,-12,-6,0,6,12,18,24,30,36,42,48,54,60]:
  l=[]
  for x in range(0,33,2):
   yes,pt,no,k=o.ray_cast(ax@Vector((x,y,60)),ax.to_3x3()@Vector((0,0,-1)))
   if yes:l.append('%.1f/%d'%((ax.inverted()@pt).z,o.data.polygons[k].material_index))
  if i==5 or (i<8 and y in [-18,-12,-6,6,30]):print(y,*l)
print(s.render.engine,s.cycles.device,s.render.resolution_percentage,s.camera.name)
