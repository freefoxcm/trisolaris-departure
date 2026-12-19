from mechanics import *
def arm():
    k='01';L=3.26;H=3.01
    deck=node(k,'检修臂底座',r,(408.38,92.27,-94.52),basis(-Y,X,Z))
    q=Kit(k)
    q.box((0,0,-4.99),(2.33,2.01,.69),'g',.29)
    q.box((0,0,-4.62),(2.15,1.95,.24),'a',.26)
    for x in (-.81,.81):
        for y in (-.7,.7):q.bolt((x,y,-4.49),Z,.095)
    q.rod(-Z*4.58,-Z*.26,.56,'g',40)
    for z,h,m,rad in [(-4.5,.47,'t',.81),(-4.08,.16,'h',.74),(-3.83,1.7,'a',.606),(-2.1,.37,'n',.66),(-1.82,.83,'u',.68),(-1,.12,'s',.714),(-.88,.42,'g',.77)]:
        q.rod(Z*z,Z*(z+h),rad,m,40)
    for j in range(10):
        a=j*pi/5;u=X*cos(a)+Y*sin(a)
        q.rod(.585*u-3.96*Z,.585*u-2.04*Z,.061,'g')
        q.bolt(.678*u-Z*4.01,Z,.059)
    for sg in [-1,1]:
        q.box((0,.43*sg,-.345),(.83,.191,.97),'t')
        q.rod((0,.32*sg,0),(0,.528*sg,0),.428,'a',32)
    # Exposed high pressure hoses lead from the deck gland to the fixed shoulder manifold.
    for j in range(2):
        y=.16*j-.125
        wire(q,[(-.74,y,-4.54),(-.92,y,-4.27),(-.94,y,-3.84),(-.83,y,-2.08),(-.97,y,-1.24),(-.58,y,-.64)],.069,'o' if j else 'n')
    q.box((-.75,0,-2.85),(.51,.57,.134),'t')
    # Socket tray with a missing socket and painted witness marks.
    q.box((0,.78,-2.09),(1.18,.535,1.36),'g',.1)
    q.box((0,1.01,-2.08),(1.02,.114,1.17),'t',.08)
    for i in range(4):
        x=(i-1.5)*.215
        q.rod((x,1.043,-1.8),(x,1.095,-1.8),.091,'n',16)
        if i!=2:q.rod((x,1.07,-1.8),(x,1.18,-1.8),.079,'s',6)
    q.box((.104,1.075,-2.074),(.26,.033,.063),'u')
    q.box((0,1.084,-2.413),(.87,.06,.229),'n')
    q.rod((-.45,.61,-1.18),(-.45,1.12,-1.18),.106,'a')
    q.ring((-.45,1.1,-1.18),X,.118,.034,'c')
    finish(q,'液压座 · 回油管与空套筒位',deck)
    stamp(k,deck,'M 07',(0,1.12,-2.425),.175,'w',basis(-X,Z,Y))
    swing=node(k,'系留工具 · 旋转接头',deck,(-.45,1.1,-1.18))
    q=Kit(k)
    q.ring((0,.122,-.038),Z,.089,.023,'a')
    wire(q,[(0,.189,-.063),(.052,.253,-.21),(.075,.318,-.49),(.047,.311,-.68),(-.008,.342,-.86),(-.003,.32,-1.03)],.026,'o')
    q.ring((0,.323,-1.09),Y,.097,.026,'a')
    q.rod((0,.32,-1.178),(0,.32,-1.87),.064,'s')
    q.rod((0,.32,-1.225),(0,.32,-1.65),.09,'u',18)
    for i in range(6):q.ring((0,.32,-1.28-i*.06),Z,.088,.011,'n',24)
    q.ring((0,.32,-1.98),Y,.144,.049,'s')
    q.rod((0,.26,-1.98),(0,.52,-1.98),.107,'t',8)
    q.rod((0,.501,-1.98),(0,.53,-1.98),.078,'n',6)
    finish(q,'套筒棘轮 · 编织保险绳',swing)
    shoulder=node(k,'肩轴',deck)
    elbow=node(k,'肘轴',shoulder,(L,0,0))
    head=node(k,'随动腕',elbow,(H,0,0))
    for i,(ob,size) in enumerate([(shoulder,L),(elbow,H)]):
        q=Kit(k)
        # Offset clevises keep the two links on opposite sides of the elbow.
        mid=-.217 if not i else .217
        C=V((size/2,mid,0))
        q.box(C,(size-.12,.36,.465),'u' if not i else 'd',.133)
        q.box(C+Z*.24,(size-.99,.321,.122),'g',.058)
        q.box(C+Y*.188,(size-.827,.048,.331),'g',.055)
        q.box(C+Y*.221,(size-1.06,.033,.235),'u' if i else 'd',.041)
        for j in (0,1):
            p=X*size*j+Y*mid
            q.rod(p-Y*.21,p+Y*.21,.357,'t',36)
            q.rod(p-Y*.39,p+Y*.559,.292,'a',36)
            q.rod(p+Y*.55,p+Y*.604,.245,'g',36)
            q.ring(p+Y*.601,Y,.17,.024,'s')
            q.rod(p+Y*.596,p+Y*.637,.109,'c',8)
            for l in range(6):
                a=pi*l/3;q.bolt(p+Y*.603+V((cos(a)*.207,0,sin(a)*.207)),Y,.021)
        for x in [.54,size-.54]:
            q.box((x,mid,.059),(.136,.495,.621),'t',.038)
            q.bolt((x,mid+.25,.16),Y,.039)
        for j in range(2):
            y=mid-.09+.177*j
            wire(q,[(.24,y,.21),(.392,y,.351),(.646,y,.397),(size-.686,y,.397),(size-.378,y,.35),(size-.215,y,.183)],.051,'o' if j+i==2 else 'n')
        for x in [.76,size-.757]:
            q.box((x,mid,.39),(.097,.375,.124),'a')
        inset(q,.58,size-.58,19,mid+.24,.082)
        for x in [.698,.836,.974]:q.box((x,mid+.242,0),(.079,.019,.231),'n',.016,Matrix.Rotation(.25,3,'Y'))
        finish(q,['主臂 · 双管夹和转轴','前臂 · 探头支架'][i],ob)
        stamp(k,ob,['A  /  07','R  3'][i],(size*.585,mid+.243,0),.165,'n',basis(-X,Z,Y))
    led('scan','探头工作环',(.325,.774,1.),times([(1,3.7),(129,3.7),(146,.17),(159,0)]))
    led('park','归位销灯',(.18,1,.5),times([(1,0),(168,0),(174,4.6),(181,2.4)]))
    q=Kit(k)
    q.box((0,0,-.31),(.493,.71,.73),'t')
    q.rod(-Z*.34,-Z*.705,.402,'g',32)
    q.rod(-Z*.641,-Z*.849,.37,'d',32)
    q.rod(-Z*.827,-Z*.926,.314,'i',32)
    q.ring(-Z*.89,Z,.305,.049,'scan',40)
    q.ring(-Z*.795,Z,.372,.03,'c',32)
    q.box((0,.388,-.576),(.39,.116,.217),'n')
    q.box((0,.454,-.575),(.266,.027,.108),'park')
    finish(q,'光学检测头 · 冷光环',head)
    practical(k,'检视光斑',head,(0,0,-1.014),(.352,.731,1.),times([(1,122),(109,144),(127,122),(143,1),(149,0)]),.23)
    practical(k,'归位确认',head,(0,.535,-.58),(.19,1,.55),times([(1,0),(168,0),(174,7),(181,3.2)]))
    # Time in 24 fps deck frames. Absolute wrist inclination stays vertical through the lift.
    for t in range(0,194):
        f=1+(t-1)*rd.fps/24
        reach=5.88-4.02*between(t,116,163)-.19*between(t,162,172)
        lift=-.31+1.42*between(t,106,135)-1.66*between(t,154,174)
        flex=-math.acos((reach**2+lift**2-L**2-H**2)/(2*L*H))
        a=math.degrees(math.atan2(lift,reach)-math.atan2(H*sin(flex),L+H*cos(flex)))
        g=a+math.degrees(flex)
        for ob,deg in [(shoulder,-a),(elbow,a-g),(head,g)]:key(ob,'rotation_euler',f,(0,radians(deg),0))
        u=max(0,t-117)/24
        theta=.083*sin(t*.116)+.217*math.exp(-u*.74)*sin(5.9*u)
        key(swing,'rotation_euler',f,(.052*sin(t*.096),theta,-.11+.123*cos(.12*t)))
    s['B52 检修']='抬头、屈肘、腕部调平、归位确认'
    r['B52']='07 工位 · 探头归位'
