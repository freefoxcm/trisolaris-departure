"""B37. Build directional roughness and local depth maps from the B36 geometry."""
from pathlib import Path
import numpy as np
d=Path(__file__).absolute().parent
def patina():
 rng=np.random.default_rng(375)
 n=2048
 # Anisotropic rolling marks spanning three scales, plus multiscale surface roughness.
 def field(ax,ay):
  grain=rng.standard_normal((n,n)).astype('f')
  freq=lambda f:np.fft.fftfreq(n).astype('f')*f
  power=np.exp(-(freq(ax)[None,:]**2+freq(ay)[:,None]**2))
  z=np.fft.ifft2(np.fft.fft2(grain)*power).real
  return z/(z.std()+1e-7)
 brush=field(190,2.6)+.63*field(72,5)+.46*field(560,12)
 fog=field(270,132)+.64*field(55,36)+.44*field(13,12)+.25*field(3,3)
 grain=field(7,8)+.59*field(32,16)+.61*field(3,2)
 score=np.zeros_like(fog)
 for j in range(10800):
  x,y=rng.uniform(0,n,2)
  m=int(6+min(280,rng.exponential(33)))
  a=rng.normal(0,.26) if j%3 else rng.uniform(-3.14,3.14)
  s=np.arange(m)
  w=rng.uniform(.12,.83)*(np.sin(np.pi*s/m)**.66)
  u=x+s*np.cos(a);v=y+s*np.sin(a)
  for i,k in ((0,0),(0,1),(1,0),(1,1)):
   X=np.floor(u).astype(int)+i;Y=np.floor(v).astype(int)+k
   np.maximum.at(score,(Y%n,X%n),w*(1.-abs(u-X))*(1.-abs(v-Y)))
 raw=np.stack([.5+.15*brush,.5+.147*fog,score,.5+.147*grain],axis=-1)
 np.save(d/'grain.npy',np.uint8(np.clip(raw*255.,0,255)))
def maps(ctx,gl,S,texture):
 tex=texture(np.load(d/'grain.npy'))
 tex.anisotropy=8.
 vert="""#version 330
 in vec3 xyz;
 uniform mat3 basis;
 uniform vec3 coverage;
 void main(){
  vec3 p=basis*(xyz-vec3(378.,182.,101.));
  gl_Position=vec4(p/coverage,1.);
 }"""
 shader=ctx.program(vertex_shader=vert,fragment_shader='#version 330\nvoid main(){}')
 g=np.load(d.parent/'voyage36/assembly.npy')
 buf=ctx.buffer(np.ascontiguousarray(g[:,:,:3]).tobytes())
 obj=ctx.vertex_array(shader,[(buf,'3f','xyz')])
 lights=[(-.412,.867,.311),(.73,.42,.54),(0.,0.,1.)]
 depth=[]
 ctx.enable(gl.DEPTH_TEST)
 for i,direction in enumerate(lights):
  unit=lambda v:v/np.linalg.norm(v)
  z=unit(np.array(direction))
  x=unit(np.cross([0,0,1],z)) if i!=2 else np.array([1,0,0])
  y=np.cross(z,x)
  size=(4096,2048) if i!=2 else (4096,4096)
  cov=np.array([34,16 if i!=2 else 30,64])
  basis=np.array([x,y,-z])
  shader['basis'].write(basis.T.astype('f').tobytes())
  shader['coverage']=tuple(cov)
  S['lit'+str(i)].write((basis/cov[:,None]).T.astype('f').tobytes())
  dp=ctx.depth_texture(size)
  dp.repeat_x=dp.repeat_y=False
  if i==2:dp.compare_func=''
  fb=ctx.framebuffer(depth_attachment=dp);fb.use();fb.clear(depth=1.)
  obj.render()
  depth.append(dp);fb.release()
 obj.release();buf.release();shader.release()
 for i,(m,key) in enumerate(zip([tex,*depth],['grain','keyDepth','rimDepth','heightDepth'])):
  m.use(7+i);S[key]=7+i
 ctx.disable(gl.DEPTH_TEST)
 return tex,depth
if __name__=='__main__':patina()
