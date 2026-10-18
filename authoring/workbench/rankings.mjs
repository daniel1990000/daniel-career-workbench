/** Validate explicit human-reviewed priority; no title-based fit inference. */
export function validateRankings(value,jobs,identity){
 if(value?.schema!==1||!Array.isArray(value.records))throw Error('Invalid ranking register schema.');
 const uids=new Set(),orders=new Set();
 for(const rank of value.records){
  const job=jobs.find(j=>j.uid===rank.uid),ref=rank.source?.reference;
  if(!job||![job.url,job.application_url].filter(Boolean).some(u=>identity(u)===rank.key)||!Number.isInteger(rank.fitRank)||rank.fitRank<1)throw Error('Ranking identity or order needs reconciliation: '+rank.uid);
  if(uids.has(rank.uid)||orders.has(rank.fitRank))throw Error('Duplicate ranking UID or order.');
  if(!['Consider','Verify first','Deprioritize','Optional','Archive'].includes(rank.decision)||!rank.reason?.trim()||!rank.gap?.trim()||!Number.isFinite(Date.parse(rank.checkedAt)))throw Error('Ranking review fields are incomplete.');
  if(typeof ref!=='string'||/^(?:\/|[a-z]+:)/i.test(ref)||ref.split(/[\\/]/).includes('..')||!ref.startsWith('authoring/')||!/^[a-f0-9]{64}$/.test(rank.source.sha256))throw Error('Invalid ranking source reference.');
  uids.add(rank.uid);orders.add(rank.fitRank);
 }
 return value.records;
}
