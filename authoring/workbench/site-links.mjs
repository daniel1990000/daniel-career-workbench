import fs from 'node:fs';import path from 'node:path';
const root=path.resolve('dist'),pages=['index.html','workbench.html','prepare.html','application-settings.html','restart-november16.html'];let checked=0;
for(const page of pages){const text=fs.readFileSync(path.join(root,page),'utf8');for(const [,href]of text.matchAll(/\b(?:href|src)="([^"]+)"/g)){
 if(/^(?:https?:|mailto:|data:|#)/i.test(href))continue;
 const relative=decodeURIComponent(href.split(/[?#]/)[0]);if(!relative)continue;
 const file=path.resolve(path.dirname(path.join(root,page)),relative);
 if(!file.startsWith(root+path.sep)||!fs.existsSync(file))throw Error('Broken local link from '+page+': '+href);checked++;
}}
console.log(JSON.stringify({status:'passed',pages:pages.length,checked,scope:'Static links on the five active pages; historical documents and runtime references are also covered by preservation/cohort tests.'}));
