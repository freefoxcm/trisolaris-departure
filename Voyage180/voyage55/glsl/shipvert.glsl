#version 330

uniform mat3 view;
uniform float focal,near;
uniform vec3 eye;
vec4 project(vec3 p){
 vec3 v=view*(p-eye);
 return vec4(v.xy*vec2(1.4883720930,3.555556)*focal,v.z-2.*near,v.z);
}

uniform vec4 fit;
vec3 shadowPos(vec3 pos){
 vec3 z=normalize(vec3(.98,-.41,1.13)),x=normalize(cross(vec3(0,0,1),z)),y=cross(z,x);
 return (pos-fit.xyz)*mat3(x,y,-z)/fit.w;
}

in vec2 st39;out vec2 mapped;in vec3 pos,norm;in vec4 mat,place;in vec2 state;
uniform float spin;uniform int shadow;
out vec3 base,N,local,V;out float em,heat;out vec3 sunuv;
void main(){
 float c=cos(spin),s=sin(spin);mat3 r=mat3(c,0,s,0,1,0,-s,0,c);
 mapped=st39; local=r*pos;
 float ch=cos(place.w),sh=sin(place.w),ca=cos(state.y),sa=sin(state.y);
 mat3 attitude=mat3(ch,-sh,0., sh*ca,ch*ca,sa, -sh*sa,-ch*sa,ca);
 vec3 world44=attitude*local+place.xyz;
 V=eye-world44;N=attitude*r*norm;base=mat.rgb;em=mat.a;heat=state.x;
 sunuv=shadowPos(pos)*.5+.5;
 gl_Position=shadow==1?vec4(shadowPos(pos),1.):project(world44);
}
