uniform sampler2D hullDepth;
// Height relative to the local tangent plane separates a raised fitting from sloped plating.
// Returns occlusion, outer rim, recessed edge and adjacent hardware.
vec4 hullFeatures(vec3 pos,vec3 n){
 vec2 uv=vec2(pos.x,pos.y-448.)/vec2(896.,1344.)+.5;
 vec4 value=vec4(0.);
 if(n.z<.61||pos.z<20.)return value;
 vec2 home=textureLod(hullDepth,uv,0.).xy;
 if(abs(pos.z-home.x)>1.25)return value;
 vec2 grad=-n.xy/max(n.z,.45);
 for(int a=0;a<8;a++){
  float phase=.785398*float(a)+.14;
  vec2 dir=vec2(cos(phase),sin(phase));
  vec4 side=vec4(0.);
  for(int b=0;b<5;b++){
   float radius=.436*pow(2.48,float(b));
   vec2 off=dir*radius;
   vec2 samplePair=textureLod(hullDepth,uv+off/vec2(896.,1344.),0.).xy;
   float dz=samplePair.x-home.x-dot(grad,off);
   float height=sat((dz-.035)/(radius*.62));
   float drop=smoothstep(.083,.48,-dz);
   float rise=smoothstep(.04,.41,dz);
   float fixture=smoothstep(.056,.235,home.y-samplePair.y)*smoothstep(.05,.44,dz);
   side=max(side,vec4(height/(1.+.046*radius),drop*exp(-radius*.84),rise*exp(-radius*.45),fixture*exp(-radius*.24)));
  }
  value+=side;
 }
 return clamp(value*vec4(.21,.39,.38,.31),0.,1.);
}
float line38(float d,float width,float aa){return sat(.5+(.5*width-d)/aa)*min(1.,width/aa);}
vec3 armor38(vec3 original,vec3 n,vec3 v,float vis){
 float distance38=length(V);
 float upper=smoothstep(.5,.93,n.z);
 vec3 ab=abs(n);
 bool cap=ab.z>max(ab.x,ab.y);
 vec2 uv=cap?local.xy:(ab.x>ab.y?local.zy:local.xz);
 vec3 ax=cap?vec3(1,0,0):(ab.x>ab.y?vec3(0,0,1):vec3(1,0,0));
 vec3 ay=cap?vec3(0,1,0):(ab.x>ab.y?vec3(0,1,0):vec3(0,0,1));
 vec2 fw=clamp(fwidth(uv),vec2(.013),vec2(5.));
 float af=max(fw.x,fw.y);
 float microVis=1.-smoothstep(.45,2.3,af);
 float bow=cap&&abs(local.x)<204.&&local.y>615.?1.:0.;
 vec2 sheet=cap?vec2(31.4,46.):vec2(19.,39.);
 if(bow>.5)sheet=vec2(27.5,37.5);
 vec2 ref=uv-vec2(0.,cap?196.:12.);
 if(bow>.5)ref=vec2(abs(local.x)-33.,local.y-720.);
 float column=floor(ref.x/sheet.x);
 float h=hash21(vec2(column,414.));
 ref.y+=sheet.y*(h>.68?.5:(h>.37?.0:.25));
 vec2 cell=floor(ref/sheet);
 vec2 f=mod(ref,sheet)-sheet*.5;
 vec2 d=sheet*.5-abs(f);
 float k=hash21(cell+vec2(13,37));
 float u=hash21(cell.yx+vec2(31,15));
 float j=hash21(cell+vec2(76,144));
 float gap=min(d.x,d.y);
 float width=d.x<d.y?fw.x:fw.y;
 float gasket=line38(gap,.235,width);
 float ridge=line38(abs(gap-.29),.19,width);
 vec2 join=d.x<d.y?vec2(sign(f.x),0.):vec2(0.,sign(f.y));
 vec4 obj=hullFeatures(local,n);
 // Longitudinal rub marks, chipped paint at borders and isolated replaced panels.
 vec4 fine=texture(grain,uv*.0057);
 vec4 noise=texture(grain,uv*vec2(.017,.013));
 vec4 longMark=texture(grain,uv.yx*vec2(.0032,.0068));
 vec4 coat=texture(grain,uv*.00091+vec2(.33,.63));
 vec4 wear=texture(grain,mat2(.87,-.51,.51,.87)*uv*.00314);
 vec4 soot=texture(grain,uv*vec2(.0027,.00058)+vec2(.17,.52));
 float age=clamp(.26+.49*j+.34*(coat.y-.5)+.48*(fine.y-.5),0.,1.);
 float scuff=sat(fine.z*1.25+wear.z*.58+noise.z*.7);
 float mill=(longMark.x-.5)*.5+(fine.a-.5)*.29+(fine.x-.5)*.16;
 float edge=exp(-gap*.80);
 float bare=smoothstep(.60,.86,fine.g*.45+noise.a*.35+longMark.r*.20+.10*age);
 float scrape=sat((bare*.97+scuff)*max(edge*.77,obj.y+obj.z*.4)+scuff*.12);
 float rub=sat(obj.y*.82+ridge*.34+scrape*.88);
 float dirt=clamp(.65*obj.x+.55*obj.z+.48*obj.w+.32*edge,0.,.94);
 float deposit=dirt*clamp(.81+.75*(soot.y-.5)+.57*(noise.g-.5),.28,1.32);
 // Residue trails follow the ship's longitudinal axis, aft of deck fixtures.
 float stains=0.;
 if(upper>.7&&local.z>62.){
  vec2 origin=vec2(local.x,local.y-448.)/vec2(896.,1344.)+.5;
  for(int i=1;i<=4;i++){
   float span=float(i*i)*1.68;
   vec2 target=textureLod(hullDepth,origin+vec2(0,span/1344.),0.).xy;
   stains+=smoothstep(.18,3.,target.x-local.z+n.y*span/max(.22,n.z))*(1.-smoothstep(6.,42.,target.x-local.z))*(1.-span/36.);
  }
 }
 float drag=sat(.32*stains)*sat(.48+.7*(soot.g-.5)+.53*mill);
 float fresh=step(.91,k);
 float tone=.875+.335*(k-.5)+.16*(u-.5)+.065*fresh;
 float grunge=(coat.g-.5)*.19+(fine.g-.5)*.126+mill*.14+(noise.a-.5)*.084;
 vec3 hue=mix(vec3(.907,.96,1.048),vec3(1.065,1.015,.921),u);
 vec3 albedo=base*hue*tone*(1.+grunge-.13*age);
 float film=clamp(.357+.202*(j-.5)+.066*(k-.5)+.096*(coat.g-.5)+.22*mill+.19*deposit-.11*rub,.205,.655);
 vec2 slope=vec2(mill*.043+(coat.g-.5)*.042,(noise.a-.5)*.029+(fine.g-.5)*.065);
 slope+=.029*(vec2(k,u)-.5);
 slope+=join*(.17*ridge+.032*edge)*microVis;
 vec3 nn=normalize(n+ax*slope.x+ay*slope.y);
 float metallic=clamp(.37+.11*(u-.5)+.55*rub-.23*deposit,.10,.974);
 albedo=mix(albedo,vec3(.28,.31,.35),scrape*.92);
 float ao=1.-.77*obj.x;
 vec3 finish=alloy37(nn,v,albedo,metallic,film,.275,ao,vis,1.-.6*obj.x);
 vec3 T=normalize(ax-nn*dot(ax,nn)),B=cross(nn,T);
 vec3 fk=mix(vec3(.045),albedo,metallic);
 vec3 l=normalize(vec3(.98,-.41,1.13));
 vec3 glint=brdf37(nn,v,l,T,B,vec2(.86,1.19)*film*film,fk,.058);
 vec3 cl=normalize(vec3(-.73,-.58,.394));
 vec3 cool=brdf37(nn,v,cl,T,B,vec2(.91,1.18)*film*film,fk,.108);
 float slant=smoothstep(.47,.73,n.z)*(1.-smoothstep(.81,.978,n.z));
 original*=mix(1.,.56,slant*smoothstep(.24,.97,original.r));
 vec3 shade=original*hue*(tone+grunge)*(1.-age*.094)*(.83-.18*metallic);
 shade+=finish*.83+vec3(1.,.90,.77)*glint*.295*vis+vec3(.26,.37,.55)*cool*.093;
 // Thin surface deposits are trapped by fasteners and displaced at the lips of access panels.
 float rimMask=sat(.33*edge+.72*obj.y+.71*obj.z);
 float pit=smoothstep(.54,.79,.28*noise.y+.33*wear.a+.39*fine.x);
 float exposed=rimMask*sat(.73*pit+.5*scuff);
 float handling=exp(-abs(gap-1.17)*1.35)*(.32+.68*sat(soot.g*1.8-.57));
 float tracks=smoothstep(.37,.84,.38*noise.g+.34*soot.g+.28*longMark.a);
 shade*=ao*(1.-.54*deposit)*(1.-.42*drag)*(1.-.61*gasket);
 shade*=1.-.11*handling-.33*exposed-.28*tracks*sat(dirt+.47*edge);
 shade*=1.-.16*exp(-gap*1.8)*sat(.5+.49*mill+wear.g-.4);
 vec3 keyDir=normalize(vec3(-.68,-.625,.397));
 float kick=pow(sat(dot(reflect(-v,nn),keyDir)),48.);
 float linearGleam=kick*(1.-film)*(.24+.47*rub)*(.86+.28*mill);
 shade+=vec3(1.,.958,.87)*linearGleam*ao*.45;
 shade+=vec3(.094,.11,.138)*exposed*vis;

 shade+=vec3(.10,.111,.12)*ridge*sat(dot(nn,l)+.18)*microVis*vis;
 shade=mix(shade,shade*.43+vec3(.015,.020,.026),scrape);
 shade+=vec3(.088,.094,.10)*scuff*microVis*vis;
 // Captive flush fasteners and small scuffs stay near the panel corners.
 float fastener=length(d-vec2(1.24,1.09));
 shade*=1.-.44*line38(abs(fastener-.32),.2,af)*microVis;
 float allowed=smoothstep(.149,.217,min(base.r,min(base.g,base.b)))*(1.-smoothstep(5400.,7400.,distance38));
 float sloped=smoothstep(.52,.76,n.z)*(1.-smoothstep(.81,.975,n.z));
 float bright=max(shade.r,max(shade.g,shade.b));
 shade*=1./(1.+sloped*.64*max(0.,bright-.29));
 allowed=max(allowed,sloped*(1.-smoothstep(5400.,7400.,distance38)));
 return mix(original,shade,allowed*mix((cap?.96:.75),.97,sloped));
}
