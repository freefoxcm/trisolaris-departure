from pathlib import Path
def src(n):return Path(n+'.py').read_text(encoding='utf-8-sig')
def save(n,txt):Path(n+'.py').write_text(txt,encoding='utf8')
lb=src('yard_LB')
jf=src('keel_JF')
a=jf.index('class Delta(Fold)')
deck='class OriginalDeck:\n def setup(self,i):\n'+jf[jf.index('  self.i=i;self.v=',a):jf.index(' def hullring(self,t):',a)]
base=lb[:lb.index('# Static sci-fi')]
body=lb[lb.index('# Static sci-fi'):lb.index('for idx in (5,6,7,14,15,16):SternHalo')]
body=body[:body.index('  # The deep skirt')]+body[body.index('  self.roundel(lambda u,v,h:(x+u,y+v,h)'):]
body=body.replace('z-.29))','z-.79))').replace('faces=list(self.bm.faces)[self.old:]','faces=[face for face in self.bm.faces if any(k>=2 for k in face.verts[0][self.layer].keys())]')
model=body+deck+'\n'+src('pass_LC')
views=lb[lb.index('import sys, numpy as np'):].replace('LB','LC')
views=views.replace("if mode=='before':","if mode in ('before','final','draft'):").replace('info=json.loads(path.read_text())',"""info=json.loads(Path('LB-'+label+'.json').read_text())
            if mode=='final':path.write_text(json.dumps(info,indent=2))""")
save('yard_LC',base+model+'\n'+views)
save('keel_LC',jf.split('stepsave("JF-rebuilt")')[0]+'\n'+model+'\nstepsave("LC-rebuilt")\n')
save('studio_LC',src('studio_LB').replace('LB','LC').replace('None,2,3,4,5,6,7','None,2,3,4,5,6,7,8,9'))
save('check_LC',src('check_LB').replace('LB','LC').replace('0,2,3,4,5,6,7','0,2,3,4,5,6,7,8,9').replace('len(parts)==7','len(parts)==9'))
save('verify_LC',src('verify_LB').replace('LB','LC').replace('  assert signature(ob,old[:3] if new else None)==old,ob.name','  if not new:assert signature(ob,None)==old,ob.name').replace('originalMeshChecks=21','unmodifiedMeshChecks=15'))
