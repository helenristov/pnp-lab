"""Optional end-to-end audit with local Chromium and Python Playwright."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,csv,shutil,tempfile
root=Path(__file__).resolve().parent
with sync_playwright() as pw,tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"),args=["--no-sandbox"])
    page=browser.new_page(viewport={'width':1180,'height':970},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"LockLab-121.html").as_uri())
    assert page.locator('.dial').count()==7 and page.locator('#map .good').count()==50
    page.locator('#toggle').click()
    assert page.locator('#state').inner_text()=='0001000'
    page.locator('.dial').first.click()
    assert page.locator('#status').inner_text()=='Locked'
    page.locator('#next').click()
    assert page.locator('#status').inner_text()=='Open'
    page.locator('#reset').click()
    assert page.locator('#state').inner_text()=='0000000'
    if (root.parent/'review').is_dir():page.screenshot(path=root.parent/'review/desk.png',full_page=True)
    with (root/'data/settings.csv').open() as f:
        expected=[int(a['opens']) for a in csv.DictReader(f)]
    got=page.locator('#map button').evaluate_all("""els=>els.map(el=>{el.click();return +document.getElementById('status').innerText.startsWith('Open')})""")
    assert expected==got
    with (root/'data/moves.csv').open() as f:
        expected=[[int(a['preserved']),int(a['changed'])] for a in csv.DictReader(f)]
    assert expected==page.evaluate("allStats")
    assert page.locator('#retained').inner_text()=='50 / 50 still open'
    page.locator('#expression').select_option('129')
    assert page.locator('#retained').inner_text()=='20 / 50 still open'
    page.locator('#target').select_option('63')
    page.locator('#expression').select_option('-31')
    assert page.locator('#retained').inner_text()=='50 / 50 still open'
    page.locator('summary').click()
    page.locator('#check').click()
    page.locator('#result').filter(has_text='Verified all').wait_for(timeout=20000)
    with page.expect_download() as download:page.locator('#save').click()
    dest=Path(tmp)/"case.cnf"
    download.value.save_as(dest)
    assert dest.read_bytes()==(root/'examples/lock128.cnf').read_bytes()
    for w in (320,390,640,900,1100):
        page.set_viewport_size({"width":w,"height":890})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if w==390 and (root.parent/'review').is_dir():page.screenshot(path=root.parent/'review/mobile.png',full_page=True)
    assert not errors,errors
    browser.close()
    print('All 128 settings, 32,768 replacement scores, proof, controls, export and five widths checked.')
