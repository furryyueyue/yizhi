#version 300 es
precision highp float;
in vec3 n;
uniform vec3 color;
uniform bool paper;
uniform vec3 sun;
out vec4 outColor;
void main(){
 vec3 N=normalize(n);
 if(!gl_FrontFacing)N=-N;
 float diffuse=max(.0,dot(N,sun));
 if(paper)outColor=vec4(color*(.93+.17*diffuse),1.);
 else outColor=vec4(pow(color*(.416+.69*diffuse+.149*N.y),vec3(.4545)),1.);
}
