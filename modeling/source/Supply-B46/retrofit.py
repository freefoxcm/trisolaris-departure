"""Blender 5.2.3. Apply to an unmodified R11/B39 only, never edit it on disk."""
import bpy as b, bmesh, sys, json, math
from pathlib import Path
from math import pi,tau,cos,sin,sqrt
from mathutils import Vector
import numpy as np
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
from studio import s,ships,isolate,shoot
from parts import parts
assert Path(b.data.filepath).name=='Keel-R11.B39-final.blend' and 'B39' in s.objects['Mothership']
args=sys.argv[sys.argv.index('--')+1:]
mats=[]
def alloy(title,color,metal=.62,rough=.36,energy=0):
    m=b.data.materials.new('B46 / '+title);m.use_nodes=True;m.diffuse_color=(*color,1)
    t=m.node_tree;p=t.nodes.get('Principled BSDF');q=p.inputs
    q['Metallic'].default_value=metal;q['Roughness'].default_value=rough
    q['Base Color'].default_value=(*color,1)
    def node(id,x,y):
        a=t.nodes.new('ShaderNode'+id);a.location=(x,y);return a
    L=t.links.new
    if energy:
        q['Emission Color'].default_value=(*color,1);q['Emission Strength'].default_value=energy
    else:
        uv=node('TexCoord',-1080,70)
        n=node('TexNoise',-850,70);L(uv.outputs['Object'],n.inputs[0]);n.inputs['Scale'].default_value=3.1
        n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.64
        r=node('ValToRGB',-550,140);cr=r.color_ramp
        for elem,pos,f in zip(cr.elements,[.29,.71],[.61,1.26]):
            elem.position=pos;elem.color=(*(v*f for v in color),1)
        L(n.outputs[0],r.inputs[0])
        obj=node('ObjectInfo',-1610,470);shift=node('Math',-1340,455)
        shift.operation='MULTIPLY';shift.inputs[1].default_value=71.
        L(obj.outputs['Random'],shift.inputs[0]);n.noise_dimensions='4D';L(shift.outputs[0],n.inputs['W'])
        geom=node('NewGeometry',-1120,750)
        edge=node('MapRange',-870,770);edge.inputs[1].default_value=.525;edge.inputs[2].default_value=.66
        L(geom.outputs['Pointiness'],edge.inputs[0])
        grain=node('TexNoise',-860,470);grain.noise_dimensions='4D'
        grain.inputs['Scale'].default_value=21.;grain.inputs['Detail'].default_value=5.
        L(shift.outputs[0],grain.inputs['W']);L(uv.outputs['Object'],grain.inputs[0])
        grit=node('MapRange',-605,500);grit.inputs[1].default_value=.562;grit.inputs[2].default_value=.742
        L(grain.outputs[0],grit.inputs[0])
        chip=node('Math',-361,645);chip.operation='MULTIPLY';L(edge.outputs[0],chip.inputs[0]);L(grit.outputs[0],chip.inputs[1])
        mix=node('MixRGB',-152,503);mix.inputs[2].default_value=(.23,.228,.214,1) if metal>.5 else (.129,.109,.083,1)
        L(chip.outputs[0],mix.inputs[0]);L(r.outputs[0],mix.inputs[1]);L(mix.outputs[0],q['Base Color'])
        a=node('MapRange',-490,-155);a.inputs[3].default_value=rough-.135;a.inputs[4].default_value=rough+.145
        L(n.outputs[0],a.inputs[0]);L(a.outputs[0],q['Roughness'])
        fine=node('TexNoise',-825,-350);L(uv.outputs['Object'],fine.inputs[0]);fine.inputs['Scale'].default_value=38
        bump=node('Bump',-295,-465);bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.007
        L(fine.outputs[0],bump.inputs['Height']);L(bump.outputs[0],q['Normal'])
    mats.append(m);return len(mats)-1
void=alloy('隔热毡',(.012,.018,.026),.34,.52)
coal=alloy('碳化硅',(.045,.058,.075),.54,.43)
gun=alloy('枪灰钛',(.114,.145,.188),.76,.34)
tin=alloy('镍钢',(.34,.385,.43),.85,.29)
pearl=alloy('灰白陶金',(.64,.635,.595),.32,.37)
red=alloy('氧化铁红',(.41,.046,.023),.28,.39)
brass=alloy('热变色钛',(.456,.235,.094),.76,.33)
blue=alloy('蓝钢',(.105,.149,.215),.79,.3)
hot=alloy('等离子芯',(.25,.68,1),.1,.23,4.8)
ion=alloy('电离环',(.028,.33,1),.2,.26,2.45)
dim=alloy('低温弧',(.009,.082,.29),.36,.32,.91)
amber=alloy('琥珀检修灯',(1,.32,.042),.17,.32,4.5)
chalk=alloy('反光漆',(.8,.82,.84),.12,.4)
ochre=alloy('装卸黄漆',(.78,.318,.044),.33,.43)
soot=alloy('烧蚀碳衬',(.019,.027,.041),.51,.49)
violet=alloy('热氧化膜',(.102,.078,.096),.73,.36)
glass=alloy('灯罩 / 石英',(.58,.87,1),0,.136)
g=mats[glass].node_tree.nodes.get('Principled BSDF').inputs
g['Transmission Weight'].default_value=.86;g['IOR'].default_value=1.46
core=alloy('芯区辉度衰减',(.04,.28,1),.28,.34,6)
t=mats[core].node_tree;N=t.nodes.new;L=t.links.new
co=N('ShaderNodeTexCoord');co.location=(-1030,185)
rad=N('ShaderNodeVectorMath');rad.operation='LENGTH';rad.location=(-800,185);L(co.outputs['Object'],rad.inputs[0])
mul=N('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.378;mul.location=(-580,185)
L(rad.outputs['Value'],mul.inputs[0])
fade=N('ShaderNodeValToRGB');fade.location=(-358,185);L(mul.outputs[0],fade.inputs[0])
fade.color_ramp.elements[0].color=(1,1,1,1);fade.color_ramp.elements[1].color=(.006,.061,.265,1)
fade.color_ramp.elements.new(.47).color=(.096,.54,1,1)
L(fade.outputs[0],t.nodes['Principled BSDF'].inputs['Emission Color'])
class Kit:
    def __init__(self):
        self.v=[];self.f=[];self.m=[]
    def face(self,ids,mt):
        self.f.append(ids);self.m.append(mt)
    def loft(self,rings,mt,loop=False):
        # Connected section profiles with either a full revolution or two sealed end faces.
        n=len(rings[0]);a=len(self.v)
        for q in rings:self.v.extend(q)
        for j in range(len(rings) if loop else len(rings)-1):
            v=a+n*j;w=a+n*((j+1)%len(rings))
            for i in range(n):
                h=(i+1)%n
                self.face((v+i,v+h,w+h,w+i),mt[i] if isinstance(mt,list) else mt)
        if not loop:
            self.face(tuple(range(a,a+n))[::-1],mt if isinstance(mt,int) else mt[-1])
            self.face(tuple(range(len(self.v)-n,len(self.v))),mt if isinstance(mt,int) else mt[-1])
    def arc(self,pr,mt,start=0,end=tau,N=120,x=0,z=0,clip=False):
        loop=end-start>=tau-1e-6
        rings=[]
        for j in range(N if loop else N+1):
            a=start+(end-start)*j/N
            rings.append([(x+(max(r*cos(a),-8.38+.05*r*cos(a)) if clip else r*cos(a)),-t,z+r*sin(a)) for t,r in pr])
        self.loft(rings,mt,loop)
    def band(self,t,u,r,R,mt,c=.03,**opts):
        c=min(c,(u-t)*.33,(R-r)*.33)
        self.arc([(t,r+c),(t+c,r),(u-c,r),(u,r+c),(u,R-c),(u-c,R),(t+c,R),(t,R-c)],mt,**opts)
    def plate(self,x,z,t,u,w,h,mt,c=.1,lip=.045,rot=0):
        c=min(c,w*.32,h*.32);lip=min(lip,c*.62,(u-t)*.36)
        rings=[]
        for v,l in [(t,lip),(t+lip,0),(u-lip,0),(u,lip)]:
            a=w*.5-l;b=h*.5-l;k=c-l*.48
            rings.append([(x+X*cos(rot)-Z*sin(rot),-v,z+X*sin(rot)+Z*cos(rot)) for X,Z in
              [(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]])
        self.loft(rings,mt)
    def pin(self,x,z,t,u,r,mt,N=10):
        rings=[]
        for v,k in [(t,.86),(t+.12*(u-t),1),(u-.18*(u-t),1),(u,.82)]:
            rings.append([(x+r*k*cos(tau*i/N),-v,z+r*k*sin(tau*i/N)) for i in range(N)])
        self.loft(rings,mt)
    def mesh(self,name):
        m=b.data.meshes.new('B46 · '+name);m.from_pydata(self.v,[],self.f)
        for mat in mats:m.materials.append(mat)
        m.polygons.foreach_set('material_index',np.array(self.m,'i'))
        assert not m.validate(verbose=True),name
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges)
        assert all(f.calc_area()>1e-8 for f in bm.faces)
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle()<.36
        bm.to_mesh(m);bm.free();m.update()
        print(name,len(m.polygons),flush=True)
        return m
def nozzle(main,num,side):
    # Dimensions in main-engine units. The smaller chamber uses fewer sectors.
    K=Kit();A=K.arc;B=K.band
    n=24 if main else 16
    seed=int(num)*119+73*side+int(main)
    rng=random.Random(seed)
    # Individual relined tiles, clamp positions and replacement shells.
    repaired=set(rng.sample(range(n),rng.randint(1,3)))
    phase=rng.randint(0,1)
    K.pin(0,0,-8,.01,8.24,coal,120)
    # Recessed luminous diffusion plate and concentric emitter channels.
    K.pin(0,0,0,.16,5.97,dim,120)
    K.pin(0,0,.1,.27,2.64,core,120)
    B(.26,.365,2.37,2.46,ion)
    B(.15,.29,2.55,3.28,ion)
    B(.15,.32,3.25,3.39,hot)
    B(.16,.4,3.43,3.67,blue)
    B(.16,.44,3.68,3.82,hot)
    B(.15,.38,3.83,4.87,ion)
    B(.18,.45,4.88,5.06,hot)
    B(.17,.57,5.12,5.38,gun)
    B(.19,.49,5.4,5.78,ion)
    for j in range(n):
        a=tau*j/n;h=tau/n
        B(.36,.51,3.86,4.83,dim,.02,start=a+.009,end=a+h-.009,N=4)
        B(.41,.56,4.08,4.65,ion,.014,start=a+.023,end=a+h-.023,N=4)
    # Double-wall divergent liner with a dark separation between each ceramic tile.
    A([(0,5.79),(.67,5.76),(2.1,5.94),(5.4,6.45),(8.7,7.04),(8.87,7.13),(8.87,7.38),(8.66,7.49),(5,7.29),(0,7.53)],coal)
    B(.43,.88,5.59,5.89,tin);B(.86,1.04,5.59,5.84,ion)
    for j in range(n):
        a=tau*j/n;h=tau/n
        A([(1.1,5.78),(1.22,5.68),(5.3,6.25),(7.91,6.78),(8.08,6.94),(7.98,7.1),(5.12,6.59),(1.1,5.94)],
          [tin,blue if j in repaired else soot if rng.random()<.73 else coal,gun if rng.random()<.69 else violet,tin,gun,coal,coal,coal],a+.007,a+h-.007,5)
        for q in range(3):
            t=5.47+q*.56;r=6.25+.203*(t-5.3)
            A([(t,r-.03),(t+.19,r+.009),(t+.19,r+.091),(t,r+.054)],(violet,blue,soot)[q],a+.019,a+h-.019,5)
        for q in (-1,1):
            k=a+h*.5+q*.068
            K.pin(7.71*cos(k),7.71*sin(k),9.14,9.23,.066,tin,8)
        A([(1.38,5.677),(3.69,6),(3.77,6.06),(1.38,5.81)],dim,a+.033,a+.053,2)
    B(8.16,8.37,6.93,7.19,brass);B(8.45,8.58,7,7.31,tin)
    B(8.64,8.98,7.08,7.46,tin,.065)
    # Interlocked external petals and the exposed actuator race.
    B(.03,2.05,7.36,8.34,gun,.11)
    for j in range(5):B(1.78+j*.46,2.03+j*.46,7.22,8.11-j*.067,tin if j in (0,4) else coal,.037)
    B(4,4.59,7.18,7.8,brass,.065)
    B(4.61,4.84,7.16,7.71,void)
    for j in range(n):
        a=tau*j/n;h=tau/n;mid=a+h*.5
        A([(4.81,7.25),(8.84,7.36),(9.13,7.47),(9.13,7.87),(8.97,7.99),(6.14,7.91),(5.31,7.78),(4.81,7.68)],
          [coal,coal,tin if j%4==0 else gun,tin,gun if j%3 else blue,brass,gun,coal],a+.009,a+h-.009,5)
        B(5.51,8.73,7.86,8.025,tin if j in repaired else rng.choice([coal,coal,gun,violet]),.033,start=a+.044,end=a+h-.044,N=4)
        if j in repaired:
            for t in [6.1,6.4]:B(t,t+.143,8,8.062,ochre,.01,start=a+.065,end=a+h-.065,N=4)
        B(8.29,8.59,7.96,8.06,brass if j%4==0 else gun,.02,start=a+.055,end=a+h-.055,N=4)
        B(8.99,9.19,7.55,7.8,void,.03,start=a+.042,end=a+h-.042,N=4)
        K.pin(7.72*cos(mid),7.72*sin(mid),1.44,5.83,.153,tin,10)
        K.pin(7.72*cos(mid),7.72*sin(mid),2.52,3.51,.235,brass if j%3==0 else gun,10)
        if j%2==phase:
            B(1.01,4.1,7.98,8.36,gun,.08,start=mid-.062,end=mid+.062,N=4)
            B(1.47,3.7,8.29,8.46,tin,.048,start=mid-.036,end=mid+.036,N=3)
    B(1.04,1.38,8.11,8.52,tin,.063)
    B(.29,.91,8.19,8.55,coal,.06)
    B(.46,.71,8.49,8.61,brass)
    return K.mesh(num+(' 左' if side<0 else ' 右')+('主机 · 扩张段与辐射芯' if main else '辅机 · 短喷管与辐射芯'))

def jacket():
    k=Kit();B=k.band
    B(108.1,114.38,8.08,12.12,void,.14,clip=True)
    B(114.31,114.73,8.33,11.77,gun,.09,clip=True)
    B(114.61,114.95,8.52,8.78,tin,.045)
    B(114.69,114.86,8.98,9.12,brass,clip=True)
    # Guard panels slide clear of the inboard vernier.
    for j in range(-7,8):
        a=j*tau/18;h=pi/18
        if abs(j)==7:continue
        B(114.55,115.48,9.36,11.47,coal,.12,start=a-h+.01,end=a+h-.01,N=7)
        B(115.3,115.68,9.57,11.33,gun if j%3 else tin,.065,start=a-h+.024,end=a+h-.024,N=7)
        for l in (-.109,.109):
            x=10.4*cos(a+l);z=10.4*sin(a+l)
            k.pin(x,z,115.58,115.74,.23,void)
            k.pin(x,z,115.67,115.82,.145,tin,6)
        for v in (-.052,0,.052):
            B(115.63,115.735,9.78,11.14,void,.021,start=a+v-.016,end=a+v+.016,N=2)
    for j in (-1,1):
        a=j*pi*.5
        B(114.1,115.19,11.55,11.97,brass,.08,start=a-.48,end=a+.48,N=18)
        for r in (2.3,-2.3):
            x=r;z=j*11.83
            k.plate(x,z,113.5,115.86,1.01,1.37,coal,.12)
            k.plate(x,z,115.81,116.03,.7,.89,tin,.09)
            k.pin(x,z,116,116.14,.19,void,6)
        for i in (0,1,2):
            z=j*(2.95+i*.63)
            k.plate(12.52,z,113.7,114.96,1.55,.39,coal)
            k.plate(12.52,z,114.89,115.05,1.25,.19,amber if i==0 else brass)
    return k.mesh('主机 · 环形承力座')
def joiner(num):
    k=Kit();P=k.plate
    P(0,0,102.3,108.84,17.8,11.6,gun,1.28,.26)
    P(0,0,108.38,109.55,16.93,10.2,coal,1.14,.15)
    P(0,0,109.03,109.82,8.3,9.8,tin,.87,.18)
    P(0,0,109.6,110.05,7.86,9.47,pearl,.8,.11)
    P(0,-2.76,110,110.19,6.23,2.08,void,.26)
    for j in range(8):P(-2.48+.706*j,-2.76,110.1,110.4,.34,1.7,gun,.09)
    for side in [-1,1]:
        x=6.17*side
        P(x,0,108.9,110.14,3.12,8.35,void,.56)
        for z in [-3.47,3.47]:
            P(x,z,109.65,110.53,3.06,1.12,gun,.22)
            P(x,z,110.43,110.66,2.42,.58,coal)
            P(x,z,110.64,110.76,1.89,.23,amber)
        for j in range(8):P(x,-2.36+.675*j,110.02,110.51,2.56,.315,tin if j%4==0 else gun,.07)
        for z in (-3.9,3.9):
            k.pin(3.33*side,z,110,110.19,.19,coal,8)
            k.pin(3.33*side,z,110.15,110.23,.11,tin,6)
        P(side*2,3.8,110,110.14,2.44,.4,red)
    for x,digit in zip((-1.36,1.36),num):
        # Stencil digits on the service bay hatch.
        for j in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(digit)]:
            X,Z,W,H=dict(a=(0,1.86,1.77,.39),b=(1,.93,.39,1.56),c=(1,-.93,.39,1.56),
                       d=(0,-1.86,1.77,.39),e=(-1,-.93,.39,1.56),f=(-1,.93,.39,1.56),g=(0,0,1.77,.39))[j]
            P(x+X,.98+Z,110.04,110.101,W,H,coal,.074,.012)
    return k.mesh('尾舱 · '+num)
def prepare(o):
    # Identify original loose-part boundaries, then verify no edges cross the removal selection.
    p,idx,k,inv,c,lo,hi,m=parts(d/(o.name+'.npz'))
    coords=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',coords)
    assert np.array_equal(coords.reshape(-1,3),p)
    sx=p[:,0].max()/49.752;sy=-p[:,1].min()/120.424
    sh=k[(c==384)&(lo[:,1]/sy<-120)]
    sz=hi[k==sh[0],2][0]/16.911537
    starts=k[(c==720)&(abs(lo[:,1]/sy+115.14)<.01)]
    beam=k[(c==40)&(abs(lo[:,1]/sy+115)<.01)]
    assert len(sh)==len(starts)==len(beam)==2
    mask=np.zeros(len(p),bool)
    for i in starts:
        assert idx[i+15317]==i+15317 and idx[i+4208]==i+4208
        mask[i:i+15317]=True
    assert (mask==mask[idx]).all()
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
    for start in sh:
        for j in range(384):
            v=bm.verts[start+j];u=v.co;side=1 if u.x>0 else -1
            a=j//64
            x=abs(u.x/sx);z=u.z/sz
            u.y=-[109.2,114.18,114.52,113.45,107.5,94.06][a]*sy
            if a!=5 and x<22:
                # Compress the medial overhang to leave the auxiliary exhaust unobstructed.
                limit=18.26-.13*max(0,abs(z)-1)**1.7
                x=max(x,limit+.042*(x-13))
                u.x=side*x*sx
    for i in beam:
        for j in range(8):bm.verts[i+j].co.y=-110.94*sy
    bmesh.ops.delete(bm,geom=[bm.verts[int(j)] for j in np.flatnonzero(mask)],context='VERTS')
    bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
    assert len(o.data.vertices)==len(p)-30634
    return tuple(map(float,[sx,sy,sz]))
exec(compile((d/'industrial.py').read_text(encoding='utf8'),'industrial.py','exec'))
base=jacket()
def fit(num,name):
    root=s.objects[name];sx,sy,sz=prepare(root)
    col=b.data.collections.new('B46 / '+num+' · 推进系统与货舱')
    s.collection.children.link(col)
    def add(mesh,title,x=0,t=0,z=0,side=1,sc=1,rad=.96):
        ob=b.data.objects.new('B46 / '+num+' · '+title,mesh);col.objects.link(ob)
        ob.parent=root;ob.location=(x*sx,-t*sy,z*sz);ob.scale=(sx*sc,sy*sc,sz*sc*rad)
        if side<0:ob.rotation_euler.y=pi
        return ob
    for side,tag in [(-1,'左'),(1,'右')]:
        add(nozzle(True,num,side),tag+'主机',27*side,113.18,0,side)
        add(nozzle(False,num,side),tag+'辅机',13.52*side,113.07,0,side,.534)
        add(base,tag+'承力座',27*side,0,0,side)
    add(joiner(num),'尾舱检修门',rad=1)
    detail(num,add,root,col,sx,sy,sz)
    root['B46']='独立主辅喷管及尾舱 / 保留原始尾焰轴线'
    print(num,sx,sy,sz,flush=True)
for num,name in ships.items():fit(num,name)
b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
def save(path):
    b.ops.wm.save_as_mainfile(filepath=str(d/path),compress=True,relative_remap=False)
if 'final' in args:
    s['B46']='B39 母舰基准 / 09、10、18、19 补给舰精修'
    save('Keel-R11-B46.blend')
isolate()
from studio import track
track()
if 'final' in args:save('Supply-B46.blend')
else:shoot(*args)
