from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from studio import isolate,shoot
isolate()
shoot('Ref',75,12,'09D','09A','09B','09C','09G','10C','18C','19C')
