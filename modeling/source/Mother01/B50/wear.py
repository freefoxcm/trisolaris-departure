from outfits import *
def track():
    # Retain short impact scars, thinning the parallel strip pairs from the former rub-plate pass.
    profile=np.load(d.parent/'B47'/'profiles.npz')
    rng=random.Random(501)
    ncut=0
    for o in list(r.children):
        if not o.name.startswith('B47') or '右舷' not in o.name or o.type!='MESH' or '检修位' in o.name:continue
        m=o.data
        idx={p.vertices[0]:m.materials[p.material_index].name for p in m.polygons}
        pairs=[a for a in parts(o) if len(a)==48 and '粗磨碳痕' in idx.get(a[0],'')]
        spans=[]
        for ids in pairs:
            assert ids[-1]==ids[0]+47
            start=ids[0];end=start+96
            assert end<=len(m.vertices) and ('镍' in idx.get(start+48,'') or '旧底漆' in idx.get(start+48,''))
            if rng.random()<(.79 if '外弧' in o.name else .61):
                spans.append((start,end));continue
            for j in range(12):
                f=rng.uniform(.27,.88)
                for off in (0,48):
                    a=start+off+j*4
                    v=m.vertices[a:a+4]
                    for l,h in [(0,3),(1,2)]:
                        mid=(v[l].co+v[h].co)*.5
                        for z in (l,h):v[z].co=mid.lerp(v[z].co,f)
        if spans:trim(o,spans);ncut+=len(spans)
    print('former scar pairs removed',ncut,flush=True)
    for level,y0 in [(1,357),(-1,302)]:
        for sg in [-1,1]:
            pr=profile['outer'+str(level)]
            def point(t,v,h):
                i=int(t-pr[0,0]);f=t-pr[0,0]-i
                t0,x,z,w0=pr[i]*(1-f)+pr[i+1]*f
                return V((sg*(x+h),y0+t,z+v*min(1.84,max(.95,w0/5.16))))
            q=Kit('01')
            def stripe(t,end,z,ht,width,mat,irreg):
                rows=[];n=max(9,int((end-t)*4))
                for j in range(n):
                    k0=j/(n-1);u=t+(end-t)*k0
                    band=width*(.19+.81*sin(pi*k0)**.57)*rng.uniform(1-irreg,1+.34*irreg)
                    p=z+irreg*.057*sin(k0*5.3)+rng.uniform(-.02,.02)*irreg
                    rows.append([point(u,p-band,ht-.061),point(u,p-band*.91,ht+.026),point(u,p+band*.91,ht+.024),point(u,p+band,ht-.061)])
                q.loft(rows,mat)
            for a0,a1 in [(-311,-290),(-288,-269),(-266,-246),(-244,-230),(-226,-208),(-190,-178),(-171,-147),(-142,-115),(-110,-92),(-84,-64)]:
                x1=a0+rng.uniform(.5,2);x2=a1-rng.uniform(.6,2)
                stripe(x1,x2,4.11,.697,.112,'s',.43)
                stripe(x1+1,x2,-4.11,.691,.078,'t',.55)
            if sg==1:
                # Replace coating only around the working shoe. Impact abrasion concentrated along its contact edge.
                stripe(-261.67,-257.66,0,.173,2.04,'r',.068)
                stripe(-256.21,-248.24,-1.72,.164,.231,'p',.692)
                stripe(-255.92,-250.15,-1.682,.185,.072,'s',.828)
                for j in range(12):
                    a=rng.uniform(-256,-247.9)
                    stripe(a,a+rng.uniform(.33,1.24),rng.uniform(-2.29,-1.55),.171,.076,'s' if j%3==1 else 'n',.84)
                for t in (-263.,-245.9):
                    p=point(t,0,.12)
                    G=basis(Y,Z,X)
                    k=Kit('01',p,G)
                    k.box((0,0,.197),(.71,4.92,.48),'g')
                    for z in [-1.87,0,1.87]:k.bolt((0,z,.43),Z,.15)
                    k.emit('限位板 · '+str(level)+' / '+str(t))
            q.emit(('右' if sg>0 else '左')+str(level)+' 导轨与防撞条 · 不连续接触抛光')
def hinge():
    for sg in [-1,1]:
        for j,y,z in [(1,357,31),(-1,302,-42)]:
            p=V((sg*359.41,y,z));M=basis(Y,Z*j,X*sg)
            k=Kit('01',p,M)
            for i in range(14):
                a=i*tau/14
                if 1.5*pi-.59<a<1.5*pi+.69:continue
                # Wear arcs ride the original tiled outer race. Leave the open sectors clear.
                for rr,t,mat in [(18.37,.22,'s'),(20.873,.108,'a')]:
                    arc(k,(0,0,1.008),I,rr,rr+t,.106,mat,a+.023,a+.422,14)
                if i%4 in (1,2):
                    arc(k,(0,0,1.046),I,18.744,18.843,.071,'p',a+.046,a+.306,12)
                if i==(1 if sg==1 else 4):
                    arc(k,(0,0,1.015),I,18.51,20.76,.24,'f',a+.129,a+.318,10)
                    arc(k,(0,0,1.212),I,19.41,19.918,.116,'y',a+.14,a+.193,6)
                for g in [.094,.35]:
                    h=a+g;u=V((19.63*cos(h),19.63*sin(h),1.03))
                    for v in [.037,.128]:arc(k,u,I,.49+v,.544+v,.108,'p' if v<.1 else 's',g*6,g*6+3.82,20)
            k.emit('轴瓦 · 旋转磨痕与替换片 '+str(sg)+' '+str(j))
def mother():
    track();hinge()
    bay=find('01','舱盖与卷盘')
    def local(index,n):return sum([bay.matrix_local@v.co for v in bay.data.vertices[index:index+n]],V())/n
    q=Kit('01')
    for i,x in enumerate((5536,5808)):
        p=local(x,48)
        for sg in [-1,1]:
            M=basis(X,Z,sg*Y)
            arc(q,p+Y*sg*.719,M,.157,.409,.137,'t')
            ringwear(q,p+Y*sg*.849,M,.285,.077,i*19+sg,9,.027)
            q.rod(p+Y*sg*.781,p+Y*sg*.913,.161,'c',8)
        for j in [-1,1]:q.ring(p+Y*(j*.543),Y,.331,.049,'a')
    for i in (6336,7560):
        p=local(i,24);ringwear(q,p+Z*.108,I,.452,.13,i,14,.043)
        for j in range(3):
            a=(j*2.16+.42)
            arc(q,p+Z*.043,I,.571,.695,.111,'s' if j==2 else 'p',a,a+.721,13)
    for i in [4776,4924,5072]:
        p=local(i,48)+X*.346
        q.ring(p,X,.516,.039,'s');q.ring(p-X*.148,X,.53,.041,'c')
    # Resurfaced hinge barrel, overhauled locking tags and an old rubbed edge on the tool drum.
    p=local(10240,192);M=basis(X,Y,Z)
    p.z+=.122
    for j in range(7):arc(q,p,I,1.827,1.889,.097,'s' if j%2 else 'p',.211+j*.911,.623+j*.911,11)
    q.emit('舱盖铰链 · 插拔接触与铰销氧化')
    jet=find('01','分瓣陶瓷环')
    for name in ['烧蚀灰','氧化覆层']:
        i=jet.data.materials.find(name)
        if i!=-1:jet.data.materials[i]=palette['e' if name=='氧化覆层' else 'h']
    for sg in [-1,1]:
        for col in (169,202):
            for row in (-12,12):
                coords=np.array([tuple(jet.matrix_local@v.co) for v in jet.data.vertices])
                local=coords[(abs(coords[:,0]-sg*col)<13)&(abs(coords[:,2]-row)<11.99)]
                e=Kit('01',(sg*col,float(local[:,1].min())+.06,row),basis(X,Z,-Y))
                for j in range(24):
                    a=j*tau/24;idx=(j+sg+row//12+col)%24
                    m='a' if idx==3 else ('e' if idx<8 else ('h' if idx<16 else 'g'))
                    arc(e,(0,0,-1.21),I,8.314,10.846,1.424,m,a+.008,a+.25,7)
                    arc(e,(0,0,.151),I,8.743,9.21,.19,'i' if idx==3 else ('c' if j%4 else 't'),a+.021,a+.238,6)
                    e.bolt((10.104*cos(a+.131),10.104*sin(a+.131),.218),Z,.143)
                e.emit('热区 · 分瓣喷口唇缘 '+str(sg*col)+' / '+str(row))
    lowpower('01',.51)
    r['B50']='导轨、翼根、插接件和陶瓷尾环分区维护'
