from pathlib import Path
D=Path(__file__).parent
def start(file):
 p=D/(file+'.py')
 q=D/'r1'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def save(file,s):
 compile(s,file,'exec');(D/(file+'.py')).write_text(s,encoding='utf8')
s=start('forge').replace('self.smooth=set();','self.lacquer=[];self.smooth=set();')
s=s.replace("   self.parts.append(obj)","""   if self.lacquer:
    attr=obj.data.attributes.new('panel_space','FLOAT_VECTOR','POINT')
    coords=np.zeros((len(obj.data.vertices),3),np.float32)
    for i,l in self.lacquer:coords[i:i+8,:]=l
    attr.data.foreach_set('vector',coords.ravel())
    self.lacquer.clear()
   self.parts.append(obj)""")
s=s.replace(' def tube(self,p,q,',"""  if min(w,h)>1 and m not in ('glass','honey','gap'):
   self.lacquer.append((len(self.v)-8,[((a-x)/w,(c-y)/h,1) for a,c in xy(x,y,w-r,h-r,k-r*.49)]))
 def tube(self,p,q,""")
save('forge',s)
s=start('surface')
s=s.replace("  g.link(g.mix(faded,oxide,rgb((.068,.052,.047)),-27,236),s['Base Color'])","""  base=g.mix(faded,oxide,rgb((.068,.052,.047)),-27,236)
  # Use actual panel coordinates to weather seams and corners.
  panel=g.make('Attribute',-2100,-530);panel.attribute_name='panel_space'
  sep=g.make('SeparateXYZ',-1840,-512);g.link(panel.outputs['Vector'],sep.inputs[0])
  ux,vy=[g.math('ABSOLUTE',sep.outputs[j],0,-1690,-461-172*j) for j in range(2)]
  field=g.math('MAXIMUM',ux,vy,-1462,-432)
  ripple=g.math('MULTIPLY',.32,g.math('SUBTRACT',brushed,.5,-1417,-609),-1170,-555)
  fray=g.math('ADD',field,ripple,-983,-421)
  patina=g.grad(fray,[(.823,0.),(.997,.41),(.951,.085)],-811,-417)
  ground=g.mix(patina,base,rgb((.033,.024,.019)),76,544)
  burnish=g.grad(fray,[(.975,0.),(.999,.692),(.993,.118)],-513,-490)
  flake=g.mix(burnish,ground,rgb((.274,.227,.178) if metal>.57 else (.147,.116,.09)),273,489)
  g.link(flake,s['Base Color'])""")
s=s.replace("g.link(g.mix(mask,r,rgb((.643,.643,.643)),-66,-86),s['Roughness'])","""g.link(g.mix(burnish,g.mix(mask,r,rgb((.643,.643,.643)),-66,-86),rgb((.323,.323,.323)),141,-83),s['Roughness'])
  q.location=(588,551)
  g.n['Material Output'].location=(1004,551)""")
s=s.replace("(.251,.228,.207),.82,.377","(.188,.172,.157),.79,.439").replace("(.322,.351,.377),.79,.427","(.245,.268,.292),.78,.478").replace(".78,.418",".71,.457")
save('surface',s)
s=start('plates').replace('.29*min((pt-l).length,(pt-r).length),1.34','.168*min((pt-l).length,(pt-r).length),.632')
s=s.replace('self.smooth.update(range(len(self.f),len(self.f)+40*(len(rings)-1)))','self.smooth.update(len(self.f)+n for n in range(40*(len(rings)-1)) if n%5!=4)')
save('plates',s)
s=start('yard').replace("P(5*d,-44,12.19,2,8,1.46,'oxide',.52,.119,'edge')","""def fl(x,y,z):return (x,y,z+13.0+.174*(y+50))
   P(4.1*d,-41,-2,1.2,7.36,2.86,'slate',.57,.108,'pipe',fl)
   for k in range(3):P(4.1*d,-46.94+k*.817,.79,1.041,.221,.173,'oxide' if k!=1 else 'bone',.11,.038,None,fl)""")
s=s.replace('  self.grille(maps,0,-18,18.54,6,9.51,15)','  self.grille(maps,0,-18,18.54,6,9.51,15)').replace("   P(k*12.18,0,.88,1.28,7.92,4.28,'graphite',.847,.223,'edge',F)","""   for j in [-1,1]:
    P(k*12.18,j*3.96,.88,.93,3.91,3.86,'graphite',.71,.141,'pipe',F)
    for h in (-1,1):
     P(k*12.16,j*3.96+h*2.81,4.53,.71,.682,.393,'cobalt',.265,.12,'edge',F)""").replace("P(k*12.19,0,5.09,.94,6.04,.327,'oxide'","P(k*12.19,0,4.62,.51,2.2,.327,'oxide'")
s=s.replace("P(0,2.19,1.81,.397,.448,.23,'amber' if m%2==0 else 'bronze'","P(0,2.19,1.81,.397,.448,.23,'cinder' if m%2==0 else 'bronze'")
i=s.index('    self.lathe(H,[(1.74');j=s.index('  self.rim(F,0,0,1.41',i)
s=s[:i]+"""    length=7.82+(1.29 if a*d<0 else 0)+.71*k+.83*self.t
    self.lathe(H,[(1.01,3.46,'pipe'),(3.87,3.37,'patina'),(4.36,3.42,'cobalt'),(4.61,3.22,'edge'),(length-1.17,2.97,'graphite'),(length-.86,3.06,'slate'),(length-.23,3.02,'pipe'),(length,2.79,'graphite'),(length,2.25,'cinder'),(length-.18,2.13,'edge'),(length-2.21,2.02,'gap'),(length-2.3,1.62,'patina')],12,'gap')
    for u in (-1,1):
     P(0,u*2.931,3.08,1.53,.484,length-2.69,'slate',.35,.094,'pipe',H)
     P(0,u*2.942,length+.348,1.22,.297,.173,'oxide' if u>0 else 'cobalt',.14,.037,'pipe',H)
     for g in range(3):P(u*2.98,0,4.11+g*.839,.417,1.232,.319,'patina' if g==0 else 'cobalt',.14,.048,'edge',H)
    self.lathe(H,[(length-2.6,1.61,'cinder'),(length-2.24,1.58,'honey'),(length-2.169,1.26,'bronze'),(length-2.055,.82,'dark')],8,'glass')
"""+s[j:]
s=s.replace("frame((42*d,-66,16.016),-X,-Y,Z)","frame((42*d,-66,16.016),X,Y,Z)")
s=s.replace("  self.batch('舰桥 ·","  self.batch('舰桥 ·")
s=s.replace("   for x in (7.47,8.93):","""   for j,y in enumerate([-70,-65,-57,-50,-46]):
    for k in [-1,1]:
     x=d*(8.4+k*2.19)
     P(x,y,15.1,.671,1.62,4.77 if j<4 else 4.14,'cobalt',.341,.153,'pipe')
     P(x,y,19.622 if j<4 else 19.104,.49,1.16,.31,'patina' if j==2 else 'slate',.219,.08,'edge')
   for x in (7.47,8.93):""")
s=s.replace("   F=frame((d*(u[1]+u[2]-.81)", """   for k in (0,1):
    s0=.15+.38*k
    y,x,w,h=u.lerp(v,s0)
    self.pipe([(d*(x+w-.22),y,-6.44),(d*(x+w+.11),y,-4.17),(d*(x+w-.224),y,-.54),(d*(x+w-2.21),y,2.36),(d*x,y,1.9)],.163,'pipe' if not k else 'cinder')
   F=frame((d*(u[1]+u[2]-.81)""")
save('yard',s)
