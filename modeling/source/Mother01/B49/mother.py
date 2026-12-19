from kit import *
def service():
    o=find('01','舱盖与卷盘');vs=o.data.vertices
    assert o.data.users==1
    for i in range(51):
        # Lift only the intermediate free span. The connector ends remain in their sockets.
        lift=.70*sin(pi*min(1,max(0,(i-9)/34)))**2
        for j in range(24):vs[6336+i*24+j].co.z+=lift
    o.data.update()
    def pt(a,j):
        return sum([o.matrix_local@vs[a+24*j+h].co for h in range(24)],V())/24
    k=Kit('01');box=k.box
    for a,R,clr in [(6336,.155,'o'),(7560,.102,'b')]:
        for i in ([4,8,16,34,42,46] if a==6336 else [5,10,17,36,52,63,71]):
            p=pt(a,i);direction=(pt(a,i+1)-pt(a,i-1)).normalized()
            k.ring(p,direction,R+.019,.036,'n')
            for f in [-1,1]:k.ring(p+direction*(.045*f),direction,R+.017,.026,'a')
            if i in (16,36,34,63):
                k.ring(p,direction,R+.059,.032,'y')
                end=p-Z*(R+.053)
                if i==63:
                    end2=V((p.x,p.y,-100.99))
                elif i==16:end2=V((406.07,81.7,-98.1))
                elif i==34:end2=V((409.3,86,-97.82))
                else:end2=V((410.6,83.47,-98.26))
                k.rod(end,end2,.087,'t');box(end2,(.41,.26,.16),'t')
                for side in [-1,1]:k.bolt(end2+V((.131*side,0,.08)),Z,.04)
        p=pt(a,0)
        for rad,height,colour in [(.35,.10,'c'),(.265,.18,'a'),(.211,.215,clr)]:
            k.ring(p+Z*height,Z,rad,.052,colour)
        for j in range(8):
            u=V((cos(tau*j/8),sin(tau*j/8),0));k.rod(p+u*.326+Z*.09,p+u*.326+Z*.22,.034,'t',8)
    # Crimped ferrule on the return side, with the small port visibly bonded to the header.
    p=pt(6336,45);v=(pt(6336,47)-pt(6336,43)).normalized()
    k.rod(p-v*.12,p+v*.21,.226,'t',12);k.ring(p-v*.125,v,.218,.025,'c')
    # Paired welded lifting lugs, pinned to the two longitudinal load rails.
    for x,y,z in [(411.26,79.5,-98.64),(404.44,79.51,-98.06),(411.1,90.45,-97.91),(404.03,90.44,-97.27)]:
        box((x,y,z),(.84,.55,.21),'g')
        for side in [-1,1]:k.bolt((x+side*.306,y,z+.1),Z,.078)
        k.ring((x,y,z+.31),Y,.24,.082,'y',32,12)
        for offset in [-.093,.093]:k.ring((x,y+offset,z+.31),Y,.213,.038,'a')
    k.emit('重载脐带 · 分流夹具与起吊耳')
    # Access ladder, mounted along the forward wall instead of scaling down the pressure lines.
    k=Kit('01');box=k.box
    z0=-101.08
    for y in (81.04,82.18):
        k.rod((413.83,y,z0-.14),(413.83,y,-97.99),.055,'t')
        for z in (-100.71,-99.51):
            k.rod((412.77,y,z),(413.89,y,z),.062,'a')
            box((413.09,y,z),(.21,.32,.34),'g')
            for side in [-1,1]:k.bolt((413.2,y,z+.108*side),X,.038)
        k.tube([(413.83,y,-98.34),(413.83,y,-97.91),(413.78,y,-97.79),(413.66,y,-97.74),(413.25,y,-97.74),(413.12,y,-97.85),(413.10,y,-98.37)],.046,'y')
        k.rod((413.1,y,-98.35),(412.16,y,-98.71),.061,'t')
    for j in range(7):
        z=z0+.29+j*.30
        box((413.82,81.61,z),(.25,1.19,.07),'a',.03)
        for dx in [-.06,0,.06]:box((413.82+dx,81.61,z+.037),(.023,1.02,.014),'n',.005)
        box((413.946,81.61,z),(.02,1.11,.058),'y' if j in [0,3,6] else 't')
    # Service tag, cabling and captive fasteners on the exposed rim.
    box((413.11,85.07,-99.99),(.23,3.97,.73),'g')
    box((413.243,85.07,-99.99),(.055,3.82,.64),'t')
    box((413.28,83.52,-99.99),(.047,.46,.62),'y')
    label('01','HP   /   07      LIFT',(413.28,85.34,-99.97),basis(Y,Z,X),.277)
    for y in [83.36,86.78]:
        for z in [-100.21,-99.77]:k.bolt((413.29,y,z),X,.046)
    k.emit('检修梯 · 防滑踏步与载荷标记')
    k=Kit('01')
    # Metal recoil drum. The original lid and lit inspection recess remain open.
    for j in range(4):
        k.ring((412.75,93.22,-98.62+j*.195),V((.08,-.064,1)),1.38,.092,'n',72)
    for j in range(12):
        a=j*tau/12;u=V((cos(a),sin(a),0));p=V((412.75,93.22,-97.58))+u*1.57
        p.z+=-.083*(p.x-412.75)+.07*(p.y-93.22)
        k.bolt(p,Z,.058)
    for side in [-1,1]:
        k.box((412.76+side*1.81,93.22,-99.48),(.32,3.13,.26),'t')
    k.emit('卷盘 · 收缆层与压紧件')
    r['B49']='右舷下层 · 重型跨接检修站'
def lights():
    s['B48 流光亮度']=.25
    s['B49 转运引导']=0.
    s.id_properties_ui('B49 转运引导').update(min=0.,max=1.,default=0.,description='巡航为 0。转运或靠泊时调至 1 启用低亮度顺序灯。')
    s.id_properties_ui('B48 流光亮度').update(default=.25)
    glass=alloy('lens','烟灰石英外罩',(.076,.136,.182),.04,.215,scale=11)
    q=glass.node_tree.nodes.get('Principled BSDF').inputs
    q['Transmission Weight'].default_value=.64;q['IOR'].default_value=1.46
    # A thin transmissive lid and a narrow recessed emitter retain the native phase field.
    for o in r.children:
        if not o.name.startswith('B48') or o.type!='MESH':continue
        m=o.data;mat=m.materials[2];tr=mat.node_tree
        driver=next(fc.driver for fc in tr.animation_data.drivers if any(v.name=='gain' for v in fc.driver.variables))
        u=driver.variables.new();u.name='transfer';u.type='SINGLE_PROP'
        t=u.targets[0];t.id_type='SCENE';t.id=s;t.data_path='["B49 转运引导"]';driver.expression='gain*transfer'
        node=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED');node.label='凹槽发光芯';node.inputs['Roughness'].default_value=.35
        k=Kit('01')
        emitids={v for face in m.polygons if face.material_index==2 for v in face.vertices}
        sections=[ids for ids in parts(o) if ids[0] in emitids]
        assert len(sections)==o['灯片数']
        for ids in sections:
            rows=[]
            for j in range(0,len(ids),8):
                idx=ids[j:j+8];pts=[m.vertices[i].co.copy() for i in idx]
                f=(pts[3]-pts[0]).normalized();d=pts[3]-pts[0];z0=sum(x.z for x in pts)/8
                row=[]
                for n,(i,p) in enumerate(zip(idx,pts)):
                    # Order of the original swept chamfers is fixed by the B48 profile.
                    offset=[.006,.012,.036,.043,.043,.036,.012,.006][n]
                    row.append(o.matrix_local@(p+(offset-(p-pts[0]).dot(f))*f+d))
                    m.vertices[i].co.z=z0+(p.z-z0)*.56
                rows.append(row)
            k.loft(rows,'lens')
        m.update()
        cover=k.emit(o.name.split(' · ')[1]+' · 减反灯罩');cover['灯片数']=len(sections)
    s.update_tag()
    b.context.view_layer.update()
