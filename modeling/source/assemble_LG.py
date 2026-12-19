from pathlib import Path
def read(n):return Path(n).read_text(encoding='utf8')
def save(n,v):Path(n).write_text(v,encoding='utf8')
le=read('yard_LE.py')
body=le[le.index('# Static sci-fi'):le.index('for idx in (5,6,7,14,15,16):Shoulder')]
body=body.replace('  ox=self.anchor;oy=-42.15','  self.mount=True\n  ox=self.anchor;oy=-42.15')
body=body.replace('slope=[.492,.475,.907]','slope=[.703,.475,.841]').replace('inside=5.65+.88*h','inside=5.65+.51*h')
body=body.replace('5.96+1.29*h','5.96+.765*h').replace('-5.96-1.29*t-h,13-t+1.29*h','-5.96-.765*t-h,13-t+.765*h')
body=body.replace('depth=[3.61,1.82,2.64]','depth=[1.57,1.60,1.54]')
model=body+read('pass_LG.py')
save('yard_LG.py',le.split('# Static sci-fi')[0]+model+'\nstepsave("LG")\n')
save('keel_LG.py',read('keel_JF.py').split('stepsave("JF-rebuilt")')[0]+'\n'+model+'\nstepsave("LG-rebuilt")\n')
for name in ('studio_LF.py','check_LF.py','verify_LF.py','pack_LF.py','LF-compare.html','verify_LF.cjs'):
 text=read(name).replace('LF','LG').replace('LE-','LF-').replace("'LE'","'LF'")
 if name=='verify_LF.py':text=text.replace("split('def align_art(')","split('# Static sci-fi')")
 save(name.replace('LF','LG'),text)
