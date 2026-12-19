#version 330
in vec2 q;flat in float len,rad,peak,plume,flash;flat in vec3 hue;
out vec4 color;
void main(){
 vec2 k=q/rad;float r=dot(k,k);
 float u=clamp(q.x/(len+.01),0.,1.);
 float w=(1.-u*.69)*(1.+.09*sin(u*41.)*exp(-u*4.));
 float v=k.y/w;
 float masking=smoothstep(-1.,.3,k.x)*pow(1.-u,1.42)*min(1.,len/rad);
 vec3 c=hue*(peak*(.45*exp(-.23*r)+.083*exp(-.041*r))+flash*.31*exp(-.14*r));
 c+=mix(hue,vec3(1.),.53)*peak*2.1*exp(-1.78*r);
 c+=masking*plume*(hue*(1.43*exp(-1.5*v*v)+.35*exp(-.23*v*v))+vec3(.66,.89,1.)*1.7*exp(-7.*v*v));
 float edgeDist=length(vec2(max(max(-q.x,q.x-len),0.),q.y))/max(rad,.001); color=vec4(c*(1.-smoothstep(2.25,4.95,edgeDist)),0.);
}
