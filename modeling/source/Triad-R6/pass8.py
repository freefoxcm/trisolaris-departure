from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r7'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('shaders').replace("(.024,1),(.076,.701),(.158,.261),(.341,.052)","(.043,.914),(.119,.719),(.202,.332),(.395,.062)").replace("[(1,.14,.008),(1,.051,.006),(.014,.287,.984)]","[(1,.182,.022),(.789,.152,.043),(.014,.319,.938)]").replace("[(1,.614,.21),(1,.413,.094),(.314,.884,1)]","[(1,.438,.068),(1,.341,.073),(.139,.651,1)]").replace("(1,.173,.006)","(1,.225,.031)").replace("g.add(.61,g.mul(peak,17.53))","g.add([.55,.317,.451][i],g.mul(peak,[10.71,11.22,11.36][i]))")
put('shaders',s)
s=get('effects').replace("f+ph+.526","f+ph+[.316,.27,.316][i]").replace("(.12+.88*(.5+.5*cos","(.103+.897*(.5+.5*cos")
s=s.replace("x,y,z=m((left+right)*.5);lamp((x,y,z+.58),.759*(y-45)/59-.16,7.9)","""for a0 in (.22,.78):
     x,y,z=m(left+(right-left)*a0);lamp((x,y,z+.364),.759*(y-45)/59+.028*d,17.26)""")
s=s.replace("g.arc(x,y+.018,z,2.476,tau*(j+.081)/8,tau*(j+.912)/8,phase,.407,.087)","""if j not in (1,5):
       g.arc(x,y-.031,z,2.409,tau*(j+.109)/8,tau*(j+.828)/8,phase,.337 if j%2 else .472,.131)""")
s=s.replace("phase+.038,.377,.081","phase+.038,.303,.118").replace("lamp((x,y-.816,z),.48+.109*a*d+.079*h,7.21)","""lamp((x+.748*a,y-.869,z+.49*h),.495+.109*a*d+.079*h+.032*d,23.53)""")
s=s.replace("    for j in range(9):\n     ys=","""    for yy in [52.6,60.8,69.3]:
     p=V(mark(yy));p.z+=.42;lamp(p,.62*(yy-49)/25-.08+.028*d,7.44)
    for j in range(9):
     ys=""")
s=s.replace("for y,x,z in path[:-1]:lamp((d*x,y,z+1.67),.783*(y-14)/(46+5*t)-.15,11)","""for j in range(3):
    for q in (.24,.76):
     y,x,z=V(path[j]).lerp(V(path[j+1]),q)
     lamp((d*x,y,z+1.721),.783*(y-14)/(46+5*t)+.028*d,25.87)""")
s=s.replace("g.wire(ps,.207,.109","g.wire(ps,.228,.136")
put('effects',s)
