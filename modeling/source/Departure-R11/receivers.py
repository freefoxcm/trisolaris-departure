import numpy as np
from pathlib import Path
for name,j in [('Escort',46),('Escort.003',46),('Scout',51),('Supply',10),('Supply.001',10),('Watch',55),('Mothership',-1),('Relay.25',-1)]:
 m=np.load('Voyage180/'+name+'.npz');p,t,mat,n=[m[k] for k in ['p','t','m','mats']]
 print(name)
 for i,z in enumerate(n):
  if i==j or (name=='Mothership' and ('霜蓝' in z or '散射' in z)) or name=='Relay.25' and '舱灯' in z:
   q=p[t[mat==i]].reshape(-1,3)
   if len(q):print(i,z,q.min(0).round(1),q.max(0).round(1),len(q))
 if name=='Relay.25':
  for z in [-39,-34,-18,0,18]:
   q=p[(abs(p[:,2]-z)<2)&(p[:,1]<0)&(p[:,1]>-66)]
   if len(q):print(z,q.min(0).round(1),q.max(0).round(1))
