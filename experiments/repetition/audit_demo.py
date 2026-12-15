"""Optional browser test of the bundled offline example. Needs Playwright."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from fixtures import patch
from cnf import satisfies,read

def test(browser,dest):
    errors=[]
    q=browser.new_page(viewport={'width':1290,'height':894},accept_downloads=True)
    q.on("pageerror",lambda e:errors.append(str(e)))
    q.goto(Path(__file__).with_name("LockLab-Loop.html").as_uri())
    q.locator('#rack button').first.wait_for()
    assert q.locator('#apply').is_disabled()
    if dest:q.screenshot(path=str(dest/'desktop.png'),full_page=True)
    q.locator('#change').click()
    assert q.locator('#rack .ok').all_text_contents()==['✓ 0110','✓ 1001']
    q.locator('#apply').click()
    assert q.locator('#download').is_enabled()
    with TemporaryDirectory() as d:
        with q.expect_download() as dl:
            q.locator('#download').click()
        path=Path(d)/'model.cnf'
        dl.value.save_as(path)
        n,f=read(path)
        v=path.read_text().splitlines()[0].split()
        k=list(map(int,v[2:-1]))
        assert [abs(x) for x in k]==list(range(1,1077))
        assert satisfies(f,[0]+[int(x>0) for x in k])
        assert (n,f)==patch([6,9,9,6],2)
    q.set_viewport_size({'width':390,'height':844})
    if dest:q.screenshot(path=str(dest/'mobile.png'),full_page=True)
    for w in [320,360,390,420,768,790,960,1440]:
        q.set_viewport_size({'width':w,'height':820})
        assert q.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        assert q.evaluate('''()=>{let p=Array.from(document.querySelectorAll(".board>*"),v=>v.getBoundingClientRect());
            return p.every((a,i)=>p.every((b,j)=>i===j||a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))}'''),w
    q.locator('#reset').click()
    q.locator('.dial').first.click()
    assert q.locator('#current').inner_text()=='1 0 0 0'
    r=q.evaluate('''()=>{let solved=0,tests=0,passed=0;for(let m=0;m<16;m++){
      document.getElementById('reset').click();
      for(const [i,j] of [0,1,3,2].entries())if((((m>>j)&1)===1)!==(j===0)) document.querySelectorAll('.edge')[i].click();
      for(let k=0;k<16;k++){
        let d=k.toString(2).padStart(4,'0').split('').map(Number),ok=d.every((x,i)=>(x^d[(i+1)%4])===((m>>i)&1));
        document.querySelectorAll('#rack button')[k].click();tests++;
        if(ok)solved++;
        if(ok===(!document.getElementById("download").disabled)&&ok===document.getElementById('check').textContent.includes('1,440'))passed++
      }
    } return [tests,solved,passed]}''')
    assert r==[256,16,256],r
    assert not errors,errors
    print("All 256 dial/rule combinations, 16 reconstructed keys, exported DIMACS and eight layout widths passed.")

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--chromium',help='Path to Chrome or Chromium')
    cli.add_argument('--screens',type=Path)
    a=cli.parse_args()
    if a.screens:a.screens.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,executable_path=a.chromium)
        test(b,a.screens)
        b.close()
