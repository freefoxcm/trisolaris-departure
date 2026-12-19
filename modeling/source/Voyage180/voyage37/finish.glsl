uniform sampler2D micro;
float hash21(vec2 q){vec3 p=fract(q.xyx*vec3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return fract((p.x+p.y)*p.z);}
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float rim36(float x,float w,float aa){return 1.-smoothstep(w,w+aa,abs(x));}
float box36(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(0.,max(q.x,q.y))-r;}
uniform sampler2D grain,heightDepth;
uniform sampler2DShadow keyDepth,rimDepth;
uniform mat3 lit0,lit1,lit2;
const vec3 key=vec3(-.412,.867,.311);
const vec3 rimLight=vec3(.73,.42,.54);
const vec3 origin37=vec3(378.,182.,101.);
float shade37(sampler2DShadow field,mat3 proj,vec3 pos,vec3 n,vec3 light){
 vec3 p=proj*(pos+n*.009-origin37)*.5+.5;
 if(min(p.x,p.y)<.005||max(p.x,p.y)>.995)return 1.;
 float cs=abs(dot(n,light));
 p.z-=(.009+.029*(1.-cs))/128.;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
  s+=texture(field,p+vec3(float(i)*.00028,float(j)*.00052,0.));
 }
 return s/9.;
}
float cavity37(vec3 n){
 vec3 p=lit2*(local-origin37)*.5+.5;
 if(min(p.x,p.y)<.006||max(p.x,p.y)>.994)return 1.;
 float sum=0.;
 // Ambient visibility from the height field rasterized from the high-detail fittings.
 for(int i=0;i<8;i++){
  float a=6.283185*(.375+float(i))/8.;
  vec2 d=vec2(cos(a),sin(a));
  float horizon=0.;
  for(int j=0;j<4;j++){
   float r=.036*pow(3.1,float(j));
   float dz=(p.z-textureLod(heightDepth,p.xy+d*r/vec2(68.,60.),0.).x)*128.-.009;
   float angle=dot(n,normalize(vec3(d*r,dz)));
   horizon=max(horizon,angle/(1.+r*1.24));
  }
  sum+=horizon;
 }
 return clamp(1.-sum*.187,.17,1.);
}
vec3 F37(vec3 f,float c){return f+(1.-f)*pow(1.-sat(c),5.);}
vec3 brdf37(vec3 n,vec3 v,vec3 l,vec3 t,vec3 b,vec2 rough,vec3 f0,float source){
 vec3 h=normalize(l+v);
 float nv=max(.02,dot(v,n)),nl=sat(dot(n,l)),nh=sat(dot(h,n));
 vec2 ab=sqrt(rough*rough+source*source);
 float g=sq(dot(t,h)/ab.x)+sq(dot(b,h)/ab.y)+sq(nh);
 float D=1./(3.14159*ab.x*ab.y*sq(max(g,.01)));
 float a=sqrt(ab.x*ab.y);
 float G=.5/max(.001,nl*sqrt(a*a+(1.-a*a)*nv*nv)+nv*sqrt(a*a+(1.-a*a)*nl*nl));
 return nl*D*G*F37(f0,dot(v,h));
}
vec3 environment37(vec3 r,float rough){
 float w=.016+.36*rough*rough;
 vec3 sky=mix(vec3(.019,.023,.029),vec3(.068,.093,.135),smoothstep(-.2,.36,r.z));
 // Reflections of the sunlit upper deck, dark hull breaks and cool companion light.
 float strip=exp(-sq((r.z-.12-.105*r.x)/(w+.045)));
 float mask=smoothstep(-.55-w,-.5+w,r.x)*(1.-smoothstep(.34-w,.37+w,r.x));
 sky+=vec3(.36,.50,.69)*strip*(.28+.72*mask)*smoothstep(-.15,.24,r.y);
 sky+=vec3(.19,.225,.285)*exp(-sq((r.y+.55)/(w+.11)))*smoothstep(-.1,.4,r.z);
 sky+=vec3(.56,.68,.83)*exp(-sq((r.x-.89)/(w+.029)))*smoothstep(-.3,.24,r.z);
 sky+=vec3(.38,.23,.105)*exp(-sq((r.z+.028)/(w+.029)))*smoothstep(.3,.96,-r.y);
 return sky;
}
vec3 alloy37(vec3 n,vec3 v,vec3 albedo,float m,float rough,float anis,float ao,float keyVis,float rimVis){
 vec3 direction=abs(n.x)>.855?vec3(0,1,0):vec3(1,0,0);
 vec3 b=normalize(cross(n,direction)),t=cross(b,n);
 vec2 axes=max(vec2(.029),rough*rough*vec2(1.-anis,1.+anis));
 vec3 F0=mix(vec3(.04),albedo,m);
 float nv=sat(dot(n,v));
 vec3 refl=reflect(-v,n);
 vec3 K=vec3(.98,.81,.60)*keyVis;
 vec3 B=vec3(.27,.465,.75)*rimVis;
 vec3 soft=normalize(vec3(.16,-.93,.32));
 vec3 diffuse=vec3(.056,.074,.107)*ao+K*.28*sat(dot(n,key))+B*.24*sat(dot(n,rimLight))+vec3(.063,.085,.119)*sat(dot(n,soft));
 vec3 val=albedo*(1.-m)*diffuse;
 vec3 env=environment37(refl,rough);
 val+=ao*env*mix(F0,max(vec3(1.-rough),F0),pow(1.-nv,5.))*(1.-rough*.54);
 val+=ao*(.16*K*brdf37(n,v,normalize(key),t,b,axes,F0,.054)
          +.27*B*brdf37(n,v,normalize(rimLight),t,b,axes,F0,.088)
          +vec3(.064,.086,.125)*brdf37(n,v,soft,t,b,axes,F0,.133));
 return val;
}
// Approximate the finite illuminated strip through a rough reflection lobe.
float strip37(vec3 q,vec3 r,vec3 centre,vec2 halfSize,float rough){
 vec3 delta=centre-q;
 float depth=delta.y/max(.015,r.y);
 vec2 sep=abs((r*depth-delta).xz)-halfSize;
 vec2 width=vec2(.038,.024)+rough*rough*depth*vec2(.62,.75);
 float w=exp(-dot(max(vec2(0.),sep)/width,max(vec2(0.),sep)/width));
 return w*smoothstep(.02,.33,r.y)*smoothstep(0.,.3,delta.y)/(1.+.13*depth*depth);
}
vec3 beacon37(vec3 q,vec3 n,vec3 v,bool green){
 vec2 size=green?vec2(1.,1.3275):vec2(1.005,.456);
 vec3 tint=green?vec3(.012,.81,.345):vec3(.275,.636,1.);
 vec3 p=q-vec3(0.,green?1.12:-1.42,green?1.282:1.055);
 float d=box36(p.xy,size,.195);
 vec3 ray=refract(-v,n,.66);
 vec2 u=p.xy+ray.xy*(.126+.045*sat(1.+p.z));
 vec2 grid=green?vec2(.247,.283):vec2(.175,.204);
 vec2 f=fract(u/grid)-.5;
 float rad=length(f);
 float line=1.-smoothstep(.018,.132,-p.z);
 float dome=smoothstep(.0,.145,-d);
 float activeArea=line*dome;
 float ridge=.5+.5*cos(154.*p.x);
 float fres=pow(1.-sat(dot(n,v)),5.);
 float core=exp(-sq(rad*4.6));
 float dish=exp(-sq((rad-.318)*23.));
 float led=.041+.42*exp(-sq(rad*2.9))+.26*dish+2.82*core;
 float aa=1.-smoothstep(.1,.65,length(fwidth(u)/grid));
 float band=exp(-sq((d+.074)*58.))+.69*exp(-sq((d+.154)*91.));
 float prism=sq(.5+.5*cos(94.*p.z+2.7));
 float line2=exp(-sq((p.z+.11)*90.))+.61*exp(-sq((p.z+.169)*110.));
 vec3 c=tint*(.048+.066*ridge+.27*prism+.56*line2)*(.53+.47*dome);
 c+=tint*activeArea*(.165+mix(.82,led,aa))*(green?1.14:1.32);
 c+=vec3(.66,.88,1.)*(.27*line2+.37*band+core*activeArea*.82*aa);
 c+=tint*.48*band;
 c*=1.-.35*fres;
 vec3 refl=reflect(-v,n);
 c+=environment37(refl,.13)*(.097+.87*fres);
 c+=vec3(.9,.96,1.)*pow(sat(dot(refl,normalize(vec3(-.4,.82,.32)))),155.)*.44;
 c+=vec3(.62,.85,1.)*fres*sat(.5+refl.y)*.42;
 return c*(.70+.38*smoothstep(.08,1.73,timecode));
}
vec3 detail36(vec3 old,vec3 n,vec3 v,float visibility){
 mat3 basis=mat3(.99394914,0.,.10984132,-.00209035,.9998189,.01891553,-.10982143,-.01903068,.99376913);
 vec3 q=(local-vec3(390.,192.45,101.96668))*basis;
 vec3 nl=n*basis,vl=v*basis;
 bool custom=em>20.5&&em<29.5;
 bool lamp=custom&&em<27.5&&abs(q.x)<1.91&&abs(q.y)<3.84;
 if(em==24.||em==25.)return beacon37(q,nl,vl,em==24.);
 if(em==29.)return vec3(1.48,.45,.065)*(.42+.75*smoothstep(.21,1.88,timecode))*(.24+1.56*exp(-sq((q.y+2.54)*21.)));
 vec2 uv=local.xy+local.z*vec2(.26,.37);
 vec2 surface=abs(n.z)>.53?local.xy:vec2(local.x*.71+local.y*.72,local.z);
 vec2 coarse=surface*vec2(.076,.088);
 vec4 grain1=texture(grain,coarse);
 vec4 grain2=texture(grain,mat2(.93,-.35,.35,.93)*coarse*2.05);
 vec4 s=texture(micro,uv*.038);
 vec4 t=texture(micro,uv*.37);
 vec4 a=texture(micro,uv*.0067);
 float brush=grain1.r-.5;
 float stain=(grain1.g-.5)+.45*(grain2.g-.5);
 float abrasion=grain1.b*.38+grain2.b*.21;
 float fleck=grain1.a-.5;
 float age=stain*.58+fleck*.24+brush*.37+(a.z-.5)*.27;
 float casing=box36(q.xy,vec2(1.795,3.69),.49);
 vec2 bump=vec2(fleck*.035+stain*.021,brush*.088+fleck*.037+stain*.025)
   +(s.rb-.5)*.018+vec2(1.,-1.2)*abrasion*.15;
 vec3 dn=abs(n.z)>.53?vec3(bump,0.):vec3(.5*bump.x,.6*bump.x,bump.y);
 vec3 normal=normalize(n+dn);
 float rough=clamp(.324+.27*age+.12*stain+.076*brush,.16,.58);
 float ao=1.,kv=visibility,rv=1.;
 if(custom){
  ao=cavity37(n);
  kv=shade37(keyDepth,lit0,local,n,key);
  rv=shade37(rimDepth,lit1,local,n,rimLight);
 }
 vec3 c;
 if(custom&&em!=28.){
  float steel=(em==22.||em==26.||em==27.)?.964:.54;
  vec3 albedo=base;
  if(em==22.)albedo=base*1.12+vec3(.038,.042,.048);
  if(em==21.)albedo=mix(base,vec3(.22,.265,.315),.29);
  if(em==23.){steel=.025;rough=.78;}
  if(em==27.){rough*=.77;albedo=vec3(.49,.505,.51);}
  if(em==26.){rough*=.85;albedo=vec3(.66,.35,.128);}
  float bevel=4.*abs(nl.z)*(1.-abs(nl.z));
  albedo=mix(albedo,vec3(.47,.49,.505),(.17+.52*sat(.3+age))*bevel*steel);
  albedo+=vec3(.19)*steel*abrasion;
  c=alloy37(normal,v,albedo*(1.+age*.45),steel,rough,.41,ao,kv,rv);
  if(lamp){
   c*=.62+.38*smoothstep(.0,.33,q.z);
   float b=box36(vec2(q.x,q.y+1.42),vec2(1.,.45),.18);
   float e=box36(vec2(q.x,q.y-1.12),vec2(.99,1.31),.18);
   vec3 re=reflect(-vl,normal*basis);
   float ice=strip37(q,re,vec3(0,-1.88,.945),vec2(.968,.11),rough);
   float green=strip37(q,re,vec3(0,-.211,1.063),vec2(.945,.203),rough);
   vec3 bounce=vec3(.12,.51,.87)*exp(-max(b,0.)*6.)+vec3(.01,.64,.281)*exp(-max(e,0.)*7.);
   c+=bounce*(.105+.37*max(0.,-nl.x*sign(q.x)))*smoothstep(.31,.89,q.z)*ao;
   c+=vec3(.75,.242,.041)*exp(-sq((q.y+2.96)*3.9)-sq((q.z-.575)*7.2)-sq(q.x*1.36))*(.086+.117*ao);
   c+=(ice*vec3(.32,.79,1.)+green*vec3(.02,.67,.38))*steel*ao*.53;
   c+=vec3(1.,.72,.39)*sq(bevel)*steel*ao*(.02+.14*sat(-nl.y-.3*nl.x));
  }
 }else{
  vec2 cell=vec2(7.75,11.25);
  vec2 co=local.xy-vec2(390.,192.45)+.5*cell;
  vec2 id=floor(co/cell),f=mod(co,cell)-.5*cell,edge=cell*.5-abs(f);
  float gap=min(edge.x,edge.y);
  float aa=max(.003,min(.55,max(fwidth(uv.x),fwidth(uv.y))));
  float plate=hash21(id);
  float row=hash21(id.yx+vec2(813.7,61.2));
  float seam=rim36(gap,.024,aa);
  float lip=rim36(gap-.05,.013,aa);
  float shade=exp(-gap*10.)*(1.-seam);
  float fine=1.-smoothstep(.035,.45,aa);
  float bevel=lip*(edge.x<edge.y?-sign(f.x):sign(f.y));

  vec3 albedo=mix(vec3(.126,.159,.194),vec3(.232,.245,.259),plate);
  float seamwear=exp(-gap*13.)*sat(.55+age+stain);
  float wear=sat(1.2*abrasion+seamwear+lip*.42);
  albedo=mix(albedo,vec3(.53,.55,.57),wear)*(.98+.25*age+.16*(row-.5));
  float deckR=clamp(.419+.094*(row-.45)+.26*age+.065*stain-.13*wear,.278,.65);
  vec3 normalD=normalize(normal+vec3(edge.x<edge.y?vec2(sign(f.x),0):vec2(0,sign(f.y)),0.)*(.39*lip+.05*shade)*fine);
  vec3 finish=alloy37(normalD,v,albedo,.84+.13*wear,deckR,.34,ao,kv,rv);
  c=mix(old,finish,em==28.?.972:.70);
  c+=vec3(.056,.058,.06)*abrasion*kv;
  float cham=abs(max(abs(f.x)-3.5,abs(f.y)-5.20));
  float marks=step(.67,plate)*(1.-smoothstep(.04,.11,aa));
  c*=1.-.45*rim36(cham,.018,aa)*marks;
  float notch=box36(vec2(abs(f.x)-3.18,abs(f.y)-2.76),vec2(.154,.43),.036);
  c*=1.-.46*(1.-smoothstep(-.08,.022+aa,notch))*fine;
  c+=vec3(.029,.038,.048)*rim36(notch+.029,.022,aa)*fine;
  float chips=smoothstep(.09,.82,s.r*t.b+age*.38);
  c+=vec3(.063,.084,.103)*chips*exp(-gap*6.)*fine;
  c*=1.-.19*exp(-gap*2.)*fine;
  c*=1.-.13*sq(sat(1.-abs(f.y)*.43))*fine*step(.76,row);

  c*=1.+fine*(.15*bevel-.55*shade-.81*seam);
  c+=vec3(.094,.12,.158)*max(0.,bevel)*fine;
  vec2 d=edge-vec2(.175,.198);
  float r=length(d);
  float studs=(1.-smoothstep(.048,.07+aa,r));
  c*=1.-.83*studs*fine;
  c+=vec3(.12,.15,.18)*rim36(r-.051,.008,aa)*fine;
  float line=0.;
  if(em==28.){
   // Tapered inspection band and locating ticks on the starboard deck.
   float stripe=abs(q.x+2.53);
   line=max(rim36(stripe,.061,aa),rim36(stripe-.148,.012,aa)*.77);
   line*=1.-smoothstep(11.,13.,abs(q.y+3.));
   float tick=mod(q.y+.19,.54);
   line=max(line,float(q.x< -2.73&&q.x> -2.98 && tick<.125 && abs(q.y)<3.54));
   float front=box36(q.xy,vec2(2.14,4.11),.64);
   float outline=rim36(front,.016,aa)*float(abs(q.x)>1.44||abs(q.y)>3.6);
   float ink=smoothstep(.15,.41,t.y*.51+s.w*.32+a.x*.17)*fine;
   c=mix(c,vec3(.28,.133,.035)*(1.+age),ink*line*.79);
   c=mix(c,vec3(.214,.245,.25)*(1.+age),outline*.59*ink);

   c*=.44+.56*smoothstep(-.04,.31,casing);
   vec3 rr=reflect(-vl,normalD*basis);
   vec3 Q=q-vec3(0.,0.,q.z*.82);
   float amber=strip37(Q,rr,vec3(0,-2.54,.72),vec2(.764,.065),deckR);
   float ice=strip37(Q,rr,vec3(0,-1.864,.945),vec2(.946,.103),deckR);
   float green=strip37(Q,rr,vec3(0,-.20,1.05),vec2(.986,.22),deckR);
   float wall=smoothstep(-.04,.73,casing);
   float shoulder=smoothstep(1.18,2.53,abs(q.x));
   float scatter=exp(-max(0.,casing)*1.96);
   c+=wall*ao*(1.+.64*age)*(amber*vec3(.353,.129,.027)+
       (.085+.56*shoulder)*(ice*vec3(.16,.54,.84)+green*vec3(.02,.42,.27)));
   c+=wall*scatter*ao*(vec3(.025,.126,.074)*smoothstep(-.5,1.2,q.y)+vec3(.017,.068,.136)*exp(-sq((q.y+1.5)*.71)));
   c+=vec3(.14,.045,.009)*exp(-sq((q.y+4.4)*1.34)-sq(q.x*.89))*wall*ao;
   vec2 xy=local.xy;
   float hdist=box36(xy-vec2(384.52,191.15),vec2(1.355,2.23),.26);
   hdist=min(hdist,box36(xy-vec2(382.3,182.9),vec2(2.1,1.9),.26));
   hdist=min(hdist,box36(xy-vec2(390.,180.75),vec2(1.95,2.325),.26));
   hdist=min(hdist,box36(xy-vec2(365.45,184.),vec2(2.15,3.45),.26));
   hdist=min(hdist,box36(xy-vec2(372.,166.35),vec2(1.855,3.45),.26));
   hdist=min(hdist,box36(xy-vec2(379.4,174.),vec2(1.825,1.35),.26));
   hdist=min(hdist,box36(xy-vec2(352.,190.66),vec2(2.45,2.65),.26));
   hdist=min(hdist,min(length(xy-vec2(383.,167.3)),length(xy-vec2(366.,192.5)))-1.16);
   hdist=min(hdist,min(length(xy-vec2(380.,196.85)),length(xy-vec2(354.,179.75)))-1.16);
   hdist=min(hdist,min(length(xy-vec2(365.,165.2)),length(xy-vec2(370.5,194.)))-1.16);
   hdist=min(hdist,length(xy-vec2(352.1,167.9))-1.16);
   c*=.34+.66*smoothstep(-.03,.186,hdist);
   float cable=min(min(abs(local.x-386.31),abs(local.x-375.8)),abs(local.x-359.23));
   c*=1.-.68*(1.-smoothstep(.25,.53,cable))*smoothstep(159.75,160.42,local.y)*(1.-smoothstep(198.42,199.05,local.y));

  }
 }
 return max(vec3(0.),c);
}
