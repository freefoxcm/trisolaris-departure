#version 330
uniform sampler2D tex,st;
uniform mat3 view;
uniform float focal,t; uniform vec4 home,star0,star1,star2;
in vec2 uv;out vec4 color;
void main(){
 vec3 d=normalize(vec3((uv.x-.5)*1.343750000,(uv.y-.5)*.5625,focal)*view);
 vec2 a=vec2(atan(d.x,d.y),asin(d.z));
 vec2 coord=vec2(d.x+.23*d.y,d.z-.24*d.y);
 vec2 g=coord*.27+.5;
 vec4 n=texture(tex,g);vec4 m=texture(tex,(g-.5)*1.72+.47+n.xy*.06);
 float fog=pow(clamp(.85*n.g+.65*m.r-.29,0.,1.),2.);
 float arc=exp(-abs(coord.y-.26*coord.x+.11+.29*(n.r-.5))*6.);
 vec3 c=vec3(.0013,.0031,.007)+vec3(.0055,.017,.031)*fog+arc*(.2+fog)*vec3(.006,.015,.024)*m.b;
 c+=pow(m.g,4.)*vec3(.044,.018,.009)*arc;
 vec3 dots=texture(st,a/vec2(6.2831853,3.14159265)+.5).rgb;
 c+=.58*pow(dots,vec3(2.16));

 vec3 sphere=home.xyz;
 float ang=acos(clamp(dot(d,sphere),-1.,1.)),rad=home.w;
 vec3 arcLight=vec3(0.);
 for(int i=0;i<3;i++){
  vec4 star=i==0?star0:i==1?star1:star2;
  float r=length(d-star.xyz);
  float size=(i==0?.023:i==1?.012:.0075)*(1.-.54*smoothstep(73.,75.,t));
  vec3 col=i==0?vec3(1.,.49,.165):i==1?vec3(.68,.855,1.):vec3(1.,.19,.039);
  float gain=smoothstep(-size*1.35,size*1.45,star.w);
  float disc=1.-smoothstep(size-.00085,size+.00085,r);
  float fringe=.41*exp(-r/(size*1.86))+.042*exp(-r/(size*6.));
  c+=col*(11.*disc+gain*fringe);
  float graze=exp(-abs(star.w)/(size*1.55));
  arcLight+=col*graze*(.56*exp(-r/.062)+1.55*exp(-r/.026));
 }

 vec3 destination=normalize(vec3(-.108,1.,-.05));
 float guide=length(d-destination);
 float tick=.9*t;
 float reply=smoothstep(78.35,83.15,tick)*(1.-smoothstep(93.,99.7,tick));
 float edgeflash=smoothstep(86.7,88.46,tick)*(1.-smoothstep(88.75,90.40,tick));
 float finalBreath=smoothstep(91.15,92.1,tick)*(1.-smoothstep(92.28,94.2,tick));
 float light31=.52*reply+.92*edgeflash+.69*finalBreath;
 vec3 signal31=vec3(1.,.69,.36);
 float filament=exp(-abs(d.z-destination.z)*1210.-abs(d.x-destination.x)*22.);
 c+=signal31*(light31*(2.9*exp(-guide*guide*110000.)+.23*exp(-guide*68.)+.036*exp(-guide*27.))
             +filament*(.56*edgeflash+.075*reply+.32*finalBreath));
 float focus=smoothstep(93.,100.3,t)*(1.-smoothstep(105.,115.,t));
 float appear=smoothstep(86.9,92.4,t)*(1.-smoothstep(137.,153.,t));
 c+=vec3(1.,.73,.425)*appear*((3.7+2.1*focus)*exp(-guide*guide*139000.)+
 (.21+.17*focus)*exp(-guide*91.)+.026*exp(-guide*42.)+
 focus*.13*exp(-abs(d.z-destination.z)*930.-abs(d.x-destination.x)*38.));
 float edge=ang-rad;
 if(edge<.06){
  float r=sin(rad);float ds=dot(d,sphere);
  vec3 N=normalize((ds-sqrt(max(0.,ds*ds+r*r-1.)))*d-sphere);
  vec3 S=normalize(vec3(.95,.22,.54));
  float lit=clamp(dot(N,S)*1.4+.14,.01,1.);
  vec2 p=vec2(atan(N.x,-N.y+.4)*.145+.5,asin(N.z)*.28+.27);
  p.x+=.072*sin(p.y*19.)+.03*texture(tex,p*.7).r+.00015*t;
  vec4 l=texture(tex,p);vec4 q=texture(tex,2.4*p+.05*l.gr);
  float cloud=smoothstep(.46,.72,.64*l.r+.3*q.r+.21*q.b-.15*l.g+.08*(texture(tex,p*9.).g-.5));
  vec3 land=mix(vec3(.004,.038,.099),vec3(.28,.405,.515),cloud)*(.1+.92*lit);
  land+=vec3(.022,.067,.141)*exp(13.*edge)*(.25+.72*lit);
  {
   vec3 east=normalize(cross(sphere,vec3(0.,0.,1.)));
   vec3 north=normalize(cross(east,sphere));
   vec3 Q=vec3(dot(N,east),dot(N,north),dot(N,sphere));
   vec2 coord2=Q.xy+.13*Q.z*vec2(1,-1);
   vec2 field=coord2*vec2(.188,.294)+vec2(.447,.442);
   field.x+=.00153*(t-77.); field.y+=.0016*sin((t-77.)*.21+Q.x*4.);
   vec2 off=coord2-vec2(-.38-.003*(t-77.),.23);
   float swirl=exp(-dot(off,off)*14.);
   mat2 rot=mat2(cos(swirl*2.86),sin(swirl*2.86),-sin(swirl*2.86),cos(swirl*2.86));
   field+=(rot*off-off)*vec2(.155,.246);
   field+=.082*(texture(tex,field*.67).rg-.5);
   float wind=clamp(t-53.,0.,61.)*.00011;
   field+=wind*vec2(sin(Q.y*7.),.42*cos(Q.x*5.));
   field+=.028*(texture(tex,field*1.36).rg-.5);
   vec4 A=texture(tex,field),B=texture(tex,field*2.53),C=texture(tex,field*5.1),D=texture(tex,field*13.5);
   float f=.47*A.r+.27*B.g+.18*C.r+.085*D.b+.067*texture(tex,field*27.).r;
   float cc=smoothstep(.478,.674,f);
   float cirrus=.24*smoothstep(.52,.8,mix(A.b,B.r,.38));
   float sunlight=dot(N,normalize(vec3(.76,.54,.53)));
   float phase=smoothstep(-.19,.32,sunlight);
   float rim=pow(1.-max(0.,dot(N,-d)),3.);
   vec3 ocean=mix(vec3(.002,.016,.061),vec3(.008,.089,.236),.24+.69*B.b);
   float spark=pow(max(0.,dot(normalize(vec3(.76,.54,.53)-d),N)),63.);
   ocean+=vec3(.16,.187,.21)*spark*(.5+.67*D.r);
   vec3 ice=vec3(.53,.66,.79)*(.48+.32*D.g+.38*C.b);
   vec3 home=mix(ocean,ice,min(.97,cc+cirrus))*(.011+(max(sunlight,0.)*.93+.18)*phase);
   home+=vec3(.007,.043,.098)*phase*(.19+.5*rim)+vec3(.04,.21,.43)*rim*(.13+.62*phase);
   home+=vec3(.016,.071,.14)*smoothstep(-.3,.03,sunlight)*(1.-smoothstep(.03,.43,sunlight));
   land=home;
  }
  land*=.028+.972*smoothstep(53.,75.,t); c=mix(land,c,smoothstep(-.001,.001,edge));
  float sun=.3+.65*max(0.,dot(normalize(d-sphere),S));
  c+=sun*(.24+.76*smoothstep(53.,75.,t))*(1.-smoothstep(.02,.06,edge))*(vec3(.056,.26,.61)*exp(-abs(edge)*110.)+vec3(.5,.73,.94)*exp(-abs(edge)*540.)+vec3(.009,.051,.109)*exp(-abs(edge)*37.));
 }
 c+=arcLight*(.64*exp(-abs(edge)*136.)+.12*exp(-abs(edge)*34.)); color=vec4(c,1);
}
