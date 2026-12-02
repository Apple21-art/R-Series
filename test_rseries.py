"""Static-site integration tests, using isolated Chromium pages."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,mimetypes,shutil,hashlib
from urllib.parse import urlparse,unquote
P=Path(__file__).resolve().parent
R={'checks':[],'errors':[],'transport':'Chromium set_content; direct HTTP and file navigation blocked by test environment'}
def check(name,fn):
 try:fn();R['checks'].append({'name':name,'pass':True});print('PASS',name,flush=True)
 except Exception as e:R['checks'].append({'name':name,'pass':False,'error':str(e)});print('FAIL',name,e,flush=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 p=b.new_page(viewport={'width':1320,'height':960},accept_downloads=True);p.set_default_timeout(5000);p.on('pageerror',lambda e:R['errors'].append(str(e)))
 p.set_content((P/'index.html').read_text(),wait_until='domcontentloaded',timeout=30000)
 def home():
  assert p.title()=='R-Series';assert p.locator('.feature img').evaluate('(e)=>e.complete && e.naturalWidth>0');assert p.locator('#labcards button').count()==10
 check('Homepage, project image and laboratory links',home)
 p.screenshot(path='/mnt/data/R-Series-home.png',full_page=True)
 def kru():
  p.locator('[data-page=krupage]').click();assert p.locator('#krupage').is_visible();assert p.locator('#krumodule').input_value()=='3'
  for i in range(8):
   p.locator('#krumodule').select_option(str(i));sp=p.locator('#krusource').get_attribute('href');raw=p.locator('#kruraw').get_attribute('href');assert p.locator('#krucode').text_content()==(P/sp).read_text();assert p.locator('#kruoutput').text_content()=='\n'.join((P/raw).read_text().splitlines()[:12]);assert (P/p.locator('#krumethod').get_attribute('href')).exists()
  p.locator('#krumodule').select_option('3')
 check('All eight Kru modules: exact source and output',kru)
 p.screenshot(path='/mnt/data/R-Series-Kru.png',full_page=True)
 def navigation():
  p.locator('[data-page=datapage]').click();assert p.locator('#datapage').is_visible();p.locator('[data-page=krupage]').click();assert p.locator('#krupage').is_visible();assert p.locator('#krupage a[href="replay/index.html"]').count()==1
  p.evaluate("show('overviewpage',false)");p.evaluate("show('krupage',false)");assert p.locator('#krupage').is_visible()
 check('Section switching and replay link',navigation)
 p.close();p=b.new_page(viewport={'width':1320,'height':960});p.set_default_timeout(5000);p.on('pageerror',lambda e:R['errors'].append(str(e)));p.set_content((P/'replay/index.html').read_text(),wait_until='domcontentloaded')
 def replay():
  assert p.locator('#progress').inner_text()=='0 / 21 records';p.locator('#step').click();assert p.locator('#progress').inner_text()=='1 / 21 records';assert 'Midpoint' in p.locator('#best').inner_text();before=p.locator('#mesh').evaluate('e=>e.toDataURL()');p.locator('#seek').evaluate("e=>{e.value=21;e.dispatchEvent(new Event('input'))}");assert 'replay complete' in p.locator('#best').inner_text();assert p.locator('#rows tr').count()==21;assert p.locator('#mesh').evaluate('e=>e.toDataURL()')!=before
  prev=p.locator('#mesh').evaluate('e=>e.toDataURL()');p.locator('#rotate').evaluate("e=>{e.value=90;e.dispatchEvent(new Event('input'))}");assert prev!=p.locator('#mesh').evaluate('e=>e.toDataURL()');p.locator('#meshreset').click();assert p.locator('#rotate').input_value()=='24';p.locator('#rows tr').last.click();assert p.locator('#progress').inner_text()=='1 / 21 records';p.locator('#seek').evaluate("e=>{e.value=21;e.dispatchEvent(new Event('input'))}")
 check('Replay scrub, row navigation, rotation and recorded best result',replay)
 p.screenshot(path='/mnt/data/R-Series-replay.png',full_page=True)
 def allproblems():
  for name in ['Cylinder','Polynomial x^4','Sphere']:
   p.locator('#problem').select_option(name);assert p.locator('#progress').inner_text()=='0 / 21 records';p.locator('#step').click();assert name in p.locator('#details').inner_text();p.locator('#speed').select_option('100');p.locator('#play').click();p.wait_for_timeout(250);p.locator('#play').click();assert p.locator('#progress').inner_text()!='1 / 21 records';p.locator('#reset').click();assert p.locator('#progress').inner_text()=='0 / 21 records'
 check('All three replay problems and playback controls',allproblems)
 def back():
  assert p.locator('header a[href="../index.html#krupage"]').count()==1; q=b.new_page(viewport={'width':1320,'height':960});q.on('pageerror',lambda e:R['errors'].append(str(e)));q.set_content((P/'index.html').read_text(),wait_until='domcontentloaded',timeout=30000);q.locator('[data-page=overviewpage]').click();assert q.locator('#overviewpage').is_visible();q.set_viewport_size({'width':390,'height':844});assert q.evaluate('document.documentElement.scrollWidth<=innerWidth+2');q.locator('[data-page=krupage]').click();assert q.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
 check('Return link target and mobile layout',back)
 b.close()
R['pass']=all(c['pass'] for c in R['checks']) and not R['errors'];(P/'rseries-qa.json').write_text(json.dumps(R,indent=2)+'\n');print(R)
