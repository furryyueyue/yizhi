"""Verify the actual one-file illustrated guide offline in clean Chromium contexts."""
import argparse,shutil,json,hashlib,sys,io
from pathlib import Path
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
from make_guide import ENTRIES
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path,default=ROOT/'Yizhi-Daylight-Lookbook.html')
    p.add_argument('--output',type=Path,default=ROOT/'checks'/'guide-browser.json')
    p.add_argument('--chromium',default=shutil.which('chromium'))
    p.add_argument('--shots',type=Path)
    a=p.parse_args();f=a.file.resolve()
    if a.shots:a.shots.mkdir(exist_ok=True,parents=True)
    errors=[];requests=[]
    def log(*s):print(*s,flush=True)
    def enter(context):
        page=context.new_page()
        page.set_default_timeout(120000)
        page.on('pageerror',lambda e:errors.append(str(e)[:300]))
        page.on('console',lambda msg:errors.append(msg.text[:200]) if msg.type=='error' else None)
        page.on('request',lambda r:requests.append(r.url[:100])if r.url.split(':')[0]not in ['data','blob','about']else None)
        page.set_content('<!doctype html><input type="file" accept=".html">')
        inp=page.locator('input');inp.set_input_files(str(f))
        url,size=inp.evaluate('e=>[URL.createObjectURL(e.files[0]),e.files[0].size]')
        assert f.stat().st_size==size
        page.goto(url,wait_until='load')
        assert '一职校园' in page.title()
        page.locator('#campus,.detail').evaluate_all('all=>Promise.all(all.map(x=>x.decode()))')
        assert page.locator('#campus,.detail').count()==36
        assert page.locator('.pin').count()==19==len(ENTRIES)
        return page
    def shot(page,label):
        data=page.screenshot()
        with Image.open(io.BytesIO(data))as pic:
            assert ImageStat.Stat(pic.convert('L')).stddev[0]>11
        report.setdefault('screenHashes',{})[label+'.png']=hashlib.sha256(data).hexdigest()
        if a.shots:(a.shots/(label+'.png')).write_bytes(data)
    def layout(page):
        bad=page.evaluate("""()=>{
          const b=Array.from(document.querySelectorAll('.pin')).map(x=>x.getBoundingClientRect()),issues=[];
          for(let i=0;i<b.length;i++){
            let p=b[i];
            if(p.width<23.95||p.height<23.95)issues.push(['small',i]);
            for(let j=0;j<i;j++){
              let q=b[j];
              if(Math.hypot((q.x+q.width/2)-(p.x+p.width/2),(q.y+q.height/2)-(p.y+p.height/2))<p.width-.05)issues.push([i,j]);
            }
          }
          if(document.documentElement.scrollWidth>innerWidth+1)issues.push('overflow');
          const cover=document.querySelector('#campus').getBoundingClientRect();
          if(Math.abs(cover.width/cover.height-.71)>.003)issues.push('wrong ratio');
          return issues;
        }""")
        assert not bad,(page.viewport_size,bad)
    dims=[(320,568),(350,725),(375,812),(390,844),(430,940),(540,800),(768,1024),(806,540),(844,390),(1024,768),(1280,720),(1440,900),(1920,1080)]
    report=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                entry='local file picker → Blob URL',offline=True,externalRequests=requests,
                errors=errors,directFileSchemeTested=False,physicalPhoneTested=False)
    with sync_playwright()as pw:
        browser=pw.chromium.launch(headless=True,executable_path=a.chromium,args=['--disable-webgl','--disable-background-networking'])
        report['chromium']=browser.version
        context=browser.new_context(offline=True,locale='zh-CN')
        page=enter(context)
        for w,h in dims:
            page.set_viewport_size(dict(width=w,height=h));layout(page)
        page.set_viewport_size(dict(width=1370,height=850));shot(page,'front')
        log('LAYOUT',len(dims))
        viewed={1,15}
        for i,(_,_,title,description,photos)in enumerate(ENTRIES,1):
            page.locator(f'.pin[data-id="{i}"]').click()
            assert page.locator('#name').inner_text()==title
            assert page.locator('#description').inner_text()==description
            assert page.locator('#toc button[aria-pressed=true]').get_attribute('data-id')==str(i)
            for j,photo in enumerate(photos):
                if j:page.locator('#tabs button').nth(j).click()
                assert page.locator('.detail:visible').get_attribute('data-print')==str(photo)
                viewed.add(photo)
            if i in [8,9,16,19]:shot(page,f'group-{i}')
        assert viewed==set(range(1,37))
        page.locator('#labels').click();assert not page.locator('#pins').is_visible()
        page.locator('#overview').click();assert page.locator('#pins').is_visible()
        page.locator('#after').click();assert page.locator('#number').inner_text()=='01'
        page.keyboard.press('ArrowRight');assert page.locator('#number').inner_text()=='02'
        page.locator('#allZoom').click();page.locator('#larger').click()
        assert page.locator('#fitted').inner_text()=='140%'
        page.keyboard.press('Escape')
        assert not page.locator('#large').is_visible()
        page.locator('#oneZoom').click()
        assert page.locator('#bigPhoto').evaluate('e=>e.src===document.querySelector(".detail:not([hidden])").src')
        page.locator('#close').click()
        context.close()
        log('DESKTOP',len(viewed),'IMAGES')
        context=browser.new_context(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True,offline=True,locale='zh-CN')
        page=enter(context);layout(page);shot(page,'portrait')
        page.locator('.pin[data-id="16"]').tap()
        assert page.locator('#name').inner_text()==ENTRIES[15][2]
        shot(page,'touch-south')
        page.locator('#oneZoom').tap();page.locator('#larger').tap()
        assert page.locator('#fitted').inner_text()=='140%'
        page.locator('#close').tap()
        page.locator('#toc [data-id="9"]').tap()
        assert page.locator('#name').inner_text()==ENTRIES[8][2]
        page.set_viewport_size(dict(width=844,height=390));layout(page)
        page.locator('#overview').tap()
        assert page.locator('#number').inner_text()=='00'
        context.close()
        context=browser.new_context(java_script_enabled=False,offline=True)
        page=enter(context)
        assert page.locator('img:visible').count()==36
        context.close();browser.close()
    assert not errors and not requests,(errors,requests)
    report.update(noWebGL=True,disabledScriptPrints=36,interactivePrints=len(viewed),zones=len(ENTRIES),sizes=dims,
                  tapAndZoom=True,switchViews=True)
    a.output.parent.mkdir(exist_ok=True,parents=True)
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    log('PASS LOCAL GUIDE')
if __name__=='__main__':main()
