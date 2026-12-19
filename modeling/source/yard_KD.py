from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
import os,sys,json,bpy as b
s=b.context.scene;objects=b.data.objects;S=5000.
exec(Path("pass_KD.py").read_text(encoding='utf-8-sig'))
s.frame_set(820);s['修订']='KD · 三体舰队 · 启航'
test='quick' in sys.argv
if not test:b.ops.wm.save_as_mainfile(filepath=str(Path("Keel-KD.blend").resolve()),copy=True)
exec(Path('views_KC.py').read_text(encoding='utf-8-sig').split('proof(20,(830,')[0].replace('KC-','KD-'))
s.cycles.device='CPU';s.cycles.samples=6 if test else 22
proof(20,(230,268,29),(0,198,0),'Flow',-5,154,820)
if not test:proof(20,(830,769,-111),(0,33,0),'',-6)
