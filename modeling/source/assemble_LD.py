from pathlib import Path
def src(n):return Path(n+'.py').read_text(encoding='utf-8-sig')
def save(n,txt):Path(n+'.py').write_text(txt,encoding='utf8')
lc=src('yard_LC')
model=lc[lc.index('# Static sci-fi'):lc.index(' def shoulder(self,d):')]+Path('pass_LD.py.inc').read_text(encoding='utf8')
views=lc[lc.index('import sys, numpy as np'):].replace('LC','LD')
save('yard_LD',lc.split('# Static sci-fi')[0]+model+'\n'+views)
save('keel_LD',src('keel_JF').split('stepsave("JF-rebuilt")')[0]+'\n'+model+'\nstepsave("LD-rebuilt")\n')
for name in ('studio_','check_','verify_'):
 save(name+'LD',src(name+'LC').replace('LC','LD'))
for name in ('LC-compare.html','verify_LC.cjs'):
 Path(name.replace('LC','LD')).write_text(Path(name).read_text(encoding='utf8').replace('LC','LD').replace('LB','LC').replace('连续翼面','折面装甲').replace('原底座','圆弧翼面').replace('副炮与翼面','副炮与折面装甲'),encoding='utf8')
