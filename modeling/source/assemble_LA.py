from pathlib import Path
def read(n):return Path(n+'.py').read_text(encoding='utf-8-sig')
code=read('yard_JF').split('def coat_ship(')[0]+'\nimport sys\n'+read('pass_LA')+'\n'+read('views_LA')
Path('yard_LA.py').write_text(code,encoding='utf-8')
