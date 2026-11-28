"""Matched local main-page loading observations, with a pinned v51 baseline."""
import functools,hashlib,json,os,statistics,threading,time
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
servers=[];threads=[];origins={}
for name,directory in [('baseline',ROOT/'work/stage34/baseline/dist'),('candidate',ROOT/'dist')]:
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(directory)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();servers.append(server);threads.append(thread);origins[name]=f'http://127.0.0.1:{server.server_port}'
records=[]
try:
 with sync_playwright() as p:
  options={'headless':True,'args':['--no-sandbox']}
  if os.environ.get('CAREER_BROWSER_EXECUTABLE'):options['executable_path']=os.environ['CAREER_BROWSER_EXECUTABLE']
  browser=p.chromium.launch(**options)
  for trial in range(5):
   for name in (['baseline','candidate'] if trial%2==0 else ['candidate','baseline']):
    context=browser.new_context(viewport={'width':1440,'height':1000});page=context.new_page();cdp=context.new_cdp_session(page);cdp.send('Network.enable');cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':80,'downloadThroughput':1250000,'uploadThroughput':1250000});cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
    for temperature in ['cold','warm']:
     started=time.perf_counter()
     if temperature=='cold':page.goto(origins[name]+'/index.html?view=pending')
     else:page.reload()
     page.locator('.to-apply-row').first.wait_for();page.evaluate('document.fonts.ready');elapsed=time.perf_counter()-started
     metrics=page.evaluate('()=>({resources:performance.getEntriesByType("resource").map(e=>({name:new URL(e.name).pathname,decoded:e.decodedBodySize,encoded:e.encodedBodySize,transferred:e.transferSize})),cards:document.querySelectorAll(".to-apply-row").length})')
     records.append({'arm':name,'trial':trial,'temperature':temperature,'pageReadySeconds':elapsed,**metrics})
    context.close()
  browser.close()
finally:
 for server in servers:server.shutdown();server.server_close()
 for thread in threads:thread.join()
summary={}
for arm in ['baseline','candidate']:
 summary[arm]={}
 for temp in ['cold','warm']:
  values=[r for r in records if r['arm']==arm and r['temperature']==temp];summary[arm][temp]={'medianPageReadySeconds':statistics.median(r['pageReadySeconds'] for r in values),'rangeSeconds':[min(r['pageReadySeconds'] for r in values),max(r['pageReadySeconds'] for r in values)],'medianDecodedResourceBytes':statistics.median(sum(x['decoded'] for x in r['resources']) for r in values),'cards':values[0]['cards']}
output={'schema':1,'baselineCommit':'bf3f68984891eb36a0c8b5625d6d9bfdff27185e','candidateIndexSHA256':hashlib.sha256((ROOT/'dist/browse-index.js').read_bytes()).hexdigest(),'protocol':{'repeats':5,'order':'alternating paired arms','viewport':[1440,1000],'cpuThrottle':4,'latencyMs':80,'downloadBytesPerSecond':1250000,'host':'local static servers without compression; fresh contexts for cold, same-context reload for warm'},'summary':summary,'records':records,'limits':['Measures local page loading only; hosted compression and D1 sync are not measured.','Unchanged historical details load on demand and are excluded from initial page loading.','No overall application-preparation, token, cost or hiring improvement is established.']}
path=ROOT/'work/qa/page-performance.json';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(summary,indent=2))
