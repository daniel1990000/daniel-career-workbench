/** Read an already-permitted public HTML capture. Never fetches or signs in. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
export function embeddedAdvert(bytes,{url,capturedAt,httpStatus}){
 const u=new URL(url);
 if(u.protocol!=='https:'||u.username||u.password||httpStatus!==200||!Number.isFinite(Date.parse(capturedAt)))throw Error('Requires a dated HTTP 200 public HTTPS capture. Restricted/error responses cannot be extracted.');
 if(bytes.length>10*1024*1024)throw Error('HTML capture exceeds 10 MiB inspection limit.');
 const scripts=[...bytes.toString('utf8').matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)];
 const data=scripts.filter(m=>/\bid\s*=\s*["']__NEXT_DATA__["']/i.test(m[1]));
 if(data.length!==1)throw Error('Expected one public __NEXT_DATA__ block; full advert remains unverified.');
 const job=JSON.parse(data[0][2])?.props?.pageProps?.jobData;
 if(!job||!job.jobPostingId||!job.jobTitle||!job.jobPostingContent?.jobDescription)throw Error('Complete structured vacancy fields missing; do not promote the parser result.');
 // Allowlist actual vacancy fields; discard all anonymous/session/application flags.
 const fields=['jobPostingId','jobReqId','jobTitle','postingStartTimestampUTC','postingExpiryTimestampUTC','lastModifiedTimestampUTC','postingStatus'];
 const response=Object.fromEntries(fields.filter(k=>job[k]!=null).map(k=>[k,job[k]]));
 response.jobPostingContent=Object.fromEntries(['jobDescriptionHeader','jobDescription','jobDescriptionFooter'].filter(k=>typeof job.jobPostingContent[k]==='string').map(k=>[k,job.jobPostingContent[k]]));
 return {url:u.href,checkedAt:capturedAt,httpStatus,rawSha256:createHash('sha256').update(bytes).digest('hex'),extraction:'Public __NEXT_DATA__.props.pageProps.jobData vacancy allowlist. No code executed.',response,advert:'structured_primary_text',form:'unverified'};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [html,metadata,out]=process.argv.slice(2);if(!html||!metadata||!out)throw Error('Usage: embedded-advert.mjs CAPTURE.html METADATA.json OUTPUT.json (metadata: url, capturedAt, httpStatus).');
 const result=embeddedAdvert(fs.readFileSync(html),JSON.parse(fs.readFileSync(metadata)));fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({out,rawSha256:result.rawSha256,postingId:result.response.jobPostingId,form:result.form}));
}
