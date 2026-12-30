/* Input, album, collection and navigation within the invented exhibition. */
(()=>{
 'use strict';
 const $=id=>document.getElementById(id),all=q=>Array.from(document.querySelectorAll(q));
 const ui=$('app'),body=document.body,canvas=$('world'),panel=$('panel');
 const art=WhiteWalk.expand(JSON.parse($('set').textContent),makeExhibit);
 const photos=JSON.parse($('cardsData').textContent),keys=Object.keys(photos);
 const views={...art.views,E:WhiteWalk.stages.E,F:WhiteWalk.stages.F};
 const shelf='yizhi-shiguang-r5-planes',safe=WhiteWalk.clamp;
 const two=x=>String(x).padStart(2,'0'),grp=id=>views[id].room?id:'X';
 const icon=(id,c='')=>'<svg class="'+c+'" aria-hidden="true"><use href="#'+id+'"/></svg>';
 let saved=[],keep=false;
 try{
   const a=JSON.parse(localStorage.getItem(shelf)||'[]');if(Array.isArray(a))saved=a;
   localStorage.setItem(shelf,JSON.stringify(saved));keep=true;
 }catch(_){}
 let engine=null,open=false,loading=false,capture=false,requested=0,returnFocus=null;
 let burst=null,toastHandle=0,last=0,quiet=0,tick=0,topMsg=0;
 let touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0;
 let garden=true,hints=true,run=false,firstAction=false,serial=0,overviewFrame=null;
 const album=[],held=new Set(),drags=new Map(),axes=[{x:0,y:0,id:null},{x:0,y:0,id:null}];
 const p=new WhiteWalk.Walk(saved,found);
 p.enter('X');
 const gliders=[...p.items];
 for(const key of ['E','F'])WhiteWalk.stages[key].items.forEach((v,i)=>gliders.push({key:key+i,tag:v[3]}));
 const active=()=>open&&!panel.open&&!document.hidden;
 function label(id){return (views[id].room?'虚构':'')+views[id].title;}
 function info(txt,ms=1840){
   clearTimeout(toastHandle);
   $('toast').textContent=txt;$('toast').hidden=false;
   toastHandle=setTimeout(()=>{$('toast').hidden=true;},ms);
 }
 function persist(){
   try{localStorage.setItem(shelf,JSON.stringify([...p.found]));keep=true;}catch(_){keep=false;}
 }
 function found(item){
   burst={...item,time:p.time};persist();updateCount();
   if(p.found.size===WhiteWalk.keys.length)info('48 架全部拾齐！去收藏册看看这趟旅程。',5600);
   else if(p.count===p.items.length)info(p.stage.room?'这一页收齐了，换一处继续吧。':'校园室外已收齐，看看两个想象室内吧。',3200);
   else info('拾到「'+item.tag+'」  '+p.found.size+' / '+WhiteWalk.keys.length,1480);
 }
 function updateCount(){
   $('tally').textContent=two(p.found.size);$('score').dataset.total=p.found.size;
   $('begin').firstElementChild.textContent=open||p.found.size||firstAction?'继续漫游':'开始漫游';
 }
 function reflect(){
   body.classList.toggle('touch',touch);body.classList.toggle('over',p.over);
   $('stickToggle').setAttribute('aria-pressed',touch);
   $('hintToggle').setAttribute('aria-pressed',hints);
   $('gardenToggle').setAttribute('aria-pressed',garden);
   $('run').setAttribute('aria-pressed',run);
   $('high').setAttribute('aria-pressed',p.over);$('view').setAttribute('aria-pressed',p.first&&!p.over);
   $('perspective').textContent=p.over?'全':p.first?'一':'三';
   $('name').textContent=label(p.corner);
   $('places').dataset.corner=p.corner;
   $('leftStick').lastElementChild.textContent=p.over?'缩放':'移动';
   $('rightStick').lastElementChild.textContent=p.over?'环绕':'视角';
   $('coach').classList.toggle('quiet',p.over);
   $('floating').hidden=!p.over;
   $('leftStick').setAttribute('aria-label',p.over?'左摇杆，缩放':'左摇杆，移动');
   $('rightStick').setAttribute('aria-label',p.over?'右摇杆，环绕':'右摇杆，转动视角');
   $('high').setAttribute('aria-label',p.over?'退出全景 F':'全景 F');
   if(p.over)$('floating').textContent='拖动旋转 · 滚轮缩放 · F 返回';
   updateCount();
 }
 function hint(){
   const el=$('locator'),o=p.nearby();el.hidden=!hints||p.over||!o;
   if(el.hidden)return;
   $('bearing').style.transform='rotate('+o.bearing+'rad)';
   const message=o.high&&o.d<2.6?'跳起接住「'+o.tag+'」':o.d>14?'纸飞机 · '+o.tag:'「'+o.tag+'」'+(o.high?' 在高处':' 在附近');
   if($('hint').textContent!==message)$('hint').textContent=message;
 }
 function handleInput(){
   const n=(s)=>held.has(s)?1:0,joy=axes[0],eye=axes[1];
   return {forward:n('KeyW')-n('KeyS')-joy.y,right:n('KeyD')-n('KeyA')+joy.x,
     turn:1.89*(n('ArrowRight')-n('ArrowLeft')+eye.x),tilt:1.341*(n('ArrowUp')-n('ArrowDown')-eye.y),
     run:n('ShiftLeft')||n('ShiftRight')||run};
 }
 function advance(t=performance.now()){
   if(!active()||!last){last=t;return;}
   if(t<=last)return;
   let span=(t-last)/1000;last=t;
   p.step(handleInput(),span);
 }
 function stop(){
   held.clear();drags.clear();last=0;p.halt();
   axes.forEach((o,i)=>{o.x=o.y=0;o.id=null;$(i?'rightStick':'leftStick').firstElementChild.style.transform='';});
   if(document.pointerLockElement===canvas)document.exitPointerLock?.();
   if(requested)cancelAnimationFrame(requested);requested=0;
 }
 function go(){if(active()&&!requested)requested=requestAnimationFrame(frame);}
 function frame(){
   requested=0;if(!active())return;
   try{
     advance();
     if(burst&&p.time-burst.time>.69)burst=null;
     // Freeze the illustration in overview until the viewer changes its angle.
     const view=p.over?[p.id,p.corner,p.topYaw,p.topPitch,p.topZoom,canvas.clientWidth,canvas.clientHeight,devicePixelRatio].join('/') : null;
     if((!view||view!==overviewFrame)&&engine.ready()){
       engine.draw(p,{burst,garden});
       overviewFrame=view;
       canvas.dataset.ready='true';tick++;
     }
     hint();
     if(!touch&&p.time>quiet)$('coach').classList.add('quiet');
     canvas.dataset.air=String(p.air);
     canvas.dataset.jumps=String(p.jumps);
     canvas.dataset.landings=String(p.landings);
     go();
   }catch(err){failed(err);}
 }
 function failed(error){
   open=loading=false;overviewFrame=null;stop();$('hud').hidden=true;$('cover').hidden=false;
   canvas.dataset.ready='false';$('begin').disabled=false;$('begin').removeAttribute('aria-busy');
   $('message').textContent='暂时无法打开三维画面。请在支持 WebGL 2 与解压流的新版浏览器中打开文件。仍可从取景册查看预览。';
   $('message').classList.add('problem');updateCount();
   ui.dataset.reason=String(error).slice(0,320);
   engine=null;
 }
 function moveTo(id){
   if(!keys.includes(id))return;
   stop();p.enter(grp(id),id);burst=null;quiet=p.time+12;
   reflect();hint();canvas.focus({preventScroll:true});go();
   info(views[id].caption,3380);
 }
 async function start(id){
   if(loading)return;
   loading=true;
   if(panel.open)panel.close();
   const b=$('begin');b.disabled=true;b.setAttribute('aria-busy','true');b.firstElementChild.textContent='载入模型';
   $('message').textContent='';$('message').classList.remove('problem');
   try{
     if(!engine){
       await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
       engine=await openPlayRenderer(canvas,failed);
     }
     if(!loading)return;
     if(id)p.enter(grp(id),id);
     canvas.dataset.ready='false';
     // The cover stays visible until the first WebGL frame has been drawn.
     // Waiting for the GPU also keeps the movement clock stopped during loading.
     const nextFrame=()=>new Promise(ok=>requestAnimationFrame(ok));
     b.firstElementChild.textContent='点亮场景';
     await nextFrame();
     while(loading&&engine&&!engine.ready())await nextFrame();
     if(!loading||!engine)return;
     engine.draw(p,{burst:null,garden});
     while(loading&&engine&&!engine.ready())await nextFrame();
     if(!loading||!engine)return;
     b.removeAttribute('aria-busy');last=0;
     canvas.dataset.ready='true';
     canvas.dataset.jumps=String(p.jumps);
     canvas.dataset.landings=String(p.landings);
     canvas.dataset.air=String(p.air);
     firstAction=open=true;overviewFrame=null;delete ui.dataset.reason;$('cover').hidden=true;$('hud').hidden=false;loading=false;b.disabled=false;
     quiet=p.time+12;reflect();hint();go();canvas.focus({preventScroll:true});
     info(views[p.corner].caption,3640);
   }catch(error){failed(error);}
 }
 function home(){
   open=false;stop();panel.close();$('cover').hidden=false;$('hud').hidden=true;
   $('begin').focus();reflect();
 }
 function toggle(){
   if(p.over)p.overview();p.first=!p.first;quiet=p.time+5;reflect();hint();
   info(p.first?'第一人称 · 只拍风景':'第三人称 · 和小檐同框',1450);go();
 }
 function overhead(){p.overview();reflect();hint();go();}
 function reset(){moveTo(p.corner);info('回到「'+label(p.corner)+'」',1500);}
 function save(url,file){
   const a=document.createElement('a');a.href=url;a.download=file;a.style.display='none';
   document.body.append(a);a.click();a.remove();
 }
 function shoot(){
   if(!active()||capture||!engine)return;
   advance();capture=true;
   const site=p.corner,mode=p.over?'全景':p.first?'第一人称':'第三人称';
   try{
     engine.draw(p,{photo:true});overviewFrame=null;
     // Read the back buffer synchronously with the clean draw, before WebGL
     // presents the next frame. Both DOM graphics and pickups are omitted.
     canvas.toBlob(blob=>{
       capture=false;
       if(!blob||blob.size<256){info('本次取景没有保存，请再试一次。');return;}
       const stamp=new Date().toISOString().replaceAll(/[^0-9]/g,'').slice(0,17);
       const url=URL.createObjectURL(blob),name='一职-'+label(site)+'-'+stamp+'-'+two(++serial)+'.png';
       album.unshift({name,url,site,mode});
       if(album.length>12)URL.revokeObjectURL(album.pop().url);
       $('albumButton').classList.add('hasPhotos');$('albumButton').dataset.photos=album.length;
       $('flash').classList.remove('take');void $('flash').offsetWidth;$('flash').classList.add('take');
       save(url,name);info('照片已放入本次相册，可再次下载。',2120);
       if(panel.open&&panel.dataset.book==='album')showPhotos();
     },'image/png');
     go();
   }catch(_){capture=false;info('取景失败，请再试一次。');}
 }
 function spot(id){
   const group=gliders.filter(q=>q.key[0]===id),amount=group.filter(q=>p.found.has(q.key)).length;
   return {group,amount};
 }
 function showCards(){
   const cards=$('cards');cards.replaceChildren();
   keys.forEach((id,i)=>{
     const card=document.createElement('button'),{amount}=spot(id);
     card.dataset.site=id;card.className='card'+(amount===3?' done':'');
     card.setAttribute('aria-current',String(open&&id===p.corner));
     card.innerHTML='<img alt="" src="'+photos[id]+'"><span>'+two(i+1)+'</span><div><strong>'+label(id)+'</strong><em>'+amount+' / 3</em></div>';
     card.addEventListener('click',()=>{if(open){panel.close();moveTo(id);}else start(id);});
     cards.append(card);
   });
 }
 function showBadges(){
   $('badges').replaceChildren();$('restoreMessage').textContent='';
   const count=p.found.size;
   $('status').textContent=count===WhiteWalk.keys.length?'校园采风完成 · 48 架纸飞机全部收齐。相册仍可继续拍照。':'已收集 '+count+' / 48 架纸飞机。每个取景点各有 3 架。';
   $('persistence').textContent=keep?'当前浏览器可保存进度。换设备或移动网页文件前，可以导出一份。':'浏览器没有开放本地储存。关闭页面前请导出进度，下次可读取。';
   for(const id of keys){
      const el=document.createElement('div'),{group,amount}=spot(id);el.className='strip';
      el.innerHTML='<strong>'+label(id)+'　'+amount+'/3</strong><div>'+group.map(q=>'<span class="'+(p.found.has(q.key)?'picked':'missing')+'">'+icon('fold','plane')+q.tag+'</span>').join('')+'</div>';
      $('badges').append(el);
   }
 }
 function showPhotos(){
   $('pictures').replaceChildren();
   if(!album.length){$('pictures').innerHTML='<p>还没有照片。按 P 或点相机拍下第一张。</p>';return;}
   for(const {url,name,site,mode} of album){
      const el=document.createElement('div');el.className='photo';
      el.innerHTML='<img alt="'+label(site)+' · '+mode+'" src="'+url+'"><div><b>'+label(site)+'</b><a href="'+url+'" download="'+name+'">'+icon('down')+'下载</a></div>';
      $('pictures').append(el);
   }
 }
 function show(name){
   if(loading||panel.open)return;
   stop();returnFocus=document.activeElement;
   panel.dataset.book=name;
   const names={spots:'取景册',collection:'纸飞机收藏册',album:'本次相册',instructions:'玩法与设置'};
   $('panelTitle').textContent=names[name];
   for(const id in names)$(id).hidden=id!==name;
   if(name==='spots')showCards();
   if(name==='collection')showBadges();
   if(name==='album')showPhotos();
   if(name==='instructions'){$('helpReset').hidden=!open;$('home').hidden=!open;$('continue').textContent=open?'继续漫游':'返回封面';}
   panel.showModal();$('scroll').scrollTop=0;$('close').focus({preventScroll:true});
 }
 $('store').onclick=()=>{
   const json=JSON.stringify({edition:'shiguang-2',found:[...p.found]});
   const url=URL.createObjectURL(new Blob([json],{type:'application/json'}));
   save(url,'白檐拾光-'+two(p.found.size)+'.json');setTimeout(()=>URL.revokeObjectURL(url),12000);
 };
 $('restore').onclick=()=>$('pickup').click();
 $('pickup').onchange=async ev=>{
   const f=ev.target.files[0];ev.target.value='';if(!f)return;
   try{
     if(f.size>4096)throw Error('size');
     const a=JSON.parse(await f.text());
     if(a.edition!=='shiguang-2'||!Array.isArray(a.found)||!a.found.every(x=>WhiteWalk.keys.includes(x)))throw Error('format');
     a.found.forEach(x=>p.found.add(x));persist();updateCount();showBadges();
     $('restoreMessage').textContent='进度已合并。';
   }catch(_){$('restoreMessage').textContent='请选取本版导出的 JSON 进度文件。';}
 };
 function close(){if(panel.open)panel.close();}
 panel.addEventListener('close',()=>{
   if(open){canvas.focus({preventScroll:true});last=0;go();}
   else if(returnFocus?.isConnected)returnFocus.focus({preventScroll:true});
 });
 panel.addEventListener('click',e=>{
   if(e.target===panel){
     const r=panel.getBoundingClientRect();
     if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close();
   }
 });
 for(const b of all('[data-open]'))b.onclick=()=>show(b.dataset.open);
 for(const b of all('.expand')){
   b.hidden=!document.fullscreenEnabled;
   b.onclick=async()=>{try{
     if(document.fullscreenElement)await document.exitFullscreen();
     else await document.documentElement.requestFullscreen();
   }catch(_){if(open)info('此浏览器未允许全屏。');}};
 }
 $('close').onclick=$('continue').onclick=close;
 $('home').onclick=home;$('begin').onclick=()=>start();
 $('helpReset').onclick=()=>{if(open){close();reset();}};
 $('hud').addEventListener('click',ev=>{if(!panel.open)canvas.focus({preventScroll:true});});
 $('high').onclick=overhead;$('reset').onclick=reset;$('view').onclick=toggle;$('snap').onclick=shoot;
 $('stickToggle').onclick=()=>{touch=!touch;stop();reflect();};
 $('hintToggle').onclick=()=>{hints=!hints;reflect();hint();};
 $('gardenToggle').onclick=()=>{garden=!garden;overviewFrame=null;reflect();};
 $('run').onclick=()=>{advance();run=!run;reflect();};
 $('jump').addEventListener('pointerdown',ev=>{if(!active())return;ev.preventDefault();advance();p.jump();go();});
 $('jump').addEventListener('click',ev=>{if(ev.detail===0&&active())p.jump();});
 const movement=['KeyW','KeyA','KeyS','KeyD','ShiftLeft','ShiftRight','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'];
 const acts={KeyV:toggle,KeyR:reset,KeyP:shoot,KeyF:overhead,KeyM:()=>show('spots'),KeyH:()=>show('instructions'),Space:()=>p.jump()};
 window.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||loading)return;
   if(panel.open){
     if(!e.repeat&&((e.code==='KeyM'&&panel.dataset.book==='spots')||(e.code==='KeyH'&&panel.dataset.book==='instructions')))close();
     return;
   }
   if(!active()){
     if(!e.repeat&&e.code==='Enter'&&!e.target.closest('button')){e.preventDefault();start();}
     if(e.code==='KeyH')show('instructions');if(e.code==='KeyM')show('spots');
     return;
   }
   if(e.code==='Space'&&e.target.closest('button:focus-visible'))return;
   if(movement.includes(e.code)){e.preventDefault();if(!held.has(e.code)){advance();held.add(e.code);}go();}
   else if(acts[e.code]){e.preventDefault();if(!e.repeat){advance();acts[e.code]();go();}}
 });
 window.addEventListener('keyup',e=>{if(held.has(e.code)){if(active())advance();held.delete(e.code);}});
 for(const [i,id]of ['leftStick','rightStick'].entries()){
   const el=$(id),obj=axes[i],knob=el.firstElementChild;
   function move(e){
     if(obj.id!==e.pointerId||!active())return;
     advance();
     const r=el.getBoundingClientRect(),rad=.359*r.width;
     const dx=e.clientX-r.left-.5*r.width,dy=e.clientY-r.top-.5*r.height;
     const length=Math.hypot(dx,dy),f=Math.max(rad,length);
     obj.x=length<.064*rad?0:dx/f;obj.y=length<.064*rad?0:dy/f;
     knob.style.transform='translate('+(rad*obj.x)+'px,'+(rad*obj.y)+'px)';go();
   }
   el.addEventListener('pointerdown',e=>{
     if(obj.id!==null||!active())return;e.preventDefault();obj.id=e.pointerId;el.setPointerCapture(e.pointerId);move(e);
   });
   el.addEventListener('pointermove',move);
   for(const t of ['pointerup','pointercancel','lostpointercapture'])el.addEventListener(t,e=>{
     if(obj.id===e.pointerId){if(active())advance();obj.id=null;obj.x=obj.y=0;knob.style.transform='';}
   });
 }
 function spacing(){const [a,b]=drags.values();return Math.hypot(a.x-b.x,a.y-b.y);}
 function look(x,y){p.look(x*.0041,-y*.00372);go();}
 canvas.addEventListener('pointerdown',e=>{
   if(!active()||e.button!==0||drags.size>=2||document.pointerLockElement===canvas)return;
   canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);drags.set(e.pointerId,{x:e.clientX,y:e.clientY});
 });
 canvas.addEventListener('pointermove',e=>{
   if(!active())return;
   if(document.pointerLockElement===canvas){look(e.movementX,e.movementY);return;}
   const old=drags.get(e.pointerId);if(!old)return;
   advance();const dist=drags.size===2?spacing():0;
   drags.set(e.pointerId,{x:e.clientX,y:e.clientY});
   if(dist>1){p.zoom(Math.log(dist/Math.max(1,spacing())));go();}
   else look(e.clientX-old.x,e.clientY-old.y);
 });
 for(const t of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(t,e=>drags.delete(e.pointerId));
 canvas.addEventListener('wheel',e=>{
   if(!active())return;
   e.preventDefault();p.zoom(e.deltaY*(e.deltaMode?.053:.0012));go();
 },{passive:false});
 canvas.addEventListener('dblclick',async()=>{
   if(!active()||touch||!canvas.requestPointerLock)return;
   try{await canvas.requestPointerLock();drags.clear();info('鼠标已锁定，按 Esc 释放。');}catch(_){info('请按住并拖动画面环视。');}
 });
 window.addEventListener('blur',()=>{stop();go();});
 document.addEventListener('visibilitychange',()=>{stop();go();});
 window.addEventListener('focus',go);
 window.addEventListener('resize',go);
 reflect();
})();
