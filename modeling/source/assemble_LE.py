from pathlib import Path
def read(file):return Path(file).read_text(encoding='utf8')
body=read('pass_LD.py.inc').replace('3.77,2.61,3.48','3.61,1.82,2.64').replace('yc=1.08+depth/2','yc=.898+depth/2')
body=body.replace('  def stern(u,t,h):','  def stern(u,t,h):\n   t=.838+(t-.922)*.546')
Path('pass_LE.py.inc').write_text(body,encoding='utf8')
exec(read('assemble_LD.py').replace('LD','LE'))
skin=read('check_skin_LD.py').replace('3.77,2.61,3.48','3.61,1.82,2.64').replace('yard_LD','yard_LE').replace('2.06','1.53').replace('.99+depth','.898+depth').replace("print(i+1,'hatch'","print(i+1,'hatch'")
Path('check_skin_LE.py').write_text(skin,encoding='utf8')
