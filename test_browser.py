"""Old-web interface regression checks; requires Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,csv,shutil,re,html
P=Path(__file__).resolve().parent
R={'checks':[],'errors':[],'transport':'Chromium set_content (file:// blocked in sandbox).','scope':'UI rendering and representative controls, not physical validation.'}
def test(name,fn):
 try: fn();R['checks'].append({'name':name,'pass':True});print('PASS',name,flush=True)
 except Exception as e:R['checks'].append({'name':name,'pass':False,'error':str(e)[:500]});print('FAIL',name,str(e)[:200],flush=True)
def req(x):assert x
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1400,'height':1000},accept_downloads=True);p.set_default_timeout(2200);p.on('pageerror',lambda e:R['errors'].append(str(e)))
 p.set_content((P/'index.html').read_text(),wait_until='domcontentloaded',timeout=30000)
 def nav(id):p.locator('[data-page='+id+']').click()
 test('Homepage and navigation',lambda:req(p.locator('#labcards button').count()==10 and p.locator('#nav a').count()==7))
 def reader():
  nav('readerpage');req(p.locator('#readerpage').is_visible() and p.locator('#readerpage dt').count()>=10)
 test('Beginner guide navigation and glossary',reader);nav('datapage')
 for i in range(14):
  def dataset(i=i):p.locator('#dataset').select_option(str(i));req(p.locator('#table tbody tr').count()>0 and p.locator('#chart circle').count()>0 and len(p.locator('#dataset-guide').inner_text())>40)
  test(f'Dataset {i+1}: plot and table',dataset)
 def filters():
  p.locator('#dataset').select_option('1');s=p.locator('#filters select');s.nth(0).select_option('__ALL__');s.nth(1).select_option('__ALL__');req('9,640 selected' in p.locator('#rowcount').inner_text());req('downsampled' in p.locator('#plotstatus').inner_text());p.locator('#next').click();req('page 2' in p.locator('#pagenum').inner_text().lower());s.nth(0).select_option('Steady');s.nth(1).select_option('0');req('241 selected' in p.locator('#rowcount').inner_text());req('page 1' in p.locator('#pagenum').inner_text().lower())
  with p.expect_download() as d:p.locator('#download').click()
  with d.value.path().open() as f:req(len(list(csv.reader(f)))==242)
 test('Filtering, pagination, downsampling and complete CSV export',filters)
 def axes():p.locator('#dataset').select_option('0');p.locator('#yaxis').select_option('cylinder_Cp');req(p.locator('#chart circle').count()==181)
 test('Alternate graph axis',axes)
 def undef():p.locator('#dataset').select_option('11');p.locator('#filters select').nth(0).select_option('Calm');req('0 defined points' in p.locator('#plotstatus').inner_text());req(p.locator('#chart circle').count()==0)
 test('Undefined correlation disclosure',undef)
 def docs():
  nav('methodspage');ls=p.locator('#docs a');req(ls.count()==12)
  for h in ls.evaluate_all('(a)=>a.map(x=>x.getAttribute("href"))'):req((P/h).exists())
  nav('qapage');req(p.locator('#qat tbody tr').count()==8)
 test('Documentation targets and rebuild status table',docs)
 nav('labpage');f=p.frame_locator('#labframe')
 def sel(id,index=1):f.locator('#'+id).select_option(index=index)
 def slider(id):f.locator('#'+id).evaluate("e=>{e.value=e.max||'1';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}")
 def click(id):f.locator('#'+id).click()
 def export(id):
  with p.expect_download(timeout=3000) as d:click(id)
  req(d.value.path().stat().st_size>10)
 for i in range(10):
  def lab(i=i):
   p.locator('#labselect').select_option(str(i));h=p.locator('#openlab').get_attribute('href');req((P/h).exists());req((P/p.locator('#openmethods').get_attribute('href')).exists());title=html.unescape(re.search(r'<title[^>]*>(.*?)</title>',(P/h).read_text(),re.S|re.I).group(1));p.wait_for_function('(t)=>document.getElementById("labframe").contentDocument?.title===t',arg=title,timeout=5000);req(len(f.locator('body').inner_text())>60 and f.locator('.reader-guide').count()==1)
  test(f'Lab {i+1}: embedded page and links',lab)
  def controls(i=i):
   if i==0:f.locator('[data-camera=side]').click();click('wire');click('reset');f.locator('[data-model]').nth(1).click()
   elif i==1:sel('shape');slider('angle');export('csv')
   elif i==2:sel('scenario');sel('trial');sel('resolution');slider('time');click('play');click('play');export('export')
   elif i==3:sel('scenario');sel('trial');export('export')
   elif i==4:sel('specimen');sel('axis');export('export')
   elif i==5:f.locator('#tabs button').nth(1).click();sel('case');click('overlay');slider('sample');export('save')
   elif i==6:sel('mode');sel('h');slider('time');click('play');click('play');export('export')
   elif i==7:sel('density');sel('res');sel('shape');slider('depth');click('play');click('play');export('export')
   elif i==8:
    click('demo');req(f.locator('#graph circle').count()==5);f.locator('#file').set_input_files(str(P/'measurements/demo.json'));req(f.locator('#err').inner_text().strip()=='');req(f.locator('#graph circle').count()==5)
    with p.expect_download(timeout=3000) as d:click('blank')
    req(d.value.path().read_text()=='reading\n')
  if i!=9:test(f'Lab {i+1}: representative controls',controls)
 nav('overviewpage');p.set_viewport_size({'width':390,'height':844});test('Mobile homepage width',lambda:req(p.evaluate('document.documentElement.scrollWidth <= innerWidth+2')));b.close()
R['status']='PASS' if all(c['pass'] for c in R['checks']) and not R['errors'] else 'PARTIAL';(P/'browser-qa.json').write_text(json.dumps(R,indent=2)+'\n');print(R['status'],len(R['checks']),R['errors'])
