"""Exercise the built Worker with fresh local D1/R2 and isolated browser devices."""
import base64,concurrent.futures,gzip,hashlib,json,os,socket,subprocess,tempfile,time,unittest,uuid,urllib.request,urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2];RT=ROOT/'runtime';RESULT=[]
class Storage(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  (RT/'.wrangler').mkdir(exist_ok=True);cls.state=tempfile.TemporaryDirectory(prefix='integration-',dir=RT/'.wrangler');cls.logs=tempfile.TemporaryFile(mode='w+');cls.manifest=json.loads((RT/'generated/assets.json').read_text());cls.jobs=json.loads((RT/'generated/identities.json').read_text());cls.uid=cls.jobs[0]['uid'];cls.uid2=cls.jobs[1]['uid']
  command=['node','node_modules/wrangler/bin/wrangler.js'];env={**os.environ,'CLOUDFLARE_CF_FETCH_ENABLED':'false','WRANGLER_SEND_METRICS':'false'}
  migrated=subprocess.run(command+['d1','migrations','apply','DB','--local','--config','dist/server/wrangler.json','--persist-to',cls.state.name],cwd=RT,env=env,stdout=cls.logs,stderr=cls.logs)
  if migrated.returncode:cls.logs.seek(0);raise RuntimeError(cls.logs.read()[-6000:])
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  cls.origin=f'http://127.0.0.1:{port}';cls.process=subprocess.Popen(command+['dev','--config','dist/server/wrangler.json','--local','--persist-to',cls.state.name,'--ip','127.0.0.1','--port',str(port),'--inspector-port','0'],cwd=RT,env=env,stdout=cls.logs,stderr=cls.logs)
  for _ in range(100):
   try:urllib.request.urlopen(cls.origin+'/api/career/health',timeout=1).close();break
   except Exception:time.sleep(.1)
  else:cls.logs.seek(0);raise RuntimeError(cls.logs.read()[-6000:])
 @classmethod
 def tearDownClass(cls):
  cls.process.terminate()
  try:cls.process.wait(timeout=10)
  except subprocess.TimeoutExpired:cls.process.kill();cls.process.wait()
  cls.logs.close();cls.state.cleanup()
 def call(self,path='/api/career/sync',user='fixture-api',method='GET',value=None,raw=None,headers=None):
  h={'oai-authenticated-user-id':user} if user else {}
  if headers:h.update(headers)
  data=raw if raw is not None else json.dumps(value,separators=(',',':')).encode() if value is not None else None
  if value is not None:h['Content-Type']='application/json'
  req=urllib.request.Request(self.origin+path,data=data,headers=h,method=method)
  try:
   with urllib.request.urlopen(req,timeout=30) as response:return response.status,response.read(),dict(response.headers)
  except urllib.error.HTTPError as response:return response.code,response.read(),dict(response.headers)
 def test_atomic_idempotent_private_updates(self):
  self.assertEqual(self.call(user=None)[0],401);status,data,_=self.call();base=json.loads(data);self.assertEqual(status,200)
  operation={'schema':1,'operationId':str(uuid.uuid4()),'baseRevision':base['revision'],'changes':[{'kind':'application','id':self.uid,'data':{'notes':'isolated fixture','status':'pending','applied':False}}]}
  self.assertEqual(self.call(method='POST',value=operation)[0],200);self.assertEqual(self.call(method='POST',value=operation)[0],200)
  changed={**operation,'changes':[{'kind':'application','id':self.uid,'data':{'notes':'different bytes'}}]};self.assertEqual(self.call(method='POST',value=changed)[0],409)
  current=json.loads(self.call()[1]);self.assertEqual(current['revision'],base['revision']+1);self.assertEqual(json.loads(self.call(user='other-fixture')[1])['records'],[])
  bad={'schema':1,'operationId':str(uuid.uuid4()),'baseRevision':current['revision'],'changes':[{'kind':'application','id':self.uid2,'data':{'notes':'must not be partially saved'}},{'kind':'settings','id':'profile','data':{'password':'not allowed'}}]}
  self.assertEqual(self.call(method='POST',value=bad)[0],400);after=json.loads(self.call()[1]);self.assertEqual(after,current)
  bad['operationId']=str(uuid.uuid4());self.assertEqual(self.call(method='POST',value=bad,headers={'Origin':'https://wrong.invalid'})[0],403)
  choices=[{**operation,'operationId':str(uuid.uuid4()),'baseRevision':current['revision'],'changes':[{'kind':'application','id':self.uid,'data':{'notes':label}}]} for label in ['one','two']]
  with concurrent.futures.ThreadPoolExecutor(2) as pool:codes=list(pool.map(lambda op:self.call(method='POST',value=op)[0],choices))
  self.assertEqual(sorted(codes),[200,409]);history=json.loads(self.call('/api/career/sync?history=1')[1])['history'];self.assertEqual(len(history),2)
  RESULT.append({'test':'atomic/idempotent updates, concurrency, isolation, rejection and history','passed':True})
 def test_compressed_alert_in_built_worker(self):
  target='https://ca.indeed.com/pagead/clk?ad=synthetic-worker-fixture';encoded=base64.urlsafe_b64encode(gzip.compress(json.dumps({'u':target,'m':'synthetic fixture'}).encode(),mtime=0)).decode().rstrip('=');wrapped='https://cts.indeed.com/v3/'+encoded+'/synthetic-signature'
  mail={'id':'fixture-worker-compressed','from':'Indeed <donotreply@match.indeed.com>','subject':'Research Assistant @ Synthetic Employer','receivedAt':'2026-10-28T12:00:00Z','body':f'<a href="{wrapped}">&emsp; View job</a><a href="{wrapped}">Research Assistant</a><p>Synthetic Employer</p><p>Toronto, ON</p>'}
  headers={'oai-authenticated-user-email':'danielspurr68@gmail.com'};op={'tool':'career_import_alerts','arguments':{'runId':'fixture-worker-compressed','emails':[mail]}}
  status,data,_=self.call('/api/career/discovery',user='fixture-compressed-worker',method='POST',value=op,headers=headers);self.assertEqual(status,200);self.assertEqual(json.loads(data)['newJobs'],1)
  actual=json.loads(self.call('/api/career/discovery',user='fixture-compressed-worker',headers=headers)[1]);self.assertEqual(actual['jobs'][0]['title'],'Research Assistant');self.assertEqual(actual['jobs'][0]['url'],target)
  RESULT.append({'test':'compressed tracking-link decoding in the actual built Worker','passed':True})
 def test_discovery_import_main_queue_and_dismissal(self):
  user='fixture-discovery-browser';owner={'oai-authenticated-user-email':'danielspurr68@gmail.com'}
  job={'url':'https://jobs.lever.co/discovery-browser-fixture/req-1','title':'Discovery fixture policy analyst','employer':'Discovery Fixture Employer','location':'Toronto, ON','description':'Fixture advert for private browser integration checks.','source':'Isolated fixture advert','sourceId':'fixture-browser:1','capturedAt':'2026-10-28T12:00:00Z','evidence':'advert_body'}
  op={'tool':'career_import_jobs','arguments':{'runId':'browser-integration-import','jobs':[job]}}
  self.assertEqual(self.call('/api/career/discovery',user=user,method='POST',value=op,headers=owner)[0],200)
  self.assertEqual(self.call('/api/career/discovery',user=user)[0],403)
  with sync_playwright() as p:
   options={'headless':True,'args':['--no-sandbox']}
   if os.environ.get('CAREER_BROWSER_EXECUTABLE'):options['executable_path']=os.environ['CAREER_BROWSER_EXECUTABLE']
   browser=p.chromium.launch(**options);context=browser.new_context(extra_http_headers={'oai-authenticated-user-id':user,**owner});page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(self.origin+'/index.html?view=pending');expect(page.locator('#live-discovery-status')).to_contain_text('1 new leads');page.locator('#search').fill('Discovery fixture policy analyst');expect(page.locator('.job-row')).to_have_count(1);expect(page.locator('.job-row')).to_contain_text('Unreviewed discovery')
   page.goto(self.origin+'/discovery.html');expect(page.locator('#discovery-jobs')).to_contain_text(job['title']);page.get_by_text('Source excerpt and evidence',exact=True).click();expect(page.locator('blockquote')).to_contain_text('Fixture advert');page.get_by_role('button',name='Dismiss lead',exact=True).click();expect(page.locator('#discovery-count')).to_contain_text('1 dismissed');self.assertEqual(errors,[])
   page.reload();expect(page.locator('#discovery-count')).to_contain_text('1 dismissed');context.close();browser.close()
  self.assertEqual(self.call('/api/career/discovery',user=user,method='POST',value=op,headers=owner)[0],200)
  status=json.loads(self.call('/api/career/discovery',user=user,headers=owner)[1]);self.assertEqual(status['summary']['dismissed'],1);self.assertEqual(status['jobs'],[])
  RESULT.append({'test':'discovery import, main queue, evidence, owner gate and persistent dismissal','passed':True})
 def test_lazy_details_retry_archive_and_saved_filter(self):
  with sync_playwright() as p:
   options={'headless':True,'args':['--no-sandbox']}
   if os.environ.get('CAREER_BROWSER_EXECUTABLE'):options['executable_path']=os.environ['CAREER_BROWSER_EXECUTABLE']
   browser=p.chromium.launch(**options);context=browser.new_context(extra_http_headers={'oai-authenticated-user-id':'lazy-fixture'});page=context.new_page();requests=[];errors=[]
   page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(self.origin+'/index.html?view=pending');expect(page.locator('.job-row')).to_have_count(40);self.assertFalse(any('/browse-details/' in r for r in requests))
   uid=self.uid;failed=[False]
   def fail_once(route):
    if not failed[0]:failed[0]=True;route.abort()
    else:route.continue_()
   page.route('**/browse-details/**',fail_once);page.goto(self.origin+'/index.html?job='+uid)
   expect(page.get_by_role('button',name='Retry full details')).to_be_visible();page.get_by_role('button',name='Retry full details').click();expect(page.locator('#detail .detail-body')).to_be_visible();page.get_by_label('Close role details').click()
   page.goto(self.origin+'/index.html?view=history');page.wait_for_function('()=>window.CAREER_DATA.history.length>0');self.assertTrue(any('/browse-details/' in r for r in requests))
   page.goto(self.origin+'/index.html?view=pending');page.locator('#search').fill('research');page.wait_for_timeout(250);page.reload();expect(page.locator('#search')).to_have_value('research');self.assertEqual(errors,[])
   context.close();browser.close()
  RESULT.append({'test':'no eager details, deep-link failure/retry, lazy archive, retained filter','passed':True})
 def test_old_device_reconciles_online_deletion(self):
  user='fixture-tombstone';create={'schema':1,'operationId':str(uuid.uuid4()),'baseRevision':0,'changes':[{'kind':'application','id':self.uid,'data':{'notes':'online before deletion'}}]}
  self.assertEqual(self.call(user=user,method='POST',value=create)[0],200)
  self.assertEqual(self.call(user=user,method='POST',value={**create,'operationId':str(uuid.uuid4()),'baseRevision':1,'changes':[{'kind':'application','id':self.uid,'deleted':True}]})[0],200)
  with sync_playwright() as p:
   options={'headless':True,'args':['--no-sandbox']}
   if os.environ.get('CAREER_BROWSER_EXECUTABLE'):options['executable_path']=os.environ['CAREER_BROWSER_EXECUTABLE']
   browser=p.chromium.launch(**options);context=browser.new_context(extra_http_headers={'oai-authenticated-user-id':user})
   context.add_init_script('localStorage.setItem("daniel-career-search-records-v1",'+json.dumps(json.dumps({self.uid:{'notes':'older device'}}))+');')
   page=context.new_page();page.goto(self.origin+'/index.html');expect(page.locator('#career-sync-conflicts')).to_be_visible(timeout=30000);page.get_by_text('Compare saved versions',exact=True).click();expect(page.locator('#career-sync-conflicts pre').nth(0)).to_contain_text('older device');expect(page.locator('#career-sync-conflicts pre').nth(1)).to_contain_text('Record removed')
   page.get_by_role('button',name='Use saved online',exact=True).click();expect(page.locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000);self.assertNotIn(self.uid,page.evaluate('JSON.parse(localStorage.getItem("daniel-career-search-records-v1")||"{}")'));self.assertTrue(json.loads(self.call(user=user)[1])['records'][0]['deleted'])
   self.assertIn('older device',page.evaluate('CareerPrivateSync.recovery()').get('migration',{}).get('raw',{}).get('daniel-career-search-records-v1',''))
   context.close();browser.close()
  RESULT.append({'test':'older device cannot silently resurrect an online deletion; original migration backup retained','passed':True})
 def test_verified_document_and_range_delivery(self):
  item=next(x for x in self.manifest['objects'] if x['path'].endswith('.pdf'));content=(ROOT/'dist'/item['path']).read_bytes();endpoint='/api/career/assets/'+item['sha256']
  self.assertEqual(self.call(endpoint,method='PUT',raw=b'wrong')[0],400);self.assertEqual(self.call(endpoint,method='PUT',raw=content)[0],200)
  self.assertTrue(json.loads(self.call('/api/career/assets/status',method='POST',value={'keys':[item['sha256']]})[1])['objects'][0]['present'])
  status,actual,headers=self.call('/'+item['path']);self.assertEqual(status,200);self.assertEqual(hashlib.sha256(actual).hexdigest(),item['sha256']);self.assertEqual(headers.get('X-Career-Asset-Source'),'r2')
  status,actual,_=self.call('/'+item['path'],headers={'Range':'bytes=0-15'});self.assertEqual(status,206);self.assertEqual(actual,content[:16]);self.assertEqual(self.call('/'+item['path'],headers={'Range':'bytes=9999999999-'})[0],416)
  RESULT.append({'test':'exact R2 document checksum, existing URL and byte ranges','passed':True})
 def test_new_batch_bundled_document_delivery(self):
  paths=['/search-october22/O22-EPIC/Daniel_Spurr_resume.pdf','/Daniel_Spurr_22_October_2026_application_packs.zip','/search-october24/O24-GD/Daniel_Spurr_resume.pdf','/search-october24/all-conditional-pairs.zip','/current-applications/ops-251453/Daniel_Spurr_application.pdf']
  for path in paths:
   entry=self.manifest['entries'][path];self.assertFalse(entry['offload'])
   status,content,headers=self.call(path);self.assertEqual(status,200);self.assertEqual(headers.get('X-Career-Asset-Source'),'bundled');self.assertEqual(hashlib.sha256(content).hexdigest(),entry['sha256'])
  RESULT.append({'test':'new résumé and complete batch ZIP remain downloadable before R2 registration','passed':True})
 def test_two_devices_offline_conflicts_and_recovery(self):
  with sync_playwright() as p:
   options={'headless':True,'args':['--no-sandbox']}
   if os.environ.get('CAREER_BROWSER_EXECUTABLE'):options['executable_path']=os.environ['CAREER_BROWSER_EXECUTABLE']
   browser=p.chromium.launch(**options);user='fixture-browser-'+uuid.uuid4().hex;contexts=[browser.new_context(extra_http_headers={'oai-authenticated-user-id':user}) for _ in range(2)];pages=[c.new_page() for c in contexts];errors=[]
   for page in pages:page.on('pageerror',lambda e:errors.append(str(e)));page.goto(self.origin+'/index.html');expect(page.locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000)
   def edit(page,note):page.evaluate('({uid,note})=>{const key="daniel-career-search-records-v1",rows=JSON.parse(localStorage.getItem(key)||"{}");rows[uid]={...(rows[uid]||{}),notes:note,status:"pending",applied:false,updated_at:new Date().toISOString()};localStorage.setItem(key,JSON.stringify(rows));}',{'uid':self.uid,'note':note})
   edit(pages[0],'first device');expect(pages[0].locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000);pages[1].locator('#career-sync-now').click();pages[1].wait_for_function('(uid)=>JSON.parse(localStorage.getItem("daniel-career-search-records-v1")||"{}")[uid]?.notes==="first device"',arg=self.uid)
   contexts[0].set_offline(True);edit(pages[0],'offline device edit');expect(pages[0].locator('#career-sync-text')).to_contain_text('Offline');edit(pages[1],'second device edit');expect(pages[1].locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000)
   contexts[0].set_offline(False);pages[0].locator('#career-sync-now').click();expect(pages[0].locator('#career-sync-conflicts')).to_be_visible(timeout=30000);self.assertEqual(pages[0].evaluate('(uid)=>JSON.parse(localStorage.getItem("daniel-career-search-records-v1"))[uid].notes',self.uid),'offline device edit')
   pages[0].get_by_text('Compare saved versions',exact=True).click();expect(pages[0].locator('#career-sync-conflicts pre').nth(0)).to_contain_text('offline device edit');expect(pages[0].locator('#career-sync-conflicts pre').nth(1)).to_contain_text('second device edit')
   pages[0].get_by_role('button',name='Keep this device',exact=True).click();expect(pages[0].locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000);pages[1].locator('#career-sync-now').click();pages[1].wait_for_function('(uid)=>JSON.parse(localStorage.getItem("daniel-career-search-records-v1"))[uid].notes==="offline device edit"',arg=self.uid)
   pages[0].evaluate('(uid)=>{const j=window.CAREER_DATA.jobs.find(j=>j.uid===uid), r=CareerPreparation.empty(j); localStorage.setItem(CareerPreparation.KEY,JSON.stringify({schema:1,records:{[uid]:r},requests:{},operations:{}}));}',self.uid)
   expect(pages[0].locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000)
   for path in ['workbench.html','prepare.html','application-settings.html','pr.html']:
    pages[1].goto(self.origin+'/'+path);expect(pages[1].locator('#career-sync-text')).to_contain_text('Saved online',timeout=30000);self.assertIn(self.uid,pages[1].evaluate('JSON.parse(localStorage.getItem("daniel-career-preparation-v1")).records'))
   recovery=pages[0].evaluate('CareerPrivateSync.recovery()');self.assertIsNotNone(recovery['migration']);self.assertIsNotNone(pages[1].evaluate('CareerPrivateSync.recovery()')['lastApply']);self.assertEqual(errors,[])
   for c in contexts:c.close()
   browser.close()
  RESULT.append({'test':'two browser devices, offline edits, explicit conflict resolution and recovery','passed':True})
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Storage));out=ROOT/'work/qa/storage.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps({'schema':1,'passed':result.wasSuccessful(),'tests':result.testsRun,'checks':RESULT,'limits':'Fresh local D1/R2, fixture identities and isolated browsers. Actual owner browser and hosted SSO are not inspected.'},indent=2)+'\n');raise SystemExit(0 if result.wasSuccessful() else 1)
