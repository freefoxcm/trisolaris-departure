from outfits import *
def scanner(k):
    # The ring planes are square to the plume axes, which are in fleet co-moving coordinates.
    o=fleetmap[k];R=o.matrix_world.to_3x3().inverted()
    lowpower(k,.072 if k=='06' else .056)
    reduce_glow(o,lambda s:'尾缘光带' in s or 'Dock Fresnel' in s,.105)
    A=basis(R@X,R@Z,-(R@Y))
    nozzles=[]
    for i in range(2):
        vol=find(k,'体积尾焰 0'+str(i))
        vs=[vol.matrix_local@v.co for v in vol.data.vertices[:24]]
        c=sum(vs,V())/24
        c-=R@Y*(6.89 if k=='06' else 7.91)
        nozzles.append(c)
        print('Nozzle',k,i,c,flush=True)
        e=Kit(k,c,A)
        # Revolved ceramic liner mouths with bolted oblong flange and raised stiffeners.
        W,H=(8.85,3.12) if k=='06' else (10.1,3.69)
        if i==0 and k=='07':H*=.96
        def pt(a,ratio,z):
            return V((W*cos(a)*ratio,H*sin(a)*ratio,z))
        def band(r1,r2,z1,z2,m,a=0,b=tau,n=80):
            d=(r2-r1)*.17;h=min(.06,(z2-z1)*.27)
            e.loft([[pt(a+(b-a)*j/n,t,z) for t,z in [(r1,z1+h),(r1+d,z1),(r2-d,z1),(r2,z1+h),(r2,z2-h),(r2-d,z2),(r1+d,z2),(r1,z2-h)]] for j in range(n+(b-a<tau-.0001))],m,b-a>=tau-.0001)
        band(.708,1.16,-8.57,-.28,'g')
        band(.767,1.12,-.41,.18,'t')
        band(.905,1.09,.12,.35,'a')
        band(.95,.979,.33,.413,'c')
        band(.877,.902,.17,.357,'n')
        for j in range(4):
            band(.69-.022*j,.81,-1.3*(j+1)-.65,-.43-j*1.3,['h','e','i','g'][j])
        for j in range(32):
            a=tau*j/32
            mat=('h','i','a','t')[(j//3+i)%4] if k=='06' else ('i' if j not in [5,9,10,17,24] else 'w')
            band(.717,.866,-.81,.52+.094*sin(j*.73),mat,a+.009,a+tau/32-.009,5)
            if j%2==0:
                e.bolt(pt(a+.087,1.036,.368),Z,.081)
            if j%4==0:band(.77,.813,.52+.094*sin(j*.73)-.03,.58+.094*sin(j*.73),'c',a+.04,a+.15,3)
        # Back ribs border the undisturbed exhaust volume.
        for j in range(13):
            a=(j+1)*pi/14
            for side in (-1,1):
                t=pt(a*side,.72,-.9);u=pt(a*side,.62,-6.62)
                e.beam(t,u,.117,.109,'e' if j%3==0 else 'a')
        for sg in [-1,1]:
            pos=pt(pi/2*sg,1.11,-.22)
            e.box(pos,(2.35,.59,.86),'t')
            e.box(pos+Z*.435,(1.7,.21,.105),'c' if i else 'a')
        e.emit(('左' if not i else '右')+'侧喷口 · 陶瓷衬瓦与分区热套')
    mid=(nozzles[0]+nozzles[1])/2;e=Kit(k,mid,A)
    e.box((0,0,-3.16),(1.72,4.91,8.11),'g',.21)
    e.box((0,0,.965),(1.51,4.33,.322),'t')
    for j in range(7):e.box((0,(j-3)*.499,1.145),(1.17,.207,.27),'c' if j==4 else 'a')
    e.emit('双喷口 · 中隔梁')
    # Separate the service and fresh replacement states on the ventral skin.
    if k=='06':
        v=station(k,1.6,-15,15.4,12.6,-1)
        bus(v,15.4,12.6,1.46,'f',68)
        v.emit('传感器检修 · 开盖与校准端子')
        v=station(k,-10.5,-14,6.95,10.71,-1)
        arc(v,(0,0,.25),I,1.78,3.14,.58,'t')
        arc(v,(0,0,.74),I,2.14,2.97,.29,'a')
        v.rod((0,0,.22),(0,0,.85),2.026,'b',48)
        for i in range(14):
            a=i*tau/14;v.bolt((2.6*cos(a),2.6*sin(a),1.03),Z,.104)
        v.box((0,4.19,.39),(4.91,.72,.36),'y')
        texton(v,(0,4.21,.589),'06    /    CAL',.53,'n')
        v.emit('下视光学座与校准刻度')
    else:
        v=station(k,0,-15.4,21.8,14.9,-1)
        for j in range(3):
            for t in range(2):
                x=(j-1)*6.64;y=(t-.5)*6.67
                n=(j,t) in [(1,0),(2,0)]
                v.box((x,y,.496),(6.49,6.46,.502),'w' if n else ('t' if j else 'i'),.411)
                v.box((x,y,.752),(5.84,5.81,.089),'f' if n else 'g',.287)
                for sg in (-1,1):
                    for sv in (-1,1):v.bolt((x+2.48*sg,y+2.45*sv,.793),Z,.113)
                if n:
                    v.box((x,y-1.7,.805),(3.6,.431,.044),'o')
                    texton(v,(x,y+.25,.802),'07   /   R'+str(j),.79,'g')
                else:groove(v,(x,y,.83),4.35,2.72,6,.4,'t')
        v.emit('腹甲 · 更换的双联隔热板')
    for sg in [-1,1]:
        v=station(k,sg*10,-31,10.7,8.19,-1)
        groove(v,(0,0,.439),8.57,6.27,9,.78 if k=='06' else .36,'h' if sg<0 else 't')
        boltset(v,4.64,3.41,.33,.125)
        for j in range(3):
            v.box((-1.1+j*1.1,-3.32,.419),(.8,.258,.256),'l' if j!=1 else 'g')
        v.emit(('左' if sg==-1 else '右')+'腹 · 换热唇口')
    light(k,(19,-43,-34),(0,-14,-7),1900,19,(.63,.78,1),'腹部反照',66)
    o['B50']='下视校准' if k=='06' else '返修隔热瓦'
def edging(k,x,y,L,sgn,seed):
    # Narrow polished tracks and broken edge chips follow actual wing skin samples.
    o=Kit(k);rng=random.Random(seed);points=[]
    for i in range(61):
        u=x+sgn*L*(i/60-.5);v=y-.51*(abs(u)-abs(x))
        hit=ray(k,u,v)
        if hit is not None:points.append(hit)
    if len(points)<12:return
    for q in [0,1]:
        row=[]
        for p in points:
            u=ray(k,p.x,p.y+q*1.51)
            if u is None:continue
            width=.115 if q else .23
            row.append([u+V((0,-width,-.148)),u+V((0,-width,.051)),u+V((0,width,.051)),u+V((0,width,-.148))])
        if len(row)>1:o.loft(row,'a' if q==0 else 'n')
    for i in range(24):
        idx=rng.randint(0,len(points)-4);p=points[idx];u=points[idx+3]
        if (p-u).length<3.2:
            o.beam(p+Z*.089,u+Z*.089,.107,.072,rng.choice(['p','s','s','g']))
    o.emit('前缘 · 接触带与补缝')
def escort(k):
    i=int(k);r=fleetmap[k];x,y=esc[k]
    # Keep inspection hardware clear of the retained navigation bars.
    if i==2:x,y=63.2,1.6
    if i==4:x,y=60.5,-5
    soften(r,lambda n:'烟灰钛' in n or '钢青' in n or '局部合金' in n or '检修蒙皮' in n,.43,.84)
    lowpower(k,.58+(i%3)*.058)
    if k in ['02','05']:
        W,H=(19.3,15.32) if i==2 else (23.6,16.73)
        q=station(k,x,y,W,H)
        bus(q,W,H,0 if i==2 else 1.63,'t' if i==2 else 'i',i)
        for sg in [-1,1]:lug(q,(sg*W*.424,-.403*H,1.18 if i==2 else .76),.325)
        if i==2:texton(q,(0,1.79,1.34),'02    /    SEALED',.84,'w')
        q.emit('翼根 · 闭锁日检盖' if i==2 else '翼根 · 开启的接线井')
    elif k in ['12','14']:
        W,H=(25.1,14.12) if i==12 else (34.9,19.84)
        q=station(k,x,y,W,H);q.box((0,0,.458),(.936*W,.91*H,.469),'t')
        for j in [-1,1]:
            groove(q,(W*.222*j,0,.798),.413*W,.723*H,9 if i==14 else 12,1.13 if i==14 else .152,'a' if i==14 else 'g')
            for v in [-1,1]:
                q.box((j*W*.231,v*H*.395,.84),(.4*W,.48,.3),'y' if (j==1 and i==12) else 'i')
        q.box((0,0,.843),(.045*W,H*.81,.45),'f' if i==14 else 'g')
        for j in range(7):q.bolt((0,H*.104*(j-3),1.065),Z,.145)
        q.emit('高开度散热百叶' if i==14 else '待机百叶与黄漆止挡')
    elif k in ['03','11']:
        q=station(k,x,y,19.8,14.8)
        q.box((0,0,.52),(17.86,13.31,.58),'t' if i==3 else 'i')
        for j in [-1,1]:
            q.box((4.25*j,0,.883),(8.32,12,.288),'g')
            q.box((4.25*j,0,1.03),(7.83,11.6,.121),'f' if i==3 else 't')
            for sv in [-1,1]:
                for h in [-4.44,0,4.44]:q.bolt((4.25*j+sv*3.35,h,1.132),Z,.148)
            q.box((j*4.25,3.34,1.19),(5.48,.75,.29),'n')
            for l in range(4):q.box((j*4.25+(l-1.5)*1.19,3.34,1.36),(1.03,.34,.1),('l' if i==3 else 'v') if l<3 else 'g')
        arc(q,(0,0,1.16),I,1.23,2.28,.37,'g')
        arc(q,(0,0,1.5),I,1.5,1.99,.23,'y' if i==3 else 'a')
        q.rod((0,0,.763),(0,0,1.46),1.36,'b')
        ringwear(q,(0,0,1.727),I,1.77,.19,i,9,.038)
        texton(q,(4.2,-2.45,1.12),k+'  /  H',1.342,'g' if i==3 else 'w')
        q.emit('通道双扇盖 · 副锁与舱门灯')
    else:
        q=station(k,x,y,17.57,12.37)
        q.box((0,0,.52),(15.95,11.19,.55),'d')
        for j in [-1,1]:
            for sg in [-1,1]:
                q.box((j*3.91,sg*2.68,.888),(7.57,5.145,.351),'f' if j==1 or i==13 else 't',.55)
                q.box((j*3.91,sg*2.68,1.08),(5.49,.81,.15),'r' if i==4 else 'b')
                for h in [-1,1]:q.bolt((j*3.91+h*2.92,sg*4.42,1.081),Z,.139)
        q.box((0,0,1.19),(6.81,2.2,.37),'g')
        texton(q,(0,0,1.404),k+'   /   '+('INS' if i==4 else 'RPL'),1.22)
        q.emit('分体蒙皮与维修铭牌')
    # Second, shorter run of patch plates on the same skin, individually keyed.
    u=x-4 if k!='13' else x-5;count={2:2,3:2,4:3,5:4,11:3,12:2,13:2,14:5}[i]
    for j in range(count):
        px=u+(j-(count-1)/2)*6.4;py=y+14.38-.21*(px-u)
        p=ray(k,px,py)
        if not p:continue
        t=station(k,px,py,5.78,5.61)
        t.box((0,0,.395),(5.22,5.06,.36),('w' if j==1 else 'f') if i in [14,5,4,11] else 't')
        boltset(t,2.02,2.0,.592,.122)
        for h in range(3):
            t.box((-1.2+h*1.2,0,.599),(.62,2.61,.061),'a' if j%2 else 'g')
        t.emit('补漆盖板 '+str(j+1))
    edging(k,x-4,y+20.5,min(50.8,x*1.06),1,147+i)
    r['B50']='翼面维护 '+k
