from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r2'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('surface').replace("swatches={","""swatches={
'cinder':((.083,.054,.041),.82,.488),'patina':((.136,.096,.072),.77,.397),'cobalt':((.081,.111,.147),.78,.418),""")
s=s.replace('g.link(col,s[\'Base Color\'])','''# Dirt collects in occluded seams while the rubbed edges catch grazing light.
  ao=g.make('AmbientOcclusion',-1440,-950);ao.inputs['Distance'].default_value=1.63;ao.samples=4
  basin=g.math('MULTIPLY',ao.outputs['AO'],g.math('ADD',.47,brushed,-1100,-1040),-825,-830)
  mask=g.grad(basin,[(.17,.77),(.97,0.),(.65,.48),(.78,.059)],-578,-830)
  oxide=g.mix(mask,col,rgb(mult(c,.101) if metal>.7 else (.068,.043,.028)),-90,524)
  g.link(oxide,s['Base Color'])''').replace("g.link(r,s['Roughness'])","g.link(g.mix(mask,r,rgb((.643,.643,.643)),-66,-86),s['Roughness'])")
s=s.replace('(.132,.211,.335)','(.238,.316,.441)').replace('(.052,.064,.084)','(.068,.081,.101)').replace('.83,.333','.74,.413').replace('5.3,2.4','4.84,4.13').replace('=.183','=.263').replace('=.013','=.018')
s=s.replace('energy=energy','energy=energy').replace('5.7)','8.9)').replace('3.8)','6.3)').replace('=.107','=.286')
s=s.replace('s.use_nodes=True;g=',"s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.17\n s.use_nodes=True;g=")
put('surface',s)
s=get('forge').replace("(.51,.72,'tarnish'),(.24,.69,'tarnish')","(.51,.72,'cinder'),(.24,.69,'cobalt')").replace("'pipe' if k%4 else 'tarnish'","self.C(['cinder','pipe','patina','cobalt','pipe','cobalt'])").replace('0,.31,.048','0,.31,.017')
s=s.replace("  self.panel(x,y,z+.18,r*.42,r*.07,.1,'dark',.06,.022,None,F)","""  for j in range(8 if r<3 else 16):
   a=tau*j/(8 if r<3 else 16)
   self.tube(L(r*.805*cos(a),r*.805*sin(a),.067),L(r*.805*cos(a),r*.805*sin(a),.286),r*.044,'patina' if j%3 else 'edge',8)
  self.panel(x,y,z+.169,r*.29,r*.06,.094,'dark',.06,.022,None,F)
  if r>1.2:
   for d in (-1,1):
    self.panel(x+d*r*.51,y,z+.168,.067,r*.16,.12,'ochre',.027,.009,None,F)""")
put('forge',s)
s=get('yard')
s=s.replace("self.tube((d*19,y+1,z),(d*23,y-1,z),.28,'ochre')","""self.pipe([(d*19,y+1,z),(d*21,y-.2,z-.31),(d*24.1,y-.2,z-.31),(d*25.61,y+2.7,z*1.14)],.241,'tarnish')
    self.tube((d*24.66,y+.81,z*1.06),(d*25.61,y+2.7,z*1.14),.514,'slate')""")
s=s.replace("self.rack(frame((d*20,35,-1),Y,Z,X*d),0,0,.48,2.9,3.41)","""self.transition(d)""")
s=s.replace("P((k-.5)*3.2,(a+c)/2,.311,.158,(c-a)*.5-.63,.16,'amber' if k else 'tarnish',.165,.048,None,rim)","""if k:
      for side in (-1,1):
       P(1.6+side*.56,(a+c)/2,.236,.238,(c-a)*.5-.28,.54,'bronze' if side==1 else 'pipe',.141,.073,'dark',rim)
      for j in range(3):
       h=(c-a)/6
       P(1.6,a+h*(2*j+1),.31,.32,h-.29,.127,'honey',.11,.028,None,rim)
       P(1.6,a+h*(2*j+1),.41,.181,h-.36,.118,'amber',.119,.024,None,rim)
     else:
      for j in range(7):
       P(-1.6,a+(c-a)*(j+.5)/7,.311,.546,.39,.104,'patina' if j%3 else 'alloy',.127,.026,None,rim)""")
s=s.replace("    for m in [0,1,2]:","""    for u in (-1,1):
     B([(y,d*(x+sign*1.94+u*.58),z+.659,.258,.341) for y,x,z in path],'cobalt','pipe')
    for m in [0,1,2]:""").replace("z+.626,.283,.138","z+.634,.38,.173")
s=s.replace("0,94.94,-6.5","0,94.94+t*5,-6.5").replace('d*26.68','d*28.41').replace('d*27,10,2.5','d*28.72,10,2.5')
s=s.replace("P(0,-26,20.04","P(0,-26,18.04").replace('13.44,1.865','13.44,3.865')
s=s.replace("  self.grille(maps,0,-18,18.74,6,9.51,15)","  P(0,-18,16.3,6.18,9.66,2.66,'slate',.82,.16,'pipe')\n  self.grille(maps,0,-18,18.91,6,9.51,15)")
s+="""
 def transition(self,d):
  B=self.spine;P=self.panel
  # Nested cheek shells and wing fairings follow independent curved stations.
  for j in range(4):
   a=[(15,17,6,6),(26,17,6.83,7.3),(39,15.8,6.51,7.91),(53,13.7,5.67,7.09),(62,12.3,4.89,5.8)]
   u,v=V(a[j]),V(a[j+1])
   rows=[]
   for f,r in [(0,.84),(.058,.973),(.21,1),(.82,1),(.94,.982),(.99,.884)]:
    y,x,w,h=u.lerp(v,f);rows.append((y,x*d,-2-3*(j+f)/4,w*r,h*r))
   B(rows,['cobalt','slate','cobalt','slate'][j],'cobalt',.506)
   F=frame((d*(u[1]+u[2]-.81),u[0]+3,-3-j*.66),Y,Z,d*X)
   P(0,0,-1.56,2.35,2.76,2.61,'dark',.77,.151,'pipe',F)
   self.hatch(F,0,0,1.04,1.96,2.38,'slate' if j%2 else 'cobalt')
   for k in range(3):
    P(.86,-1.06+k*.29,1.189,.53,.052,.072,'stencil' if k else 'ochre',.041,.007,None,F)
  for j in range(3):
   y=-36+10*j;x=64+4.74*j;z=5-j*3.62
   rings=[]
   for h in range(6):
    a=h*.2;w=1-.136*abs(2*a-1)**3
    rings.append([(d*(x+a*4.8+10.56*w*cos(k*tau/18)),y+a*11,z-3.6*a+9.194*w*sin(k*tau/18)) for k in range(18)])
   self.loft(rings,'cobalt',lambda l,k:'pipe' if l in (1,5) else 'slate' if k%4 else 'cobalt')
   for side in (-1,1):
    self.tube((d*(x+side*7),y,z+6.08),(d*(x+4.8+side*7),y+11,z+2.52),.58,'alloy')
"""
put('yard',s)
