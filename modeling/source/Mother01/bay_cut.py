import bpy as b, bmesh, numpy as np,sys,time
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parent
source=(D/'hangar_scan.py').read_text(encoding='utf8')
exec(source[:source.index("print('parts'")])
exec(source[source.index('def touch('):source.index('for bounds in')])
s.frame_set(268)
# the side aprons retain paving, pad paint and tie-down markings below the aircraft
sx=np.minimum(abs(lo[:,0]),abs(hi[:,0]));sy=lo[:,1]
outer=(sx>171)&(sy>282)&(hi[:,1]<609)&(lo[:,2]>65)&(hi[:,2]>73.06)
park=(sx>177)&(sy>289)&(hi[:,1]<605)&(lo[:,2]>72.63)&(hi[:,2]>72.89)&(np.maximum(abs(lo[:,0]),abs(hi[:,0]))<228)
kill=outer|park
for k in (1,2,4,5,6):
 group={idx[v.index] for v in m.vertices if any(i.group==k for i in v.groups)}
 kill[list(group)]=True
cutlow=touch(-107.25,107.25,348.7,553.3,16.84,58.91)
cuthigh=touch(-47,47,382,520,57,92)
cut=np.unique(np.r_[cutlow,cuthigh])
kill[cut]=True
print('decks cleared',len(np.where(kill)[0]),'cut count',len(cut),'removed',cnt[kill].sum(),flush=True)
# Remove apron trucks together with the original boarding lamps.
for ob in list(o.children):
 if '登乘台作业灯' in ob.name or '中部平台 · 边角' in ob.name:
  b.data.objects.remove(ob,do_unlink=True)
h=s.objects['精修 / 系留点、检修车与踏步'];h.name='精修 / 系留点与踏步'
ph,ih,lh,hh,ch=parts(h.data)
trucks=np.zeros(len(ch),bool)
for x,y in [(245,382),(-205,518),(-201,320)]:
 trucks|=(abs((lh[:,0]+hh[:,0])*.5-x)<2.7)&(abs((lh[:,1]+hh[:,1])*.5-y)<4.4)&(hh[:,2]>72.82)
def erase(me,mask):
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(mask).tolist()],context='VERTS')
 bm.to_mesh(me);bm.free();me.update()
erase(h.data,trucks[ih])
def obj(name,vs,fs):
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 ob=b.data.objects.new(name,me);o.users_collection[0].objects.link(ob)
 return ob
def solid(verts,za,zb):
 n=len(verts)
 return obj('cut',[(x,y,z) for z in (za,zb) for x,y in verts],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
hold=solid([(-107.25,348.7),(107.25,348.7),(107.25,553.3),(-107.25,553.3)],16.84,58.91)
shaft=solid([(-41,382),(41,382),(47,388),(47,514),(41,520),(-41,520),(-47,514),(-47,388)],57,92)
b.context.view_layer.update()
def trash(ob):
 me=ob.data;b.data.objects.remove(ob,do_unlink=True)
 if me.users==0:b.data.meshes.remove(me)
# Cut only the affected closed shells. Treat the buried intersecting shells separately.
M=list(m.materials);mats={k:i for i,k in enumerate(M)}
fp=np.empty(len(m.polygons),'i');m.polygons.foreach_get('loop_start',fp)
lv=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',lv)
labels=idx[lv[fp]]
V0=[];F0=[];mat0=[];sm0=[]
for k in cut:
 if (lo[k]>[-107.25,348.7,16.84]).all() and (hi[k]<[107.25,553.3,58.91]).all():continue
 ids=np.flatnonzero(idx==k);dct={int(v):j for j,v in enumerate(ids)}
 ps=[m.polygons[i] for i in np.flatnonzero(labels==k).tolist()]
 orig=obj('part',p[ids].tolist(),[tuple(dct[t] for t in f.vertices) for f in ps])
 matlist=sorted(set(f.material_index for f in ps))
 for i in matlist:orig.data.materials.append(M[i])
 for f,q in zip(orig.data.polygons,ps):
  f.material_index=matlist.index(q.material_index);f.use_smooth=q.use_smooth
 # Solid volume, including shells with inverted source winding
 bm=bmesh.new();bm.from_mesh(orig.data)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(orig.data)
 bm.free()
 for cutter,ids0 in [(hold,cutlow),(shaft,cuthigh)]:
  if k not in ids0:continue
  mod=orig.modifiers.new('Subtract','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;mod.solver='EXACT'
 dg=b.context.evaluated_depsgraph_get()
 bm=bmesh.new();bm.from_mesh(orig.evaluated_get(dg).data)
 bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000018)
 bm.verts.index_update()
 if any(not e.is_manifold for e in bm.edges):print('BAD',k,sum(not e.is_manifold for e in bm.edges))
 off=len(V0)
 V0.extend(tuple(v.co) for v in bm.verts)
 for f in bm.faces:
  F0.append(tuple(off+v.index for v in f.verts));mat0.append(matlist[f.material_index]);sm0.append(f.smooth)
 bm.free();trash(orig)
trash(hold);trash(shaft)
hull=obj('机库 · 开孔后的船壳和承重甲板',V0,F0);hull.parent=o
for a in M:hull.data.materials.append(a)
hull.data.polygons.foreach_set('material_index',mat0);hull.data.polygons.foreach_set('use_smooth',sm0);hull.data.update()
erase(m,kill[idx])
for i in [6,5,4,2,1]:o.vertex_groups.remove(o.vertex_groups[i])
for ob in [o,hull,h]:
 bm=bmesh.new();bm.from_mesh(ob.data)
 print(ob.name,len(bm.faces),sum(not e.is_manifold for e in bm.edges),sum(not v.is_manifold for v in bm.verts),sum(f.calc_area()<1e-9 for f in bm.faces))
 t=BVHTree.FromBMesh(bm)
 points=[(x,y) for x in range(-44,45,4) for y in range(386,517,5) if t.ray_cast((x,y,89),(0,0,-1),71)[0]!=None]
 print('obstructions',len(points),points[:7])
 bm.free()
b.data.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'cutaway.blend'),compress=True,copy=True)
