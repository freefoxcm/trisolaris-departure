from pathlib import Path
D=Path(__file__).parent
for file in ['build','check_file','contact','forge','layout','merge','plates','surface','verify','yard']:
 s=(D.parent/'Triad'/(file+'.py')).read_text(encoding='utf8')
 s=s.replace('R4','R5').replace('Triad.blend','Triad-R5.blend')
 if file=='layout':
  s=s.replace("((.69,-1.03,.67),(1.03,-.8,.48))","((-.72,1.1,.61),(-1.01,.86,.52))").replace('(-.97,1.21,.48)','(.89,-1.29,.54)').replace('(.82,1.19,-.66)','(-.82,1.19,-.66)').replace('range(5)','range(3)').replace('j/4','j/2').replace('5*i+j','3*i+j')
  s=s.replace('    vs.extend','    if i==1:row=(row[0],row[1],row[2],row[3],row[4])\n    vs.extend').replace('  m=b.data.meshes','  if i==1:vs=[(-x,-y,z) for x,y,z in vs]\n  m=b.data.meshes')
 if file=='plates':
  s=s.replace("前盾","尾段整流罩").replace("外置引擎","武器舱外甲")
  s=s.replace("  return self.parts","""  if self.i==1:
   for part in self.parts:
    part.data.transform(Matrix.Diagonal((-1,-1,1,1)))
    part.name=part.name.replace('左','*').replace('右','左').replace('*','右')
    part.data.update()
  return self.parts""")
 if file=='build':
  s=s.replace("root.location=origin","""root.location=origin
 root['舰首方向']='+Y'
 if i==1:root['构型']='舰首左右独立武器单元 · 单体舰尾推进器'""")
  s=s.replace('=3.2;data.dof','=1.45;data.dof').replace('s.camera=fleet[0][2]','s.camera=fleet[1][2]').replace("if rev==5","if rev==2 and i==1").replace('rev in [5,6,8]','rev in [2,4,6,8]')
  s=s.replace("s.render.fps=24","s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.98\ns.render.fps=24")
 if file=='merge':s=s.replace("六艘攻击舰入列","双港级朝向校正及舰体精修")
 (D/(file+'.py')).write_text(s,encoding='utf8')
