from outfits import *
def patch(q,x,y,z,w,h,t,m,seed,serial=''):
    rng=random.Random(seed)
    q.box((x,y,z),(w,h,t),'n',min(.45,.11*h))
    q.box((x,y,z+t*.55),(w*.958,h*.954,t*.44),m,min(.38,.15*h))
    H=z+t*.77
    for sg in [-1,1]:
        for j in range(4):
            q.bolt((x+(j-1.5)*.27*w,y+sg*.399*h,H),Z,min(w,h)*.022)
    for j in range(8):
        u=x+rng.uniform(-.39,.31)*w;v=y+rng.choice([-1,1])*h*.433
        strip(q,[(u+w*.011*i,v,H) for i in range(7)],.026,'p' if j%3 else 's',seed+j,.012)
    if serial:
        q.box((x,y,H+.02),(w*.65,h*.32,.065),'g',.036)
        texton(q,(x,y,H+.064),serial,min(.67,h*.23))
def attack(k):
    r=fleetmap[k];i=int(k)
    if i in (8,17):
        # Preserve the orange shoulder stripe. Concentrate wear aft of the service radiator.
        repair=i==17
        for sg in [-1,1]:
            x=33*sg
            q=station(k,x,-47,14.2,11.62)
            if repair:
                patch(q,0,0,.54,13.39,10.33,.478,'f',i)
                for a in [-1,1]:
                    groove(q,(3.01*a,.71,1.02),5.23,5.56,7,.41,'t')
                q.box((0,-3.21,1.046),(8.16,1.22,.17),'g')
                texton(q,(0,-3.21,1.156),'17   /   REFIT',.836)
                for j in [0,1,2]:
                    q.box((-5.35+1.51*j,3.88,.944),(.89,.467,.088),'r')
            else:
                for j in [-1,1]:
                    patch(q,j*3.29,0,.463,6.41,10.12,.352,'h' if j==1 else 'e',i+j)
                    groove(q,(j*3.29,.3,.825),4.96,6.89,8,1.13,'i' if j<0 else 'e')
                harness(q,[(-5,-3.11,.72),(-4.22,-3.91,1.04),(-1.89,-4.05,1.05),(2.15,-4.05,1.05),(4.45,-3.91,1.11),(5,-3.11,.71)],.163,'c',(2,3))
            q.emit(('右' if sg>0 else '左')+'肩 · '+('新换冷却盒' if repair else '受热陶瓷格栅'))
            # Extend the thermal zone longitudinally, with a cool spare on 17.
            for j in range(3 if repair else 4):
                q=station(k,sg*32,-63-6.12*j,14.17,5.7)
                for sv in [-1,1]:
                    patch(q,3.31*sv,0,.48,6.36,5.13,.328,(['i','t','f'] if repair else ['t','h','e','g'])[j],i+j)
                    for a in [-1,1]:q.box((3.31*sv+a*1.18,0,.78),(.614,2.5,.109),'a' if repair else 'c')
                q.emit('肩部隔热带 '+str(j+1))
        r['B50']='肩部隔热层返修' if repair else '肩部热循环痕迹'
    if i in (15,16):
        # Structural service insert across the exposed transverse struts.
        for sg in [-1,1]:
            q=Kit(k,(sg*19.2,40.7,11.21))
            for y in (-2.48,2.48):
                q.box((0,y,-1.267),(21.83,.875,2.4),'t',.173)
                for j in [-1,1]:
                    q.box((j*8.67,y,-2.51),(2.87,1.32,4.13),'g')
                    for f in [-1,1]:q.bolt((j*8.67+f*.55,y,.012),Z,.14)
            q.box((0,0,.052),(16.72,6.62,.51),'a')
            q.box((0,0,.302),(16.46,6.44,.16),'n')
            bus(q,16.57,6.8,1.485 if i==16 and sg==1 else 0,'i' if i==15 else 'b',i)
            # Separate conduits with bolted P-clips anchored to the beam.
            for j in range(3):
                y=-4.43-j*.569
                harness(q,[(-10.74,y+.78,-.82),(-9.33,y,.43),(-6.92,y,.6),(-3.45,y,.49),(0,y,.42),(3.45,y,.52),(6.92,y,.6),(9.18,y,.52),(10.51,y+.78,-.78)],.203,'c' if j==0 else 'n' if j==1 else ('b' if i==16 else 'a'),(2,3,4,5,6))
            for j in range(5):
                x=(j-2)*3.46
                q.box((x,-4.31,.01),(.57,3.94,.464),'t')
                q.box((x,-5.03,.899),(.32,2.5,.16),'a')
                for y in [-6.18,-3.88]:
                    q.rod((x,y,.13),(x,y,.902),.111,'t')
                    q.bolt((x,y,.95),Z,.081)
            if i==15:
                texton(q,(0,2.23,1.38),'15  /  B',.639,'w')
            q.emit('连接桥 · 三联线束与'+('检修翻盖' if i==16 and sg==1 else '封板'))
            t=station(k,sg*33.64,40.49,7.18,13.4)
            patch(t,0,0,.51,6.53,11.81,.53,'w' if i==16 else 't',i,'R-16' if i==16 else 'A-15')
            t.emit('端部支承盖板')
        r['B50']='连接桥检修中' if i==16 else '连接桥封存'
    if i in (22,23):
        for sg in [-1,1]:
            # Different replacement histories at the existing swivel position.
            q=station(k,sg*32.8,-51.7,10.05,17.76)
            if i==22:
                for j in [-1,1]:
                    patch(q,0,j*4.052,.49,9.03,7.819,.465,'f' if j==1 else 'a',44+j,'22 / A' if j==1 else '')
                groove(q,(0,-4.08,.918),6.89,4.03,7,.6,'g')
            else:
                q.box((0,0,.598),(9.12,15.63,.68),'g')
                for x in (-2.96,0,2.96):
                    q.box((x,0,1.12),(2.411,14.73,.52),'h' if x else 't')
                    for j in range(9):
                        q.box((x,(j-4)*1.49,1.39),(1.88,.73,.16),'e' if (j in [2,3,4] and x!=0) else 'i')
                q.box((0,3.95,1.566),(7.39,1.16,.266),'y')
                texton(q,(0,3.95,1.72),'23   MK II',.69,'g')
            for j in [-1,1]:
                x=3.86*j
                q.box((x,0,1.33),(.34,14.14,.38),'a' if i==22 else 'c')
                for a in [-6.19,-2.16,2.16,6.19]:q.bolt((x,a,1.55),Z,.116)
            q.emit('翼根 · '+('替换承板' if i==22 else '旧散热片和检修标记'))
            t=station(k,sg*35,-50,16.7,10.32,-1)
            groove(t,(0,0,.47),14.3,7.84,9,.33 if i==22 else .96,'t' if i==22 else 'a')
            for j in [-1,1]:t.box((j*7.55,0,.841),(.428,7.65,.8),'i' if i==22 else 'c')
            t.emit('下翼根 · 防护百叶')
        q=station(k,0,-24.28,13.69,22.2,-1)
        q.box((0,0,.594),(12.26,19.934,.72),'t')
        for j in (-1,1):
            patch(q,0,j*4.85,1.01,11.884,9.501,.522,'i' if i==22 else 't',i+j)
            arc(q,(0,j*4.85,1.36),I,2.19,3.91,.41,'g')
            arc(q,(0,j*4.85,1.736),I,2.63,3.09,.23,'a' if i==22 else 'c')
            for h in range(8):
                a=h*pi/4
                q.bolt((3.517*cos(a),j*4.85+3.517*sin(a),1.78),Z,.154)
        q.emit('中腹 · 维护接驳环')
        light(k,(79,-92,-32),(17,-34,-5),22800 if i==22 else 18600,42,(.65,.79,1) if i==22 else (1,.79,.56),'侧后反射',156)
        r['B50']='下翼侧掠反照 '+k
    lowpower(k,{8:.57,17:.39,15:.64,16:.46,22:.63,23:.51}[i])
