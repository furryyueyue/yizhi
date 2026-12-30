/* A small, purpose-built viewer for this static set of GLB meshes. Column-major,
   +Y up. The controls orbit a fixed centre. There is no walking camera. */
async function openStudio(canvas,notice,fatal){
 const {gl,clamp,dot,mult,axes,projection,program,solid,shadow,u,head,upload,pointer,bindStudy,drawBatches,bake,sunAxes,depth}=await openGeometry(canvas,fatal);
 const PI=Math.PI;
 let centre,dimensions,span,ground,sunView,code,yaw,pitch,zoom,selection='angle',pending=0,shadeDirty=true;
 const presets={'X':[0,60],'0':[10,40],'A':[-18,15],'B':[22,22],'C':[-17,22],'D':[26,23],'E':[24,23],'F':[-19,22]};
 function draw(){
  pending=0;if(canvas.hidden||!code||!canvas.clientWidth||!canvas.clientHeight)return;
  const dpr=Math.min(window.devicePixelRatio||1,2);
  const w=Math.max(1,Math.round(canvas.clientWidth*dpr)),h=Math.max(1,Math.round(canvas.clientHeight*dpr));
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
  if(shadeDirty){bake(sunView);shadeDirty=false;}
  const basis=axes(yaw,pitch),ar=w/h;
  const along=v=>Math.abs(v[0])*dimensions[0]+Math.abs(v[1])*dimensions[1]+Math.abs(v[2])*dimensions[2];
  const half=Math.max(along(basis[1]),along(basis[0])/ar)*.541/zoom;
  const proj=projection(basis,centre,half*ar,half,span*4.5);
  gl.viewport(0,0,w,h);gl.clearColor(.852,.852,.852,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.useProgram(solid);gl.uniformMatrix4fv(u.projection,false,proj);gl.uniformMatrix4fv(u.sunProjection,false,sunView);
  gl.uniform3fv(u.eye,basis[2]);gl.uniform3fv(u.sun,sunAxes[2]);
  gl.uniform4f(u.floorFrame,centre[0],ground-.0003*span,centre[2],span);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,depth);
  gl.uniform1i(u.floorPass,1);gl.drawArrays(gl.TRIANGLES,0,6);
  gl.uniform1i(u.floorPass,0);drawBatches();
  if(gl.getError()!==gl.NO_ERROR){fatal(Error('WebGL drawing failed'));return;}
  canvas.dataset.study=code;canvas.dataset.triangles=String(head.triangles[code]);
  canvas.dataset.camera=[yaw,pitch,zoom].map(f=>f.toFixed(4)).join(',');
  notice(selection);
 }
 function schedule(){if(!pending)pending=requestAnimationFrame(draw);}
 function pose(kind='angle'){
  let [x,y]=presets[code];
  if(kind==='front'){x=0;y=code==='0'?34:code==='X'?14:5;}
  if(kind==='high'){x=code==='X'?0:12;y=code==='X'?78:66;}
  yaw=x*PI/180;pitch=y*PI/180;zoom=1;selection=kind;schedule();
 }
 function show(letter){
  if(letter===code){schedule();return;}
  code=letter;bindStudy(code);
  const box=head.box[code];
  centre=[0,1,2].map(i=>(box[i]+box[i+3])*.5);
  dimensions=[0,1,2].map(i=>box[i+3]-box[i]);ground=box[1];span=Math.hypot(...dimensions);
  sunView=projection(sunAxes,centre,span*.57,span*.57,span*.68);
  shadeDirty=true;pose();
 }
 function turn(dx,dy){
  yaw-=dx;pitch=clamp(pitch+dy,.035,1.51);selection='';schedule();
 }
 function scale(f){zoom=clamp(zoom*f,.6,code==='X'?9:4.5);schedule();}
 const pointers=new Map();
 function distance(){
  let v=[...pointers.values()];return Math.hypot(v[1].x-v[0].x,v[1].y-v[0].y);
 }
 canvas.addEventListener('pointerdown',e=>{
  if(e.button!==0||pointers.size===2)return;
  canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 });
 canvas.addEventListener('pointermove',e=>{
  const a=pointers.get(e.pointerId);if(!a)return;
  let d=pointers.size===2?distance():0;
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(d>1){scale(distance()/d);return;}
  turn((e.clientX-a.x)*.007,(e.clientY-a.y)*.006);
 });
 for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,e=>pointers.delete(e.pointerId));
 canvas.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(-e.deltaY*(e.deltaMode?0.045:.0012)));},{passive:false});
 canvas.addEventListener('dblclick',()=>pose());
 const observer=new ResizeObserver(()=>schedule());observer.observe(canvas);
 return {show,pose,scale,turn,schedule};
}
