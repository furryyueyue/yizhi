/* Fictional play surface of the colour model. Positions are local art units.
   No map, real route graph, GPS data, networks or interior transitions. */
function makeExhibit(plan,{stages,ground,blocked,stair,clamp}){
 const {PI,abs,sin,cos,ceil,hypot,min,max}=Math;
 const views={},items=[],extra=[],studies={};
 function place(cx,y,deg){
    const a=deg*PI/180,c=cos(a),s=sin(a);
    return {
      local:(x,z)=>[c*(x-cx)-s*(z+y),s*(x-cx)+c*(z+y)],
      scene:(u,v)=>[cx+u*c+v*s,-y-u*s+v*c],a
    };
 }
 function rect(frame,u,v,w,d,h=100){
    const [x,z]=frame.scene(u,v);
    extra.push([x,z,cos(frame.a),sin(frame.a),w*.5,d*.5,h]);
 }
 function view(id,title,place,group,caption){
    views[id]={id,title,place,caption};group.forEach((p,i)=>items.push([...p,id+i]));
 }
 for(const [id,transform] of Object.entries(plan.studies)){
   const tr=place(...transform);studies[id]=tr;
   let {title,start,caption,items:group}=stages[id];
   if(id==='B'){start=[0,28.61,0,.13];group=group.map((p,i)=>i===1?[-4.36,21.23,0,p[3]]:p);}
   if(id==='C')start=[0,36,0,.135];
   if(id==='D')start=[3.58,34.17,0,.117];
   if(id==='A')start=[0,44.62,0,.213];
   const [u,v,yaw,pitch]=start;
   view(id,title,[...tr.scene(u,v),yaw-tr.a,pitch],group.map(([x,z,h,t])=>[...tr.scene(x,z),h,t]),caption);
 }
 const base=place(0,0,0);
 for(const [, ,x,y,a,w,d,n,kind]of plan.blocks){
    const tr=place(x,y,a),b=['loggia','balcony'].includes(kind);
    rect(tr,0,b?.717:.303,w+(b?7.45:2.43),d+(b?3.383:1.74));
    if(!b&&kind!=='shed')rect(tr,0,d*.5+2.19,13.293,6.663,4.6);
 }
 for(const z of [-104.042,-77.958]){
   rect(base,12.12,z,17.96,13.642);rect(base,-35.371,z,14.21,13.642);
 }
 for(const [x,y,a,type,w,spacing,titles] of plan.courts){
    const tr=place(x,y,a),n=titles.length;
    for(let j=0;j<n;j++)rect(tr,0,(j-(n-1)*.5)*spacing+1.08,w+6.033,14.221);
    // Stanchions below the exhibition galleries. The decks are overhead.
    for(let j=0;j<n-1;j++){
       const v=(j-(n-2)*.5)*spacing;
       for(const s of [-1,1])for(const side of [-1,1])for(let k=0;k<4;k++){
          rect(tr,s*w*.35+side*1.179,v+(k/3-.5)*.996*(spacing-10.7),.47,.47,16.5);
       }
    }
 }
 const [cut,slope]=plan.cut;
 const [dx0,dy0,r0]=plan.training;
 for(const car of plan.cars)rect(place(...car),0,0,4.69,2.08,1.85);
 const [ax,ay]=plan.field;
 rect(base,ax-48.96,-ay,8.59,56.21,9.21);
 for(const side of [-1,1]){
   for(const z of [-ay-54,-ay+54])rect(base,ax+side*39,z,.812,.808,21);
   rect(base,ax,-ay+side*45.46,6.812,2.077,2.79);
   for(const z of [24.35,31.89,38.48])rect(studies.A,side*19.6,z,.641,3.541,1.1);
 }
 rect(studies.A,0,63.71,12.14,6.358,5.4);
 for(const [x,y]of plan.sports)for(const k of [-1,1])rect(base,x,-y+15.13*k,1.384,2.712,3.98);
 for(const [x,y]of plan.volley)rect(base,x,-y,9.51,.131,2.665);
 for(const s of [-1,1])rect(base,plan.mini[0],-plan.mini[1]+20.56*s,3.6,1.211,2.218);
 for(const [x,y,s]of plan.pavilions)rect(base,x,-y,s*10.83,s*10.83,9.8*s);
 rect(base,plan.fan[0],-plan.fan[1]+9.04,26,16,3.79);
 rect(base,plan.oval[0]+1,81.1,53.71,12.317);
 rect(base,plan.oval[0],107.79,10.62,3.44,1.54);
 for(const [kind,x,y,a]of (plan.furniture||[])){
   rect(place(x,y,a*180/PI),0,0,kind==='bench'?3.04:.426,kind==='bench'?.691:.426,kind==='bench'?1.06:5.61);
 }
 const trunks=new Map(),slot=(x,z)=>Math.floor(x/8)*1000+Math.floor(z/8);
 for(const [x,y,r]of plan.trunks){
   const z=-y;const k=slot(x,z);
   if(!trunks.has(k))trunks.set(k,[]);
   trunks.get(k).push([x,z,max(.78,r+.533)]);
 }
 function solid(x,z,y){
   for(const [cx,cz,c,s,w,d,h]of extra){
     if(y>h+.11)continue;
     const a=x-cx,b=z-cz;
     if(abs(c*a-s*b)<w+.322&&abs(s*a+c*b)<d+.322)return true;
   }
   let key=slot(x,z);
   for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
     const group=trunks.get(key+i*1000+j);
     if(group)for(const [cx,cz,r] of group){
       const rad=y<2.36?r:(y<7.25?r+1.65:0);
       if((x-cx)**2+(z-cz)**2<rad*rad)return true;
     }
   }
   return false;
 }
 const banks=plan.ponds.map(list=>{
    const xs=list.map(t=>t[0]),zs=list.map(t=>-t[1]);
    return {list,l:min(...xs),r:max(...xs),b:min(...zs),t:max(...zs)};
 });
 function inWater(x,z){
   for(const {list,l,r,b,t}of banks){
     if(x<l||x>r||z<b||z>t)continue;
     let flag=false;
     for(let i=0,j=list.length-1;i<list.length;j=i++){
       const [a,b]=list[i],[c,d]=list[j];
       if((b> -z)!==(d> -z)&&x<(c-a)*(-z-b)/(d-b)+a)flag=!flag;
     }
     if(flag)return true;
   }
   return false;
 }
 function hero(id,x,z,y){
   const [u,v]=studies[id].local(x,z);
   if(id==='A'){
     if(v>22||v< -17.64||u< -57.063||u>50.77)return undefined;
     if(abs(u)<3.31&&v<1.34){
       if(v< -13.7)return max(0,ceil((17.526+v)/.47)*1.265/8);
       return 1.273;
     }
     if(v< -13.967)return undefined;
     if(v<1.341&&u> -56.9&&u<49.58)return null;
     if(v>1.34&&v<4.52&&abs(u)>8.6&&abs(u)<48)return null;
     if(v>1.34&&v<8.8&&abs(u)<6.83&&abs(u)>3.28)return null;
     if(v>1.34&&v<5.753&&abs(u)>10.82)return null;
     if(blocked('A',u,v,.344,y))return null;
     if(abs(u)<11.45&&v<=9.56)return v<6.34?1.278:min(8,ceil((9.56-v)/.43))*1.265/8;
   }
   if(id==='B'){
     if(abs(u)>22.3||v>19.47||v< -19.31)return undefined;
     if(v< -11.91&&abs(u)<=17.84)return null;
     if(blocked('B',u,v,.327,y))return null;
     if(abs(u)<6.79&&v<13.95)return .305;
   }
   if(id==='C'){
     if(abs(u)>28.4||v>26||v< -16.14)return undefined;
     if(v<1){
       if(abs(u)<21.51||hypot(u-24.101,v+6.761)<2.66)return null;
       return 0;
     }
     if(abs(u)<=25.6)return ground('C',u,v);
   }
   if(id==='D'){
     if(abs(u)>28.2||v>25.87||v< -23.79)return undefined;
     if(blocked('D',u,v,.353,y))return null;
     if(v< -2.03){
       if(u> -12.48&&u<19.77&&v> -22.17)return null;
       if(hypot(u+18.409,v+7.116)<3.09||hypot(u+19.638,v+14.936)<3.134||hypot(u-22.032,v+13.623)<3.18)return null;
     }else if(u>=-26.4&&u<=25.7)return ground('D',u,v);
   }
   return 0;
 }
 const mx=plan.extents[0]*.5-4.81,mz=plan.extents[1]*.5-4.81;
 const library=place(...plan.oval);
 function surface(x,z,y){
   if(x< -mx+max(0,z+plan.shoulder[1])*(mx+4.81+plan.shoulder[0])/(mz+4.81+plan.shoulder[1]))return null;
   if(z+(x-cut)*slope>mz-1.56||abs(x)>mx||abs(z)>mz||hypot(max(0,abs(x)-mx+14.21),max(0,abs(z)-mz+14.21))>14.21)return null;
   if(solid(x,z,y)||inWater(x,z))return null;
   if(Math.abs(x-plan.oval[0])<25&&z>73&&z<110){
      const [dx,dz]=library.local(x,z);
      if((dx/22.627)**2+(dz/13.974)**2<1)return null;
   }
   for(const id of 'ABCD'){
     let h=hero(id,x,z,y);
     if(h!==undefined)return h;
   }
   if(hypot(x-dx0,z+dy0)<r0)return .094;
   if(hypot(x-ax,max(0,abs(z+ay)-32.8))<42.32)return .18;
   if(x>31.8&&x<153.1&&abs(z+98)<39.1)return .153;
   if(x>49&&x<160&&abs(z-194.5)<24.4)return .142;
   return .043;
 }
 function floor(x,z){return surface(x,z,0);}
 function camera(x,y,z){
   if(y<.14)return true;
   if(abs(x)>mx-1||abs(z)>mz-1)return false;
   if(inWater(x,z))return y<.351;
   let h=surface(x,z,y);
   return h===null||y<h+.101;
 }
 Object.assign(views.A,{title:'行政楼',caption:'收下第一架纸飞机，再抬头看看行政楼上方的四个大字。'});
 views.B.title='白廊双翼';views.C.title='乐膳坊';views.D.title='体育馆';
 // Each starting view frames its subject at character height.
 view('P','水岸与小亭',[-57.8,106.3,-1.597,0.095],[[-61.55,106.1,0,'涟漪'],[-58.4,96,1,'折檐'],[-58,115,0,'水色']],'换到第一人称，隔着水面给小亭拍一张照片。');
 view('S','田径场',[100,114,-1.1284,-0.014],[[ax-2.9,-ay+19.5,0,'起跑'],[ax-25,-ay-14,1,'弧线'],[ax+30,-ay-33,0,'白线']],'穿过草坪，在跑道旁边找一架高飞的纸飞机。');
 view('K','三翼庭院',[-127,-96,1.5452,0.164],[[-117,-95,0,'回廊'],[-87,-92.55,1,'书页'],[-71,-92.55,0,'课间']],'点一下人称切换，仔细看看每一层的外廊和桥栏。');
 view('R','生活楼群',[-39,-142,0,.065],[[-39,-153,0,'格子'],[-39,-184,1,'晚霞'],[-40,-217,0,'微风']],'留意两侧明暗交替的阳台，试着拍一张斜侧的照片。');
 view('W','实训组团',[-26,242,-1.6447,0.196],[[-32.9,243,0,'锯齿'],[-33.08,257,1,'飞檐'],[-33.08,286,0,'天窗']],'切换到全景，实训楼锯齿形屋顶的轮廓就显现出来了。');
 view('H','篮球场',[85.7,-87,-0.4335,0.17],[[83.6,-91.1,0,'篮筐'],[59,-81,1,'抛物线'],[119,-76,0,'哨响']],'在并列球场间跑跳，换个角度把篮网框进照片。');
 view('L','弧窗图书楼',[-2,117.4,-.334,.273],[[-4,112,0,'书签'],[-17,116,1,'索引'],[-32,112,0,'圆鼓']],'看看深窗带、疏密交错的竖格，抬头找找圆形的屋顶。');
 view('V','排球场',[56,192.5,0.0476,0],[[56.3,186,0,'垫球'],[91,194.5,1,'扣球'],[141,194.5,0,'绿茵']],'穿过两排球网间的空地，把小足球场的白线也拍进去。');
 view('N','珍膳坊',[83,-223,0,0.289],[[83,-232,0,'午餐'],[92,-229,0,'汽水'],[105,-230,1,'甜品']],'三处食堂各有一座外观模型。取景册中另有独立的虚构食堂。');
 view('T','斜向教学楼',[13,-43,-2.1588,0.197],[[4,-37,0,'走笔'],[-6,-23,1,'折线'],[-8,-33,0,'拐角']],'两组有不同转角的楼翼，适合在阳光下拍建筑的背面。');
 const stage={title:'一职校园',chapter:'白檐拾光',box:[-mx,mx,-mz,mz],items,
              start:views.A.place,focus:[0,5,38],range:683};
 return {stage,views,floor,camera,studies};
}
if(typeof module!=='undefined'&&module.exports)module.exports=makeExhibit;
