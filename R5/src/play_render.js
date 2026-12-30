/* Native, offline perspective camera. This renderer shares all six architectural
   meshes with the turntable. The actor is animated around its Blender pivots. */
async function openPlayRenderer(canvas,fatal){
 'use strict';
 const {gl,clamp,dot,mult,axes,projection,program,solid,u,head,upload,pointer,bindStudy,drawBatches,bake,sunAxes,depth}=await openGeometry(canvas,fatal);
 const {sin,cos,max,min,tan,PI,abs,hypot}=Math;
 function source(id){return document.getElementById(id).textContent.trim();}
 function loc(prog,k){return gl.getUniformLocation(prog,k);}
 for(const k of ['marks[0]','feet','bounds','room','displayMode'])u[k]=loc(solid,k);
 const sky=program(source('skyvert'),source('skyfrag'));
 const skyLocations=['rayX','rayY','rayZ'].map(k=>loc(sky,k));
 const skySun=loc(sky,'sunRay'),skyRoom=loc(sky,'displayRoom');
 const actor=program(source('actorvert'),source('actorfrag'));
 const a={};for(const key of ['projection','model','color','paper','sun'])a[key]=loc(actor,key);
 const ident=[1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
 function at(x,y,z){const m=ident.slice();m[12]=x;m[13]=y;m[14]=z;return m;}
 function rotX(t){return [1,0,0,0, 0,cos(t),sin(t),0, 0,-sin(t),cos(t),0, 0,0,0,1];}
 function rotY(t){return [cos(t),0,-sin(t),0, 0,1,0,0, sin(t),0,cos(t),0, 0,0,0,1];}
 function rotZ(t){return [cos(t),sin(t),0,0, -sin(t),cos(t),0,0, 0,0,1,0, 0,0,0,1];}
 function scale(t){return [t,0,0,0, 0,t,0,0, 0,0,t,0, 0,0,0,1];}
 function times(...m){return m.reduce(mult);}
 function perspective(eye,[r,v,b],fov,ar,wide){
   const [near,far]=wide&&id==='X'?ExhibitVisibility.depthRange(eye,b,head.box.X):[wide?.56:.069,wide?4600:156];
   const s=1/tan(fov*.5),depth=(far+near)/(far-near),bias=-2*near*far/(far-near);
   const m=[];
   for(let j=0;j<3;j++)m.push(r[j]*s/ar,v[j]*s,-b[j]*depth,-b[j]);
   m.push(-dot(eye,r)*s/ar,-dot(eye,v)*s,dot(eye,b)*depth+bias,dot(eye,b));
   return m;
 }
 const zipped=localBytes(source('walker'));
 const raw=await new Response(new Blob([zipped]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
 const view=new DataView(raw),n=view.getUint32(12,true);
 if(view.getUint32(0,true)!==0x46546c67||view.getUint32(8,true)!==raw.byteLength)throw Error('Bad character data');
 const glb=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,20,n)));
 const bytes=new Uint8Array(raw,28+n);
 const vertices=upload(gl.ARRAY_BUFFER,bytes),indices=upload(gl.ELEMENT_ARRAY_BUFFER,bytes);
 function data(id){
   const attr=glb.accessors[id],v=glb.bufferViews[attr.bufferView];
   return [attr.count,(attr.byteOffset||0)+(v.byteOffset||0),v.byteStride||0,attr.componentType];
 }
 const pieces=glb.meshes.map(m=>m.primitives.map(p=>{
    let vao=gl.createVertexArray();gl.bindVertexArray(vao);
    for(const [j,attr] of ['POSITION','NORMAL'].entries()){
      const [,offset,stride,type]=data(p.attributes[attr]);
      pointer(j,vertices,3,type,stride,offset);
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indices);gl.bindVertexArray(null);
    const [count,offset,,type]=data(p.indices);
    const value=glb.materials[p.material].pbrMetallicRoughness.baseColorFactor.slice(0,3);
    return {vao,count,offset,type,value};
 }));
 const actorRoot=glb.scenes[0].nodes[0];
 function pose(node,p){
   const s=node.name.endsWith('L')?-1:1;
   const stride=p.stride,t=p.phase,foot=sin(t)*s,up=max(0,s*cos(t));
   const swing=stride*foot;
   if(node.name==='Walker'){
     const rise=p.air?.014:abs(cos(t))*.05*stride-p.landing*.066;
     return times(at(p.x,p.visualY+rise-.012,p.z),rotY(p.facing));
   }
   if(node.name==='Torso')return times(rotY(-.154*stride*sin(t)),rotX(p.air?.127:.142*stride),rotZ(.043*stride*cos(t)));
   if(node.name==='Head')return times(rotY(.151*stride*sin(t)+.033*sin(p.time*1.24)),rotX(-.115*stride+.021*sin(p.time*2.2)-.05*p.landing));
   if(node.name==='Camera')return rotX(-.104*stride*abs(sin(t)));
   if(node.name==='Pack')return rotX(.07*stride*sin(t*2));
   if(node.name==='Tail')return times(rotY(.43*sin(p.time*2.32+t*.25)),rotX(-.22+.195*cos(t*2)*stride+(p.air?-.591:0)));
   if(node.name.startsWith('Thigh'))return rotX(p.air?(-.48+.579*s):(-.777*swing-.124*stride-.23*p.landing));
   if(node.name.startsWith('Foot'))return rotX(p.air?.816+.17*s:.515*p.landing+(.11+.749*up)*stride);
   if(node.name.startsWith('Arm'))return times(rotZ(s*(p.air?1.19:.064+.092*stride)),rotX(p.air?-.182*s:.719*swing+.158*stride));
   if(node.name.startsWith('Paw'))return rotX(p.air?-.313:-.081-.68*stride);
   return ident;
 }
 function drawWalker(p,k=actorRoot,parent=null){
   const node=glb.nodes[k];
   const m=times(parent||ident,at(...(node.translation||[0,0,0])),pose(node,p));
   if(node.mesh!==undefined){
     gl.uniformMatrix4fv(a.model,false,m);
     for(const part of pieces[node.mesh]){
       gl.bindVertexArray(part.vao);gl.uniform3fv(a.color,part.value);
       gl.drawElements(gl.TRIANGLES,part.count,part.type,part.offset);
     }
   }
   for(const child of node.children||[])drawWalker(p,child,m);
 }
 // Folded glider. Each visible fold has its own normal. Tiny diamonds mark a catch.
 const coordinates=[],sheets=[];
 function tri(p,q,r,color){
   const u=q.map((v,i)=>v-p[i]),v=r.map((v,i)=>v-p[i]);
   let no=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
   let h=hypot(...no);no=no.map(n=>n/h);
   sheets.push({at:coordinates.length/6,color});for(const point of [p,q,r])coordinates.push(...point,...no);
 }
 for(const s of [-1,1]){
    const nose=[0,.046,-.616],fold=[s*.083,.037,.284],tip=[s*.533,.139,.412];
    tri(nose,fold,tip,s>0?[1,.509,.089]:[1,.679,.152]);
    tri(nose,[0,-.193,.429],fold,[.92,.233,.038]);
    tri(nose,[s*.495,.13,.391],tip,[1,.939,.64]);
 }
 const planeVao=gl.createVertexArray();gl.bindVertexArray(planeVao);
 const buf=upload(gl.ARRAY_BUFFER,new Float32Array(coordinates));pointer(0,buf,3,gl.FLOAT,24,0);pointer(1,buf,3,gl.FLOAT,24,12);
 gl.bindVertexArray(null);
 function plane(matrix){
    gl.uniformMatrix4fv(a.model,false,matrix);
    for(const part of sheets){gl.uniform3fv(a.color,part.color);gl.drawArrays(gl.TRIANGLES,part.at,3);}
 }
 // The sun and architecture are static. Upload the depth field from the
 // same 3D mesh once instead of drawing every campus triangle on entry.
 // The scene itself is always drawn in 3D. Interior light is computed live.
 async function unpackSun(){
   if(gl.getParameter(gl.MAX_TEXTURE_SIZE)<2048)return null;
   const bytes=localBytes(source('daylightDepth'));
   const buf=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
   const size=new DataView(buf).getUint32(0,true);
   const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,size)));
   const width=meta.width,words=new Uint16Array(buf,4+size);
   if(meta.scheme!=='X-depth16-v1'||width!==2048||words.length!==width*width||meta.triangles!==head.triangles.X)return null;
   let step=0,last=0;
   for(let i=0;i<words.length;i++){
     step=(step+words[i])&65535;
     last=(last+step)&65535;words[i]=last;
   }
   const tex=gl.createTexture();
   if(!tex)return null;
   gl.bindTexture(gl.TEXTURE_2D,tex);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT16,width,width,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_SHORT,words);
   for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);
   for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
   gl.bindTexture(gl.TEXTURE_2D,null);
   if(gl.getError()!==gl.NO_ERROR){gl.deleteTexture(tex);return null;}
   return {tex,matrix:meta.matrix};
 }
 const daylight=await unpackSun().catch(()=>null);
 let sunView,sunTexture=depth,id='',frames=0,pending=null;
 // Don't enqueue a backlog of views when software WebGL is still presenting
 // the last one. The input clock is serviced independently of the GPU.
 function ready(){
   if(!pending)return true;
   const answer=gl.clientWaitSync(pending,0,0);
   if(answer===gl.TIMEOUT_EXPIRED)return false;
   gl.deleteSync(pending);pending=null;
   if(answer===gl.WAIT_FAILED)throw Error('WebGL frame aborted');
   return true;
 }
 function switchScene(next){
   id=next;bindStudy(id);
   if(next==='X'&&daylight){
     sunView=daylight.matrix;sunTexture=daylight.tex;
     canvas.dataset.sun='embedded';return;
   }
   sunTexture=depth;canvas.dataset.sun='live';
   const box=head.box[id],centre=[0,1,2].map(j=>(box[j]+box[j+3])*.5);
   const half={X:382,A:46,B:29,C:28,D:31,E:8.7,F:7.2}[id];
   sunView=projection(sunAxes,centre,half*1.08,half,half*1.8);
   bake(sunView);
 }
 function draw(p,{photo=false,burst=null,garden=true}={}){
   if(p.id!==id)switchScene(p.id);
   const room=!!p.stage.room;
   const dpr=min(devicePixelRatio||1,2);
   const w=max(1,Math.round(canvas.clientWidth*dpr)),h=max(1,Math.round(canvas.clientHeight*dpr));
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
   const ar=w/h,cam=p.camera(ar),basis=axes(-cam.yaw,-cam.pitch);
   const matrix=perspective(cam.eye,basis,cam.fov,ar,p.over);
   const fullCampus=p.over&&id==='X';
   gl.viewport(0,0,w,h);gl.clearColor(.707,.776,.786,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
   if(!fullCampus){
     gl.useProgram(sky);gl.uniform3fv(skySun,sunAxes[2]);gl.uniform1i(skyRoom,room);gl.disable(gl.DEPTH_TEST);
     const factors=[tan(cam.fov*.5)*ar,tan(cam.fov*.5),-1];
     for(let i=0;i<3;i++)gl.uniform3fv(skyLocations[i],basis[i].map(x=>x*factors[i]));
     gl.drawArrays(gl.TRIANGLES,0,3);gl.enable(gl.DEPTH_TEST);
   }
   gl.useProgram(solid);gl.uniformMatrix4fv(u.projection,false,matrix);gl.uniformMatrix4fv(u.sunProjection,false,sunView);
   gl.uniform3fv(u.eye,cam.eye);gl.uniform3fv(u.sun,sunAxes[2]);gl.uniform1i(u.room,room);gl.uniform1i(u.displayMode,p.over&&id==='X');
   gl.uniform4f(u.floorFrame,0,room?-.328:-.006,0,1);
   gl.uniform4fv(u.bounds,p.stage.box);gl.uniform4f(u.feet,p.x,cam.actor?p.floor:-100,p.z,p.y-p.floor);
   // Only three close casts are represented by the three shadow uniforms.
   const d2=o=>(p.x-o.x)**2+(p.z-o.z)**2;
   const close=photo?[]:p.items.filter(o=>!p.found.has(o.key)).sort((l,r)=>d2(l)-d2(r)).slice(0,3);
   gl.uniform3fv(u['marks[0]'],[0,1,2].flatMap(i=>close[i]?[close[i].x,close[i].base,close[i].z]:[0,-999,0]));
   gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,sunTexture);
   if(!fullCampus){gl.uniform1i(u.floorPass,1);gl.drawArrays(gl.TRIANGLES,0,6);}
   gl.uniform1i(u.floorPass,0);
   const adaptive=garden&&!photo&&id==='X';
   const stats=drawBatches(matrix,adaptive);
   canvas.dataset.canopy=adaptive?'distance':'full';
   canvas.dataset.submitted=String(stats.triangles);
   canvas.dataset.fullSubmitted=String(stats.original);
   canvas.dataset.plants=stats.plants.join(',');
   if(photo)canvas.dataset.photoMode=canvas.dataset.canopy;
   gl.useProgram(actor);gl.uniformMatrix4fv(a.projection,false,matrix);gl.uniform3fv(a.sun,sunAxes[2]);
   gl.uniform1i(a.paper,0);
   if(cam.actor)drawWalker(p);
   gl.uniform1i(a.paper,1);gl.bindVertexArray(planeVao);
   if(!photo){
     for(const [i,o] of p.items.entries())if(!p.found.has(o.key)){
       const spin=p.time*1.324+2.14*i;
       plane(times(at(o.x,o.y+.103*sin(1.65*spin),o.z),rotY(spin),rotZ(.383+.206*cos(spin)),rotX(.314),scale(room?.446:.891)));
     }
     if(burst){
       const t=(p.time-burst.time)*1.538;
       if(t>=0&&t<1)for(let i=0;i<9;i++){
         const phi=i*2.395,range=t*(room?.764:1.233);
         plane(times(at(burst.x+cos(phi)*range,burst.y+t*(2-1.46*t)+.21*sin(phi),burst.z+sin(phi)*range),rotY(phi+t*3),rotX(t*6.78),scale(.151*(1-t))));
       }
     }
   }
   gl.bindVertexArray(null);
   if(!frames||frames%48===0){
    const err=gl.getError();if(err!==gl.NO_ERROR)throw Error('WebGL error '+err);
   }
   if(pending)gl.deleteSync(pending);
   pending=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);gl.flush();
   frames++;canvas.dataset.scene=id;canvas.dataset.triangles=String(head.triangles[id]);canvas.dataset.frame=String(frames);
   canvas.dataset.mode=p.over?'overview':p.first?'first':'third';
   canvas.dataset.actor=String(cam.actor);
   canvas.dataset.motion=[p.x,p.y,p.z,p.yaw,p.pitch,p.vy,p.distance,p.topZoom,p.facing].map(n=>n.toFixed(4)).join(',');
   return cam;
 }
 return {draw,ready};
}
