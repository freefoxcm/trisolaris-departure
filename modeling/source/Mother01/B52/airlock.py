from mechanics import *
def door():
    k='27';hull=ships[k]
    # Original front sheet, bevels, glass and markings slide along the original x-axis.
    times=[(1,1.),(512,1.),(708,0.),(2085,0.),(2252,1.),(2354,1.),(2496,0.),(2580,0.)]
    for pat,lo,hi in [('闭合压力门',3160,4144),('玻璃夹层',0,4970)]:
        q=find(k,pat);assert q.data.users==1
        q.shape_key_add(name='Basis')
        block=q.shape_key_add(name='B52 C08 滑门行程')
        for p in block.data[lo:hi]:p.co.x+=3.24
        program(block,'value',times)
    track=node(k,'C08 · 门扇随动托架',hull)
    program(track,'location',[(f,(3.24*u,0,0)) for f,u in times])
    for ob in list(hull.children_recursive):
        if ob.type=='FONT':
            st=ob.data.body.strip()
            if 'LOCKED' in st:
                ob.data=ob.data.copy();ob.data.body='C08    /    27';ob.parent=track
            elif 'EVA' in st or 'PRESSURE' in st:ob.parent=track
    # Keep stairs and rail. Rebuild six dogs separately on the two jambs.
    q=find(k,'机械压锁')
    trim(q,[(0,1024)])
    q.name='27 · C08 下踏板与固定护栏'
    kit=Kit(k)
    kit.box((-13.37,14.569,-34.916),(2.74,.121,.483),'b')
    kit.box((-13.37,14.633,-35.118),(2.36,.026,.038),'s')
    for j in range(8):kit.box((-15.64+j*.099,14.568,-34.85),(.054,.062,.257),'u' if j%2 else 'n',.022,Matrix.Rotation(.34,3,'Y'))
    for sg in [-1,1]:
        x=-13.5+sg*2.31
        for z in [-30.42,-32.41,-34.33]:
            kit.box((x,14.556,z),(.524,.13,.403),'h')
            kit.box((x,14.63,z),(.423,.064,.319),'s')
            kit.box((x,14.661,z),(.24,.024,.195),'g')
    finish(kit,'C08 · 铭牌和磨亮的锁座',track)
    # Fixed rails sit above and beneath the panel. Stops are clear of the glass at full travel.
    kit=Kit(k)
    for z in [-28.881,-35.77]:
        kit.box((-11.81,14.42,z),(9.37,.34,.123),'t')
        kit.rod((-16.49,14.538,z),(-7.27,14.538,z),.062,'s',18)
        for i in range(8):
            kit.box((-16.21+i*1.237,14.26,z),(.187,.592,.275),'g')
            kit.bolt((-16.21+i*1.237,14.57,z),Y,.048)
    for z in [-28.89,-35.77]:
        kit.box((-6.824,14.18,z),(.552,.9,.392),'t')
        kit.box((-6.949,14.625,z),(.31,.13,.285),'u')
        kit.rod((-7.434,14.3,z),(-6.985,14.3,z),.095,'s')
    kit.box((-16.746,14.14,-32.368),(.57,.7,5.717),'t')
    finish(kit,'C08 · 导轨与缓冲端挡',hull)
    # Leading side travels with the leaf. Fixed left dogs are outside the swept edge until seated.
    for sg in (-1,1):
        par=hull if sg==-1 else track
        kit=Kit(k)
        if sg==1:
            kit.box((-10.559,14.104,-32.35),(.584,.65,5.995),'t')
            for z in [-29.23,-35.436]:
                kit.box((-10.559,14.14,z),(.58,.63,.52),'u')
                kit.rod((-10.559,14.14,z),(-10.559,14.14,-28.878 if z>-30 else -35.774),.11,'a')
        for i,z in enumerate((-30.42,-32.41,-34.33)):
            x=-13.5+3.064*sg
            kit.box((x,14.508,z),(.52,.488,.653),'g',.062)
            kit.box((x,14.786,z),(.54,.245,.448),'t')
            kit.rod((x,14.82,z),(x,14.996,z),.139,'c',8)
            kit.bolt((x,15.01,z),Y,.09)
            lock=node(k,'C08 压锁 '+str(sg)+' '+str(i),par,(x,14.963,z))
            delay=[11,0,19][i]+(4 if sg==1 else 0)
            def keys(free,fixed):
                return [(f+delay,vv) for f,vv in [(1,free),(713,free),(738,fixed),(2032,fixed),(2056,free),(2500,free),(2526,fixed)]]
            program(lock,'rotation_euler',[(f,(0,radians(a),0)) for f,a in keys(81*sg,0)])
            ident='p'+str(sg)+str(i)
            led(ident,'C08 锁定 '+ident,(.21,1,.601),keys(.0,3.39))
            program(palette[ident].node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',keys((.016,.023,.023,1),(.21,.68,.49,1)))
            a=Kit(k)
            a.box((-.373*sg,.044,0),(.944,.171,.305),'a')
            a.box((-.694*sg,-.107,0),(.228,.376,.249),'g')
            a.rod((-.694*sg,-.261,0),(-.694*sg,-.296,0),.091,'s')
            a.box((-.499*sg,.139,0),(.302,.058,.154),'n')
            a.box((-.499*sg,.172,0),(.239,.032,.083),ident)
            a.rod((0,.097,0),(0,.198,0),.12,'u',8)
            finish(a,'C08 · 偏心压爪 '+ident,lock)
        finish(kit,'C08 · 驱动梁 '+str(sg),par)
    seq=[(1,1.1),(496,1.1),(523,5),(684,3.3),(755,0),(2011,0),(2035,5),(2111,1.6),(2330,1.2),(2354,5.7),(2375,1.2),(2395,5.7),(2423,1.4),(2454,5.4),(2497,2.1),(2546,0)]
    led('c08','气闸警戒灯',(1,.274,.028),seq)
    program(palette['c08'].node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',[(f,(.036+.12*v,.021+.039*v,.009,1)) for f,v in seq])
    kit=Kit(k)
    kit.box((-13.59,14.696,-28.45),(4.52,.626,.318),'g')
    for j in range(4):
        kit.box((-15.14+j*1.03,15.01,-28.45),(.907,.105,.181),'c08')
    finish(kit,'门楣 · 关舱警戒灯',hull)
    practical(k,'门楣 · 警示反照',hull,(-13.64,15.41,-28.73),(1,.372,.112),[(f,v*19) for f,v in seq],.56)
    for ob in hull.children_recursive:
        if ob.type=='LIGHT' and '廊下照明' in ob.name:
            program(ob.data,'energy',[(f,76+220*u) for f,u in times])
    hull['B52']='C08 / 滑门、压锁和灯控'
