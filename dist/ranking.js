(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerRanking=api;})(typeof window!=='undefined'?window:this,function(){
 'use strict';
 function score(j){return Number.isFinite(j.fit_score)?j.fit_score:0;}
 function salary(j){
  if(j.salary_floor===null)return null;
  if(Number.isFinite(j.salary_floor))return j.salary_floor;
  const p=String(j.pay||'');
  if(/USD|US\$|estimated/i.test(p))return null;
  if(/OTE|on.target|commission.only/i.test(p)&&! /base/i.test(p))return null;
  const base=p.split(/\bplus\b|\bbonus\b|\bOTE\b|\bcommission\b/i)[0];
  const match=base.match(/\$\s*([\d,]+(?:\.\d+)?)\s*(k)?/i);if(!match)return null;
  let n=Number(match[1].replace(/,/g,''))*(match[2]?1000:1);
  if(n>=10000)return n;
  if(/hour|\/hr|hourly/i.test(base)){
   const terms=[j.hours,j.employment].join(' ');
   if(/part.time|casual/i.test(terms)||!/full.time|\d+(?:\.\d+)?\s*hours?\s*\/\s*week/i.test(terms))return null;
   const h=terms.match(/(\d+(?:\.\d+)?)\s*hours?\s*\/\s*week/i);
   return Math.round(n*(h?Number(h[1]):37.5)*52);
  }
  return null;
 }
 function salaryPass(j,threshold){const n=salary(j);return !threshold||(threshold==='known'?n!==null:n!==null&&n>=Number(threshold));}
 function compareSalary(a,b){const x=salary(a),y=salary(b);return x===null?(y===null?score(b)-score(a):1):y===null?-1:y-x||score(b)-score(a);}
 function salaryNote(j){if(j.salary_basis)return j.salary_basis;return salary(j)!==null&&/hour|\/hr/i.test(j.pay||'')?'Salary sort uses a full-time annual equivalent; 37.5 hours/week when hours are unstated. Actual earnings depend on paid hours.':'';}
 return {score,salary,salaryPass,compareSalary,salaryNote};
});
