jshots=[[5,[173,346,288],[0,-8,0],""],[4,[218,-389,340],[0,-18,2],"Aft"],[12,[0,-52,480],[0,-20,0],"Top"]]
# JL. Broad ray-like shoulders sweep back into the tapered hull.
def ray_shell(i,j):
 p=Fold(i);inv=p.ax.inverted()
 cap=p.o.vertex_groups[-1].index
 def smooth(a,b,x):
  u=max(0.,min(1.,(x-a)/(b-a)));return u*u*(3.-2.*u)
 W=(81.,77.,71.,94.,88.,75.,74.,79.)[j]
 stop=(120,118,121,119,117,122,119,120)[j]
 sw=(68,63,69,74,64,72,66,71)[j]
 aft=(25.,24.,26.,26.,24.,26.,25.,26.)[j]
 reach=(134.,125.,111.,171.,148.,132.,111.,124.)[j]
 for v in p.bm.verts:
  q=inv@v.co
  x=abs(q.x);s=1 if q.x>0 else -1
  if cap in v[p.layer]:
   f=x/W
   if f>.865:
    d=x-.865*W
    f=.865+2.*d/(W+math.sqrt(W**2+34.*d/.135**2))
   k=max(0.,(f-.865)/.135)
   lip=stop-119.+21.*sin(pi*f/.91)-27.*f*f-(sw-65.)*f**5-7.*k*k-aft
   lead=stop-21.-55.*f-51.*f*f-(sw-50.)*f**5-16.04*k*k-aft
   t=(q.y-lip)/(lead-lip)
   # Leave the central spine and insignia unchanged.
   if f<.166:continue
   u=(x-.166*W)/(.834*W+8.5)
   q.x+=s*(reach-W-8.5)*u*(1.38*u-.38*u*u)
   root=smooth(.17,.39,f)
   # Long trailing fillet with a hollow between the shoulder and the foil tip.
   opening=40.*root*(1.-smooth(.38,.79,f))
   q.y+=27.*smooth(.38,1.,f)-opening*(1.-t)+5.5*math.sin(math.pi*smooth(.18,.95,f))*t
   q.z+=root*(1.-smooth(.395,.63,f))*max(0.,1.-t)**2*2.25
   q.z+=4.*smooth(.77,1.,f)
  else:
   # A projective taper preserves flat panels and the fit of the stern details.
   if q.y>=-14.:continue
   dist=-14.-q.y;factor=1.+dist*.00520
   q.x/=factor;q.z/=factor
   q.y=-14.-dist*1.57/factor
  v.co=p.ax@q
 p.finish()
for jl_j,jl_i in enumerate((1,2,3,4,10,11,12,13)):ray_shell(jl_i,jl_j)
s['修订说明']='三体舰队 · 鳐形护卫舰，低平前盾、宽肩、回收的翼根与收窄尾段。'
# end JL
