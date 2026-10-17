/** Read-only upstream check; a changed head is a review task, never an automatic update. */
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
const lock=JSON.parse(fs.readFileSync(new URL('../../ops/ai-job-search-integration/upstream-adoption.json',import.meta.url)));
const reviewed=lock.latestReviewedCommit||lock.commit;
try{const response=execFileSync('git',['ls-remote','https://github.com/'+lock.repository+'.git','HEAD'],{encoding:'utf8',timeout:30000}).trim(),head=response.split(/\s+/)[0];if(!/^[a-f0-9]{40}$/.test(head))throw Error('Incomplete upstream response');console.log(JSON.stringify({checkedAt:new Date().toISOString(),repository:lock.repository,reviewed,adoptionBase:lock.commit,head,needsReview:head!==reviewed,compareUrl:'https://github.com/'+lock.repository+'/compare/'+reviewed+'...'+head,automaticMerge:false,automaticDeployment:false},null,2));}catch(error){console.error('Upstream state unknown; pinned adoption is unchanged. '+error.message);process.exitCode=1;}
