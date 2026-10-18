/** Lossless, self-contained packing for generated runtime data. No network/eval. */
import fs from 'node:fs';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),LZ=require('lz-string');
const decoder=fs.readFileSync(require.resolve('lz-string/libs/lz-string.min.js'),'utf8');
const license=fs.readFileSync(require.resolve('lz-string/LICENSE'),'utf8');
export function packWindow(values){
 const raw=JSON.stringify(values);
 const encoded=LZ.compressToBase64(raw);
 return '/* lz-string 1.5.0\n'+license.replace(/\*\//g,'* /')+'*/\n(()=>{const module=undefined,define=undefined,angular=undefined;'+decoder+'\nconst values=JSON.parse(LZString.decompressFromBase64('+JSON.stringify(encoded)+'));for(const key of Object.keys(values))window[key]=values[key];})();\n';
}
