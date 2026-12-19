from pathlib import Path
def read(n):return Path(n+'.py').read_text(encoding='utf-8-sig')
base=read('yard_LA').split('# Static sci-fi')[0]
jf=read('keel_JF')
serial=jf[jf.rindex('def serial(p,n,x0'):jf.index('class DeltaPanel')]
halo=read('pass_LA').split(' def build(self):')[0]
model=halo+'\n'+serial+'\n'+read('pass_LB')
views=read('views_LA').replace('LA','LB').replace('(2,0,13),-8,\'Detail\',82','(0,-34,13),-8,\'Detail\',79')
Path('yard_LB.py').write_text(base+model+'\n'+views,encoding='utf8')
Path('keel_LB.py').write_text(jf.split('stepsave("JF-rebuilt")')[0]+'\n'+model+'\nstepsave("LB-rebuilt")\n',encoding='utf8')
verify=read('verify_LA').replace('yard_LA','yard_LB').replace("exec(Path('pass_LA.py').read_text(encoding='utf8'))","exec(Path('yard_LB.py').read_text(encoding='utf8').split('# Static sci-fi')[1].split('\\n',1)[1].split('def preview(')[0])").replace('LA-check','LB-check')
Path('verify_LB.py').write_text(verify,encoding='utf8')
studio=read('studio_LA').replace('LA','LB').replace('None,2,3,4,5,6','None,2,3,4,5,6,7').replace('for data,mat in sun:', 'for data,mat in sun[:3]:').replace('b.ops.wm.save_as_mainfile','b.data.orphans_purge(do_recursive=True)\nb.ops.wm.save_as_mainfile')
Path('studio_LB.py').write_text(studio,encoding='utf8')
