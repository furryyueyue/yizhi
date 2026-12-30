"""Black-box checks against the actual local play file. A fresh, offline
Chromium profile loads the selected HTML through File API without a server.
No app-state injection, simulated frame stepping or input shortcuts.
"""
from pathlib import Path
import io,argparse,sys,json,shutil,math,hashlib,time
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
def main():
    ps=argparse.ArgumentParser()
    ps.add_argument('--file',type=Path,default=ROOT/'Yizhi-Daylight-Play.html')
    ps.add_argument('--output',type=Path,default=ROOT/'checks'/'game-browser.json')
    ps.add_argument('--shots',type=Path)
    ps.add_argument('--chromium',default=shutil.which('chromium'))
    ps.add_argument('--only',choices=['all','desktop','mobile','fallback'],default='all')
    args=ps.parse_args()
    f=args.file.resolve()
    if args.shots:args.shots.mkdir(exist_ok=True,parents=True)
    errors=[];outside=[];seen=[];start=time.perf_counter()
    def log(*text):print(round(time.perf_counter()-start,1),'s',*text,flush=True)
    def sha(data):return hashlib.sha256(data).hexdigest()
    report={'file':f.name,'sha256':sha(f.read_bytes()),'entry':'local file picker → Blob URL',
            'directFileSchemeTested':False,'physicalPhoneTested':False,'offline':True}
    geometry=json.loads((ROOT/'checks'/'campus-import.json').read_text(encoding='utf8'))['triangles']
    counts={p['roots'][0]:p['triangles']for p in json.loads((ROOT/'checks'/'import.json').read_text())['files'] if len(p['roots'])==1}
    counts['X']=geometry
    def enter(ctx):
        page=ctx.new_page()
        page.set_default_timeout(540000)
        page.on('pageerror',lambda e:errors.append(str(e)[:360]))
        page.on('console',lambda m:errors.append(m.text[:320]) if m.type=='error' else None)
        page.on('request',lambda r:outside.append(r.url[:112])if r.url.split(':')[0]not in ('about','data','blob')else None)
        page.set_content('<!doctype html><meta charset="utf-8"><input type="file" accept=".html">')
        inp=page.locator('input');inp.set_input_files(str(f))
        url,size,kind=inp.evaluate('e=>[URL.createObjectURL(e.files[0]),e.files[0].size,e.files[0].type]')
        assert size==f.stat().st_size and kind=='text/html'
        page.goto(url,wait_until='load')
        assert '白檐拾光' in page.title()
        page.locator('#hero').evaluate('i=>i.decode()')
        assert page.locator('#begin').is_visible()
        return page
    def state(pg):
        return pg.locator('#world').evaluate('e=>({...e.dataset})')
    def motion(pg):
        return [float(n)for n in state(pg)['motion'].split(',')]
    def check(pg,expression,arg=None,timeout=540000):
        pg.wait_for_function("arg=>{const w=document.querySelector('#world').dataset;const failure=document.querySelector('#app').dataset.reason;if(failure)throw Error(failure);return ("+expression+");}",arg=arg,polling=90,timeout=timeout)
    def stage(pg,key,mode=None):
        check(pg,"w.ready==='true'&&w.scene===arg[0]&&(!arg[1]||w.mode===arg[1])",[key,mode])
        d=state(pg);assert int(d['triangles'])==counts[key]
        return d
    def snap(pg,name):
        data=pg.screenshot(timeout=540000)
        return verify(data,name)
    def verify(data,name):
        with Image.open(io.BytesIO(data)) as i:
            assert i.format=='PNG'
            width,height=i.size
            image=i.convert('L')
            dev=ImageStat.Stat(image).stddev[0]
            assert dev>7,(name,dev)
            middle=image.crop((width//5,height//5,4*width//5,4*height//5))
            assert ImageStat.Stat(middle).stddev[0]>5,(name,'blank centre')
        if args.shots:(args.shots/(name+'.png')).write_bytes(data)
        h=sha(data);assert h not in seen,name;seen.append(h)
        log('PNG',name,width,height,round(dev,1))
        return dict(width=width,height=height,sha256=h,contrast=round(dev,2))
    def visible(pg,selector):
        bad=pg.evaluate("""selector=>{
         let elems=[...document.querySelectorAll(selector)].filter(x=>x.offsetWidth&&x.offsetHeight),bad=[];
         elems.forEach((x,i)=>{
          let a=x.getBoundingClientRect(),name=x.id||x.className;
          if(a.left<-.2||a.top<-.2||a.bottom>innerHeight+.2||a.right>innerWidth+.2)bad.push(name+' bounds');
          for(let y of elems.slice(0,i)){
           let b=y.getBoundingClientRect();
           if(Math.min(b.right,a.right)-Math.max(b.left,a.left)>2&&Math.min(b.bottom,a.bottom)-Math.max(b.top,a.top)>2)bad.push([y.id,name]);
          }
         });
         if(document.documentElement.scrollWidth>innerWidth)bad.push('overflow');return bad;
        }""",selector)
        assert not bad,(selector,pg.viewport_size,bad)
    def download(pg):
        with pg.expect_download(timeout=540000) as wait:pg.keyboard.press('p')
        file=wait.value
        assert file.suggested_filename.endswith('.png')
        return file.path().read_bytes()
    def desktop(browser):
        ctx=browser.new_context(viewport=dict(width=1140,height=729),locale='zh-CN',offline=True,accept_downloads=True)
        pg=enter(ctx)
        log('OFFLINE',f.name)
        report['cover']=snap(pg,'cover')
        for w,h in [(1280,720),(1366,768),(1024,1024),(768,1024),(600,844),(390,844),(375,650),(320,568),(844,390),(900,580)]:
            pg.set_viewport_size(dict(width=w,height=h))
            visible(pg,'#begin,#intro p,header,footer,h1')
        pg.keyboard.press('h');assert pg.locator('#instructions').is_visible()
        pg.keyboard.press('Escape');pg.locator('#panel').wait_for(state='hidden')
        pg.locator('#begin').click()
        d=stage(pg,'X','third');assert d['actor']=='true'
        assert d['sun'] in ('live','embedded')
        assert d['canopy']=='distance' and 0<int(d['submitted'])<int(d['fullSubmitted'])
        assert sum(map(int,d['plants'].split(',')))>0
        report['campusSun']=d['sun']
        assert pg.locator('#cover').is_hidden() and not pg.locator('#begin').get_attribute('aria-busy')
        log('ENTER',d['triangles'],'triangles',d['sun'],'sun field')
        visible(pg,'#score,#places,.controls,#locator,#snap,#coach')
        report['start']=snap(pg,'third')
        pg.keyboard.press('h')
        menu=pg.locator('#gardenToggle')
        assert menu.get_attribute('aria-pressed')=='true'
        menu.click()
        assert menu.get_attribute('aria-pressed')=='false'
        pg.locator('#continue').click()
        check(pg,"w.canopy==='full'&&Number(w.submitted)===Number(w.fullSubmitted)")
        full=state(pg)
        assert int(full['submitted'])==int(d['fullSubmitted'])
        pg.keyboard.press('h')
        menu.click()
        pg.locator('#continue').click()
        check(pg,"w.canopy==='distance'&&Number(w.submitted)<Number(w.fullSubmitted)")
        report['treeSetting']=dict(switchVerified=True,startingVisible=int(full['submitted']),
              startingAdaptive=int(d['submitted']),byLevel=list(map(int,d['plants'].split(','))))
        log('TREE SETTING',d['fullSubmitted'],d['submitted'])
        m0=motion(pg)
        pg.keyboard.down('Shift');pg.keyboard.down('w')
        check(pg,"Number(document.querySelector('#score').dataset.total)>0")
        pg.keyboard.up('w');pg.keyboard.up('Shift')
        check(pg,'Math.hypot(Number(w.motion.split(",")[0])-arg[0],Number(w.motion.split(",")[2])-arg[2])>6',m0)
        log('RUN, PICKUP')
        beforeJump=state(pg)
        pg.keyboard.press('Space')
        check(pg,"Number(w.jumps)>arg[0]&&Number(w.landings)>arg[1]&&w.air==='false'",[int(beforeJump['jumps']),int(beforeJump['landings'])])
        log('JUMP, LAND')
        pg.keyboard.press('r')
        check(pg,"w.motion.split(',').slice(0,3).join(',')===arg",','.join(d['motion'].split(',')[:3]))
        pg.mouse.move(370,278);pg.mouse.down();pg.mouse.move(483,293,steps=5);pg.mouse.up()
        check(pg,"Math.abs(Number(w.motion.split(',')[3])-arg)>.1",m0[3])
        pg.mouse.wheel(0,-120)
        check(pg,"Number(w.motion.split(',')[6])<arg",m0[6])
        log('RESET, DRAG, DOLLY')
        pg.keyboard.press('r')
        pg.keyboard.press('v')
        d1=stage(pg,'X','first');assert d1['actor']=='false'
        photo=download(pg);report['cleanPhoto']=verify(photo,'camera')
        assert state(pg)['photoMode']=='full'
        report['treeSetting']['photoUsesFullGeometry']=True
        assert report['cleanPhoto']['width']==900 and report['cleanPhoto']['height']==580
        pg.locator('#albumButton').click();pg.locator('.photo a').first.wait_for(state='visible')
        with pg.expect_download()as saved:pg.locator('.photo a').first.click()
        assert saved.value.path().read_bytes()==photo
        pg.locator('#close').click()
        pg.locator('#score').click()
        pg.locator('#badges .picked').first.wait_for()
        assert pg.locator('.strip').count()==16
        with pg.expect_download()as progress:pg.locator('#store').click()
        save=progress.value.path().read_bytes()
        assert 'A0' in json.loads(save)['found']
        pg.locator('#close').click()
        log('FIRST PERSON, PHOTO, ALBUM, EXPORT SAVE')
        pg.keyboard.press('v');stage(pg,'X','third')
        pg.keyboard.press('f');stage(pg,'X','overview');log('OVERVIEW FRAME')
        visible(pg,'#score,#places,.controls,#snap,#floating')
        tip_box=pg.locator('#floating').bounding_box()
        assert tip_box['y']>pg.viewport_size['height']*.76
        report['overview']=snap(pg,'overlook')
        pg.keyboard.press('f');stage(pg,'X','third')
        pg.keyboard.press('m')
        assert pg.locator('.card').count()==16
        pg.locator('.card img').evaluate_all('a=>Promise.all(a.map(i=>i.decode()))')
        report['book']=snap(pg,'spots')
        pg.locator('[data-site="S"]').click()
        check(pg,"Number(w.motion.split(',')[0])>80&&document.querySelector('#places').dataset.corner==='S'")
        log('OVERVIEW AND FIELD')
        for id in 'EF':
            pg.keyboard.press('m');pg.locator('[data-site="'+id+'"]').click()
            assert stage(pg,id,'third')['sun']=='live'
            report['room'+id]=snap(pg,'room-'+id)
            pg.keyboard.down('w')
            check(pg,"Number(document.querySelector('#score').dataset.total)>=arg",2 if id=='E'else 3)
            pg.keyboard.up('w')
            log('ROOM',id,'PICKUP')
        pg.keyboard.press('h');pg.locator('#home').click();pg.locator('#cover').wait_for()
        assert pg.locator('#begin').inner_text()=='继续漫游'
        report['desktop']={'viewports':10,'runJumpPickup':True,'viewModes':3,'dragWheel':True,'albumMatchedDownload':True,
            'rooms':['E','F'],'externalBookmarks':14,'progressExport':True,'returnToCover':True}
        ctx.close();return save
    def mobile(browser,save):
        ctx=browser.new_context(viewport=dict(width=390,height=844),device_scale_factor=1,is_mobile=True,has_touch=True,locale='zh-CN',offline=True)
        pg=enter(ctx);report['phoneCover']=snap(pg,'phone-cover')
        pg.locator('#begin').tap();stage(pg,'X','third')
        controls='#score,#places,.controls,#locator,#snap,#jump,#run,.stick'
        assert pg.locator('#leftStick').is_visible() and pg.locator('#rightStick').is_visible()
        visible(pg,controls)
        report['phone']=snap(pg,'phone')
        pg.locator('#high').tap()
        stage(pg,'X','overview')
        visible(pg,'#score,#places,.controls,#snap,.stick')
        assert not pg.locator('#floating').is_visible()
        assert pg.locator('#leftStick').inner_text().strip()=='缩放'
        assert pg.locator('#rightStick').inner_text().strip()=='环绕'
        report['phoneOverview']=snap(pg,'phone-overview')
        pg.locator('#high').tap()
        stage(pg,'X','third')
        cdp=ctx.new_cdp_session(pg)
        def pt(id,name,x=0,y=0):
            b=pg.locator('#'+name).bounding_box()
            return dict(id=id,x=b['x']+b['width']/2+x,y=b['y']+b['height']/2+y)
        def touch(type,*points):
            cdp.send('Input.dispatchTouchEvent',dict(type='touch'+type,touchPoints=list(points)))
        pg.locator('#run').tap()
        assert pg.locator('#run').get_attribute('aria-pressed')=='true'
        before=motion(pg)
        a=pt(1,'leftStick');b=pt(2,'rightStick')
        u=pt(1,'leftStick',0,-34);v=pt(2,'rightStick',23,-9)
        touch('Start',a);touch('Start',a,b);touch('Move',u,v)
        check(pg,"Math.abs(Number(w.motion.split(',')[3])-arg[3])>.047&&Math.hypot(Number(w.motion.split(',')[0])-arg[0],Number(w.motion.split(',')[2])-arg[2])>.18",before)
        touch('End')
        log('MULTITOUCH BOTH STICKS')
        pg.locator('#help').tap();pg.locator('#helpReset').tap()
        check(pg,'Math.hypot(Number(w.motion.split(",")[0])-arg[0],Number(w.motion.split(",")[2])-arg[2])<.001',before)
        beforeJump=state(pg)
        pg.locator('#jump').tap()
        check(pg,"Number(w.jumps)>arg[0]&&Number(w.landings)>arg[1]&&w.air==='false'",[int(beforeJump['jumps']),int(beforeJump['landings'])])
        pg.locator('#view').tap();stage(pg,'X','first')
        pg.set_viewport_size(dict(width=844,height=390))
        visible(pg,controls)
        report['landscape']=snap(pg,'phone-horizontal')
        pg.locator('#places').tap();pg.locator('[data-site="F"]').tap();stage(pg,'F','first')
        pg.locator('#score').tap()
        if save:
            pg.locator('#pickup').set_input_files(dict(name='progress.json',mimeType='application/json',buffer=save))
            pg.locator('#restoreMessage').get_by_text('进度已合并。').wait_for()
            assert pg.locator('#badges .picked').count()>=1
            pg.locator('#pickup').set_input_files(dict(name='bad.json',mimeType='application/json',buffer=b'{}'))
            pg.locator('#restoreMessage').get_by_text('请选取本版导出的 JSON 进度文件。').wait_for()
        pg.locator('#close').tap();pg.locator('#places').tap()
        pg.locator('[data-site="A"]').tap()
        report['touchSun']=stage(pg,'X','first')['sun']
        assert report['touchSun'] in ('live','embedded')
        report['touch']={'emulatedOnly':True,'simultaneousSticks':True,'jump':True,'helpReset':True,'unobstructedOverview':True,'viewSwitch':True,'portraitAndLandscape':True,
           'progressCrossContext':bool(save),'rejectInvalidSave':bool(save),'returnToCampus':True}
        log('TOUCH, ROOMS, RETURN')
        ctx.close()
    def fallback(pw):
        b=pw.chromium.launch(executable_path=args.chromium,headless=True,args=['--disable-webgl','--disable-background-networking'])
        ctx=b.new_context(viewport=dict(width=810,height=670),offline=True,locale='zh-CN')
        pg=enter(ctx);pg.locator('#begin').click();pg.locator('#message.problem').wait_for()
        assert pg.locator('#cover').is_visible()
        pg.locator('.imageLink').click()
        assert pg.locator('.card').count()==16
        report['noWebGLPreviews']=True
        b.close()
    with sync_playwright() as pw:
        if args.only!='fallback':
            b=pw.chromium.launch(executable_path=args.chromium,headless=True,
                args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage','--disable-background-networking'])
            report['chromium']=b.version
            save=desktop(b)if args.only in ('all','desktop')else None
            if args.only in ('all','mobile'):mobile(b,save)
            b.close()
        if args.only in ('all','fallback'):fallback(pw)
    assert not outside,outside
    assert not errors,errors
    report.update(externalRequests=outside,errors=errors,scope=args.only)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    log('PASS OFFLINE GAME',args.only)
if __name__=='__main__':main()
