/** Lossless, self-contained packing for generated runtime data. No network/eval. */
import fs from 'node:fs';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),LZ=require('lz-string');
const decoder=fs.readFileSync(require.resolve('lz-string/libs/lz-string.min.js'),'utf8');
const license=fs.readFileSync(require.resolve('lz-string/LICENSE'),'utf8');
const prefix='/* lz-string 1.5.0\n'+license.replace(/\*\//g,'* /')+'*/\n(()=>{const module=undefined,define=undefined,angular=undefined;'+decoder+'\nconst values=JSON.parse(LZString.decompressFromBase64(';
const suffix='));for(const key of Object.keys(values))window[key]=values[key];})();\n';
export function packWindow(values){
 const raw=JSON.stringify(values);
 const encoded=LZ.compressToBase64(raw);
 return prefix+JSON.stringify(encoded)+suffix;
}
export function unpackWindow(script){
 if(typeof script!=='string'||!script.startsWith(prefix)||!script.endsWith(suffix))throw Error('Unexpected packed runtime format.');
 let encoded,raw,values;
 try{
  encoded=JSON.parse(script.slice(prefix.length,-suffix.length));
  if(typeof encoded!=='string'||!/^[A-Za-z0-9+/=]*$/.test(encoded))throw Error('Invalid packed payload.');
  raw=LZ.decompressFromBase64(encoded);
  if(typeof raw!=='string')throw Error('Invalid packed payload.');
  values=JSON.parse(raw);
 }catch(error){throw Error('Invalid packed runtime payload.',{cause:error});}
 if(!values||typeof values!=='object'||Array.isArray(values)||script!==packWindow(values))throw Error('Non-canonical packed runtime.');
 return values;
}
