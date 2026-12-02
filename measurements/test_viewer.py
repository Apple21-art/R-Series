from pathlib import Path
import json,shutil
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent;errors=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(accept_downloads=True);page.set_default_timeout(4000);page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((p/'index.html').read_text());page.locator('#demo').click();assert 'SYNTHETIC' in page.locator('#status').inner_text();assert page.locator('#graph circle').count()==5;assert page.locator('#stats .metric').count()==8
 page.locator('#file').set_input_files(str(p/'demo.json'));assert 'SYNTHETIC' in page.locator('#status').inner_text()
 page.locator('#file').set_input_files(dict(name='bad.json',mimeType='application/json',buffer=b'{}'));page.wait_for_function("document.getElementById('err').textContent.includes('Invalid')")
 with page.expect_download() as dl:page.locator('#blank').click()
 assert dl.value.path().read_text()=='reading\n'
 b.close()
assert not errors,errors
(p/'viewer-qa.json').write_text(json.dumps(dict(status='PASS',checks=['demo rendering','JSON import','invalid file rejection','CSV template download'],errors=errors,scope='Standalone viewer loaded directly in Chromium; integrated navigation not retested.'),indent=2)+'\n')
print('viewer PASS')
