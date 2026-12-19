"""Project the actual deck and raised components for self shading and wear masks."""
import numpy as np
from pathlib import Path
def hull(ctx,gl,S):
 verts="""#version 330
 in vec3 pos;
 in vec4 color;
 out float paint;
 void main(){
  gl_Position=vec4(pos.x/448.,(pos.y-448.)/672.,-pos.z/320.,1.);
  paint=dot(color.rgb,vec3(.25,.6,.15));
 }"""
 fs="""#version 330
 in float paint;
 layout(location=0) out vec2 field;
 void main(){field=vec2((.5-gl_FragCoord.z)*640.,paint);}
 """
 program=ctx.program(vertex_shader=verts,fragment_shader=fs)
 raw=ctx.buffer(Path('beacon/Mothership_0.bin').read_bytes())
 vao=ctx.vertex_array(program,[(raw,'3f 12x 4f','pos','color')])
 size=(4096,6144)
 tex=ctx.texture(size,2,dtype='f4')
 tex.repeat_x=tex.repeat_y=False
 z=ctx.depth_renderbuffer(size)
 fb=ctx.framebuffer([tex],z);fb.use();fb.clear(-320.,0.,0.,0.,depth=1.)
 ctx.enable(gl.DEPTH_TEST);vao.render();ctx.disable(gl.DEPTH_TEST)
 fb.release();z.release();raw.release();vao.release();program.release()
 tex.use(11);S['hullDepth']=11
 return tex
