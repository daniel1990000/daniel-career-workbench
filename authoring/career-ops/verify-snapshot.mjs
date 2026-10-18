import fs from 'node:fs';
import path from 'node:path';
import {hash} from './checkpoint.mjs';
import {unpackWindow} from '../workbench/packed-runtime.mjs';

function readPublishedData(script){
  const literal=script.trim(),prefix='window.CAREER_OPS_DATA=';
  if(literal.startsWith(prefix)&&literal.endsWith(';'))return JSON.parse(literal.slice(prefix.length,-1));
  const values=unpackWindow(script),keys=Object.keys(values);
  if(keys.length!==1||keys[0]!=='CAREER_OPS_DATA')throw Error('Packed saved scan contains unexpected globals.');
  return values.CAREER_OPS_DATA;
}

// A manual refresh may replace the saved scan, while application/history files
// remain immutable. Bind both published formats to an actual completed run.
export function verifySavedSnapshot(root=process.cwd()){
  const latest=JSON.parse(fs.readFileSync(path.join(root,'authoring/career-ops/latest-run.json')));
  const base=path.resolve(root,'authoring/career-ops/runs');
  const run=path.resolve(root,latest.run_directory);
  if(!run.startsWith(base+path.sep))throw Error('Saved scan run must be inside career-ops/runs.');
  const checkpoint=JSON.parse(fs.readFileSync(path.join(run,'checkpoint.json')));
  const retained=JSON.parse(fs.readFileSync(path.join(run,'result.json')));
  const report=JSON.parse(fs.readFileSync(path.join(root,'dist/career-ops-report.json')));
  const script=fs.readFileSync(path.join(root,'dist/career-ops-data.js'),'utf8');
  const data=readPublishedData(script);
  const {run_directory,...meta}=latest;
  if(!checkpoint.complete||!checkpoint.completedAt||checkpoint.outputHash!==hash(retained))throw Error('Saved scan lacks a matching completed checkpoint.');
  if(hash(report)!==hash(retained)||hash(data)!==hash(retained)||hash(meta)!==hash(report.meta))throw Error('Published saved scan differs from the retained completed run.');
  return {runDirectory:run_directory,checkedAt:report.meta.checked_at,outputHash:hash(retained)};
}
