#version 300 es
precision highp float;
precision highp sampler2DShadow;
in vec3 N;
in vec3 lightCoord;
flat in vec4 pigment;
in float radial;
uniform sampler2DShadow depthAtlas;
uniform vec3 sun;
uniform vec3 eye;
uniform bool floorPass;
uniform float stepSize;
out vec4 outColor;
float visibility(float facing){
 vec3 v=lightCoord;
 if(v.x<0.001 || v.x>.999 || v.y<.001 || v.y>.999 || v.z<.0 || v.z>1.0)return 1.;
 v.z-=stepSize*(.48+.80*(1.-facing));
 float s=.0;
 for(int j=-1;j<=1;j++){
  for(int i=-1;i<=1;i++){
   s+=texture(depthAtlas,vec3(v.xy+vec2(float(i),float(j))*stepSize*.83,v.z));
  }
 }
 return s/9.;
}
void main(){
 vec3 n=normalize(N); if(!floorPass&&!gl_FrontFacing)n=-n;
 float f=max(dot(n,sun),0.);
 float lit=visibility(f);
 if(floorPass){
    outColor=vec4(vec3(.789,.843,.858)-.186*(1.-lit),1.);
    return;
 }
 float hemi=(n.y*.5+.5);
 vec3 sky=mix(vec3(.256,.262,.296),vec3(.514,.585,.687),hemi);
 vec3 light=sky*(.92+.08*smoothstep(.0,.21,radial))+vec3(.77,.695,.557)*f*lit;
 vec3 finalRGB=pigment.rgb*light+.003;
 float ndv=1.-max(0.,dot(eye,n));
 if(pigment.a==1.)finalRGB+=pigment.rgb*.847;
 if(pigment.a==2.||pigment.a==3.)finalRGB+=vec3(.067,.118,.17)*(.221+ndv*ndv);
 float spec=pow(max(dot(n,normalize(sun+eye)),.0),31.)*(pigment.a==5.?.24:.029)*lit;
 vec3 tone=pow(max(vec3(.0),finalRGB+spec),vec3(.45455))+.019*ndv*ndv;
 outColor=vec4(clamp(tone,.0,.995),1.);
}
