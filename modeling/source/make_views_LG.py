from pathlib import Path
code=Path('render_LF.py').read_text(encoding='utf8').replace('LF','LG').replace('LE-','LF-').replace("split('def align_art(')","split('# Static sci-fi')")
a=code.index(' ob.rotation_quaternion=Matrix')
c=code.index("for label in")
code=code[:a]+""" with b.data.libraries.load(str(Path('Keel-LF.blend').resolve()),link=False) as (src,dest):
  dest.meshes=[ship.data.name]
 before=dest.meshes[0]
 assert len(before.vertices)==len(ship.data.vertices)
 curr=np.empty(len(before.vertices)*3,np.float32)
 old=np.empty_like(curr)
 ship.data.vertices.foreach_get('co',curr)
 before.vertices.foreach_get('co',old)
 for kind,direction,up in [('Rear06',-y,z),('Front06',y,z)]:
  right=up.cross(direction)
  ob.rotation_quaternion=Matrix((right,up,direction)).transposed().to_quaternion()
  ob.location=ship.matrix_world.translation+(direction*228+z*5.85)*S
  cam.type='ORTHO';cam.ortho_scale=62*S
  data=dict(id=6,ortho=62,position=list(ob.location),rotation=list(ob.rotation_quaternion),frame=820)
  proof(ship,'LG-'+kind,data)
  ship.data.vertices.foreach_set('co',old);ship.data.update()
  proof(ship,'LF-'+kind,data)
  ship.data.vertices.foreach_set('co',curr);ship.data.update()
 cam.type='PERSP'
"""+code[c:]
code=code.replace("['Deck15','Aft06','Joint06','Bow07','Detail08','Port16','Low17']","['Aft06','Joint06','Bow07','Detail08','Port16','Low17','Deck15']")
Path('render_LG.py').write_text(code,encoding='utf8')
