/* Optional verification step. Requires the official Khronos gltf-validator. */
const fs=require('fs'),path=require('path'),validator=require('gltf-validator');
(async()=>{
 const base=path.resolve(process.argv[2]||path.join(__dirname,'../models'));
 const dest=path.resolve(process.argv[3]||path.join(__dirname,'../checks/khronos.json'));
 const parts=path.join(base,'individual');
 const list=[...fs.readdirSync(parts).filter(x=>x.endsWith('.glb')).sort().map(x=>path.join(parts,x)), path.join(base,'Yizhi-Daylight.glb')];
 if(list.length!==7)throw Error('Expected 6 studies and one complete model');
 if(process.argv.includes('--campus')){
   list.splice(0,list.length,path.resolve(base,'../campus/Yizhi-Campus-R5.glb'),path.resolve(base,'../play/Xiaoyan.glb'));
 }
 const summary={validator:validator.version(),files:[]};
 for(const file of list){
   const name=path.basename(file),bytes=fs.readFileSync(file);
   const report=await validator.validateBytes(new Uint8Array(bytes),{format:'glb',uri:name,maxIssues:100000,writeTimestamp:false});
   const {numErrors,numWarnings,numInfos,numHints,messages,truncated}=report.issues;
   const counts={},first={};
   for(const m of messages){counts[m.code]=(counts[m.code]||0)+1;first[m.code]??=m;}
   const row={file:name,numErrors,numWarnings,numInfos,numHints,truncated,counts,first};
   summary.files.push(row);
   console.log(name,numErrors,'errors',numWarnings,'warnings',counts);
   if(numErrors||numWarnings||truncated)process.exitCode=1;
 }
 fs.mkdirSync(path.dirname(dest),{recursive:true});
 fs.writeFileSync(dest,JSON.stringify(summary,null,2)+'\n');
})().catch(e=>{console.error(e);process.exitCode=1});
