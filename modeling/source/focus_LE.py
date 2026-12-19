import bpy as b, json
from pathlib import Path
from mathutils import Quaternion,Vector
s=b.context.scene
s.frame_set(820)
for shot in ['Aft06','Detail08','Deck15','Bow07','Port16','Low17']:
 c=json.loads(Path('LC-'+shot+'.json').read_text())
 o=b.data.objects[c['object']]
 p=Vector(c['position'])
 q=Quaternion(c['rotation']).inverted()
 side=6 if shot=='Port16' else 7
 vs=[o.matrix_world@v.co for v in o.data.vertices if any(g.group==side for g in v.groups)]
 center=sum(vs,Vector())/len(vs)
 x,y,z=q@(center-p)
 x=.5-c['shift'][0]-x/z*c['lens']/36
 y=.5+(c['shift'][1]+y/z*c['lens']/36)*16/9
 print(shot,round(x,3),round(y,3))
