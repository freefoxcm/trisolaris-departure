from pathlib import Path
import sys,json
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
from metal import *
from shoot import s,rig,stills,track
assert Path(b.data.filepath).name=='Mothership-01-B39.blend'
root=s.objects['Mothership'];args=sys.argv[sys.argv.index('--')+1:]
profile=np.load(d/'profiles.npz')
manifest={}
steel=alloy('喷砂装甲',(.232,.262,.291),.62,.42)
ash=alloy('耐磨蒙皮',(.181,.19,.197),.57,.48)
ivory=alloy('陶瓷白漆',(.43,.46,.472),.39,.43)
nav=alloy('冷色引导',(.46,.81,1),.25,.26,5.8)
warm=alloy('舱内工作灯',(1,.692,.419),.15,.3,4.5)
nickel=alloy('擦亮的镍基底层',(.59,.547,.462),.87,.297)
etched=alloy('粗磨碳痕',(.035,.03,.024),.48,.67)
primer=alloy('旧底漆',(.212,.11,.055),.41,.59)
warn=alloy('红色侧标',(1,.045,.009),.2,.25,4.8)
jade=alloy('绿色侧标',(.051,1,.59),.2,.21,4.9)
rubber=alloy('编织胶管',(.032,.031,.035),.14,.61)
def emit(k,name,warp=None):
    if warp:
        k.v=[warp(x,z,-y) for x,y,z in k.v]
    # Retain world coordinates in the parent frame and localise shader detail.
    mn=np.min(k.v,axis=0);mx=np.max(k.v,axis=0)
    origin=np.round((mn+mx)*.5,2)
    k.v=(np.array(k.v)-origin).tolist()
    mesh=k.mesh(label+' · '+name)
    ob=b.data.objects.new(mesh.name,mesh);group.objects.link(ob);ob.parent=root;ob.location=origin
    manifest[ob.name]=[group.name,mesh.name,list(origin),len(mesh.polygons)]
    return ob
def lamp(tag,xyz,energy,color,size):
    name='B47 · '+label+' · '+tag
    a=b.data.lights.new(name,'POINT');a.energy=energy;a.color=color;a.shadow_soft_size=size
    o=b.data.objects.new(name,a);group.objects.link(o);o.parent=root;o.location=xyz
    manifest[o.name]=[group.name,a.name,list(xyz),-1]
def channel(k,x0,x1,z,h,t,T,mat,ch=.09,step=2.25):
    # Rounded transverse section swept along the sheer. Cross-sections are sampled in metres.
    c=min(ch,h*.29,(T-t)*.36,(x1-x0)*.19);rings=[]
    for x,g in [(x0,c*.6)]+[(a,0) for a in np.linspace(x0+c,x1-c,max(2,int((x1-x0)/step)+1))]+[(x1,c*.6)]:
        a=z-h/2+g;b=z+h/2-g;e=c-.56*g
        rings.append([(x,-y,w) for y,w in [(t+g,a+e),(t+g+e,a),(T-g-e,a),(T-g,a+e),(T-g,b-e),(T-g-e,b),(t+g+e,b),(t+g,b-e)]])
    k.loft(rings,mat)
def scar(k,x,z,L,h,T,slope=0,mat=nickel):
    # Tapered, chipped wear ribbon with exposed primer around the polished contact line.
    shape=[]
    for i in range(12):
        f=i/11;w=h*(.09+.91*sin(pi*f)**.65)*rng.uniform(.44,1.18)
        shape.append((x+L*f,z+f*slope+h*rng.uniform(-.23,.23),w))
    for m,r,u in [(etched,1.33,.011),(mat,.72,.021)]:
        rings=[]
        for q,v,w in shape:
            rings.append([(q,-T+.035,v-w*r),(q,-T-u,v-w*r*.9),(q,-T-u,v+w*r*.8),(q,-T+.035,v+w*r)])
        k.loft(rings,m)
def wear(k,x,z,L,H,T,n=10):
    for i in range(n):
        l=L*rng.uniform(.053,.86);q=x+rng.uniform(0,L-l)
        scar(k,q,z+H*rng.uniform(-.39,.39),l,rng.uniform(.019,.112),T,rng.uniform(-.12,.12),rng.choice([tin,nickel,nickel,primer]))
def latch(k,x,z,t,W=2.7):
    k.plate(x,z,t-.17,t+.18,W,1.26,void,.18)
    k.plate(x,z,t+.09,t+.34,W-.31,.97,tin,.145)
    k.plate(x,z,t+.29,t+.405,W-1.18,.57,coal,.083)
    for f in [-1,1]:screw(k,x+f*(W*.5-.48),z,t+.33,.101)
def slit(k,x,z,w,t,mt):
    k.plate(x,z,t-.31,t+.24,w,1.16,void,.22)
    k.plate(x,z,t+.11,t+.30,w-.42,.74,gun,.13)
    k.plate(x,z,t+.24,t+.368,w-.82,.41,mt,.091)
    k.plate(x,z+.55,t+.18,t+.6,w+.11,.19,tin,.066)
def form(level,outer=True):
    arr=profile[('outer' if outer else 'inner')+str(level)].copy()
    x0=arr[0,0]
    def F(t):
        f=max(0,min(len(arr)-1.001,t-x0));i=int(f);w=f-i
        return ((1-w)*arr[i]+w*arr[i+1])[1:]
    return F
def rim():
    f=form(j);k=Kit()
    def surface(t,z,h):
        X,Z,H=f(t)
        return (side*(X+h),y0+t,Z+z*min(1.84,max(.95,H/5.16)))
    P=k.plate
    # The red recognition blocks and main ceramic belt remain visible between rub rails.
    for sign in [-1,1]:
        for a,e in [(-313.4,-204.6),(-198.1,-27)]:
            channel(k,a,e,sign*4.12,1.14,-2.8,.32,coal,.15)
            channel(k,a+.24,e-.34,sign*4.12,.52,.18,.69,tin if sign==1 else gun)
        for i,(a,e) in enumerate([(-312,-289),(-288.8,-268),(-266.9,-245),(-244.7,-229.2),(-228.9,-205),(-197.6,-178),(-177.4,-145),(-144.6,-113),(-112.6,-90),(-89.4,-59),(-58.61,-28)]):
            if (i+j+sign+side)%5==2:continue
            channel(k,a,e,sign*3.17,.94,-1.22,.47,red if i==2 else steel if i%4 else ivory)
            if side==1 and i in (0,1,2,6,8):wear(k,a+1,sign*3.16,e-a-2,.66,.47,6)
            for x in (a+.91,e-.9):screw(k,x,sign*3.12,.46,.133)
    for a,e in [(-313,-268),(-229,-204),(-198,-32)]:
        channel(k,a,e,0,2.63,-2.43,.26,coal,.14)
        for z in [-1.17,1.17]:channel(k,a,e,z,.2,.22,.48,tin,.04)
    for i,(a,e) in enumerate([(-313,-295),(-295,-268),(-229,-204),(-198,-179),(-179,-162),(-162,-133),(-133,-115),(-115,-94),(-94,-69),(-69,-52),(-52,-32)]):
        x=(a+e)/2
        if i in (0,3,6,9):
            for q in np.arange(a+2.6,e-1.8,3.66):
                P(q,0,.1,.53,3.19,1.95,gun,.17)
                if rng.random()>.25:slit(k,q,0,2.62,.49,rng.choice([warm,nav,warm]))
                else:P(q,0,.51,.61,2.1,.83,void,.1)
        elif i in (2,5,8):
            for z,mat in [(-.46,brass),(.42,gun)]:
                hose(k,[(v,-.56,z) for v in np.linspace(a+.12,e-.12,12)],.219,mat)
            for q in np.arange(a+.92,e-.5,6.28):P(q,0,.12,.93,.74,2.04,tin,.1)
        else:
            channel(k,a+.27,e-.27,0,1.79,.1,.56,steel if i%2 else ash,.13)
            for u in (-1,1):latch(k,x+u*(e-a)*.268,0,.55)
            if side>0:wear(k,a+.7,.32,e-a-1.4,.67,.57,6)
        P(a+.12,0,-.32,.89,.62,2.79,gun,.086)
    for t in [-311.6,-289,-267,-228,-207,-195,-175,-144,-113,-89,-58,-33]:
        P(t,0,-1.51,1.13,1.82,9.53,gun,.31,.13)
        P(t,0,1,1.32,1.32,7.87,tin,.19)
        P(t,0,1.27,1.49,.94,4.92,coal,.14)
        for z in (-3.28,3.28):screw(k,t,z,1.3,.209)
    for t in [-257,-237]:
        P(t,0,-1.82,.36,4.11,1.91,coal,.23)
        slit(k,t,0,3.14,.33,jade if side==1 else warn)
    if side==1:
        # A scuffed starboard rub plate, with a narrow replacement shoe at its aft end.
        channel(k,-264.9,-244.3,0,5.42,-.32,.145,red,.13,1.05)
        wear(k,-264.1,-1.68,18.64,1.35,.148,23)
        wear(k,-252.27,1.74,6.84,1.14,.148,11)
        channel(k,-263.56,-262.32,0,4.82,.07,.32,tin,.072)
        for v in [-1.73,1.73]:screw(k,-262.89,v,.31,.151)
    emit(k,'外弧 · 防撞轨与灯槽',surface)
    # Narrow recess on the inner blade where the deck forks.
    k=Kit();f=form(j,False)
    for z in (-2.31,2.31):
        channel(k,-174,-32,z,1.39,-1.91,.4,gun,.11)
        channel(k,-173,-33,z,.42,.29,.68,steel)
    channel(k,-174,-31,0,3,-2.11,.28,coal)
    for i in range(10):
        x=-165+13.54*i
        if (i+side+j)%3==1:
            slit(k,x,0,5.14,.23,nav)
        else:
            channel(k,x-5.64,x+5.64,0,1.87,.11,.55,steel if i!=3 else red)
            for u in (-1,1):screw(k,x+u*4.63,0,.54,.162)
        k.plate(x-6.4,0,-.74,.82,1.31,6.34,tin,.12)
    emit(k,'内弧 · 压条与夜航灯',surface)
def stern():
    k=Kit();P=k.plate
    end=375 if j==1 else 408
    def warp(x,z,t):
        u=x-(0 if j==1 else 33)
        return (side*x,y0-316-t,j*(89.55+.0857*(u-250))+(0 if j==1 else -11)+z)
    lo=end-118
    channel(k,lo,end,0,8.77,-2.41,.29,coal,.34)
    for sign in [-1,1]:
        channel(k,lo,end,sign*4.27,.88,-2.18,.87,gun,.14)
        channel(k,lo+.62,end-.26,sign*4.39,.26,.69,1.07,tin)
        for a,e in [(lo+.75,lo+29),(lo+29.48,lo+78),(lo+78.55,end-.76)]:
            channel(k,a,e,sign*3.27,.99,.14,.78,ivory if e<end-1 else steel,.11)
            for x in np.arange(a+1,e-.8,7.9):screw(k,x,sign*3.22,.74,.111)
            if side>0:wear(k,a+.3,sign*3.41,e-a-.6,.46,.78,12)
    # An open trench carries the coolant bypass beneath removable shields.
    for z,mt,r in [(-1.23,brass,.39),(.01,gun,.49),(1.33,tin,.36)]:
        hose(k,[(lo+.21,-.85,z),(end-1,-.85,z)],r,mt)
        for x in [lo+4,lo+8,lo+32,lo+56,lo+81,lo+85,lo+101,lo+114]:
            hose(k,[(x-.41,-.85,z),(x+.41,-.85,z)],r*1.38,coal)
    cuts=([0,15,39,53,76,93,108,118] if j>0 else [0,18,36,50,72,95,107,118])
    for i,(a,e) in enumerate(zip(cuts,cuts[1:])):
        x=lo+(a+e)*.5;w=e-a
        P(lo+a+.5,0,.11,1.91,1.2,6.43,tin,.17)
        P(lo+a+.5,0,1.77,2.24,.78,4.02,gun)
        if i in (0,4):
            for r in [-1,1]:latch(k,x+r*3.8,0,1.05)
            P(x,0,.24,1.59,2.23,4.81,gun,.21)
        if i in (1,3,6):
            P(x,0,.29,1.82,w-2.29,5.52,gun,.48)
            P(x,0,1.71,2.13,w-2.83,4.91,steel if i!=6 else red,.29)
            if (i==3 if j>0 else i==1):
                for v in range(-4,5):
                    pitch=(w-5.45)/9
                    P(x+v*pitch,.04,2.04,2.29,pitch*.73,3.71,void,.17)
                    P(x+v*pitch+.19,.12,2.22,2.69,.49,3.3,gun,.1,.045,-.13*j)
            elif i!=6:
                P(x,0,2,2.37,w-5.1,3.85,coal,.33)
                for v in range(5):
                    q=x+(v-2)*3.42
                    slit(k,q,.58,3.03,2.36,nav if v in [0,4] else warm if v%2 else gun)
                    P(q,-.83,2.32,2.6,2.77,.69,tin,.08)
            else:
                slit(k,x,.51,4.93,2.11,jade if side>0 else warn)
                markings(k,x,-1.14,2.16,5.19,7,side)
        if i in (2,5):
            P(x,0,.22,1.92,7.4,5.76,gun,.67,.27)
            manifold(k,x,0,2.54,1.85)
            for a0 in [-1,1]:P(x+a0*3.23,0,1.83,2.3,.57,3.86,ochre if i==5 else tin)
    emit(k,'尾端 · 快接法兰与冷却横梁',warp)
    # Inboard tail changes height and chord at the junction with the fairing.
    k=Kit();P=k.plate
    a,e=(185,243) if j>0 else (169,271)
    def fascia(x,z,t):
        return (side*x,(46.3+.011*(x-180) if j>0 else -5.1+.014*(x-180))-t,(82.82+.13*(x-190) if j>0 else -93.6-.107*(x-170))+z)
    channel(k,a,e,0,4.76,-2,1.26,gun,.23)
    channel(k,a+.2,e-.2,0,3.34,1.18,1.52,void)
    for v in np.linspace(a+4,e-4,7 if j>0 else 12):
        P(v,0,1.34,1.72,6.98,2.88,steel if rng.random()>.23 else ash,.26)
        if rng.random()<.39:slit(k,v,0,4.1,1.72,warm)
        else:latch(k,v,0,1.69,3.5)
    emit(k,'内段 · 支梁封头',fascia)

from mathutils.bvhtree import BVHTree
def deckfield(n):
    # Sample both skins independently to keep the inner and outer service ways distinct.
    f=form(j);trees=[]
    for nm in ['弧翼 · 整体肩缘 ','弧翼 · 连续曲边 ']:
        obj=s.objects[('右舷' if side==1 else '左舷')+'  /  '+nm+str(j)]
        trees.append((BVHTree.FromObject(obj,b.context.evaluated_depsgraph_get()),obj.matrix_world.inverted(),obj.matrix_world.copy()))
    t0=-314;tab=np.zeros((286,44));xs=[]
    for l in range(len(tab)):
        t=l+t0;X,Z,H=f(t);xs.append(X)
        for i in range(44):
            w=i*2+2
            p=Vector((side*(X-w),y0+t,n*260))
            hits=[]
            for tr,I,M in trees:
                v=tr.ray_cast(I@p,I.to_3x3()@Vector((0,0,-n)))[0]
                if v is not None:hits.append((M@v).z*n)
            tab[l,i]=n*max(hits) if hits else (tab[l,i-1] if i>0 else Z+n*H)
    # Remove isolated screw and edge discontinuities, retaining the change in beam height.
    copy=tab.copy();tab[1:-1]=.25*copy[:-2]+.5*copy[1:-1]+.25*copy[2:]
    def warp(t,w,h):
        a=max(.001,min(284.99,t-t0));i=int(a);u=a-i
        a=max(.001,min(42.99,(w-2)*.5));m=int(a);v=a-m
        z=(1-u)*(tab[i,m]*(1-v)+tab[i,m+1]*v)+u*(tab[i+1,m]*(1-v)+tab[i+1,m+1]*v)
        return (side*(xs[i]*(1-u)+xs[i+1]*u-w),y0+t,z+n*h)
    return warp
def grille(k,x,y,W,H,T,count):
    P=k.plate
    P(x,y,T-1.63,T+.17,W,H,coal,.79,.13)
    P(x,y,T+.06,T+.49,W-.71,H-.71,steel,.59,.12)
    P(x,y,T+.33,T+.58,W-1.35,H-1.35,void,.43)
    for k0 in range(count):
        a=x+(k0-(count-1)/2)*(W-2.72)/count
        w=.49*(W-2.72)/count
        P(a,y,T+.49,T+1.09,w,H-2.14,gun if rng.random()>.15 else blue,.12,.066)
        P(a+w*.29,y,T+1,T+1.18,w*.31,H-2.53,tin,.052)
    for v in [-1,1]:
        P(x,y+v*(H/2-1),T+.41,T+1.23,W-1.45,.38,gun,.078)
        for sign in [-1,1]:screw(k,x+sign*(W/2-1.36),y+v*(H/2-.96),T+1.23,.136)
def panel(k,x,y,w,h,t,mt,kind):
    P=k.plate
    P(x,y,t-1.51,t+.14,w,h,coal,.89,.16)
    P(x,y,t+.07,t+.37,w-.48,h-.48,mt,.81,.104)
    for u in [-1,1]:
        for v in [-1,1]:
            screw(k,x+u*(w/2-1.18),y+v*(h/2-1.24),t+.353,.131)
    if kind==1:
        latch(k,x,y-h*.3,t+.36,3.82)
        for v in [-1,1]:P(x+v*w*.36,y,t+.29,t+.49,.37,h*.66,gun)
    elif kind==2:
        P(x,y,t+.3,t+.53,w*.63,h*.5,void,.45)
        for q in [-1,0,1]:P(x,y+q*h*.14,t+.48,t+.81,w*.56,h*.073,steel,.16)
    else:grab(k,x,y+h*.23,t+.36,2.63,tin)
def carousel(k,x,y,R,t):
    # Recessed docking capture ring. Stationary jaws surround a slotted rotary shoe.
    k.pin(x,y,t-2.61,t+.41,R,void,96)
    B=k.band
    for a,c,u,v,mt in [(.31,.71,.92,1,tin),(.37,.89,.69,.91,gun),(.3,.83,.16,.65,steel),
                      (.68,.99,.59,.64,brass),(.41,.89,.65,.68,coal),(.5,1.08,.05,.27,coal)]:
        B(t+a,t+c,R*u,R*v,mt,.068,N=112,x=x,z=y)
    for i in range(12):
        a=tau*i/12
        B(t+.84,t+1.21,R*.72,R*.89,ash if i%3 else ivory,.083,start=a+.023,end=a+tau/12-.023,N=7,x=x,z=y)
        for f in (.11,.39):screw(k,x+R*.801*cos(a+f),y+R*.801*sin(a+f),t+1.21,.127)
        if i%3==0:
            B(t+1.14,t+1.83,R*.55,R*.97,gun,.16,start=a+.069,end=a+.456,N=8,x=x,z=y)
            B(t+1.7,t+1.97,R*.66,R*.76,ochre,.061,start=a+.082,end=a+.43,N=8,x=x,z=y)
    k.pin(x,y,t+.77,t+1.17,R*.24,gun,24)
    plug(k,x,y,t+1.14,R*.18,brass)
    for i in range(4):
        a=i*pi*.5+.18
        B(t+.65,t+.86,R*1.06,R*1.088,ivory,.036,start=a,end=a+1.18,N=20,x=x,z=y)
        B(t-1.4,t+.68,R*1.02,R*1.12,gun,.075,start=a-.03,end=a+1.21,N=20,x=x,z=y)
def platform(n):
    k=Kit();P=k.plate;top=(n==1);warp=deckfield(n)
    # Longitudinal plates break at expansion joints. Follow each section instead of chord shortcuts.
    limit=-204 if j>0 and n==1 and side>0 else -34
    for a,e in [(-312,-201),(-196,limit)]:
        if e<=a:continue
        for w in [4.7,11.4]:
            channel(k,a,e,w,2.05,-1.07,.29,coal,.15)
            channel(k,a+.33,e-.33,w,.96,.17,.57,steel,.11)
            channel(k,a+.46,e-.46,w,.36,.54,.68,tin,.036)
        channel(k,a,e,8.01,4.81,-1.12,.09,gun)
        for m,x in enumerate(np.arange(a+1,e-2,6.4)):
            channel(k,x,min(x+5.83,e-.32),8,4.18,.03,.24,ash if m%5 else steel,.105)
            if m%4==1:
                P(x+1.31,8,.2,.49,1.19,3.83,coal)
                P(x+1.31,8,.43,.59,.56,2.58,nav if top else amber)
        for x in np.arange(a+5,e-4,22):
            for w in (4.7,11.4):
                P(x,w,.15,.82,3.91,1.82,gun,.21)
                for v in [-1,1]:screw(k,x+v*1.36,w,.8,.144)
        if side==1:
            for _ in range(8):
                x=rng.uniform(a+.5,e-11.9)
                wear(k,x,rng.choice([4.7,11.4]),10.7,.22,.68,3)
    # Replaceable edge tiles follow the tighter transition into the spindle.
    if limit>-100:
        for v in (19,33):
            nodes=[-195,-176,-150,-128,-105,-81,-60,-41]
            for i,(x,e) in enumerate(zip(nodes,nodes[1:])):
                w=11.6 if v==19 else 15.1
                channel(k,x,e-.41,v,w,-1.9,.41,coal,.22)
                channel(k,x+.36,e-.82,v,w-.71,.34,.68,rng.choice([gun,ash,steel,ash]),.13)
                for u in [-1,1]:
                    for a in [x+1.27,e-1.78]:screw(k,a,v+u*(w*.5-1.2),.66,.124)
                if i in (0,3,5):
                    for q in range(4):
                        channel(k,x+2.36,e-2.76,v+(q-1.5)*1.37,.84,.61,.89,coal,.093)
                elif side==1:wear(k,x+2,v,e-x-4,w*.55,.68,7)
        for a in (-187,-146,-103,-61):slit(k,a,13.64,4.82,.71,amber)
    # The low face has cooling cassettes and a tool recess. The high face carries the transfer path.
    if n==-j:
        w=57 if j<0 else 55
        for a in [-290,-256,-221]:
            if a==-256 and j==-1:
                carousel(k,a,43,13.28,.5)
            else:
                grille(k,a,35,27,26,.12,12 if j<0 else 9)
            if j==-1:
                panel(k,a,68,29,15,.24,gun if a!=-221 else steel,1)
        for v in [16.5,18.4]:
            channel(k,-310,-203,v,1.67,-.86,.28,coal)
            hose(k,[(x,-.54,v) for x in np.linspace(-309,-204,49)],.47,brass if v==18.4 else tin)
            for x in range(-307,-202,12):
                P(x,v,.02,1.24,1.47,1.66,gun,.16)
                screw(k,x,v,1.22,.153)
            for x in (-309,-204):P(x,v,-.46,1.31,1.97,1.78,steel,.24)
        if j<0:
            channel(k,-309,-201,57.45,2.91,-1,.17,gun)
            channel(k,-309,-201,57.45,.86,.155,.22,ochre,.03)
            for x in [-299,-211]:markings(k,x,57.34,.24,11.3,14)
    else:
        for z,w in [(17,7.65),(26.1,9.8)]:
            for a,e in [(-312,-289),(-288.7,-263),(-262.7,-231),(-230.6,-203)]:
                channel(k,a,e,z,w,-1.13,.22,coal,.13)
                channel(k,a+.27,e-.27,z,w-.44,.14,.41,rng.choice([ash,gun,steel]),.11)
                if side==1:wear(k,a+1,z,e-a-2,w*.72,.418,12)
                if z==17:
                    for p in [a+2.35,e-2.35]:k.pin(p,z,.36,.62,.93,void,24);k.pin(p,z,.53,.68,.63,tin,8)
                else:channel(k,a+.74,e-.74,z,1.08,.37,.46,red if e==-263 else ivory,.032)
    if n==-j:
        for m,(a,e) in enumerate([(-192,-164),(-163.6,-142),(-141.6,-112),(-111.6,-90),(-89.6,-61)]):
            channel(k,a,e,54,24,-2.24,.26,coal,.18)
            channel(k,a+.34,e-.37,54,23.34,.17,.5,ash if m!=2 else gun,.137)
            for v in (44.73,63.3):
                channel(k,a+1.5,e-1.5,v,1.16,.42,.72,steel,.1)
                for x in (a+2.35,e-2.35):screw(k,x,v,.73,.164)
            if m in (1,3):
                for v in range(6):
                    channel(k,a+3,e-3,48.1+v*2.35,1.37,.46,.77,void)
                    channel(k,a+3.45,e-3.45,48.43+v*2.35,.46,.74,1.12,tin)
            else:
                for x in (a+4.17,e-4.17):latch(k,x,54,.51,4.72)
                if side==1:wear(k,a+3,57,e-a-6,3,.505,9)
    emit(k,'上表面 · 分区与作业轨' if top else '背面 · 冷却与封板',warp)

def transfer():
    # A rolled steel transfer bed follows the shallow compound slope of the original spar.
    k=Kit();P=k.plate
    def curve(x,y,h):
        if j==1:
            return (side*x,y,102.72+.119*(x-300)+.0068*(y-82)+h)
        return (side*x,y,-109.74-.087*(x-284)-.017*(y-27)-h)
    x0=264 if j>0 else 252
    a=52 if j>0 else -1
    y=a+31
    P(x0,y,-6.32,.33,125.64,59.64,coal,3.2,.31)
    if j>0:
        for v in (-1,1):
            P(x0,y+v*29.43,-2.11,-.87,118.3,1.72,gun,.29)
            for x in range(-53,58,14):
                P(x0+x,y+v*29.56,-2.51,-.12,2.9,1.81,tin,.16)
    P(x0,y,-.25,.64,124.64,58.73,steel,2.88,.21)
    for i,x in enumerate([x0-42,x0,x0+42]):
        for v in [-1,1]:
            w=40.97
            P(x,y+v*14.31,.48,.9,w,28.19,ash if (i+v+side)%3 else gun,1.28,.17)
            for sign in [-1,1]:
                latch(k,x+sign*(w/2-3.7),y+v*25,.87,3.98)
    if j>0:
        X=x0+(7 if side==1 else -9)
        carousel(k,X,y,18.7,.92)
        for x in [x0-55 if side>0 else x0+55,x0+43 if side>0 else x0-43]:
            for q in [-1,1]:
                P(x+q*3.82,y,.81,1.19,1.66,55.26,coal,.18)
                P(x+q*3.82,y,1.11,1.46,.61,54.72,tin,.1)
            for z in np.arange(y-23,y+26,7):
                P(x,z,.88,1.13,4.36,5.43,gun,.34)
                for g in [-1,1]:screw(k,x+g*1.3,z,1.11,.16)
            for z in (y-19,y+17):
                P(x,z,1.06,1.85,9.61,3.11,gun,.24)
                markings(k,x,z,1.88,8.47,11)
        x=x0-29*side
        for u in (-1,1):
            panel(k,x,y+u*12.64,20,21.69,.99,steel,2 if u==1 else 1)
        for sign in [-1,1]:
            P(X,y+sign*23,.82,1.12,36.1,1.81,coal)
            P(X,y+sign*23,1.06,1.23,35.42,.89,ivory)
        if side>0:
            for x in (x0-17,x0+9,x0+31):
                wear(k,x,y-26,14,3,.91,9)
    else:
        for i,x in enumerate([x0-41,x0,x0+41]):
            grille(k,x,y,33,34,.94,14 if i!=1 else 11)
            for v in (-1,1):
                for f in [-1,1]:P(x+f*8,y+v*20.57,.87,1.41,13.46,2.16,coal,.28)
                slit(k,x,y+v*20.57,7.86,1.06,warm if i==0 else nav)
    emit(k,'转运盘与双导轨' if j>0 else '背部 · 三列换热芯',curve)
def hinge():
    # Refit only the outer race, leaving the existing three central locking bars exposed.
    k=Kit();B=k.band
    for i in range(14):
        a=tau*i/14;q=a+tau/14
        if 1.5*pi-.59<a<1.5*pi+.69:continue
        B(-8.4,.61,17.56,21.56,coal,.31,start=a+.01,end=q-.01,N=6)
        B(.44,1.04,17.91,21.28,tin if i%4==0 else gun,.18,start=a+.019,end=q-.019,N=6)
        for f in (.094,.35):screw(k,19.63*cos(a+f),19.63*sin(a+f),1.05,.34)
        if i%3==0:B(.99,1.22,18.72,20.26,ochre if i==0 else steel,.066,start=a+.174,end=q-.174,N=3)
    emit(k,'翼根 · 轴承护瓦',lambda u,v,w: (side*(359.41+w),y0+u,(31 if j>0 else -42)+v*j))
def work():
    k=Kit();P=k.plate
    # Inspection recess with a hinged cover, braided hoses, a reel and braced pressure lines.
    X=-217 if j<0 else -239
    Z=24.9 if j<0 else 21.5
    def local(x,z,h):
        return w(X+x,Z+z,h)
    w=deckfield(1)
    P(0,0,-1,1.71,12.68,11.12,coal,.81,.21)
    P(0,0,1.6,1.98,12.35,10.64,tin,.63,.13)
    P(0,0,1.93,2.08,11.82,10.14,void,.48)
    for z in [-4.61,4.61]:
        P(0,z,2,2.56,11.94,.71,gun,.19)
        for x in (-5.08,5.08):screw(k,x,z,2.54,.176)
    for x in (-5.48,5.48):
        P(x,0,2,2.64,.67,9.64,gun,.18)
        for z in (-3,0,3):screw(k,x,z,2.63,.126)
    if j==1 and side>0:
        # Upper station carries a tow cleat and a stowed harness instead of a second open hatch.
        P(0,0,2,2.39,10.11,8.69,ash,.63)
        for x in (-2.83,2.83):
            k.pin(x,0,2.31,2.82,1.92,coal,40)
            k.pin(x,0,2.73,4.41,1.2,gun,40)
            k.pin(x,0,4.23,4.69,1.65,tin,40)
            k.pin(x,0,4.58,4.8,1.16,coal,40)
            k.pin(x,0,4.74,4.87,.69,ochre,32)
        for t in (2.98,3.41,3.84):
            pts=[(x,-t,z) for x,z in [(2.83+1.41*cos(v),1.41*sin(v)) for v in np.linspace(-pi/2,pi/2,18)]+[(-2.83+1.41*cos(v),1.41*sin(v)) for v in np.linspace(pi/2,pi*1.5,18)]]
            hose(k,pts+[pts[0]],.183,rubber)
        markings(k,0,-3.26,2.42,8.48,10)
        grab(k,0,3.23,2.36,2.11,steel)
    elif side<0:
        P(0,0,2.05,2.62,10.05,8.31,steel,.57)
        latch(k,0,-2.66,2.61,5.7)
        for x in (-3.9,3.9):grab(k,x,1.49,2.6,1.36,tin)
    else:
        P(-2.65,0,2,2.32,4.62,8.35,gun,.47)
        for x in [-3.71,-1.59]:
            plug(k,x,2.98,2.31,.91,brass)
            P(x,-1.08,2.28,2.61,1.83,4.91,coal,.21)
            for c in range(6):
                P(x,-2.98+c*.78,2.55,2.94,1.36,.47,tin if c!=4 else brass,.068)
        for z in (-3.89,3.89):P(2.11,z,2,3.37,5.04,.77,gun,.12)
        for x in [.29,1.5,2.71,3.92]:
            hose(k,[(x,-2.73,-3.88),(x,-2.73,3.88)],.36,brass if x<2 else tin,26)
            for z in (-3.63,3.63):hose(k,[(x,-2.73,z-.36),(x,-2.73,z+.36)],.51,gun)
        for z in (-1.77,1.18):
            P(2.09,z,2.06,3.21,5.12,.48,steel)
            for x in [1,3.24]:screw(k,x,z,3.21)
        a=1.12 if j<0 else .68
        lid=Kit();L=lid.plate
        L(0,-4.53,0,.31,10.67,9.05,steel,.6,.11)
        L(0,-4.53,-.19,.08,9.87,8.25,gun,.43)
        for x in [-4.29,4.29]:
            L(x,-4.53,-.36,-.08,.38,7.87,tin)
            hose(k,[(x-.79,-2.74,4.68),(x+.79,-2.74,4.68)],.33,gun)
            P(x,-3.96,2.31,3.18,1.17,1.66,tin,.17)
            A=Vector((x,-3.13,-3.96));E=Vector((x,-2.73-4.47*sin(a),4.68-4.47*cos(a)))
            for q in [A,E]:hose(k,[q+Vector((-.41,0,0)),q+Vector((.41,0,0))],.255,brass)
            hose(k,[A,E],.117,tin)
            hose(k,[A,A.lerp(E,.55)],.208,coal)
        L(0,-7.58,-.39,-.12,7.39,.87,coal)
        L(0,-7.58,-.48,-.35,5.72,.51,warm,.07)
        for f in (-1,1):L(f*2.29,-4,-.27,-.15,2.91,4.41,blue,.24)
        mount(k,lid,(0,-2.73,4.68),v=(0,sin(a),cos(a)),n=(0,-cos(a),sin(a)))
        cable(k,[(-3.69,-2.65,2.99),(-3.78,-3.65,2.92),(-2.68,-4.16,.71),(.14,-3.58,-1.18),(1.74,-3.37,-2.09),(1.49,-2.82,-3.01)],.154,red)
        cable(k,[(-1.61,-2.64,2.99),(-1.43,-3.23,2.94),(-.68,-3.66,.05),(-1.61,-3.31,-1.4),(-1.33,-3.33,-3.78),(-.64,-3.26,-4.94),(2.8,-2.11,-6.52),(5.6,-2.04,-6.9),(7.4,-1.29,-5.91)],.102,rubber)
        markings(k,0,-4.58,2.58,7.52,10)
        lamp('翻盖灯',local(0,4.5-6.81*cos(a),2.34+6.81*sin(a)),248,(1,.61,.35),1.19)
        # Portable reel on two feet. A slack loop is clipped to a nearby socket.
        P(8.22,-5.42,.04,1.45,4.27,4.62,gun,.36)
        k.pin(8.22,-5.42,1.26,1.77,1.88,tin,44)
        k.pin(8.22,-5.42,1.66,2.62,1.32,rubber,44)
        k.pin(8.22,-5.42,2.55,2.81,1.84,ochre,48)
        k.pin(8.22,-5.42,2.76,3.14,.71,gun,24)
        for i in range(6):
            p=i*tau/6;k.pin(8.22+1.24*cos(p),-5.42+1.24*sin(p),2.79,2.84,.254,coal,20)
    emit(k,('系留位 · 双柱与缆线' if j>0 else '检修位 · 舱盖与卷盘') if side==1 else '检修位 · 密封盖',local)
for side in (1,-1):
    for j in (1,-1):
        y0=357 if j>0 else 302
        label=('右舷' if side==1 else '左舷')+('上层' if j==1 else '下层')
        group=b.data.collections.new('B47 / '+label+'弧形甲板');s.collection.children.link(group)
        rng=random.Random(7142+side*173+j*71)
        rim();stern();platform(1);platform(-1);transfer();hinge();work()
root['B47']='尾部弧形甲板 · 双层转运与热控 · 右舷维护状态'
rig();track()
b.context.view_layer.update()
if 'save' in args:
    (d/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),encoding='utf8')
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(d/'Mothership-01-B47.blend'),compress=True,relative_remap=False)
else:stills(*args)
