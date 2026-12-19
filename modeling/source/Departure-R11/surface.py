import bpy as b,numpy as np,math,random,json
from pathlib import Path
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parent
s=b.context.scene;s.frame_set(820);dep=b.context.evaluated_depsgraph_get()
roster=json.loads((D.parent/'R10-roster.json').read_text(encoding='utf8'))['active']
out={}
def xyz(q):return [round(v,5) for v in q]
for k,v in roster.items():
 root=s.objects[v['object']];center=root.matrix_world.translation
 role=v['role'];i=int(k);rng=random.Random(997*i)
 # Coordinates below are metres in the fleet frame.
 obs=[a.evaluated_get(dep) for a in [root]+list(root.children_recursive) if a.type=='MESH' and not a.hide_render and not any(n in a.name for n in ['Array.','Radar.','尾焰','尾流','容积','泄压薄雾','流光','散射 ·'])]
 bounds=np.array([a.matrix_world@V(pt)-center for a in obs for pt in a.bound_box])
 lo=bounds.min(0);hi=bounds.max(0)
 tra=[]
 for ob in obs:
  p=ob.matrix_world.inverted()
  tra.append((ob,p,ob.matrix_world.to_3x3(),p.to_3x3()))
 def hit(x,y):
  if ax==2:org=V((x,y,hi[2]+5));d=V((0,0,-1))
  else:org=V((x,lo[1]-5,y));d=V((0,1,0))
  best=None;dist=1e12
  for ob,p,A,B in tra:
   ok,loc,norm,idx=ob.ray_cast(p@(org+center),B@d)
   if not ok:continue
   pt=ob.matrix_world@loc-center
   t=(pt-org).dot(d)
   if t<dist:
    nm=(A@norm).normalized()
    if nm.dot(d)>0:nm=-nm
    dist=t;best=(pt,nm,ob.name)
  return best
 ax=1 if role=='通讯舰' else 2
 top=V((0,-1,0) if ax==1 else (0,0,1));fw=V((0,0,1) if ax==1 else (0,1,0))
 width=float(hi[0]-lo[0]);h1,h2=(lo[2],hi[2]) if ax==1 else (lo[1],hi[1])
 size=float(h2-h1);spots=[];reserved=[]
 for side in (-1,1):
  for kind in range(3):
   # fit housings against actual local planes with a nine point footprint.
   best=None;score=-1
   for attempt in range(88):
    f=rng.uniform(*[(.40,.85),(.14,.48),(.09,.88)][kind])
    x=side*width*rng.uniform(*[(.051,.31),(.089,.32),(.28,.5)][kind])
    if role=='通讯舰':x=rng.choice([-10,38,0])+rng.uniform(-6,6)
    y=h1+f*size
    res=hit(x,y)
    if not res:continue
    P,N,nm=res
    if N.dot(top)<.8 or any((a-P).length<max(L*.86,size*.033) for a,L in reserved):continue
    X=fw.cross(N).normalized();Y=N.cross(X).normalized()
    length=min(size*[.093,.032,.018][kind],[46,16,7][kind])*(1-attempt/110)*rng.uniform(.65,1.12)
    half=length*[.051,.276,.23][kind]
    span=[0];good=True
    for dx,dy in [(-1,-1),(1,1),(1,-1),(-1,1),(0,-.5),(0,.5),(-1,0),(1,0)]:
     q=P+X*dx*half+Y*dy*length*.5
     rr=hit(q.x,q.dot(fw))
     if not rr or abs((rr[0]-P).dot(N))>length*(.014 if not kind else .065):good=False;break
     span.append((rr[0]-P).dot(N))
    if not good:continue
    value=length*(.61+.4*N.dot(top))*(1 if kind<2 else (.15+abs(x)/width*2))
    if value>score:best=[P,X,Y,N,length,half,min(span),max(span),nm];score=value
    if best and attempt>26:break
   if best:
    P,X,Y,N,L,w,mn,mx,nm=best
    spots.append([side,kind,xyz(P),xyz(X),xyz(Y),xyz(N),L,w,mn,mx,nm])
    reserved.append((P,L))
 out[k]=dict(sites=spots,lo=lo.tolist(),hi=hi.tolist())
 print(k,role,[(x[1],round(x[6],1)) for x in spots],flush=True)
(D/'pads.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
