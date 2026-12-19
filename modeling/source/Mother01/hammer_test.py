from mathutils.bvhtree import BVHTree
if True:
 pts=[];polys=[];ix=[];names=[]
 for ob in ships.objects:
  me=ob.data;i=len(pts);pts.extend([v.co.copy() for v in me.vertices])
  mx=-1
  for f in me.polygons:
   data=[i+v for v in f.vertices]
   if min(data)>mx:
    names.append(ob.name);mx=max(data)
   mx=max(mx,max(data));ix.append(len(names)-1);polys.append(data)
 forest=list(range(len(names)))
 def rooti(i):
  while forest[i]!=i:
   forest[i]=forest[forest[i]];i=forest[i]
  return i
 tree=BVHTree.FromPolygons(pts,polys,epsilon=.015)
 for a,c in tree.overlap(tree):
  if ix[a]!=ix[c]:
   u,v=rooti(ix[a]),rooti(ix[c]);forest[max(u,v)]=min(u,v)
 groups={}
 for i,ii in enumerate(ix):
  groups.setdefault(rooti(ii),set()).update(polys[i])
 print('SHELLS',len(groups),'PARTS',len(names))
 for j,ls in sorted(groups.items(),key=lambda pair:-len(pair[1]))[:50]:
  arr=np.array([pts[p] for p in ls]);print(names[j],len(ls),arr.mean(0).round(1),np.ptp(arr,axis=0).round(1))
