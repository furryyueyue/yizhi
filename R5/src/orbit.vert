#version 300 es
precision highp float;
layout(location=0) in float axisX;
layout(location=1) in float axisY;
layout(location=2) in float axisZ;
layout(location=3) in vec3 normal;
layout(location=4) in float swatch;
layout(location=5) in mat4 model;
uniform mat4 projection;
uniform mat4 sunProjection;
uniform vec4 palette[96];
uniform bool floorPass;
uniform vec4 floorFrame;
out vec3 N;
out vec3 lightCoord;
flat out vec4 pigment;
out float radial;
const vec2 corner[6]=vec2[6](vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,1.),vec2(-1.,-1.),vec2(1.,1.),vec2(-1.,1.));
void main(){
 vec4 p;
 if(floorPass){
    vec2 xz=corner[gl_VertexID]*floorFrame.w*16.0;
    p=vec4(floorFrame.xyz+vec3(xz.x,0.,xz.y),1.);
    N=vec3(0.,1.,0.);pigment=vec4(.54,.621,.638,0.);
 }else{
    p=model*vec4(axisX,axisY,axisZ,1.);
    mat3 a=mat3(model);
    N=normalize(a*(normal/vec3(dot(a[0],a[0]),dot(a[1],a[1]),dot(a[2],a[2]))));
    pigment=palette[int(swatch+0.5)];
 }
 radial=(p.y-floorFrame.y)/max(.01,floorFrame.w);
 lightCoord=(sunProjection*p).xyz*.5+.5;
 gl_Position=projection*p;
}
