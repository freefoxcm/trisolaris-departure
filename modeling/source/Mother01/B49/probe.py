from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
o=find('01','舱盖与卷盘')
for start,n in [(6336,51),(7560,81)]:
    for i in range(0,n,4):
        v=np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices[start+i*24:start+i*24+24]])
        print(start,i,np.round(v.mean(0),3))
for i in [0,32,512,808,96,9888]:
    v=np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices[i:i+32]])
    print(i,np.round(v[24:32:2],3))
if fleet:
    for pat in ['舷缘识别灯',' / 1 · 值守检修盖']:
        o=find('20',pat)
        print(np.round(np.array([tuple(p.co) for p in o.data.vertices[:16]]),4))
    for pat in ['台车、套筒','打开的工具','接头、锁扣','三号闸   /   内']:
        o=find('26',pat);log('26',o,{'台车、套筒':'cart','打开的工具':'van','接头、锁扣':'cyl','三号闸   /   内':'gg'}[pat]);print(pat,np.array([tuple(rel('26',o)@V(p)) for p in o.bound_box])[[0,6]])
    for k in ['26','27']:
        for q in fleetmap[k].children_recursive:
            if q.type=='MESH' and any(st in q.name for st in ['背脊','承压盖','尾鳍','主桅 / 浮动','双桅','艉肩整体','主桅 / 波导','艉部','C 环 / 54']):
                print(q.name,np.round(np.array([tuple(rel(k,q)@V(p)) for p in q.bound_box])[[0,6]],1))
