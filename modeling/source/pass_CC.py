selection=["close","bow"]
import bmesh
class Panels:
 def __init__(self,o=mother,zone='06'):
  self.o=o;self.bm=bmesh.new();self.bm.from_mesh(o.data)
  self.layer=self.bm.verts.layers.deform.active
  self.zone=next((g.index for g in o.vertex_groups if g.name.startswith(zone)),None)
 def vertex(self,xyz):
  v=self.bm.verts.new(xyz)
  if self.zone!=None and self.layer is not None:v[self.layer][self.zone]=1.
  return v
 def face(self,points,mat):
  f=self.bm.faces.new(points);f.material_index=mat
 def shell(self,rows,mat,edge=None):
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for i in range(len(vs)):
     self.face((last[i-1],last[i],vs[i],vs[i-1]),edge if edge!=None and k in (1,len(rows)-1) else mat)
   else:self.face(vs[::-1],mat)
   last=vs
  self.face(last,mat)
 def panel(self,x,y,z,wx,wy,h,mat,c=.55,bev=.106,edge=None,axis=None):
  # Half extents in the XY plane, lower height at z.
  cham=min(wx*.68,wy*.68,c);r=min(bev,h*.35,cham*.5)
  rows=[]
  for lift,cut in [(0,r),(r,0),(h-r,0),(h,r)]:
   X,Y,k=wx-cut,wy-cut,cham-.48*cut
   row=[(x+u,y+v,z+lift) for u,v in [(X,-Y+k),(X,Y-k),(X-k,Y),(-X+k,Y),(-X,Y-k),(-X,-Y+k),(-X+k,-Y),(X-k,-Y)]]
   rows.append([axis(*p) for p in row] if axis else row)
  self.shell(rows,mat,edge)
 def strut(self,start,end,r,mat,n=8):
  u=Vector(start);v=Vector(end);d=(v-u).normalized();a=d.orthogonal().normalized();e=d.cross(a)
  self.shell([[p+r*(cos(tau*j/n)*a+sin(tau*j/n)*e) for j in range(n)] for p in (u,v)],mat)
 def finish(self):
  self.bm.normal_update();self.bm.to_mesh(self.o.data);self.bm.free();self.o.data.update()
def cap_material(mat,name,c,m,rough):
 x=mat.copy();x.name=name;tree=x.node_tree;q=bs(x)
 for k in ('Base Color','Metallic','Roughness','Normal'):
  for wire in list(q[k].links):tree.links.remove(wire)
 q['Base Color'].default_value=(*c,1);q['Metallic'].default_value=m;q['Roughness'].default_value=rough
 mother.data.materials.append(x)
 return len(mother.data.materials)-1

def soften(mt,radius):
 tree=mt.node_tree;q=bs(mt);n=tree.nodes.new('ShaderNodeBevel');n.samples=4
 n.inputs['Radius'].default_value=radius*S
 if q['Normal'].is_linked:tree.links.new(q['Normal'].links[0].from_socket,n.inputs['Normal'])
 tree.links.new(n.outputs[0],q['Normal'])
for slot,scale0 in [(13,.099),(24,.154),(25,.194),(9,.082)]:
 soften(mother.data.materials[slot],scale0)
s.cycles.filter_width=1.73
for ob in s.objects:
 if ob.name.startswith('Strike') and ob.type=='MESH':
  for idx in (0,8,13):
   m=ob.data.materials[idx].copy();ob.data.materials[idx]=m
   q=bs(m);q['Metallic'].default_value*=.72;q['Specular IOR Level'].default_value=.27
   node=m.node_tree.nodes.new('ShaderNodeMath');node.operation='MAXIMUM';node.inputs[1].default_value=.438
   m.node_tree.links.new(q['Roughness'].links[0].from_socket,node.inputs[0]);m.node_tree.links.new(node.outputs[0],q['Roughness'])
def bow_sites():
 part=Panels(zone='07');P=part.panel
 # Servicing trenches, discontinuous covers, contrasting bare frames.
 for side,items in ((1,[(151,930,11,15),(52,1003,8,16),(110,1036,26,6)]),(-1,[(85,927,18,10),(178,966,9,22),(124,1029,22,7)])):
  for j,(u,y,w,h) in enumerate(items):
   x=side*u
   P(x,y,75.52,w,h,.59,9,1.8,.2)
   P(x,y,76.073,w-.59,h-.59,.25,34,1.53)
   if j==1:
    for r in range(6):P(x,y-h+3.7+r*(2*h-5)/6,76.27,w-2.2,1.04,.89,24 if r%3 else 3,.45,.14)
   else:
    for d in (-1,1):
     P(x+d*(w*.48),y,76.2,w*.448,h-1.39,.68,30 if j==2 else 33 if d<0 else 32,1.1,.17,8)
     for ry in (-1,1):P(x+d*(w-2.47),y+ry*(h-2.91),76.86,.57,.89,.17,41,.21)
  for y0 in ([911,966,1012] if side==1 else [925,975,1019]):
   for shift in [-2.3,0,2.3]:P(side*177,y0+shift,75.7,4.4,.442,.4,31,.25)
 part.finish()
bow_sites()
# end CC
