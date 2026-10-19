import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
export const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
export function sourceState(root){
 const git=(...args)=>execFileSync('git',args,{cwd:root,encoding:'utf8'}).trim();
 if(git('status','--porcelain','--untracked-files=normal'))throw Error('Commit all source changes before release checks. Ignored work files may remain local.');
 const files=execFileSync('git',['ls-files','-z'],{cwd:root,encoding:'utf8',maxBuffer:16*1024*1024}).split('\0').filter(Boolean).sort();
 return {commit:git('rev-parse','HEAD'),tree:git('rev-parse','HEAD^{tree}'),fingerprint:hash(files.map(file=>file+'\0'+hash(fs.readFileSync(path.join(root,file)))).join('\n')),trackedFiles:files.length};
}
export function verifyReport(report,root){
 const current=sourceState(root);
 if(report.schema!==1||report.status!=='passed'||report.source.commit!==current.commit||report.source.fingerprint!==current.fingerprint||!report.checks?.length||report.checks.some(check=>check.exitCode!==0))throw Error('Release receipt is failed, stale or bound to different source. Run npm run release:check again.');
 if(!report.package?.allGitBlobsVerified||report.package.commit!==current.commit||hash(fs.readFileSync(report.package.archive))!==report.package.sha256)throw Error('Release archive changed or is missing.');
 return {status:'passed',commit:current.commit,archive:report.package.archive,archiveSHA256:report.package.sha256};
}
