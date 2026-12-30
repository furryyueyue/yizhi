/* Rehearse movement on the display pieces. No written positions are injected
   into the player. A controller may only turn, move, run and jump. */
'use strict';
const assert=require('assert/strict'),fs=require('fs'),path=require('path');
const {ids,keys,Walk,ground,frame,wrap}=require('./play_logic.js');
const checks=[],notes=[],walk=new Walk([],item=>notes.push(item.key));
const delta=1/90;
let frames=0,peak=0;
function step(input={}){
 const last=walk.y;
 walk.step(input,delta);frames++;
 assert.ok(Number.isFinite(walk.x+walk.y+walk.z+walk.yaw));
 const h=ground(walk.id,walk.x,walk.z);
 assert.notEqual(h,null);
 assert.ok(Math.abs(last-walk.y)<.34);
 assert.ok(walk.y>=h-.001);
 for(const ar of [1.8,.465]){
   const cam=walk.camera(ar);assert.ok(cam.eye.every(Number.isFinite));assert(cam.eye[1]>.1);
 }
}
function hold(t,input={}){for(let j=0;j<Math.ceil(t/delta);j++)step(input);}
function steer(x,z){
 let time=0,dist;
 for(;;){
  const dx=x-walk.x,dz=z-walk.z;
  dist=Math.hypot(dx,dz);
  if(dist<.08)break;
  if(time++>1200)throw Error([walk.id,walk.x,walk.z,'blocked on approach',x,z,dist].join(' '));
  walk.look(wrap(Math.atan2(dx,-dz)-walk.yaw),0);
  step({forward:Math.min(1,dist*1.87),run:dist>2.5});
 }
 hold(.28);assert.ok(Math.hypot(x-walk.x,z-walk.z)<.25);
}
function take(i){
 const o=walk.items[i];steer(o.x,o.z);
 if(o.high){
  assert(!walk.found.has(o.key));
  walk.jump();hold(.27);assert(walk.air);peak=Math.max(peak,walk.y-walk.floor);
  walk.jump();hold(.84);assert(!walk.air);
 }
 assert(walk.found.has(o.key),o.key);
}
for(const id of ids){
 walk.enter(id);let s=walk.stage.start;
 assert.equal(walk.floor,ground(id,s[0],s[1]));
 assert(walk.camera(1.5).actor);
 walk.first=true;assert(!walk.camera(1.5).actor);walk.first=false;
 walk.overview();hold(.16,{forward:1,right:1});assert.equal(walk.x,s[0]);assert.equal(walk.z,s[1]);
 walk.overview();const start=frames;
 take(0);
 switch(id){
  case 'A':take(1);steer(3,14);take(2);break;
  case 'B':take(1);steer(0,17.2);take(2);break;
  case 'C':take(1);steer(0,26);steer(...frame(0,13.5));take(2);assert(walk.floor>4.5);break;
  case 'D':take(1);steer(3.58,24.45);steer(-18.66,24.45);take(2);break;
  case 'E':steer(0,-1.59);take(1);steer(0,-1.6);steer(0,1.57);take(2);break;
  case 'F':steer(1.57,-2.06);take(1);steer(1.6,-2.035);steer(-1.54,-2.035);take(2);break;
 }
 assert.equal(walk.count,3);
 const target=walk.found.size;walk.enter(id);assert.equal(walk.found.size,target);
 assert.equal(walk.nearby(),null);
 checks.push({id,allThreeCollected:true,steps:frames-start});
 console.log('OK',id,'3/3',frames-start,'steps');
}
assert.deepEqual(notes.slice().sort(),keys.slice().sort());
assert.equal(new Walk([...walk.found,'bad']).found.size,18);
assert(peak>1&&peak<1.22);
const resume=new Walk(['A0','F1']);assert.equal(resume.count,1);resume.enter('F');assert.equal(resume.count,1);
// Check keyboard diagonals and unmapped boundaries, a long frame and no double jump.
const limited=new Walk();limited.step({forward:1},10);assert(limited.z>42.5);
const diag=new Walk(),straight=new Walk();
for(let k=0;k<50;k++){straight.step({forward:1},.01);diag.step({forward:1,right:1},.01);}
assert(Math.abs(Math.hypot(diag.x,diag.z-44)-(44-straight.z))<.00001);
walk.enter('A');hold(4,{forward:-1,run:true});assert(walk.z<56.0001&&walk.z>55.9);
walk.enter('E');hold(.57,{forward:1});hold(3,{right:1});assert(walk.x>0&&walk.x<.7);
walk.enter('F');hold(.57,{forward:1});hold(3,{right:1});assert(walk.x>1.58&&walk.x<2.57);
let seed=71921;
function rand(){seed=seed*16807%2147483647;return seed/2147483647;}
for(const id of ids){
 walk.enter(id);
 for(let i=0;i<190;i++){
  if(rand()<.18)walk.jump();
  if(rand()<.1)walk.first=!walk.first;
  walk.zoom(rand()-.5);
  hold(.153,{forward:rand()*2-1,right:rand()*2-1,run:rand()<.5,turn:(rand()-.5)*5,tilt:(rand()-.5)*3.85});
 }
}
let summary={checks,uniquePickups:notes.length,doubleJumpPrevented:true,persistedSetRestored:true,diagonalLimit:true,
 collidersAndBounds:true,independentOverviews:true,rehearsalAndStressSteps:frames,seed:71921};
if(process.argv[2])fs.writeFileSync(path.resolve(process.argv[2]),JSON.stringify(summary,null,2)+'\n');
console.log('PASS',notes.length,'paper planes;',frames,'simulated steps.');
