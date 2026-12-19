from kit import *
from shots import esc,service
from functools import lru_cache
alloy('s','擦亮的镍带',(.534,.494,.391),.89,.235,scale=9)
alloy('p','暖灰封闭底漆',(.224,.135,.074),.41,.54,scale=7)
alloy('h','蓝紫回火钢',(.105,.094,.147),.79,.359,scale=2.5)
alloy('i','氧化锆内衬',(.232,.25,.287),.51,.43,scale=1.76)
alloy('e','受热铜合金',(.273,.125,.061),.72,.411,scale=3)
alloy('j','低功率引导光',(.053,.32,.79),.12,.32,1.85)
alloy('f','冷区修补釉',(.36,.389,.403),.38,.47,scale=2.35)
alloy('d','磨损防滑层',(.037,.048,.064),.27,.71,scale=7)
alloy('r','旧标志漆',(.51,.074,.024),.24,.45,scale=1.9)
def arc(k,p,M,r,R,H,m,start=0,end=tau,N=40):
    # Chamfered ring or part of a circular pressure land.
    P=V(p);d=min(.10,H*.22,(R-r)*.31)
    def ring(i):
        a=start+(end-start)*i/N
        return [P+M@V((cos(a)*u,sin(a)*u,z)) for u,z in [(r,d),(r+d,0),(R-d,0),(R,d),(R,H-d),(R-d,H),(r+d,H),(r,H-d)]]
    full=end-start>=tau-.00001
    k.loft([ring(i) for i in range(N if full else N+1)],m,full)
def strip(k,path,width,m='s',seed=21,thick=.018):
    # Irregular-edged solid line embedded into a contact area.
    rng=random.Random(seed);rows=[]
    for i,p in enumerate(path):
        p=V(p);t=V(path[min(len(path)-1,i+1)])-V(path[max(0,i-1)])
        v=Z.cross(t).normalized();a=width*(.16+.84*sin(pi*i/(len(path)-1))**.65)*rng.uniform(.42,1.17)
        p=p+v*width*rng.uniform(-.26,.26)
        rows.append([p-a*v-Z*thick,p-v*a+Z*thick,p+v*a+Z*thick,p+v*a-Z*thick])
    k.loft(rows,m)
def ringwear(k,p,M,r,width,seed,n=6,thick=.012):
    rng=random.Random(seed)
    for j in range(n):
        a=rng.random()*tau;L=rng.uniform(.14,1.4)
        u=r+width*rng.uniform(-1,1)
        arc(k,p,M,u,u+width*rng.uniform(.12,.51),thick,rng.choice(['s','s','n','p']),a,a+L,max(5,int(L*21)))
def boltset(k,x,y,z,r=.117):
    for sg in [-1,1]:
        for sv in [-1,1]:k.bolt((x*sg,y*sv,z),Z,r)
def groove(k,c,w,h,n,slant=0,mat='a',bkg='n'):
    x,y,z=c;k.box(c,(w,h,.22),bkg,.16)
    for j in range(n):
        k.box((x,y+(j-(n-1)/2)*h/n,z+.18+abs(sin(slant))*.36*h/n),(w*.945,h/n*.86,.126),mat,.08,Matrix.Rotation(slant,3,'X'))
def lug(k,p,r=.28):
    p=V(p);k.box(p,(2.9*r,1.27*r,.82*r),'g');k.ring(p+Z*.84*r,Y,r*.78,r*.22,'y')
    for dx in [-1,1]:k.bolt(p+V((dx*r,0,r*.394)),Z,r*.16)
def harness(k,points,r,m='n',clips=()):
    v=[V(p) for p in points];path=[]
    for i in range(len(v)-1):
        a,b0,c,d0=[v[max(0,min(len(v)-1,j))] for j in [i-1,i,i+1,i+2]]
        for j in range(6):
            t=j/6
            path.append(.5*(2*b0+(c-a)*t+(2*a-5*b0+4*c-d0)*t*t+(-a+3*b0-3*c+d0)*t*t*t))
    k.tube(path+[v[-1]],r,m,18)
    for i in clips:
        p=v[i];t=(v[i+1]-v[i-1]).normalized()
        k.rod(p-t*r*.88,p+t*r*.88,r*1.31,'a')
        k.ring(p,t,r*1.31,.104*r,'c')
def light(k,loc,tar,energy,sz,c=(1,.64,.32),nm='工作灯',limit=35):
    m=b.data.lights.new('B50 · '+k+nm,'AREA');m.energy=energy;m.shape='DISK';m.size=sz;m.color=c
    m.use_custom_distance=True;m.cutoff_distance=limit
    ob=b.data.objects.new('B50 · '+k+' / '+nm,m);parent(k,ob);ob.location=V(loc);ob.rotation_euler=(V(tar)-V(loc)).to_track_quat('-Z','Y').to_euler()
def lowpower(k,factor):
    # Keep existing animation; multiply its result at the original volume material.
    r=fleetmap[k]
    for q in r.children:
        if q.type=='MESH' and ('体积尾焰' in q.name or '· 尾焰 ' in q.name):
            reduce_glow(q,lambda name:True,factor)
            q['B50 发光倍率']=factor
def soften(o,filterfn,strength=.57,base=.58):
    used=set(f.material_index for f in o.data.polygons)
    for i,m in enumerate(o.data.materials):
        if not m or i not in used or not m.node_tree or not filterfn(m.name):continue
        nm=m.copy();nm.name='B50 / '+o.get('舰号','')+' · '+m.name
        tr=nm.node_tree
        for n in list(tr.nodes):
            if n.type=='BUMP' and not n.inputs['Strength'].is_linked:n.inputs['Strength'].default_value*=strength
            if n.type=='BSDF_PRINCIPLED':
                a=n.inputs['Base Color']
                if a.is_linked:
                    mix=tr.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX'
                    mix.location=(n.location.x-204,n.location.y+192)
                    mix.inputs[0].default_value=1-base
                    mix.inputs[2].default_value=(.186,.197,.215,1)
                    tr.links.new(a.links[0].from_socket,mix.inputs[1]);tr.links.new(mix.outputs[0],a)
        o.data.materials[i]=nm
@lru_cache(maxsize=16)
def hull(k):
    return BVHTree.FromObject(fleetmap[k],b.context.evaluated_depsgraph_get())
def ray(k,x,y,sg=1):
    return hull(k).ray_cast(V((x,y,sg*280)),V((0,0,-sg)))[0]
def station(k,x,y,w,h,sg=1):
    pts=[ray(k,x+w*dx,y+h*dy,sg) for dx in [-.48,-.24,0,.24,.48] for dy in [-.48,-.24,0,.24,.48]]
    pts=np.array([tuple(p) for p in pts if p is not None])
    assert len(pts)>12,(k,x,y,len(pts))
    a=np.c_[pts[:,0]-x,pts[:,1]-y,np.ones(len(pts))]
    ax,ay,z=np.linalg.lstsq(a,pts[:,2],rcond=None)[0]
    norm=V((-ax,-ay,1)).normalized()*sg;u=V((1,0,ax)).normalized()
    M=basis(u,norm.cross(u),norm);origin=V((x,y,z))
    diffs=(pts-np.array(origin))@np.array(norm)
    top=max(.16,float(np.percentile(diffs,93)))+.21
    dep=top-min(-.45,float(np.percentile(diffs,14))-.28)
    obj=Kit(k,origin+norm*top,M)
    obj.box((0,0,-dep*.5),(w,h,dep+.02),'g',min(w,h)*.086)
    obj.box((0,0,.072),(w*.987,h*.976,.217),'a',.53)
    obj.box((0,0,.212),(w*.953,h*.943,.165),'n',.51)
    print('seat',k,tuple(round(v,2) for v in obj.origin),round(top,2),round(dep,2),flush=True)
    return obj
def texton(k,p,word,size,mat='w',angle=0):
    return label(k.k,word,k.origin+k.M@V(p),k.M@Matrix.Rotation(angle,3,'Z'),size,mat)
def bus(k,w,h,angle=.0,m='w',seed=0):
    rng=random.Random(seed)
    k.box((0,0,.30),(w*.921,h*.90,.14),'d',.29)
    # Removable cassettes seated into the upper access flange.
    for i in range(4):
        x=(i-1.5)*w*.186
        k.box((x,.05*h,.491),(.166*w,h*.69,.4),'t',.15)
        k.box((x,.05*h,.704),(.143*w,h*.63,.081),'g',.124)
        for j in range(6):
            k.box((x,(j-2.5)*h*.076,.77),(.118*w,h*.047,.14),'a' if j!=2 else 'c',.062)
        for j in [-1,1]:
            p=(x+j*w*.039,.311*h,.76)
            k.rod(p,V(p)+Z*.166,.177,'c');k.ring(V(p)+Z*.17,Z,.128,.036,'a')
    for i in [-1,1]:
        k.box((i*w*.41,0,.54),(.055*w,h*.86,.52),'a',.11)
        for j in range(5):k.bolt((i*w*.41,h*(j-2)*.181,.8),Z,.081)
    for i in range(2):
        y=-.325*h-i*.29
        harness(k,[(-w*.35,y,.48),(-w*.31,y,.95),(-w*.15,y-.08,.98),(.16*w,y+.1,.98),(w*.31,y,.90),(w*.35,y,.48)],.104,'o' if i==0 else 'n',(2,3))
        for x in [-w*.15,w*.16]:k.box((x,y,.656),(.35,.44,.58),'t')
    pivot=V((0,h*.437,.87));R=Matrix.Rotation(-angle,3,'X')
    def cap(x,y,z,sz,mat,c=.08):k.box(pivot+R@V((x,y,z)),sz,mat,c,R)
    cap(0,-h*.439,.132,(w*.915,h*.871,.29),'g',.39)
    cap(0,-h*.439,.329,(w*.883,h*.838,.176),m,.31)
    for sg in [-1,1]:
        cap(sg*w*.377,-h*.415,.424,(.155,h*.714,.091),'a')
        cap(sg*w*.324,-h*.743,.447,(w*.143,.23,.128),'y')
        p=pivot+X*sg*w*.314
        k.rod(p-X*.74,p+X*.74,.267,'t')
        k.rod(p-Z*.61,p,.248,'t')
        if angle>.1:
            start=V((sg*w*.431,-h*.34,.66));end=pivot+R@V((sg*w*.431,-h*.61,-.018))
            k.rod(start,end,.068,'a');k.rod(start,start.lerp(end,.52),.118,'g')
            cap(sg*w*.297,-h*.455,-.095,(.174,h*.68,.21),'a')
    if angle>.1:
        cap(0,-h*.723,-.148,(w*.589,.337,.29),'n')
        cap(0,-h*.723,-.316,(w*.539,.184,.077),'l')
        light(k.k,k.origin+k.M@(pivot+R@V((0,-h*.67,-.64))),k.origin,122,1.79)
    else:
        for j in range(3):
            cap(0,-h*(.25+.119*j),.43,(w*.46,.22,.09),'t')
        cap(0,-h*.654,.455,(w*.35,.51,.094),'b')
        for i in range(3):cap(w*(-.115+i*.114),-h*.654,.525,(w*.078,.185,.09),'l' if i==0 else 'a')
    for i in range(14):
        x=rng.uniform(-.37,.37)*w
        cap(x,-h*.818,.425,(rng.uniform(.09,.68),rng.uniform(.024,.073),.03),'s' if i%2 else 'p',.01)
