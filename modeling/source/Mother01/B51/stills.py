from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from motion import *
# Pairs for matching composition, matching time, and one wider nozzle test.
def detail():
    setup(1600,20)
    if fleet:
        frames=[92,286,501,719,930,1130,1330,1650,1861,1981,2101]
        if v=='B50':passes()
        for f in frames:shot('hi',f)
    else:
        for f in (54,130,174):shot('hi',f)
        if v=='B50':deck()
        shot('hi',174,label='lamp')
        s.timeline_markers.clear()
        c=b.data.cameras.new('尾缘曝光试验');q=b.data.objects.new(c.name,c);s.collection.objects.link(q)
        c.lens=60;c.clip_end=18000;c.dof.use_dof=True;c.dof.aperture_fstop=4.0;c.dof.aperture_blades=9
        aim=V((185.5,-183,1.8));off=V((55,-142,26))
        q.location=aim+off;q.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
        c.dof.focus_distance=off.length
        shot('hi',174,label='engine',c=q)
if __name__=='__main__':detail()
