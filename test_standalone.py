"""Standalone page checks, including visible pixels and responsive layout.
Chromium navigation is blocked by the sandbox; use the actual page markup via set_content.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,re
from site_ui import PAGES
P=Path(__file__).resolve().parent
R={'checks':[],'errors':[],'transport':'Chromium set_content; HTTP and file navigation blocked by environment.'}
def check(name,fn):
 try:fn();R['checks'].append(dict(name=name,passed=True));print('PASS',name,flush=True)
 except Exception as e:R['checks'].append(dict(name=name,passed=False,error=str(e)[:400]));print('FAIL',name,e,flush=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);
 for name in PAGES+['replay/index.html','index.html']:
  p=b.new_page(viewport={'width':1400,'height':900});p.set_default_timeout(5000);p.on('pageerror',lambda e,n=name:R['errors'].append([n,str(e)]));p.set_content((P/name).read_text(),wait_until='domcontentloaded',timeout=30000)
  def render():
   assert p.locator('h1').first.is_visible()
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
   if name in PAGES:
    assert p.locator('.rs-nav').is_visible()
    assert p.locator('#rs-error').is_hidden()
    assert p.locator('body').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(246, 244, 234)'
    for href in p.locator('.rs-nav a').evaluate_all('a=>a.map(e=>e.getAttribute("href"))'):
     if not href.startswith('https:'):assert (P/name).parent.joinpath(href.split('#')[0]).is_file(),href
   if name=='labs/RocketLab-3D.html':
    assert p.locator('[data-model]').count()==3
    p.wait_for_function("""()=>{let c=document.querySelector('#view'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,n=0;for(let i=0;i<d.length;i+=4){if(d[i+1]>55&&d[i+2]>55&&d[i+1]-d[i]>15)n++;}return n>500}""")
    a=p.locator('#view').evaluate('e=>e.toDataURL()');p.locator('[data-camera=side]').click();p.wait_for_function('(a)=>document.querySelector("#view").toDataURL()!==a',arg=a)
    p.screenshot(path='/mnt/data/R-Series-fixed-geometry.png',full_page=False)
    for tab in ['flow','stress','geo']:
     p.locator(f'[data-tab={tab}]').click();assert p.locator('#controls').inner_text().strip();assert p.locator('#charts svg').count()>0
   if name=='measurements/index.html':
    assert p.locator('#graph circle').count()==5
    p.screenshot(path='/mnt/data/R-Series-fixed-measurements.png',full_page=False)
  check(name+' desktop',render)
  p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(150)
  def mobile():
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),p.evaluate('document.documentElement.scrollWidth')
   assert p.locator('h1').first.is_visible()
   if name=='measurements/index.html':assert p.locator('#stats').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
  check(name+' mobile',mobile);p.close()
 b.close()
R['pass']=all(c['passed'] for c in R['checks']) and not R['errors'];(P/'standalone-qa.json').write_text(json.dumps(R,indent=2)+'\n');print(R['pass'],len(R['checks']),R['errors'])
