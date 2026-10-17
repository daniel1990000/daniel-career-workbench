/** Make one reviewable revision without overwriting the source or trusting stale feedback. */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const args=process.argv.slice(2),value=flag=>{const i=args.indexOf(flag);return i<0?null:args[i+1];};
const file=value('--source'),findingFile=value('--finding'),out=value('--out');
if(!file||!findingFile||!out)throw Error('Usage: apply-feedback.mjs --source FILE --finding JSON --out NEW_FILE');
if(path.resolve(file)===path.resolve(out)||fs.existsSync(out))throw Error('Choose a new output path; historical sources are retained.');
const bytes=fs.readFileSync(file),finding=JSON.parse(fs.readFileSync(findingFile));
const sha256=createHash('sha256').update(bytes).digest('hex');
if(finding.expectedSha256!==sha256)throw Error('Stale feedback: source bytes changed.');
if(typeof finding.before!=='string'||!finding.before||typeof finding.after!=='string'||typeof finding.reason!=='string'||!finding.reason.trim())throw Error('An exact proposed replacement and reason are required.');
const text=bytes.toString('utf8'),parts=text.split(finding.before);
if(parts.length!==2)throw Error('The expected text must occur exactly once.');
fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});fs.writeFileSync(out,parts[0]+finding.after+parts[1],{flag:'wx'});
console.log(JSON.stringify({source:file,sourceSha256:sha256,revision:out,sha256:createHash('sha256').update(fs.readFileSync(out)).digest('hex'),state:'changes requested',nextAction:'Recheck every claim, regenerate through the existing v15 template and obtain independent factual and every-page review. This edit is not accepted or submitted.'},null,2));
