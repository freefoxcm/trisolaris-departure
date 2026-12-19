from pathlib import Path
D=Path(__file__).parent
def revise(name,fn):
 p=D/(name+'.py')
 base=D/'r1'/p.name
 if not base.exists():base.write_bytes(p.read_bytes())
 p.write_text(fn(base.read_text(encoding='utf8')),encoding='utf8')
def surf(s):
 s=s.replace("'graphite':((.083,.092,.105),.72,.343)","'graphite':((.061,.071,.086),.6,.442)").replace('(.48,.504,.513),.86,.299','(.322,.351,.377),.83,.385')
 s=s.replace('.46,.409','.28,.522').replace('.36,.36','.27,.47').replace('.37,.424','.265,.528').replace('.55,.463','.41,.488').replace('.6,.367','.41,.488')
 s=s.replace('mult(c,.485)','mult(c,.776)').replace('mult(c,1.146)','mult(c,1.078)').replace('mult(c,.864)','mult(c,.893)').replace('mult(c,1.013)','mult(c,.961)').replace('g.mix(.72,paint','g.mix(.53,paint').replace('rough+.227','rough+.13').replace('rough-.106','rough-.057').replace('=.286','=.183').replace('=.027','=.013')
 s=s.replace('8.6)','5.7)').replace('5.8)','3.8)').replace('1),13)','1),8.0)').replace('=.424','=.107')
 s=s.replace('6.62,1.3','5.3,2.4').replace('(.31,.539,1),1.4,24','(.43,.653,1),.48,58').replace('(-1.6,2.2,2.6),(.53,.718,1),.684,31','(-1.6,2.2,2.6),(.62,.799,1),.84,46')
 s=s.replace('g.link(color,g.n[\'Background\'].inputs[0])',"""# Soft indirect skylight comes from the luminous earthward hemisphere.
 n=g.make('SeparateXYZ',-729,-831);g.link(uv,n.inputs[0])
 nd=g.math('MULTIPLY',n.outputs['Z'],-1,-544,-880)
 skyfill=g.grad(nd,[(0,(.052,.064,.084)),(.95,(.132,.211,.335))],-306,-779)
 view=g.make('LightPath',-766,-1159)
 result=g.mix(view.outputs['Is Camera Ray'],skyfill,color,156,-70)
 g.link(result,g.n['Background'].inputs[0])""")
 return s
def forge(s):
 s=s.replace("(.23,.68,'pipe'),(.16,.64,'ice'),(.09,.6,'blue'),(.04,.52,'hot')],48,'hot'","(.24,.69,'tarnish'),(.19,.65,'dark'),(.176,.59,'ice'),(.1,.536,'blue'),(.094,.502,'dark'),(.018,.41,'pipe'),(-.018,.37,'blue')],48,'ice'")
 s=s.replace("[(.036,.36,'hot'),(.116,.32,'ice'),(.171,.266,'blue'),(.21,.25,'hot')],32,'hot'","[(-.026,.336,'blue'),(.034,.285,'ice'),(.099,.268,'tarnish'),(.116,.211,'edge'),(.101,.176,'blue')],32,'hot'")
 s=s.replace('if k%3==0','if k%7==0').replace('.10,.191,.164','.098,.144,.146')
 s=s.replace("P(x,y,z+.18,r*.42,r*.07,.1,'dark',.06,.022,None,F)","""for k in range(5):
   th=.39+tau*k/5
   P(x+r*.739*cos(th),y+r*.739*sin(th),z+.135,.074,.074,.111,'pipe',.051,.022,None,F)""")
 s=s.replace('min(w,h)*.58','min(w,h)*.32').replace('ty<.17','ty<.11').replace('ty<.28','ty<.21').replace('ty<.43','ty<.37')
 return s
def plates(s):
 s=s.replace('self.U(0,1)<.078','self.U(0,1)<.038').replace("['graphite','graphite','dark','slate','graphite','dust']","['graphite','graphite','dark','graphite','graphite','slate']").replace("['dark','slate','dark','pipe']","['dark','graphite','dark','graphite']").replace("['dark','slate','alloy']","['slate','slate','alloy']")
 s=s.replace('3.75,5.84','5.37,11.41').replace('W*.361,H/cnt*.414,.525', 'W*.411,H/cnt*.462,.469').replace("['pipe','dark','tarnish','slate']","['graphite','dark','dark','graphite']").replace('.19,H/cnt*.33','.124,H/cnt*.216')
 s=s.replace('5.9,10.6','8.3,16.3').replace('8,15','10,18.1').replace('H/11.8','H/19.8').replace('min(.137','min(.101')
 s=s.replace('(.71 if k','(.455 if k').replace('else .42),jt','else .265),jt')
 s=s.replace('      if tag in (\'Rib\',\'Prong\'):continue',"""      self.fasten(panelmap,wa,ha,mat,tag,k)
      if tag in ('Rib','Prong'):continue""")
 return s
def yard(s):
 s=s.replace('13.31','13.31').replace('1.53,2.46*side,.28),.115','1.53,2.46*side,.28),.063').replace('for k in range(3):\n     x=d*(4.44','for k in range(2):\n     x=d*(4.44')
 s=s.replace('P((k-.5)*3.2,(a+c)/2,.311,.295','P((k-.5)*3.2,(a+c)/2,.311,.158')
 s=s.replace("],'blue','ice')", """)],'blue','ice')""") if False else s
 a=s.index('   for j in range(7+self.t):');e=s.index('   self.windows(frame((36*d',a)
 s=s[:a]+"""   self.truss(d)
"""+s[e:]
 a=s.index('   for j in range(4):\n    x=d*(24');e=s.index('   for q in [-1,1]:\n    self.pipe',a)
 s=s[:a]+"""   self.hinge(d)
"""+s[e:]
 a=s.index('    B([(y,d*(x+sign*1.98)');e=s.index('   self.slot(frame((d*84',a)
 s=s[:a]+"""    path=[(14,80,-6.44),(32,81,-12.33),(53,83,-18.11),(61+5*t,84,-20.47)]
    B([(y,d*(x+sign*1.94),z-.23,.817,.89) for y,x,z in path],'dark','pipe')
    for m in [0,1,2]:
     a,b=V(path[m]),V(path[m+1])
     for q in range(2+(m==1)):
      n=2+(m==1)
      B([(y,d*(x+sign*1.94),z+.626,.283,.138) for y,x,z in (a.lerp(b,(q+.12)/n),a.lerp(b,(q+.89)/n))],'ice','blue')
"""+s[e:]
 s=s.replace('(-.12*w','(-.12*w')
 s=s.replace('d*26,10,2.18','d*26.68,10,3.32').replace("self.batch('琥珀","self.nightshift()\n  self.batch('琥珀")
 return s
for n,f in [('surface',surf),('plates',plates),('forge',forge),('yard',yard)]:revise(n,f)
