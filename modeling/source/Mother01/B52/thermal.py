from mechanics import *
def cooling(k):
    q=find(k,'高开度散热' if k=='14' else '待机百叶')
    W,H,N=(34.9,19.84,9) if k=='14' else (25.1,14.12,12)
    step=.723*H/N;span=W*.413
    # Use the panel's true local axes and both banks of original shaft centres.
    p=[v.co.copy() for v in q.data.vertices]
    U=(p[129]-p[128]).normalized();Vv=(p[131]-p[130]).normalized();normal=U.cross(Vv)
    A=basis(U,Vv,normal)
    assert A.determinant()>.999
    drops=[]
    for bank in range(2):
        st=128+bank*(N+3)*32
        center=sum(p[st:st+32],V((0,0,0)))/32
        assert (p[st+1]-p[st]).length>.8*span
        drops.append((st+32,st+32*(N+1)))
        H0=.11+step*.504+.044
        hub=node(k,'散热轴列 '+str(bank),q,center,A)
        kit=Kit(k)
        for sg in [-1,1]:
            kit.box((sg*span*.483,0,H0*.49),(.029*span,N*step+.07,H0+.15),'t',.058)
            kit.box((sg*span*.483,0,H0+.086),(.02*span,N*step-.13,.063),'s',.036)
            for j in range(N):
                y=(j-(N-1)*.5)*step
                kit.bolt((sg*.483*span,y,H0+.127),Z,.067)
        for j in range(N-1):
            kit.rod((-.443*span,(j+.5-N*.5+.5)*step,.174),(.443*span,(j+1-N*.5)*step,.174),.066,'h' if j%4 else 'c')
        kit.box((span*.407,-step*N*.511,H0*.5),(span*.114,.46,H0),'g')
        seq=[(1,.24),(540,2.94),(900,2.91),(1280,.44),(2161,.37),(2190+bank*25,3.51),(2278+bank*24,2.18),(2340,.39)]
        name=k+'bank'+str(bank)
        led(name,'热控指示 '+k+str(bank),(1,.465,.081),seq)
        kit.box((span*.407,-step*N*.511,H0),(.087*span,.246,.084),name)
        finish(kit,'轴承座和散热芯 '+str(bank+1),hub)
        for j in range(N):
            y=(j-(N-1)*.5)*step
            pivot=node(k,'叶轴 %d-%02d'%(bank,j),hub,(0,y,H0))
            plate=Kit(k)
            plate.rod((-.49*span,0,0),(.49*span,0,0),.104,'g',16)
            plate.box((0,0,0),(.929*span,.86*step,.127),'a' if k=='14' else 'g',.079)
            plate.box((0,-.388*step,.067),(.917*span,.071*step,.052),'s')
            for sg in [-1,1]:
                plate.rod((sg*.432*span,0,0),(sg*.463*span,0,0),.148,'c' if j%4==bank else 't',12)
                plate.box((sg*.391*span,.14*step,.068),(.042*span,.347*step,.031),'u' if j==bank+3 else 't')
            finish(plate,'热控活动叶 %d-%02d'%(bank,j),pivot)
            delay=bank*(22 if k=='14' else 38)+j*1.7
            seq=[(1,13),(475,13),(720,71),(1120,53),(1540,24),(2095,10),(2165,10),(2285,72),(2580,66)] if k=='14' else [(1,23),(508,12),(570,12),(830,49),(980,51),(1300,19),(1890,27),(2320,35),(2580,18)]
            program(pivot,'rotation_euler',[(f+delay,(radians(a),0,0)) for f,a in seq])
    trim(q,drops)
    q['B52 叶片数']=N*2;ships[k]['B52']='双列热控 · 错时调节'
