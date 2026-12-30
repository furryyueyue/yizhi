/* Independent box/clip-plane checks for the actual packed game. This measures
   only submitted triangle counts at staged views, not a device frame rate. */
'use strict';
const path=require('node:path'),fs=require('node:fs'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const crypto=require('node:crypto');
const clip=require('./studio_gl.js'), W=require('./play_logic.js'), make=require('./campus_walk.js');
const root=path.resolve(__dirname,'..');
const file=process.argv[2]||path.join(root,'Yizhi-Daylight-Play.html');
const report=process.argv[3]||path.join(root,'checks','visibility.json');
const html=fs.readFileSync(file,'utf8');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const source=name=>html.split('id="'+name+'">')[1].split('</script>')[0].trim();
assert(html.includes(fs.readFileSync(path.join(__dirname,'studio_gl.js'),'utf8').trim()),'Stale visibility code');
for(const name of ['play_logic.js','campus_walk.js','play_render.js','play.js']){
  assert(html.includes(fs.readFileSync(path.join(__dirname,name),'utf8').trim()),'Stale embedded script '+name);
}
const plan=JSON.parse(html.split('<script id="set" type="application/json">')[1].split('</script>')[0]);
const area=W.expand(plan,make),walker=new W.Walk([],()=>{});
const {cos,sin,tan,hypot,max}=Math;
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const totals={file:path.basename(file),sha256:sha(html),testedViews:0,instancesTested:0,disagreements:0,
   method:'8 transformed corners compared with the oriented bounding box against all clip planes. Counts only, no device FPS.',aspectChecks:[]};
const boxes={};
const levelsRaw=zlib.inflateSync(Buffer.from(source('gardenIndices'),'base64'));
const details=JSON.parse(levelsRaw.toString('utf8',4,4+levelsRaw.readUInt32LE(0)));
totals.plantMeshes=Object.keys(details.meshes).length;
totals.firstPlaneChecks=0;totals.thirdPersonFits=0;
totals.worstFirstPlaneNdc=[0,0];
assert(totals.plantMeshes>0);
function decode(code){
  const binary=zlib.inflateSync(Buffer.from(source(code.toLowerCase()+'data'),'base64'));
  const head=JSON.parse(binary.toString('utf8',4,4+binary.readUInt32LE(0)));
  boxes[code]=head.box[code];
  if(code==='X')assert.equal(head.hash,details.source);
  let items=[];
  for(const [k,list]of Object.entries(head.instances[code])){
    const box=head.objectBounds[k],count=head.meshes[k][1]/3;
    for(const t of list){
      const bound=clip.bound(t,box),corners=[];
      for(const i of [0,3])for(const j of [1,4])for(const l of [2,5]){
        corners.push([0,1,2].map(a=>box[i]*t[a]+box[j]*t[4+a]+box[l]*t[8+a]+t[12+a]));
      }
      const r=hypot(box[3]-box[0],box[4]-box[1],box[5]-box[2])*max(...[0,4,8].map(j=>hypot(t[j],t[j+1],t[j+2])))+.01;
      const layers=code==='X'&&details.meshes[k]?[count,...details.meshes[k].map(([at,n])=>n/3)]:null;
      items.push({count,bound,corners,r,layers});
    }
  }
  assert.equal(items.reduce((s,i)=>s+i.count,0),head.triangles[code]);
  return items;
}
function projection({eye,yaw,pitch,fov},aspect,overview,study){
  const a=-yaw,b=-pitch,q=1/tan(fov*.5);
  const x=[cos(a),0,-sin(a)],y=[-sin(a)*sin(b),cos(b),-cos(a)*sin(b)],z=[sin(a)*cos(b),sin(b),cos(a)*cos(b)];
  const [near,far]=overview&&study==='X'?clip.depthRange(eye,z,boxes.X):[overview?.56:.069,overview?4600:156];
  if(overview&&study==='X')assert(near>100 && far>near);
  const depth=(far+near)/(far-near),M=[];
  for(let i=0;i<3;i++)M.push(x[i]*q/aspect,y[i]*q,-z[i]*depth,-z[i]);
  return M.concat(-dot(x,eye)*q/aspect,-dot(y,eye)*q,dot(z,eye)*depth-2*near*far/(far-near),dot(z,eye));
}
const sets={X:decode('X'),E:decode('E'),F:decode('F')};
for(const aspect of [390/844,900/580,844/390]){
  let old=0,kept=0,all=0,views=0,adaptive=0,fullOverview=0,adaptiveOverview=0;
  const trees=[0,0,0];
  for(const id of Object.keys(area.views).concat(['E','F'])){
    let study='EF'.includes(id)?id:'X';
    walker.first=false;walker.enter(study,id);
    for(const mode of ['third','first','overview']){
      if(mode==='first')walker.first=true;
      if(mode==='overview')walker.overview();
      const M=projection(walker.camera(aspect),aspect,walker.over,study),planes=clip.planes(M);
      assert.equal(planes.length,6);
      if(study==='X'&&mode==='third'){
        assert(walker.camera(aspect).actor,'Camera obstruction at '+id);
        totals.thirdPersonFits++;
      }
      if(study==='X'&&mode!=='overview'){
        const item=walker.items.find(t=>t.key===id+'0');
        assert(item);
        for(const lift of [-.103,.103]){
          const ndc=[0,1,2,3].map(j=>M[j]*item.x+M[4+j]*(item.y+lift)+M[8+j]*item.z+M[12+j]);
          assert(ndc[3]>.1,'First collectible behind camera '+id);
          for(let j=0;j<2;j++){
            const v=Math.abs(ndc[j]/ndc[3]);
            assert(v<.96,'First collectible offscreen '+id+' '+aspect+' '+mode+' '+j+' '+v);
            totals.worstFirstPlaneNdc[j]=Math.max(totals.worstFirstPlaneNdc[j],v);
          }
          totals.firstPlaneChecks++;
        }
      }
      totals.testedViews++;
      const lens=clip.gardenLens(M);
      const count=study==='X'&&mode==='third';
      if(count)views++;
      for(const obj of sets[study]){
        totals.instancesTested++;
        const reject=clip.outside(obj.bound,planes);
        const want=planes.some(p=>obj.corners.every(v=>dot(p,v)+p[3]<-.015));
        if(reject!==want)totals.disagreements++;
        let n=obj.count;
        if(!reject&&obj.layers){
          const level=clip.plantLevel(obj.bound,lens,255);
          assert([0,1,2].includes(level));
          assert.equal(clip.plantLevel(obj.bound,lens,level),level);
          n=obj.layers[level];
          assert(n>0&&n<=obj.count);
          if(count)trees[level]++;
        }
        if(!reject&&mode==='overview'&&study==='X'){fullOverview+=obj.count;adaptiveOverview+=n;}
        if(!count)continue;
        all+=obj.count;
        if(!planes.some(p=>dot(obj.bound,p)+p[3] < -obj.r))old+=obj.count;
        if(!reject){kept+=obj.count;adaptive+=n;}
      }
    }
  }
  assert.equal(views,14);assert(kept>0&&kept<=old&&old<=all);
  assert(adaptive>0&&adaptive<kept&&adaptiveOverview>0&&adaptiveOverview<fullOverview);
  totals.aspectChecks.push({aspect,exteriorThirdPersonViews:views,unculled:all,withSpheres:old,withBoxes:kept,
    withDistantPlants:adaptive,treesByLevel:trees,fullOverview,adaptiveOverview,
    reductionFromBoxesPercent:Math.round(1e3*(1-adaptive/kept))/10});
}
assert.equal(totals.disagreements,0);
assert.equal(totals.testedViews,144);
assert.equal(totals.firstPlaneChecks,168);
assert.equal(totals.thirdPersonFits,42);
fs.writeFileSync(report,JSON.stringify(totals,null,2)+'\n');
console.log('PASS visibility',totals.testedViews,'views',totals.instancesTested,'instance comparisons');
