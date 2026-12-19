import bpy as b,bmesh,math,numpy as np
from mathutils import Vector
from math import pi,tau,cos,sin
mats=[]
def alloy(title,color,metal=.62,rough=.36,energy=0):
    m=b.data.materials.new('B47 / '+title);m.use_nodes=True;m.diffuse_color=(*color,1)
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
        m=b.data.meshes.new('B47 · '+name);m.from_pydata(self.v,[],self.f)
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
