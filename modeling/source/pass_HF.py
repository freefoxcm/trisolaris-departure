picks=[20,21,120]
class ArrayTrim(Fold):
 def trim(self,i):
  self.zone=0;P=self.panel;mid=-7 if i==19 else -9
  # The bar across the former circular tower is no longer required.
  drop=[]
  for vv,a,c in gparts(self):
   if len(vv)==16 and a[2]<-90 and c[2]>90:drop.extend(vv)
  assert len(drop)==16,len(drop)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  # Shallow segmented receiver trays between rear circumferential rails.
  for k in range(8):
   a=k*pi/4
   def strip(t0,t1,r0,r1,lo,hi,slot):
    rows=[]
    for ix in range(11):
     t=a+t0+(t1-t0)*ix/10
     rows.append([(r*cos(t),mid-y,r*sin(t)) for r,y in [(r0,lo),(r0,hi-.21),(r0+.21,hi),(r1-.21,hi),(r1,hi-.21),(r1,lo)]])
    self.shell(rows,slot,9)
   for j,(x,z) in enumerate([(-.361,-.193),(-.185,.052),(.061,.196),(.206,.357)]):
    strip(x,z,78.71,90.38,6.65,7.87,47 if (j+k)%3 else 50)
    strip(x+.008,z-.008,79.32,89.73,7.73,8.16,9)
    strip(x+.014,z-.014,79.94,89.15,8.06,8.47,50 if j!=2 else (53 if k%2==0 else 48))
    if j in (1,2):
     for q in range(3):
      strip(x+.025+q*.026,x+.039+q*.026,81.33,87.87,8.32,8.73,47 if j==1 else 51)
   for j in (-1,1):
    strip(.355*j-.008,.355*j+.008,79.24,90.34,7.07,8.67,51)
  # Gussets, short cover plates and seam inserts on all four tapered yokes.
  for d in (-1,1):
   for k in (-1,1):
    start=Vector((d*(21.6 if k>0 else 17.1),mid,k*(9.62 if k>0 else 14.1)))
    phi=radians(45 if k>0 else 56)
    end=Vector((d*76.9*cos(phi),mid,k*76.9*sin(phi)))
    length=(end-start).length
    u=(end-start).normalized();v=Vector((0,1,0));w=u.cross(v)
    for side in (-1,1):
     def base(t,j,h):return start+u*t+v*side*(15.1-.5538*(t-2.3)+h)-w*side*j
     P(5.8,0,-1.71,3.32,4.06,2.12,9,.8,.138,47,axis=base)
     P(5.8,0,.29,2.94,3.61,.46,47,.69,.113,9,axis=base)
     for n in (-1,1):P(6.21,n*2.31,.67,1.89,.46,.26,25,.24,.061,9,axis=base)
     def band(t,j,h):return start+u*t+v*side*(5.76-1.55*(t-15.3)/(length-26.4)+h)-w*side*j
     for t,m in [(17.45,47),(20.64,53 if k>0 else 50),(length-14,51)]:
      P(t,0,-.51,1.29,3.04,1.23,m,.43,.104,9,axis=band)
     for q in range(3):
      P(length/2+1.25+2.19*q,0,.29,.82,.71,.27,47,.22,.049,9,axis=band)
  mat=self.o.data.materials[-1];q=bs(mat);nt=mat.node_tree
  ramp=q['Emission Color'].links[0].from_node
  old=ramp.inputs[0].links[0].from_socket
  tex=nt.nodes.new('ShaderNodeTexCoord')
  grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=.88;grain.inputs['Detail'].default_value=3.5
  nt.links.new(tex.outputs['Object'],grain.inputs[0])
  remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs[3].default_value=-.104;remap.inputs[4].default_value=.27
  nt.links.new(grain.outputs[0],remap.inputs[0])
  add=nt.nodes.new('ShaderNodeMath');add.operation='ADD'
  nt.links.new(old,add.inputs[0]);nt.links.new(remap.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],ramp.inputs[0])
  self.finish()
for hi in (19,20):ArrayTrim(hi).trim(hi)
s['修订说明']='三体舰队 · 20、21 号预警舰，竖直环绕雷达与双喷口。'
# end HF
