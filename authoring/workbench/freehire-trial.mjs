import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {normalizeFreehire} from '../career-ops/freehire.mjs';
import {readDashboard,discover,identity} from '../career-ops/core.mjs';
import {root} from './preparation.mjs';
const base=root+'/authoring/preparation-cohort/discovery-trial',boards=[],receipts=[];
for(const name of ['research-analyst','environmental']){
 const bytes=fs.readFileSync(base+'/'+name+'.json'),receipt=JSON.parse(fs.readFileSync(base+'/'+name+'-receipt.json'));
 if(createHash('sha256').update(bytes).digest('hex')!==receipt.sha256||receipt.httpStatus!=='200')throw Error('Trial capture integrity or retrieval failed.');
 boards.push(normalizeFreehire(JSON.parse(bytes),receipt));receipts.push(receipt);
}
const {rows}=readDashboard(root+'/dist'),config=JSON.parse(fs.readFileSync(root+'/authoring/career-ops/config.json')),result=discover(boards,rows,config),all=boards.flatMap(b=>b.jobs);
const report={schema:1,receipts,queries:2,postings:all.length,uniqueCanonicalIdentities:new Set(all.map(j=>identity(j.url))).size,sourceFailures:0,knownDashboardMatches:result.decisions.filter(d=>d.existing_uid).length,exactDuplicates:result.decisions.filter(d=>d.decision==='Duplicate in scan').length,possibleAliases:['University of Waterloo research-financial postings have employer/title aliases and differing requisition suffixes; do not silently collapse them.'],sourceQuality:['CA query includes a Sacramento US role and a Saint Paul entry labelled Canada. Country facets need employer/location verification.','Aggregator enrichments are excluded from candidate facts and final requirements.','CAMH clinical research advert includes MRI/rTMS and patient-experience requirements; do not infer these from academic SPSS/NVivo.','Local environmental-services cleaning role falls outside the career-only scope; environmental management roles require substantial sector experience.'],coreScannerDecisions:result.decisions,preliminaryLeads:result.leads,verifiedSuitableNewVacancies:0,decision:'Keep the capture adapter as an optional trial utility. Leave it out of the active board configuration: useful added coverage and lower review effort were not established in this bounded sample.',reviewEffortSeconds:null,reviewEffortLimit:'Collection curl timings are retained. Manual full-text inspection and classification were not timed, so no total review saving is claimed.',linkedin:{automation:'not adopted',evidence:'authoring/preparation-cohort/discovery-trial/linkedin-robots.txt',reason:'Current robots notice prohibits automated access without express permission. Retain manual URL/advert ingestion and original-employer verification.'}};
fs.writeFileSync(root+'/ops/ai-job-search-integration/discovery-trial.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({postings:report.postings,unique:report.uniqueCanonicalIdentities,preliminaryLeads:result.leads.length,verifiedSuitableNewVacancies:0,decision:report.decision}));
