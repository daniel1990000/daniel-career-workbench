const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.resolve(__dirname,'../dist'),T=require(root+'/pr-tracking.js');
const D=JSON.parse(fs.readFileSync(root+'/pr-data.js','utf8').split('=').slice(1).join('=').replace(/;\s*$/,''));
const old=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:dist/pr-data.js'],{encoding:'utf8',maxBuffer:4*1024*1024}).split('=').slice(1).join('=').replace(/;\s*$/,''));
const html=fs.readFileSync(root+'/pr.html','utf8'),nodes=new Map(),allIDs=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]));
function node(){return {innerHTML:'',textContent:'',value:'',hidden:false,dataset:{},events:{},classList:{add(){},remove(){},toggle(){}},addEventListener(k,fn){this.events[k]=fn;},setAttribute(){},removeAttribute(){},focus(){},click(){},appendChild(){},remove(){}};}
function get(id){assert(allIDs.has(id),'Missing element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);}
let stored='{}',careerStored='{}',fail=false,writtenKeys=[];const windowListeners=new Map();
const c={window:{PR_DATA:D,PRTracker:T,CareerTracker:require(root+'/tracking.js'),CareerRanking:require(root+'/ranking.js'),location:{href:'https://example.com/pr.html',hash:''},addEventListener(k,fn){windowListeners.set(k,fn);}},document:{getElementById:get,querySelectorAll(){return [];},createElement:node,body:node()},localStorage:{getItem(k){return k===T.KEY?stored:careerStored;},setItem(k,v){if(fail)throw Error('quota');writtenKeys.push(k);stored=v;}},URL,Intl,Date,Blob,setTimeout(){},clearTimeout(){},console};vm.createContext(c);
let app=fs.readFileSync(root+'/pr-app.js','utf8').replace(/\}\)\(\);\s*$/,'window.QA={state,setView,render,changeApplied,save,safeURL,escape,records:()=>records,undo:()=>undoAction};})();');vm.runInContext(app,c);const q=c.window.QA;


assert.equal(D.jobs.length,old.jobs.length);for(const j of D.jobs){const prior=old.jobs.find(x=>x.id===j.id);assert(prior);for(const key of Object.keys(prior))assert.deepEqual(j[key],prior[key],'Old PR data changed '+j.id+' '+key);}
const link=D.jobs.find(j=>j.career_uid);assert(link,'One exact PR alias');
const now='2026-09-22T15:00:00.000Z';careerStored=JSON.stringify({[link.career_uid]:{applied:true,status:'applied',applied_at:now,closed_at:null,updated_at:now}});
windowListeners.get('storage')({key:c.window.CareerTracker.KEY,newValue:careerStored});assert.equal(T.status(q.records(),link.id,link),'applied');
q.changeApplied(link.id,false);assert.equal(T.status(q.records(),link.id,link),'pending');q.undo()();assert.equal(T.status(q.records(),link.id,link),'applied');
windowListeners.get('storage')({key:c.window.CareerTracker.KEY,newValue:careerStored});assert.equal(T.status(q.records(),link.id,link),'applied');
const copy=T.parse(stored);assert.equal(T.status(copy,link.id,link),'applied');
console.log('PASS PR view: original 70 records preserved; cross-dashboard status and Undo; persisted record valid.');
