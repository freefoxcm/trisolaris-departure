"""Two temporary inspection cameras on Watch.001. No changes saved to the scene."""
from pathlib import Path
import bpy as b, json, os, math
from math import radians
from mathutils import Vector,Matrix
s=b.context.scene;objects=b.data.objects;S=5000.
exec(Path('views_KC.py').read_text(encoding='utf-8-sig').split('proof(20,(830,')[0])
o=objects['Radar.21'].parent
for obj in s.objects:
 if obj.type=='MESH' and obj.parent and obj!=o and obj.parent!=o: obj.hide_render=True
s.cycles.device='CPU'
s.cycles.samples=16;s.cycles.max_bounces=5;s.cycles.use_denoising=True
s.render.resolution_x=s.render.resolution_y=1440
proof(21,(0,-525,0),(0,-187,0),'Stern',0,154)
s.render.resolution_x=1680;s.render.resolution_y=1260
proof(21,(195,-437,52),(0,-143,0),'SternDetail',0,245)
