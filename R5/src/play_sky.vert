#version 300 es
precision highp float;
uniform vec3 rayX;
uniform vec3 rayY;
uniform vec3 rayZ;
out vec3 ray;
void main(){
 vec2 p=vec2((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.);
 ray=rayZ+p.x*rayX+p.y*rayY;
 gl_Position=vec4(p,1.,1.);
}
