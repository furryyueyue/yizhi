(()=>{
'use strict';
const $=s=>document.getElementById(s),items=q=>Array.from(document.querySelectorAll(q));
const [groups,titles]=JSON.parse($('data').textContent),two=x=>String(x).padStart(2,'0');
const big=$('large'),zoomed=$('bigPhoto'),campus=$('campus'),pins=$('pins');
const refs=items('[data-id]'),photos=items('img.detail');
let group=0,choice=0,scale=1,x=0,y=0;
function print(i){
 const all=groups[group][2];
 choice=(i+all.length)%all.length;
 const key=all[choice];
 for(const im of photos)im.hidden=Number(im.dataset.print)!==key;
 $('plate').textContent='X'+two(key);
 $('scene').textContent=titles[key];
 items('#tabs button').forEach((btn,j)=>btn.setAttribute('aria-pressed',String(j===choice)));
 const pic=document.querySelector('.detail:not([hidden])');
 $('photos').style.background=matte(pic);
}
function matte(img){
 if(!img||!img.complete||!img.naturalWidth)return '#bcbcb9';
 try{
 const c=document.createElement('canvas');c.width=c.height=1;
 const g=c.getContext('2d');g.drawImage(img,1,1,1,1,0,0,1,1);return 'rgb('+[...g.getImageData(0,0,1,1).data].slice(0,3).join(',')+')';
 }catch(_){return '#999';}
}
function align(){ $('panel').style.setProperty('--back',matte(campus)); }
campus.addEventListener('load',align);align();
function show(i,origin=''){
 group=(i+groups.length)%groups.length;
 const [name,caption,images]=groups[group];
 for(const b of refs)b.setAttribute('aria-pressed',String(Number(b.dataset.id)===group));
 $('number').textContent=two(group);
 $('name').textContent=name;
 $('description').textContent=caption;
 const options=$('tabs');options.replaceChildren();
 if(images.length>1)images.forEach((pic,id)=>{
   const b=document.createElement('button');b.textContent=id+1;
   b.type='button';b.title=titles[pic];b.setAttribute('aria-label','第 '+(id+1)+' 张，'+titles[pic]);
   b.onclick=()=>print(id);options.append(b);
 });
 print(0);
 if(origin==='pin'&&$('photos').getBoundingClientRect().bottom>innerHeight+24){
   const r=$('switch').getBoundingClientRect();
   window.scrollBy({top:Math.min(Math.max(0,r.bottom-innerHeight+18),Math.max(0,$('detail').getBoundingClientRect().top-8)),behavior:'instant'});
 }else if(origin==='list'||origin==='start'){
   const narrow=matchMedia('(max-width:805px)').matches;
   if(origin==='start'||!narrow)window.scrollTo(0,0);
   else $('detail').scrollIntoView({block:'start'});
 }
}
for(const b of refs)b.onclick=()=>show(+b.dataset.id,b.classList.contains('pin')?'pin':'list');
$('before').onclick=()=>show(group-1);$('after').onclick=()=>show(group+1);
$('overview').onclick=()=>{if(pins.hidden)toggle();show(0,'start');};
function toggle(){
 pins.hidden=!pins.hidden;
 $('labels').textContent=pins.hidden?'显示编号':'隐藏编号';
 $('labels').setAttribute('aria-pressed',String(!pins.hidden));
}
$('labels').onclick=toggle;
function paint(){
 let frame=Math.min(big.clientWidth/zoomed.naturalWidth,big.clientHeight/zoomed.naturalHeight);
 let a=Math.max(0,(zoomed.naturalWidth*frame*scale-big.clientWidth)/2);
 let b=Math.max(0,(zoomed.naturalHeight*frame*scale-big.clientHeight)/2);
 x=Math.min(a,Math.max(-a,x));y=Math.min(b,Math.max(-b,y));
 zoomed.style.transform='translate('+x+'px,'+y+'px) scale('+scale+')';
 $('fitted').textContent=Math.round(scale*100)+'%';
}
function fit(){scale=1;x=y=0;paint();}
function zoom(k,dx=0,dy=0){
 const s=scale;scale=Math.max(1,Math.min(6,k*s));
 x=dx+(x-dx)*scale/s;y=dy+(y-dy)*scale/s;paint();
}
const active=new Map();
function expand(el){
 zoomed.onload=fit;zoomed.src=el.src;zoomed.alt=el.alt;
 big.showModal();document.body.style.overflow='hidden';fit();$('close').focus();
}
$('oneZoom').onclick=()=>expand(document.querySelector('.detail:not([hidden])'));
$('photos').onclick=e=>{if(e.target.tagName==='IMG')expand(e.target);};
$('allZoom').onclick=()=>expand(campus);
campus.style.cursor='zoom-in';campus.onclick=()=>expand(campus);
$('smaller').onclick=()=>zoom(1/1.4);$('larger').onclick=()=>zoom(1.4);$('fitted').onclick=fit;
$('close').onclick=()=>big.close();
big.onclose=()=>{active.clear();document.body.style.overflow='';};
zoomed.addEventListener('wheel',e=>{
 e.preventDefault();zoom(Math.exp(-e.deltaY*.0016),e.clientX-big.clientWidth/2,e.clientY-big.clientHeight/2);
},{passive:false});
zoomed.addEventListener('dblclick',()=>scale>1?fit():zoom(2));
zoomed.ondragstart=()=>false;
zoomed.onpointerdown=e=>{
 if(active.size>=2||e.button!==0)return;
 zoomed.setPointerCapture(e.pointerId);active.set(e.pointerId,[e.clientX,e.clientY]);
};
function distance(){const [p,q]=active.values();return Math.hypot(p[0]-q[0],p[1]-q[1]);}
zoomed.onpointermove=e=>{
 const pt=active.get(e.pointerId);if(!pt)return;
 const d=active.size===2?distance():0;
 active.set(e.pointerId,[e.clientX,e.clientY]);
 if(d>0){
   const [p,q]=active.values();zoom(distance()/d,(p[0]+q[0]-big.clientWidth)/2,(p[1]+q[1]-big.clientHeight)/2);
 }else{x+=e.clientX-pt[0];y+=e.clientY-pt[1];paint();}
};
for(const type of ['pointerup','pointercancel','lostpointercapture'])zoomed.addEventListener(type,e=>active.delete(e.pointerId));
document.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey)return;
 if(big.open){
   if(['+','=','-','_','0'].includes(e.key)){
      e.preventDefault();if(e.key==='0')fit();else zoom('+= '.includes(e.key)?1.35:1/1.35);
   }
   return;
 }
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
   e.preventDefault();const d=e.key==='ArrowLeft'?-1:1;
   if(e.target.closest('#tabs')){print(choice+d);$('tabs').children[choice]?.focus();}
   else show(group+d);
 }
 if(e.key==='Home'){e.preventDefault();show(0,'start');}
});
window.addEventListener('resize',()=>{if(big.open)paint();});
show(0);
})();
