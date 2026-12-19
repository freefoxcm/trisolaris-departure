# Surface-oriented construction of access hatches, machinery, cooling and freight fittings.
from mathutils import Matrix
import random
def mount(dest,k,origin,u=(1,0,0),v=(0,0,1),n=(0,-1,0)):
    M=Matrix((u,tuple(-x for x in n),v)).transposed()
    off=Vector(origin);j=len(dest.v)
    dest.v.extend([tuple(M@Vector(p)+off) for p in k.v])
    dest.f.extend([tuple(j+i for i in f) for f in k.f]);dest.m.extend(k.m)
def hose(k,path,r,mat,n=24):
    n=max(n,22)
    pts=[Vector(p) for p in path]
    rings=[];prev=None
    for i,p in enumerate(pts):
        axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if prev is None:prev=axis.orthogonal().normalized()
        y=axis.cross(prev).normalized();x=y.cross(axis).normalized();prev=x
        rings.append([tuple(p+r*(x*cos(tau*j/n)+y*sin(tau*j/n))) for j in range(n)])
    k.loft(rings,mat)
def cable(k,pts,r,mat):
    out=[]
    for i in range(len(pts)-1):
        a,b,c,e=[Vector(pts[max(0,min(j,len(pts)-1))]) for j in (i-1,i,i+1,i+2)]
        for l in range(10):
            f=l/10
            out.append(tuple((2*b+(c-a)*f+(2*a-5*b+4*c-e)*f*f+(-a+3*b-3*c+e)*f**3)*.5))
    hose(k,out+[pts[-1]],r,mat)
def screw(k,x,z,t,r=.12):
    k.pin(x,z,t-.04,t+.042,r*1.57,void)
    k.pin(x,z,t+.014,t+.108,r,tin,6)
    k.pin(x,z,t+.103,t+.115,r*.46,coal,6)
def grab(k,x,z,t,L,mat):
    cable(k,[(x-L/2,-t,z),(x-L/2,-t-.24,z),(x-L*.38,-t-.35,z),(x+L*.38,-t-.35,z),(x+L/2,-t-.24,z),(x+L/2,-t,z)],.071,mat)
    for a in (-1,1):k.plate(x+a*L/2,z,t-.08,t+.1,.31,.45,gun,.07)
def plug(k,x,z,t,r,accent):
    k.pin(x,z,t-.24,t+.29,r,coal,36)
    for j,(q,m) in enumerate([(.92,tin),(.72,accent),(.53,void)]):
        k.band(t+.26+j*.08,t+.41+j*.08,r*(q-.16),r*q,m,.023,N=44,x=x,z=z)
    for j in range(6):
        a=j*tau/6;k.pin(x+r*.23*cos(a),z+r*.23*sin(a),t+.26,t+.46,r*.051,brass)
def markings(k,x,z,t,L,N,tilt=1):
    k.plate(x,z,t-.06,t+.024,L,.59,coal,.048,.012)
    for i in range(N):
        k.plate(x+((i+.5)/N-.5)*L,z,t+.02,t+.039,L/N*.45,.549,ochre,.02,.004,.49*tilt)
def manifold(k,x,z,r,t):
    k.pin(x,z,t-1.9,t+.28,r,gun,64)
    k.band(t+.22,t+.64,r*.69,r*.96,tin,.075,N=64,x=x,z=z)
    k.pin(x,z,t+.22,t+.36,r*.71,void,56)
    for i in range(12):
        a=i*tau/12;screw(k,x+cos(a)*r*.83,z+sin(a)*r*.83,t+.63,r*.042)
    plug(k,x,z,t+.36,r*.61,brass)
def coupler(num,side):
    k=Kit();P=k.plate
    P(0,0,-2.3,.25,14.78,7.75,coal,.95,.17)
    P(0,0,.14,.47,14.34,7.34,tin,.91,.1)
    P(0,0,.4,.63,13.85,6.91,gun,.78)
    manifold(k,side*2.12,0,3,.6)
    for a in [-1,1]:
        P(-side*3.85,1.57*a,.55,.81,4.23,2.63,void,.23)
        for j in range(4):
            P(-side*3.85,a*1.57+.52*(j-1.5),.76,1.09,3.82,.21,gun if j else tin,.06)
        P(5.87*side,1.96*a,.53,.85,1.03,1.88,coal,.16)
        P(5.87*side,1.96*a,.81,.96,.42,1.22,amber if a==1 else chalk)
        for i in [-1,1]:screw(k,i*6.26,2.99*a,.62)
    return k

def cargo(num,add,R):
    k=Kit()
    if num=='10':
        for side in (-1,1):
            x=14.5*side
            for end,y in [(1,21.58),(-1,-85.76)]:
                a=Kit();manifold(a,0,0,4.75,0)
                for j in [-1,1]:grab(a,0,3.61*j,.74,1.97,tin)
                mount(k,a,(x,y,29),n=(0,end,0))
            for j in (-1,1):
                a=j*.28
                X=x+side*12.63*cos(a);z=29+12.63*sin(a)
                for m,n in [(-62,-36),(-30,1)]:
                    k.pin(X,z,-n,-m,.208,brass if j==-1 else tin,16)
                    for Y in [m+.46,n-.41,(m+n)*.5]:
                        k.pin(X,z,-Y-.46,-Y+.46,.38,coal,16)
                        k.plate(X-side*.32,z,-Y-.35,-Y+.35,.81,1.12,gun)
            for y in (-55,-19):
                k.band(-y,-y+.6,12.35,12.62,gun,x=x,z=29,N=96)
                k.band(-y+.7,-y+1.06,12.35,12.59,brass,x=x,z=29,N=96)
            for y in (-67,-33,4):
                a=Kit();a.pin(0,0,-.33,.22,1.46,coal,32)
                a.pin(0,0,.16,.4,1.19,tin,16);a.pin(0,0,.29,.63,.69,gun,6)
                flankx=30.27*side
                mount(k,a,(flankx,y,29.1),u=(0,1,0),n=(side,0,0))
    if num=='18':
        for side in (-1,1):
            for end,y,z,h in [(-1,-79.1,33.4,20.81),(1,27.09,29.7,13.65)]:
                a=Kit();P=a.plate
                P(0,0,-1,.27,25.2,h,coal,.84)
                for j in [-1,1]:
                    X=j*6.13
                    P(X,0,.12,.56,11.92,h-.66,tin,.51)
                    P(X,0,.43,.76,11.31,h-1.32,gun if j==side else blue,.43)
                    for l in range(5):
                        P(X,(l-2)*(h-3.8)/5,.69,1.04,9.18,(h-4.53)/5,coal if l==1 else gun,.21)
                    for l in [-1,1]:
                        u=X+l*3.22
                        hose(a,[(u,-1.32,-h*.455),(u,-1.32,h*.455)],.155,tin,12)
                        for b0 in (-.42,.42,-.14,.14):
                            P(u,h*b0,.89,1.63,.63,.73,gun,.12)
                            screw(a,u,h*b0,1.62)
                        P(u-j*.96,-1.23,1.26,1.62,2.58,.39,ochre if l==1 else tin,.08)
                    markings(a,X,h*.5-1.41,1.09,5.01,7,j)
                    for l in (-1,1):
                        P(X+5.44*j,h*.34*l,.56,1.33,1.48,1.67,coal,.19)
                        P(X+5.51*j,h*.34*l,1.25,1.57,.68,1.38,tin,.08)
                mount(k,a,(side*15.4,y,z),n=(0,end,0))
            for y in [-72,-33,9]:
                for j in [-1,1]:
                    a=Kit();a.plate(0,0,-1,.46,3.4,3.5,gun,.39)
                    plug(a,0,0,.44,1.23,ochre)
                    mount(k,a,(side*15.4+8.28*j,y,45.59 if y<-40 else 49.94 if y<0 else 38.22),v=(0,1,0),n=(0,0,1))
    if num in ('09','19'):
        for j,y in enumerate([-65,-43,-21]):
            h=12.68-.017*y
            a=Kit();P=a.plate
            P(0,0,-1.8,.04,15.3,20.82,coal,.83,.16)
            P(0,0,-.06,.29,14.89,20.52,tin,.7)
            P(0,0,.23,.41,14.31,19.94,gun,.68)
            if j==(1 if num=='09' else 0):
                manifold(a,0,0,5.83,.39)
                for l in [-1,1]:markings(a,0,7.66*l,.44,10.17,14,l)
            else:
                for l in [-1,1]:
                    X=3.29*l
                    P(X,0,.31,.59,6.33,17.7,void,.43)
                    for i in range(13):
                        P(X,-7.54+i*1.26,.54,.92,5.91,.64,tin if i%7==0 else gun,.11)
                    P(X-l*1.67,0,.86,1.16,.34,17.44,tin,.08)
            for l in [-1,1]:
                for f in [-1,1]:screw(a,6.28*l,9.29*f,.4,.14)
            mount(k,a,(0,y,h),v=(0,1,-.017),n=(0,.017,1))
        for side in (-1,1):
            x=10.24*side
            for j in (-1,1):
                k.pin(x+.62*j,13.89,9,75,.39,brass if j==side else tin,18)
            for y in (-72,-57,-47,-24,-13):
                k.plate(x,13.28,-y-.76,-y+.76,3.44,2.41,gun,.32)
                k.plate(x,14.44,-y-.79,-y+.79,3.49,.29,tin,.055)
            for y in (-8,-76):
                k.plate(x,13.19,-y-2.13,-y+2.13,4.08,3.61,coal,.44)
                k.plate(x,14.89,-y-2.02,-y+2.02,3.41,.43,gun)
    if num=='19':
        for side in (-1,1):
            for j in range(3):
                a=Kit();a.plate(0,0,-1,.38,12.78,13.48,gun,.73)
                manifold(a,0,0,4.68,.27)
                for h in [-1,1]:markings(a,0,5.59*h,.43,8,10,h)
                mount(k,a,(side*22,-52+j*23,-33.57),v=(0,1,0),n=(0,0,-1))
    add(k.mesh('任务设备 / '+num),'货运设备 '+num,rad=1)

def detail(num,add,root,col,sx,sy,sz):
    R=random.Random(681+int(num))
    def top(k,p,x,y,z,slope=0):
        mount(k,p,(x,y,z),v=(0,1,slope),n=(0,-slope,1))
    def flank(k,p,side,x,y,z):
        mount(k,p,(x*side,y,z),u=(0,1,0),n=(side,0,0))
    # Dorsal access and two independently routed coolant headers.
    k=Kit();dy={'09':0,'10':-1.2,'18':1.2,'19':-.72}[num]
    top(k,service(num,R) if num=='09' else sealed(num),dy,-91.18,11.88,.159)
    for side in (-1,1):
        for j in range(2):
            gap=5.6+j*.98;X=side*gap+dy
            cable(k,[(X,-87.91,11.89),(X,-89.3,12.8),(X,-92,12.25),(X,-95,11.7),
                 (X+side*1.22,-97,10.1),(side*(12+j),-98.4,11.6),(side*(18+j),-99.88,13.7)],.26 if j==0 else .19,brass if side==1 and j==1 else tin)
            for y in (-90,-94):
                z=12.68+(y+90)*.17
                k.pin(X,z,-y-.21,-y+.23,.34,coal,14)
                k.plate(X,z-.69,-y-.28,-y+.28,.73,1.08,gun)
    add(k.mesh('检修平台 / '+num),'开启的液冷检修舱 · 系留扳手' if num=='09' else '液冷分配站',rad=1)
    if num=='09':
        lamp=b.data.lights.new('B46 · 检修灯 '+num,'POINT');lamp.energy=108;lamp.color=(1,.58,.24);lamp.shadow_soft_size=.55
        ob=b.data.objects.new('B46 / '+num+' · 检修工作灯',lamp);col.objects.link(ob);ob.parent=root
        ob.location=(dy*sx,-89.45*sy,13.91*sz)
    k=Kit()
    for side in (-1,1):
        # Split bow transfer sockets are seated on the individual sloping forward faces.
        a={'09':109.07,'10':108.55,'18':106.45,'19':108.35}[num]
        mount(k,coupler(num,side),(side*8.94,a,0),u=(1,0 if num=='09' else -.07*side,0),
          v=(0,0 if num=='09' else -.36,1),n=(0,1,0))
        hatch=Kit();P=hatch.plate
        P(0,0,-1.96,.16,8.35,14.13,coal,.98,.21)
        P(0,0,.06,.46,7.82,13.46,gun,.79,.13)
        P(0,.1,.38,.57,7.21,9.26,void,.48)
        P(0,.1,.53,.75,6.9,8.84,tin,.43)
        P(0,.1,.72,.84,6.31,8.33,gun,.37)
        for z in (-3.01,3.12):
            grab(hatch,-1.52,z,.8,1.52,tin)
            for x in (-2.87,2.87):screw(hatch,x,z,.85)
            P(3.39,z,.63,.96,.61,1.64,tin,.12)
        for j in range(4):
            P(1.42,-1.17+.82*j,.82,.93,1.79,.51,coal)
            P(1.42,-1.08+.82*j,.9,1.15,1.85,.21,gun,.045)
        markings(hatch,0,-5.52,.47,5.9,8,side)
        P(.1,5.67,.43,.65,3.84,.56,coal)
        P(.1,5.65,.63,.72,2.93,.24,amber)
        flank(k,hatch,side,43.34,60.3,0)
        # Forward shutters, hinge bars and low profile service ribs.
        for j,y in enumerate([76.8,89.66]):
            panel=Kit();P=panel.plate
            P(0,0,-1,.15,12.06,10.84,coal,.85)
            P(0,0,.12,.35,11.67,10.47,gun if j else blue,.73)
            for h in [-1,1]:
                P(h*5.15,0,.3,.51,.41,8.17,tin,.087)
                for t in [-4.33,4.33]:screw(panel,h*4.27,t,.35)
            if j==0:
                P(0,0,.32,.55,7.81,7.83,void,.54)
                for a in range(7):
                    P(0,-3.19+1.05*a,.48,.83,7.32,.55,gun if a!=2 else tin,.1)
            else:
                P(.01,0,.31,.5,8.29,7.92,tin,.54)
                P(.01,0,.45,.57,7.87,7.39,gun,.5)
                grab(panel,0,-2.61,.56,2.72,tin)
                P(0,2.5,.54,.59,4.19,.38,red)
            top(k,panel,side*7.4,y,[17.63,14.02][j],-.286)
    # Bridge roof inspection covers and a recessed optical instrument.
    z={'09':26.49,'10':26.76,'18':28.09,'19':26.85}[num]
    for side in (-1,1):
        p=Kit();p.plate(0,0,-1,.24,6.6,10.73,coal,.75)
        p.plate(0,0,.16,.44,6.18,10.39,tin,.57)
        p.plate(0,0,.39,.58,5.74,9.93,gun,.51)
        for j in (-1,1):
            for a in (-1,1):screw(p,a*2.34,j*4.25,.57)
        if side==1:
            for j in range(6):p.plate(0,j*1.26-3.4,.55,.76,3.98,.61,coal,.12)
        else:
            manifold(p,0,.12,2.54,.57)
            p.pin(0,.12,1.28,1.6,.67,glass,32)
        top(k,p,side*11.26,46.57,z)
    add(k.mesh('舰首总成 / '+num),'转运接口 · 舰桥与舷门',rad=1)
    k=Kit()
    for side in (-1,1):
        # Cargo latches span the seams of the twin longerons. Alternate deadbolts, stops and lube ports.
        for sign in (-1,1):
            z=sign*11.6
            line=Kit()
            line.plate(0,0,-.58,.07,49,.63,coal,.12)
            line.plate(0,0,.012,.24,48.92,.24,tin,.048)
            flank(k,line,side,49.55,6.78,z+sign*.94)
            for j,y in enumerate([-20.14,7.1,24.03]):
                latch=Kit();P=latch.plate
                P(0,0,-1.54,.39,4.66,3.62,coal,.45,.12)
                P(0,0,.3,.69,4.27,3.25,tin,.34)
                P(0,0,.64,.89,3.71,2.81,gun,.29)
                for a in [-1,1]:
                    for h in [-1,1]:screw(latch,a*1.48,h*.98,.88,.106)
                P(0,0,.8,1.23,1.8,3.07,ochre if (j+int(num)+sign+side)%4 else tin,.21)
                latch.pin(0,0,1.17,1.48,.68,coal,12)
                latch.pin(0,0,1.42,1.58,.45,tin,6)
                P(0,0,1.54,1.61,.58,.14,void,.03,.007,R.choice([.23,1.1,2.1]))
                flank(k,latch,side,49.33,y,z)
            for j in range(2):
                tray=Kit()
                tray.plate(0,0,-.51,.11,8.78,1.25,void,.18)
                tray.plate(0,.31,.05,.22,8.53,.31,tin,.08)
                if j==0:markings(tray,0,-.21,.14,7.78,11,sign*side)
                else:
                    for n in range(5):
                        tray.plate(-3.21+1.58*n,-.26,.1,.19,1.14,.23,amber if n==0 else gun,.055)
                flank(k,tray,side,49.64,[-10.85,15.7][j],z-.2*sign)
        # Prominent armoured pipe pair over the engine shoulder; no intersections with engine bore.
        for q in (-1,1):
            for j in (0,1):
                x=side*(26.1+j*1.01)
                cable(k,[(x,-96,q*13.45),(x,-97,q*15.74),(x,-99,q*16.13),(x,-103,q*15.7),
                         (x,-109,q*13.89),(x,-113.9,q*12.25),(x,-115.24,q*11.53)],.195 if j else .286,tin if j else brass)
            for y,z in [(-100,16.26),(-109,14.05)]:
                k.plate(side*26.64,q*(z-.47),-y-.42,-y+.42,2.62,1.87,gun,.21)
                k.plate(side*26.64,q*(z+.41),-y-.45,-y+.45,2.85,.21,tin,.058)
        # Service panels over the aft side shields.
        g=Kit();P=g.plate
        P(0,0,-1.7,.33,4.8,15.9,gun,.63,.14)
        P(0,0,.21,.57,4.29,15.45,coal,.47,.1)
        for i in range(3):
            z=(i-1)*4.79
            P(0,z,.49,.73,3.77,4.44,tin if i==2 else gun,.27)
            for h in (-1,1):
                for l in (-1,1):screw(g,1.48*h,z+1.67*l,.71,.092)
            if i==1:plug(g,0,z,.74,1.32,brass)
            else:
                for j in range(4):P(0,z+.7*(j-1.5),.71,.91,2.16,.34,coal,.072)
        mount(k,g,(side*44.95,-107.4,0),u=(side*.36,1,0),n=(side,0,0))
    add(k.mesh('装卸总成 / '+num),'双轨止挡 · 装卸锁 · 尾部管路',rad=1)
    cargo(num,add,R)
def sealed(num):
    k=Kit();P=k.plate
    P(0,0,-2.6,.22,10.35,7.44,coal,.87)
    P(0,0,.11,.47,9.94,7.02,tin,.74)
    P(0,0,.35,.57,9.41,6.58,gun,.56)
    for i in (-1,1):
        for j in (-1,1):screw(k,i*4.06,j*2.6,.57)
        grab(k,i*3.4,1.22,.57,1.3,tin)
    if num=='10':
        plug(k,0,0,.59,2.35,brass)
        k.band(.54,.85,2.52,2.77,red,N=64)
    elif num=='18':
        for i in (-1,1):P(0,1.5*i,.55,.87,4.64,1.8,coal)
        for i in range(6):P(-2+.8*i,0,.78,1.26,.34,4.61,tin,.088)
    else:
        P(0,0,.54,.88,4.36,5.27,pearl,.39)
        P(0,1.48,.83,.98,4.39,.88,red)
        grab(k,0,-1.49,.85,2.19,gun)
    return k
def service(num,R):
    k=Kit();P=k.plate
    P(0,0,-2.8,.14,9.9,7.9,gun,.69,.19)
    P(0,0,.03,.28,9.45,7.45,tin,.58,.08)
    P(0,0,.22,.35,9.07,7.07,void,.44)
    for z in [-2.91,2.91]:
        P(0,z,.3,.63,8.94,.95,gun,.14)
        for x in [-3.95,3.95,-1.46,1.46]:screw(k,x,z,.63,.095)
    markings(k,0,-2.91,.64,5.36,8)
    P(-1.96,0,.27,.65,4.32,4.58,coal,.27)
    for x in (-3.21,-1.98,-.75):
        plug(k,x,1.4,.63,.549,red if x==-1.98 else tin)
        P(x,-.82,.6,.83,.95,2.31,gun)
        for j in range(5):P(x,-1.61+.36*j,.81,.98,.72,.144,brass if j==3 else tin,.035)
    for x in (.93,1.71,2.49,3.27):
        hose(k,[(x,-.77,-2.61),(x,-.77,2.68)],.204,tin if x<2 else brass,14)
        for z in (-1.88,1.83):hose(k,[(x,-.77,z-.22),(x,-.77,z+.22)],.288,gun,12)
    for z in (-1.49,1.42):
        P(2.11,z,.5,1.13,3.41,.28,tin,.07)
        screw(k,2.04,z,1.13,.081)
    cable(k,[(-3.18,-.94,1.4),(-3.1,-1.7,1.52),(-2.23,-1.93,1.11),(-.34,-1.5,.47),(.8,-1.15,-.91),(1.73,-.84,-2.31)],.105,red)
    # The forward lid is hinged. The other two remain locked down.
    door=Kit();door.plate(0,-3.36,0,.205,8.91,6.72,gun,.38,.054)
    door.plate(0,-3.36,.16,.3,8.5,6.24,coal,.31)
    for x in [-3.26,0,3.26]:
        door.plate(x,-3.44,.25,.41,.26,5.67,tin,.052)
    # Inside handle is offset from the bare face by two through-bolted stand-offs.
    for X in (-1.2,1.2):
        door.plate(X,-5.98,-.46,.14,.46,.68,gun,.08)
        door.plate(X,-5.98,-.51,-.38,.37,.55,tin,.06)
    cable(door,[(-1.2,.46,-5.98),(-1.2,.69,-5.98),(-.99,.8,-5.98),(.99,.8,-5.98),(1.2,.69,-5.98),(1.2,.46,-5.98)],.078,ochre)
    for X in (-3.96,3.96):door.plate(X,-3,-.19,.18,.64,.89,gun,.1)
    for x in (-3,3):hose(k,[(x-.68,-.98,3.42),(x+.68,-.98,3.42)],.19,tin,16)
    a=R.uniform(1.16,1.48)
    mount(k,door,(0,-.99,3.42),v=(0,sin(a),cos(a)),n=(0,-cos(a),sin(a)))
    for x in (-3.96,3.96):
        P(x,-.7,.25,.94,.75,1.03,gun,.105)
        P(x,-.7,.85,1.13,.56,.68,tin,.09)
        start=Vector((x,-1.12,-.7));end=Vector((x,-.99-3*sin(a),3.42-3*cos(a)))
        for point in (start,end):
            hose(k,[point-Vector((.37,0,0)),point+Vector((.37,0,0))],.164,brass,28)
        hose(k,[start,end],.069,tin)
        hose(k,[start,start.lerp(end,.51)],.129,coal)
        for f in (.11,.43,.5):hose(k,[start.lerp(end,f-.016),start.lerp(end,f+.016)],.156,tin,24)
    for z in (-2.4,2.4):
        P(2.09,z,.56,1.15,3.56,.58,blue,.09)
        for x in (.85,3.34):screw(k,x,z,1.16,.079)
    # Warm inspection luminaire under the lip and a wrench clipped to a loose safety lanyard.
    P(0,2.59,.55,1.23,3.17,.45,coal)
    P(0,2.52,1.14,1.31,2.66,.21,amber,.06)
    P(0,2.51,1.29,1.39,2.73,.29,glass,.05)
    cable(k,[(3.86,-.71,-2.9),(3.76,-1.45,-3.16),(3.08,-1.71,-3.72),(2.93,-1.81,-3.42),(3.16,-1.7,-2.94),(2.36,-1.42,-2.61),(1.66,-1.16,-2.11)],.022,ochre)
    hose(k,[(1.66,-1.16,-2.11),(1.27,-1.2,-1.47)],.051,tin,12)
    hose(k,[(1.66,-1.16,-2.11),(1.52,-1.17,-1.87)],.079,coal,12)
    k.band(1.12,1.28,.089,.15,tin,.016,x=1.27,z=-1.47,N=20)
    return k
