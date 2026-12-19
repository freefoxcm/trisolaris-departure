# Retain the connected assembly. Cull only isolated, tiny metal strips or fully buried accents.
def cleanup():
 candidates=meshes()
 code=(D/'hammer_test.py').read_text(encoding='utf8').split(' for j,ls in sorted')[0].replace('ships.objects','candidates')
 scope=dict(np=np,candidates=candidates)
 exec(code,scope)
 sets=sorted(scope['groups'].values(),key=len,reverse=True)
 ids=set()
 for part in sets[1:]:
  xyz=np.array([scope['pts'][i] for i in part])
  if np.ptp(xyz,axis=0).max()<=41:ids.update(part)
  else:print('check',xyz.mean(0),np.ptp(xyz,axis=0))
 offset=0
 for ob in candidates:
  size=len(ob.data.vertices)
  remove=[i-offset for i in ids if offset<=i<offset+size]
  offset+=size
  if not remove:continue
  bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.verts[i] for i in remove],context='VERTS')
  bm.to_mesh(ob.data);bm.free();ob.data.update()
 print('isolated detail vertices',len(ids),flush=True)
cleanup()
