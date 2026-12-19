from pathlib import Path
def read(n):return Path(n).read_text(encoding='utf8')
def save(n,v):Path(n).write_text(v,encoding='utf8')
src=read('yard_LE.py')
model=src.split('# Static sci-fi')[0]+src[src.index('class OriginalDeck:'):src.index('class Shoulder(')]+read('pass_LF.py')
save('yard_LF.py',model+'\nstepsave("LF")\n')
save('keel_LF.py',read('keel_LE.py').split('stepsave("LE-rebuilt")')[0]+read('pass_LF.py')+'\nstepsave("LF-rebuilt")\n')
for name in ('studio_LE.py','check_LE.py','verify_LE.py','verify_LE.cjs','LE-compare.html','pack_LE.py'):
 text=read(name).replace('LE','LF').replace('LC','LE')
 if name=='studio_LE.py':text=text.replace('LB-Bow','LE-Bow').replace('CYCLFS','CYCLES')
 if name=='verify_LE.py':
  text=text.replace("split('# Static sci-fi')","split('def align_art(')")
  text=text[:text.index("if sys.argv[-1]=='check':")]+text[text.index('for_write='):]
 save(name.replace('LE','LF'),text)
