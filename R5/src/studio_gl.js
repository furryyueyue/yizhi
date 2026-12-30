/* Native WebGL 2 drawing code shared by both local editions.
   All positions and object transforms come from the embedded GLB conversion. */
// Affine bounds fit each individual copy of a mesh. A copy is culled
// only if an entire box lies beyond one clip plane. Use full precision
// and a small tolerance to keep silhouettes on the screen edge intact.
const ExhibitVisibility=(()=>{
 function bound(t,box){
   const x=(box[0]+box[3])*.5,y=(box[1]+box[4])*.5,z=(box[2]+box[5])*.5;
   const a=(box[3]-box[0])*.5,b=(box[4]-box[1])*.5,c=(box[5]-box[2])*.5;
   return [x*t[0]+y*t[4]+z*t[8]+t[12],x*t[1]+y*t[5]+z*t[9]+t[13],x*t[2]+y*t[6]+z*t[10]+t[14],
           a*t[0],a*t[1],a*t[2],b*t[4],b*t[5],b*t[6],c*t[8],c*t[9],c*t[10]];
 }
 function planes(matrix){
   const all=[];
   for(let j=0;j<3;j++)for(const sign of [-1,1]){
     const p=[0,4,8,12].map(k=>matrix[k+3]+sign*matrix[k+j]);
     const len=Math.hypot(p[0],p[1],p[2]);
     // A singular far plane is harmless. Keep the geometry in this case.
     if(len>1e-10)all.push(p.map(q=>q/len));
   }
   return all;
 }
 function outside(box,clips){
   for(let j=0;j<clips.length;j++){
     const p=clips[j],x=p[0],y=p[1],z=p[2];
     const d=x*box[0]+y*box[1]+z*box[2]+p[3];
     if(d>=0)continue;
     const r=Math.abs(x*box[3]+y*box[4]+z*box[5])+
             Math.abs(x*box[6]+y*box[7]+z*box[8])+
             Math.abs(x*box[9]+y*box[10]+z*box[11]);
     if(d < -r-.015)return true;
   }
   return false;
 }
 // Tight near and far planes in the overall view keep painted court lines,
 // pavement joints, and the grass surface in distinct depth layers.
 function depthRange(eye,back,bounds){
   let lo=0,hi=0;
   for(let i=0;i<3;i++){
     const a=(eye[i]-bounds[i])*back[i],b=(eye[i]-bounds[i+3])*back[i];
     lo+=Math.min(a,b);hi+=Math.max(a,b);
   }
   return [Math.max(.42,lo-1.3),Math.max(2,hi+2.7)];
 }
 // Perspective w gives depth along the optical axis. The second row is
 // the vertical focal scale, invariant to camera yaw, pitch and aspect.
 function gardenLens(M){
   return [M[3],M[7],M[11],M[15],M[1]**2+M[5]**2+M[9]**2];
 }
 function plantLevel(box,lens,last){
   const depth=box[0]*lens[0]+box[1]*lens[1]+box[2]*lens[2]+lens[3];
   if(depth<.1)return 0;
   const h=Math.max(box[3]**2+box[4]**2+box[5]**2,
                   box[6]**2+box[7]**2+box[8]**2,
                   box[9]**2+box[10]**2+box[11]**2);
   const scale=h*lens[4]/(depth*depth);
   // Retain the current choice in two narrow bands to avoid rapid
   // switching when walking back and forth, or standing on a boundary.
   if(scale >= (last===0?.215:last===255?.234:.255)**2)return 0;
   return scale >= (last===2?.094:last===255?.086:.079)**2 ? 1 : 2;
 }
 return {bound,planes,outside,depthRange,gardenLens,plantLevel};
})();
if(typeof module!=='undefined' && module.exports)module.exports=ExhibitVisibility;
// Prefer the built-in decoder, avoiding a full intermediate array of JS numbers.
function localBytes(encoded){
 if(typeof Uint8Array.fromBase64==='function')return Uint8Array.fromBase64(encoded);
 const binary=atob(encoded),bytes=new Uint8Array(binary.length);
 for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);
 return bytes;
}
async function openGeometry(canvas,fatal){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,depth:true,preserveDrawingBuffer:false});
 if(!gl||!window.DecompressionStream)throw Error('WebGL 2 and DecompressionStream required');
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fatal(Error('WebGL context lost'));});
 const get=id=>document.getElementById(id), sin=Math.sin,cos=Math.cos,PI=Math.PI;
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 function mult(a,b){
  const ret=[];
  for(let j=0;j<4;j++)for(let i=0;i<4;i++){
   let v=0;for(let k=0;k<4;k++)v+=a[4*k+i]*b[4*j+k];
   ret.push(v);
  }return ret;
 }
 function axes(az,el){
   return [[cos(az),0,-sin(az)],[-sin(az)*sin(el),cos(el),-cos(az)*sin(el)],[sin(az)*cos(el),sin(el),cos(az)*cos(el)]];
 }
 function projection([r,u,f],centre,dx,dy,dz){
   return [r[0]/dx,u[0]/dy,-f[0]/dz,0,r[1]/dx,u[1]/dy,-f[1]/dz,0,r[2]/dx,u[2]/dy,-f[2]/dz,0,-dot(centre,r)/dx,-dot(centre,u)/dy,dot(centre,f)/dz,1];
 }
 function shader(t,code){
   const s=gl.createShader(t);gl.shaderSource(s,code);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
   return s;
 }
 function program(v,f){
   let p=gl.createProgram();
   gl.attachShader(p,shader(gl.VERTEX_SHADER,v));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,f));gl.linkProgram(p);
   if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
   return p;
 }
 const solid=program(get('vshader').textContent.trim(),get('fshader').textContent.trim());
 const shadow=program('#version 300 es\nprecision highp float;\nlayout(location=0) in float x;layout(location=1) in float y;layout(location=2) in float z;layout(location=5) in mat4 model;uniform mat4 sunProjection;void main(){gl_Position=sunProjection*model*vec4(x,y,z,1.);}',
 '#version 300 es\nprecision highp float;\nvoid main(){}');
 const u={};for(const k of ['projection','sunProjection','floorPass','floorFrame','depthAtlas','sun','eye','stepSize','palette[0]'])u[k]=gl.getUniformLocation(solid,k);
 const depthMatrix=gl.getUniformLocation(shadow,'sunProjection');
 // The archive is embedded in the file. Opening it requires no origin or server.
 const book=new Map(),head={box:{},triangles:{},instances:{},display:{}};
 async function readBook(input){
 const compressed=localBytes(input.textContent.trim());
 const raw=await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
 const size=new DataView(raw).getUint32(0,true),head=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,size)));
 const count=head.vertexCount,offset=4+size;
 const ind=new Uint16Array(raw,offset+count*24,head.indexCount);
 if(offset+count*25+2*head.indexCount!==raw.byteLength)throw Error('Invalid embedded payload');
 let nv=0,ni=0;
 const mesh=head.meshes.map(([n,i])=>{
  let cur=0;
  for(let j=ni;j<ni+i;j++){
   cur=(cur+ind[j])&65535;ind[j]=cur;
   if(cur>=n)throw Error('Invalid triangle index');
  }
  const m={nv,ni,n,i};nv+=n;ni+=i;return m;
 });
 if(nv!==count||ni!==head.indexCount)throw Error('Invalid mesh header');
 const pos=[0,1,2].map(i=>upload(gl.ARRAY_BUFFER,new Float32Array(raw,offset+4*i*count,count)));
 const norm=upload(gl.ARRAY_BUFFER,new Float32Array(raw,offset+12*count,count*3));
 const material=upload(gl.ARRAY_BUFFER,new Uint8Array(raw,offset+count*24+2*ind.length,count));
 const indices=upload(gl.ELEMENT_ARRAY_BUFFER,ind);
 return {pos,norm,material,indices,mesh,meta:head};
 }
 function upload(target,bytes){
  const h=gl.createBuffer();gl.bindBuffer(target,h);gl.bufferData(target,bytes,gl.STATIC_DRAW);return h;
 }

 for(const el of document.querySelectorAll('script[type="application/octet-stream"][data-model]')){
   const asset=await readBook(el),meta=asset.meta;
   for(const s of Object.keys(meta.instances)){
    if(book.has(s))throw Error('Duplicate study');
    book.set(s,asset);head.instances[s]=meta.instances[s];head.display[s]=meta.display[s];
    head.box[s]=meta.box[s];head.triangles[s]=meta.triangles[s];
   }
   if(Object.keys(meta.instances).length===6){
    book.set('0',asset);head.box['0']=meta.box['0'];head.triangles['0']=meta.triangles['0'];
   }
 }
 // The optional game-only stream contains element indices, no additional
 // vertices. Bind them only to plant objects from the matching campus model.
 const treeFile=get('gardenIndices');
 if(treeFile){
   const compressed=localBytes(treeFile.textContent.trim());
   const raw=await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
   const bytes=new DataView(raw).getUint32(0,true);
   const info=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,bytes)));
   const asset=book.get('X'),ids=new Uint16Array(raw,4+bytes);
   if(asset.meta.hash!==info.source)throw Error('Mismatched plant data');
   for(const [k,ranges]of Object.entries(info.meshes)){
     if(ranges.length!==2||!asset.mesh[k])throw Error('Invalid plant model');
     for(const [at,n]of ranges){
       if(n<=0||n%3||at<0||at+n>ids.length)throw Error('Invalid plant range');
       for(let j=at;j<at+n;j++)if(ids[j]>=asset.mesh[k].n)throw Error('Invalid plant index');
     }
   }
   asset.ranges=info.meshes;asset.plantBuffer=upload(gl.ELEMENT_ARRAY_BUFFER,ids);
 }
 const transforms=gl.createBuffer();
 let active,sceneMatrices;
 function pointer(slot,buffer,n,type,stride,byteOffset,instanced=false){
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.enableVertexAttribArray(slot);
  gl.vertexAttribPointer(slot,n,type,false,stride,byteOffset);
  if(instanced)gl.vertexAttribDivisor(slot,1);
 }
 let batches=[];
 function batch(k,objects,base,range=null){
    const {mesh,pos,norm,material,indices,meta}=active;
    const m=mesh[k];let vao=gl.createVertexArray();gl.bindVertexArray(vao);
    for(let j=0;j<3;j++)pointer(j,pos[j],1,gl.FLOAT,0,m.nv*4);
    pointer(3,norm,3,gl.FLOAT,0,m.nv*12);pointer(4,material,1,gl.UNSIGNED_BYTE,0,m.nv);
    for(let j=0;j<4;j++)pointer(5+j,transforms,4,gl.FLOAT,64,base*64+j*16,true);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,range?active.plantBuffer:indices);gl.bindVertexArray(null);
    if(range)return {vao,n:range[1],ptr:range[0]*2,base,count:0};
    const box=meta.objectBounds?.[k];
    const bounds=box?objects.map(t=>ExhibitVisibility.bound(t,box)):null;
    return {vao,n:m.i,ptr:m.ni*2,repeats:objects.length,bounds,objects,base};
 }
 const res=Math.min(2048,gl.getParameter(gl.MAX_TEXTURE_SIZE));
 const depth=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,depth);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,res,res,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
 for(let k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);
 for(let k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
 const framebuffer=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,framebuffer);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Depth framebuffer failed');
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);
 gl.useProgram(solid);
 gl.uniform1f(u.stepSize,1/res);gl.uniform1i(u.depthAtlas,0);
 const sunAxes=[];
 function setSun(code){
   // Match the Blender key light after the Z-up to Y-up glTF conversion.
   const [x,y,z]=code==='X'?[6.31,13.57,11.59]:
     code==='0'?[-7,11.5,7.4]:code==='B'?[-8.55,12.61,5.46]:
     code==='E'||code==='F'?[-6,6.55,3]:[-9.221,12.811,10.46];
   sunAxes.splice(0,3,...axes(Math.atan2(x,z),Math.atan2(y,Math.hypot(x,z))));
 }
 // Whole instances are rejected only outside the lens. Shadow renders,
 // photos and gallery views always use the original index buffer.
 function drawBatches(camera,adaptive=false){
  const planes=camera?ExhibitVisibility.planes(camera):[];
  const lens=adaptive&&camera?ExhibitVisibility.gardenLens(camera):null;
  const stats={triangles:0,original:0,plants:[0,0,0]};
  if(camera||sceneMatrices.culled){
    for(const b of batches){
      b.count=0;
      if(b.extra)for(const other of b.extra)other.count=0;
      for(let i=0;i<b.objects.length;i++){
        if(camera&&b.bounds&&ExhibitVisibility.outside(b.bounds[i],planes))continue;
        let dest=b;
        if(b.extra){
           let choice=0;
           if(lens){
             choice=ExhibitVisibility.plantLevel(b.bounds[i],lens,b.levels[i]);
             b.levels[i]=choice;
             if(choice)dest=b.extra[choice-1];
           }
           stats.plants[choice]++;
        }
        sceneMatrices.set(b.objects[i],16*(dest.base+dest.count++));
      }
    }
    sceneMatrices.culled=!!camera;
    gl.bindBuffer(gl.ARRAY_BUFFER,transforms);gl.bufferSubData(gl.ARRAY_BUFFER,0,sceneMatrices);
  }
  function draw(b,original){
    const n=b.count??b.repeats;if(!n)return;
    gl.bindVertexArray(b.vao);gl.drawElementsInstanced(gl.TRIANGLES,b.n,gl.UNSIGNED_SHORT,b.ptr,n);
    stats.triangles+=b.n/3*n;stats.original+=original/3*n;
  }
  for(const b of batches){
    draw(b,b.n);
    if(b.extra)for(const other of b.extra)draw(other,b.n);
  }
  gl.bindVertexArray(null);
  return stats;
 }
 function bake(sunView){
  gl.bindFramebuffer(gl.FRAMEBUFFER,framebuffer);gl.viewport(0,0,res,res);gl.clear(gl.DEPTH_BUFFER_BIT);
  gl.useProgram(shadow);gl.uniformMatrix4fv(depthMatrix,false,sunView);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.05,1.25);drawBatches();gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 }
 function bindStudy(code){
  active=book.get(code);
  setSun(code);
  if(!active)throw Error('Missing local model '+code);
  gl.useProgram(solid);gl.uniform4fv(u['palette[0]'],new Float32Array(active.meta.materials.flat()));
  for(const b of batches){
   gl.deleteVertexArray(b.vao);
   if(b.extra)for(const other of b.extra)gl.deleteVertexArray(other.vao);
  }
  batches=[];
  const values=[],groups=new Map();
  for(const s of (code==='0'?'ABCDEF':code)){
   for(const [k,list] of Object.entries(head.instances[s])){
    if(!groups.has(k))groups.set(k,[]);
    for(const m of list)groups.get(k).push(code==='0'?mult(head.display[s],m):m);
   }
  }
  for(const [k,list] of groups){
   const main=batch(k,list,values.length/16);
   batches.push(main);
   for(const m of list)values.push(...m);
   if(code==='X'&&active.ranges?.[k]&&main.bounds){
     main.extra=[];main.levels=new Uint8Array(list.length).fill(255);
     for(const range of active.ranges[k]){
       main.extra.push(batch(k,list,values.length/16,range));
       for(const m of list)values.push(...m);
     }
   }
  }
  const total=batches.reduce((n,b)=>n+b.n/3*b.repeats,0);
  if(total!==head.triangles[code])throw Error('Unexpected triangle count');
  gl.bindBuffer(gl.ARRAY_BUFFER,transforms);sceneMatrices=new Float32Array(values);gl.bufferData(gl.ARRAY_BUFFER,sceneMatrices,gl.DYNAMIC_DRAW);
 }
 return {gl,clamp,dot,mult,axes,projection,program,solid,shadow,u,head,upload,pointer,bindStudy,drawBatches,bake,sunAxes,depth};
}
