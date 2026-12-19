#version 330

uniform mat3 view;
uniform float focal,near;
uniform vec3 eye;
vec4 project(vec3 p){
 vec3 v=view*(p-eye);
 return vec4(v.xy*vec2(1.4883720930,3.555556)*focal,v.z-2.*near,v.z);
}

in vec4 start;in vec4 fire;in vec3 tint,dir44;
uniform vec2 res;
out vec2 q;flat out float len,rad,peak,plume,flash;flat out vec3 hue;
void main(){
 vec4 a=project(start.xyz);vec4 b=project(start.xyz-dir44*min(fire.x,.59*a.w));
 vec2 u=a.xy/a.w*res*.5;vec2 delta=(b.xy/b.w-a.xy/a.w)*res*.5;
 len=length(delta);vec2 axis=len>.01?delta/len:vec2(0,1);vec2 perp=vec2(-axis.y,axis.x);
 rad=start.w;
 peak=fire.y;plume=fire.z;flash=fire.w;hue=tint;
 vec2 uv=vec2(float(gl_VertexID%2),float(gl_VertexID/2));
 float ext=rad*5.;
 q=vec2(mix(-ext,len+ext,uv.x),mix(-ext,ext,uv.y));
 vec2 p=u+axis*q.x+perp*q.y;
 gl_Position=vec4(2.*p/res,a.z/a.w-.000001,1.);
}
