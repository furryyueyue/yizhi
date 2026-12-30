/* Movement acceptance on the imaginary sculpture. Only PASS counts are saved.
   Scene connectivity is checked in memory. This does not generate map files. */
'use strict';
const path=require('path'),fs=require('fs'),assert=require('assert/strict');
const W=require('./play_logic.js'),make=require('./campus_walk.js');
const area=W.expand(JSON.parse(fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../campus/exhibit.json'))),make);
const found=[],runner=new W.Walk([],q=>found.push(q.key));
const names=Object.keys(area.views);
const hop=1/90;
let steps=0,air=0;
function run(input={},count=1){
 for(let i=0;i<count;i++){
   runner.step(input,hop);steps++;
   if(runner.air)air++;
   assert(Number.isFinite(runner.y));
   assert(runner.y>=runner.floor-.001);
   assert.notEqual(W.ground(runner.id,runner.x,runner.z),null);
   if(steps%6===0||i===count-1&&count>10)assert(runner.camera(1.5).eye.every(Number.isFinite));
 }
}
function move(x,z){
 let ticks=0;
 for(;;){
   const u=x-runner.x,v=z-runner.z,d=Math.hypot(u,v);
   if(d<.097)break;
   if(ticks++>1420)throw Error('Movement interrupted for '+runner.corner+' at '+[runner.x,runner.z]+' aiming '+[x,z]);
   runner.look(W.wrap(Math.atan2(u,-v)-runner.yaw),0);
   run({forward:Math.min(1,1.71*d),run:d>3.77});
 }
 run({},25);
}
function collect(key){
 const q=runner.items.find(q=>q.key===key);assert(q);
 move(q.x,q.z);
 if(q.high){
   assert(!runner.found.has(key));
   runner.jump();run({},83);assert(!runner.air);
 }
 assert(runner.found.has(key),key);
}
for(const name of names){
 runner.enter('X',name);
 assert(runner.camera(1.78).actor,'No room for camera '+name);
 assert.equal(runner.stage.items.length,42);
 const [x,z]=[runner.x,runner.z];runner.overview();run({forward:1,right:1},22);
 assert.equal(runner.x,x);assert.equal(runner.z,z);runner.overview();
 collect(name+'0');console.log('First item OK',name);
}
function center(name){runner.enter('X',name);}
function local(u,v){move(...area.studies[runner.corner].scene(u,v));}
center('A');local(0,22);collect('A1');local(3,15);collect('A2');local(0,3);local(0,-20);
assert(area.studies.A.local(runner.x,runner.z)[1]<-18);
center('B');local(0,19);collect('B1');local(0,18);collect('B2');
center('C');collect('C1');local(0,26);local(...W.frame(0,13.6));collect('C2');
center('D');collect('D1');local(4,24.45);local(-18.66,24.45);collect('D2');
for (const id of 'PSKRWHLVNT'){
  center(id);collect(id+'0');collect(id+'1');collect(id+'2');
}
assert.equal(found.length,42);
runner.enter('E');collect('E0');move(0,-1.577);collect('E1');move(0,-1.57);move(0,1.57);collect('E2');
runner.enter('F');collect('F0');move(1.57,-2.04);collect('F1');move(1.59,-2.03);move(-1.54,-2.044);collect('F2');
assert.deepEqual(new Set(found),new Set(W.keys));
assert.equal(found.length,48);
const restore=new W.Walk(found);restore.enter('X');assert.equal(restore.count,42);
console.log('Collected',found.length,'including the two room samples.');
const data={desktopController:true,independentRoomSamples:2,exteriorBookmarks:names.length,
     uniquePaperPlanes:found.length,exteriorPlanes:42,simulationSteps:steps,airborneSteps:air,persistenceState:true};
if(process.argv[3])fs.writeFileSync(path.resolve(process.argv[3]),JSON.stringify(data,null,2)+'\n');
console.log('PASS',data);
