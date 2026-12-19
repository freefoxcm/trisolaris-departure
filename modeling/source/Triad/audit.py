from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surface import *
from yard import Vessel
from contact import check
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
mats=palette()
for t in [0,1]:
 for i,ids in enumerate([('08','17'),('15','16'),('22','23')]):
  a=Vessel(i,t,ids[t],s.collection,mats)
  check(a.serial,a.run())
