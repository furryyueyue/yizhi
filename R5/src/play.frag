#version 300 es
precision highp float;
precision highp sampler2DShadow;
in vec3 N;
in vec3 world;
in vec3 lightCoord;
flat in vec4 pigment;
uniform sampler2DShadow depthAtlas;
uniform vec3 sun;
uniform vec3 eye;
uniform bool floorPass;
uniform bool room;
uniform bool displayMode;
uniform vec4 bounds;
uniform vec4 feet;
uniform vec3 marks[3];
uniform float stepSize;
out vec4 outColor;
float visibility(float facing){
 vec3 p=lightCoord;
 if(p.x<.002||p.x>.998||p.y<.002||p.y>.998||p.z<0.||p.z>1.)return 1.;
 p.z-=stepSize*(.48+.80*(1.-facing));
 float a=stepSize*.63;
 return (texture(depthAtlas,p+vec3(a,a,.0))+texture(depthAtlas,p+vec3(-a,a,.0))+
     texture(depthAtlas,p+vec3(a,-a,.0))+texture(depthAtlas,p+vec3(-a,-a,.0)))*.25;
}
void main(){
 vec3 n=normalize(N);
 if(!floorPass&&!gl_FrontFacing)n=-n;
 vec3 view=eye-world;
 float dist=max(.001,length(view));
 float f=max(dot(n,sun),0.);
 float lit=visibility(f);
 float hemi=n.y*.5+.5;
 vec3 V=view/dist;
 vec3 radiance=mix(vec3(.251,.246,.253),vec3(.53,.592,.715),hemi)+(room?.093:.0);
 vec3 irradiance=radiance+(room?.57:1.)*lit*f*vec3(.72,.643,.51);
 float kind=pigment.a;
 vec3 albedo=pigment.rgb;
 if(kind==4.||kind==6.){
   // World-locked grain recedes gently in the distance.
   float dither=fract(sin(dot(floor(world.xz*58.9),vec2(34.43,12.86)))*44237.213);
   float veins=sin(world.x*1.352+1.562*sin(world.z*1.796))*cos(world.z*.961-world.x*.354);
   albedo*=1.+(dither-.5)*.123*(1.-smoothstep(2.,14.,dist))+veins*(kind==4.?.032:.064);
 }
 if(kind==7.)irradiance+=vec3(.049,.074,.022);
 float h=max(dot(n,normalize(sun+V)),0.);
 float shine=pow(h,kind==5.?48.:32.)*(kind==5.?.288:.029)*lit;
 vec3 reflected=vec3(0.);
 if(kind==2.||kind==3.){
   vec3 R=reflect(-V,n);
   float grazing=pow(1.-max(.0,dot(n,V)),4.);
   vec3 env=mix(vec3(.125,.216,.207),vec3(.455,.677,.881),smoothstep(-.062,.336,R.y));
   float ref=kind==2.?.101:.174;
   float wave=sin(.43*world.x+8.08*world.z+sin(world.z*2.98+world.x*.72));
   if(kind==3.)ref+=.037*wave;
   reflected=env*(ref+.283*grazing);
   shine+=pow(h,117.)*.54*lit;
 }
 vec3 light=albedo*irradiance+shine+.00275+reflected;
 if(kind==1.)light+=albedo*.908;
 vec3 col=pow(max(vec3(.0001),light),vec3(.4545));
 col=min(col,vec3(.995));
 if(floorPass&&room)col=vec3(.855,.889,.904);
 if(n.y>.65){

   float height=abs(world.y-feet.y);
   vec2 dx=world.xz-feet.xz;
   float ht=max(.0,feet.w);
   float shadow=(.206*exp(-dot(dx,dx)*5.)+.172*exp(-dot(dx,dx)*25.))*(1.-smoothstep(.06,.37,height));
   col-=shadow/(1.+ht*2.);
   for(int i=0;i<3;i++){
    vec3 v=world-marks[i];
    if(abs(v.y)>.14)continue;
    float a=length(v.xz);
    float ring=1.-smoothstep(.012,.045,abs(a-(room?.33:.535)));
    float glow=exp(-a*a*(room?4.8:2.23));
    col=mix(col,vec3(.93,.337,.079),(.67*ring+.192*glow)*(1.-smoothstep(.062,.14,abs(v.y))));
   }
 }
 float haze=room||displayMode?.0:smoothstep(51.,155.,dist);
 if(floorPass&&displayMode)col=vec3(.707,.776,.786);
 col=mix(col,vec3(.924,.942,.948),haze);
 outColor=vec4(col,1.);
}
