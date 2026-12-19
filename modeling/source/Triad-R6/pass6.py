from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r5'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('shaders').replace("g.mul(1.38,u","g.mul(.801,u").replace("g.mul(f,.857","g.mul(f,.637").replace("g.mul(.847,f","g.mul(.642,f")
s=s.replace('g.mul(u,1.98)','g.mul(u,1.13)').replace('g.mul(core,1.161),g.mul(mist,.153)','g.mul(core,.873),g.mul(mist,.236)')
s=s.replace(" strength=g.mul(breakup,", """ velvet=g.mul(g.math('EXPONENT',g.mul(-6.85,g.add(g.sq(x),g.sq(z)))),g.math('EXPONENT',g.mul(-18.26,u)),.91)
 strength=g.mul(breakup,""")
s=s.replace(" col=g.ramp(g.add", """ strength=g.add(strength,g.mul(velvet,g.adjust('核心辉光') if False else g.nothing,1/scale))
 col=g.ramp(g.add""".replace("g.adjust('核心辉光') if False else g.nothing","g.nt.nodes['尾焰亮度'].outputs[0]"))
s=s.replace('g.mul(.084,wave)','g.mul(.062,wave)')
put('shaders',s)
s=get('effects').replace('r*r*4.34,r*.42','r*r*1.97,r*.56').replace("r*r*14.1,r*.86","r*r*9.43,r*.87")
s=s.replace(" if i==2 and abs(x)>60:",""" light(name+' · 护环冷光',col,root,(x+(.8 if num%2 else -.8)*r,y-1.14*r,z+r*.77),(.086,.344,.87),r*r*6.1,r*.35,scale,num*.79,'jet')
 if i==2 and abs(x)>60:""")
s=s.replace("   col=b.data.collections.new","""   if i==2:
    cool=next(m for m in b.data.materials if m.name.strip().startswith('TRI') and m.name.endswith('cobalt'))
    for part in ([o] if fleet else o.children):
     if part.type!='MESH':continue
     me=part.data
     slots=[j for j,m in enumerate(me.materials) if m.name.split()[-1] in ('ice','cold','blue','hot','low')]
     if not slots:continue
     if cool.name not in me.materials:me.materials.append(cool)
     dark=me.materials.find(cool.name)
     for face in me.polygons:
      if face.material_index not in slots:continue
      xx,yy,zz=face.center
      for px,py,pz,r,l in ports(i,t):
       if py-.32*r<yy<py+.26*r and (xx-px)**2+(zz-pz)**2<(.712*r)**2:
        face.material_index=dark
     me.update()
   col=b.data.collections.new""")
put('effects',s)
s=get('render').replace("=.324;n.inputs['Threshold'].default_value=2.12","=.26;n.inputs['Threshold'].default_value=2.31").replace("'反向',799","'反向',820")
put('render',s)
