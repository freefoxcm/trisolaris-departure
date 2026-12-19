import numpy as np,json,math,itertools
from pathlib import Path
D=Path(__file__).resolve().parents[1]
mp=json.loads((D/'maps.json').read_text(encoding='utf8'));ref=json.loads((D.parent/'Triad-R6'/'R6-verified.json').read_text(encoding='utf8'))['views']
ships=mp['ships']
P=np.array([[x,y,z] for x in range(440,1081,20) for y in range(440,1561,20) for z in range(-380,301,20)],float)
bounds=np.array(json.loads((D/'check.json').read_text(encoding='utf8'))['bounds'])
delta=np.full(len(P),1e8)
for ship in ships.values():
 b=np.array(ship['box'])+np.array(ship['location'])
 delta=np.minimum(delta,np.maximum(P+bounds[0]-b.max(0),b.min(0)-P-bounds[1]).max(1))
P=P[delta>40]
print('candidates',len(P))
# conservative bounding boxes for segmented hull
pts=[]
for y,x,w,h in [(-315,98,-35,50),(-182,118,-49,54),(-130,118,-46,54),(-40,77,-40,39),(76,96,-31,39),(200,59,-24,30),(304,22,-18,16)]:
 for t in [-x,x]:
  for z in [w,h]:pts.append([t,y,z])
pts+= [[0,-154,118],[24,-95,91],[-24,-95,91]]
arr=np.array(pts)[None,:,:]+P[:,None,:]
world=np.array(mp['matrix']);arr=arr@world[:3,:3].T+world[:3,3]
scores=[];draw=[]
sup=np.load(D/'supports.npz');theta=np.arange(48)*np.pi/48
ray=np.stack([np.cos(theta),np.sin(theta)])
for key,cam in mp['views'].items():
 a=np.array(cam['world']);p=(arr-a[:3,3])@a[:3,:3]
 pix=(-p[:,:,:2]/p[:,:,2:]*cam['lens']/36-cam['shift'])*[1920,-1920]+[960,540]
 lo=pix.min(1);hi=pix.max(1);draw.append(np.stack([lo,hi],axis=1))
 if key=='Dolly':continue
 score=np.minimum(lo.min(1),([1920,1080]-hi).min(1))
 support=pix@ray
 L=support.min(1);H=support.max(1);del support
 for k in ref[key]['boxes']:
  m,n=sup[key+k]
  gap=np.maximum(L-n,m-H)
  score=np.minimum(score,gap.max(1))
 scores.append(score)
scores=np.stack(scores).T
rank=scores.min(1)*1.2+np.minimum(scores[:,0],50)*1.6+np.minimum(scores,50).mean(1)*.7-abs(P[:,2])*.024-abs(P[:,1]-770)*.023-abs(P[:,0]-620)*.024
for i in np.argsort(rank)[-5:]:print(P[i],scores[i].round(1),np.array(draw)[:,i].round(1))
