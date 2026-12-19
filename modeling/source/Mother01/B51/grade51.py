from scene51 import *
def light():
    sun=[o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN']
    for a in sun:
        l=a.data
        if a.name==('Sun' if fleet else 'B39 · 日照 / 主光'):
            l.energy=9.6 if fleet else 8.45
            l.color=(1,.872,.729) if fleet else (1,.895,.779)
            l.angle=radians(.62)
            if not fleet:a.rotation_euler=(-V((.83,.53,.58))).to_track_quat('-Z','Y').to_euler()
        else:
            factor=.48 if fleet else .37
            if '舷侧' in a.name:factor=.89 if fleet else 1.18
            elif '侧后轮廓' in a.name:factor=1.36
            elif '斜向冷光' in a.name:factor=.63
            elif '行星反射' in a.name:factor=.85
            elif '护卫舰' in a.name:factor=.66
            elif 'Sun.002'==a.name:factor=1.42
            l.energy*=factor
            l.angle=max(l.angle,radians(16 if '侧后' in a.name or a.name=='Sun.002' else 37))
    # Locate the practical source on the inner face, with the long axis parallel to the cover hinge.
    old=s.objects['B47 · 右舷下层 · 翻盖灯'];old.data.energy=36
    lamp=b.data.lights.new('B51 · 翻盖灯扩散面','AREA')
    lamp.color=(1,.519,.218);lamp.energy=1150;lamp.shape='RECTANGLE';lamp.size=5.49;lamp.size_y=.32
    lamp.spread=radians(119)
    a=b.data.objects.new(lamp.name,lamp);s.collection.objects.link(a);a.parent=r
    a.matrix_world=r.matrix_world@Matrix.Translation((406.91,85,-91.47))@Matrix.Rotation(radians(-7),4,'Y')@Matrix.Rotation(pi/2,4,'Z')
    s.view_settings.exposure=-.22 if fleet else -.12
    for n in s.compositing_node_group.nodes:
        if n.type=='GLARE':
            for nm,num in [('Threshold',3.75 if fleet else 2.85),('Strength',.105 if fleet else .25),('Quality','High'),('Size',.32),('Saturation',.83),('Smoothness',.35)]:
                n.inputs[nm].default_value=num
            n.label='B51 · 镜内高光散射'
    s.compositing_node_group.name='B51 · 镜内高光散射'
    rd.use_motion_blur=True;rd.motion_blur_shutter=.46 if fleet else .5;rd.use_compositing=True
    cy.use_denoising=True;cy.max_bounces=6;cy.diffuse_bounces=3;cy.glossy_bounces=4
    cy.samples=48 if fleet else 64;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.014
    cy.sample_clamp_indirect=9.;cy.blur_glossy=.35
    cy.volume_step_rate=1.7
def drive(a,sock,factor):
    driver=a.driver_add(sock).driver
    driver.type='SCRIPTED';va=driver.variables.new();va.name='power';va.type='SINGLE_PROP'
    t=va.targets[0];t.id_type='SCENE';t.id=s;t.data_path='["B51 推进功率"]'
    driver.expression='power*'+str(round(factor,6))
def propulsion():
    s['B51 推进功率']=.69
    s.id_properties_ui('B51 推进功率').update(min=0.,max=1.5,description='羽流与尾缘反照倍率，原有点火程序保持独立')
    if fleet:
        for t,num in [(1,.54),(500,.54),(605,.61),(737,.91),(840,.79),(1260,.74),(1480,.92),(1680,.98),(1800,.84),(1880,.75),(1920,.62),(2028,.54),(2090,.78),(2160,.96)]:
            s['B51 推进功率']=num;s.keyframe_insert(data_path='["B51 推进功率"]',frame=t)
    changed=set();num=0;support=set()
    for k,ship in ships.items():
        factor=.72 if k=='01' else .91 if k in ('06','07') else .87 if k in ('08','15','16','17','22','23') else .79
        for a in ship.children_recursive:
            if a.type=='LIGHT' and any(kw in a.name for kw in ('尾缘漫射','尾部散射','护环冷光')):
                l=a.data
                if l not in support:
                    support.add(l)
                    if l.animation_data:
                        l.color=tuple(v*.68 for v in l.color)
                    else:drive(l,'energy',l.energy*factor)
            if a.type!='MESH' or '尾焰' not in a.name:continue
            for m in a.data.materials:
                if not m or m in changed or not m.node_tree:continue
                tree=m.node_tree
                for n in list(tree.nodes):
                    if n.type not in ('EMISSION','BSDF_PRINCIPLED','PRINCIPLED_VOLUME'):continue
                    inp=n.inputs[1] if n.type=='EMISSION' else n.inputs['Emission Strength']
                    if not inp.is_linked and inp.default_value==0:continue
                    q=tree.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.label='B51 · 喷流功率';q.name='B51 thrust'
                    q.location=(n.location.x-185,n.location.y-245)
                    if inp.is_linked:tree.links.new(inp.links[0].from_socket,q.inputs[0])
                    else:q.inputs[0].default_value=inp.default_value
                    drive(q.inputs[1],'default_value',factor)
                    tree.links.new(q.outputs[0],inp);num+=1;changed.add(m)
    for m in b.data.materials:
        if not m.node_tree or not any(k in m.name for k in ('等离子芯','芯区辉度衰减','电离环','Fusion','双推进辉光')):continue
        for n in list(m.node_tree.nodes):
            if n.type not in ('EMISSION','BSDF_PRINCIPLED'):continue
            inp=n.inputs[1] if n.type=='EMISSION' else n.inputs['Emission Strength']
            if inp.is_linked:
                q=m.node_tree.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=.64
                q.location=(n.location.x-175,n.location.y-310);q.label='B51 · 热端高光'
                m.node_tree.links.new(inp.links[0].from_socket,q.inputs[0]);m.node_tree.links.new(q.outputs[0],inp)
            else:inp.default_value*=.64
    print('THRUST',num,len(changed),'spill',len(support),flush=True)
def grade():
    light();propulsion()
    s['舰队修订']='B51 / P2'
    s.name='B51 · 三体舰队 / 启航' if fleet else 'B51 · 晨界 / 甲板值守'
    rd.filepath='//B51-Fleet/' if fleet else '//B51-Preview/'
