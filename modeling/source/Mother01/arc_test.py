import bpy as b,numpy as np
from pathlib import Path
s=b.context.scene
core=b.data.collections['07  /  前垂艏与分层舰尾']
candidates=list(core.all_objects)
exec((Path(__file__).parent/'hammer_test.py').read_text(encoding='utf8').replace('for ob in ships.objects:',"for ob in candidates:\n  if ob.type!='MESH':continue").replace('[:50]','[:22]'))
