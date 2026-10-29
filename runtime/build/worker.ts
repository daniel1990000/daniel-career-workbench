import handler from 'vinext/server/fetch-handler';
import manifest from '../generated/assets.json';
import {sync,assetAPI,json} from './service.mjs';
import {discoveryAPI,discoveryMCP} from './discovery.mjs';
export default {async fetch(request:Request,env:any,ctx:any){
 const url=new URL(request.url);if(url.pathname==='/mcp')return discoveryMCP(request,env);
 if(url.pathname==='/api/career/discovery')return discoveryAPI(request,env);
 if(url.pathname==='/api/career/sync')return sync(request,env);
 if(url.pathname.startsWith('/api/career/assets/'))return assetAPI(request,env,manifest);
 if(url.pathname==='/api/career/health'){try{await env.DB.prepare('SELECT revision FROM career_heads LIMIT 1').first();return json({runtime:true,storage:!!env.DB&&!!env.BUCKET,schemaReady:true,mode:manifest.mode,files:manifest.stats.files,objects:manifest.stats.uniqueObjects});}catch{return json({runtime:true,schemaReady:false},503);}}
 let pathname;try{pathname=decodeURIComponent(url.pathname);}catch{return new Response('Invalid path',{status:400});}
 if(pathname==='/')pathname='/index.html';let entry=manifest.entries[pathname];if(!entry&&!pathname.includes('.')){entry=manifest.entries[pathname+'.html'];if(entry)pathname+='.html';}
 if(!entry)return handler.fetch(request,env,ctx);if(!['GET','HEAD'].includes(request.method))return new Response('Method not allowed',{status:405});
 const headers=new Headers({'Content-Type':entry.mime,'Cache-Control':'private, max-age=0, must-revalidate','ETag':'"'+entry.sha256+'"','X-Content-Type-Options':'nosniff','Accept-Ranges':'bytes'});
 if(request.headers.get('if-none-match')===headers.get('etag'))return new Response(null,{status:304,headers});
 if(entry.offload&&env.BUCKET){let range;const raw=request.headers.get('range');if(raw){const m=/^bytes=(\d*)-(\d*)$/.exec(raw);if(!m||!m[1]&&!m[2])return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+entry.bytes}});const start=m[1]?Number(m[1]):Math.max(0,entry.bytes-Number(m[2])),end=m[1]?(m[2]?Math.min(entry.bytes-1,Number(m[2])):entry.bytes-1):entry.bytes-1;if(start>end||start>=entry.bytes)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+entry.bytes}});range={offset:start,length:end-start+1};}
 const object=request.method==='HEAD'?await env.BUCKET.head('career/'+entry.sha256):await env.BUCKET.get('career/'+entry.sha256,range?{range}:{});if(object){headers.set('X-Career-Asset-Source','r2');headers.set('Content-Length',String(range?.length||entry.bytes));headers.set('Content-Disposition',(entry.mime==='application/zip'?'attachment':'inline')+"; filename*=UTF-8''"+encodeURIComponent(pathname.split('/').at(-1)));if(range)headers.set('Content-Range','bytes '+range.offset+'-'+(range.offset+range.length-1)+'/'+entry.bytes);return new Response(request.method==='HEAD'?null:object.body,{status:range?206:200,headers});}}
 if(manifest.mode==='thin'&&entry.offload)return new Response('Document temporarily unavailable; retained source can restore it.',{status:503,headers:{'Cache-Control':'no-store'}});
 const target=new URL(entry.staticPath,url.origin),forward=new Request(target,{method:request.method,headers:request.headers});if(entry.gzip)forward.headers.delete('range');const response=await env.ASSETS.fetch(forward);if(!response.ok)return new Response('Retained asset unavailable',{status:503});
 headers.set('X-Career-Asset-Source','bundled');if(entry.gzip)headers.set('Content-Encoding','gzip');if(response.headers.has('content-range'))headers.set('Content-Range',response.headers.get('content-range'));headers.set('Content-Length',response.headers.get('content-length')||String(entry.encodedBytes));return new Response(request.method==='HEAD'?null:response.body,{status:response.status,headers,encodeBody:'manual'} as any);
}};
