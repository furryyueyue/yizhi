/* Six independent, invented play spaces around six display pieces.
   This is a local Y-up coordinate frame for each piece, never a site map.
   All gameplay state is deterministic at the substep level, independent of GL. */
const WhiteWalk=(()=>{
 'use strict';
 const {sin,cos,abs,hypot,PI,atan2,exp,min,max,ceil}=Math;
 const clamp=(x,a,b)=>min(b,max(a,x)),wrap=a=>atan2(sin(a),cos(a));
 const stages={
  A:{title:'门楼',chapter:'檐下初见',caption:'第一架纸飞机在前方。试着抬头，拍下屋顶的四个字。',start:[0,44,0,.108],box:[-54,46,1.24,56],
     items:[[0,36,0,'晨光'],[-24,15.8,1,'树影'],[3,4.24,0,'檐下']],focus:[0,12.7,1],range:63},
  B:{title:'白廊',chapter:'沿廊听风',caption:'沿庭院的树影找纸飞机，站在两翼之间向上看。',start:[0,33,0,.126],box:[-21,21,-11.9,41],
     items:[[0,24,0,'成双'],[-10.1,18.91,0,'窗格'],[0,-6.6,1,'穿堂风']],focus:[0,8,.5],range:38},
  C:{title:'弧楼',chapter:'弯弯的天际线',caption:'试试宽阶中间的坡段，登上平台回望弧形檐口。',start:[0,36,0,.10],box:[-25.6,25.6,1,44],
     items:[[0,30,0,'半月'],[12.23,20,1,'百叶'],[-8.26,12.45,0,'上弦']],focus:[0,6,2.8],range:42},
  D:{title:'风雨操场',chapter:'半场的回声',caption:'绕过树池和长凳，去半场上看看篮网。',start:[3.58,37,0,.084],box:[-26.4,25.7,-2.03,44],
     items:[[3.58,28,0,'哨声'],[3.58,15.6,0,'屋盖'],[-18.66,5.24,1,'空心球']],focus:[-1.6,7,2],range:44},
  E:{title:'午间食堂',chapter:'开饭啦',caption:'在桌凳之间穿行，找找哪一排有成套的餐盘。',start:[0,4.29,0,-.138],box:[-6.41,6.34,-2.27,4.5],
     items:[[0,1.55,0,'开饭'],[-4.5,-1.62,0,'小碗'],[3.18,1.57,0,'靠窗']],focus:[0,1.23,0],range:10.72,room:true},
  F:{title:'几何教室',chapter:'下一节几何',caption:'到黑板前看看立体几何题，也别错过桌上的练习册。',start:[1.57,4.23,0,-.12],box:[-5.05,4.99,-4.05,4.4],
     items:[[1.57,1.47,0,'线段'],[2.54,-3.03,0,'圆锥'],[-1.54,1.56,0,'棱角']],focus:[0,1.25,.26],range:10,room:true}
 };
 const ids=Object.keys(stages);
 const a=-.373,S=sin(a),C=cos(a);
 function stair(x,z){return [x*C-(z+8.65)*S,x*S+(z+8.65)*C-20.92];}
 function frame(u,v){return [C*u+S*(20.92+v),-S*u+C*(20.92+v)-8.65];}
 const obstacles={};
 for(const id of ids)obstacles[id]=[];
 function rect(id,x,z,w,d,y=50,angle=0){obstacles[id].push([x,z,w/2,d/2,y,cos(angle),sin(angle)]);}
 function trees(id,rows){for(const [x,z,r] of rows)obstacles[id].push([x,z,r,0,4.6]);}
 // Barriers are deliberately conservative. Cutaway backs have no openings.
 rect('A',-33.4,5.85,43.7,9.79,1.45);rect('A',19.94,6,16.85,9.6,2.2);
 rect('A',37.03,4.24,19.94,6.89,22,-.383);
 rect('A',-39,1.21,56,5.7);rect('A',34,1.7,47,4.1);
 for(const side of [-1,1]){
  rect('A',side*8.29,.22,2.1,2.38);
  rect('B',side*12.2,-2.3,10.9,35.98);
  rect('B',side*3.98,-.13,4.49,23.36,1.2);
  for(const z of [5.38,-3.22])rect('B',side*1.66,z,.626,2.3,1.21);
  for(const z of [11.38,-.93,-12.06])trees('B',[[side*19.25,z,1.93]]);
 }
 trees('A',[[-51.75,7.37,3.45],[-44.92,9.73,2.57],[-32.4,9.92,2.73],[35.88,13.75,2.52],[45.51,13.15,2.915]]);
 trees('C',[[-23.65,3.34,2.16],[-21.98,14.52,2.08],[6.41,17.12,2.42],[14.28,13.45,2.99],[21.91,6.55,3.02]]);
 rect('C',9.284,14.731,3.22,.65,1.2,.61);rect('C',18.643,9.787,3.22,.65,1.2,.61);rect('C',-21.077,9.21,3.22,.65,1.2,-1.141);
 rect('D',3.58,-3.65,31.4,34.98);rect('D',-18.67,-.65,1.32,1.34,3.5);
 trees('D',[[-11.58,17.38,2.74],[-5.96,20.4,1.99],[12.86,20.76,1.97],[18.79,16.29,2.54],[22.03,8.86,2.6],[22.12,-1.98,2.63]]);
 for(const k of [-1,1])rect('D',3.58+k*5.615,20.094,2.74,.65,1.24,.082*k);
 for(const x of [-4.557,-1.682,1.682,4.557])for(const z of [3.051,.153])rect('E',x,z,1.73,1.857,1.1);
 rect('E',-6.335,.28,1.75,7.79,1.52);rect('E',6.16,.41,1.127,1.67,1.38);
 rect('E',6.2,3.28,.82,.82,1.46);rect('E',6.2,-2.42,.83,.81,1.77);
 rect('E',0,-3.56,13.3,2.46,4.3);
 for(const x of [-3.571,-2.757,-.408,.408,2.757,3.571])for(const z of [3.107,1.693,.273,-1.134]){
  rect('F',x,z,.782,.54,.991);rect('F',x,z+.545,.55,.646,1.066);
 }
 for(const side of [-1,1])rect('F',4.119*side,-4.18,1.71,.717,2.05);
 rect('F',-.612,-3.06,1.794,.868,1.45);
 function blocked(id,x,z,rad,height=0){
  for(const [cx,cz,w,d,h,c,s] of obstacles[id]){
   if(height>h)continue;
   const dx=x-cx,dz=z-cz;
   if(!d){if(dx*dx+dz*dz<(rad+w)**2)return true;continue;}
   const qx=max(0,abs(dx*c-dz*s)-w),qz=max(0,abs(dx*s+dz*c)-d);
   if(qx*qx+qz*qz<rad*rad)return true;
  }
  return false;
 }
 let campus=null;
 function ground(id,x,z){
  if(id==='X')return campus.floor(x,z);
  const [l,r,b,t]=stages[id].box;
  if(x<l||x>r||z<b||z>t)return null;
  if(blocked(id,x,z,stages[id].room?.221:.327))return null;
  switch(id){
   case 'A':
    if(abs(x)<=11.44&&z<9.56)return z<6.338?1.278:min(8,ceil((9.56-z)/.43))*1.265/8;
    return 0;
   case 'B':return abs(x)<6.82&&z<13.95?.305:0;
   case 'C':{
    const [u,v]=stair(x,z);
    if(abs(u)<3.191&&v<12.55){
      if(v<.87||abs(u)>2.529||abs(abs(u)-.954)<.282)return null;
      const p=12.29-v;
      if(p<0)return 0;
      if(p>=9.66)return 4.573;
      return min(26,ceil((p-clamp(p-4.212,0,1.237))/.324))*4.542/26;
    }
    if(hypot(x,z+8.65)<22.02||v<2.87&&u>2.5&&u<6.6)return null;
    return 0;
   }
   case 'D':
    if(x<-11.2&&z<14.2)return .089;
    if(z<=18.11&&x>-6.53&&x<13.7)return z<=16.87?.352:min(3,ceil((18.12-z)/.417))*.341/3;
    return 0;
   case 'E':return .095;
   case 'F':return z< -2.39&&abs(x)<3.85?.298:.095;
  }
 }
 function cameraBlocked(id,x,y,z){
  if(id==='X')return campus.camera(x,y,z);
  if(y<.11||blocked(id,x,z,.116,y-.12))return true;
  if(id==='A'&&z<.66||id==='B'&&z< -12.31)return true;
  if(id==='C'&&(hypot(x,z+8.65)<21.52&&y<14))return true;
  if(id==='F'&&(z< -4.26||abs(x)>5.126||y>3.65)||id==='E'&&(z< -2.62||abs(x)>6.467||y>3.92))return true;
  const floor=ground(id,x,z);return floor!==null&&y<floor+.112;
 }
 const keys=ids.flatMap(id=>[0,1,2].map(i=>id+i));
 class Walk{
  constructor(saved=[],notify=()=>{}){
   this.found=new Set(saved.filter(key=>keys.includes(key)));
   this.notify=notify;this.jumps=0;this.landings=0;this.first=false;this.over=false;this.time=0;this.enter('A');
  }
  enter(id,corner='A'){
   if(!ids.includes(id))throw Error('Unknown stage');
   this.id=id;this.stage=stages[id];this.over=false;
   this.corner=id==='X'?corner:id;
   const [x,z,yaw,pitch]=id==='X'?campus.views[corner].place:this.stage.start;
   this.x=x;this.z=z;this.y=this.floor=this.visualY=ground(id,x,z);
   this.vx=this.vz=this.vy=this.phase=this.stride=this.speed=this.jumpBuffer=this.landing=0;
   this.coyote=.11;this.air=false;this.yaw=yaw;this.pitch=pitch;this.facing=PI-yaw;
   this.distance=this.stage.room?3.0:4.41;
   this.topYaw=id==='X'?0:.36;this.topPitch=id==='X'?1.248:.503;this.topZoom=1;
   this.items=this.stage.items.map(([x,z,high,tag,mark],i)=>{
    let base=ground(id,x,z);
    if(base===null)throw Error('Inaccessible token '+id+i);
    return {key:mark||id+i,x,z,tag,high,base,y:base+(high?2.03:mark==='A0'?1.391:1.035)};
   });
   if(this.floor===null)throw Error('Bad start');
  }
  get count(){return this.items.filter(o=>this.found.has(o.key)).length;}
  get next(){return ids[(ids.indexOf(this.id)+1)%ids.length];}
  nearby(){
   let pick=null,d=Infinity;
   for(const o of this.items)if(!this.found.has(o.key)){
    const dist=hypot(o.x-this.x,o.z-this.z);
    if(dist<d){d=dist;pick={...o,d,bearing:wrap(atan2(o.x-this.x,this.z-o.z)-this.yaw)};}
   }
   return pick;
  }
  zoom(delta){
   const factor=exp(clamp(delta,-1,1));
   if(this.over)this.topZoom=clamp(this.topZoom*factor,.54,1.88);
   else if(!this.first)this.distance=clamp(this.distance*factor,1.82,this.stage.room?4.8:8.7);
  }
  look(dx,dy){
   if(this.over){this.topYaw=wrap(this.topYaw+dx);this.topPitch=clamp(this.topPitch+dy,.072,1.547);}
   else{this.yaw=wrap(this.yaw+dx);this.pitch=clamp(this.pitch+dy,-1.23,1.309);}
  }
  jump(){if(!this.over)this.jumpBuffer=.165;}
  halt(){this.vx=this.vz=this.speed=this.stride=this.jumpBuffer=0;}
  overview(){this.halt();this.over=!this.over;}
  move(x,z){
   const h=ground(this.id,x,z);
   if(h===null||h>this.y+.327)return false;
   this.x=x;this.z=z;this.floor=h;return true;
  }
  step(input,elapsed){
   const t=clamp(elapsed,0,.32),n=max(1,ceil(t*100)),dt=t/n;
   for(let k=0;k<n;k++){
    this.time+=dt;
    this.look((input.turn||0)*dt,(input.tilt||0)*dt);
    let ax=input.right||0,ay=input.forward||0;
    if(this.over){
     this.look(-ax*dt*1.22,0);this.zoom(-ay*dt*.827);continue;
    }
    const target=(this.stage.room?(input.run?4.26:2.31):(input.run?9.15:4.52))/max(1,hypot(ax,ay));
    const factor=1-exp(-(this.air?8.62:(ax||ay?15:23))*dt);
    this.vx+=((ax*cos(this.yaw)+ay*sin(this.yaw))*target-this.vx)*factor;
    this.vz+=((ax*sin(this.yaw)-ay*cos(this.yaw))*target-this.vz)*factor;
    if(abs(this.vx)<.002)this.vx=0;if(abs(this.vz)<.002)this.vz=0;
    if(this.jumpBuffer>0&&this.coyote>0){
      this.vy=this.stage.room?4.6:6.47;this.jumps++;this.air=true;this.coyote=0;this.jumpBuffer=0;
    }
    this.jumpBuffer=max(0,this.jumpBuffer-dt);
    const oldX=this.x,oldZ=this.z;
    const dx=this.vx*dt,dz=this.vz*dt;
    if(!this.move(this.x+dx,this.z+dz)){
     this.move(this.x+dx,this.z);this.move(this.x,this.z+dz);
    }
    this.speed=dt>0?hypot(this.x-oldX,this.z-oldZ)/dt:0;
    if(this.speed>.014){
     const face=atan2(this.x-oldX,this.z-oldZ);
     this.facing=wrap(this.facing+wrap(face-this.facing)*(1-exp(-18*dt)));
    }
    this.phase+=this.speed*dt*(this.stage.room?4.47:3.24)/(input.run?1.27:1);
    this.stride+=(clamp(this.speed/(this.stage.room?3.6:6.81),0,1)-this.stride)*(1-exp(-17*dt));
    this.landing*=exp(-17*dt);
    if(!this.air&&this.y-this.floor>.36)this.air=true;
    if(this.air){
      this.coyote=max(0,this.coyote-dt);
      this.vy-=18.7*dt;this.y+=this.vy*dt;
      this.y=max(this.y,this.floor);
      if(this.y<=this.floor&&this.vy<=0){this.landing=clamp(-this.vy/7,0,1);this.landings++;this.air=false;}
    }
    if(!this.air){this.y=this.floor;this.vy=0;this.coyote=.103;}
    this.visualY=this.air?this.y:this.visualY+(this.y-this.visualY)*(1-exp(-25*dt));
    for(const item of this.items){
     if(this.found.has(item.key))continue;
     if(hypot(item.x-this.x,item.z-this.z)<(this.stage.room?.71:1.07)&&
        this.y+.22<item.y&&this.y+1.5>=item.y){
      this.found.add(item.key);this.notify(item);
     }
    }
   }
  }
  camera(aspect){
   const room=this.stage.room;
   if(this.over){
     const el=this.topPitch,az=this.topYaw,dist=this.stage.range*this.topZoom*max(1,(this.id==='X'?.617:.895)/aspect);
     const aim=[sin(az)*cos(el),-sin(el),-cos(az)*cos(el)];
     return {eye:this.stage.focus.map((v,i)=>v-dist*aim[i]),yaw:az,pitch:-el,fov:1.038,actor:true};
   }
   const x=this.x,z=this.z,y=this.visualY,yaw=this.yaw,pitch=this.pitch;
   // The tall phone framing needs space for the roof lettering and the two
   // thumb controls. Keep the shoulder offset small at portrait widths.
   const vertical=clamp((.76-aspect)/.2,0,1);
   const normal=(room?1.222:1.119)+.167*max(0,1-aspect);
   const fov=max(normal+vertical*(room?.09:.164),2*atan2(.379,max(.397,aspect)));
   if(!this.first){
     const d=this.distance,anchor=.89;
     const dx=-sin(yaw)*cos(pitch),dz=cos(yaw)*cos(pitch);
     const dy=max(-.18/d,(room?.21:.247)-sin(pitch));
     let far=d,step=.065;
     for(let u=step;u<d;u+=step){
       if(cameraBlocked(this.id,x+dx*u,y+anchor+dy*u,z+dz*u)){far=max(0,u-2*step);break;}
     }
     if(far>1.02){
       const eye=[x+dx*far,y+anchor+dy*far,z+dz*far];
       let offset=room?0:min(1.026,aspect*(1.41-.27*vertical))*clamp((far-1.45)/2.65,0,1)*max(0,cos(pitch));
       // View over the right shoulder, keeping the next glider in sight.
       for(let t=.135;t<offset+.135;t+=.135){
         const a=min(offset,t);
         if(cameraBlocked(this.id,eye[0]+a*cos(yaw),eye[1],eye[2]+a*sin(yaw))){
           offset=max(0,t-.171);break;
         }
       }
       eye[0]+=offset*cos(yaw);eye[2]+=offset*sin(yaw);
       return {eye,yaw:yaw-atan2(offset,far+6.13),pitch,fov,actor:true};
     }
   }
   return {eye:[x,y+1.324+sin(this.phase*2)*this.stride*.014,z],yaw,pitch,fov,actor:false};
  }
 }
 function expand(plan,make){
  campus=make(plan,{stages,ground,blocked,stair,clamp});
  stages.X=campus.stage;
  if(!ids.includes('X'))ids.push('X');
  keys.splice(0,keys.length,...stages.X.items.map(a=>a[4]),'E0','E1','E2','F0','F1','F2');
  return campus;
 }
 return {stages,ids,keys,Walk,ground,frame,stair,cameraBlocked,clamp,wrap,expand};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=WhiteWalk;
