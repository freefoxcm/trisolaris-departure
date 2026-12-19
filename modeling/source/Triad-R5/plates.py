from forge import *
class Ship(Forge):
 def palette(self,tag,k,H,rr):
  i=self.i
  if k in [2,8] and not tag in ('Blade','Mantle'):return self.C(['gap','pipe','dark','dark','tarnish'])
  if self.U(0,1)<.038:return self.C(['slate','repair','cobalt','dark'])
  if i==0:return self.C(['graphite','graphite','dark','graphite','graphite','slate'] if k in (0,1,11,9,10) else ['dark','graphite','dark','graphite'])
  if i==1:
   if tag in ['Core','Rib']:return self.C(['pipe','slate','graphite','tarnish'])
   return self.C(['shell','shell','ceramic','dust','shell','frost'])
  if tag in ['Arch','Cheek']:return self.C(['pipe','slate','dark','dust'])
  return self.C(['bone','shell','shell','dust','ceramic','frost']) if k in (0,1,10,11) else self.C(['slate','slate','alloy'])
 def segment(self,tag,d,rows,span):
  self.batch({'Core':'龙骨','Shoulder':'肩舱','Bridge':'舰桥','Jaw':'侧颚','Prong':'导光脊','Mantle':'尾段整流罩','Pod':'武器舱外甲','Rib':'横梁','Cheek':'下颚','Blade':'翼刃','Arch':'拱架'}[tag]+(' · 左' if d<0 else ' · 右' if d else ''))
  i=self.i;t=self.t
  if tag=='Blade':
   rows=[(y if y<8 else 8+(y-8)*(.78+.08*t),w,h-(4 if y>20 else 0),l-(4 if y>20 else 0),x) for y,w,h,l,x in rows]
  if tag=='Shoulder' and t:rows=[(y-3 if y<-75 else y,w,h+.85,l,x) for y,w,h,l,x in rows]
  if tag=='Mantle' and t:rows=[(y,w*(1.04 if y>40 else 1),h,l,x) for y,w,h,l,x in rows]
  if tag=='Core' and i==2 and t:rows=[(y+5 if y>80 else y,w,h,l,x) for y,w,h,l,x in rows]
  def world(a):return V((a[1]*d,a[0],a[2])) if span else V(a)
  def section(row):
   r=[world(q) for q in outline(*row)]
   return r
  rings=[section(r) for r in rows]
  # The visible shoulder has a recessed shadow line beneath an overhanging strake.
  self.loft(rings,'dark',lambda j,k:'gap' if k in (2,8) else 'dark','graphite')
  P=self.panel
  for j,(R,S) in enumerate(zip(rings,rings[1:])):
   for k in range(12):
    a,b0=R[k],R[(k+1)%12];c,e=S[k],S[(k+1)%12]
    W=min((b0-a).length,(e-c).length);H=rows[j+1][0]-rows[j][0]
    N=(b0-a).cross(c-a).normalized()
    if span:N*=-d
    if W<.52 or H<1:continue
    # Seams and tile breaks are authored separately for each course.
    # Add a substructure only in open service trenches.
    trench=k in (2,8) and tag not in ['Arch','Blade','Mantle','Rib','Prong']
    if trench:
     def channel(u,v,h):return lerp(lerp(a,b0,u),lerp(c,e,u),v)+N*h
     for f in [.067,.922]:
      self.tube(channel(f,.01,0),channel(f,.99,0),.135,'pipe',8)
     cnt=max(1,round(H/self.U(5.37,11.41)))
     for jj in range(cnt):
      q=(jj+.5)/cnt
      def deck(x,y,z):return channel(.5+x/W,q+y/H,z)
      P(0,0,-.30,W*.411,H/cnt*.462,.469,self.C(['graphite','dark','dark','graphite']),.28,.084,'edge',deck)
      if W>2.5:
       if jj%4==1 or self.U(0,1)<.18:
        self.slot(deck,0,0,.196,.124,H/cnt*.216,self.C(['warm','glass','glass','ice']))
       else:
        for kk in range(self.r.randint(1,3)):
         P(-W*.211+.41*kk,0,.128,.1,H/cnt*.32,.225,self.C(['gap','edge','pipe']),.052,.024,None,deck)
     continue
    main=k in (11,5)
    wcount=1 if W<9 else max(1,round(W/self.U(8.3,16.3)))
    if tag in ['Prong','Jaw'] or k in [1,3,7,9]:wcount=1
    ycount=max(1,round(H/self.U(10,18.1)))
    if tag in ['Mantle','Shoulder','Pod','Blade'] and k==11:ycount=max(1,round(H/19.8))
    for ix in range(wcount):
     ends=[0]+[(g+self.U(-.154,.154))/ycount for g in range(1,ycount)]+[1]
     for jt,(ya,yb) in enumerate(zip(ends,ends[1:])):
      u=(ix+.5)/wcount;v=(ya+yb)/2
      ww=W/wcount;hh=(yb-ya)*H
      gap=min((.019 if jt%3 else .043) if tag=='Mantle' else (.036 if jt%3 else .069),ww*.05,hh*.05)
      wa=(ww-gap)*.5;ha=(hh-gap)*.5
      rise=self.U(-.011,.023) if tag=="Mantle" else self.U(-.024,.046)
      def panelmap(x,y,z):
       F=u+x/W;T=v+y/H
       return lerp(lerp(a,b0,F),lerp(c,e,F),T)+N*(z+rise)
      mat=self.palette(tag,k,H,jt)
      if i==0 and tag in ('Core','Shoulder','Bridge','Jaw') and k in [0,1,9,10,11]:
       mat={'graphite':'ironpaint','slate':'ashpaint','repair':'ashpaint'}.get(mat,mat)
      # Fleet colours are on selected panels rather than continuous bands of paint.
      if (tag=='Shoulder' and j==2 and jt==0 and k in [0,1,9,10,11]) or (tag=='Mantle' and j==1 and jt==0 and k in [1,2,3,7,8,9]) or (tag=='Blade' and j==1 and jt==0 and k in [0,1,10,11]):mat='oxide'
      if tag=='Mantle' and j in [1,2] and k==11 and ix in (0,wcount-1):mat='slate'
      if tag=='Prong' and k==11:mat='dark'
      if k==5 and i==1 and jt%3==1:mat='repair'
      P(0,0,-.29,wa,ha,.73,mat,min(.139 if tag in ("Mantle","Bridge","Pod") else .288,wa*.13,ha*.105),min(.084 if tag in ("Arch","Blade","Jaw","Cheek","Shoulder") else .052,wa*.056,ha*.062),'edge' if self.U(0,1)<.31 else mat,panelmap)
      if tag!='Prong' and min(wa,ha)>1.47:
       self.score(panelmap,wa,ha,mat,tag,k)
      self.fasten(panelmap,wa,ha,mat,tag,k)
      if mat in ["oxide","ceramic","shell","bone","ashpaint"] and min(wa,ha)>2.45 and k in [0,1,10,11] and (jt+ix+j)%2==0:
       self.scuff(panelmap,wa,ha,mat,tag,k,j,ix,jt)
      if tag in ('Rib','Prong'):continue
      if (tag=='Bridge' and k in (0,10,11)) or (tag=='Pod' and k==11 and j<2) or (tag=='Mantle' and k in [0,1,9,10,11] and j in [1,2]):continue
      if tag=='Pod' and k in (0,1,9,10):continue
      if i==2 and tag in ['Core','Arch','Bridge','Blade'] and k in (0,1,10,11):
       if j%2==0 and k==11 and ix==0 and min(wa,ha)>3.6 and jt==0:
        self.hatch(panelmap,0,0,.403,wa*.58,ha*.61,mat)
       continue
      self.facekit(panelmap,wa,ha,mat,self.U(0,1)<(.455 if k in [0,1,4,5,6,7,9,10,11] else .265),jt)
  # Faceted longitudinal caps and small serviced end covers.
  for it in [0,-1]:
   y,w,h,l,off=rows[it]
   if span or tag in ['Core','Shoulder','Rib','Arch','Cheek','Bridge','Jaw'] or (tag=='Pod' and not it or tag=='Mantle' and it):continue
   def cap(x,z,v):return (off+x,y+v*(1 if it else -1),(h+l)/2+z)
   P(0,0,-.1,w*.78,(h-l)*.32,.36,'slate',.73,.085,'edge',cap)
   P(0,0,.23,w*.714,(h-l)*.28,.19,'dark',.61,.062,None,cap)
   if w>4:
    for k in range(3):
     self.slot(cap,(k-1)*w*.43,0,.419,w*.16,.28,'ice' if i else 'amber')
 def spine(self,rows,mat,edge='pipe',corner=.48):
  rings=[]
  fillet=self.i in [0,2] and min(min(w,h) for y,x,z,w,h in rows)>.45
  for y,x,z,w,h in rows:
   k=min(w,h)*corner
   path=[V((x+u,y,z+v)) for u,v in [(w,-h+k),(w-k,-h),(-w+k,-h),(-w,-h+k),(-w,h-k),(-w+k,h),(w-k,h),(w,h-k)]]
   if not fillet:rings.append(path);continue
   ring=[]
   for j,pt in enumerate(path):
    l,r=path[j-1],path[(j+1)%8];w0=min(.168*min((pt-l).length,(pt-r).length),.632)
    a=pt+(l-pt).normalized()*w0;c=pt+(r-pt).normalized()*w0
    for k in range(5):
     t=k/4;ring.append((1-t)**2*a+2*(1-t)*t*pt+t*t*c)
   rings.append(ring)
  if fillet:
   self.smooth.update(len(self.f)+n for n in range(40*(len(rings)-1)) if n%5!=4)
  self.loft(rings,mat,lambda j,k:edge if ((k//5 if fillet else k)%2==0) else mat)
 def run(self):
  build_silhouette(self.i,self.t,self.segment)
  self.batch('推进段')
  [self.alpha,self.beta,self.gamma][self.i]()
  self.refit()
  self.underside()
  self.batch()
  if self.i==1:
   for part in self.parts:
    part.data.transform(Matrix.Diagonal((-1,-1,1,1)))
    part.name=part.name.replace('左','*').replace('右','左').replace('*','右')
    part.data.update()
  return self.parts
