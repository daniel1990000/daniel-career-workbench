/* Same-origin historical data is loaded only for an explicitly selected old role. */
(()=>{'use strict';const meta=window.CAREER_DATA?.meta?.runtime;let pending;
 const load=name=>new Promise((resolve,reject)=>{if(!/^[a-z0-9-]+\.js$/.test(name))return reject(Error('Invalid archive resource.'));const script=document.createElement('script');script.src=name;script.onload=resolve;script.onerror=()=>{script.remove();reject(Error('Historical records could not load. Retry; your saved records are unchanged.'));};document.head.appendChild(script);});
 window.CareerRuntime={async role(uid){if(!meta||meta.fullUIDs.includes(uid))return null;if(!pending)pending=(async()=>{for(const name of meta.archiveScripts)await load(name);return window.CareerWorkbench.rows(window.CAREER_DATA,window.CAREER_SCOPE);})().catch(error=>{pending=null;throw error;});const rows=await pending;const job=rows.find(j=>j.uid===uid);if(!job)throw Error('Historical vacancy identity was not found.');return job;}};
})();
