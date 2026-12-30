"""Use the real control to compare canopy levels in a fixed first-person view.
Run separately from the normal browser tests. Changes only the in-memory setting.
"""
from pathlib import Path
import argparse,hashlib,time,io,shutil,json
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--file',type=Path,default=ROOT/'Yizhi-Daylight-Play.html')
    arg.add_argument('--shots',type=Path)
    arg.add_argument('--output',type=Path,default=ROOT/'checks/plant-browser.json')
    arg.add_argument('--chromium',default=shutil.which('chromium'))
    arg.add_argument('--views',default='PR')
    a=arg.parse_args()
    if a.shots:a.shots.mkdir(parents=True,exist_ok=True)
    errors=[];external=[];records=[]
    t=time.monotonic()
    def note(*text):print(round(time.monotonic()-t,1),'s',*text,flush=True)
    with sync_playwright()as pw:
        browser=pw.chromium.launch(executable_path=a.chromium,headless=True,args=[
            '--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-background-networking'])
        version=browser.version
        ctx=browser.new_context(viewport=dict(width=832,height=520),locale='zh-CN',offline=True)
        page=ctx.new_page();page.set_default_timeout(540000)
        page.on('pageerror',lambda e:errors.append(str(e)[:360]))
        page.on('console',lambda m:errors.append(m.text[:360])if m.type=='error'else None)
        page.on('request',lambda r:external.append(r.url[:110])if r.url.split(':')[0]not in ('about','data','blob')else None)
        page.set_content('<meta charset=utf-8><input type=file>')
        f=page.locator('input');f.set_input_files(str(a.file.resolve()))
        page.goto(f.evaluate('e=>URL.createObjectURL(e.files[0])'),wait_until='load')
        page.locator('#hero').evaluate('e=>e.decode()')
        def state():return page.locator('#world').evaluate('e=>({...e.dataset})')
        def until(code,mode,level,prev):
            page.wait_for_function("""([code,mode,level,prev])=>{
            const q=s=>document.querySelector(s),w=q('#world').dataset;
            if(q('#app').dataset.reason)throw Error(q('#app').dataset.reason);
            return w.ready==='true'&&w.scene==='X'&&w.mode===mode&&w.canopy===level&&
                   q('#places').dataset.corner===code&&Number(w.frame)>prev;
            }""",arg=[code,mode,level,prev],polling=120)
            return state()
        def flip(code,enabled):
            prev=int(state()['frame'])
            page.keyboard.press('h')
            btn=page.locator('#gardenToggle')
            assert btn.get_attribute('aria-pressed')==str(not enabled).lower()
            btn.click();assert btn.get_attribute('aria-pressed')==str(enabled).lower()
            page.locator('#continue').click()
            return until(code,'first','distance'if enabled else'full',prev)
        def snap(code,what):
            data=page.screenshot()
            if a.shots:(a.shots/(code+'-'+what+'.png')).write_bytes(data)
            im=Image.open(io.BytesIO(data)).convert('RGB')
            assert im.size==(832,520) and ImageStat.Stat(im.convert('L')).stddev[0]>8
            # Exclude the overlay, including changing key and heading hints.
            return im.crop((0,121,832,420))
        page.locator('.imageLink').click()
        for n,code in enumerate(a.views):
            if n:page.locator('#places').click()
            before=int(state().get('frame',0))
            page.locator('.card[data-site="'+code+'"]').click()
            if not n:
                entered=until(code,'third','distance',before)
                before=int(entered['frame']);page.keyboard.press('v')
            auto=until(code,'first','distance',before)
            assert int(auto['submitted'])<int(auto['fullSubmitted'])
            note(code,'Automatic',auto['submitted'],auto['plants'])
            left=snap(code,'distance')
            full=flip(code,False)
            assert auto['motion']==full['motion']
            assert full['submitted']==full['fullSubmitted']==auto['fullSubmitted']
            note(code,'All',full['submitted'],full['plants'])
            right=snap(code,'full')
            error=ImageChops.difference(left,right)
            mae=sum(ImageStat.Stat(error).mean)/3
            fraction=sum(error.convert('L').histogram()[32:])/(error.width*error.height)
            row=dict(card=code,automatic=int(auto['submitted']),original=int(full['submitted']),
                plantsByLevel=list(map(int,auto['plants'].split(','))),sameCamera=True,
                meanChannelDifference=round(mae,3),fractionDifferentAt32=round(fraction,5))
            note('Comparison',row);records.append(row)
            assert mae<8 and fraction<.08
            if n<len(a.views)-1:flip(code,True)
        ctx.close();browser.close()
    assert not errors and not external and len(records)==len(a.views),(errors,external)
    result=dict(file=a.file.name,sha256=hashlib.sha256(a.file.read_bytes()).hexdigest(),chromium=version,
         offline=True,physicalPhoneTested=False,errors=errors,externalRequests=external,
         method='Same viewpoint, two in-game setting choices. Compares centre band of two browser captures, including animated paper planes.',
         views=records)
    a.output.parent.mkdir(exist_ok=True,parents=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    note('PASS distance foliage and full controls')
if __name__=='__main__':main()
