import bpy as b,json,sys,math,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cut5 import roster,origin,cuts
s=b.context.scene;O=s.objects
assert not b.utils.blend_paths()
assert s.view_settings.view_transform=='AgX' and s.render.engine=='CYCLES'
assert s.render.use_motion_blur and s.frame_end==1800 and s.frame_start==1 and s.render.fps==60 and s.render.resolution_x==1920 and s.render.resolution_y==1080 and s.render.resolution_percentage==100
shots=[]
for j,(start,end,k,name,*_) in enumerate(cuts):
 for f in [start,end]:
  s.frame_set(f)
  assert s.camera.name.startswith('%02d · '%(j+1)) and s.camera.data.dof.use_dof,(s.camera.name,f)
 shots.append([start,end,k,name,s.camera.data.lens,s.camera.data.dof.aperture_fstop])
s.frame_set(1730);b.context.view_layer.update()
ships={};notes=json.loads((D/'observations.json').read_text(encoding='utf8'))
for k,r in sorted(roster.items()):
 ob=O[r['object']];obs=[ob]+list(ob.children_recursive);off=ob.matrix_world.translation
 assert (off-origin[k]).length<.03
 if r.get('opposite'):
  v=origin[r['opposite']];assert (V((-v.x,v.y,v.z))-off).length<.03
 meshes=[o for o in obs if o.type=='MESH' and not o.hide_render]
 eff={t:len([a for a in meshes if a.get('type')==t]) for t in ('service','sweep','beacon')}
 jets=[a for a in meshes if '尾流' in a.name or '尾焰' in a.name]
 eff['exhaust']=len(jets)
 assert eff['sweep'] and eff['beacon'] and eff['exhaust'],(k,eff)
 h=hashlib.sha256()
 for a in sorted(meshes,key=lambda x:x.name):
  arr=np.empty(len(a.data.vertices)*3,np.float32);a.data.vertices.foreach_get('co',arr);assert np.isfinite(arr).all()
  h.update(arr.tobytes())
 parts=[a for a in meshes if a not in jets and not any(p in a.name for p in ['流光','羽流'])]
 q=np.array([(a.matrix_world@V(coord))-off for a in parts for coord in a.bound_box])
 ships[k]=dict(role=r['role'],name=('晨界' if k=='01' else r.get('design','')),object=ob.name,center=list(off),count=len(meshes),faces=sum(len(a.data.polygons) for a in meshes),digest=h.hexdigest(),size=np.ptp(q,axis=0).round(2).tolist(),lights=sum(a.type=='LIGHT' and not a.hide_render for a in obs),**eff,note=notes[int(k)-1])
 print('SHIP',k,ships[k]['size'],eff,flush=True)
assert len(set(v['digest'] for v in ships.values()))==27
out=dict(ships=ships,shots=shots,render=[s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.render.motion_blur_shutter,s.cycles.samples],paths=list(b.utils.blend_paths()))
(D/'fleet.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
s.render.filepath='//frames/F-';s.render.use_overwrite=False;s.render.use_placeholder=False;s.render.frame_map_old=s.render.frame_map_new=100
s.frame_step=1
s['作品']='三体舰队 · 远航 / R11'
s['逐舰核对']='27 艘 · 13 对镜像舰位 · 01 晨界居中'
s['说明']='按数字小键盘 0 切换摄影机视图。时间轴标记自动切镜。三项外观光效强度在场景自定义属性中。'
doc=b.data.texts.new('00  阅读我 · 远航')
doc.write('三体舰队   /   远航    R11\n\n27 艘 · 米制 · 共动参考系 · 60 fps · 1920 × 1080 · Cycles / AgX\n渲染输出至工程旁 frames 文件夹。默认保留已渲染的同名帧。\n舷侧流光、等离子羽流、识别灯为场景级强度系数。流光仅用于视觉表现。\n\n')
for a,e,k,name,l,f in shots:doc.write(f'{a:4d} – {e:4d}     {name}    {l:g} mm    f/{f:.2f}\n')
doc.write('\n逐舰记录   /   下列名称用于大纲搜索\n\n')
for k,v in ships.items():doc.write(k+'  '+v['role']+' '+v['name']+'  ·  '+v['object']+'\n'+v['note']+'\n\n')
b.ops.wm.save_as_mainfile(filepath=str(D/'Keel-R11.blend'),copy=True,compress=True)
