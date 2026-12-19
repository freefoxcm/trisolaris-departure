from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from shoot import *
rig()
stills('B39',1600,9,'ALM')
