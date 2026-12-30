#version 300 es
precision highp float;
in vec3 ray;
uniform vec3 sunRay;
uniform bool displayRoom;
float hashCloud(vec2 p){
  vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
  p3+=dot(p3,p3.yzx+33.33);
  return fract((p3.x+p3.y)*p3.z);
}
float humid(vec2 p){
  vec2 q=floor(p),f=fract(p);
  f=f*f*(3.-2.*f);
  return mix(mix(hashCloud(q),hashCloud(q+vec2(1,0)),f.x),
             mix(hashCloud(q+vec2(0,1)),hashCloud(q+vec2(1)),f.x),f.y);
}
out vec4 outColor;
void main(){
 vec3 r=normalize(ray);
 if(displayRoom){
   // Diffuse studio background for the independent cutaways.
   outColor=vec4(mix(vec3(.845,.875,.887),vec3(.963,.971,.968),smoothstep(-.08,.82,r.y)),1.);
   return;
 }
 vec3 c=mix(vec3(.955,.97,.974),vec3(.357,.606,.883),pow(max(.0,r.y),.66));
 if(r.y>.03){
   vec2 p=2.33*r.xz/(.093+r.y)+vec2(-3.56,8.27);
   mat2 M=mat2(1.69,1.31,-1.31,1.69);
   float densityField=.56*humid(p)+.27*humid(M*p)+.13*humid(M*M*p)+.04*humid(M*M*M*p);
   float veil=smoothstep(.51,.81,densityField)*smoothstep(.032,.21,r.y);
   c=mix(c,vec3(.99,.988,.973),veil*.77);
 }
 float g=max(.0,dot(r,sunRay));
 c+=vec3(.151,.128,.098)*pow(g,6.)+vec3(.22)*smoothstep(.997,.9975,g);
 float a=atan(r.z,r.x);
 float ridge=.012+.011*cos(a*11.)+.009*cos(a*17.)+.008*sin(a*73.)+.004*cos(a*153.);
 ridge+=.039*pow(.5+.5*cos(a*13.+.9*sin(a*7.)),5.);
 c=mix(c,vec3(.758,.842,.871),1.-smoothstep(ridge-.0012,ridge+.0012,r.y));
 c=mix(c,vec3(.594,.744,.743),1.-smoothstep(.432*ridge,.432*ridge+.002,r.y));
 outColor=vec4(c,1.);
}
