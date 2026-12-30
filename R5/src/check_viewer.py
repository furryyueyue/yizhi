"""Browser acceptance suite. Uses the OS file picker input and an offline Blob URL.
No web server runs. No files are sent to a service. Chromium is headless and new.
Optional --shots sends diagnostic captures to a specified local directory.
"""
import argparse,sys,json,hashlib,io,shutil
from pathlib import Path
sys.dont_write_bytecode=True
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
from campus_book import BOOK as PLATES
ROOT=Path(__file__).resolve().parents[1]
CODES='X0ABCDEF'
def main():
    ps=argparse.ArgumentParser()
    ps.add_argument('--file',type=Path,default=ROOT/'Yizhi-Daylight-Offline.html')
    ps.add_argument('--output',type=Path,default=ROOT/'checks'/'browser.json')
    ps.add_argument('--chromium',default=shutil.which('chromium'))
    ps.add_argument('--shots',type=Path)
    ps.add_argument('--import-report',type=Path,default=ROOT/'checks'/'import.json')
    a=ps.parse_args();f=a.file.resolve();sha=hashlib.sha256(f.read_bytes()).hexdigest()
    rows=json.loads(a.import_report.read_text(encoding='utf8'))['files']
    expected={r['roots'][0] if len(r['roots'])==1 else '0':r['triangles'] for r in rows}
    expected['X']=json.loads((a.import_report.parent/'campus-import.json').read_text(encoding='utf8'))['triangles']
    if a.shots:a.shots.mkdir(parents=True,exist_ok=True)
    calls=[];errors=[];warnings=[]
    results={'file':f.name,'sha256':sha,'offline':True,'entry':'File API, local input → Blob URL, no server',
             'directFileSchemeTested':False,'physicalPhoneTested':False}
    def log(*words):print(*words,flush=True)
    def grab(pg,name,part=None):
        # The canvas is already visible. Capture its true page rectangle,
        # without waiting for a second animation-frame stability check.
        if part is None:data=pg.screenshot(timeout=360000)
        else:
            rect=part.bounding_box(timeout=360000)
            assert rect and rect['width']>0 and rect['height']>0
            data=pg.screenshot(clip=rect,timeout=360000)
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            stat=ImageStat.Stat(im.convert('L'))
            assert stat.stddev[0]>7,(name,stat.stddev)
        if a.shots:(a.shots/(name+'.png')).write_bytes(data)
        return hashlib.sha256(data).hexdigest()
    def accept(ctx):
        pg=ctx.new_page();pg.set_default_timeout(360000)
        pg.on('pageerror',lambda e:errors.append(str(e)[:280]))
        pg.on('console',lambda m:(errors if m.type=='error' else warnings).append(m.text[:250]) if m.type in ('error','warning') else None)
        pg.on('request',lambda r:calls.append(r.url[:150]) if r.url.split(':')[0] not in ('about','data','blob') else None)
        return pg
    def start(pg):
        pg.set_content('<!doctype html><meta charset=utf-8><input type="file" accept=".html">')
        pg.locator('input').set_input_files(str(f))
        data=pg.locator('input').evaluate('e=>[URL.createObjectURL(e.files[0]),e.files[0].size,e.files[0].type]')
        assert data[1]==f.stat().st_size and data[2]=='text/html'
        pg.goto(data[0],wait_until='load',timeout=120000)
        assert '白檐之间' in pg.title()
        pg.evaluate("async()=>Promise.all([...document.querySelectorAll('figure img')].map(i=>i.decode()))")
        assert pg.locator('figure').count()==len(PLATES)
        assert pg.locator('figure img').evaluate_all("xs=>xs.every(i=>i.complete && i.naturalWidth>640)")
        assert pg.locator('#chapters button').count()==8
    def wait3d(pg,s):
        pg.wait_for_function("s=>document.querySelector('#orbit').dataset.study===s && !document.querySelector('#orbit').hidden && document.querySelector('#progress').hidden",arg=s,timeout=240000)
        assert int(pg.locator('#orbit').get_attribute('data-triangles'))==expected[s]
    def cam(pg):return pg.locator('#orbit').get_attribute('data-camera')
    def changed(pg,prior):
        pg.wait_for_function("p=>document.querySelector('#orbit').dataset.camera!==p",arg=prior)
        return cam(pg)
    def boxcheck(pg):
        return pg.evaluate("""()=>{
         const g=i=>document.getElementById(i).getBoundingClientRect();
         const h=g('title'),w=g('switch'),v=g('stage');
         const clipped=Array.from(document.querySelectorAll('#title,#note,#switch,#modes,#chapters button')).filter(x=>x.scrollWidth>x.clientWidth+2).map(x=>x.id||x.textContent);
         return {overflow:document.documentElement.scrollWidth-innerWidth,clipped:clipped,
            stageWidth:Math.round(v.width),stageHeight:Math.round(v.height),effectiveTitleWidth:Math.round(h.width-parseFloat(getComputedStyle(document.querySelector('#title')).paddingRight)),
            controlsWidth:Math.round(w.width)};
        }""")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=a.chromium,headless=True,
            args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage','--disable-background-networking'])
        results['chromium']=browser.version
        ctx=browser.new_context(viewport=dict(width=1440,height=930),locale='zh-CN',offline=True)
        pg=accept(ctx);start(pg)
        grab(pg,'desktop')
        seen=[]
        for i,(k,s,t,_) in enumerate(PLATES):
            assert pg.locator('figure.current').get_attribute('data-key')==k
            assert pg.locator('#title').inner_text()==t
            assert pg.locator('.chapter[aria-current=true]').get_attribute('data-section')==s
            assert pg.locator('.thumb[aria-current=true]').get_attribute('data-key')==k
            seen.append(k);pg.locator('#next').click()
        results['gallery']=seen
        assert pg.locator('figure.current').get_attribute('data-key')==PLATES[0][0]
        pg.keyboard.press('ArrowLeft');assert pg.locator('#title').inner_text()==PLATES[-1][2]
        pg.keyboard.press('ArrowRight')
        pg.locator('[data-section="A"]').click()
        pg.locator('#expand').click();pg.locator('#imgPlus').click();assert pg.locator('#imgFit').inner_text()=='140%'
        pg.locator('#imgFit').click();assert pg.locator('#imgFit').inner_text()=='100%'
        pg.keyboard.press('Escape');assert pg.locator('#chapters').is_visible()
        log('PASS gallery, chapter links, fullscreen, 2D zoom, keyboard and wrap')
        pg.locator('.thumb[data-key="23_Notebook"]').click()
        vp=[]
        for w,h in ((320,640),(375,812),(390,844),(430,932),(590,1280),(768,1024),(844,390),(900,700),(901,700),(1024,768),(1280,720),(1440,930),(1920,1080)):
            pg.set_viewport_size(dict(width=w,height=h))
            metrics=boxcheck(pg)
            assert metrics['overflow']<=1 and not metrics['clipped'],(w,h,metrics)
            assert metrics['stageWidth']>=280 and metrics['stageHeight']>=220,(w,h,metrics)
            vp.append([w,h])
        results['viewportSweep']=vp
        log('PASS',len(vp),'viewport sizes')
        pg.set_viewport_size(dict(width=1120,height=785))
        pg.locator('#modelMode').click()
        wait3d(pg,'F');prior=cam(pg);pre=grab(pg,'orbit-F',pg.locator('#orbit'))
        rect=pg.locator('#orbit').bounding_box();x=rect['x']+rect['width']*.47;y=rect['y']+rect['height']*.47
        pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+91,y+22);pg.mouse.up()
        after=changed(pg,prior);assert pre!=grab(pg,'orbit-F-turn',pg.locator('#orbit'))
        pg.mouse.wheel(0,-220);magnified=changed(pg,after)
        assert float(magnified.split(',')[-1])>1
        pg.locator('#reset').click()
        pg.wait_for_function("p=>document.querySelector('#orbit').dataset.camera===p",arg=prior)
        pg.locator('[data-view=high]').click();after=changed(pg,prior)
        pg.locator('[data-view=front]').click();changed(pg,after)
        pg.locator('#expand').click();assert pg.locator('#expandedControls #reset').is_visible()
        pg.keyboard.press('Escape');pg.locator('#galleryMode').click()
        assert pg.locator('#title').inner_text()==PLATES[-1][2]
        pg.locator('#modelMode').click();wait3d(pg,'F')
        log('PASS orbit, pointer drag, wheel, reset, high and front poses')
        actual={'F':expected['F']};digests={pre}
        for s in 'ABCDE0X':
            pg.locator('[data-section="'+s+'"]').click()
            wait3d(pg,s)
            img=grab(pg,'orbit-'+s,pg.locator('#orbit'))
            assert img not in digests
            digests.add(img);actual[s]=expected[s]
            log('PASS WebGL',s,expected[s])
        results['trianglesDrawn']=actual;ctx.close()
        ctx=browser.new_context(viewport=dict(width=390,height=844),locale='zh-CN',offline=True,
            device_scale_factor=1,has_touch=True,is_mobile=True)
        mp=accept(ctx);start(mp);grab(mp,'phone')
        mp.locator('[data-section="F"]').tap()
        mp.locator('#plates').tap()
        assert mp.locator('#floatArrows').is_visible()
        mp.locator('#imgPlus').tap();assert mp.locator('#imgFit').inner_text()=='140%'
        mp.locator('#expand').tap();mp.locator('#modelMode').tap()
        wait3d(mp,'F');pre=cam(mp)
        mp.locator('#in').tap();changed(mp,pre)
        mp.locator('#reset').tap();mp.wait_for_function("p=>document.querySelector('#orbit').dataset.camera===p",arg=pre)
        grab(mp,'phone-orbit')
        mp.locator('#galleryMode').tap()
        mp.locator('#next').tap()
        assert mp.locator('figure.current').get_attribute('data-key')=='14_ClassCut'
        ctx.close();results['touchEmulation']='390×844, tap, expand, zoom, reset, 2D and 3D switches'
        log('PASS simulated mobile viewport and tap controls')
        # A real unsupported-capability branch, exercised without modifying the HTML.
        ctx=browser.new_context(viewport=dict(width=1080,height=756),offline=True)
        ctx.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...rest){if(type==='webgl2')return null;return get.call(this,type,...rest)};""")
        fp=accept(ctx);start(fp);fp.locator('#modelMode').click()
        fp.locator('#fallback').wait_for(state='visible')
        assert fp.locator('#plates').is_visible() and fp.locator('#orbit').is_hidden()
        fp.locator('#next').click()
        assert fp.locator('figure.current').get_attribute('data-key')==PLATES[1][0]
        results['noWebGLGalleryFallback']=True;ctx.close()
        log('PASS gallery retained without WebGL 2')
        ctx=browser.new_context(viewport=dict(width=900,height=763),offline=True,java_script_enabled=False)
        pg=accept(ctx)
        pg.set_content(f.read_text(encoding='utf-8'),wait_until='load')
        assert pg.locator('figure:visible').count()==len(PLATES)
        assert pg.locator('#modes').is_hidden()
        results['noScriptReadablePlates']=len(PLATES);ctx.close();browser.close()
    results['externalRequests']=len(calls);results['errors']=errors
    assert not calls and not errors,(calls,errors)
    log('PASS offline, no external requests or page errors')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
