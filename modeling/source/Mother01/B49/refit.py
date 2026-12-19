from kit import *
def watch():
    lamp=find('20','舷缘识别灯')
    a=[v.co.copy() for v in lamp.data.vertices[:16]]
    x=(a[1]-a[0]).normalized();z=(a[8]-a[0]).normalized();y=z.cross(x).normalized()
    orig=sum(a[:8],V())/8
    k=Kit('20',orig,basis(x,y,z));box=k.box
    # Bridge the vent ribs and run two load paths to the solid sides of the cover.
    box((0,0,-.041),(2.12,2.91,.123),'n',.23)
    box((0,0,-.119),(2.17,2.94,.095),'t',.25)
    for u in (-.76,.68):
        box((u,0,-.258),(.29,2.57,.288),'g')
        for j in (-1,1):
            box((u,j*1.05,-.383),(.42,.49,.48),'t')
            box((u,j*1.05,-.488),(.51,.61,.11),'n')
            k.rod((u+.17,j*1.05,-.337),(u+.25,j*1.05,-.337),.116,'c')
            k.bolt((u+.24,j*1.05,-.337),X,.067)
    for u in (-.92,.89):
        for v in [-.99,.91]:
            box((u,v,-.112),(.52,.29,.158),'a')
            k.bolt((u+math.copysign(.173,u),v,-.026),Z,.05)
    for v in [-.59,-.33,-.07,.19,.45]:
        box((.89,v,-.264),(.09,.121,.218),'a')
    k.emit('识别灯 · 双梁底座与防振脚')
    k=Kit('20',orig,basis(x,y,z));box=k.box
    # Machined bezel, split shell, collets and a strain-relieved lead.
    box((.981,-.08,.266),(.063,1.94,.38),'t')
    box((1.017,-.08,.255),(.024,1.73,.264),'g')
    for i in range(10):box((1.037,-.72+i*.119,.257),(.026,.059,.184),'n',.009)
    for v in [-.942,.778]:k.bolt((1.023,v,.273),X,.05)
    for v in [-1.14,1.14]:
        box((.976,v,.254),(.11,.18,.535),'a')
        k.bolt((1.041,v,.324),X,.039)
    for u in [-.69,.69]:
        for v in [-1.034,1.034]:k.bolt((u,v,.706),Z,.065)
    for h,m in [(.18,'n'),(.34,'o')]:
        k.rod((.61,-1.39,h),(.61,-1.61,h),.095,'c',12)
        k.ring((.61,-1.56,h),Y,.083,.022,'a')
        k.tube([(.61,-1.57,h),(.61,-1.75,h),(.72,-1.87,h),(.98,-1.90,h-.06),(1.22,-1.86,h-.153),(1.32,-1.74,h-.26),(1.32,-1.67,-.25),(1.32,-1.67,-.55)],.041,m)
    box((1.32,-1.67,-.60),(.45,.45,.53),'g')
    k.rod((1.32,-1.67,-.45),(1.32,-1.67,-.24),.126,'c',12)
    k.emit('识别灯 · 压线套与检修面板')
    for key in ['20','21']:
        for name in ['Radar.','Array.']:
            reduce_glow(find(key,name+key),lambda n:'环阵' in n,.38 if key=='20' else .22)
    # Replace two exterior lids, keeping the original curved backplane and neighbouring sectors.
    arr=find('21','Array.21');trim(arr,[(31968,33040)])
    for n,(x,z) in enumerate([(52.388,32.702),(44.77,42.57)]):
        u=V((x,0,z)).normalized();v=u.cross(Y)
        k=Kit('21',(x,18.64,z),basis(v,u,Y));box=k.box
        box((0,0,-.16),(13.94,6.25,.94),'t',.53)
        box((0,0,.37),(13.38,5.84,.44),'n',.41)
        for sg in [-1,1]:
            box((0,sg*2.75,.62),(13.16,.26,.43),'a')
            for i in range(8):k.bolt(((i-3.5)*1.72,sg*2.745,.84),Z,.088)
            for x1 in [-6.29,6.29]:box((x1,sg*1.75,.9),(.45,1.13,.94),'y')
        for i in range(6):
            x1=(i-2.5)*1.93
            if i in ([2,3] if n else [0,1,2,4]):
                box((x1,0,.67),(1.68,4.63,.28),'g')
                for y1 in (-1.31,.06,1.41):
                    k.rod((x1,y1,.799),(x1,y1,1.01),.486,'a',24)
                    k.rod((x1,y1,1),(x1,y1,1.13),.397,'n',24)
                    k.ring((x1,y1,1.145),Z,.266,.052,'c')
                    for u1 in [-.106,.106]:k.rod((x1+u1,y1,1.05),(x1+u1,y1,1.24),.056,'c')
            else:
                box((x1,0,1.0),(1.77,4.67,1.21),'t')
                for j in range(10):box((x1,(j-4.5)*.31,1.67),(1.49,.124,.36),'a')
                box((x1,-1.91,1.65),(1.32,.38,.17),'o' if i%2 else 'w')
                k.rod((x1-.57,1.99,1.66),(x1+.57,1.99,1.66),.093,'c')
        if n==0:
            R=Matrix.Rotation(-1.88,3,'X')
            offset=V((0,2.94,1.01))
            for sg in [-1,1]:
                k.rod((sg*4.77-1,2.94,.85),(sg*4.77+1,2.94,.85),.36,'a')
                k.rod((sg*5.55,-2.6,.88),offset+R@V((sg*5.55,-4.89,-.2)),.119,'a')
            box(offset+R@V((0,-2.75,0)),(12.07,5.56,.56),'g',.46,R)
            for i in range(6):
                box(offset+R@V(((i-2.5)*1.92,-2.81,-.31)),(1.77,4.95,.21),'t',.21,R)
            box(offset+R@V((0,-5.29,-.32)),(11.8,.225,.26),'y',.09,R)
        else:
            for sg in [-1,1]:
                k.tube([(sg*.95,1.4,1.08),(sg*.95,1.45,2.02),(sg*1.56,1.91,2.32),(sg*2.79,2.01,2.28),(sg*3.61,2.18,1.13)],.113,'o' if sg<0 else 'n')
        k.emit('环阵 · '+('翻盖与拆卸中的接收器' if not n else '备用接口和冷却片'))
    fleetmap['20']['B49']='舷灯承载座';fleetmap['21']['B49']='环阵检修'

def vigil():
    v=fleetmap['26'];S=v.matrix_world.to_scale().x
    g=find('26','半开的滑门');inn=find('26','三号闸   /   内廊')
    # Translate each entire leaf, including the gear decals, tracks, handles and locking jamb.
    offset=4.306
    for start,end,first,last,sg in [(2264,2568,816,928,1),(2568,2872,928,1040,-1)]:
        delta=(0,sg*offset/S,0)
        shift(g,start,end,delta);shift(inn,first,last,delta)
        shift(inn,1040 if sg==1 else 1864,1864 if sg==1 else 2688,delta)
    trim(g,[(2872,2888)])
    g.name='26 / 三号闸 · 合拢双扇门与作业坪'
    for q in list(v.children_recursive):
        if q.type=='FONT' and '铭牌' in q.name:
            pos=rel('26',q).translation
            if 106<pos.x<110 and 67<pos.y<98:q.location.y+=(offset if pos.y<82 else -offset)/S
        if q.type=='LIGHT':
            if q.name.endswith(('门内余光','内廊')):q.hide_render=True;q.hide_viewport=True
            if '顶棚' in q.name:q.data=q.data.copy();q.data.energy*=.56
    for pat in ['打开的工具车','泄压薄雾','台车、套筒与软管','搭在栏杆上的隔热布']:drop(find('26',pat))
    bt=find('26','接头、锁扣与移动气瓶')
    shift(bt,7152,7536,(0,offset/S,0))
    shift(bt,7536,7920,(0,-offset/S,0))
    trim(bt,[(1088,4224)])
    bt.name='26 / 收工后 · 固定管路和原有地坪磨痕'
    # A compression seal spans the remaining closure tolerance, with visible transverse dogs.
    k=Kit('26');box=k.box
    box((108.84,82.98,-5.69),(.6,.43,15.68),'n')
    for sg in (-1,1):
        box((109.12,82.98+sg*.45,-5.66),(.32,.24,15.55),'a')
        for j in range(14):box((109.301,82.98+sg*.45,-12.48+j*1.03),(.058,.22,.57),'y')
    for h in [-11.2,-7.45,-3.7,.31]:
        box((109.5,82.98,h),(.57,3.4,.83),'g')
        box((109.82,82.98,h),(.18,2.83,.48),'a')
        for sg in (-1,1):
            k.rod((109.87,82.98+sg*1.13,h),(110.08,82.98+sg*1.13,h),.244,'c',16)
            k.bolt((110.045,82.98+sg*1.13,h),X,.13)
        box((109.957,82.98,h),(.11,.6,.172),'v')
    # Close outstanding panel pocket between the pillar and left door.
    box((106.71,65.1,-5.69),(2.23,5.14,15.96),'g')
    for j in range(9):box((107.88,63.6+j*.477,-5.67),(.303,.34,15.33),'t')
    # Newly fitted insulated replacement with inspection plate, recessed latches and a pedestrian door.
    box((109.69,91.31,-5.62),(1.48,9.33,11.43),'n')
    box((110.41,91.31,-5.62),(.37,9.11,11.16),'w',.17)
    for j in range(3):
        box((110.586,91.31,-1.98-j*3.62),(.08,8.68,3.55),'a' if j==2 else 'w')
        for sg in [-1,1]:
            for h in (-1.42,0,1.42):k.bolt((110.66,91.31+sg*4.11,-1.98-j*3.62+h),X,.097)
    box((110.67,91.31,-6.22),(.07,7.52,1.34),'o')
    label('26','26   /   THERMAL',(110.716,91.31,-6.23),basis(Y,Z,X),.673)
    for j in range(8):box((110.683,88.1+j*.29,-7.56),(.042,.16,.48),'g')
    box((109.36,76.36,1.06),(1.52,9.26,1.88),'g')
    label('26','03    /    SECURED',(110.139,76.36,1.07),basis(Y,Z,X),.76)
    k.emit('三号闸 · 跨缝锁紧器与替换隔热板')
    k=Kit('26');box=k.box
    # Crew access inset pictured beside the industrial shutters.
    for z,x0,width,height,m in [(-11.82,112.73,2.48,3.64,'g'),(-11.85,113.14,2.04,3.26,'a'),(-11.88,113.38,1.69,2.68,'n'),(-11.87,113.52,1.47,2.43,'t')]:
        box((x0,60.84,z),(.62,width,height),m,.23)
    box((113.87,60.84,-11.31),(.11,1.01,.45),'b')
    box((113.98,60.84,-11.33),(.08,.77,.19),'l')
    k.ring((113.94,60.84,-12.15),X,.234,.032,'y')
    for j in range(3):
        x0=114.83-.342*j
        box((x0,60.84,-13.607+.19*j),(.43,1.95,.2+.015*j),'t')
        box((x0+.211,60.84,-13.56+.19*j),(.024,1.81,.048),'y')
        for sg in [-1,1]:k.rod((x0,60.84+sg*.85,-13.77),(x0,60.84+sg*.85,-13.567+.19*j),.075,'g')
    for y in [76.56,89.31]:
        box((117.92,y,-13.665),(14.87,.19,.044),'y')
        for j in range(8):box((111.55+j*1.81,y+.31,-13.667),(.92,.088,.037),'w')
    for j in range(11):box((115.93,63+j*.89,-13.667),(1.05,.468,.038),'w')
    k.emit('步行小门与装卸分界')
    # Raised, segmented thermal packs follow the starboard and port shoulder surfaces.
    for side,tag in [(1,'右'),(-1,'左')]:
        q=find('26',tag+'   /   艉肩整体外壳')
        T=BVHTree.FromObject(q,b.context.evaluated_depsgraph_get());M=rel('26',q);inv=M.inverted()
        k=Kit('26')
        for j in range(4 if side>0 else 3):
            y=-321+j*49;x=(118+j*4)*side
            def hit(a,b):
                h=T.ray_cast(inv@V((a,b,230)),-Z)[0]
                return M@h if h is not None else None
            p=hit(x,y);a=hit(x+12,y);c=hit(x,y+14)
            if any(z is None for z in (p,a,c)):continue
            ex=(a-p).normalized();ez=ex.cross(c-p).normalized();ey=ez.cross(ex)
            m=basis(ex,ey,ez)
            if ez.z<.56:continue
            def tile(t,sz,colour,ch):k.box(p+m@V(t),sz,colour,ch,m)
            tile((0,0,-1),(71,46,9),'g',5)
            tile((0,0,3.3),(68,44,3.4),'a',4)
            tile((0,0,5.0),(63,39,2.23),'n',3)
            for i in range(13):
                tile(((i-6)*4.57,0,6.65),(2.98,34,2.58),'t' if i%4 or j!=2 else 'a',.51)
            for sign in (-1,1):
                tile((0,sign*19.3,6.69),(59,.85,.87),'c',.26)
                tile((sign*32.6,0,5.6),(2.68,31,2.36),'y' if j==0 else 'w',.7)
        if k.verts:k.emit(tag+'肩 · 分区换热盒')
        fin=find('26',tag+'   /   耐热尾鳍')
        for p in fin.data.vertices:
            h=(rel('26',fin)@p.co).z
            f=max(0,(h-58)/60)
            p.co.z+=f*28/S;p.co.y-=f*18/S
        fin.data.update()
    v['B49']='三号闸已锁定 · 分区换热型'

def relay():
    q=fleetmap['27']
    door=find('27','半开气闸');trimboard=find('27','玻璃夹层')
    shift(door,3160,4144,(-3.24,0,0))
    shift(trimboard,0,4970,(-3.24,0,0))
    trim(trimboard,[(7774,7854)])
    door.name='27 / C08 · 已闭合压力门与内舱'
    trim(find('27','线夹、遥测'),[(0,456)])
    dk=find('27','脐带缆和气瓶箱')
    trim(dk,[(4592,7544)])
    dk.name='27 / 作业平台 · 空载槽与回收轴'
    for o in list(q.children_recursive):
        if o.type=='FONT':
            value=o.data.body.strip()
            if value=='O2':drop(o)
            elif 'EVA' in value or 'PRESSURE' in value:o.location.x-=3.24
        elif o.type=='LIGHT' and any(w in o.name for w in ('灯槽','检视灯')):o.hide_render=True;o.hide_viewport=True
        elif o.type=='LIGHT' and '廊下照明' in o.name:o.data=o.data.copy();o.data.energy*=.35
    for pat in ['光路 A','光路 B','光路 D','C 环 / 54']:
        reduce_glow(find('27',pat),lambda n:'光导' in n or n in ('冷白','航标','信标'),.29)
    # Rewind two distinct insulated leads onto the existing flanged hub.
    k=Kit('27');box=k.box
    p=V((-18.81,13.39,-30.94))
    k.rod(p-Y*.16,p+Y*1.12,.59,'g',48)
    for i in range(6):k.ring(p+Y*(i*.174),Y,.718,.085,'n' if i<4 else 'y',64)
    for d1 in [-.128,1.02]:
        k.rod(p+Y*d1,p+Y*(d1+.105),.926,'a',48)
        k.ring(p+Y*(d1+.104),Y,.837,.046,'c')
    k.rod(p+Y*1.125,p+Y*1.24,.47,'t',28)
    k.rod(p+Y*1.22,p+Y*1.34,.218,'c',8)
    for x,m in [(-19.06,'n'),(-18.74,'y')]:
        k.tube([(x,13.85,-31.51),(x,14.03,-31.75),(x,14.03,-32.03),(x,13.93,-32.24),(x,13.76,-32.34)],.073,m)
        k.rod((x,13.74,-32.48),(x,13.74,-32.15),.126,'a',16)
        k.ring((x,13.74,-32.28),Z,.132,.023,'c')
    box((-18.9,12.79,-32.56),(1.01,2.24,.26),'g')
    # Empty bottle restraint beds: worn rails, captive clamps and bare connection plates.
    for x,y,width in [(-18.63,14.44,1.76),(-17,14,1.14),(-11.98,15.24,1.02)]:
        box((x,y,-35.94),(width,1.2,.131),'n')
        box((x,y,-35.872),(width-.07,1.08,.067),'t')
        for sg in [-1,1]:
            u=x+width*.35*sg
            box((u,y,-35.804),(.114,1.18,.089),'a')
            box((u,y-.509,-35.71),(.148,.19,.25),'y')
            k.rod((u-.09,y+.48,-35.712),(u+.09,y+.48,-35.712),.077,'c')
            for v in (-.29,.29):k.bolt((u,y+v,-35.765),Z,.035)
    k.emit('C08 · 卷收盘、插座与空瓶架')
    # Clamped pressure door, keyed sockets, edge locks, step and stowed access rail.
    k=Kit('27');box=k.box
    for sg in (-1,1):
        for z in (-30.42,-32.41,-34.33):
            x=-13.5+2.643*sg
            box((x,14.36,z),(1.04,.37,.476),'g')
            box((x,14.591,z),(.875,.146,.322),'a')
            k.rod((x+sg*.245,14.65,z),(x+sg*.245,14.82,z),.129,'c',8)
            box((x-.098*sg,14.675,z),(.294,.027,.086),'v')
    box((-10.04,14.13,-32.342),(.611,.818,5.47),'t')
    for i in range(6):box((-10.042,14.59,-34.62+i*.84),(.425,.209,.579),'y' if i in [0,5] else 'g')
    box((-13.37,14.569,-34.916),(2.74,.121,.483),'b')
    label('27','LOCKED    /    C08',(-13.37,14.639,-34.915),basis(-X,Z,Y),.245)
    for z in (-35.714,-35.457):box((-13.5,14.1,z),(2.54,1.04 if z<-35.6 else .55,.242),'t')
    for i in range(7):box((-14.52+i*.335,14.38,-35.56),(.14,.29,.055),'y')
    for z in (-35.34,-34.84):k.rod((-15.83,16.16,z),(-12.63,16.16,z),.047,'t')
    for x in [-15.65,-12.83]:
        k.rod((x,16.16,-35.52),(x,16.16,-34.76),.056,'a')
        for z in (-35.34,-34.84):k.ring((x,16.16,z),X,.063,.036,'y')
    k.emit('C08 · 机械压锁与封闭护栏')
    # Mast-mounted offset heat exchangers use the open flank opposite the second mast.
    k=Kit('27');box=k.box
    for level,sg in [(43,-1),(94,-1)]:
        k.rod((-8,0,level),(-32,0,level),2.22,'t')
        k.rod((-19,0,level),(-24,0,level),3.56,'a')
        k.ring((-23,0,level),X,3.45,.28,'o')
        for y in [-2.4,2.4]:
            k.beam((-14,y,level-10),(-31,y,level),.94,1.27,'g')
            k.beam((-14,y,level+9),(-31,y,level),.94,1.27,'t')
        box((-33,0,level),(5,7.2,22),'g',1.1)
        for j in (-1,1):
            z=level+j*10.33
            k.rod((-33,0,z),(-73,0,z),.78,'a')
            k.rod((-33,0,z+1.6*j),(-70,0,z+1.6*j),.34,'c')
            for x in [-36,-53,-69]:k.rod((x,0,z-.9),(x,0,z+2.22*j),.99,'t')
        for i in range(5):
            x=-37.83-7.6*i
            box((x,0,level),(7.47,1.62,19.74),'t',.37)
            for sg2 in [-1,1]:
                box((x,.89*sg2,level),(6.88,.33,18.5),'b' if i!=1 else 'a',.13)
                for j in range(10):
                    box((x,1.11*sg2,level-8+j*1.77),(6.57,.26,.151),'t',.066)
            k.rod((x-3.71,0,level-10.62),(x-3.71,0,level+10.62),.24,'a')
    k.emit('主桅 · 展开式双组散热翼')
    # Low-emission service band in the ring. Swap individual ceramic cover sections.
    o=find('27','C 环 / 切削护唇')
    mesh=o.data
    for m in ['t','c','g']:mesh.materials.append(palette[m])
    sel={}
    for ids in parts(o):
        p=sum((mesh.vertices[i].co for i in ids),V())/len(ids)
        theta=math.degrees(math.atan2(p.y,p.x))
        if 91<theta<128 or -155<theta<-127:
            mi=len(mesh.materials)-(1 if theta<0 else (2 if theta<101 else 3))
            for index in ids:sel[index]=mi
    for f in mesh.polygons:
        if f.vertices[0] in sel:f.material_index=sel[f.vertices[0]]
    mesh.update()
    q['B49']='C08 封舱 · 双组散热翼展开'
