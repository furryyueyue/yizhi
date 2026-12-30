const $=id=>document.getElementById(id);
const groups=JSON.parse($('sections').textContent),codes=['X','0','A','B','C','D','E','F'];
const book=[...$('plates').querySelectorAll('figure')].map(f=>({
 node:f,img:f.querySelector('img'),code:f.dataset.group,name:f.dataset.title,
 text:f.querySelector('figcaption').textContent,matte:f.dataset.matte,key:f.dataset.key
}));
const app=$('app'),canvas=$('orbit'),film=$('film'),chapters=$('chapters');
const two=n=>String(n).padStart(2,'0');
let mode='images',index=0,full=false,studio=null,loader=null,busy=false;
const selected=()=>book[index].code;
function setLabel(button,text){button.title=text;button.setAttribute('aria-label',text);}
function el(tag,cls,text){const a=document.createElement(tag);if(cls)a.className=cls;if(text)a.textContent=text;return a;}
function centreWithin(row,btn){
 const r=row.getBoundingClientRect(),b=btn.getBoundingClientRect();
 if(row.scrollWidth>row.clientWidth&&r.width>0&&(b.right>r.right-3||b.left<r.left+3))row.scrollLeft+=b.left-r.left+(b.width-r.width)*.5;
 if(row.scrollHeight>row.clientHeight&&r.height>0&&(b.bottom>r.bottom||b.top<r.top))row.scrollTop+=b.top-r.top+(b.height-r.height)*.5;
}
for(const s of codes){
 const b=el('button','chapter'),thumb=el('img','mini'),label=el('div'),name=el('div','chlabel');
 b.dataset.section=s;thumb.src=book.find(p=>p.code===s).img.src;thumb.alt='';thumb.draggable=false;
 const letter=s==='0'?'00':s;
 const total=book.filter(p=>p.code===s).length;
 name.append(el('span','letter',letter),document.createTextNode(groups[s][0]));label.append(name);
 if('EF'.includes(s))label.append(el('span','tag','虚构室内'));
 b.append(thumb,label,el('span','count',two(total)));
 b.setAttribute('aria-label',groups[s][0]+('EF'.includes(s)?'，虚构室内':'')+'，'+total+' 张图');
 b.onclick=()=>{if(selected()===s&&mode==='model'&&studio)studio.pose();else select(book.findIndex(p=>p.code===s));};
 chapters.append(b);
}
book.forEach((p,i)=>{
 const b=el('button','thumb'),im=el('img');im.src=p.img.src;im.alt='';im.draggable=false;
 b.append(im);b.dataset.key=p.key;b.dataset.num=two(i+1);setLabel(b,two(i+1)+' · '+p.name);
 b.onclick=()=>select(i);film.append(b);
});
function step(d){
 if(mode==='images'){select((index+d+book.length)%book.length);return;}
 const s=codes[(codes.indexOf(selected())+d+codes.length)%codes.length];
 select(book.findIndex(p=>p.code===s));
}
function select(i){resetImage();index=i;update();}
function update(){
 const p=book[index],s=p.code,three=mode==='model',group=groups[s];
 app.classList.toggle('model',three);
 book.forEach((q,k)=>{
  q.node.classList.toggle('current',k===index);q.node.setAttribute('aria-hidden',String(k!==index));
  film.children[k].setAttribute('aria-current',String(k===index));
 });
 codes.forEach((c,k)=>chapters.children[k].setAttribute('aria-current',String(c===s)));
 $('stage').style.setProperty('--matte',three?'#d9d9d9':p.matte);
 $('title').textContent=three?group[1]:p.name;
 $('eyebrow').textContent=(s==='0'?'00':s)+'  /  '+group[0]+('EF'.includes(s)?'  ·  虚构室内':'')+(three?'  ·  三维':'');
 $('note').textContent=three?group[2]:p.text;
 $('hint').textContent=three?'单指拖动旋转，双指缩放。轻触复位键可回到初始角度。':'左右滑动切图，轻触展开后可双指放大。';
 $('counter').replaceChildren(document.createTextNode(two(three?codes.indexOf(s)+1:index+1)),el('span','total',' / '+two(three?codes.length:book.length)));
 $('galleryMode').setAttribute('aria-pressed',String(!three));$('modelMode').setAttribute('aria-pressed',String(three));
 setLabel($('prev'),three?'上一个模型':'上一张');setLabel($('next'),three?'下一个模型':'下一张');
 $('plates').hidden=three;canvas.hidden=!three;
 film.hidden=three;$('controls').hidden=!three;$('floatArrows').hidden=!full||three;
 $('progress').hidden=!busy||!three;
 if(three&&studio){try{studio.show(s);}catch(e){modelFailure(e);return;}}
 requestAnimationFrame(()=>{
  if(!full){centreWithin(chapters,chapters.children[codes.indexOf(s)]);if(!three)centreWithin(film,film.children[index]);}
 });
}
function modelFailure(e){
 console.warn('3D unavailable',e.message);
 mode='images';busy=false;$('fallback').hidden=false;
 $('fallback').textContent='此浏览器暂时无法显示三维模型，已切回实渲图集。可在支持 WebGL 2 和解压流的新版浏览器中打开本文件。';
 if(full)setFull(false);else update();
}
function painted(kind){
 if(mode!=='model')return;
 busy=false;$('progress').hidden=true;
 for(const b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',String(b.dataset.view===kind));
}
async function switchTo(next){
 if(mode===next)return;
 mode=next;$('fallback').hidden=true;
 busy=mode==='model'&&!studio;
 $('progress').textContent='正在读取文件内的三维模型…';
 update();
 if(mode!=='model'||studio)return;
 try{
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  loader=loader||openStudio(canvas,painted,modelFailure);
  studio=await loader;
  if(mode==='model')studio.show(selected());
 }catch(e){loader=null;modelFailure(e);}
}
function setFull(val){
 resetImage();full=val;app.classList.toggle('expanded',full);
 document.body.style.overflow=full?'hidden':'';
 $('expand').querySelector('use').setAttribute('href',full?'#i-exit':'#i-full');
 setLabel($('expand'),full?'返回图册':'展开查看');
 (full?$('expandedControls'):$('dock')).append($('controls'));
 update();if(studio)studio.schedule();
}
$('expand').onclick=()=>setFull(!full);
$('galleryMode').onclick=()=>switchTo('images');
$('modelMode').onclick=()=>switchTo('model');
$('prev').onclick=$('fprev').onclick=()=>step(-1);
$('next').onclick=$('fnext').onclick=()=>step(1);
for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>studio?.pose(b.dataset.view);
$('reset').onclick=()=>studio?.pose();$('in').onclick=()=>studio?.scale(1.24);$('out').onclick=()=>studio?.scale(1/1.24);

const frame=$('plates'),pins=new Map();
let first=null,factor=1,panX=0,panY=0;
function paintImage(){
 const pic=book[index].img,w=frame.clientWidth,h=frame.clientHeight;
 if(!pic.naturalWidth||!w||!h)return;
 let f=Math.min(w/pic.naturalWidth,h/pic.naturalHeight)*factor;
 let limX=Math.max(0,(pic.naturalWidth*f-w)*.5),limY=Math.max(0,(pic.naturalHeight*f-h)*.5);
 panX=Math.max(-limX,Math.min(limX,panX));panY=Math.max(-limY,Math.min(limY,panY));
 pic.style.transform='translate('+panX+'px,'+panY+'px) scale('+factor+')';
 $('imgFit').textContent=Math.round(factor*100)+'%';
 frame.classList.toggle('zoom',factor>1);
}
function resetImage(){
 factor=1;panX=panY=0;first=null;pins.clear();paintImage();
}
function zoomImage(mult,x=0,y=0){
 const old=factor;factor=Math.max(1,Math.min(5,factor*mult));
 panX=x-(x-panX)*factor/old;panY=y-(y-panY)*factor/old;paintImage();
}
$('imgMinus').onclick=()=>zoomImage(1/1.4);
$('imgPlus').onclick=()=>zoomImage(1.4);
$('imgFit').onclick=resetImage;
frame.addEventListener('wheel',e=>{
 if(!full)return;
 e.preventDefault();const r=frame.getBoundingClientRect();
 zoomImage(Math.exp(-e.deltaY*(e.deltaMode ? .042 : .00155)),e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2);
},{passive:false});
frame.addEventListener('pointerdown',e=>{
 if(e.button!==0||pins.size>=2)return;
 frame.setPointerCapture(e.pointerId);pins.set(e.pointerId,[e.clientX,e.clientY]);
 first=pins.size===1?[e.clientX,e.clientY,e.pointerId]:null;
});
function gap(){
 const [a,b]=pins.values();return Math.hypot(b[0]-a[0],b[1]-a[1]);
}
frame.addEventListener('pointermove',e=>{
 const old=pins.get(e.pointerId);if(!old)return;
 const r=pins.size===2?gap():0;
 pins.set(e.pointerId,[e.clientX,e.clientY]);
 if(!full)return;
 if(r>0){
  const [a,b]=pins.values(),z=frame.getBoundingClientRect();
  zoomImage(gap()/r,(a[0]+b[0]-z.width)*.5-z.left,(a[1]+b[1]-z.height)*.5-z.top);
 }else if(factor>1){
  panX+=e.clientX-old[0];panY+=e.clientY-old[1];paintImage();
 }
});
for(const event of ['pointercancel','lostpointercapture'])frame.addEventListener(event,e=>{
 pins.delete(e.pointerId);if(first&&first[2]===e.pointerId)first=null;
});
frame.addEventListener('pointerup',e=>{
 pins.delete(e.pointerId);
 if(!first||first[2]!==e.pointerId)return;
 const dx=e.clientX-first[0],dy=e.clientY-first[1];first=null;
 if(factor===1&&Math.abs(dx)>42&&Math.abs(dx)>Math.abs(dy)*1.4)step(dx<0?1:-1);
 else if(Math.abs(dx)<6&&Math.abs(dy)<6){if(factor>1)resetImage();else setFull(!full);}
});
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key==='Escape'&&full){setFull(false);$('expand').focus();return;}
 if(e.key==='PageDown'||e.key==='PageUp'){step(e.key==='PageDown'?1:-1);e.preventDefault();return;}
 if(mode==='images'){
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1);}
  if(full&&e.key==='0')resetImage();
  if(full&&'+=-_'.includes(e.key)){e.preventDefault();zoomImage('+='.includes(e.key)?1.25:.8);}
  if(e.key==='Home'||e.key==='End'){e.preventDefault();select(e.key==='Home'?0:book.length-1);}
 }else if(studio){
  const dirs={ArrowLeft:[.17,0],ArrowRight:[-.17,0],ArrowUp:[0,.13],ArrowDown:[0,-.13]};
  if(dirs[e.key]){e.preventDefault();studio.turn(...dirs[e.key]);}
  if(e.key==='0')studio.pose();
  if(e.key==='-'||e.key==='_'||e.key==='+'||e.key==='='){e.preventDefault();studio.scale('+='.includes(e.key)?1.18:1/1.18);}
 }
});
window.addEventListener('resize',()=>{if(studio)studio.schedule();if(full&&mode==='images')paintImage();});
update();
