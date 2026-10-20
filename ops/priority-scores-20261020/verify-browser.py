import functools,json,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
root=Path.cwd();out=root/'work/priority-scores-20261020';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'dist')));threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}';results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
 for width in [1440,390]:
  context=browser.new_context(viewport={'width':width,'height':900});page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  response=page.goto(origin+'/index.html');page.wait_for_selector('.to-apply-row .priority-score')
  rows=page.locator('.to-apply-row').count();assert page.locator('.to-apply-row .priority-score').count()==rows
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.locator('.to-apply-row details summary').first.click();assert page.locator('.score-breakdown').first.is_visible();page.screenshot(path=str(out/f'dashboard-{width}.png'),full_page=False)
  # Exhaust the queue and verify every saved job has a visible score, including later pages.
  page.locator('[data-job-more="all"]').click();page.wait_for_timeout(250)
  total=page.locator('.to-apply-row').count();assert page.locator('.to-apply-row .priority-score').count()==total
  assert page.locator('.priority-score').evaluate_all('(xs)=>xs.every(x=>/^\\d{1,3}\\/100$/.test(x.textContent)&&Number(x.textContent.split("/")[0])<=100)')
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  # Main CSV includes score and basis; download one bounded example.
  with page.expect_download() as info:page.locator('#export-csv').click()
  dl=info.value;dl.save_as(str(out/f'dashboard-{width}.csv'));assert 'Priority / 100' in (out/f'dashboard-{width}.csv').read_text()
  page.goto(origin+'/search-october20.html');assert page.locator('.job-review .review-score').count()==20
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.locator('.job-review summary').first.click();assert page.locator('.job-review details').first.get_attribute('open')is not None
  page.screenshot(path=str(out/f'report-{width}.png'),full_page=False)
  assert not errors,errors
  results.append({'width':width,'visibleInitialRows':rows,'allQueueRowsScored':total,'reportReviewsScored':20,'overflow':False,'scriptErrors':errors,'csvHasScores':True})
  context.close()
 browser.close()
server.shutdown();(out/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
