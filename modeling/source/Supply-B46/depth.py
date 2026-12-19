import numpy as np
def trace(file,scale,axis,xs,ys):
 a=np.load('Voyage180/'+file+'.npz')
 p=a['p']/scale;t=a['t'];m=a['m']
 u,v,w=np.moveaxis(p[t][:,:,[i for i in range(3) if i!=axis]+[axis]],1,0)
 e=v-u;f=w-u
 d=e[:,0]*f[:,1]-e[:,1]*f[:,0];d[abs(d)<1e-9]=np.nan
 print('axis',axis,xs)
 for y in ys:
  line=[]
  for x in xs:
   t1=((x-u[:,0])*f[:,1]-(y-u[:,1])*f[:,0])/d;t2=(e[:,0]*(y-u[:,1])-e[:,1]*(x-u[:,0]))/d
   q=(t1>=0)&(t2>=0)&(t1+t2<=1)
   line.append('%5.1f'%np.max((u[:,2]+t1*e[:,2]+t2*f[:,2])[q],initial=-1))
  print(y,' '.join(line))
trace('Supply',[1,1,1],2,[0,5,8,14,23,30,35,38],[-108,-100,-93,-84,-70,-40,-12,0,14,26,40,46,53,59,65,72,80,88,95,100])
trace('Supply',[1,1,1],0,[-92,-66,-30,-12,2,12,21,31,53,58,62,66,70,74,78],[0,4,8,10.3,11.6,13,15])
trace('Supply',[1,1,1],1,[0,3,7,11,14,16,19],[-3,0,3,5,7])
