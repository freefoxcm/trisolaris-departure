from pathlib import Path
def read(f):return Path(f+'.py').read_text(encoding='utf-8-sig')
def write(f,a):Path(f+'.py').write_text(a,encoding='utf8')
write('keel_KE',read('keel_KD').split('stepsave("KD-rebuilt")')[0]+read('pass_KE')+'\nstepsave("KE-rebuilt")\n')
write('yard_KE',read('yard_KD').split('exec(')[0]+read('pass_KE')+"""
s['修订']='KE · 三体舰队 · 启航'
b.ops.wm.save_as_mainfile(filepath=str(Path("Keel-KE.blend").resolve()),copy=True)
"""+read('views_KC').split('proof(20,(830,')[0].replace('KC-','KE-')+"""
s.cycles.device='CPU';s.cycles.samples=18
proof(20,(800,33,0),(0,33,0),'Side')
proof(20,(830,769,-111),(0,33,0),'',-6)
""")
write('verify_KE',read('verify_KD').replace('KD-clearance','KE-clearance').replace('  for ob in (main,inner):','''  for ob in (main,inner):
   assert (ob.location-Vector((0,17 if n==20 else 15,0))).length<1e-6''').replace(" print(n,report[n],flush=True)",""" ys=[v.co.y for v in me.vertices]
 report[n]['length']=max(ys)-min(ys)
 report[n]['ring_Y']=main.location.y
 print(n,report[n],flush=True)"""))
write('verify_fleet_KE',read('verify_fleet_KD').replace("json.loads(Path('manifest-JF-KC.json').read_text())['KC']","json.loads(Path('manifest-KD.json').read_text())").replace("Path('manifest-KD.json').write_text","Path('manifest-KE.json').write_text"))
