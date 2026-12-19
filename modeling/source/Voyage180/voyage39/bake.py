"""Bake unlit surface properties only. The BSDF and lighting stay live in Blender."""
from pathlib import Path
import os,sys,json,numpy as np
from PIL import Image
d=Path(__file__).resolve().parent
os.chdir(d.parent)
sys.path.insert(0, 'voyage38')
import moderngl as gl,atlas
ctx=gl.create_standalone_context()
s=Path('voyage37/finish.glsl').read_text(encoding='utf-8-sig')
a=Path('voyage38/armor.glsl').read_text(encoding='utf-8-sig')
vert="""#version 330
out vec2 xy;
void main(){xy=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(xy*2.-1.,0,1);}"""
base="""#version 330
in vec2 xy;
layout(location=0)out vec4 color;
layout(location=1)out vec4 prop;
uniform sampler2D grain;
vec3 local;
"""+s[:s.index('uniform sampler2D grain')]
def tex(im,slot):
 t=ctx.texture(im.shape[:2][::-1],im.shape[2],im.tobytes())
 t.build_mipmaps();t.anisotropy=8.;t.use(slot);return t
g=tex(np.load('voyage37/grain.npy'),1)
noise=tex(np.random.default_rng(82301).integers(0,256,(1024,1024,4),dtype='uint8'),2)
def draw(name,size,frag):
 p=ctx.program(vertex_shader=vert,fragment_shader=base+frag)
 if 'hullDepth' in p:height=atlas.hull(ctx,gl,p)
 if 'grain' in p:p['grain']=1;g.use(1)
 if 'micro' in p:p['micro']=2;noise.use(2)
 fb=ctx.framebuffer([ctx.texture(size,4) for _ in range(2)])
 fb.use();fb.clear();ctx.vertex_array(p,[]).render(vertices=3)
 for k,suffix in enumerate(['-Color','-RMH']):
  im=Image.frombytes('RGB',size,fb.read(attachment=k,components=3,alignment=1),'raw','RGB',0,-1)
  im.save(d/(name+suffix+'.png'),compress_level=1)
 print(name,ctx.error,flush=True)
 fb.release()
armor=a[:a.index('vec3 armor38')]+"""
void main(){
 bool side=xy.y>=.75;
 vec2 planar=vec2(xy.x,xy.y/.75);
 local=vec3((planar-.5)*vec2(896.,1344.)+vec2(0,448),textureLod(hullDepth,planar,0.).r);
 if(side)local=vec3(0.,xy.x*1344.-224.,(xy.y-.75)*2560.-320.);
 vec3 n=side?vec3(1,0,0):vec3(0,0,1);
 vec3 base=vec3(.61);
"""+a[a.index(' float upper='):a.index(' vec3 finish=')]+"""
 vec3 shade=albedo;
"""+a[a.index(' float rimMask='):a.index(' vec3 keyDir=')]+"""
 float fastener=length(d-vec2(1.24,1.09));
 float rivet=line38(abs(fastener-.32),.2,af)*microVis;
 shade*=1.-.44*rivet;
 shade*=1.-.43*scrape;
 color=vec4(shade+vec3(.055*ridge+.085*scuff),1);
 prop=vec4(film,metallic,.58+.15*mill+.036*(j-.5)-.37*gasket-.1*edge+.084*ridge-.22*rivet-.095*scrape,1);
}"""
draw('Armor',(3584,7168),armor)
plate="""
void main(){
 local=vec3(xy*vec2(112.,72.)+vec2(294.,155.),101.96668);
 vec3 n=vec3(0,0,1); float em=28.;
 vec3 q=local-vec3(390.,192.45,101.96668);
"""+s[s.index(' vec2 uv=local.xy'):s.index(' vec2 bump=')]+s[s.index('  vec2 cell='):s.index('  vec3 normalD=')]+"""
 vec3 c=albedo+vec3(.06*abrasion);
"""+s[s.index('  float cham='):s.index('   c*=.44+.56*smoothstep(-.04,.31,casing);')]+"""
 }
 color=vec4(c,1);
 prop=vec4(deckR,.84+.13*wear-.57*line,.56+.09*brush+.09*fleck-.37*seam-.1*shade+.073*lip-.19*studs-.13*(1.-smoothstep(-.08,.022+aa,notch)),1);
}"""
draw('Deck',(4480,2880),plate)
# Unlit, optically patterned emission masks. Reflection is computed in Cycles.
for green in [True,False]:
 f=s[s.index('vec3 beacon37'):s.index(' c*=1.-.35*fres;')]+"""
 return c;
}
void main(){
 bool green="""+('true' if green else 'false')+""";
 vec3 q=vec3((xy-.5)*(green?vec2(2.01,2.68):vec2(2.02,.922)),green?1.282:1.055);
 q.y+=green?1.12:-1.42;
 vec3 c=beacon37(q,vec3(0,0,1),vec3(0,0,1),green);
 color=vec4(c*.25,1.);prop=vec4(0.);
}"""
 draw('Jade' if green else 'Ice',(1024,1024 if green else 512),f)

# The palette and camera calibration for this revision are stored in recipe.json.
