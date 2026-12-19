from outfits import *
def cargo(k):
    o=fleetmap[k];q=find(k,'货运设备')
    M=q.matrix_local.to_3x3()
    lowpower(k,{'09':.29,'10':.43,'18':.54,'19':.185}[k])
    for sg in [-1,1]:
        r=find(k,('右' if sg>0 else '左')+'主机')
        # Each throat has its own servicing cycle. No additional nozzle or masked exhaust.
        e=Kit(k,r.matrix_local.translation,r.matrix_local.to_3x3()@basis(X,Z,-Y))
        for j in range(24):
            a=j*pi/12;job=(j+int(k)*3+sg*5)%24
            m=('a' if job==3 else 'c' if job in [4,5] else 'h' if job in [7,8,9,10,12] else 'e' if k in ['18','10'] else 't')
            arc(e,(0,0,8.91),I,7.038,7.416,.149,m,a+.005,a+.252,5)
            if job in [2,3,4,5]:
                arc(e,(0,0,7.27),I,7.962,8.149,.534,'w' if job==2 else 'i',a+.028,a+.232,5)
        e.emit(('左' if sg==-1 else '右')+'主机 · 受热唇缘与更换片')
        for name in ['主机','辅机']:
            engine=s.objects['B46 / '+k+' · '+('右' if sg>0 else '左')+name]
            reduce_glow(engine,lambda n:'电离环' in n or '芯区' in n or '等离子' in n,{'09':.54,'10':.74,'18':.84,'19':.38}[k])
    if k=='09':
        e=Kit(k,(0,-91.18,11.88),basis(X,V((0,1,.159)),V((0,-.159,1))))
        # Mate the original wrench head to a recessed hex on the lower clamp.
        e.box((1.28,-1.476,1.054),(.64,.396,.172),'a',.062)
        e.rod((1.27,-1.47,1.079),(1.27,-1.47,1.307),.085,'c',6)
        e.ring((1.27,-1.47,1.235),Z,.159,.031,'s')
        e.rod((1.458,-1.78,1.184),(1.648,-2.09,1.165),.086,'b',16)
        for a in [.0,.06,.12]:e.ring((1.55+a*.5,-1.929-a*.873,1.18),V((.51,-.86,-.04)),.083,.009,'a')
        e.ring((1.685,-2.14,1.18),Z,.101,.019,'s')
        e.box((3.86,-2.91,.638),(.459,.37,.145),'t')
        e.ring((3.86,-2.901,.738),X,.139,.036,'c')
        for x,m in [(-3.21,'o'),(-1.98,'g'),(-.75,'y')]:
            e.ring((x,1.4,1.116),Z,.455,.041,'a')
            if x< -3:e.rod((x,1.4,.93),(x,1.4,1.31),.213,'t',12)
            for j in range(10):
                a=tau*j/10;e.rod((x+.374*cos(a),1.4+.374*sin(a),1.024),(x+.374*cos(a),1.4+.374*sin(a),1.179),.042,m,8)
            ringwear(e,(x,1.4,1.163),I,.446,.031,int(500+x*41),8)
        e.rod((1.731,-2.31,.774),(1.731,-2.31,1.112),.218,'c',12)
        e.ring((1.731,-2.31,1.115),Z,.201,.039,'s')
        for u in [-3.18,-2.02,-.77]:
            e.box((u,-2.19,.738),(.87,.305,.202),'t')
            e.box((u,-2.19,.85),(.61,.128,.045),'v' if u==-3.18 else 'l')
        for j in range(8):
            x=-3.92+j*.994;e.box((x,-3.492,.43),(.46,.24,.11),'g')
        e.emit('液冷检修 · 套接扳手、止脱扣与插座')
        light(k,(1.67,-91.37,16.28),(0,-92.73,12.73),82,2.236,(1,.78,.54),'检修内反射',9)
        o['B50']='检修工具连接'
    if k=='10':
        e=Kit(k,(0,0,0),M)
        # Concentric wear lands on the two clamp shoulders. Local frame follows the tank cylinder.
        A=basis(X,Z,-Y)
        for sg in [-1,1]:
            for i,y in enumerate((-55,-19)):
                p=V((14.5*sg,y,29.0))
                for z,mat in [(-.139,'p'),(.58,'s'),(1.019,'s')]:
                    arc(e,p-Y*z,A,12.245,12.638,.174,mat,N=128)
                for n in range(28):
                    a=(n+.17)*tau/28
                    arc(e,p+Y*.085,A,12.36,12.59,.157,'s' if (n+sg)%4 else 'e',a,a+.081,4)
                    if n%3==0:arc(e,p-Y*1.13,A,12.32,12.568,.21,'p',a+.057,a+.209,6)
                for n in range(8):
                    a=(n+.45)*tau/8;u=V((cos(a),0,sin(a)));R=basis(-Y,V((-sin(a),0,cos(a))),u)
                    end=p+u*12.719-Y*.519
                    e.box(end,(1.992,1.08,.653),'t',.132,R)
                    e.box(end+u*.321,(1.754,.773,.141),'a',.084,R)
                    for j in [-1,1]:e.bolt(end+u*.408+Y*.584*j,u,.128)
            for y in [-67,-33,4]:
                px=30.26*sg
                ringwear(e,(px+sg*.411,y,29.1),basis(Y,Z*sg,X*sg),1.085,.119,int(y+90),12,.044)
                for n in range(8):
                    a=n*pi/4;e.bolt((px+sg*.31,y+1.273*cos(a),29.1+1.273*sin(a)),X*sg,.091)
        e.emit('双罐 · 鞍座锁片、箍边抛光与底漆露出')
        o['B50']='储罐束带磨合'
    if k=='18':
        e=Kit(k,(0,0,0),M)
        for sg in [-1,1]:
            for j in [-1,1]:
                x0=sg*15.4+j*6.13
                for t in [-1,1]:
                    x=x0+t*3.22
                    for h in [-.42,-.14,.14,.42]:
                        z=33.4+20.81*h
                        arc(e,(x,-80.421,z-.62),I,.131,.192,.261,'s',N=22)
                        arc(e,(x,-80.421,z+.357),I,.133,.202,.21,'p',N=22)
                        e.box((x,-80.772,z),(.6,.105,.304),'t')
                        e.bolt((x,-80.84,z),-Y,.089)
                    e.box((x-j*.956,-80.593,35.018),(2.481,.323,.31),'a')
                    e.box((x-j*1.534,-80.764,35.018),(.873,.129,.278),'y' if j>0 else 'o')
                    for z in (24.93,42.07):
                        e.box((x,-80.462,z),(.72,.352,.956),'a',.085)
                        e.box((x,-80.644,z),(.334,.079,.563),'n',.06)
                for h in [-1,1]:
                    x=x0+j*5.44;z=33.4+h*7.075
                    e.box((x,-80.697,z),(.961,.215,1.229),'e')
                    e.box((x,-80.823,z),(.791,.093,1.062),'s')
                    e.box((x,-80.886,z),(.371,.071,.659),'g')
                for h in [-1,1]:
                    a=x0+j*5.61;z=33.4+9.59*h
                    e.box((a,-80.01,z),(1.391,1.24,1.27),'t',.133)
                    e.box((a,-80.639,z),(.99,.082,.788),'s' if j*h<0 else 'y')
                    e.box((a,-80.694,z),(.633,.093,.431),'n')
                e.box((x0,-80.187,29.31),(4.86,.135,1.102),'i' if j==1 else 't')
                texton(e,(x0,-80.273,29.31),'C18   /   '+str(1+(j+1)//2+int(sg>0)*2),.613,'w',0).rotation_euler=basis(X,Z,-Y).to_euler()
            # Hinged retaining bars rest on the four external corner blocks.
            for u in [-1,1]:
                x=sg*15.4+u*11.74
                e.beam((x,-80.781,24.04),(x-u*1.61,-80.996,30.56),.213,.259,'c')
                e.rod((x-u*1.61,-80.996,30.56),(x-u*1.21,-80.6,31.48),.186,'s')
                e.box((x-u*1.21,-80.43,31.48),(.824,.69,.556),'g')
        e.emit('高箱 · 角件咬合面与磨亮的锁杆')
        light(k,(33,-92,38),(5,-75,30),2170,13,(.96,.81,.66),'装卸反照',65)
        o['B50']='货箱锁止与装卸接触'
    if k=='19':
        e=Kit(k,(0,0,0),M)
        for sg in [-1,1]:
            for j in range(3):
                x=sg*22;y=-52+j*23
                C=V((x,y,-33.57));A=basis(X,-Y,-Z)
                arc(e,C-Z*.868,A,3.28,3.567,.152,'s')
                ringwear(e,C-Z*.953,A,4.18,.23,61+j,19,.032)
                for t in range(6):
                    a=t*tau/6+.18*j
                    arc(e,C-Z*.378,A,4.721,5.21,.322,'a' if t%2 else 't',a,a+.69,12)
                    arc(e,C-Z*.661,A,4.827,5.14,.094,'s',a+.04,a+.34,8)
                    u=V((cos(a+.592),-sin(a+.592),0))
                    e.bolt(C+u*4.98-Z*.709,-Z,.121)
                for f in [-1,1]:
                    p=C+V((5.51*f,0,-.612))
                    e.box(p,(1.036,7.612,.638),'g')
                    e.box(p-Z*.344,(.72,6.59,.129),'s')
                    for h in [-2.71,2.71]:e.box(p+V((0,h,-.462)),(1.202,1.26,.406),'y')
                    for h in [-2.385,2.385]:e.bolt(p+V((0,h,-.699)),-Z,.105)
                for t in [-1,1]:
                    e.box((x+t*5.07,y+5.96,-34.06),(1.883,.595,.44),'n')
                    e.box((x+t*5.07,y+5.96,-34.32),(1.56,.299,.13),'l' if j==1 else 'a')
            for j in range(2):
                y=-40.5+j*23
                for t in [-1,1]:
                    x=sg*22+3.44*t
                    harness(e,[(x,y-5.2,-33.79),(x,y-4.02,-34.76),(x+.51*t,y,-34.86),(x,y+4.02,-34.73),(x,y+5.2,-33.79)],.196,'c' if t<0 else 'n',(1,3))
        e.emit('腹挂区 · 导正滑道与受力面')
        light(k,(54,-38,-61),(16,-26,-32),10600,28,(.65,.82,1),'腹挂区反照',96)
        o['B50']='空载腹部接驳'
    light(k,(72,-113,-25),(36,-76,-6),1600,29,(.69,.84,1),'艉部环境反光',93)
