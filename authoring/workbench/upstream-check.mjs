import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const lock=JSON.parse(fs.readFileSync(path.join(root,'ops/upstream-lock.json')));
try{
  const response=JSON.parse(execFileSync('gh',['api',`repos/${lock.repository}/contents/ops/STATUS.json`],{encoding:'utf8',stdio:['ignore','pipe','pipe'],maxBuffer:2e6}));
  const status=JSON.parse(Buffer.from(response.content,'base64').toString());
  const release=status.latestRelease;
  if(!release?.gitHubMergeCommit||!Number.isInteger(release.publishedVersion))throw Error('Latest release metadata is incomplete.');
  const changed=release.gitHubMergeCommit!==lock.reviewedMergeCommit;
  console.log(JSON.stringify({checkedAt:new Date().toISOString(),repository:lock.repository,reviewedVersion:lock.reviewedVersion,latestVersion:release.publishedVersion,needsReview:changed,reviewedMergeCommit:lock.reviewedMergeCommit,latestMergeCommit:release.gitHubMergeCommit,releaseReceipt:release.receipt,compareUrl:`https://github.com/${lock.repository}/compare/${lock.reviewedMergeCommit}...${release.gitHubMergeCommit}`,action:changed?'Review changed source and receipt, port applicable fixes on a branch, run career checks, then update upstream-lock.json.':'No newer release needs review.',automaticMerge:false,automaticDeployment:false},null,2));
}catch(error){console.error('Upstream check failed. The adopted version has not changed. '+error.message);process.exitCode=1;}
