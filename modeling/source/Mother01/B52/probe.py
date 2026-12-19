import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from survey import *
from mathutils.bvhtree import BVHTree
def info(k,q,ranges):
    M=rel(k,q)
    print(q.name,len(q.data.vertices),'matrix',np.array(M).round(5).tolist())
    for a,stop in ranges:
        data=np.array([tuple(M@p.co) for p in q.data.vertices[a:stop]])
        print(a,stop,data.min(0).round(3),data.max(0).round(3))
if fleet:
    for k,pat in [('12','待机百叶'),('14','高开度散热')]:
        q=find(k,pat);info(k,q,[(0,32),(128,160),(160,192),(192,224)])
    for pat,rs in [('闭合压力门',[(3160,4144),(3160,3192)]),('玻璃夹层',[(0,4970)]),('机械压锁',[(0,960),(960,1184),(1184,1216)])]:
        info('27',find('27',pat),rs)
    for ob in fleetmap['27'].children_recursive:
        if ob.type=='FONT':print(ob.data.body,ob.location[:])
    for k in ['01','05','06','08','09','12','14','16','20','21','22','24','25','26','27']:
        print('lamp',k,[(q.name,round(q.data.energy,1),bool(q.data.animation_data),q.data.users) for q in fleetmap[k].children_recursive if q.type=='LIGHT' and not any(t in q.name for t in ['尾','反照','尾缘','脊','喷流'])][:4])
else:
    bg=b.context.evaluated_depsgraph_get()
    tests=[]
    for q in [r]+list(r.children_recursive):
        if q.type!='MESH' or q.hide_render:continue
        pts=np.array([tuple(q.matrix_world@V(p)) for p in q.bound_box])
        if all(pts.min(0)<[420,97,-85]) and all(pts.max(0)>[400,75,-105]):
            tests.append((q,BVHTree.FromObject(q,bg),q.matrix_world.inverted()))
    for y in [77,78.5,80,81,83,85,87,89,91,93,95]:
        xs=[]
        for x in [402,404,406,408,410,412,414,416,418]:
            li=[]
            for q,tr,inv in tests:
                pt=tr.ray_cast(inv@V((x,y,-82)),inv.to_3x3()@V((0,0,-1)))[0]
                if pt:li.append(((q.matrix_world@pt).z,q.name[-5:]))
            h,name=max(li,default=(-999,'?'))
            xs.append(str(round(h,2))+name)
        print(y,*xs)
