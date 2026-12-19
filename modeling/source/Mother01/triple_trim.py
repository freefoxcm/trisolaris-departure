ships=flank
# A trio of identical non-animated visual props, with a contrasting forward light sculpture.
cyan=M[ice].copy();cyan.name='极光蓝 / 发光装饰'
p=cyan.node_tree.nodes.get('Principled BSDF')
p.inputs['Emission Color'].default_value=(.03,.61,1,1);p.inputs['Emission Strength'].default_value=4.1
p.inputs['Base Color'].default_value=(.01,.23,.77,1);M.append(cyan);blue=len(M)-1
for dx,name in [(-1,'左'),(1,'右')]:
 template=s.objects['舷缘 / '+name+'后 · 机炮外观']
 template.name='舷缘 / '+name+'中 2 · 机炮外观'
 for i,y in [(1,411),(3,491)]:
  slab(0,0,23.8,22.7,-.12,.61,iron,3.31)
  slab(0,0,22.31,21.64,.45,.86,fog,3.17)
  for v in [-1,1]:box(10.64*v,0,.89,.51,11.4,.18,steel,.12)
  pad=g.end('舷缘 / '+name+'中 '+str(i)+' · 盖板',.068);pad.location=(283*dx,y,73.03)
  ornament=template.copy();ornament.name='舷缘 / '+name+'中 '+str(i)+' · 机炮外观'
  flank.objects.link(ornament);ornament.location=(283*dx,y,73.89)
 old=s.objects['舷缘 / '+name+'前 · 机炮外观'];location=old.location.copy()
 b.data.objects.remove(old,do_unlink=True)
 slab(0,0,22.71,21.87,-.16,.93,iron,4.42)
 slab(0,0,22.04,21.11,.81,1.34,74,4.29)
 disc(0,10.15,1.13,2.36,steel,48);disc(0,9.88,2.21,3.12,iron,48)
 for j in range(8):
  band(0,0,2.56,9.69,10,j*pi/4+.026,(j+1)*pi/4-.026,.39,blue,10)
 disc(0,9.35,3,3.76,ash,48)
 first=len(g.v)
 section(0,-1,[(16,16.7,4.21,3.32),(18,18.1,4.71,5.21),(16,16.74,4.47,7.2),(12,14.1,3.1,9.08)],pearl)
 for v in [-1,1]:
  beam([(-7.4,v*6.43,6.27,2.81,3.72,1.12),(-1.7,v*7.93,6.45,3.54,5.51,1.46),(6.96,v*6.52,6.87,3.01,4.14,1.36),(12,v*5.38,7.08,1.97,2.1,.57)],ash)
  beam([(-4.83,v*7,8.98,1.33,.42,.17),(4.5,v*6.97,9,1.06,.42,.17)],blue)
  beam([(-4.9,v*6.7,9.31,2.74,.64,.26),(4.7,v*6.93,9.66,2.45,1.07,.44),(10.88,v*5.6,8.57,1.84,.76,.31)],30)
 beam([(-9.1,0,7.22,6.8,5.43,1.73),(-3,0,8.91,11.81,7.36,2.42),(6,0,9.48,9.24,5.86,2.08),(12,0,9.9,7.97,5.12,1.64)],iron)
 for v in [-1,1]:
  beam([(-6,v*2.7,10.5,3,2,1),(-1,v*3.22,12.37,3.87,1.81,.6),(8,v*2.82,12.41,2.65,1.23,.5),(12,v*2.25,11.68,2.21,1.34,.47)],30)
  box(v*3,-1.2,13.33,1.41,3.72,.19,red,.16)
 beam([(-4,0,11.73,1.13,.78,.3),(1,0,12.78,1.98,.71,.19),(10.8,0,12.18,1.26,.58,.2)],blue)
 for j,(u,r,k) in enumerate([(11.6,4.07,ash),(13.1,3.66,steel),(13.6,3.36,iron),(13.98,2.96,blue),(14.14,2.39,27),(14.25,1.91,blue)]):
  line((0,u-1.64,9.98),(0,u,9.98),r,k,36,r*.976)
 for j in range(first,len(g.v)):g.v[j]=Matrix.Rotation(-dx*.65,3,'Z')@V(g.v[j])
 item=g.end('舷缘 / '+name+'前 · 激光炮外观',.053);item.location=location;item['说明']='静态科幻外观，蓝色发光装饰'
b.data.orphans_purge(do_recursive=True)
# Inspection cameras do not replace the original cuts.
src=(D/'bay_save.py').read_text(encoding='utf8');exec(src[:src.index("shot('甲板")])
shot('机库 / 沿中线望向前台',(3,304,38),(-1,501,41),25)
shot('机库 / 三井俯视',(388,436,561),(0,451,44),50)
shot('甲板 / 前台特写',(106,472,219),(0,542,56),43)
s['修订']='L02 前台、L01 主台、L03 后台沿中线连接同一机库。原舷侧四处装饰修改为左右各三座机炮及一座独立激光炮外观件。'
s['升降台']='选择 L01 / L02 / L03，按 G Z 升降。位置 Z=72 m 为甲板，30 m 为机库。'
s['甲板说明']='两侧空机位各 4 个，前后圆台及矩形中央台均可独立升降。'
note=next(t for t in b.data.texts if t.name.startswith('00 · L01'));note.clear();note.name='00 · 三座升降台'
note.write('三座升降台 · 共用机库\n\n按舰艏至舰尾依次为 L02 前圆台、L01 矩形主台、L03 后圆台。三个独立网格都在 01 升降台集合。\n\n选中一个平台，按 G Z，或直接在 N 面板中输入位置 Z。甲板为 72 米，机库地坪为 30 米。每台行程均为 42 米。\n全部降下后，可通过检查机位“沿中线望向前台”观察连通空间。每台均保留独立上下限位，没有绑定动画。\n')
s.frame_set(268);s.camera=s.objects['03 · 近地轨道']
b.ops.object.select_all(action='DESELECT');main.select_set(True);b.context.view_layer.objects.active=main
b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Mothership-01-Triple.blend'),compress=True,copy=True)
