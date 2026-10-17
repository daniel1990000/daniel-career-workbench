import {test} from 'node:test';
import assert from 'node:assert/strict';
import {scannerSemantics} from './benchmark-semantics.mjs';
const a='https://broadridge.wd5.myworkdayjobs.com/Careers/job/Toronto-ON/Associate-Client-Analyst_JR1083174';
const b='https://broadridge.wd5.myworkdayjobs.com/en-US/Careers/job/Associate-Client-Analyst_JR1083174';
const report=url=>({boards:[{count:1}],leads:[],duplicates:[],checks:[{uid:'abc',url,result:'uncertain',reason:'Retained uncertain'}],overrides:{abc:{state:'unverified',evidence_url:url,reason:'Retained uncertain'}}});
test('proven ATS aliases compare equally without dropping decisions, evidence or requisitions',()=>{
  assert.deepEqual(scannerSemantics(report(a)),scannerSemantics(report(b)));
  const changed=report(b);changed.checks[0].result='active';assert.notDeepEqual(scannerSemantics(report(a)),scannerSemantics(changed));
  assert.notDeepEqual(scannerSemantics(report(a)),scannerSemantics(report(b.replace('JR1083174','JR9999999'))));
  const evidence=report(b);evidence.overrides.abc.reason='A different observation';assert.notDeepEqual(scannerSemantics(report(a)),scannerSemantics(evidence));
});
