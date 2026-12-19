import bpy as b,bmesh,sys,numpy as np
from mathutils import Vector as V
from math import sin,cos,tau
from pathlib import Path
D=Path(__file__).resolve().parent
exec((D/'layout_scan.py').read_text(encoding='utf8').split('for i,g0')[0])
s.frame_set(268)
src=(D/'bay_cut.py').read_text(encoding='utf8')
exec(src[src.index('def erase('):src.index('erase(h.data,')])
exec(src[src.index('def obj('):src.index('hold=solid(')])
exec(src[src.index('def trash('):src.index('# Cut only')])
hull=s.objects['机库 · 开孔后的船壳和承重甲板']
def fix(me):
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000012)
 for f in bm.faces:
  if f.calc_area()<1e-9:
   f.verts[1].co+=V((.00031,.00026,-.00008))
 bm.normal_update();bm.to_mesh(me);bm.free();me.update()
# Preserve the old round, two-colour deck insignia for each new disc.
remove=np.zeros(len(cnt),bool)
for yc in (341,561):
 region=(gid==6)&(abs(x)<32)&(abs(y-yc)<36)&(lo[:,2]>71.99)&(hi[:,2]<73.2)
 assert region.sum()==210
 remove|=region
erase(m,remove[idx])
# Recessed gallery extends beyond the original closed bulkheads in both directions.
tools=[]
for yc in [341,561]:
 ya,yb=(294.38,354.75) if yc==341 else (547.25,607.62)
 tools.append((np.array([-55.86,ya,16.93]),np.array([55.86,yb,58.74]),solid([(-55.86,ya),(55.86,ya),(55.86,yb),(-55.86,yb)],16.93,58.74)))
 tools.append((np.array([-31.6,yc-31.6,56.71]),np.array([31.6,yc+31.6,86]),solid([(31.6*cos(tau*i/96),yc+31.6*sin(tau*i/96)) for i in range(96)],56.71,86)))
b.context.view_layer.update()
def difference(ob):
 me=ob.data;p,idx,lo,hi,cnt=parts(me)
 M=list(me.materials)
 fp=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',fp)
 lv=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',lv)
 labels=idx[lv[fp]]
 V0=[];F0=[];mat0=[];sm0=[]
 sel=np.zeros(len(cnt),bool)
 for low,top,c in tools:sel|=((lo<top)&(hi>low)).all(1)
 for k in np.flatnonzero(sel):
  if any((lo[k]>low).all() and (hi[k]<top).all() for low,top,c in tools):continue
  ids=np.flatnonzero(idx==k);mp={int(v):j for j,v in enumerate(ids)}
  ps=[me.polygons[i] for i in np.flatnonzero(labels==k).tolist()]
  orig=obj('part',p[ids].tolist(),[tuple(mp[t] for t in f.vertices) for f in ps])
  matlist=sorted(set(f.material_index for f in ps))
  for i in matlist:orig.data.materials.append(M[i])
  for f,q in zip(orig.data.polygons,ps):
   f.material_index=matlist.index(q.material_index);f.use_smooth=q.use_smooth
  bm=bmesh.new();bm.from_mesh(orig.data)
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(orig.data)
  bm.free()
  for low,top,c in tools:
   if not ((lo[k]<top)&(hi[k]>low)).all():continue
   r=orig.modifiers.new('开孔','BOOLEAN');r.operation='DIFFERENCE';r.object=c;r.solver='EXACT'
  dg=b.context.evaluated_depsgraph_get()
  bm=bmesh.new();bm.from_mesh(orig.evaluated_get(dg).data)
  bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000015)
  bm.verts.index_update()
  if any(not e.is_manifold for e in bm.edges):print('nonmanifold',k,lo[k],hi[k],sum(not e.is_manifold for e in bm.edges))
  off=len(V0);V0.extend(tuple(v.co) for v in bm.verts)
  for f in bm.faces:
   F0.append(tuple(off+v.index for v in f.verts));mat0.append(matlist[f.material_index]);sm0.append(f.smooth)
  bm.free();trash(orig)
 print(ob.name,'cuts',sel.sum(),len(F0),flush=True)
 erase(me,sel[idx])
 edge=obj('延伸井 / '+ob.name,V0,F0);edge.parent=o
 for mt in M:edge.data.materials.append(mt)
 edge.data.polygons.foreach_set('material_index',mat0);edge.data.polygons.foreach_set('use_smooth',sm0);edge.data.update()
 fix(edge.data)
difference(o);difference(hull)
for low,top,c in tools:trash(c)
# Dismantle the two old gallery thresholds. Keep main lift walls and lateral work lanes.
floor=s.objects['机库 / 地坪、井底和封闭舱壁'];pf,ii,ll,hh,cc=parts(floor.data)
xc,yc,zc=((ll+hh)*.5).T
cut=(abs(yc-451)>68.75)&(abs(xc)<45.7)
print('old thresholds',cut.sum(),[(round(xc[j]),round(yc[j]),round(zc[j])) for j in np.where(cut)[0][:13]])
erase(floor.data,cut[ii])
# Shift doors, their jambs, conduits and the associated practical lights to the new ends.
for nm in ['机库 / 维修隔间、观察廊与桥式吊架','机库 / 检修门、窗带和接线槽']:
 ob=s.objects[nm];xyz,ii,ll,hh,cc=parts(ob.data);xc,yc,zc=((ll+hh)*.5).T
 sel=(abs(xc)<51.1)&(abs(yc-451)>88)&((hh[:,0]-ll[:,0])<88)
 xyz[sel[ii],1]+=54*np.sign(yc[ii[sel[ii]]]-451)
 ob.data.vertices.foreach_set('co',xyz.ravel());ob.data.update()
 if '检修门' in nm:erase(ob.data,((abs(yc-451)>89)&(abs(xc)<54)&(zc>50)&(zc<52.7)&((hh[:,0]-ll[:,0])>80))[ii])
for v in o.children:
 if v.type=='LIGHT' and v.name.startswith('端面灯') and abs(v.location.x)<51:v.location.y+=54*np.sign(v.location.y-451)
pk=s.objects['机库 / 牵引货架和备件箱'];xyz,ii,ll,hh,cc=parts(pk.data)
xyz[(abs(xyz[:,0]-31)<6)&(abs(xyz[:,1]-363)<7),0]+=9
pk.data.vertices.foreach_set('co',xyz.ravel());pk.data.update()
o.vertex_groups[6].name='06 · 舷侧细节'
b.data.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'three-wells.blend'),compress=True,copy=True)
