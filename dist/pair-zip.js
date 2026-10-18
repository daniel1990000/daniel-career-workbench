(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerPairZip=api;})(typeof window!=='undefined'?window:this,function(){
 'use strict';
 const encoder=new TextEncoder();
 const table=Uint32Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=(n&1)?0xedb88320^(n>>>1):n>>>1;return n>>>0;});
 function crc32(data){let n=0xffffffff;for(const b of data)n=table[(n^b)&255]^(n>>>8);return(n^0xffffffff)>>>0;}
 function zip(entries){
  const parts=[],central=[];let offset=0;
  for(const entry of entries){
   const name=encoder.encode(entry.name),data=entry.data instanceof Uint8Array?entry.data:new Uint8Array(entry.data),crc=crc32(data);
   const h=new Uint8Array(30+name.length),v=new DataView(h.buffer);v.setUint32(0,0x04034b50,true);v.setUint16(4,20,true);v.setUint16(6,0x800,true);v.setUint16(12,23888,true);v.setUint32(14,crc,true);v.setUint32(18,data.length,true);v.setUint32(22,data.length,true);v.setUint16(26,name.length,true);h.set(name,30);
   const c=new Uint8Array(46+name.length),w=new DataView(c.buffer);w.setUint32(0,0x02014b50,true);w.setUint16(4,20,true);w.setUint16(6,20,true);w.setUint16(8,0x800,true);w.setUint16(14,23888,true);w.setUint32(16,crc,true);w.setUint32(20,data.length,true);w.setUint32(24,data.length,true);w.setUint16(28,name.length,true);w.setUint32(42,offset,true);c.set(name,46);
   parts.push(h,data);central.push(c);offset+=h.length+data.length;
  }
  const length=central.reduce((n,c)=>n+c.length,0),end=new Uint8Array(22),v=new DataView(end.buffer);v.setUint32(0,0x06054b50,true);v.setUint16(8,entries.length,true);v.setUint16(10,entries.length,true);v.setUint32(12,length,true);v.setUint32(16,offset,true);
  const output=new Uint8Array(offset+length+22);let pos=0;for(const p of [...parts,...central,end]){output.set(p,pos);pos+=p.length;}return output;
 }
 async function pair(job,fetcher){
  if(job.current_pair_files){
   const files=job.current_pair_files;
   if(!Array.isArray(files)||files.length!==8||new Set(files).size!==8||files.some(p=>typeof p!=='string'||!/^search-october18(?:-all-review)?\/O18-\d{3}\/(?:Daniel_Spurr_(?:resume|cover_letter)\.pdf|editable_content\.json|cover_letter\.txt|preparation_notes\.txt|(?:resume|cover_letter)_review_receipt\.json|manifest\.json)$/.test(p)))throw Error('Invalid current application files.');
   const folders=new Set(files.map(p=>p.slice(0,p.lastIndexOf('/'))));if(folders.size!==1)throw Error('Application files must belong to one exact packet.');
   const entries=await Promise.all(files.map(async file=>{const response=await fetcher(file);if(!response.ok)throw Error('A document could not be downloaded. Open the separate files or try again.');return{name:file.split('/').pop(),data:new Uint8Array(await response.arrayBuffer())};}));
   return zip(entries);
  }
  if(job.kind==='october17'){
   const files=job.pair_files;
   if(!Array.isArray(files)||files.length!==5||files.some(p=>typeof p!=='string'||!/^applications_2026-10-17\/[A-Za-z0-9_-]+\/[A-Za-z0-9_.-]+$/.test(p)))throw Error('Invalid application files.');
   const entries=await Promise.all(files.map(async file=>{const response=await fetcher(file);if(!response.ok)throw Error('A document could not be downloaded. Open the separate files or try again.');return{name:file.split('/').pop(),data:new Uint8Array(await response.arrayBuffer())};}));
   return zip(entries);
  }
  const folder=job.client_pair_folder;if(!/^batch_2026-10-16\/O16-\d{3}$/.test(folder||''))throw Error('Invalid application folder.');
  const names=['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf','editable_content.json','cover_letter.txt','preparation_notes.txt'];
  const entries=await Promise.all(names.map(async name=>{const response=await fetcher(folder+'/'+name);if(!response.ok)throw Error('A document could not be downloaded. Open the separate files or try again.');return{name,data:new Uint8Array(await response.arrayBuffer())};}));
  return zip(entries);
 }
 return{zip,pair};
});
