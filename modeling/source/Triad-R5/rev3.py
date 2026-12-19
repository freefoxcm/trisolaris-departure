from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r2'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('forge').replace('coords[i:i+8,:]=l','coords[i:i+len(l),:]=l')
i=s.index('  self.loft([[F(a,c,z+f)');j=s.index(' def tube',i)
s=s[:i]+"""  if min(w,h)>1.32 and d>.42 and getattr(F,'__name__','')=='panelmap':
   # Preserve cut corner boundaries and tessellate the warped outer skin in surface space.
   def profile(e,f):
    a=xy(x,y,w-e,h-e,k-e*.49)
    line=[]
    for j,((u,v),(uu,vv)) in enumerate(zip(a,a[1:]+a[:1])):
     cuts=1 if j%2 else 4
     for q in range(cuts):line.append((x+(u+(uu-u)*q/cuts-x)*f,y+(v+(vv-v)*q/cuts-y)*f))
    return line
   rings=[];first=len(self.v);nf=len(self.f)
   for high,e in steps:
    rings.append([F(a,c,z+high) for a,c in profile(e,1)])
   n=len(rings[0])
   for a in [1,.811,.616,.417,.206]:
    line=profile(r,a)
    if a<1:rings.append([F(u,v,z+d) for u,v in line])
    self.lacquer.append((first+(len(rings)-1)*n,[((u-x)/w,(v-y)/h,1) for u,v in line]))
   self.loft(rings,m,lambda j,l:(edge or m) if j==3 else ('gap' if j==1 else m))
   self.smooth.update(range(nf+3*n,len(self.f)-2));self.smooth.add(len(self.f)-1)
  else:
   self.loft([[F(a,c,z+f) for a,c in xy(x,y,w-e,h-e,k-e*.49)] for f,e in steps],m,lambda j,l:(edge or m) if j==3 else ('gap' if j==1 else m))
   if min(w,h)>1 and m not in ('glass','honey','gap'):
    self.lacquer.append((len(self.v)-8,[((a-x)/w,(c-y)/h,1) for a,c in xy(x,y,w-r,h-r,k-r*.49)]))
"""+s[j:]
save('forge',s)
s=start('surface').replace(".39,.43)",".168,.543)").replace(".74,.413)",".769,.471)").replace(".61,.384)",".61,.432)").replace('5.33,3.01','5.12,4.34')
s=s.replace("  s['Metallic'].default_value=metal;", """  if name in ('oxide','shell','ceramic','frost','graphite','bone'):s['Specular IOR Level'].default_value=.317
  s['Metallic'].default_value=metal;""")
s=s.replace(".32,-972,0",".32,-972,0").replace('(.23,.612,1.2)','(.24,.608,1.3)').replace('segments=320,ring_count=160','segments=512,ring_count=256')
save('surface',s)
s=start('yard').replace('(103,8.58,14.31,1.49),(106,8.46,12.62,.512)','(101,8.48,12.92,1.38),(103.6,8.21,10.92,.519)')
s=s.replace(' def backbone(self):',"""   def shroud(x,y,h):
    return (x,99.25+y,d*(10.46-.265*y+h))
   P(0,0,-1.44,9.51,4.08,1.76,'slate',1.22,.193,'edge',shroud)
   for t in (-1,1):
    P(t*12.31,0,-4.37,1.26,4.29,4.74,'cobalt',.697,.171,'pipe',shroud)
    for j in range(4):P(t*12.31,-2.68+1.57*j,.241,.921,.368,.213,'pipe' if j%2 else 'patina',.142,.052,'edge',shroud)
    self.grille(shroud,t*4.92,0,.28,3.9,3.48,8)
 def backbone(self):""")
s=s.replace('    for y,z in [(-37.22,17),(-37.21,12)]:','    for y,z in [(-37.22,17),(-37.21,12)]:')
s=s.replace('   x=28+j*3.34\n   self.pipe','''   x=28+j*3.34
   F=frame((d*x,-36.21,12.12-j*.367),d*X,Z,Y)
   P(0,0,-4,.963,1.161,4.453,'slate',.381,.137,'pipe',F)
   self.lathe(F,[(.246,.742,'dark'),(.572,.827,'pipe'),(.681,.791,'tarnish'),(.775,.678,'edge'),(.847,.556,'cobalt')],24,'dark')
   self.tube(F(0,0,.811),F(0,.811,.812),.372,'patina',20)
   self.pipe''')
s=s.replace('(d*x,-36,11.57),(d*x,-39,9.52)','(d*x,-35.66,13.35-j*.367),(d*x,-35.49,12.29-j*.367)')
s=s.replace("for y,z in [(-37.22,17),(-37.21,12)]:","for y,z in [(-37.22,17)]:")
save('yard',s)
s=start('build').replace('if rev==2 and i==1','if rev in (2,4) and i==1')
save('build',s)
