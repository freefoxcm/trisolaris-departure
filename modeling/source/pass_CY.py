picks=[4,7,6]
def finish_casing(i):
 p=Plating(i);B=p.spine;P=p.panel
 if i in ESCORT_W:
  center=17.3 if i in (2,11) else 14.7
  scale=[1,.94,.91,1.025][(i-1)%4]
  for d in [-1,1]:
   # The outboard shell intersects the deck along the full length of the skirt.
   B([(center+t,d*x*scale,z,w,h) for t,x,z,w,h in [(-25,10.6,9,3.86,1.02),(-20,12.46,10.16,4.49,1.87),(-12,13.21,10.27,4.83,2.18),(-6,13.36,10.1,4.76,2.23),(5,12.54,9.51,4.38,2.36),(13.71,11.43,9.36,4.19,2.03),(18.61,10.35,9.34,3.38,1.54),(22.17,8.7,9.1,2.28,.78)]],8,.64,25)
   # Visually key the sloping edge to the cladding.
   B([(center+t,d*x*scale,z,w,h) for t,x,z,w,h in [(-13.8,15.11,11.22,2.74,.52),(-8.52,15.19,11.31,3.25,.67),(3.41,14.21,11.08,2.98,.78),(9.24,13.62,10.94,2.16,.57),(16.4,12.41,10.56,1.31,.39)]],25,.42,9)
   for j in [0,1,2]:
    x=d*(15.12*scale+3.11-.27*j)
    P(x,center-8+j*3.27,10.37,.38,.53,1.37,21 if j==1 else 24,.24,.119)
   # Irregular maintenance recess on the rear facet
   def rear(u,v,h):return (-u,center-18.2+v*.645-h,17.91+v+h*.62)
   P(d*5.22,1.81,-.03,3.08,1.11,.37,9,.46,.09,0,axis=rear)
   P(d*5.22,1.81,.298,2.69,.84,.173,24,.31,.046,axis=rear)
  # Wrist of the deck cover is panelled in the same ivory as the hull.
  def front(u,t,h):return (u,center+21.34-t*6.57+h*.62,17.69+t*4.18+h*.8)
  P(0,.51,.09,.79,.322,.13,9,.139,.052,axis=front)
  P(0,.52,.21,.39,.159,.051,32,.07,.017,axis=front)
 else:
  # Continuous raked transition from the dorsal cover to the unbroken wedge.
  def slope(x,t):return 18.34-.326*(t-8)
  def ramp(x,t,h):return (x,t,slope(x,t)+h)
  p.lid([(-7.4,5.83),(7.4,5.83),(9.22,10.08),(7.62,15.93),(5.25,19.73),(-5.25,19.73),(-7.62,15.93),(-9.22,10.08)],lambda x,y:slope(x,y)-1.85,1.94,25,9,.164)
  p.lid([(-5.78,7.28),(5.78,7.28),(6.45,11.24),(5.39,15.71),(3.85,17.76),(-3.85,17.76),(-5.39,15.71),(-6.45,11.24)],lambda x,y:slope(x,y)+.033,.335,0,21,.081)
  P(0,11.9,.31,3.51,2.41,.197,9,.71,.062,axis=ramp)
  for n in range(4):P(0,10.34+n*1.036,.473,2.74,.27,.133,21 if n!=2 else 3,.16,.037,axis=ramp)
  for d in (-1,1):
   P(d*4.58,11.65,.325,.316,2.52,.184,34,.17,.043,axis=ramp)
   for u in [-1,1]:P(d*4.58,11.65+u*1.76,.486,.24,.27,.126,21,.118,.029,axis=ramp)
  # Chamfered inserts at both roots, fitted to the external fold.
  wt=[26.84,28.8,21.17][(i-5)%9]
  for d in (-1,1):
   B([(t,d*x*wt,z,w,h) for t,x,z,w,h in [(-11,.65,6.15,3.72,.67),(-4,.755,8.01,4.62,2.02),(4.51,.797,9.58,4.38,1.87),(8,.797,9.31,3.95,1.47),(13,.791,8.62,2.84,.69)]],8,.63,25)
   for j in range(3):
    P(d*wt*.794,2.92+j*1.3,11.21,2.07,.37,.51,25 if j!=0 else 3,.25,.11)
 p.finish()
 # Restrict wide silver peaks, retain the original ID livery.
 for slot in (0,13,24,8,21):
  ob=vessels[i];mt=ob.data.materials[slot].copy();ob.data.materials[slot]=mt;nt=mt.node_tree;ln=nt.links.new
  q=bs(mt);q['Specular IOR Level'].default_value=.224
  r=q['Roughness']
  if r.is_linked:
   a=nt.nodes.new('ShaderNodeMapRange');a.inputs[1].default_value=.21;a.inputs[2].default_value=.79;a.inputs[3].default_value=.397 if slot!=21 else .35;a.inputs[4].default_value=.547
   ln(r.links[0].from_socket,a.inputs[0]);ln(a.outputs[0],r)
  else:r.default_value=.456
  for node in nt.nodes:
   if node.bl_idname=='ShaderNodeBump':node.inputs['Strength'].default_value*=.56
  ramp=nt.nodes.new('ShaderNodeMixRGB');ramp.inputs[0].default_value=.122 if slot!=13 else .228;ramp.inputs[2].default_value=(.12,.141,.154,1)
  base=q['Base Color']
  if base.is_linked:ln(base.links[0].from_socket,ramp.inputs[1])
  else:ramp.inputs[1].default_value=base.default_value
  ln(ramp.outputs[0],base)
for wi in ATTACK_W+ESCORT_W:finish_casing(wi)
s['美术说明']='三体舰队 · 整体楔形舰艏、带斜面嵌板的封闭舰背外罩。原有舰号、编队和摄影机保持不变。'
# end CY
