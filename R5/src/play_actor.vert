#version 300 es
precision highp float;
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
uniform mat4 projection;
uniform mat4 model;
out vec3 n;
void main(){
 gl_Position=projection*model*vec4(position,1.);
 n=normalize(mat3(model)*normal);
}
