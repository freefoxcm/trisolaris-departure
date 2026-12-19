"""B48. Fit recessed, individually spaced luminaires to the existing B47 rub rails."""
from pathlib import Path
import bpy as b, numpy as np,sys,math,json
from mathutils import Vector
d=Path(__file__).parent
s=b.context.scene;root=s.objects['Mothership']
fleet='Keel' in __import__('pathlib').Path(b.data.filepath).name
assert Path(b.data.filepath).stem.endswith('-B47') and root.get('B47')
profiles=np.load(d.parent/'B47'/'profiles.npz')
fps=s.render.fps/s.render.fps_base
print('TIMING',fps,s.frame_current,flush=True)
args=sys.argv[sys.argv.index('--')+1:]
col=b.data.collections.new('B48 / 弧形甲板 · 顺序灯与舷灯')
s.collection.children.link(col)
def control(name,value,lo,hi,note):
    s[name]=float(value);s.id_properties_ui(name).update(min=lo,max=hi,default=float(value),description=note)
control('B48 流光亮度',1,0.,2.,'设为 0 熄灭流光，保留护轨')
control('B48 舷灯脉冲',1,0.,2.,'设为 0 恢复常亮')
control('B48 周期秒数',4,3.,12.,'上下层沿各自轨道完成一次循环的秒数')
def drive(socket,prop,expr,src):
    fc=socket.driver_add(prop);dr=fc.driver;dr.type='SCRIPTED'
    for var,path in src:
        v=dr.variables.new();v.name=var;v.type='SINGLE_PROP';u=v.targets[0];u.id_type='SCENE';u.id=s;u.data_path=path
    dr.expression=expr
T=[('period','["B48 周期秒数"]'),('rate','render.fps'),('base','render.fps_base')]
clock='((frame-1)*base/rate/period)'
def value(tree,label,x,y,expr,src):
    node=tree.nodes.new('ShaderNodeValue');node.label=label;node.name=label;node.location=(x,y)
    drive(node.outputs[0],'default_value',expr,src)
    return node.outputs[0]
def sweep(zone,lead):
    m=b.data.materials.new('B48 · '+zone+' · 冰蓝导光片');m.use_nodes=True
    m.diffuse_color=(.038,.285,.48,1)
    tree=m.node_tree;tree.nodes.clear();L=tree.links.new
    def node(k,label,x,y):
        a=tree.nodes.new(k);a.label=label;a.location=(x,y);return a
    def mathnode(kind,name,x,y,*args):
        a=node('ShaderNodeMath',name,x,y);a.operation=kind
        for i,item in enumerate(args):
            if isinstance(item,(int,float)):a.inputs[i].default_value=item
            else:L(item,a.inputs[i])
        return a.outputs[0]
    coord=node('ShaderNodeAttribute','灯位沿弧长分布',-1220,10);coord.attribute_name='B48_distance'
    time=value(tree,'循环相位',-1220,270,'('+clock+'+'+str(lead)+')%1',T)
    offset=mathnode('SUBTRACT','传播延迟',-975,181,time,coord.outputs['Fac'])
    ahead=mathnode('ADD','先导亮边',-783,181,offset,.045)
    phase=mathnode('FRACT','跨周期无缝衔接',-588,181,ahead)
    ramp=node('ShaderNodeValToRGB','柔和前沿与衰减',-398,184)
    L(phase,ramp.inputs[0]);cr=ramp.color_ramp;cr.interpolation='EASE'
    cr.elements[0].color=(0,0,0,1);cr.elements[1].color=(0,0,0,1)
    for f,c in [(.018,.15),(.041,1),(.064,.69),(.107,.23),(.17,.056),(.208,.009),(.26,.112),(.31,.043),(.38,0)]:
        cr.elements.new(f).color=(c,c,c,1)
    boost=mathnode('MULTIPLY_ADD','扫光峰值',-70,144,ramp.outputs[0],21.,.073)
    power=value(tree,'流光亮度',-72,-92,'gain',[('gain','["B48 流光亮度"]')])
    lum=mathnode('MULTIPLY','总亮度',112,140,boost,power)
    rgb=node('ShaderNodeMixRGB','冰蓝到冷白',-33,409)
    rgb.inputs[1].default_value=(.006,.165,.84,1);rgb.inputs[2].default_value=(.114,.68,1,1)
    L(ramp.outputs[0],rgb.inputs[0])
    bs=node('ShaderNodeBsdfPrincipled','磨砂光学盖板',343,267)
    bs.inputs['Base Color'].default_value=(.039,.092,.122,1)
    bs.inputs['Metallic'].default_value=.26;bs.inputs['Roughness'].default_value=.245
    L(rgb.outputs[0],bs.inputs['Emission Color']);L(lum,bs.inputs['Emission Strength'])
    L(bs.outputs[0],node('ShaderNodeOutputMaterial','',635,279).inputs[0])
    return m
def pulse_expr(peak,datum):
    # A rounded, local pulse twice per 4 s sweep. No change to global exposure.
    f='(0.5+0.5*cos(12.56637061436*('+clock+'+'+str(peak)+')))'
    return f'{datum}*(1+gain*(6*{f}**22-0.43))'
def beacons(side,j,tag,lead):
    color='绿色侧标' if side>0 else '红色侧标'
    old=b.data.materials['B47 / '+color]
    for tail in (False,True):
        obj=next(o for o in root.children if tag in o.name and ('快接法兰' if tail else '外弧 ·') in o.name)
        idx=obj.data.materials.find(old.name);assert idx>=0 and obj.data.users==1
        m=old.copy();m.name='B48 · '+tag+(' · 尾端识别' if tail else ' · 外缘识别')
        obj.data.materials[idx]=m
        bs=m.node_tree.nodes.get('Principled BSDF');q=bs.inputs['Emission Strength']
        phase=lead-(.689 if tail else .548)
        src=T+[('gain','["B48 舷灯脉冲"]')]
        drive(q,'default_value',pulse_expr(phase,4.2),src)
        # Derive light centres from the actual B47 signal lenses.
        points={i for f in obj.data.polygons if f.material_index==idx for i in f.vertices}
        assert len(points)==(32 if tail else 64)
        xyz=np.array([obj.matrix_local@obj.data.vertices[i].co for i in points])
        groups=[xyz] if tail else np.split(xyz[xyz[:,1].argsort()],2)
        for no,g in enumerate(groups):
            loc=(g.max(0)+g.min(0))*.5+np.array((0,-1.39,.02) if tail else (side*1.32,0.,.04))
            title=m.name+' '+str(no+1)
            light=b.data.lights.new(title,'POINT');light.shadow_soft_size=.78
            light.color=(.096,1,.58) if side>0 else (1,.058,.018)
            drive(light,'energy',pulse_expr(phase,28),src)
            lamp=b.data.objects.new(title,light);col.objects.link(lamp);lamp.parent=root;lamp.location=loc
def lights(side,j):
    tag=('右舷' if side==1 else '左舷')+('上层' if j==1 else '下层')
    lead=(.423 if j==1 else .167)+(.054 if side<0 else 0)
    table=profiles['outer'+str(j)]
    y0=357 if j==1 else 302
    end=375 if j==1 else 408
    def outer(t,z,h):
        n=int(t-table[0,0]);f=t-table[0,0]-n
        _,X,Z,H=table[n]*(1-f)+table[n+1]*f
        return (side*(X+h),y0+t,Z+4.12*min(1.84,max(.95,H/5.16))+z)
    def aft(x,z,h):
        u=x-(0 if j==1 else 33)
        return (side*x,y0-316-h,j*(89.55+.0857*(u-250))+(0 if j==1 else -11)+3.39+z)
    def path(F,a,z):
        u=np.linspace(a,z,1500)
        p=np.array([F(q,0,1) for q in u])
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        return u,length
    a1,r1=path(outer,-28,-310);a2,r2=path(aft,end-2,end-117)
    turn=math.dist(outer(-310,0,1),aft(end-2,0,1));dist=r1[-1]+turn+r2[-1]
    verts=[];faces=[];indices=[];D=[]
    def prism(F,a,e,v,h,depth,mat,weight):
        # Machined dark return and front diffuser are both solid swept profiles.
        c=min(.11,h*.16,depth*.28)
        section=[(v,c-h*.5),(v+c,-h*.5),(v+depth-c,-h*.5),(v+depth,c-h*.5),
                 (v+depth,h*.5-c),(v+depth-c,h*.5),(v+c,h*.5),(v,h*.5-c)]
        start=len(verts);N=max(2,int((e-a)/1.02)+1)
        for k in range(N+1):
            x=a+(e-a)*k/N
            for t,z in section:
                verts.append(F(x,z,t));D.append(weight)
            if k:
                h0=start+(k-1)*8
                for i in range(8):
                    r=h0+i;u=h0+(i+1)%8
                    faces.append((r,u,u+8,r+8));indices.append(mat)
        faces.extend([tuple(range(start,start+8))[::-1],tuple(range(start+N*8,start+N*8+8))]);indices.extend([mat,mat])
    count=0
    def bank(F,u,ds,start,slots,tail=False):
        nonlocal count
        for a,e in slots:
            a,e=a+1.13,e-1.13
            if e-a<1:continue
            p,q=np.interp([a,e],u[::-1],ds[::-1])
            cells=max(1,round((p-q)/5.2))
            prism(F,a,e,.05 if not tail else .51,1.42 if not tail else 1.2,1.06 if not tail else .74,0,0)
            for k in range(cells):
                p1=q+(p-q)*k/cells;p2=q+(p-q)*(k+1)/cells
                x1,x2=np.interp([p2-.26,p1+.26],ds,u)
                shift=(start+(p1+p2)*.5)/dist*.867
                prism(F,x1-.075,x2+.075,.93 if not tail else 1.1,1.17 if not tail else 1,.34,1,shift)
                prism(F,x1,x2,1.19 if not tail else 1.37,.86 if not tail else .72,.205,2,shift)
                count+=1
    cuts=[-311.6,-289,-267,-228,-207,-204.7,-198.2,-195,-175,-144,-113,-89,-58,-33,-27.5]
    bank(outer,a1,r1,0,[(a,e) for a,e in zip(cuts,cuts[1:]) if e-a>=5 and a!=-204.7])
    cuts=[end-118+x for x in ([0,15,39,53,76,93,108,118] if j>0 else [0,18,36,50,72,95,107,118])]
    bank(aft,a2,r2,r1[-1]+turn,list(zip(cuts,cuts[1:])),True)
    m=b.data.meshes.new('B48 · '+tag+' · 顺序引导灯')
    m.from_pydata(verts,[],faces)
    for mat in [b.data.materials['B47 / 隔热毡'],b.data.materials['B47 / 枪灰钛'],sweep(tag,lead)]:m.materials.append(mat)
    m.polygons.foreach_set('material_index',np.array(indices,'i'))
    attr=m.attributes.new('B48_distance','FLOAT','POINT');attr.data.foreach_set('value',np.asarray(D,'f'))
    assert not m.validate(verbose=True)
    import bmesh
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(m);bm.free();m.update()
    obj=b.data.objects.new(m.name,m);col.objects.link(obj);obj.parent=root
    obj['灯片数']=count;obj['弧长米']=float(dist);obj['相位']=lead
    beacons(side,j,tag,lead)
    print(tag,count,dist,flush=True)
for side in (1,-1):
    for level in (1,-1):lights(side,level)
root['B48']='沿甲板外弧到尾梁 · 上下层错相 · 左红右绿'

def camera_rig():
    s.name='B48 · 晨界 / 弧形甲板引导灯'
    s.frame_start=1;s.frame_end=192;s.render.fps=24;s.render.fps_base=1
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5
    s.render.filepath='//B48-Preview/'
    for name,first,L in [('双层顺序灯',1,48),('右舷尾灯',97,47)]:
        c=b.data.cameras.new('B48 '+name);cam=b.data.objects.new(c.name,c);s.collection.objects.link(cam)
        c.lens=L;c.clip_start=.1;c.clip_end=18000;c.dof.use_dof=True;c.dof.aperture_fstop=3.5;c.dof.aperture_blades=9
        for i in range(-1,97):
            u=i/95
            if first==1:
                angle=math.radians(29+9*u)
                target=Vector((354,155-14*u,-16))
                shift=Vector((800*math.cos(angle),-800*math.sin(angle),134+25*u))
            else:
                angle=math.radians(23+14*u)
                target=Vector((414-22*u,90-77*u,-103.5-3.1*u))
                shift=Vector((146*math.cos(angle),-146*math.sin(angle),39+7*u))
            cam.location=target+shift;cam.rotation_euler=(-shift).to_track_quat('-Z','Y').to_euler()
            cam.keyframe_insert(data_path='location',frame=first+i);cam.keyframe_insert(data_path='rotation_euler',frame=first+i)
            c.dof.focus_distance=shift.length-16
            c.dof.keyframe_insert(data_path='focus_distance',frame=first+i)
        marker=s.timeline_markers.new('B48 '+name,frame=first);marker.camera=cam
        if first==1:s.camera=cam
    for scr in b.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.camera=s.camera;v.region_3d.view_perspective='CAMERA'
    tree=b.data.node_groups.new('B48 · 镜头散射','CompositorNodeTree')
    s.compositing_node_group=tree;s.render.use_compositing=True
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=tree.nodes.new('CompositorNodeRLayers');src.scene=s;src.location=(-358,0)
    fog=tree.nodes.new('CompositorNodeGlare');fog.location=(-50,0)
    for attr,val in [('Type','Fog Glow'),('Quality','High'),('Size',.29),('Strength',.78),('Threshold',1.65)]:
        fog.inputs[attr].default_value=val
    sink=tree.nodes.new('NodeGroupOutput');sink.location=(260,0)
    tree.links.new(src.outputs[0],fog.inputs[0]);tree.links.new(fog.outputs[0],sink.inputs[0])
if not fleet:camera_rig()
s.frame_set(s.frame_current if fleet else 1)
b.context.view_layer.update()
for mat in b.data.materials:
    if mat.name.startswith('B48') and mat.node_tree.animation_data:
        assert all(f.driver.is_valid for f in mat.node_tree.animation_data.drivers),mat.name
b.context.preferences.filepaths.save_version=0
path=d/('Keel-R11-B48.blend' if fleet else 'Mothership-01-B48.blend')
b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
